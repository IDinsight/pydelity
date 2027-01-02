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

from collections.abc import Callable, MutableMapping, Sequence
from contextlib import AbstractContextManager, nullcontext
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
    SurveyRequestSize,
    survey_estimate,
)
from pydelity.costs.schemas import (
    Growth,
    Job,
    JobTarget,
    RangeTarget,
    StepEstimate,
    conditional_estimate,
)
from pydelity.errors import ProviderError, display_message, for_display
from pydelity.extracting.rendering import PdfWorker
from pydelity.pipeline.current import Basis, OutputFolder, Saved
from pydelity.providers.ledger_model import LedgerModel, fallback_request
from pydelity.providers.profiles import PdfTransport
from pydelity.providers.uploads import PdfAttachment
from pydelity.review import CheckFailure, ReviewIssue, SurveyCheckName, SurveyHintName
from pydelity.schema_versions import SURVEY_SCHEMA_VERSION
from pydelity.surveying.facts import (
    FACTS_FILE_NAME,
    current_facts,
    facts_digest,
    range_facts,
    same_survey_source,
    summarize,
)
from pydelity.surveying.llm import (
    SURVEYOR,
    VERIFIER,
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
    CorrectionChecks,
    issue_requests,
    matching_review,
    prove_requests,
    reviewed_answer,
    select_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.fingerprints import (
    CompletedRequest,
    ProducerRecord,
    RequestInputs,
    ReviewRecord,
    prompt_hash,
)
from pydelity.utils.pdf import PdfInfo, PdfRange, cut_pages, request_fingerprint
from pydelity.utils.prompts import PromptPair
from pydelity.utils.visibility import visibility_sha256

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

# The survey's file name in the output folder.
SURVEY_FILE_NAME = "pdf_survey.json"


@dataclass(frozen=True)
class _Context:
    """The inputs needed for a replay, including when the PDF is unavailable."""

    facts: PdfFacts
    inputs: SurveyInputs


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


@dataclass(eq=False)
class _Part:
    """The review of a whole answer, or of its part about some pages."""

    first: int
    last: int
    cut: bool = False
    # Set for a part asked for in this run. It has no saved proof, and checking for one
    # would ask the surveyor or the verifier again.
    fresh: bool = False
    proof: ReviewRecord | None = None
    review: SurveyVerification | None = None

    def _current(
        self, *, answer: SurveyAnswer, context: _Context, request: SurveyRequest
    ) -> SurveyVerification | None:
        """Check what the verifier saw before considering its verdict."""

        if self.fresh:
            return self.review
        inputs = context.inputs
        found = matching_review(
            answer=answer,
            check_retries=inputs.settings.check_retries,
            matches=lambda record, _review: request.matches(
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

        pages = self.unit if self.part is None else self.part
        return pages.first, pages.last

    @property
    def cut(self) -> bool:
        """Whether it replaces part of a request that was too long."""

        return self.unit.cut if self.part is None else self.part.cut

    def job(self, inputs: SurveyInputs) -> Job:
        """Use the same target as live PDF requests."""

        first, last = self._pages()
        return Job(
            agent=SURVEYOR if self.part is None else VERIFIER,
            step="survey",
            target=_pages_target(first=first, inputs=inputs, last=last),
        )


@dataclass(frozen=True)
class _Replayed:
    """Keep the selected answer and any outstanding work for this prefix.

    There is no kept answer before the surveyor is asked about the pages.
    """

    earlier: SurveyAnswer | None
    pending: list[_Pending]
    checks: list[CheckResult] = field(default_factory=list)
    kept: _KeptAnswer | None = None
    ranges: list[SurveyRange] = field(default_factory=list)


@dataclass(eq=False)
class _Unit:
    """The pages of one surveyor request, its answer and the reviews in page order."""

    first: int
    last: int
    parts: list[_Part]
    cached: _Replayed | None = field(default=None, repr=False)
    cut: bool = False
    # The failures left in an answer from this run. An empty list still counts, or the
    # surveyor would be asked again.
    fresh: list[str] | None = None
    original: SurveyOriginal | None = None
    proof: ProducerRecord | None = None

    @classmethod
    def _unanswered(cls, *, first: int, last: int, cut: bool = False) -> "_Unit":
        """Ask about these pages, and then for one review of the answer."""

        part = _Part(cut=cut, first=first, fresh=True, last=last)
        return cls(cut=cut, first=first, last=last, parts=[part])

    def _exhausted(
        self, *, context: _Context, request: SurveyRequest
    ) -> list[str] | None:
        """Trust only the terminal ruling on a matching producer request."""

        if self.fresh is not None:
            return self.fresh
        if self.proof is None or not request.matches(
            answer=None,
            bounds=_bounds(first=self.first, inputs=context.inputs, last=self.last),
            inputs=context.inputs,
            record=self.proof,
        ):
            return None
        return self.proof.exhausted_strict

    def _proposals(
        self,
        *,
        context: _Context,
        earlier: SurveyAnswer | None,
        original: SurveyOriginal,
        request: SurveyRequest,
    ) -> list[tuple[_Pending, _KeptAnswer]]:
        """Rebuild each proposal in order, carrying only the kept earlier fields."""

        reviewed: list[tuple[_Pending, _KeptAnswer]] = []
        for part in self.parts:
            if len(self.parts) > 1:
                request = _range_text(
                    context,
                    cut_through=original.last_page_index,
                    earlier=earlier,
                    first=part.first,
                    last=part.last,
                )
                answer = _clipped_proposal(
                    original, earlier=earlier, first=part.first, last=part.last
                )
            else:
                answer = original.answer
            job = _Pending(
                earlier=earlier, part=part, proposal=answer, request=request, unit=self
            )
            current = part._current(answer=answer, context=context, request=request)
            kept = _checked_review(
                answer=answer,
                attempts=original.attempts,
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

    def _rechecked(
        self,
        *,
        context: _Context,
        original: SurveyOriginal,
        producer: _Pending,
        verify: bool,
    ) -> _Replayed:
        """Recheck the producer before using any of its ranges or corrections."""

        earlier, request = producer.earlier, producer.request
        exhausted = self._exhausted(context=context, request=request)
        check = _checker(request)
        selected = (
            None
            if exhausted is None
            else select_answer(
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
        proposals = self._proposals(
            context=context, earlier=earlier, original=original, request=request
        )
        replace_original = exhausted is None or (
            selected is None and not _corrected(proposals, request=request)
        )
        if verify and self._unreviewed():
            replace_original = True
        pending = [producer] if replace_original else []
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
                    producer,
                    _KeptAnswer(
                        answer=original.answer,
                        attempts=original.attempts,
                        verification=None,
                    ),
                )
            ]
        whole = _bounds(first=self.first, inputs=context.inputs, last=self.last) is None
        kept, ranges = _combine(
            attempts=original.attempts,
            checks=checks,
            earlier=earlier,
            proposals=proposals,
            ranged=not whole or len(proposals) > 1,
        )
        return _Replayed(
            checks=checks, earlier=earlier, kept=kept, pending=pending, ranges=ranges
        )

    def _unreviewed(self) -> bool:
        """Repeat an untouched producer when review is first enabled."""

        return self.fresh is None and not any(
            part.fresh or part.review is not None for part in self.parts
        )

    def replay(
        self, *, context: _Context, earlier: SurveyAnswer | None, verify: bool
    ) -> _Replayed:
        """Select the answer about these pages, or list what to ask about them."""

        if self.cached is not None and self.cached.earlier == earlier:
            return self.cached
        whole = _bounds(first=self.first, inputs=context.inputs, last=self.last) is None
        request = (
            _whole_request(context)
            if whole
            else _range_text(
                context,
                cut_through=None,
                earlier=earlier,
                first=self.first,
                last=self.last,
            )
        )
        producer = _Pending(
            earlier=earlier, part=None, proposal=None, request=request, unit=self
        )
        if self.original is None:
            pending = [producer]
            if verify:
                pending += [replace(producer, part=part) for part in self.parts]
            self.cached = _Replayed(earlier=earlier, pending=pending)
        else:
            self.cached = self._rechecked(
                context=context,
                original=self.original,
                producer=producer,
                verify=verify,
            )
        return self.cached


@dataclass(frozen=True, kw_only=True)
class _Source:
    """A saved survey to start from, in this folder or in the main one."""

    path: Path
    saved: Saved[PdfSurvey]
    shared: bool


@dataclass
class _SurveyPlan:
    """What the survey keeps and what it still asks for, in order.

    Without a saved survey to start from, the only work is a request about the whole
    PDF and its review. The estimate and the run both use this plan. Each answer
    updates it, and a request that is too long is replaced with one for each half.
    """

    context: _Context
    source: _Source | None
    units: list[_Unit]
    verify: bool
    pending: list[_Pending] = field(default_factory=list)
    result: PdfSurvey | None = None
    pages: PdfRange | None = field(default=None, repr=False)

    def _can_split_later(self) -> bool:
        """Check saved ranges that a new answer or correction can invalidate."""

        if not self.pending:
            return False
        job = self.pending[0]
        _, last = job._pages()
        return any(
            last < pages.first < pages.last for pages in (*job.unit.parts, *self.units)
        )

    def cut(self, job: _Pending) -> list[_Pending]:
        """Replace a request that was too long, and return the work for each half.

        A new producer replaces every review of its answer. Cutting one review
        leaves the other parts of the answer in place.
        """

        first, last = job._pages()
        if job.part is None:
            index = self.units.index(job.unit)
            self.units[index : index + 1] = [
                _Unit._unanswered(cut=True, first=start, last=end)
                for start, end in _halves(first, last)
            ]
        else:
            index = job.unit.parts.index(job.part)
            job.unit.parts[index : index + 1] = [
                _Part(cut=True, first=start, fresh=True, last=end)
                for start, end in _halves(first, last)
            ]
        self.replay()
        return [item for item in self.pending if first <= item._pages()[0] <= last]

    def estimate(self, config: Config) -> StepEstimate:
        """Price the outstanding requests and say what can still change them."""

        if self.source is None:
            prompts = self.pending[0].request.prompts
            logger.debug(
                "Survey prompt version {version}, {characters} characters",
                characters=len(prompts.system_message) + len(prompts.user_message),
                version=PROMPT_VERSION,
            )
            return self.price(self.pending, config=config, split=False)
        estimate = self.price(self.pending, config=config)
        if self._can_split_later():
            return conditional_estimate(
                estimate, [Growth.SURVEY_RANGES], verify=self.verify
            )
        return estimate

    def forecast_inputs(self) -> list[tuple[Job, SurveyAnswer | None]]:
        """Keep each job with the earlier answer used to price its request."""

        return [(job.job(self.context.inputs), job.earlier) for job in self.pending]

    def price(
        self, jobs: Sequence[_Pending], *, config: Config, split: bool = True
    ) -> StepEstimate:
        """Use a typical answer when a pending survey and review cover one range."""

        # Split reviews use their own clipped proposals even when the producer
        # needs to run again. Pair only a single review of the entire unit.
        reviews = {
            job._pages(): job.unit
            for job in jobs
            if job.part is not None and len(job.unit.parts) == 1
        }
        paired = {
            job._pages(): job.unit
            for job in jobs
            if job.part is None and reviews.get(job._pages()) is job.unit
        }
        requests = []
        for job in jobs:
            first, last = job._pages()
            together = paired.get((first, last)) is job.unit
            if job.part is None:
                size = _producer_size(
                    config=config,
                    job=job.job(self.context.inputs),
                    page_count=last - first + 1,
                    request=job.request,
                    verify=together,
                )
            elif together or job.proposal is None:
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
        return survey_estimate(config=config, requests=requests, split=split)

    def replay(self) -> None:
        """Only an entirely settled selection can supply the saved profile."""

        checks: list[CheckResult] = []
        kept = None
        ranges: list[SurveyRange] = []
        self.pending = []
        self.result = None
        for unit in self.units:
            item = unit.replay(
                context=self.context,
                earlier=None if kept is None else kept.answer,
                verify=self.verify,
            )
            self.pending.extend(item.pending)
            if item.kept is not None:
                checks, kept = item.checks, item.kept
                ranges.extend(item.ranges)
        if self.pending or kept is None:
            return
        originals = [unit.original for unit in self.units if unit.original is not None]
        attempts = (
            sum(original.attempts for original in originals)
            if ranges
            else kept.attempts
        )
        self.result = _build_survey(
            answer=kept.answer,
            attempts=attempts,
            facts=self.context.facts,
            inputs=self.context.inputs,
            originals=originals,
            ranges=ranges,
            saved=_merged_checks(ranges) if ranges else checks,
            verification=None if ranges else kept.verification,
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


def _basis(*, facts: PdfFacts, survey: PdfSurvey) -> Basis:
    """Describe what a saved survey depends on."""

    return Basis(key=survey.fingerprint, links={FACTS_FILE_NAME: facts_digest(facts)})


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

    return for_display(
        ProviderError(
            f"{display_message(error)} One page is the smallest range the survey can "
            "send. Set model to a model with a larger context window.",
            context_window_exceeded=True,
            model=error.model,
            provider=error.provider,
            provider_message=error.provider_message,
            status_code=error.status_code,
            temporary=error.temporary,
            upload_error=error.upload_error,
        )
    )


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
    current, chosen = reviewed_answer(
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


def _checker(request: SurveyRequest) -> CorrectionChecks[SurveyAnswer]:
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
    *, facts: PdfFacts, records: Sequence[ReviewRecord], survey: PdfSurvey
) -> bool:
    """Inspect a published selection without a PDF, credentials or a new request."""

    if not same_survey_source(facts=facts, survey=survey):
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
            snapshot=step.worker.snapshot,
            source=step.pdf,
        )
    )


async def _cut_request(job: _Pending, *, plan: _SurveyPlan, step: SurveyStep) -> None:
    """Ask about the pages of a request that was too long in two halves."""

    inputs = plan.context.inputs
    _report_cut(job, inputs=inputs, step=step)
    # A new producer also replaces the pending reviews of its answer.
    review_targets = [
        pending.job(inputs).target
        for pending in plan.pending
        if job.part is None and pending.unit is job.unit and pending.part is not None
    ]
    halves = plan.cut(job)
    await step.model.split(
        children=plan.price(halves, config=step.config),
        parent=job.job(inputs),
        review_targets=review_targets,
    )


async def _dispatch(
    job: _Pending,
    *,
    attachment: PdfAttachment | None,
    plan: _SurveyPlan,
    step: SurveyStep,
) -> PdfAttachment | None:
    """Resolve only the first outstanding job, or cut it when it is too long."""

    first, last = job._pages()
    request = job.request
    if _bounds(first=first, inputs=plan.context.inputs, last=last):
        if plan.pages is None or (first, last) != (plan.pages.first, plan.pages.last):
            plan.pages = await _cut_range(step, first=first, last=last)
            attachment = None
        request = replace(request, pages=plan.pages)
    # The replay from before still lists this request, and it would be sent again.
    job.unit.cached = None
    try:
        with _range_fallback(job):
            if job.part is None:
                return await _survey_pages(job, request=request, step=step)
            return await _review_pages(
                job, attachment=attachment, request=request, step=step
            )
    except ProviderError as error:
        _raise_unless_cut(error, first=first, last=last)
    await _cut_request(job, plan=plan, step=step)
    return None


async def _finish_survey(
    plan: _SurveyPlan, *, step: SurveyStep
) -> tuple[PdfSurvey, PdfTransport]:
    """Ask for the outstanding work in order, updating the plan after each answer."""

    attachment = None
    transport: PdfTransport | None = None
    planned = plan.pending[0]
    rest = plan.forecast_inputs()[1:]
    while plan.pending:
        job = plan.pending[0]
        # Keep the forecast from before a cut. Either half can change a later prompt.
        if not job.cut:
            planned, rest = job, plan.forecast_inputs()[1:]
        attachment = await _dispatch(job, attachment=attachment, plan=plan, step=step)
        if attachment is not None:
            transport = attachment.transport
        plan.replay()
        cut = [item for item in plan.pending if item.cut]
        if cut:
            await step.model.reprice_ranges(plan.price(cut, config=step.config))
        # A new producer supplies the review proposal. A correction can
        # change a later prompt even when its page bounds stay the same.
        # The approval of a new survey already covers its review.
        elif (
            plan.source is not None
            and plan.pending
            and (planned.part is None or plan.forecast_inputs() != rest)
        ):
            await step.model.plan(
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


def _pages_target(*, first: int, inputs: SurveyInputs, last: int) -> JobTarget:
    """Tell a request about some pages from one about the original PDF."""

    if _bounds(first=first, inputs=inputs, last=last) is None:
        return JobTarget()
    return RangeTarget(first=first, last=last)


def _producer_size(
    *, config: Config, job: Job, page_count: int, request: SurveyRequest, verify: bool
) -> SurveyRequestSize:
    """Use a typical answer for a review paired with its pending producer."""

    if verify:
        producer, reviewer = _prompt_lengths(config=config, prompts=request.prompts)
    else:
        producer = _length(prompts=request.prompts, schema=SurveyAnswer)
        reviewer = None
    return SurveyRequestSize(
        job=job, page_count=page_count, prompt_chars=producer, verifier_chars=reviewer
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


def _range_fallback(job: _Pending) -> AbstractContextManager[None]:
    """Price only new cuts. Saved ranges already have jobs in the survey plan."""

    if not job.cut:
        return nullcontext()
    first, last = job._pages()
    return fallback_request(
        growth=Growth.SURVEY_RANGES,
        reason=f"Survey of {PdfRange.range_label(first=first, last=last)}",
        typical=(
            TYPICAL_OUTPUT_TOKENS
            if job.part is None
            else TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS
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


def _report_cut(job: _Pending, *, inputs: SurveyInputs, step: SurveyStep) -> None:
    """Log which request was too long, and which pages are asked about instead."""

    first, last = job._pages()
    label = PdfRange.range_label(first=first, last=last)
    whole = _bounds(first=first, inputs=inputs, last=last) is None
    if whole and job.part is None:
        about = "survey's request with the whole PDF"
        then = "the PDF is surveyed in page ranges"
    elif whole:
        about = "verifier's request with the whole PDF"
        then = "the verifier reviews the survey in page ranges"
    elif job.part is None or len(job.unit.parts) > 1:
        about, then = f"request about {label}", "those pages are cut in two"
    else:
        about = f"verifier's request about {label}"
        then = "the verifier reviews that range's answer in two halves"
    logger.info(
        "{name}: the {about} is too long for the survey model, {setting}, so {then}",
        about=about,
        name=step.pdf.name,
        setting=step.config.survey_model.setting,
        then=then,
    )


async def _review_pages(
    job: _Pending,
    *,
    attachment: PdfAttachment | None,
    request: SurveyRequest,
    step: SurveyStep,
) -> PdfAttachment:
    """Have the verifier review the proposal, and keep its verdict with the part."""

    if job.part is None or job.proposal is None:
        raise RuntimeError("The review has no submitted proposal.")
    if request.pages is not None and job.cut and len(job.unit.parts) > 1:
        logger.info(
            "{name}: the verifier reviews the survey of {pages}",
            name=step.pdf.name,
            pages=request.pages.label,
        )
    if attachment is None:
        attachment = await attach(pdf=request.pdf(step), step=step)
    verified = await ask_verifier(
        step, answer=job.proposal, attachment=attachment, request=request
    )
    job.part.review = _verification(verified)
    job.part.fresh = True
    return verified.attachment


def _review_size(
    *,
    answer: SurveyAnswer,
    config: Config,
    job: Job,
    page_count: int,
    request: SurveyRequest,
) -> SurveyRequestSize:
    """Measure a known proposal with the checks included in the review."""

    prompts = request.review(
        answer=answer, instructions=config.advanced.survey.instructions
    )
    return SurveyRequestSize(
        job=job,
        page_count=page_count,
        prompt_chars=None,
        verifier_chars=_length(prompts=prompts, schema=SurveyVerdict),
    )


def _save_survey(
    survey: PdfSurvey,
    *,
    completed: MutableMapping[RequestInputs, CompletedRequest],
    folder: OutputFolder,
    plan: _SurveyPlan,
) -> None:
    """Write the survey here, and in the main folder if it has none."""

    source = plan.source
    basis = replace(
        _basis(facts=plan.context.facts, survey=survey),
        requests=issue_requests(
            survey,
            completed=completed,
            origin=folder.origin(SURVEY_FILE_NAME, key=survey.fingerprint),
            previous=[] if source is None else source.saved.requests,
            visibility_sha256=visibility_sha256(),
        ),
    )
    if folder.can_share(SURVEY_FILE_NAME):
        facts = current_facts(folder, shared=True)
        # The main folder can hold other facts, and its survey must match them.
        if facts is not None and facts_digest(facts) == basis.links[FACTS_FILE_NAME]:
            folder.save(SURVEY_FILE_NAME, basis, data=survey, shared=True)
    folder.save(SURVEY_FILE_NAME, basis, data=survey)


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


async def _survey_pages(
    job: _Pending, *, request: SurveyRequest, step: SurveyStep
) -> PdfAttachment:
    """Ask the surveyor, and keep its answer before any review can split its pages."""

    if request.pages is not None and job.cut:
        logger.info(
            "{name}: surveying {pages}", name=step.pdf.name, pages=request.pages.label
        )
    surveyed = await ask_model(step, request=request)
    job.unit.original = SurveyOriginal(
        answer=surveyed.answer,
        attempts=surveyed.attempts,
        checks=check_results(attempts=surveyed.attempts, failures=surveyed.failures),
        first_page_index=job.unit.first,
        last_page_index=job.unit.last,
    ).model_copy(deep=True)
    job.unit.fresh = surveyed.exhausted_strict
    return surveyed.attachment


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


def _units(*, records: Sequence[ReviewRecord | None], survey: PdfSurvey) -> list[_Unit]:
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
                first=original.first_page_index,
                last=original.last_page_index,
                original=original,
                parts=parts,
                proof=producer if isinstance(producer, ProducerRecord) else None,
            )
        )
    return units


def _verification(verified: ModelVerdict) -> SurveyVerification:
    """Record the verdict, and whether its correction passes every check.

    Parameters
    ----------
    verified
        The verifier's verdict.

    Returns
    -------
    SurveyVerification
        The review, with the checks that a correction which is not kept fails.
    """

    failures = verified.correction_failures
    applied = (
        verified.verdict.corrected is not None
        and failures is not None
        and not any(failures.values())
    )
    rejected = []
    if failures is not None and not applied:
        results = check_results(failures, attempts=verified.attempts)
        rejected = [result for result in results if not result.passed]
    return SurveyVerification(
        attempts=verified.attempts,
        correction_applied=applied,
        correction_failures=rejected,
        verdict=verified.verdict,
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


def current_survey(facts: PdfFacts, *, folder: OutputFolder) -> PdfSurvey | None:
    """Return the folder's survey if it still follows from the facts.

    Parameters
    ----------
    facts
        The measured facts.
    folder
        The output folder.

    Returns
    -------
    PdfSurvey | None
        The survey, or None when it is missing or no longer current.
    """

    saved = prove_requests(
        folder.saved(SURVEY_FILE_NAME, model_type=PdfSurvey),
        visibility_sha256=visibility_sha256(),
    )
    if saved is None or not folder.holds(
        SURVEY_FILE_NAME, _basis(facts=facts, survey=saved.file)
    ):
        return None
    records = [record for record in saved.records if record is not None]
    if len(records) == len(saved.records) and _current_survey(
        facts=facts, records=records, survey=saved.file
    ):
        return saved.file
    return None


def plan_survey(
    *, config: Config, facts: PdfFacts, folder: OutputFolder, quiet: bool = False
) -> _SurveyPlan:
    """Decide what the survey reuses, rebuilds and asks for.

    Compare each complete survey from the selected folder and neutral root.
    Prefer the intact selection with the fewest outstanding requests.
    A rejected publication can still supply a matching producer or review.
    Without one, or with ``overwrite`` set, ask about the whole PDF.
    """

    context = _Context(facts=facts, inputs=survey_inputs(config=config, facts=facts))
    fresh = _SurveyPlan(
        context=context,
        source=None,
        units=[_Unit._unanswered(first=0, last=facts.pdf.page_count - 1)],
        verify=config.verify_survey,
    )
    fresh.replay()
    if config.overwrite:
        return fresh
    selected = None
    for shared in [False] if folder.folder == folder.root else [False, True]:
        saved = folder.saved(SURVEY_FILE_NAME, model_type=PdfSurvey, shared=shared)
        found = prove_requests(saved, visibility_sha256=visibility_sha256())
        if saved is None or found is None:
            if not quiet and folder.damaged(SURVEY_FILE_NAME, shared=shared):
                warn(
                    "The saved survey is damaged, so pydelity is running "
                    "the survey again",
                    code="damaged_output",
                    details={"file": SURVEY_FILE_NAME},
                )
            continue
        survey = saved.model
        if (
            survey.inputs.page_count != facts.pdf.page_count
            or survey.inputs.pdf_sha256 != facts.pdf.sha256
            or survey.inputs.facts_fingerprint != facts.fingerprint
            or survey.schema_version != SURVEY_SCHEMA_VERSION
        ):
            continue
        plan = _SurveyPlan(
            context=context,
            source=_Source(
                path=(folder.root if shared else folder.folder) / SURVEY_FILE_NAME,
                saved=saved,
                shared=shared,
            ),
            units=_units(records=found.records, survey=survey),
            verify=config.verify_survey,
        )
        plan.replay()
        if selected is None or len(plan.pending) < len(selected.pending):
            selected = plan
        if not plan.pending:
            break
    if (
        not quiet
        and selected is not None
        and selected.source is not None
        and selected.verify
        and all(part.review is None for unit in selected.units for part in unit.parts)
    ):
        logger.info(
            "No verifier reviewed the survey in {path}, so the survey "
            "runs again with the verifier",
            path=selected.source.path,
        )
    return fresh if selected is None else selected


def publish_survey(plan: _SurveyPlan, *, folder: OutputFolder) -> PdfSurvey:
    """Show a checked survey, leaving an equal file untouched."""

    source = plan.source
    survey = plan.result
    if source is None or survey is None:
        raise ValueError("The survey still has pending requests.")
    if source.saved.model != survey:
        _save_survey(survey, completed={}, folder=folder, plan=plan)
    else:
        basis = _basis(facts=plan.context.facts, survey=survey)
        if source.shared:
            basis = replace(basis, requests=source.saved.requests)
            folder.save(SURVEY_FILE_NAME, basis, data=survey)
        else:
            folder.select({SURVEY_FILE_NAME: basis})
    logger.info(
        "Survey reused from {path}: {description}",
        description=_describe(survey),
        path=source.path,
    )
    return survey


async def run_survey(  # noqa: PLR0913 - selected inputs and live request resources
    *,
    config: Config,
    model: LedgerModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    plan: _SurveyPlan,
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
    model
        The step's model.
    on_attached
        Called with how requests will carry the PDF, each time the PDF is attached,
        before any request is sent.
    pdf
        The PDF.
    plan
        What the survey keeps and still asks for, from `plan_survey`.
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
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        worker=worker,
    )
    survey, transport = await _finish_survey(plan, step=step)
    folder = model.folder
    _save_survey(survey, completed=model.completed, folder=folder, plan=plan)
    logger.info(
        "Survey finished: {description}; {outcome}; cost {cost}. Saved to {path}",
        cost=model.progress(),
        description=_describe(survey),
        outcome=_survey_outcome(survey),
        path=folder.folder / SURVEY_FILE_NAME,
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

    return request_fingerprint(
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
        visibility_sha256=visibility_sha256(),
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
