"""Select the saved answers of chains and of requests about the whole document.

A chain's answers are checked in the order in which its pages are joined. Each window
sees only the units that reach its first page. Checks also use the earlier units. Only
a finished join or a terminal split is saved for a chain that needed windows.

The outline, a proposed domain schema and a mapping to a given one each have a single
answer about the whole document. `PlannedDocumentAnswer` selects, sizes, asks for and
reviews all three.
"""

# Future Library
from __future__ import annotations

# Standard Library
import json

from bisect import bisect_left
from collections.abc import Awaitable, Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from functools import cache, cached_property
from importlib.metadata import version
from pathlib import Path
from typing import Any

# Third Party Library
from loguru import logger
from pydantic import BaseModel

# Package Library
from pydelity.assembling.chains import ChainContext, WindowContext, window_context
from pydelity.assembling.llm import (
    ERROR_TYPES,
    JOINER,
    VERIFIER,
    WINDOW_PAGES,
    Accepted,
    ChainRequest,
    DocumentRequest,
    StepModel,
    ask_chain,
    chain_prompt,
    chain_size,
    chain_window_request,
    cut_in_two,
    review_chain,
    save_answer,
    save_reviewed,
    whole_chain_request,
)
from pydelity.assembling.prompts import PROMPT_VERSION, submitted_text
from pydelity.assembling.schemas import (
    AnswerVerification,
    AssemblyCheckResult,
    ChainAnswer,
    ChainAnswerFile,
    ChainInputs,
    ChainUnit,
    ChainVerifierVerdict,
    ChainWindow,
    OutlineAnswerFile,
    SchemaCheckResult,
)
from pydelity.assembling.validators import check_results, run_checks
from pydelity.config.schemas import Config
from pydelity.costs.budget import (
    TYPICAL_CHAIN_OUTPUT_TOKENS,
    AssemblyRequestSize,
    estimate_assembly,
)
from pydelity.costs.schemas import Growth, Job, JobTarget
from pydelity.errors import ProviderError, for_display
from pydelity.extracting.rendering import UprightImage, page_visibility_sha256
from pydelity.pipeline.current import OutputFolder
from pydelity.proposing.schemas import MappingAnswerFile, ProposalAnswerFile
from pydelity.providers.ledger_model import fallback_request
from pydelity.providers.profiles import PdfTransport
from pydelity.review import AssemblyCheckName
from pydelity.schema_versions import ASSEMBLY_ANSWER_SCHEMA_VERSION
from pydelity.utils.answers import (
    Submission,
    matching_document_review,
    matching_producer,
    matching_review,
    prove_requests,
    select_file,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.files import answer_file_name
from pydelity.utils.fingerprints import PromptImage, ReviewRecord, prompt_hash
from pydelity.utils.pdf import PdfInfo

type _Bounds = tuple[int, int]
type _DocumentFile = MappingAnswerFile | OutlineAnswerFile | ProposalAnswerFile
_ChainReview = AnswerVerification[ChainVerifierVerdict]


@dataclass(frozen=True)
class _Proof:
    """Keep each request with the saved chain that supplied it."""

    parent: str
    record: ReviewRecord


@dataclass(frozen=True)
class _Part:
    """A window and the existing records to retain for its two roles."""

    original: ChainWindow
    producer: _Proof | None
    reviewer: _Proof | None


@dataclass(frozen=True)
class _Call:
    """The prepared joiner request for the whole chain or a single window."""

    fingerprint: str
    images: tuple[PromptImage, ...]
    inputs: ChainInputs
    last: int
    request: ChainRequest
    sources: tuple[_Part, ...]
    saved: _Part | None = None

    def _job(self) -> Job:
        """Identify the first role still needed."""

        return Job(
            agent=JOINER if self.saved is None else VERIFIER,
            step="assembly",
            target=self.request.target,
        )

    def _matching_review(
        self, original: ChainWindow
    ) -> tuple[_Part, _ChainReview] | None:
        """Check the proposal and the exact failures shown to the reviewer."""

        @cache
        def prompt() -> str:
            """Show the reviewer this answer with its current findings."""

            return chain_prompt(
                self.request,
                images=self.images,
                inputs=self.inputs,
                review=submitted_text(original),
            )

        return matching_review(
            answer=original.answer,
            check_retries=self.inputs.settings.check_retries,
            matches=lambda record, _review: (
                record.target.name == self.request.target.name
                and record.repeats(parts=self.images, prompt_sha256=prompt())
            ),
            sources=(
                (
                    source,
                    source.reviewer.record if source.reviewer is not None else None,
                    source.original.verification,
                )
                for source in self.sources
            ),
        )

    def _progress(self) -> tuple[int, int]:
        """Count a producer awaiting review through its last page."""

        first = self.request.target.first
        return (self.last if self.saved is not None else first, first)

    def _record(self, result: Accepted[ChainAnswer, AssemblyCheckName]) -> _Part:
        """Keep the final producer checks even if review changes the answer."""

        original = ChainWindow(
            answer=result.answer,
            attempts=result.attempts,
            checks=check_results(attempts=result.attempts, failures=result.failures),
            fingerprint=self.fingerprint,
            first_page_index=self.request.target.first,
            last_page_index=self.last,
            verification=None,
        )
        if self.sources:
            matched = self._select(
                original, exhausted=result.exhausted_strict, producer=None
            )
            if matched is not None:
                return matched
        return _Part(original=original, producer=None, reviewer=None)

    def _select(
        self, original: ChainWindow, *, exhausted: list[str], producer: _Proof | None
    ) -> _Part | None:
        """Choose a usable answer before scheduling any missing review."""

        def check(*, answer: ChainAnswer, attempts: int) -> list[AssemblyCheckResult]:
            """Use the same full or partial context on the correction."""

            return check_results(
                attempts=attempts, failures=self.request.checks(answer)
            )

        source, review = self._matching_review(original) or (None, None)
        selected = select_file(
            check=check,
            check_retries=self.inputs.settings.check_retries,
            exhausted_strict=exhausted,
            original=original,
            review=review,
        )
        if selected is None:
            return None
        return _Part(
            original=selected,
            producer=producer,
            reviewer=source.reviewer if source is not None else None,
        )

    def _size(self) -> AssemblyRequestSize:
        """Price only a missing producer or review."""

        return chain_size(
            answer_format=len(json.dumps(ChainAnswer.model_json_schema())),
            job=self._job(),
            prompts=self.request.prompts,
            review=None
            if self.saved is None
            else len(submitted_text(self.saved.original)),
        )

    def _stored(self, source: _Part) -> _Part | None:
        """Recheck an intact producer after matching its actual input."""

        if source.producer is None:
            return None
        producer = matching_producer(
            source.producer.record, parts=self.images, prompt_sha256=self.fingerprint
        )
        original = source.original
        if (
            producer is None
            or producer.target.name != self.request.target.name
            or original.fingerprint != self.fingerprint
        ):
            return None
        checks = check_results(
            attempts=original.attempts,
            failures=mark_kept(
                failures=self.request.checks(original.answer), saved=original.checks
            ),
        )
        return self._select(
            original.model_copy(update={"checks": checks}),
            exhausted=producer.exhausted_strict,
            producer=source.producer,
        )

    def _with_saved(self, *, verify: bool) -> _Call:
        """Prefer a checked window that needs no additional call."""

        best = None
        for source in self.sources:
            part = self._stored(source)
            if part is None:
                continue
            if not verify or part.original.verification is not None:
                return replace(self, saved=part)
            if best is None:
                best = part
        return replace(self, saved=best)


@dataclass(frozen=True)
class _Joined:
    """A finished join, before it is saved.

    ``asked`` tells whether the joiner gave any part of it. ``previous`` lists the
    saved requests that it reuses, or is ``None`` when those are in the file that it
    replaces.
    """

    asked: bool
    file: ChainAnswerFile
    previous: list[ReviewRecord] | None


@dataclass(frozen=True)
class ChainSource:
    """A complete owned file, with a gap for each unproven request."""

    cuts: list[_Bounds]
    file: ChainAnswerFile
    parts: dict[_Bounds, _Part]

    def _fits(self, *, context: ChainContext, inputs: ChainInputs) -> bool:
        """Constrain reuse across changed parent requests to the same target."""

        prior = self.file.inputs
        return (
            bool(self.file.windows)
            and prior.pdf_sha256 == inputs.pdf_sha256
            and prior.model == inputs.model
            and prior.settings == inputs.settings
            and prior.instructions == inputs.instructions
            # Later items can change without changing an earlier window. Comparing them
            # all would pay for every window again.
            and prior.items[:1] == inputs.items[:1]
            and [page.page_index for page in prior.pages] == context.chain.pages
            and any(
                part.producer is not None or part.reviewer is not None
                for part in self.parts.values()
            )
        )


@dataclass
class _InWindows:
    """Advance through overlapping ranges until the next job or a terminal result."""

    context: ChainContext
    images: tuple[PromptImage, ...]
    inputs: ChainInputs
    pending: list[_Bounds]
    sources: tuple[ChainSource, ...]
    verify: bool
    proofs: list[_Proof] = field(default_factory=list)
    units: list[ChainUnit] = field(default_factory=list)
    windows: list[ChainWindow] = field(default_factory=list)

    def _advance(self) -> _Call | None:
        """Prefer a complete replay, then the furthest proven page."""

        paths: list[_InWindows] = [self]
        expanded: set[tuple[int, str]] = set()
        selected = self
        request = None
        while paths:
            path = paths.pop()
            call = path._follow(expanded=expanded, paths=paths)
            if call is None:
                selected, request = path, None
                break
            if request is None or call._progress() > request._progress():
                selected, request = path, call

        self.pending, self.proofs = selected.pending, selected.proofs
        self.units, self.windows = selected.units, selected.windows
        return request

    def _aggregate(self, *, fingerprint: str, fresh: bool) -> ChainAnswerFile:
        """Recheck the complete join and preserve any unresolved window failure."""

        last = self.windows[-1]
        kept = _kept(last)
        answer = ChainAnswer(
            joined=kept.joined,
            reason=" ".join(_kept(w).reason for w in self.windows)
            if kept.joined
            else kept.reason,
            units=self.units if kept.joined else [],
        )
        attempts = sum(w.attempts for w in self.windows)
        failures = mark_kept(
            failures=run_checks(answer=answer, context=self.context),
            # A join that stopped early was never checked as a whole. Its marks would
            # say that the model kept a failure it never saw.
            saved=last.checks
            if last.last_page_index == self.context.chain.pages[-1]
            else (),
        )
        # A local window check can be stricter than the aggregate check.
        # Its terminal failure still prevents copying even on the last page.
        for check in last.checks:
            if not check.passed and not failures.get(check.name):
                failures[check.name] = check.failures
        return _file(
            original=ChainWindow(
                answer=answer,
                attempts=attempts,
                checks=check_results(attempts=attempts, failures=failures),
                fingerprint=fingerprint,
                first_page_index=self.context.chain.pages[0],
                last_page_index=self.context.chain.pages[-1],
                verification=None,
            ),
            inputs=self.inputs,
            source=None if fresh or not self.sources else self.sources[0],
            windows=self.windows,
        )

    def _candidates(self, window: WindowContext) -> tuple[_Part, ...]:
        """Look up the same page range across compatible saved chains."""

        bounds = window.first_page_index, window.last_page_index
        return tuple(s.parts[bounds] for s in self.sources if bounds in s.parts)

    def _copy(self) -> _InWindows:
        """Keep trial windows and live requests separate from the checked plan."""

        return replace(
            self,
            pending=self.pending.copy(),
            proofs=self.proofs.copy(),
            units=self.units.copy(),
            windows=self.windows.copy(),
        )

    def _estimate(self, call: _Call) -> _Forecast:
        """Price each review on the same path used to preview the join."""

        if call.saved is None:
            return _Forecast(windows=None, work=self._unresolved(call))

        # Keep the live plan at the first pending review. The forecast
        # assumes each reviewer keeps the checked proposal.
        windows = self._copy()
        work = []
        while call.saved is not None:
            work.append(call._size())
            windows._keep(call.saved, window=windows._window(windows.pending[0]))
            following = windows._advance()
            if following is None:
                return _Forecast(windows=windows, work=work)
            call = following
        return _Forecast(windows=None, work=work + windows._unresolved(call))

    def _follow(
        self, *, expanded: set[tuple[int, str]], paths: list[_InWindows]
    ) -> _Call | None:
        """Keep checked windows until a request is needed or the join stops."""

        while self.pending:
            # A shorter match can lead to a gap that a longer window covers.
            # Try the other cuts only if the current sequence needs a request.
            cuts = list(self._suffixes())
            if cuts:
                key = self.pending[0][0], prompt_hash(self.units)
                # Two saved splits can offer each other's cuts. Without this record the
                # search would not end.
                if key not in expanded:
                    expanded.add(key)
                    for suffix in reversed(cuts):
                        other = self._copy()
                        other.pending = suffix
                        paths.append(other)

            window = self._window(self.pending[0])
            call = _call(
                images=self._views(self.images),
                inputs=self.inputs,
                last=window.last_page_index,
                request=chain_window_request(
                    window, instructions=self.inputs.instructions
                ),
                sources=self._candidates(window),
            )._with_saved(verify=self.verify)
            part = call.saved
            if part is None or (self.verify and part.original.verification is None):
                return call
            self._keep(part, window=window)
        return None

    async def _forecast(self, *, call: _Call, model: StepModel, parent: Job) -> None:
        """Replace this chain's forecast after a cut or changed carried answer."""

        await model.model.split(
            children=estimate_assembly(
                chains=self._estimate(call).work, config=model.model.config
            ),
            parent=parent,
        )

    def _keep(self, part: _Part, *, window: WindowContext) -> None:
        """Never offer an unchecked or unresolved join to a later window."""

        # The combined file keeps the record of each request that it reuses.
        self.proofs += [p for p in (part.producer, part.reviewer) if p is not None]

        self.pending.pop(0)
        checks = kept_checks(part.original)
        self.windows.append(part.original.model_copy(update={"checks": checks}))
        kept = _kept(part.original)
        if kept.joined:
            self.units = [*window.earlier, *kept.units]
        if not kept.joined or not all(c.passed for c in checks):
            self.pending.clear()

    def _records(self) -> list[ReviewRecord]:
        """List the saved requests behind the windows that were reused."""

        return [proof.record for proof in self.proofs]

    def _suffixes(self) -> Iterator[list[_Bounds]]:
        """Find other recorded cuts starting on the shared boundary page."""

        if len(self.sources) == 1:
            return
        first, last = self.pending[0]
        # Each request already checks every source with the same bounds.
        seen = {last}
        for source in self.sources:
            index = bisect_left(source.cuts, (first, first))
            if index == len(source.cuts):
                continue
            start, end = source.cuts[index]
            if start == first and end not in seen:
                seen.add(end)
                yield source.cuts[index:]

    def _unresolved(self, call: _Call) -> list[AssemblyRequestSize]:
        """Price a missing producer and estimate gaps beyond its unknown output."""

        work = [call._size()]
        # A previously stopped join has no known work past its last
        # window until a replacement lets the chain continue.
        limit = (
            self.sources[0].file.windows[-1].last_page_index if self.sources else None
        )
        for bounds in self.pending[1:]:
            window = self._window(bounds)
            if limit is not None and call.last <= limit < window.last_page_index:
                break
            candidates = self._candidates(window)
            part = next((p for p in candidates if p.producer is not None), None)
            if part is not None and (
                not self.verify or any(p.reviewer is not None for p in candidates)
            ):
                continue
            request = chain_window_request(
                window, instructions=self.inputs.instructions
            )
            job = Job(
                agent=VERIFIER if part is not None else JOINER,
                step="assembly",
                target=request.target,
            )
            size = chain_size(
                answer_format=len(json.dumps(ChainAnswer.model_json_schema())),
                job=job,
                prompts=request.prompts,
                review=len(submitted_text(part.original)) if part is not None else None,
            )
            work.append(size)
        return work

    def _views[T](self, images: Sequence[T]) -> tuple[T, ...]:
        """Select only this window's views in the chain's page order."""

        first, last = self.pending[0]
        return tuple(images[first : last + 1])

    def _window(self, bounds: _Bounds) -> WindowContext:
        """Build the next context from the units actually retained so far."""

        pages = self.context.chain.pages
        first, last = bounds
        return window_context(
            self.context,
            first_page_index=pages[first],
            last_page_index=pages[last],
            so_far=self.units,
        )

    async def complete(
        self,
        *,
        call: _Call,
        fingerprint: str,
        images: Sequence[UprightImage],
        model: StepModel,
    ) -> _Joined:
        """Resolve a gap, replay its suffix and reprice each newly needed job."""

        fresh = False
        while True:
            parent = call._job()
            views = self._views(images)
            part = call.saved
            if part is None:
                with fallback_request(
                    growth=Growth.CHAIN_WINDOWS,
                    reason="Joining a chain window",
                    typical=TYPICAL_CHAIN_OUTPUT_TOKENS,
                ):
                    part = await _produce(call, images=views, model=model)
                if part is None:
                    first, last = self.pending.pop(0)
                    self.pending[:0] = _halves(first=first, last=last)
                else:
                    fresh = True
            if part is not None:
                if self.verify and part.original.verification is None:
                    with fallback_request(
                        growth=Growth.CHAIN_WINDOWS,
                        reason="Reviewing a chain window",
                        typical=TYPICAL_CHAIN_OUTPUT_TOKENS,
                    ):
                        reviewed = await _review(
                            call, images=views, model=model, part=part.original
                        )
                        part = replace(part, original=reviewed)
                self._keep(part, window=self._window(self.pending[0]))

            following = self._advance()
            if following is None:
                await model.model.end_windows(self.context.chain.unit_id)
                return _Joined(
                    asked=fresh,
                    file=self._aggregate(fingerprint=fingerprint, fresh=fresh),
                    previous=self._records(),
                )
            await self._forecast(call=following, model=model, parent=parent)
            call = following


@dataclass(frozen=True)
class _Forecast:
    """The pending jobs and the completed windows if all producers are known."""

    windows: _InWindows | None
    work: list[AssemblyRequestSize]


def _call(
    *,
    images: tuple[PromptImage, ...],
    inputs: ChainInputs,
    last: int,
    request: ChainRequest,
    sources: tuple[_Part, ...],
) -> _Call:
    """Match a request using only the evidence that its agent saw."""

    return _Call(
        fingerprint=chain_prompt(request, images=images, inputs=inputs, review=None),
        images=images,
        inputs=inputs,
        last=last,
        request=request,
        sources=sources,
    )


@dataclass(frozen=True)
class PlannedChain:
    """The checked join or the first job blocking the remaining pages.

    ``asked`` records that the joiner gave an answer for it during this run, even
    when a review opened more windows.
    """

    _call: _Call | None
    _source: ChainSource | None
    _windows: _InWindows | None
    context: ChainContext
    fingerprint: str
    inputs: ChainInputs
    saved: ChainAnswerFile | None
    asked: bool = False
    _on_overflow: tuple[_InWindows, _Call] | None = None

    @cached_property
    def _estimate(self) -> _Forecast:
        """Share the checked sequence between sizing and the document preview."""

        call = self._call
        if call is None:
            return _Forecast(windows=None, work=[])
        if self._windows is None:
            return _Forecast(windows=None, work=[call._size()])
        return self._windows._estimate(call)

    async def _finish(
        self, *, images: Sequence[UprightImage], model: StepModel, verify: bool
    ) -> _Joined:
        """Finish a full request or resume the verified prefix of a split chain."""

        call = self._call
        if call is None:
            raise RuntimeError("Expected a pending chain.")
        if self._windows is not None:
            windows = self._windows._copy()
            return await windows.complete(
                call=call, fingerprint=self.fingerprint, images=images, model=model
            )

        selected = call.saved
        if selected is None:
            selected = await _produce(call, images=images, model=model)
        if selected is None:
            if self._on_overflow is not None:
                checked, first = self._on_overflow
                windows = checked._copy()
            else:
                windows = _InWindows(
                    context=self.context,
                    images=call.images,
                    inputs=self.inputs,
                    pending=_halves(first=0, last=len(images) - 1),
                    sources=(),
                    verify=verify,
                )
                first = windows._advance()
                if first is None:
                    raise RuntimeError("Missing first window.")
            await windows._forecast(call=first, model=model, parent=call._job())
            return await windows.complete(
                call=first, fingerprint=self.fingerprint, images=images, model=model
            )

        part = selected.original
        file = _file(
            inputs=self.inputs,
            original=part,
            source=self._source if call.saved else None,
            windows=[],
        )
        if verify and part.verification is None:
            # Save the paid join first. If its review fails, the next run asks only for
            # the review.
            if call.saved is None:
                self._save(file, hold=True, model=model, previous=None)
            part = await _review(call, images=images, model=model, part=part)
            file = file.model_copy(update={"verification": part.verification})
        return _Joined(asked=call.saved is None, file=file, previous=None)

    def _prefer(self, other: PlannedChain) -> PlannedChain:
        """Compare proven progress across whole and split joins."""

        if self._call is None:
            return self
        if other._call is None or other._call._progress() > self._call._progress():
            return other

        # If both need a producer from the first page, try the whole
        # request first. A later window can still match after a new prefix.
        if (
            self._windows is None
            and self._call.saved is None
            and self._on_overflow is None
            and other._windows is not None
        ):
            return replace(self, _on_overflow=(other._windows, other._call))
        return self

    def _save(
        self,
        file: ChainAnswerFile,
        *,
        hold: bool,
        model: StepModel,
        previous: Sequence[ReviewRecord] | None,
    ) -> str:
        """Save the chain's answer with the requests behind it, and return its name."""

        return save_answer(
            file,
            completed=model.model.completed,
            folder=model.model.folder,
            hold=hold,
            label=self.context.chain.unit_id,
            previous=previous,
            step=model.step,
        )

    @property
    def asks_joiner(self) -> bool:
        """Whether a producer is pending."""

        return self._call is not None and self._call.saved is None

    async def join(
        self, *, images: Sequence[UprightImage], model: StepModel, verify: bool
    ) -> PlannedChain:
        """Join the chain, and save its answer once every review is in."""

        joined = await self._finish(images=images, model=model, verify=verify)
        name = self._save(
            joined.file, hold=False, model=model, previous=joined.previous
        )
        logger.info("Assembly: wrote {name}", name=name)
        return PlannedChain(
            _call=None,
            _source=None,
            _windows=None,
            asked=joined.asked,
            context=self.context,
            fingerprint=self.fingerprint,
            inputs=self.inputs,
            saved=joined.file,
        )

    @property
    def kept(self) -> ChainAnswerFile | None:
        """The saved file, when it still holds the answer or the one under review."""

        file, windows = self.preview, self._windows
        if self._call is not None and windows is not None:
            windows = self._estimate.windows
        if self._source is None or self._source.file != file:
            return None
        # A file proves only the windows whose requests it records itself.
        if windows is not None and any(
            proof.parent != self.fingerprint for proof in windows.proofs
        ):
            return None
        return file

    @cached_property
    def preview(self) -> ChainAnswerFile | None:
        """Size dependent work assuming each pending review keeps its proposal."""

        call = self._call
        if call is None:
            return self.saved
        if self._windows is None:
            if call.saved is None:
                return None
            return _file(
                inputs=self.inputs,
                original=call.saved.original,
                source=self._source,
                windows=[],
            )

        windows = self._estimate.windows
        if windows is None:
            return None
        return windows._aggregate(fingerprint=self.fingerprint, fresh=False)

    def save(self, folder: OutputFolder) -> None:
        """Save the joined answer after a change that needed no request."""

        if self.saved is None:
            raise RuntimeError("Expected a joined chain.")
        save_answer(
            self.saved,
            completed={},
            folder=folder,
            label=self.context.chain.unit_id,
            previous=None if self._windows is None else self._windows._records(),
            step="assembly",
        )

    @property
    def windowed(self) -> bool:
        """Whether the chain has a recorded split into windows."""

        return self._windows is not None

    @property
    def work(self) -> list[AssemblyRequestSize]:
        """Pair the known work with its current sizes in dispatch order."""

        return self._estimate.work


def _checked_chain(
    *,
    candidates: Sequence[ChainSource],
    context: ChainContext,
    source: ChainSource | None,
    verify: bool,
    whole: _Call,
) -> PlannedChain:
    """Stop at the first unknown result, including a required review."""

    inputs = whole.inputs
    windows = None
    saved = None
    if source is not None and source.file.windows:
        windows = _InWindows(
            context=context,
            images=whole.images,
            inputs=inputs,
            pending=list(source.cuts),
            sources=(
                source,
                *(s for s in candidates if s is not source and s.file.windows),
            ),
            verify=verify,
        )
        call = windows._advance()
        if call is None:
            saved = windows._aggregate(fingerprint=whole.fingerprint, fresh=False)
    else:
        if source is not None:
            whole = replace(whole, sources=tuple(source.parts.values()))._with_saved(
                verify=verify
            )
        call = whole
        if whole.saved is not None and (
            not verify or whole.saved.original.verification is not None
        ):
            saved = _file(
                inputs=inputs, original=whole.saved.original, source=source, windows=[]
            )
            call = None
    return PlannedChain(
        _call=call,
        _source=source,
        _windows=windows,
        context=context,
        fingerprint=whole.fingerprint,
        inputs=inputs,
        saved=saved,
    )


def _cuts(file: ChainAnswerFile) -> list[_Bounds]:
    """Recreate the binary cuts, including the suffix after an early stop."""

    if not file.windows:
        return []
    pages = [page.page_index for page in file.inputs.pages]
    if len(pages) <= WINDOW_PAGES:
        raise ValueError("The chain is too short for overlapping windows.")
    cuts = _halves(first=0, last=len(pages) - 1)
    for index, saved in enumerate(file.windows):
        while index < len(cuts):
            first, last = cuts[index]
            if (pages[first], pages[last]) == (
                saved.first_page_index,
                saved.last_page_index,
            ):
                break
            if last - first < WINDOW_PAGES or pages[last] <= saved.last_page_index:
                raise ValueError("Unexpected chain window bounds.")
            cuts[index : index + 1] = _halves(first=first, last=last)
        else:
            raise ValueError("Unexpected extra chain window.")
    return cuts


def _file(
    *,
    inputs: ChainInputs,
    original: ChainWindow,
    source: ChainSource | None,
    windows: list[ChainWindow],
) -> ChainAnswerFile:
    """Preserve the producer's response time during local changes and reviews."""

    return ChainAnswerFile(
        answer=original.answer,
        answered_at=source.file.answered_at if source else datetime.now(UTC),
        attempts=original.attempts,
        checks=original.checks,
        fingerprint=original.fingerprint,
        inputs=inputs,
        kind="chain",
        pydelity_version=source.file.pydelity_version
        if source
        else version("pydelity"),
        schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        verification=original.verification,
        windows=windows,
    )


def _halves(*, first: int, last: int) -> list[_Bounds]:
    """Share exactly the boundary page between the two requests."""

    middle = (first + last + 1) // 2
    return [(first, middle), (middle, last)]


def _kept(part: ChainWindow) -> ChainAnswer:
    """Use a correction only after its current checks passed."""

    review = part.verification
    if (
        review is not None
        and review.correction_applied
        and review.verdict.corrected is not None
    ):
        return review.verdict.corrected
    return part.answer


def _parts(
    file: ChainAnswerFile, *, records: Sequence[ReviewRecord | None]
) -> dict[_Bounds, _Part]:
    """Align the producer and optional review with each original submission."""

    pages = file.inputs.pages
    windows = file.windows or [
        ChainWindow(
            answer=file.answer,
            attempts=file.attempts,
            checks=file.checks,
            fingerprint=file.fingerprint,
            first_page_index=pages[0].page_index,
            last_page_index=pages[-1].page_index,
            verification=file.verification,
        )
    ]
    proofs = [
        _Proof(parent=file.fingerprint, record=record) if record is not None else None
        for record in records
    ]
    found = {}
    position = 0
    for window in windows:
        reviewed = window.verification is not None
        found[window.first_page_index, window.last_page_index] = _Part(
            original=window,
            producer=proofs[position],
            reviewer=proofs[position + 1] if reviewed else None,
        )
        position += 1 + int(reviewed)
    return found


async def _produce(
    call: _Call, *, images: Sequence[UprightImage], model: StepModel
) -> _Part | None:
    """Allow a shorter request only for a confirmed context overflow."""

    try:
        result = await ask_chain(call.request, images=images, model=model)
    except ProviderError as error:
        cut_in_two(error, about=call.request.about, model=model, pages=len(images))
        return None
    part = call._record(result)
    if part.original.verification is not None:
        await model.model.reuse_review(call.request.target)
    return part


async def _review(
    call: _Call, *, images: Sequence[UprightImage], model: StepModel, part: ChainWindow
) -> ChainWindow:
    """Review the selected submission with all its current check failures."""

    review = await review_chain(
        call.request, answer=part.answer, images=images, model=model
    )
    return part.model_copy(update={"verification": review})


@dataclass(frozen=True)
class PlannedDocumentAnswer[RequestT: DocumentRequest, FileT: _DocumentFile]:
    """A request about the whole document, with its saved answer when one can be reused.

    Attributes
    ----------
    request
        The request, and what its answer is checked against.
    saved
        The checked original and any matching review, or ``None`` when the agent is to
        be asked.
    sources
        The saved answer files whose requests are proven, by fingerprint.
    """

    request: RequestT
    sources: Mapping[str, Submission[FileT]]
    saved: FileT | None = None
    _review_key: str | None = None

    def _records(self) -> list[ReviewRecord]:
        """List the saved requests behind the answer and the review it keeps."""

        records = []
        if self.saved is not None:
            source = self.sources.get(self.saved.fingerprint)
            records.append(None if source is None else source.producer)
        if self._review_key is not None:
            records.append(self.sources[self._review_key].reviewer)
        return [record for record in records if record is not None]

    def _select(
        self, *, exhausted: list[str], original: FileT
    ) -> PlannedDocumentAnswer[RequestT, FileT] | None:
        """Check a correction independently of the original's own retries."""

        request = self.request

        def check(
            *, answer: BaseModel, attempts: int
        ) -> Sequence[AssemblyCheckResult | SchemaCheckResult]:
            """Check the correction against the same document."""

            return request.results(
                request.checks(answer, correction=True), attempts=attempts
            )

        retries = original.inputs.settings.check_retries
        key, review = matching_document_review(
            check_retries=retries,
            original=original,
            prompt=lambda as_text: request.prompt(
                as_text=as_text, review=submitted_text(original)
            ),
            sources=self.sources,
        )
        file = select_file(
            check=check,
            check_retries=retries,
            exhausted_strict=exhausted,
            original=original,
            review=review,
        )
        if file is None:
            return None
        return replace(
            self, _review_key=None if file.verification is None else key, saved=file
        )

    @property
    def kept(self) -> FileT | None:
        """The saved file, when it still holds the selected answer and review."""

        if self.saved is None:
            return None
        source = self.sources.get(self.saved.fingerprint)
        if (
            source is None
            or source.file != self.saved
            or not all(source.records)
            or self._review_key not in (None, self.saved.fingerprint)
        ):
            return None
        return self.saved

    @property
    def name(self) -> str:
        """The saved answer's file name, or the name for an answer to the PDF."""

        key = (
            self.request.prompt(as_text=False, review=None)
            if self.saved is None
            else self.saved.fingerprint
        )
        return answer_file_name(fingerprint=key, kind=self.request.kind)

    def pending(self, *, verify: bool) -> bool:
        """Tell whether the answer, or the review the step requires, is missing."""

        return self.saved is None or (verify and self.saved.verification is None)

    def plan_write(self, folder: OutputFolder) -> None:
        """Check where the answer goes before anything is sent."""

        folder.plan_write(f"{self.request.step}/{self.name}")

    def save(self, folder: OutputFolder) -> None:
        """Save the selected answer after a change that needed no request."""

        if self.saved is None:
            raise RuntimeError("Expected an answer about the document.")
        save_answer(
            self.saved,
            completed={},
            folder=folder,
            previous=self._records(),
            step=self.request.step,
        )

    def size(self, *, answered: bool) -> AssemblyRequestSize:
        """Measure the request with the PDF, or the review of the saved answer.

        Parameters
        ----------
        answered
            Whether only the saved answer's review is left.

        Returns
        -------
        AssemblyRequestSize
            The request's size, with every page of the PDF.
        """

        request = self.request
        instructions, texts = request.messages(as_text=False, review=None)
        answer_format = json.dumps(request.answer_type.model_json_schema())
        return AssemblyRequestSize(
            answered=answered,
            chars=len(instructions) + sum(map(len, texts)) + len(answer_format),
            images=0,
            job=Job(agent=request.agent, step=request.step),
            pdf_pages=request.page_count,
            review_chars=len(submitted_text(self.saved))
            if answered and self.saved is not None
            else None,
        )

    def stored(self, *, verify: bool) -> PlannedDocumentAnswer[RequestT, FileT]:
        """Prefer a complete selection over an answer awaiting its review."""

        request = self.request
        pending = None
        for as_text in (False, True) if self.sources else ():
            key = request.prompt(as_text=as_text, review=None)
            source = self.sources.get(key)
            if source is None:
                continue
            file = source.file
            producer = matching_producer(source.producer, prompt_sha256=key)
            if producer is None or file.inputs != request.request_inputs(
                as_text=as_text
            ):
                continue
            failures = mark_kept(
                failures=request.checks(file.answer), saved=file.checks
            )
            checks = request.results(failures, attempts=file.attempts)
            plan = self._select(
                exhausted=producer.exhausted_strict,
                original=file.model_copy(update={"checks": checks}),
            )
            if plan is None:
                continue
            if not plan.pending(verify=verify):
                return plan
            pending = pending or plan
        return pending or self

    async def write(  # noqa: PLR0913 - how to ask and the PDF
        self,
        *,
        ask: Callable[..., Awaitable[Accepted[Any, Any]]],
        config: Config,
        model: StepModel,
        on_attached: Callable[[PdfTransport], None],
        pdf: PdfInfo,
        verify: bool,
    ) -> PlannedDocumentAnswer[RequestT, FileT]:
        """Ask for the answer unless it is saved, and save it with its review.

        An answer from the text form of the request is saved with the text form's
        inputs.

        Parameters
        ----------
        ask
            Sends the request.
        config
            The run's settings.
        model
            The step's model and settings.
        on_attached
            Called with how the request carries the PDF, each time the PDF is
            attached.
        pdf
            The PDF.
        verify
            Whether the step's verifier is on.

        Returns
        -------
        PlannedDocumentAnswer
            The request, with the new or reviewed answer file as ``saved``.

        Raises
        ------
        AssemblyError
            If the new answer cannot be selected, or a request gives none. Each step
            raises its own error.
        """

        request = self.request
        planned = self
        file = self.saved
        if file is None:
            accepted = await ask(
                request, config=config, model=model, on_attached=on_attached, pdf=pdf
            )
            as_text = accepted.as_text
            selected = self._select(
                exhausted=accepted.exhausted_strict,
                original=accepted.file(
                    request.file_type,
                    fingerprint=request.prompt(as_text=as_text, review=None),
                    inputs=request.request_inputs(as_text=as_text),
                    kind=request.kind,
                    results=request.results,
                    schema_version=request.schema_version,
                ),
            )
            if selected is None or selected.saved is None:
                raise for_display(
                    ERROR_TYPES[model.step](f"Cannot validate the new {request.noun}.")
                )
            planned, file = selected, selected.saved

        async def review(file: FileT) -> FileT:
            """Ask the verifier about the answer with the same document."""

            verification = await request.review(
                file, config=config, model=model, on_attached=on_attached, pdf=pdf
            )
            return file.model_copy(update={"verification": verification})

        file = await save_reviewed(
            file,
            fresh=self.saved is None,
            model=model,
            previous=planned._records(),
            review=review,
            target=JobTarget(),
            verify=verify,
        )
        return replace(planned, saved=file)


def chain_sources(folder: OutputFolder, *, quiet: bool) -> dict[str, ChainSource]:
    """Read only owned, intact aggregates, including suspended candidates."""

    found = {}
    for saved in saved_assembly_answers(
        folder=folder, model_type=ChainAnswerFile, quiet=quiet
    ):
        file = saved.file
        try:
            cuts = _cuts(file)
        except ValueError:
            continue
        found[file.fingerprint] = ChainSource(
            cuts=cuts, file=file, parts=_parts(file, records=saved.records)
        )
    return found


def kept_checks(
    part: ChainAnswerFile | ChainWindow | OutlineAnswerFile,
) -> list[AssemblyCheckResult]:
    """Return the checks of the answer in use.

    Parameters
    ----------
    part
        A saved answer about a chain, a window of it or the outline.

    Returns
    -------
    list[AssemblyCheckResult]
        The correction's checks, which all passed, if the correction was applied.
        Otherwise, the original answer's checks.
    """

    review = part.verification
    if review is not None and review.correction_applied:
        return check_results(
            attempts=review.attempts, failures={c.name: [] for c in part.checks}
        )
    return part.checks


def plan_chain(
    context: ChainContext,
    *,
    images: tuple[PromptImage, ...],
    inputs: ChainInputs,
    sources: dict[str, ChainSource],
    verify: bool,
) -> PlannedChain:
    """Prefer a proven result, then the longest usable ordered prefix."""

    request = whole_chain_request(context, instructions=inputs.instructions)
    whole = _call(
        images=images,
        inputs=inputs,
        last=context.chain.pages[-1],
        request=request,
        sources=(),
    )
    current = sources.get(whole.fingerprint)
    candidates = [current] if current is not None else []
    candidates.extend(
        source
        for source in sources.values()
        if source is not current and source._fits(context=context, inputs=inputs)
    )
    best = None
    for source in candidates:
        plan = _checked_chain(
            candidates=candidates,
            context=context,
            source=source,
            verify=verify,
            whole=whole,
        )
        best = plan if best is None else best._prefer(plan)
        if best.saved is not None:
            return best
    return best or _checked_chain(
        candidates=candidates,
        context=context,
        source=None,
        verify=verify,
        whole=whole,
    )


def saved_assembly_answers[FileT: (ChainAnswerFile, OutlineAnswerFile)](
    *, folder: OutputFolder, model_type: type[FileT], quiet: bool
) -> Iterator[Submission[FileT]]:
    """Yield compatible chain or outline answers in filename order.

    Keep gaps in each answer's request history. The caller checks the chain's
    window boundaries or indexes the outline by fingerprint.

    Parameters
    ----------
    folder
        The output folder.
    model_type
        Which answers to read.
    quiet
        Whether to skip the warning about a damaged file.

    Yields
    ------
    Submission[FileT]
        Each answer file whose requests are proven and whose prompts are current.
    """

    chains = model_type is ChainAnswerFile
    # Only the joiner's requests carry images, which depend on what a page shows.
    visibility = page_visibility_sha256() if chains else None
    kind = "chain" if chains else "outline"
    for name in folder.answers(folder="assembly", kind=kind):
        found = prove_requests(
            folder.saved(name, model_type=model_type), visibility_sha256=visibility
        )
        if found is None:
            if not quiet and folder.damaged(name):
                warn(
                    f"Cannot validate {Path(name).name}. Asking for its answer again.",
                    code="damaged_output",
                    details={"file": name},
                )
            continue
        if found.file.inputs.prompt_version == PROMPT_VERSION:
            yield found
