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

from collections.abc import AsyncGenerator, Awaitable, Callable, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass
from decimal import Decimal
from functools import partial
from pathlib import Path

# Third Party Library
from loguru import logger

# Package Library
from pydelity.config.schemas import Config, is_language_tag, standard_language_tag
from pydelity.costs.budget import _Job, estimate_survey, format_usd
from pydelity.costs.ledger import LEDGER_FILE_NAME, read_ledger
from pydelity.errors import ProviderError
from pydelity.extracting.rendering import PdfWorker
from pydelity.pipeline import current as publication
from pydelity.providers.ledger_model import LedgerModel
from pydelity.providers.profiles import PdfTransport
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
    review_instructions,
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
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, write_model_atomic
from pydelity.utils.fingerprints import prompt_hash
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

# The survey's file name in the output folder.
SURVEY_FILE_NAME = "pdf_survey.json"


class _InRanges:
    """A survey, or the verifier's review of one, made in page ranges in order.

    Each accepted range adds an entry to ``ranges`` and joins its kept answer to the
    survey so far, which the next range carries forward.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF.
    cut
        Cuts pages from the PDF into a PDF of their own, from `_page_cutter`.
    """

    def __init__(
        self,
        step: SurveyStep,
        *,
        cut: Callable[[int, int], Awaitable[PdfRange]],
    ) -> None:
        """Start with no range asked."""

        self.cut = cut
        self.originals: list[_Original] = []
        self.ranges: list[SurveyRange] = []
        self.so_far: SurveyAnswer | None = None
        self.step = step
        self.surveyor_attempts = 0
        self.transport: PdfTransport | None = None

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

        failures = mark_kept(
            failures=request.checks(kept.answer),
            review=kept.verification,
            saved=original.checks,
        )
        self.ranges.append(
            SurveyRange(
                attempts=kept.attempts,
                checks=check_results(failures, attempts=kept.attempts),
                first_page_index=pages.first,
                last_page_index=pages.last,
                verification=kept.verification,
            )
        )
        own = _range_answer(
            kept.answer, carried=kept.answer, first=pages.first, last=pages.last
        )
        self.so_far = _joined(self.so_far, own, first=pages.first)
        self.transport = transport

    def _review_answer(
        self, reviewed: SurveyOriginal, *, first: int, last: int
    ) -> SurveyAnswer:
        """Cut an accepted answer using the earlier ranges kept so far."""

        carried = (
            reviewed.answer
            if self.so_far is None or first == reviewed.first_page_index
            else self.so_far
        )
        return _range_answer(reviewed.answer, carried=carried, first=first, last=last)

    async def _split(
        self, *, first: int, last: int, reviewed: SurveyOriginal | None
    ) -> list[tuple[int, int]]:
        """Price both ranges with the context available before the first answer."""

        step = self.step
        target = None
        if first or last != step.pdf.page_count - 1:
            target = PdfRange._label(first=first, last=last)
        parent = _Job(agent=SURVEYOR if reviewed is None else VERIFIER, target=target)
        halves = _halves(first, last)
        children = {}
        for start, end in halves:
            _, prompts = _range_prompts(
                step,
                cut_through=None if reviewed is None else reviewed.last_page_index,
                earlier=self.so_far,
                first=start,
                last=end,
            )
            answer = (
                None
                if reviewed is None
                else self._review_answer(reviewed, first=start, last=end)
            )
            survey, review = _prompt_lengths(prompts, answer=answer, config=step.config)
            job = _Job(
                agent=parent.agent, target=PdfRange._label(first=start, last=end)
            )
            children[job] = estimate_survey(
                config=step.config,
                page_count=end - start + 1,
                prompt_chars=survey if answer is None else None,
                reused=False,
                verifier_chars=review,
            )
        await step.model._split(parent, children=children)
        return halves

    async def each(
        self,
        *,
        first: int,
        last: int,
        reviewed: SurveyOriginal | None = None,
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

        Raises
        ------
        ProviderError
            If a request about one page is too long.
        """

        step = self.step
        pending = await self._split(first=first, last=last, reviewed=reviewed)
        while pending:
            start, end = pending.pop(0)
            pages = await self.cut(start, end)
            error = (
                await self.survey(pages)
                if reviewed is None
                else await self.review(pages, reviewed=reviewed)
            )
            if error is None:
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
            pending[:0] = await self._split(first=start, last=end, reviewed=reviewed)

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
            verified = await ask_verifier(
                step, answer=answer, attachment=attachment, request=request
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

    async def survey(self, pages: PdfRange) -> ProviderError | None:
        """Survey the range, and have the verifier review it when it is on.

        When the verifier's request about the range is too long, the verifier
        reviews the range's accepted answer in two halves the same way.

        Parameters
        ----------
        pages
            The range's pages, cut from the PDF.

        Returns
        -------
        ProviderError | None
            The provider's error when the survey's request was too long, or ``None``
            when the range's answer was kept.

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
            surveyed = await ask_model(step, request=request)
        except ProviderError as error:
            if not error.context_window_exceeded:
                raise
            return error
        original = _original(
            first=pages.first, last=pages.last, step=step, surveyed=surveyed
        )
        self.originals.append(original)
        self.surveyor_attempts += surveyed.attempts
        if not step.config.verify_survey:
            self._keep(
                _kept_answer(
                    answer=surveyed.answer, attempts=surveyed.attempts, verified=None
                ),
                original=original.record,
                pages=pages,
                request=request,
                transport=surveyed.attachment.transport,
            )
            return None
        try:
            verified = await ask_verifier(
                step,
                answer=surveyed.answer,
                attachment=surveyed.attachment,
                request=request,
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
            await self.each(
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


@asynccontextmanager
async def _page_cutter(
    pdf: PdfInfo,
) -> AsyncGenerator[Callable[[int, int], Awaitable[PdfRange]]]:
    """Open the PDF to cut ranges of its pages into PDFs of their own.

    A `PdfWorker` cuts each requested range directly into memory.

    Parameters
    ----------
    pdf
        The PDF.

    Yields
    ------
    Callable[[int, int], Awaitable[PdfRange]]
        Cuts the pages from a first to a last page, inclusive.
    """

    async with PdfWorker(digest=pdf.sha256, path=pdf.path) as worker:

        async def cut(first: int, last: int) -> PdfRange:
            """Cut pages ``first`` to ``last`` into a PDF of their own."""

            return await worker.call(
                partial(cut_pages, first=first, last=last, source=pdf)
            )

        yield cut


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
    publication.remember(key=step.pdf.sha256, original=record)
    return _Original(exhausted_strict=surveyed.exhausted_strict, record=record)


def _prompt_lengths(
    prompts: PromptPair, *, answer: SurveyAnswer | None = None, config: Config
) -> tuple[int, int]:
    """Size the survey and its review, including a known answer when available."""

    shown = answer or SurveyAnswer(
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
    survey_chars = (
        len(prompts.system_message)
        + len(prompts.user_message)
        + len(json.dumps(SurveyAnswer.model_json_schema()))
    )
    verifier_chars = (
        len(verifier.system_message)
        + len(verifier.user_message)
        + len(json.dumps(SurveyVerdict.model_json_schema()))
    )
    return survey_chars, verifier_chars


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


def _matching_survey(
    *, config: Config, expected: str, path: Path, quiet: bool
) -> PdfSurvey | None:
    """Check the PDF, request and required review for one neutral candidate."""

    saved = load_model(model_type=PdfSurvey, path=path)
    if saved.damage is not None and not quiet:
        warn(
            f"{saved.damage}, so pydelity is running the survey again",
            code="damaged_output",
            details={"file": SURVEY_FILE_NAME},
        )
    survey = saved.model
    if survey is None or survey.fingerprint != expected or config.overwrite:
        return None
    reviewed = survey.verification is not None or any(
        entry.verification is not None for entry in survey.ranges
    )
    if not reviewed and config.verify_survey:
        if not quiet:
            logger.info(
                "No verifier reviewed the survey in {path}, so the survey runs again "
                "with the verifier",
                path=path,
            )
        return None
    return survey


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
    step: SurveyStep,
    *,
    cut_through: int | None,
    earlier: SurveyAnswer | None,
    first: int,
    last: int,
) -> tuple[Facts, PromptPair]:
    """Build the range's facts and prompt before the PDF attachment is needed."""

    config, facts = step.config, step.facts.facts
    page_count = len(facts.pages)
    lines_through = last if cut_through is None else cut_through
    measured = range_facts(facts, first=first, last=last, lines_through=lines_through)
    return measured, survey_range(
        facts_summary=summarize(measured),
        first=first,
        instructions=config.advanced.survey.instructions,
        languages=config.languages,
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

    first, last = pages.first, pages.last
    measured, prompts = _range_prompts(
        step, cut_through=cut_through, earlier=earlier, first=first, last=last
    )
    page_count = len(step.facts.facts.pages)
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

    return SurveyRequest(checks=checks, hints=hints, pages=pages, prompts=prompts)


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
    async with _page_cutter(step.pdf) as cut:
        in_ranges = _InRanges(step, cut=cut)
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


def _spent_since(*, entries_before: int, ledger_path: Path) -> str:
    """Describe what the requests recorded after a point in ``cost.jsonl`` cost.

    Parameters
    ----------
    entries_before
        How many entries ``cost.jsonl`` held before the requests.
    ledger_path
        The output folder's ``cost.jsonl``.

    Returns
    -------
    str
        Such as ``$0.31 for 2 requests``, or ``unknown`` when a request's price is not
        known.
    """

    entries = read_ledger(ledger_path).entries[entries_before:]
    count = f"{len(entries)} request{'' if len(entries) == 1 else 's'}"
    costs = [entry.cost_usd for entry in entries]
    if any(cost is None for cost in costs):
        return f"unknown for {count}"
    total = sum((cost for cost in costs if cost is not None), start=Decimal(0))
    return f"{format_usd(total)} for {count}"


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

    async with _page_cutter(step.pdf) as cut:
        in_ranges = _InRanges(step, cut=cut)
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


def _whole_request(step: SurveyStep) -> SurveyRequest:
    """Build the survey's request about the whole PDF.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF.

    Returns
    -------
    SurveyRequest
        The request, with the whole PDF's checks and hints.
    """

    config, facts = step.config, step.facts
    return SurveyRequest(
        checks=lambda answer: run_checks(answer, facts.facts),
        hints=lambda answer: compare_with_hints(answer, facts.facts),
        pages=None,
        prompts=survey_pdf(
            facts_summary=facts.summary,
            instructions=config.advanced.survey.instructions,
            languages=config.languages,
            page_count=step.pdf.page_count,
            repeated_lines=facts.facts.repeated_lines,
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
        The run's settings.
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

    failures = mark_kept(
        failures=run_checks(answer=answer, facts=facts.facts),
        review=verification,
        saved=_merged_checks(ranges) if ranges else originals[0].checks,
    )
    checks = check_results(attempts=attempts, failures=failures)
    differences = compare_with_hints(answer, facts.facts)
    hints = hint_results(differences)
    issues = review_issues(checks)
    issues += _range_issues(ranges, listed=issues)
    issues += _review_list(hints=differences, ranges=ranges, verification=verification)
    labels = _labels(answer)
    inputs = survey_inputs(config=config, facts=facts)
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
            languages=_languages(answer, config.languages),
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


async def run_survey(
    *,
    config: Config,
    facts: PdfFacts,
    model: LedgerModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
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

    ledger_path = publication.root(config.output_folder) / LEDGER_FILE_NAME
    entries_before = len(read_ledger(ledger_path).entries)
    step = SurveyStep(
        config=config, facts=facts, model=model, on_attached=on_attached, pdf=pdf
    )
    request = _whole_request(step)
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
    path = config.output_folder / SURVEY_FILE_NAME
    write_model_atomic(model=survey, path=path)
    logger.info(
        "Survey finished: {description}; {outcome}; cost {cost}. Saved to {path}",
        cost=_spent_since(entries_before=entries_before, ledger_path=ledger_path),
        description=_describe(survey),
        outcome=_survey_outcome(survey),
        path=path,
    )
    return survey, kept.transport


def saved_survey(
    *, config: Config, facts: PdfFacts, output_folder: Path, quiet: bool = False
) -> PdfSurvey | None:
    """Return the saved survey if it can be reused.

    It can be reused when ``pdf_survey.json`` is valid, its fingerprint matches the
    survey's inputs, ``overwrite`` is not set, and it holds a verifier's review, of
    the whole PDF or of its ranges, or the survey's verifier is off. A damaged file
    gives a warning.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The measured facts the survey would use.
    output_folder
        The output folder.
    quiet
        Whether to decide without the warning and the log lines, as an estimate does.

    Returns
    -------
    PdfSurvey | None
        The saved survey, or ``None`` when the survey must run.
    """

    expected = survey_fingerprint(survey_inputs(config=config, facts=facts))
    path = output_folder / SURVEY_FILE_NAME
    for folder in dict.fromkeys((output_folder, publication.root(output_folder))):
        source = folder / SURVEY_FILE_NAME
        survey = _matching_survey(
            config=config, expected=expected, path=source, quiet=quiet
        )
        if survey is None or not _same_survey_source(facts=facts, survey=survey):
            continue
        if not quiet:
            publication.snapshot(path, source=source)
            logger.info(
                "Survey reused from {path}: {description}",
                description=_describe(survey),
                path=source,
            )
        return survey
    return None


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
            survey_pdf(
                facts_summary=facts.summary,
                instructions=survey_settings.instructions,
                languages=config.languages,
                page_count=facts.pdf.page_count,
                repeated_lines=facts.facts.repeated_lines,
            ),
            review_instructions(),
            # Checks and range reviews use measurements beyond the prompt summary.
            publication._facts_digest(facts.model_dump(mode="json")),
        ),
        prompt_version=PROMPT_VERSION,
        settings=SurveySettings(
            check_retries=survey_settings.check_retries,
            effort=survey_settings.effort,
            max_output_tokens=survey_settings.max_output_tokens,
        ),
    )
