"""The survey step: reuse ``pdf_survey.json``, or ask the model and write a new one.

A valid ``pdf_survey.json`` whose fingerprint matches the survey's inputs is reused
unless ``overwrite`` is set, or the survey's verifier is on and no verifier reviewed
the saved survey. Otherwise the model surveys the PDF and, when the verifier is on,
the verifier reviews its accepted answer. Python builds the profile from the kept
answer: the verifier's correction when it passes every check, else the model's
answer. It adds the ``other`` label, merges the languages, and converts region boxes
to points.

When the request with the whole PDF is longer than the model's context window, the
PDF is surveyed in page ranges in reading order, each request carrying a PDF of only
its pages and the survey of the earlier ranges. A range whose request is still too
long is cut in two. Each range's answer joins the survey with its regions and page
ranges on its own pages only, and the failures about any it gives on other pages
are listed for review. When the verifier is on, it reviews each range's answer before
the next range is asked. When only the verifier's request is too long, about the
whole PDF or a range, the accepted answer is cut into page ranges that the verifier
reviews in order, and the answer is not asked for again.
"""

# Standard Library
import json

from collections.abc import Callable, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass, field, replace
from functools import partial
from pathlib import Path

# Third Party Library
from loguru import logger

# Package Library
from pydelity.config.schemas import Config, is_language_tag, standard_language_tag
from pydelity.costs.budget import (
    TYPICAL_OUTPUT_TOKENS,
    TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS,
    _progress_cost,
    _survey_estimate,
    _SurveyRequestSize,
)
from pydelity.costs.schemas import StepEstimate, _Growth, _Job, _JobTarget, _RangeTarget
from pydelity.errors import ProviderError
from pydelity.extracting.rendering import PdfWorker
from pydelity.pipeline import current as publication
from pydelity.providers.ledger_model import LedgerModel, _fallback
from pydelity.providers.profiles import PdfTransport
from pydelity.providers.uploads import PdfAttachment
from pydelity.review import CheckFailure, ReviewIssue, SurveyCheckName, SurveyHintName
from pydelity.schema_versions import SURVEY_SCHEMA_VERSION
from pydelity.surveying.facts import _same_survey_source, range_facts, summarize
from pydelity.surveying.llm import (
    SURVEYOR,
    VERIFIER,
    ModelSurvey,
    ModelVerdict,
    SurveyRequest,
    SurveyStep,
    ask_model,
    ask_verifier,
    attach,
)
from pydelity.surveying.prompts import (
    PROMPT_VERSION,
    survey_pdf,
    survey_range,
    verify_survey,
)
from pydelity.surveying.schemas import (
    CheckResult,
    Direction,
    DirectionRange,
    Facts,
    ItemKind,
    ItemRole,
    Label,
    PageNumberingRange,
    PdfFacts,
    PdfSurvey,
    Profile,
    Proposal,
    Region,
    RotationRange,
    SurveyAnswer,
    SurveyInputs,
    SurveyOriginal,
    SurveyProblem,
    SurveyRange,
    SurveySettings,
    SurveyVerdict,
    SurveyVerification,
    WritingDirection,
)
from pydelity.surveying.validators import (
    PageSpan,
    check_results,
    compare_with_hints,
    hint_issues,
    hint_results,
    review_issues,
    run_checks,
    run_range_checks,
)
from pydelity.utils.answers import (
    _Checks,
    _matching_review,
    _reviewed_answer,
    _select_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, write_model_atomic
from pydelity.utils.fingerprints import _Producer, _Review, prompt_hash
from pydelity.utils.pdf import PdfInfo, PdfRange, cut_pages
from pydelity.utils.prompts import PromptPair
from pydelity.utils.visibility import _visibility_sha256

# The label for content that no other label fits, which every profile has.
_OTHER_LABEL = Label(
    description="Content that no other label fits.",
    kinds=list(ItemKind),
    name="other",
    role=ItemRole.BODY,
)

# The checks that bound a range answer's regions and page ranges to its pages. Their
# failures on a range's kept answer are listed for review, since only the range's own
# pages join the survey.
_PAGE_TIED_CHECKS: tuple[SurveyCheckName, ...] = (
    "regions",
    "rotation",
    "page_numbering",
    "writing_direction",
)

# First and last page indexes, with the accepted original for a review only.
type _Cut = tuple[int, int, SurveyOriginal | None]

# The survey's file name in the output folder.
SURVEY_FILE_NAME = "pdf_survey.json"


@dataclass(frozen=True)
class _Context:
    """The inputs needed for a replay, including when the PDF is unavailable."""

    facts: PdfFacts
    inputs: SurveyInputs

    @classmethod
    def _from_step(cls, step: SurveyStep) -> "_Context":
        """Use the same settings as live requests."""

        return cls(
            facts=step.facts, inputs=survey_inputs(config=step.config, facts=step.facts)
        )


class _InRanges:
    """A survey, or the verifier's review of one, made in page ranges in order.

    Each accepted range adds an entry to ``ranges`` and joins its kept answer to the
    survey so far, which the next range carries forward.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF.
    """

    def __init__(self, step: SurveyStep) -> None:
        """Start with no range asked."""

        self.originals: list[_Original] = []
        self.ranges: list[SurveyRange] = []
        self.so_far: SurveyAnswer | None = None
        self.step = step
        self.surveyor_attempts = 0
        self.transport: PdfTransport | None = None

    def _estimate(
        self,
        *,
        earlier: SurveyAnswer | None,
        pending: Sequence[_Cut],
        first_review: _SurveyRequestSize | None = None,
    ) -> StepEstimate:
        """Price the outstanding cuts using the latest available answer."""

        step = self.step
        context = _Context._from_step(step)
        requests = [] if first_review is None else [first_review]
        for start, end, reviewed in pending:
            request = _range_text(
                context,
                cut_through=None if reviewed is None else reviewed.last_page_index,
                earlier=earlier,
                first=start,
                last=end,
            )
            target = _RangeTarget(first=start, last=end)
            if reviewed is not None:
                answer = _clipped_proposal(
                    reviewed, earlier=earlier, first=start, last=end
                )
                size = _review_size(
                    answer=answer,
                    config=step.config,
                    job=_Job(agent=VERIFIER, step="survey", target=target),
                    page_count=end - start + 1,
                    request=request,
                )
                # Until a correction arrives, carry this clipped proposal
                # into the next review and any later producer prompts.
                earlier = _joined(earlier=earlier, answer=answer, first=start)
            else:
                size = _producer_size(
                    config=step.config,
                    job=_Job(agent=SURVEYOR, step="survey", target=target),
                    page_count=end - start + 1,
                    request=request,
                    verify=step.config.verify_survey,
                )
            requests.append(size)
        return _survey_estimate(config=step.config, requests=requests, split=True)

    def _keep(
        self,
        kept: "_KeptAnswer",
        *,
        original: SurveyOriginal,
        pages: PdfRange,
        request: SurveyRequest,
        transport: PdfTransport,
    ) -> None:
        """Record a range's kept answer and join its pages to the survey so far.

        The range's checks run on the answer as kept. Its regions, rotation, page
        numbering and writing-direction ranges on pages outside the range are left
        out of the survey so far, and the failures that say so stay in the range's
        checks.

        Parameters
        ----------
        kept
            The range's kept answer and the verifier's review of it.
        original
            The surveyor answer that supplied these pages before review.
        pages
            The range's pages.
        request
            The range's request, for its checks.
        transport
            How the range's last request carried its PDF.
        """

        self.ranges.append(
            _range_result(
                first=pages.first,
                kept=kept,
                last=pages.last,
                request=request,
                saved=original.checks,
            )
        )
        self.so_far = _join_part(
            self.so_far, first=pages.first, kept=kept, last=pages.last
        )
        self.transport = transport

    def _review_answer(
        self, reviewed: SurveyOriginal, *, first: int, last: int
    ) -> SurveyAnswer:
        """Cut an accepted answer using the earlier ranges kept so far."""

        return _clipped_proposal(reviewed, earlier=self.so_far, first=first, last=last)

    async def _split(
        self,
        *,
        first: int,
        last: int,
        reviewed: SurveyOriginal | None,
        review_targets: Sequence[_JobTarget] = (),
    ) -> list[_Cut]:
        """Price both ranges with the context available before the first answer."""

        step = self.step
        inputs = _Context._from_step(step).inputs
        parent = _Job(
            agent=SURVEYOR if reviewed is None else VERIFIER,
            step="survey",
            target=_pages_target(first=first, inputs=inputs, last=last),
        )
        halves = [(start, end, reviewed) for start, end in _halves(first, last)]
        await step.model._split(
            children=self._estimate(earlier=self.so_far, pending=halves),
            parent=parent,
            review_targets=review_targets,
        )
        return halves

    async def each(
        self,
        *,
        first: int,
        last: int,
        reviewed: SurveyOriginal | None = None,
        review_targets: Sequence[_JobTarget] = (),
    ) -> None:
        """Ask about pages ``first`` to ``last`` in two ranges, cutting any too long.

        The pages are cut in two, the first half taking the extra page, and each
        half is asked in order. A range whose request is longer than the model's
        context window is cut in two the same way, and its halves are asked in its
        place.

        Parameters
        ----------
        first
            The first page.
        last
            The last page, inclusive, after ``first``.
        reviewed
            An accepted answer when only the verifier needs smaller ranges.
        review_targets
            Pending reviews of the producer replaced by the first cut.

        Raises
        ------
        ProviderError
            If a request about one page is too long.
        """

        step = self.step
        pending = await self._split(
            first=first, last=last, review_targets=review_targets, reviewed=reviewed
        )
        while pending:
            start, end, original = pending.pop(0)
            pages = await _cut_range(self.step, first=start, last=end)
            error = (
                await self.survey(pages=pages, pending=pending)
                if original is None
                else await self.review(pages=pages, reviewed=original)
            )
            if error is None:
                if pending:
                    await step.model._reprice_ranges(
                        self._estimate(earlier=self.so_far, pending=pending)
                    )
                continue
            if start == end:
                raise _cannot_cut(error) from error
            logger.info(
                "{name}: the request about {pages} is too long for the survey model, "
                "{setting}, so those pages are cut in two",
                name=step.pdf.name,
                pages=pages.label,
                setting=step.config.survey_model.setting,
            )
            pending[:0] = await self._split(first=start, last=end, reviewed=original)

    def outcome(self, *, attempts: int) -> "_Outcome":
        """Return the survey so far as the survey's kept answer.

        Parameters
        ----------
        attempts
            How many answers the surveyor gave.

        Returns
        -------
        _Outcome
            Every range's kept answer joined, with each range's entry.

        Raises
        ------
        RuntimeError
            If no range was asked.
        """

        if self.so_far is None or self.transport is None:
            raise RuntimeError("the survey asked about no page range")
        return _Outcome(
            answer=self.so_far,
            attempts=attempts,
            originals=self.originals,
            ranges=self.ranges,
            transport=self.transport,
            verification=None,
        )

    async def review(
        self, pages: PdfRange, *, reviewed: SurveyOriginal
    ) -> ProviderError | None:
        """Have the verifier review the range's part of a larger accepted answer.

        The range's answer is the larger answer's regions, rotation, page numbering
        and writing-direction ranges on its pages, with the other fields of the
        larger answer for its first range, and of the survey so far after that.

        Parameters
        ----------
        pages
            The range's pages, cut from the PDF.
        reviewed
            The accepted answer the range is cut from, and the pages it covers.

        Returns
        -------
        ProviderError | None
            The provider's error when the verifier's request was too long, or
            ``None`` when the range's answer was kept.

        Raises
        ------
        ProviderError
            If a request fails for another reason.
        SurveyError
            If the verifier gives no usable verdict.
        """

        step = self.step
        logger.info(
            "{name}: the verifier reviews the survey of {pages}",
            name=step.pdf.name,
            pages=pages.label,
        )
        answer = self._review_answer(reviewed, first=pages.first, last=pages.last)
        request = _range_request(
            step, cut_through=reviewed.last_page_index, earlier=self.so_far, pages=pages
        )
        attachment = await attach(pdf=pages, step=step)
        try:
            with _range_fallback(pages=pages, review=True):
                verified = await ask_verifier(
                    answer=answer, attachment=attachment, request=request, step=step
                )
        except ProviderError as error:
            if not error.context_window_exceeded:
                raise
            return error
        self._keep(
            _kept_answer(answer=answer, attempts=reviewed.attempts, verified=verified),
            original=reviewed,
            pages=pages,
            request=request,
            transport=verified.attachment.transport,
        )
        return None

    async def survey(
        self, pages: PdfRange, *, pending: list[_Cut]
    ) -> ProviderError | None:
        """Survey the range, and have the verifier review it when it is on.

        When the verifier's request about the range is too long, the verifier
        reviews the range's accepted answer in two halves the same way.

        Parameters
        ----------
        pages
            The range's pages, cut from the PDF.
        pending
            Later ranges whose prices depend on this answer. If the verifier
            needs smaller ranges, its reviews go first.

        Returns
        -------
        ProviderError | None
            The error for a survey request that was too long, or ``None`` when
            the answer was kept or queued for review.

        Raises
        ------
        ProviderError
            If a request fails for another reason, or a verifier's request about one
            page is too long.
        SurveyError
            If the model or the verifier gives no usable answer.
        """

        step = self.step
        logger.info("{name}: surveying {pages}", name=step.pdf.name, pages=pages.label)
        request = _range_request(
            step, cut_through=None, earlier=self.so_far, pages=pages
        )
        try:
            with _range_fallback(pages=pages, review=False):
                surveyed = await ask_model(request=request, step=step)
        except ProviderError as error:
            if not error.context_window_exceeded:
                raise
            return error
        original = _original(
            first=pages.first, last=pages.last, step=step, surveyed=surveyed
        )
        self.originals.append(original)
        self.surveyor_attempts += surveyed.attempts
        proposed = _kept_answer(
            answer=surveyed.answer, attempts=surveyed.attempts, verified=None
        )
        if not step.config.verify_survey:
            self._keep(
                proposed,
                original=original.record,
                pages=pages,
                request=request,
                transport=surveyed.attachment.transport,
            )
            return None

        # Price the submitted proposal and the ranges it can affect before
        # review. A kept correction can change the later prices again.
        review = _review_size(
            answer=surveyed.answer,
            config=step.config,
            job=_Job(
                agent=VERIFIER,
                step="survey",
                target=_RangeTarget(first=pages.first, last=pages.last),
            ),
            page_count=pages.last - pages.first + 1,
            request=request,
        )
        await step.model._reprice_ranges(
            self._estimate(
                earlier=_join_part(
                    earlier=self.so_far,
                    first=pages.first,
                    kept=proposed,
                    last=pages.last,
                ),
                first_review=review,
                pending=pending,
            )
        )
        try:
            with _range_fallback(pages=pages, review=True):
                verified = await ask_verifier(
                    answer=surveyed.answer,
                    attachment=surveyed.attachment,
                    request=request,
                    step=step,
                )
        except ProviderError as error:
            _raise_unless_cut(error, first=pages.first, last=pages.last)
            logger.info(
                "{name}: the verifier's request about {pages} is too long for the "
                "survey model, {setting}, so the verifier reviews that range's answer "
                "in two halves",
                name=step.pdf.name,
                pages=pages.label,
                setting=step.config.survey_model.setting,
            )
            pending[:0] = await self._split(
                first=pages.first, last=pages.last, reviewed=original.record
            )
            return None
        self._keep(
            _kept_answer(
                answer=surveyed.answer, attempts=surveyed.attempts, verified=verified
            ),
            original=original.record,
            pages=pages,
            request=request,
            transport=verified.attachment.transport,
        )
        return None


@dataclass(frozen=True)
class _KeptAnswer:
    """The answer the survey keeps, and the verifier's review of the survey.

    Attributes
    ----------
    answer
        The survey's answer, or the verifier's correction when it was kept.
    attempts
        How many answers the model that gave it gave.
    verification
        The verifier's review, or ``None`` when no verifier ran.
    """

    answer: SurveyAnswer
    attempts: int
    verification: SurveyVerification | None


@dataclass(frozen=True)
class _Original:
    """A surveyor decision without the PDF attachment.

    Attributes
    ----------
    exhausted_strict
        Strict failures kept at the retry limit, one digest per occurrence.
    record
        The submission, bounds and checks that belong in the survey file.
    """

    exhausted_strict: list[str]
    record: SurveyOriginal


@dataclass(frozen=True)
class _Outcome:
    """The answer a survey keeps, and how it was reached.

    Attributes
    ----------
    answer
        The kept answer: of the whole PDF, or every range's joined.
    attempts
        How many answers the model that gave it gave, or for a survey in ranges, how
        many answers the surveyor gave.
    originals
        One decision per surveyor request, even when only the review split.
    ranges
        Each range of pages asked about or reviewed on its own; empty when every
        request carried the whole PDF.
    transport
        How the last request carried the PDF.
    verification
        The verifier's review of the whole PDF's answer, or ``None``.
    """

    answer: SurveyAnswer
    attempts: int
    originals: list[_Original]
    ranges: list[SurveyRange]
    transport: PdfTransport
    verification: SurveyVerification | None


@dataclass
class _Part:
    """A whole review or the review of a clipped proposal."""

    first: int
    last: int
    proof: _Review | None
    review: SurveyVerification | None
    fresh: bool = False

    def _current(
        self, *, answer: SurveyAnswer, context: _Context, request: SurveyRequest
    ) -> SurveyVerification | None:
        """Check what the verifier saw before considering its verdict."""

        if self.fresh:
            return self.review
        inputs = context.inputs
        found = _matching_review(
            answer=answer,
            check_retries=inputs.settings.check_retries,
            matches=lambda record, _review: request._matches(
                answer=answer,
                bounds=_bounds(first=self.first, inputs=inputs, last=self.last),
                inputs=inputs,
                record=record,
            ),
            sources=[(self, self.proof, self.review)],
        )
        return None if found is None else found[1]


@dataclass(frozen=True)
class _Pending:
    """One outstanding invocation, before cutting or uploading a PDF."""

    earlier: SurveyAnswer | None
    part: _Part | None
    proposal: SurveyAnswer | None
    request: SurveyRequest
    unit: "_Unit"

    def _pages(self) -> tuple[int, int]:
        """Use the producer's bounds unless the review has its own."""

        if self.part is not None:
            return self.part.first, self.part.last
        original = self.unit.original
        return original.first_page_index, original.last_page_index

    def job(self, inputs: SurveyInputs) -> _Job:
        """Use the same target as live PDF requests."""

        first, last = self._pages()
        return _Job(
            agent=SURVEYOR if self.part is None else VERIFIER,
            step="survey",
            target=_pages_target(first=first, inputs=inputs, last=last),
        )


@dataclass(frozen=True)
class _Replayed:
    """Keep the selected answer and any outstanding work for this prefix."""

    checks: list[CheckResult]
    earlier: SurveyAnswer | None
    kept: _KeptAnswer
    pending: list[_Pending]
    ranges: list[SurveyRange]


@dataclass
class _Unit:
    """One original and the reviews made from it, in page order."""

    original: SurveyOriginal
    parts: list[_Part]
    proof: _Producer | None
    cached: _Replayed | None = field(default=None, repr=False)
    fresh: list[str] | None = None

    def _exhausted(
        self, *, context: _Context, request: SurveyRequest
    ) -> list[str] | None:
        """Trust only the terminal ruling on a matching producer request."""

        if self.fresh is not None:
            return self.fresh
        original = self.original
        if self.proof is None or not request._matches(
            answer=None,
            bounds=_bounds(
                first=original.first_page_index,
                inputs=context.inputs,
                last=original.last_page_index,
            ),
            inputs=context.inputs,
            record=self.proof,
        ):
            return None
        return self.proof.exhausted_strict

    def _proposals(
        self, *, context: _Context, earlier: SurveyAnswer | None, request: SurveyRequest
    ) -> list[tuple[_Pending, _KeptAnswer]]:
        """Rebuild each proposal in order, carrying only the kept earlier fields."""

        reviewed: list[tuple[_Pending, _KeptAnswer]] = []
        for part in self.parts:
            if len(self.parts) > 1:
                request = _range_text(
                    context,
                    cut_through=self.original.last_page_index,
                    earlier=earlier,
                    first=part.first,
                    last=part.last,
                )
                answer = _clipped_proposal(
                    self.original, earlier=earlier, first=part.first, last=part.last
                )
            else:
                answer = self.original.answer
            job = _Pending(
                earlier=earlier, part=part, proposal=answer, request=request, unit=self
            )
            current = part._current(answer=answer, context=context, request=request)
            kept = _checked_review(
                answer=answer,
                attempts=self.original.attempts,
                check_retries=context.inputs.settings.check_retries,
                request=request,
                review=current,
            )
            reviewed.append((job, kept))
            if len(self.parts) > 1:
                earlier = _join_part(
                    earlier, first=part.first, kept=kept, last=part.last
                )
        return reviewed

    def _unreviewed(self) -> bool:
        """Repeat an untouched producer when review is first enabled."""

        return self.fresh is None and all(part.review is None for part in self.parts)

    def replay(
        self, *, context: _Context, earlier: SurveyAnswer | None, verify: bool
    ) -> _Replayed:
        """Recheck the producer before using any of its ranges or corrections."""

        if self.cached is not None and self.cached.earlier == earlier:
            return self.cached
        original = self.original
        first, last = original.first_page_index, original.last_page_index
        whole = _bounds(first=first, inputs=context.inputs, last=last) is None
        request = (
            _whole_request(context)
            if whole
            else _range_text(
                context, cut_through=None, earlier=earlier, first=first, last=last
            )
        )
        exhausted = self._exhausted(context=context, request=request)
        check = _checker(request)
        selected = (
            None
            if exhausted is None
            else _select_answer(
                check=check,
                check_retries=context.inputs.settings.check_retries,
                checks=check(answer=original.answer, attempts=original.attempts),
                exhausted_strict=exhausted,
                original=original,
                review=None,
            )
        )
        # New findings describe this replay. Keep the surveyor's actual
        # retry decisions with the submitted original.
        checks = [
            CheckResult.model_validate(item)
            for item in (() if selected is None else selected.checks)
        ]
        proposals = self._proposals(context=context, earlier=earlier, request=request)
        replace_original = exhausted is None or (
            selected is None and not _corrected(proposals, request=request)
        )
        if verify and self._unreviewed():
            replace_original = True
        pending = []
        if replace_original:
            pending.append(
                _Pending(
                    earlier=earlier,
                    part=None,
                    proposal=None,
                    request=request,
                    unit=self,
                )
            )
        if verify:
            pending.extend(
                job
                for job, kept in proposals
                if replace_original or kept.verification is None
            )
        if (
            not verify
            and len(proposals) > 1
            and all(kept.verification is None for _, kept in proposals)
        ):
            # With no retained review, return to the producer's actual bounds.
            proposals = [
                (
                    _Pending(
                        earlier=earlier,
                        part=None,
                        proposal=None,
                        request=request,
                        unit=self,
                    ),
                    _KeptAnswer(
                        answer=original.answer,
                        attempts=original.attempts,
                        verification=None,
                    ),
                )
            ]
        kept, ranges = _combine(
            attempts=original.attempts,
            checks=checks,
            earlier=earlier,
            proposals=proposals,
            ranged=not whole or len(proposals) > 1,
        )
        self.cached = _Replayed(
            checks=checks,
            earlier=earlier,
            kept=kept,
            pending=pending,
            ranges=ranges,
        )
        return self.cached


@dataclass
class _SurveyPlan:
    """Replay an intact survey and keep its unfinished requests in order."""

    context: _Context
    source: Path | None
    units: list[_Unit]
    verify: bool
    pending: list[_Pending] = field(default_factory=list)
    result: PdfSurvey | None = None
    transport: PdfTransport | None = None
    pages: PdfRange | None = field(default=None, repr=False)

    def _can_split_later(self) -> bool:
        """Check saved ranges that a new answer or correction can invalidate."""

        if not self.pending:
            return False
        job = self.pending[0]
        _, last = job._pages()
        return any(last < part.first < part.last for part in job.unit.parts) or any(
            last < unit.original.first_page_index < unit.original.last_page_index
            for unit in self.units
        )

    def estimate(self, config: Config) -> StepEstimate:
        """Use a typical answer when a pending survey and review cover one range."""

        # Split reviews use their own clipped proposals even when the producer
        # needs to run again. Pair only a single review of the entire unit.
        reviews = {
            job._pages(): job.unit
            for job in self.pending
            if job.part is not None and len(job.unit.parts) == 1
        }
        paired = {
            job._pages(): job.unit
            for job in self.pending
            if job.part is None and reviews.get(job._pages()) is job.unit
        }
        requests = []
        for job in self.pending:
            first, last = job._pages()
            together = paired.get((first, last)) is job.unit
            if job.proposal is None:
                size = _producer_size(
                    config=config,
                    job=job.job(self.context.inputs),
                    page_count=last - first + 1,
                    request=job.request,
                    verify=together,
                )
            elif together:
                continue
            else:
                size = _review_size(
                    answer=job.proposal,
                    config=config,
                    job=job.job(self.context.inputs),
                    page_count=last - first + 1,
                    request=job.request,
                )
            requests.append(size)
        estimate = _survey_estimate(config=config, requests=requests, split=True)
        if self._can_split_later():
            return estimate._conditional([_Growth.SURVEY_RANGES], verify=self.verify)
        return estimate

    def forecast_inputs(self) -> list[tuple[_Job, SurveyAnswer | None]]:
        """Keep each job with the earlier answer used to price its request."""

        return [(job.job(self.context.inputs), job.earlier) for job in self.pending]

    def replay(self) -> None:
        """Only an entirely settled selection can supply the saved profile."""

        earlier = None
        originals = []
        ranges = []
        self.pending = []
        self.result = None
        for unit in self.units:
            item = unit.replay(
                context=self.context, earlier=earlier, verify=self.verify
            )
            originals.append(unit.original)
            self.pending.extend(item.pending)
            ranges.extend(item.ranges)
            earlier = item.kept.answer
        if self.pending or earlier is None:
            return
        attempts = (
            sum(original.attempts for original in originals)
            if ranges
            else item.kept.attempts
        )
        self.result = _build_survey(
            answer=earlier,
            attempts=attempts,
            facts=self.context.facts,
            inputs=self.context.inputs,
            originals=originals,
            ranges=ranges,
            saved=_merged_checks(ranges) if ranges else item.checks,
            verification=None if ranges else item.kept.verification,
        )


def _accepted(verification: SurveyVerification | None) -> bool:
    """Tell whether the verifier passed an answer or its correction was kept.

    Parameters
    ----------
    verification
        The verifier's review, or ``None``.

    Returns
    -------
    bool
        Whether the hint differences on the answer stay out of the review list.
    """

    return verification is not None and (
        verification.verdict.passed or verification.correction_applied
    )


def _bounds(*, first: int, inputs: SurveyInputs, last: int) -> tuple[int, int] | None:
    """Use the original PDF for a request about every page."""

    return None if first == 0 and last == inputs.page_count - 1 else (first, last)


def _build_survey(  # noqa: PLR0913 - the kept answer, its reviews and the settings
    *,
    answer: SurveyAnswer,
    attempts: int,
    facts: PdfFacts,
    inputs: SurveyInputs,
    originals: list[SurveyOriginal],
    ranges: list[SurveyRange],
    saved: Sequence[CheckResult],
    verification: SurveyVerification | None,
) -> PdfSurvey:
    """Build the profile, proposal, comparisons and issues from the kept answers."""

    failures = mark_kept(
        failures=run_checks(answer=answer, facts=facts.facts),
        review=verification,
        saved=saved,
    )
    checks = check_results(attempts=attempts, failures=failures)
    differences = compare_with_hints(answer, facts.facts)
    hints = hint_results(differences)
    issues = review_issues(checks)
    issues += _range_issues(ranges, listed=issues)
    issues += _review_list(hints=differences, ranges=ranges, verification=verification)
    labels = _labels(answer)
    return PdfSurvey(
        checks=checks,
        facts=facts.facts,
        fingerprint=survey_fingerprint(inputs),
        hints=hints,
        inputs=inputs,
        issues=issues,
        originals=originals,
        profile=Profile(
            continuation_notes=answer.continuation_notes,
            labels=labels,
            languages=_languages(answer, inputs.languages),
            page_numbering=answer.page_numbering,
            rotation=answer.rotation,
            start_markers=answer.start_markers,
            writing_direction=answer.writing_direction,
        ),
        proposal=Proposal(
            artifacts=answer.artifacts,
            non_artifact_lines=answer.non_artifact_lines,
            notes=answer.notes,
            regions=_regions(answer=answer, facts=facts.facts, labels=labels),
        ),
        ranges=ranges,
        schema_version=SURVEY_SCHEMA_VERSION,
        verification=verification,
    )


def _cannot_cut(error: ProviderError) -> ProviderError:
    """Say that a request about one page is too long, so it cannot be cut further.

    Parameters
    ----------
    error
        The provider's rejection of the request.

    Returns
    -------
    ProviderError
        A copy of ``error`` whose message ends with what to do.
    """

    return ProviderError(
        f"{error._diagnostic} One page is the smallest range the survey can send. Set "
        "model to a model with a larger context window.",
        context_window_exceeded=True,
        model=error.model,
        provider=error.provider,
        provider_message=error.provider_message,
        status_code=error.status_code,
        temporary=error.temporary,
        upload_error=error.upload_error,
    )._for_display()


def _checked_review(
    *,
    answer: SurveyAnswer,
    attempts: int,
    check_retries: int,
    request: SurveyRequest,
    review: SurveyVerification | None,
) -> _KeptAnswer:
    """Check the whole submitted correction before clipping any of its fields."""

    if review is None:
        return _KeptAnswer(answer=answer, attempts=attempts, verification=None)
    current, chosen = _reviewed_answer(
        check=_checker(request),
        check_retries=check_retries,
        eligible=True,
        names=tuple(request.checks(answer)),
        review=review,
    )
    if not isinstance(current, SurveyVerification):
        raise ValueError("Invalid survey verification.")
    if chosen is not None:
        return _KeptAnswer(
            answer=chosen.answer, attempts=current.attempts, verification=current
        )
    return _KeptAnswer(answer=answer, attempts=attempts, verification=current)


def _checker(request: SurveyRequest) -> _Checks[SurveyAnswer]:
    """Apply the live checks to the original or a proposed correction."""

    def check(*, answer: SurveyAnswer, attempts: int) -> list[CheckResult]:
        """Both answers must pass the same checks."""

        return check_results(request.checks(answer), attempts=attempts)

    return check


def _clipped[RangeT: (DirectionRange, PageNumberingRange, RotationRange)](
    ranges: Sequence[RangeT], *, first: int, last: int
) -> list[RangeT]:
    """Cut page ranges to the pages from ``first`` to ``last``.

    Parameters
    ----------
    ranges
        The answer's rotation, page numbering or writing-direction ranges.
    first
        The first page to keep.
    last
        The last page to keep, inclusive.

    Returns
    -------
    list[RangeT]
        Each range that covers one of the pages, cut to them, the rest of its fields
        kept.
    """

    return [
        page_range.model_copy(
            update={
                "first_page_index": max(page_range.first_page_index, first),
                "last_page_index": min(page_range.last_page_index, last),
            }
        )
        for page_range in ranges
        if page_range.first_page_index <= last and page_range.last_page_index >= first
    ]


def _clipped_proposal(
    original: SurveyOriginal, *, earlier: SurveyAnswer | None, first: int, last: int
) -> SurveyAnswer:
    """Carry the earlier kept fields only after the first cut of an original."""

    carried = (
        original.answer
        if earlier is None or first == original.first_page_index
        else earlier
    )
    return _range_answer(original.answer, carried=carried, first=first, last=last)


def _combine(
    *,
    attempts: int,
    checks: Sequence[CheckResult],
    earlier: SurveyAnswer | None,
    proposals: list[tuple[_Pending, _KeptAnswer]],
    ranged: bool,
) -> tuple[_KeptAnswer, list[SurveyRange]]:
    """Join kept pages in order and list any failures outside each cut."""

    if not ranged:
        return proposals[0][1], []
    ranges = []
    for job, kept in proposals:
        first, last = job._pages()
        ranges.append(
            _range_result(
                first=first,
                kept=kept,
                last=last,
                request=job.request,
                saved=checks,
            )
        )
        earlier = _join_part(earlier, first=first, kept=kept, last=last)
    if earlier is None:
        raise ValueError("Missing survey ranges.")
    return _KeptAnswer(answer=earlier, attempts=attempts, verification=None), ranges


def _corrected(
    proposals: list[tuple[_Pending, _KeptAnswer]], *, request: SurveyRequest
) -> bool:
    """Skip a refresh only when corrections replace the entire original."""

    answer = None
    for job, kept in proposals:
        if kept.verification is None or not kept.verification.correction_applied:
            return False
        first, _ = job._pages()
        answer = _joined(answer, kept.answer, first=first)
    return answer is not None and not any(request.checks(answer).values())


def _current_survey(
    *, facts: PdfFacts, records: Sequence[_Review], survey: PdfSurvey
) -> bool:
    """Inspect a published selection without a PDF, credentials or a new request."""

    if not _same_survey_source(facts=facts, survey=survey):
        return False
    context = _Context(facts=facts, inputs=survey.inputs)
    if (
        survey.inputs.prompt_version != PROMPT_VERSION
        or survey.inputs.prompt_sha256 != prompt_hash(_whole_request(context).prompts)
    ):
        return False
    plan = _SurveyPlan(
        context=context,
        source=None,
        units=_units(records=records, survey=survey),
        verify=False,
    )
    plan.replay()
    return plan.result == survey


def _describe(survey: PdfSurvey) -> str:
    """Describe a survey's labels, languages, rotation and review issues on one line.

    Parameters
    ----------
    survey
        The survey.

    Returns
    -------
    str
        Counts of labels, languages and issues, with any page rotations.
    """

    profile = survey.profile
    rotation = (
        ", ".join(
            f"pages {turn.first_page_index}-{turn.last_page_index} by {turn.degrees} "
            "degrees"
            for turn in profile.rotation
        )
        or "none"
    )
    issues = len(survey.issues)
    return (
        f"{len(profile.labels)} labels, {len(profile.languages)} languages, "
        f"rotation {rotation}, {issues} review issue{'' if issues == 1 else 's'}"
    )


def _directions(
    ranges: Sequence[DirectionRange],
    *,
    default: Direction,
    first: int,
    last: int,
    new_default: Direction,
) -> list[DirectionRange]:
    """Keep the writing direction of pages whose default direction changes.

    Parameters
    ----------
    ranges
        The direction ranges the pages were given.
    default
        The default direction the pages were given.
    first
        The first page.
    last
        The last page, inclusive.
    new_default
        The default direction the pages now take.

    Returns
    -------
    list[DirectionRange]
        A range in ``default`` for each run of the pages that no range covers, or no
        range when the default stays the same.
    """

    if default == new_default:
        return []
    return [
        DirectionRange(direction=default, first_page_index=start, last_page_index=end)
        for start, end in _uncovered(ranges, first=first, last=last)
    ]


async def _cut_range(step: SurveyStep, *, first: int, last: int) -> PdfRange:
    """Cut pages ``first`` to ``last``, inclusive, into a PDF of their own.

    Parameters
    ----------
    step
        The survey's PDF and the worker that has it open.
    first
        The first page (0-based).
    last
        The last page, inclusive.

    Returns
    -------
    PdfRange
        The pages, in memory.
    """

    return await step.worker.call(
        partial(
            cut_pages,
            first=first,
            last=last,
            snapshot=step.worker._snapshot,
            source=step.pdf,
        )
    )


async def _dispatch(
    job: _Pending,
    *,
    attachment: PdfAttachment | None,
    plan: _SurveyPlan,
    step: SurveyStep,
) -> PdfAttachment | None:
    """Resolve only the first outstanding job, then reconsider its dependents."""

    first, last = job._pages()
    request = job.request
    if _bounds(first=first, inputs=plan.context.inputs, last=last):
        if plan.pages is None or (first, last) != (plan.pages.first, plan.pages.last):
            plan.pages = await _cut_range(step, first=first, last=last)
            attachment = None
        request = replace(request, pages=plan.pages)
    job.unit.cached = None
    try:
        if job.part is None:
            result = await ask_model(step, request=request)
            original = _original(first=first, last=last, step=step, surveyed=result)
            job.unit.original = original.record
            job.unit.fresh = original.exhausted_strict
            return result.attachment
        if job.proposal is None:
            raise RuntimeError("The review has no submitted proposal.")
        if attachment is None:
            attachment = await attach(pdf=request.pdf(step), step=step)
        verified = await ask_verifier(
            step, answer=job.proposal, attachment=attachment, request=request
        )
        kept = _kept_answer(
            answer=job.proposal, attempts=job.unit.original.attempts, verified=verified
        )
        job.part.review = kept.verification
        job.part.fresh = True
        return verified.attachment
    except ProviderError as error:
        _raise_unless_cut(error, first=first, last=last)
    await _split_pending(job, plan=plan, step=step)
    return None


async def _finish_survey(
    plan: _SurveyPlan, *, step: SurveyStep
) -> tuple[PdfSurvey, PdfTransport]:
    """Replan later ranges from the selected result before another send."""

    attachment = None
    transport: PdfTransport | None = None
    while plan.pending:
        previous = plan.forecast_inputs()
        job = plan.pending[0]
        attachment = await _dispatch(job, attachment=attachment, plan=plan, step=step)
        transport = attachment.transport if attachment is not None else plan.transport
        plan.replay()
        # A new producer supplies the review proposal. A correction can
        # change a later prompt even when its page bounds stay the same.
        if plan.pending and (
            job.part is None or plan.forecast_inputs() != previous[1:]
        ):
            await step.model._plan(
                estimate=plan.estimate(step.config),
                reason="Rechecking the remaining survey requests after an answer",
            )
    if plan.result is None or transport is None:
        raise RuntimeError("No completed survey.")
    return plan.result, transport


def _halves(first: int, last: int) -> list[tuple[int, int]]:
    """Cut pages in two, the first half taking the extra page.

    Parameters
    ----------
    first
        The first page.
    last
        The last page, inclusive, after ``first``.

    Returns
    -------
    list[tuple[int, int]]
        The halves' first and last pages, in order.

    Examples
    --------
    >>> _halves(0, 4)
    [(0, 2), (3, 4)]
    >>> _halves(6, 7)
    [(6, 6), (7, 7)]
    """

    middle = first + (last - first) // 2
    return [(first, middle), (middle + 1, last)]


def _join_part(
    earlier: SurveyAnswer | None, *, first: int, kept: _KeptAnswer, last: int
) -> SurveyAnswer:
    """Keep only this part's page fields when carrying its global choices."""

    own = _range_answer(kept.answer, carried=kept.answer, first=first, last=last)
    return _joined(earlier, own, first=first)


def _joined(
    earlier: SurveyAnswer | None, answer: SurveyAnswer, *, first: int
) -> SurveyAnswer:
    """Join a range's answer to the survey of the earlier ranges.

    Parameters
    ----------
    earlier
        The survey of the pages before the range, or ``None`` for the first range.
    answer
        The range's answer.
    first
        The range's first page.

    Returns
    -------
    SurveyAnswer
        The earlier regions, rotation, page numbering and writing-direction ranges,
        then the range's, with the range's other fields. An earlier page whose
        direction came from the earlier default, when the range's default differs,
        gets a direction range that keeps it.
    """

    if earlier is None:
        return answer
    before = earlier.writing_direction
    direction = answer.writing_direction
    ranges = [
        *before.ranges,
        *_directions(
            before.ranges,
            default=before.default,
            first=0,
            last=first - 1,
            new_default=direction.default,
        ),
        *direction.ranges,
    ]
    return answer.model_copy(
        update={
            "page_numbering": [*earlier.page_numbering, *answer.page_numbering],
            "regions": [*earlier.regions, *answer.regions],
            "rotation": [*earlier.rotation, *answer.rotation],
            "writing_direction": WritingDirection(
                default=direction.default,
                ranges=sorted(ranges, key=lambda found: found.first_page_index),
            ),
        }
    )


def _kept_answer(
    *, answer: SurveyAnswer, attempts: int, verified: ModelVerdict | None
) -> _KeptAnswer:
    """Apply the verifier's verdict, keeping its correction when it passes every check.

    Parameters
    ----------
    answer
        The answer the verifier reviewed.
    attempts
        How many answers the surveyor gave.
    verified
        The verifier's verdict on it, or ``None`` when no verifier ran.

    Returns
    -------
    _KeptAnswer
        The correction, when the verdict has one that passes every check, and
        otherwise the reviewed answer, with the verifier's review when one ran.
    """

    if verified is None:
        return _KeptAnswer(answer=answer, attempts=attempts, verification=None)

    corrected = verified.verdict.corrected
    correction_failures = verified.correction_failures
    if (
        corrected is not None
        and correction_failures is not None
        and not any(correction_failures.values())
    ):
        return _KeptAnswer(
            answer=corrected,
            attempts=verified.attempts,
            verification=SurveyVerification(
                attempts=verified.attempts,
                correction_applied=True,
                correction_failures=[],
                verdict=verified.verdict,
            ),
        )

    rejected = []
    if correction_failures is not None:
        results = check_results(correction_failures, attempts=verified.attempts)
        rejected = [result for result in results if not result.passed]
    return _KeptAnswer(
        answer=answer,
        attempts=attempts,
        verification=SurveyVerification(
            attempts=verified.attempts,
            correction_applied=False,
            correction_failures=rejected,
            verdict=verified.verdict,
        ),
    )


def _labels(answer: SurveyAnswer) -> list[Label]:
    """Build the profile's labels from the model's, with ``other`` last.

    A label with an empty name, or whose name an earlier label already uses regardless
    of case, is left out, and so is a model-made ``other``. A label without kinds may
    be given to every kind. Check C1 reports each of these as a review issue.

    Parameters
    ----------
    answer
        The accepted answer.

    Returns
    -------
    list[Label]
        The labels, names trimmed, each kind listed once.
    """

    labels = []
    seen = {_OTHER_LABEL.name}
    for label in answer.labels:
        name = label.name.strip()
        if not name or name.casefold() in seen:
            continue
        seen.add(name.casefold())
        kinds = list(dict.fromkeys(label.kinds)) or list(ItemKind)
        labels.append(label.model_copy(update={"kinds": kinds, "name": name}))
    return [*labels, _OTHER_LABEL]


def _languages(answer: SurveyAnswer, user_languages: list[str]) -> list[str]:
    """Merge the user's languages with the model's, all in standard form.

    Parameters
    ----------
    answer
        The accepted answer.
    user_languages
        The user's languages, already in standard form.

    Returns
    -------
    list[str]
        The user's languages, then the model's valid tags not already listed. Tags
        that check C7 rejects are left out.
    """

    languages = list(user_languages)
    for tag in answer.languages:
        if not is_language_tag(tag):
            continue
        standard = standard_language_tag(tag)
        if standard not in languages:
            languages.append(standard)
    return languages


def _length(
    prompts: PromptPair, *, schema: type[SurveyAnswer] | type[SurveyVerdict]
) -> int:
    """Count all the prompt text and the agent's answer schema."""

    return (
        len(prompts.system_message)
        + len(prompts.user_message)
        + len(json.dumps(schema.model_json_schema()))
    )


def _merged_checks(ranges: Sequence[SurveyRange]) -> list[CheckResult]:
    """Use each range's page checks and the last range's carried fields."""

    return [
        check
        for part in ranges
        for check in part.checks
        if part is ranges[-1] or check.name in _PAGE_TIED_CHECKS
    ]


def _original(
    *, first: int, last: int, step: SurveyStep, surveyed: ModelSurvey
) -> _Original:
    """Keep one surveyor answer before any review can split its pages."""

    record = SurveyOriginal(
        answer=surveyed.answer,
        attempts=surveyed.attempts,
        checks=check_results(attempts=surveyed.attempts, failures=surveyed.failures),
        first_page_index=first,
        last_page_index=last,
    ).model_copy(deep=True)
    return _Original(exhausted_strict=surveyed.exhausted_strict, record=record)


def _pages_target(*, first: int, inputs: SurveyInputs, last: int) -> _JobTarget:
    """Tell a request about some pages from one about the original PDF."""

    if _bounds(first=first, inputs=inputs, last=last) is None:
        return _JobTarget()
    return _RangeTarget(first=first, last=last)


def _producer_size(
    *, config: Config, job: _Job, page_count: int, request: SurveyRequest, verify: bool
) -> _SurveyRequestSize:
    """Use a typical answer for a review paired with its pending producer."""

    if verify:
        producer, reviewer = _prompt_lengths(config=config, prompts=request.prompts)
    else:
        producer = _length(prompts=request.prompts, schema=SurveyAnswer)
        reviewer = None
    return _SurveyRequestSize(
        _job=job, page_count=page_count, prompt_chars=producer, verifier_chars=reviewer
    )


def _prompt_lengths(prompts: PromptPair, *, config: Config) -> tuple[int, int]:
    """Measure both prompts before the surveyor has supplied an answer."""

    shown = SurveyAnswer(
        artifacts=[],
        continuation_notes=[],
        labels=[],
        languages=[],
        non_artifact_lines=[],
        notes=[],
        page_numbering=[],
        regions=[],
        rotation=[],
        start_markers=[],
        writing_direction=WritingDirection(default="ltr", ranges=[]),
    )
    verifier = verify_survey(
        answer=shown,
        differences={},
        failures={},
        instructions=config.advanced.survey.instructions,
        survey_message=prompts.user_message,
    )
    return _length(prompts, schema=SurveyAnswer), _length(
        verifier, schema=SurveyVerdict
    )


def _raise_unless_cut(error: ProviderError, *, first: int, last: int) -> None:
    """Raise a request's error unless the request was too long and can be cut in two.

    Parameters
    ----------
    error
        The error of a request about pages ``first`` to ``last``.
    first
        The request's first page.
    last
        The request's last page, inclusive.

    Raises
    ------
    ProviderError
        ``error``, unless the request was longer than the model's context window,
        and then for a request about one page, `_cannot_cut`'s.
    """

    if not error.context_window_exceeded:
        raise error
    if first == last:
        raise _cannot_cut(error) from error


def _range_answer(
    answer: SurveyAnswer, *, carried: SurveyAnswer, first: int, last: int
) -> SurveyAnswer:
    """Cut a range's answer out of an answer that may cover other pages.

    Parameters
    ----------
    answer
        The answer: about the whole PDF, a larger range, or the range itself with
        page-tied fields that may lie outside it.
    carried
        The answer whose fields that describe the whole document the range takes:
        the survey so far, or ``answer`` itself.
    first
        The range's first page.
    last
        The range's last page, inclusive.

    Returns
    -------
    SurveyAnswer
        ``carried`` with the regions, rotation, page numbering and writing-direction
        ranges of ``answer`` on the range's pages. A page whose direction came from
        the default of ``answer``, when it differs from that of ``carried``, gets a
        direction range that keeps it.
    """

    direction = answer.writing_direction
    default = carried.writing_direction.default
    ranges = _clipped(direction.ranges, first=first, last=last)
    ranges += _directions(
        ranges,
        default=direction.default,
        first=first,
        last=last,
        new_default=default,
    )
    return carried.model_copy(
        update={
            "page_numbering": _clipped(answer.page_numbering, first=first, last=last),
            "regions": [
                region
                for region in answer.regions
                if first <= region.page_index <= last
            ],
            "rotation": _clipped(answer.rotation, first=first, last=last),
            "writing_direction": WritingDirection(
                default=default,
                ranges=sorted(ranges, key=lambda found: found.first_page_index),
            ),
        }
    )


def _range_fallback(*, pages: PdfRange, review: bool) -> AbstractContextManager[None]:
    """Price only new cuts. Saved ranges already have jobs in the survey plan."""

    return _fallback(
        growth=_Growth.SURVEY_RANGES,
        reason=f"Survey of {pages.label}",
        typical=(
            TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS if review else TYPICAL_OUTPUT_TOKENS
        ),
    )


def _range_issues(
    ranges: Sequence[SurveyRange], *, listed: Sequence[ReviewIssue]
) -> list[ReviewIssue]:
    """List the failures of the ranges' regions and page ranges for review.

    Parameters
    ----------
    ranges
        Each range asked about or reviewed on its own.
    listed
        The issues already on the review list.

    Returns
    -------
    list[ReviewIssue]
        Each failure of a range's regions, rotation, page numbering and
        writing-direction checks on its kept answer, such as a region on a page
        outside the range, that is not listed yet. Only the range's own pages join
        the survey, so the checks on the joined answer do not find these.
    """

    found: list[ReviewIssue] = []
    for entry in ranges:
        results = [
            result for result in entry.checks if result.name in _PAGE_TIED_CHECKS
        ]
        found += [
            issue
            for issue in review_issues(results)
            if issue not in listed and issue not in found
        ]
    return found


def _range_prompts(
    context: _Context,
    *,
    cut_through: int | None,
    earlier: SurveyAnswer | None,
    first: int,
    last: int,
) -> tuple[Facts, PromptPair]:
    """Build the range's facts and prompt before the PDF attachment is needed."""

    inputs, facts = context.inputs, context.facts.facts
    page_count = len(facts.pages)
    lines_through = last if cut_through is None else cut_through
    measured = range_facts(facts, first=first, last=last, lines_through=lines_through)
    return measured, survey_range(
        facts_summary=summarize(measured),
        first=first,
        instructions=inputs.instructions,
        languages=inputs.languages,
        last=last,
        lines_through=lines_through,
        page_count=page_count,
        repeated_lines=measured.repeated_lines,
        so_far=earlier if cut_through is None else None,
    )


def _range_request(
    step: SurveyStep,
    *,
    cut_through: int | None,
    earlier: SurveyAnswer | None,
    pages: PdfRange,
) -> SurveyRequest:
    """Build a request about a range of pages, with its text, checks and hints.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF.
    cut_through
        For a range the verifier reviews, cut from a larger accepted answer, the
        last page that answer covers; ``None`` for a range the surveyor is asked
        about. That answer accounts for the repeated lines up to its last page, so
        the request lists them, and its text leaves out the survey so far, which
        the answer holds.
    earlier
        The survey of the pages before the range, or ``None`` for the first range.
    pages
        The range's pages, cut from the PDF.

    Returns
    -------
    SurveyRequest
        The request. Its checks bound the answer's page-tied fields to the range and
        check its other fields on the survey so far with it, and its hints compare
        the range's pages.
    """

    request = _range_text(
        _Context._from_step(step),
        cut_through=cut_through,
        earlier=earlier,
        first=pages.first,
        last=pages.last,
    )
    return replace(request, pages=pages)


def _range_result(
    *,
    first: int,
    kept: _KeptAnswer,
    last: int,
    request: SurveyRequest,
    saved: Sequence[CheckResult],
) -> SurveyRange:
    """Record checks on the full kept answer before joining its own pages."""

    failures = mark_kept(
        failures=request.checks(kept.answer),
        review=kept.verification,
        saved=saved,
    )
    return SurveyRange(
        attempts=kept.attempts,
        checks=check_results(failures, attempts=kept.attempts),
        first_page_index=first,
        last_page_index=last,
        verification=kept.verification,
    )


def _range_text(
    context: _Context,
    *,
    cut_through: int | None,
    earlier: SurveyAnswer | None,
    first: int,
    last: int,
) -> SurveyRequest:
    """Build the actual range prompt and checks before any PDF cut."""

    measured, prompts = _range_prompts(
        context, cut_through=cut_through, earlier=earlier, first=first, last=last
    )
    page_count = context.inputs.page_count
    span = PageSpan(first=first, last=last, page_count=page_count)

    def checks(answer: SurveyAnswer) -> dict[SurveyCheckName, list[CheckFailure]]:
        """Run the range's checks on an answer or a correction."""

        return run_range_checks(
            answer,
            facts=measured,
            so_far=_joined(earlier, answer, first=first),
            span=span,
        )

    def hints(answer: SurveyAnswer) -> dict[SurveyHintName, list[CheckFailure]]:
        """Compare an answer with the hints on the range's pages."""

        return compare_with_hints(answer, measured, page_count=page_count)

    return SurveyRequest(checks=checks, hints=hints, pages=None, prompts=prompts)


def _regions(
    *, answer: SurveyAnswer, facts: Facts, labels: list[Label]
) -> list[Region]:
    """Convert the answer's region boxes from page fractions to points.

    A region on a page the PDF does not have is left out, since its box cannot be
    converted; check C2 reports it. A region's label takes the spelling of the
    profile label it names regardless of case.

    Parameters
    ----------
    answer
        The accepted answer.
    facts
        The measured facts, for each displayed page's size.
    labels
        The profile's labels.

    Returns
    -------
    list[Region]
        The regions, with boxes in points rounded to 0.01.
    """

    names = {label.name.casefold(): label.name for label in labels}
    regions = []
    for region in answer.regions:
        if not 0 <= region.page_index < len(facts.pages):
            continue
        page = facts.pages[region.page_index]
        box = region.bbox
        regions.append(
            Region(
                bbox=(
                    round(box.x0 * page.width_pt, 2),
                    round(box.y0 * page.height_pt, 2),
                    round(box.x1 * page.width_pt, 2),
                    round(box.y1 * page.height_pt, 2),
                ),
                label=names.get(region.label.strip().casefold(), region.label),
                note=region.note,
                page_index=region.page_index,
            )
        )
    return regions


async def _review_in_ranges(step: SurveyStep, *, original: _Original) -> _Outcome:
    """Have the verifier review the whole PDF's answer in page ranges in order.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF.
    original
        The surveyor's original answer and decision for the whole PDF.

    Returns
    -------
    _Outcome
        Every range's kept answer joined, with each range's entry.
    """

    last = step.pdf.page_count - 1
    in_ranges = _InRanges(step)
    in_ranges.originals.append(original)
    await in_ranges.each(first=0, last=last, reviewed=original.record)
    return in_ranges.outcome(attempts=original.record.attempts)


def _review_list(
    *,
    hints: dict[SurveyHintName, list[CheckFailure]],
    ranges: Sequence[SurveyRange],
    verification: SurveyVerification | None,
) -> list[ReviewIssue]:
    """List the hint differences and the verifier's problems the review list shows.

    Parameters
    ----------
    hints
        Each hint's differences on the kept answer.
    ranges
        Each range asked about or reviewed on its own.
    verification
        The verifier's review of the whole PDF's answer, or ``None``.

    Returns
    -------
    list[ReviewIssue]
        Each hint difference, unless the verifier passed the answer or its
        correction was kept, for a survey in ranges the range that holds the
        difference's page; then each problem of a review whose correction was not
        kept.
    """

    differences = hint_issues(hint_results(hints))
    if ranges:
        accepted = {
            page
            for entry in ranges
            if _accepted(entry.verification)
            for page in range(entry.first_page_index, entry.last_page_index + 1)
        }
        issues = [issue for issue in differences if issue.page_index not in accepted]
        reviews = [entry.verification for entry in ranges]
    else:
        issues = [] if _accepted(verification) else differences
        reviews = [verification]
    for review in reviews:
        if review is not None and not review.correction_applied:
            issues += [_verifier_issue(problem) for problem in review.verdict.problems]
    return issues


def _review_size(
    *,
    answer: SurveyAnswer,
    config: Config,
    job: _Job,
    page_count: int,
    request: SurveyRequest,
) -> _SurveyRequestSize:
    """Measure a known proposal with the checks included in the review."""

    prompts = request._review(
        answer=answer, instructions=config.advanced.survey.instructions
    )
    return _SurveyRequestSize(
        _job=job,
        page_count=page_count,
        prompt_chars=None,
        verifier_chars=_length(prompts=prompts, schema=SurveyVerdict),
    )


async def _split_pending(job: _Pending, *, plan: _SurveyPlan, step: SurveyStep) -> None:
    """Retain unaffected neighbors when the provider needs a narrower cut."""

    first, last = job._pages()
    reviewed = None if job.part is None else job.unit.original
    # Replacing the producer also replaces every review of its answer.
    # A cut of one review leaves the other parts of the unit in place.
    review_targets = []
    if job.part is None:
        review_targets = [
            pending.job(plan.context.inputs).target
            for pending in plan.pending
            if pending.unit is job.unit and pending.part is not None
        ]
    ranges = _InRanges(step)
    ranges.so_far = job.earlier
    await ranges.each(
        first=first, last=last, review_targets=review_targets, reviewed=reviewed
    )
    plan.transport = ranges.transport
    parts = [
        _Part(
            first=part.first_page_index,
            fresh=True,
            last=part.last_page_index,
            proof=None,
            review=part.verification,
        )
        for part in ranges.ranges
    ]
    if job.part is not None:
        index = job.unit.parts.index(job.part)
        job.unit.parts[index : index + 1] = parts
        return
    index = plan.units.index(job.unit)
    plan.units[index : index + 1] = [
        _Unit(
            fresh=original.exhausted_strict,
            original=original.record,
            parts=[
                part
                for part in parts
                if original.record.first_page_index
                <= part.first
                <= original.record.last_page_index
            ],
            proof=None,
        )
        for original in ranges.originals
    ]


async def _survey_in_ranges(step: SurveyStep) -> _Outcome:
    """Survey the PDF in page ranges in order, carrying the survey so far forward.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF.

    Returns
    -------
    _Outcome
        Every range's kept answer joined, with each range's entry.
    """

    in_ranges = _InRanges(step)
    await in_ranges.each(first=0, last=step.pdf.page_count - 1)
    return in_ranges.outcome(attempts=in_ranges.surveyor_attempts)


def _survey_outcome(survey: PdfSurvey) -> str:
    """Describe the verifier's reviews of a survey for its log line.

    Parameters
    ----------
    survey
        The survey.

    Returns
    -------
    str
        `_verifier_outcome`'s description, or for a survey in ranges, such as ``in 2
        page ranges: verifier passed; verifier found 1 problem``, or ``in 2 page
        ranges; no verifier``.
    """

    if not survey.ranges:
        return _verifier_outcome(survey.verification)
    count = len(survey.ranges)
    if all(entry.verification is None for entry in survey.ranges):
        return f"in {count} page ranges; no verifier"
    outcomes = "; ".join(
        _verifier_outcome(entry.verification) for entry in survey.ranges
    )
    return f"in {count} page ranges: {outcomes}"


def _uncovered(
    ranges: Sequence[DirectionRange], *, first: int, last: int
) -> list[tuple[int, int]]:
    """List the runs of pages from ``first`` to ``last`` that no range covers.

    Parameters
    ----------
    ranges
        The direction ranges.
    first
        The first page.
    last
        The last page, inclusive.

    Returns
    -------
    list[tuple[int, int]]
        Each run's first and last page, in order.

    Examples
    --------
    >>> found = [DirectionRange(direction="rtl", first_page_index=2, last_page_index=3)]
    >>> _uncovered(found, first=0, last=5)
    [(0, 1), (4, 5)]
    """

    covered = {
        page
        for found in ranges
        for page in range(found.first_page_index, found.last_page_index + 1)
    }
    runs: list[tuple[int, int]] = []
    start = None
    for page in range(first, last + 2):
        if page <= last and page not in covered:
            start = page if start is None else start
        elif start is not None:
            runs.append((start, page - 1))
            start = None
    return runs


def _units(*, records: Sequence[_Review | None], survey: PdfSurvey) -> list[_Unit]:
    """Keep each original with exactly its ordered review ranges."""

    units = []
    position = 0
    index = 0
    for original in survey.originals:
        producer = records[position]
        position += 1
        parts = []
        while True:
            if survey.ranges:
                part = survey.ranges[index]
                first, last, review = (
                    part.first_page_index,
                    part.last_page_index,
                    part.verification,
                )
                index += 1
            else:
                first, last, review = (
                    original.first_page_index,
                    original.last_page_index,
                    survey.verification,
                )
            proof = None
            if review is not None:
                proof = records[position]
                position += 1
            parts.append(_Part(first=first, last=last, proof=proof, review=review))
            if last == original.last_page_index:
                break
        units.append(
            _Unit(
                original=original,
                parts=parts,
                proof=producer if isinstance(producer, _Producer) else None,
            )
        )
    return units


async def _verified(
    step: SurveyStep, *, request: SurveyRequest, surveyed: ModelSurvey
) -> _Outcome:
    """Have the verifier review the whole PDF's answer, when it is on.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF.
    request
        The survey's request about the whole PDF.
    surveyed
        The survey's accepted answer.

    Returns
    -------
    _Outcome
        The kept answer and the verifier's review. When the verifier's request with
        the whole PDF is too long, the review is made in page ranges.
    """

    original = _original(
        first=0, last=step.pdf.page_count - 1, step=step, surveyed=surveyed
    )
    if not step.config.verify_survey:
        return _Outcome(
            answer=surveyed.answer,
            attempts=surveyed.attempts,
            originals=[original],
            ranges=[],
            transport=surveyed.attachment.transport,
            verification=None,
        )
    try:
        verified = await ask_verifier(
            step,
            answer=surveyed.answer,
            attachment=surveyed.attachment,
            request=request,
        )
    except ProviderError as error:
        _raise_unless_cut(error, first=0, last=step.pdf.page_count - 1)
        logger.info(
            "{name}: the verifier's request with the whole PDF is too long for the "
            "survey model, {setting}, so the verifier reviews the survey in page "
            "ranges",
            name=step.pdf.name,
            setting=step.config.survey_model.setting,
        )
        return await _review_in_ranges(original=original, step=step)
    kept = _kept_answer(
        answer=surveyed.answer, attempts=surveyed.attempts, verified=verified
    )
    return _Outcome(
        answer=kept.answer,
        attempts=kept.attempts,
        originals=[original],
        ranges=[],
        transport=verified.attachment.transport,
        verification=kept.verification,
    )


def _verifier_issue(problem: SurveyProblem) -> ReviewIssue:
    """Turn a problem the verifier found into a review issue of the survey.

    Parameters
    ----------
    problem
        The problem, from a verdict whose correction was not kept.

    Returns
    -------
    ReviewIssue
        The issue, with the problem's category in its details.
    """

    return ReviewIssue(
        check="verifier",
        details={"category": problem.category},
        item_id=None,
        left_because=None,
        message=f"verifier: {problem.description}",
        page_index=problem.page_index,
        step="survey",
    )


def _verifier_outcome(verification: SurveyVerification | None) -> str:
    """Describe the verifier's review for the survey's log line.

    Parameters
    ----------
    verification
        The verifier's review, or ``None`` when no verifier ran.

    Returns
    -------
    str
        ``verifier passed``, ``verifier corrected the survey``, such as ``verifier
        found 2 problems``, or ``no verifier``.
    """

    if verification is None:
        return "no verifier"
    if verification.verdict.passed:
        return "verifier passed"
    if verification.correction_applied:
        return "verifier corrected the survey"
    count = len(verification.verdict.problems)
    return f"verifier found {count} problem{'' if count == 1 else 's'}"


def _whole_prompt(
    *, facts: PdfFacts, instructions: str | None, languages: list[str]
) -> PromptPair:
    """Render the producer prompt independently of review instructions."""

    return survey_pdf(
        facts_summary=facts.summary,
        instructions=instructions,
        languages=languages,
        page_count=facts.pdf.page_count,
        repeated_lines=facts.facts.repeated_lines,
    )


def _whole_request(context: _Context) -> SurveyRequest:
    """Use the complete measurements to check the whole answer and its review."""

    facts, inputs = context.facts, context.inputs
    return SurveyRequest(
        checks=lambda answer: run_checks(answer, facts.facts),
        hints=lambda answer: compare_with_hints(answer, facts.facts),
        pages=None,
        prompts=_whole_prompt(
            facts=facts, instructions=inputs.instructions, languages=inputs.languages
        ),
    )


def build_survey(  # noqa: PLR0913 - the kept answer, its reviews and the settings
    *,
    answer: SurveyAnswer,
    attempts: int,
    config: Config,
    facts: PdfFacts,
    originals: list[SurveyOriginal],
    ranges: list[SurveyRange],
    verification: SurveyVerification | None,
) -> PdfSurvey:
    """Build ``pdf_survey.json`` from the kept answer and the verifier's review.

    Parameters
    ----------
    answer
        The kept answer: the survey's, or the verifier's correction, or every range's
        joined.
    attempts
        How many answers the model that gave it gave, or for a survey in ranges, how
        many answers the surveyor gave.
    config
        The settings for this survey.
    facts
        The measured facts the answer was checked against.
    originals
        The surveyor answers with their own checks, in page order.
    ranges
        Each range asked about or reviewed on its own; empty when every request
        carried the whole PDF.
    verification
        The verifier's review of the whole PDF's answer, or ``None`` when no
        verifier reviewed it.

    Returns
    -------
    PdfSurvey
        The survey, with the checks' results and the hints' differences on the
        answer, and the review list: a review issue for each failure; for a survey
        in ranges, one for each failure of a range's regions and page ranges not
        listed yet (`_range_issues`); one for each hint difference, unless the
        verifier passed the answer or its correction was kept, for a survey in
        ranges the range that holds the difference's page; and one for each problem
        the verifier found, when its correction was not kept.
    """

    return _build_survey(
        answer=answer,
        attempts=attempts,
        facts=facts,
        inputs=survey_inputs(config=config, facts=facts),
        originals=originals,
        ranges=ranges,
        saved=_merged_checks(ranges) if ranges else originals[0].checks,
        verification=verification,
    )


def plan_survey(
    *, config: Config, facts: PdfFacts, quiet: bool = False
) -> _SurveyPlan | None:
    """Compare each complete survey from the selected folder and neutral root.

    Prefer the intact selection with the fewest outstanding requests.
    A rejected publication can still supply a matching producer or review.
    """

    if config.overwrite:
        return None
    context = _Context(facts=facts, inputs=survey_inputs(config=config, facts=facts))
    selected = None
    for folder in dict.fromkeys(
        (config.output_folder, publication.root(config.output_folder))
    ):
        path = folder / SURVEY_FILE_NAME
        candidate = publication._survey_candidate(path)
        if candidate is None:
            if not quiet and publication.damaged(path):
                warn(
                    "The saved survey is damaged, so pydelity is running "
                    "the survey again",
                    code="damaged_output",
                    details={"file": SURVEY_FILE_NAME},
                )
            continue
        survey, records = candidate
        if (
            survey.inputs.page_count != facts.pdf.page_count
            or survey.inputs.pdf_sha256 != facts.pdf.sha256
            or survey.inputs.facts_fingerprint != facts.fingerprint
            or survey.schema_version != SURVEY_SCHEMA_VERSION
        ):
            continue
        plan = _SurveyPlan(
            context=context,
            source=path,
            units=_units(records=records, survey=survey),
            verify=config.verify_survey,
        )
        plan.replay()
        if plan.result == survey:
            publication._survey_checked(facts=facts, records=records, survey=survey)
        if selected is None or len(plan.pending) < len(selected.pending):
            selected = plan
        if not plan.pending:
            break
    if (
        not quiet
        and selected is not None
        and selected.verify
        and all(part.review is None for unit in selected.units for part in unit.parts)
    ):
        logger.info(
            "No verifier reviewed the survey in {path}, so the survey "
            "runs again with the verifier",
            path=selected.source,
        )
    return selected


def publish_survey(plan: _SurveyPlan, *, folder: Path) -> PdfSurvey:
    """Publish a checked selection, leaving an equivalent file untouched."""

    source = plan.source
    survey = plan.result
    if source is None or survey is None:
        raise ValueError("The survey still has pending requests.")
    path = folder / SURVEY_FILE_NAME
    if load_model(model_type=PdfSurvey, path=source).model == survey:
        publication.snapshot(path, source=source)
        publication.select_outputs(
            expected={SURVEY_FILE_NAME: survey.fingerprint}, folder=folder
        )
    else:
        publication._survey_source(source)
        write_model_atomic(model=survey, path=path)
    logger.info(
        "Survey reused from {path}: {description}",
        description=_describe(survey),
        path=source,
    )
    return survey


async def run_survey(  # noqa: PLR0913 - selected inputs and live request resources
    *,
    config: Config,
    facts: PdfFacts,
    model: LedgerModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    plan: _SurveyPlan | None,
    worker: PdfWorker,
) -> tuple[PdfSurvey, PdfTransport]:
    """Ask the model to survey the PDF and write ``pdf_survey.json`` atomically.

    When the survey's verifier is on, it reviews the model's accepted answer before
    the survey is built. When the request with the whole PDF is longer than the
    model's context window, the PDF is surveyed in page ranges, and when only the
    verifier's is, the verifier reviews the answer in page ranges. A failed request
    leaves an existing ``pdf_survey.json`` as it was.

    Parameters
    ----------
    config
        The run's settings, whose output folder gets the survey.
    facts
        The measured facts.
    model
        The step's model.
    on_attached
        Called with how requests will carry the PDF, each time the PDF is attached,
        before any request is sent.
    pdf
        The PDF.
    plan
        The intact earlier answers and remaining jobs, if any.
    worker
        The run's PDF worker.

    Returns
    -------
    tuple[PdfSurvey, PdfTransport]
        The survey, as written to ``pdf_survey.json``, and how the last request
        carried the PDF.

    Raises
    ------
    BudgetExceededError
        If a request could go over ``max_cost`` and the decision is no.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large, a
        request fails after the provider retries, or a request about one page is
        longer than the model's context window.
    SurveyError
        If the model or the verifier refuses, runs out of output tokens, or never
        gives an answer that matches its answer format.
    """

    step = SurveyStep(
        config=config,
        facts=facts,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        worker=worker,
    )
    if plan is not None:
        survey, transport = await _finish_survey(plan, step=step)
        if plan.source is not None:
            publication._survey_source(plan.source)
    else:
        context = _Context._from_step(step)
        request = _whole_request(context)
        try:
            surveyed = await ask_model(step, request=request)
        except ProviderError as error:
            _raise_unless_cut(error, first=0, last=pdf.page_count - 1)
            logger.info(
                "{name}: the survey's request with the whole PDF is too long for the "
                "survey model, {setting}, so the PDF is surveyed in page ranges",
                name=pdf.name,
                setting=config.survey_model.setting,
            )
            kept = await _survey_in_ranges(step)
        else:
            kept = await _verified(step, request=request, surveyed=surveyed)
        survey = build_survey(
            answer=kept.answer,
            attempts=kept.attempts,
            config=config,
            facts=facts,
            originals=[item.record for item in kept.originals],
            ranges=kept.ranges,
            verification=kept.verification,
        )
        transport = kept.transport
    path = config.output_folder / SURVEY_FILE_NAME
    write_model_atomic(model=survey, path=path)
    logger.info(
        "Survey finished: {description}; {outcome}; cost {cost}. Saved to {path}",
        cost=_progress_cost(step="survey"),
        description=_describe(survey),
        outcome=_survey_outcome(survey),
        path=path,
    )
    return survey, transport


def survey_fingerprint(inputs: SurveyInputs) -> str:
    """Return the fingerprint of what a survey depends on.

    Parameters
    ----------
    inputs
        The survey's inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the PDF's SHA-256, the facts' fingerprint, the
        model, the user's survey instructions and languages, the survey settings, the
        prompt version and the survey schema version.
    """

    return publication.request(
        inputs=inputs.model_dump(
            include={
                "facts_fingerprint",
                "instructions",
                "languages",
                "model",
                "pdf_sha256",
                "prompt_version",
                "settings",
            },
            mode="json",
        )
        | {"schema_version": SURVEY_SCHEMA_VERSION},
        prompt=inputs.prompt_sha256,
        transport=True,
        visibility_sha256=_visibility_sha256(),
    )


def survey_inputs(*, config: Config, facts: PdfFacts) -> SurveyInputs:
    """Collect what a survey of the PDF with these settings is made from.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The measured facts, which also identify the PDF.

    Returns
    -------
    SurveyInputs
        The inputs, as stored in ``pdf_survey.json``.
    """

    survey_settings = config.advanced.survey
    return SurveyInputs(
        facts_fingerprint=facts.fingerprint,
        instructions=config.advanced.survey.instructions,
        languages=config.languages,
        model=config.survey_model.setting,
        page_count=facts.pdf.page_count,
        pdf_bytes=facts.pdf.bytes,
        pdf_name=facts.pdf.name,
        pdf_sha256=facts.pdf.sha256,
        prompt_sha256=prompt_hash(
            _whole_prompt(
                facts=facts,
                instructions=survey_settings.instructions,
                languages=config.languages,
            )
        ),
        prompt_version=PROMPT_VERSION,
        settings=SurveySettings(
            check_retries=survey_settings.check_retries,
            effort=survey_settings.effort,
            max_output_tokens=survey_settings.max_output_tokens,
        ),
    )
