"""Judge consecutive pages and compare two independent readings of each break.

Both file hashes identify the pages used for publication. Each judgment has its
own request and retry record. A change to page metadata can therefore require
new links while leaving both judgments usable. An empty page needs no request.
"""

# Standard Library
import asyncio
import json

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from functools import cached_property
from importlib.metadata import version
from itertools import pairwise

# Third Party Library
from loguru import logger

# Package Library
from pydelity.config.schemas import Config
from pydelity.costs.budget import BreakRequestSize
from pydelity.costs.schemas import Job, PageTarget
from pydelity.errors import OutputError, for_display
from pydelity.extracting.extraction import PlannedPage, page_file_name
from pydelity.extracting.llm import target_image
from pydelity.extracting.rendering import (
    RENDERING_SETTINGS,
    PdfWorker,
    page_visibility_sha256,
)
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline.current import Basis, OutputFolder
from pydelity.schema_versions import BREAK_SCHEMA_VERSION
from pydelity.surveying.schemas import Facts, PdfIdentity, PdfSurvey
from pydelity.utils.answers import (
    issue_requests,
    matching_producer,
    prove_requests,
)
from pydelity.utils.coroutines import run_all, warn
from pydelity.utils.files import digest, model_bytes
from pydelity.utils.fingerprints import (
    ProducerRecord,
    PromptImage,
    ReviewRecord,
    prompt_hash,
)
from pydelity.verifying.llm import (
    JUDGE,
    VERIFIER,
    BreakInput,
    StepModel,
    ask_model,
    break_prompt,
)
from pydelity.verifying.prompts import (
    PROMPT_VERSION,
    BreakPrompts,
    judge_break,
    judge_instructions,
)
from pydelity.verifying.schemas import (
    BreakCheckResult,
    BreakContext,
    BreakFile,
    BreakInputs,
    BreakPage,
    BreakSettings,
    BreakVerdict,
    BreakVerification,
    Judgment,
)
from pydelity.verifying.validators import (
    check_results,
    compare_verdicts,
    compare_with_hints,
    hint_results,
    rechecked,
    review_issues,
    run_checks,
)

# The size of a break's request before the survey has made the hints its
# instructions hold, in characters, without the pages: the instructions with the
# hints, plus the verdict format. Rounded up from the largest measured on real
# surveys, 28,618.
_INSTRUCTIONS_ALLOWANCE_CHARS = 29_000

# The size of one page's details in a break's requests before its page file exists,
# in characters, beyond twice its text-layer characters. Rounded up from real runs
# of 2 to 257 pages and the test answers for the 1965 scan, so that no run's breaks
# together come out smaller than measured. The scan's form pages, which have no
# text layer, needed the most, 5,710.
# Allow for a short sequence of crossing fragments in the page evidence.
_PAGE_ALLOWANCE_CHARS = 6_400

# The folder in the output folder that holds the verdict files,
# ``page_breaks/<NNNN>-<NNNN>.json``.
BREAKS_FOLDER_NAME = "page_breaks"


@dataclass(frozen=True)
class _KeptVerdict:
    """One eligible judgment and its own current checks."""

    checks: list[BreakCheckResult]
    verdict: BreakVerdict


@dataclass(frozen=True)
class _Source:
    """The owned file and independent request records that survived inspection."""

    result: BreakFile
    records: Sequence[ReviewRecord | None]

    def _may_disagree(self) -> bool:
        """Exclude identical answers with the same eligibility before extraction."""

        review = self.result.verification
        if review is None:
            return False
        first, second = self.records
        return isinstance(second, ProducerRecord) and (
            not isinstance(first, ProducerRecord)
            or first.evidence != second.evidence
            or first.exhausted_strict != second.exhausted_strict
            or self.result.verdict != review.verdict
        )


@dataclass(frozen=True)
class _StepRun:
    """What the break tasks of one call to `verify_breaks` share.

    Attributes
    ----------
    folder
        The output folder.
    model
        The step's model and settings.
    worker
        The PyMuPDF worker, with the PDF open.
    """

    folder: OutputFolder
    model: StepModel
    worker: PdfWorker


def _basis(break_file: BreakFile) -> Basis:
    """Describe what a saved break depends on."""

    return Basis(
        key=break_file.fingerprint,
        links={
            page_file_name(page.page_index): page.page_file_sha256
            for page in (break_file.inputs.earlier, break_file.inputs.later)
        },
    )


def _break_context(*, config: Config, survey: PdfSurvey) -> BreakContext:
    """Collect what every break's requests share: the survey's hints and settings.

    Parameters
    ----------
    config
        The run's settings, for page-break verification's instructions.
    survey
        The survey, for its continuation notes, its start markers and the page
        count.

    Returns
    -------
    BreakContext
        The context, the same for every break of the PDF.
    """

    return BreakContext(
        continuation_notes=survey.profile.continuation_notes,
        instructions=config.advanced.page_breaks.instructions,
        page_count=len(survey.facts.pages),
        start_markers=survey.profile.start_markers,
    )


def _break_file(
    *,
    first: _KeptVerdict,
    judgment: Judgment,
    planned: "PlannedBreak",
    previous: BreakFile | None = None,
    second: _KeptVerdict | None = None,
) -> BreakFile:
    """Recompute the hints, disagreement and issues on the selected judgments."""

    earlier, later = planned.earlier.page_file, planned.later.page_file
    hints = hint_results(
        compare_with_hints(
            context=planned.inputs.context,
            earlier=earlier,
            later=later,
            verdict=first.verdict,
        )
    )
    verification = None
    if second is not None:
        verification = BreakVerification(
            attempts=second.checks[0].attempts,
            checks=second.checks,
            differences=compare_verdicts(
                kept=first.verdict,
                page_index=earlier.page_index,
                verifier=second.verdict,
            ),
            verdict=second.verdict,
        )
    return BreakFile(
        checks=first.checks,
        earlier_page_index=earlier.page_index,
        fingerprint=planned.fingerprint,
        hints=hints,
        inputs=planned.inputs,
        issues=review_issues(
            checks=first.checks,
            earlier=earlier,
            hints=hints,
            later=later,
            verdict=first.verdict,
            verification=verification,
        ),
        judged_at=previous.judged_at if previous else datetime.now(UTC),
        judgment=judgment,
        later_page_index=later.page_index,
        pydelity_version=previous.pydelity_version if previous else version("pydelity"),
        schema_version=BREAK_SCHEMA_VERSION,
        verdict=first.verdict,
        verification=verification,
    )


async def _break_input(planned: "PlannedBreak", *, run: _StepRun) -> BreakInput:
    """Render a break's two pages upright and gather what the models are given.

    Parameters
    ----------
    planned
        The break.
    run
        The step's shared state, for the PDF worker.

    Returns
    -------
    BreakInput
        The break's context, both page files and both upright images.
    """

    earlier, later = planned.earlier.page_file, planned.later.page_file
    return BreakInput(
        context=planned.inputs.context,
        earlier=earlier,
        earlier_image=await run.worker.page_image(
            page_index=earlier.page_index, rotation=earlier.rotation
        ),
        later=later,
        later_image=await run.worker.page_image(
            page_index=later.page_index, rotation=later.rotation
        ),
    )


def _break_inputs(
    *,
    config: Config,
    context: BreakContext,
    earlier: "CurrentPage",
    later: "CurrentPage",
    survey: PdfSurvey,
) -> BreakInputs:
    """Collect what a break's verdict with these settings depends on.

    Parameters
    ----------
    config
        The run's settings.
    context
        The context every break of the PDF shares.
    earlier
        The page before the break, with the hash of its page file.
    later
        The page after the break, with the hash of its page file.
    survey
        The survey, which identifies the PDF.

    Returns
    -------
    BreakInputs
        The inputs, as stored in the verdict file.
    """

    return BreakInputs(
        context=context,
        earlier=BreakPage(
            page_file_sha256=earlier.sha256, page_index=earlier.page_index
        ),
        later=BreakPage(page_file_sha256=later.sha256, page_index=later.page_index),
        model=config.page_breaks_model.setting,
        pdf_sha256=survey.inputs.pdf_sha256,
        prompt_version=PROMPT_VERSION,
        rendering=RENDERING_SETTINGS,
        settings=_break_settings(config),
    )


def _break_label(earlier_page_index: int) -> str:
    """Name a break for log lines and warnings.

    Parameters
    ----------
    earlier_page_index
        The page before the break (0-based).

    Returns
    -------
    str
        Such as ``Break after page 4 (pages 4 and 5)``.
    """

    number = earlier_page_index + 1
    return f"Break after page {number} (pages {number} and {number + 1})"


def _break_settings(config: Config) -> BreakSettings:
    """Collect the settings that can change either judgment of a break."""

    settings = config.advanced.page_breaks
    return BreakSettings(
        check_retries=settings.check_retries,
        effort=settings.effort,
        max_output_tokens=settings.max_output_tokens,
    )


def _can_disagree(
    *, config: Config, folder: OutputFolder, index: int, pdf: PdfIdentity
) -> bool:
    """Allow for a retained second judgment until both pages are known."""

    source = _saved_break(index, folder=folder, quiet=True)
    if source is None or not source._may_disagree():
        return False
    inputs = source.result.inputs
    return (
        inputs.pdf_sha256 == pdf.sha256
        and inputs.model == config.page_breaks_model.setting
        and inputs.settings == _break_settings(config)
        and inputs.context.instructions == config.advanced.page_breaks.instructions
        and inputs.prompt_version == PROMPT_VERSION
    )


def _current_break(
    *,
    pages: tuple["CurrentPage", "CurrentPage"],
    records: Sequence[ReviewRecord],
    result: BreakFile,
    survey: PdfSurvey,
) -> bool:
    """Rebuild a saved break from the survey and its two current pages."""

    earlier, later = pages
    inputs = result.inputs
    context = inputs.context
    if (
        context.page_count != len(survey.facts.pages)
        or context.continuation_notes != survey.profile.continuation_notes
        or context.start_markers != survey.profile.start_markers
        or inputs.prompt_version != PROMPT_VERSION
        or inputs.earlier.page_file_sha256 != earlier.sha256
        or inputs.later.page_file_sha256 != later.sha256
    ):
        return False
    plan = _plan_break(
        earlier=earlier,
        inputs=inputs,
        later=later,
        source=_Source(records=records, result=result),
        verify=result.verification is not None,
    )
    return plan.saved == result


async def _judge_break(planned: "PlannedBreak", *, run: _StepRun) -> BreakFile:
    """Request only missing judgments and save the first before a needed second."""

    request = await _break_input(planned=planned, run=run)
    first = planned._first
    second = planned._second
    if JUDGE in planned.jobs:
        judged = await ask_model(agent=JUDGE, model=run.model, request=request)
        first = _KeptVerdict(
            checks=check_results(attempts=judged.attempts, failures=judged.failures),
            verdict=judged.verdict,
        )
        if VERIFIER in planned.jobs:
            _save_break(
                _break_file(first=first, judgment="model", planned=planned),
                folder=run.folder,
                hold=True,
                model=run.model,
            )
    if first is None:
        raise RuntimeError("Missing first break judgment.")
    if VERIFIER in planned.jobs:
        checked = await ask_model(agent=VERIFIER, model=run.model, request=request)
        second = _KeptVerdict(
            checks=check_results(attempts=checked.attempts, failures=checked.failures),
            verdict=checked.verdict,
        )
    break_file = _break_file(
        first=first, judgment="model", planned=planned, second=second
    )
    _save_break(break_file, folder=run.folder, model=run.model)
    _log_break(
        break_file=break_file,
        outcome=f"{len(break_file.issues)} review issues, "
        f"{_verifier_outcome(break_file.verification)}, "
        f"{run.model.model.progress(planned.earlier_page_index)}",
    )
    return break_file


def _judgment(
    *,
    agent: str,
    planned: "PlannedBreak",
    record: ReviewRecord | None,
    result: BreakFile | BreakVerification,
) -> _KeptVerdict | None:
    """Require a matching request and recheck just this producer's answer."""

    images = planned._images
    if record is None or record.agent != agent or images is None:
        return None
    expected = (
        planned.fingerprint
        if agent == JUDGE
        else break_prompt(
            agent=agent,
            images=images,
            inputs=planned.inputs,
            prompts=planned._prompts,
            recover_obscured=planned._recovers,
        )
    )
    producer = matching_producer(record, parts=images, prompt_sha256=expected)
    if producer is None:
        return None
    checks = rechecked(
        earlier=planned.earlier.page_file,
        later=planned.later.page_file,
        record=producer,
        result=result,
        retries=planned.inputs.settings.check_retries,
    )
    return (
        None if checks is None else _KeptVerdict(checks=checks, verdict=result.verdict)
    )


def _log_break(break_file: BreakFile, *, outcome: str) -> None:
    """Log a break's line once its verdict file is written.

    Parameters
    ----------
    break_file
        The verdict file.
    outcome
        How the verdict was made, such as ``0 review issues, no verifier; $0.06 for
        1 request``.
    """

    pieces = len(break_file.verdict.pieces)
    logger.info(
        "{label}: {continuation}, {outcome}",
        continuation=f"continues, {pieces} piece{'' if pieces == 1 else 's'}"
        if break_file.verdict.continues
        else "nothing continues",
        label=_break_label(break_file.earlier_page_index),
        outcome=outcome,
    )


def _no_content_break(
    *, empty: Sequence[int], planned: "PlannedBreak", previous: BreakFile | None
) -> BreakFile:
    """Derive a local verdict whenever either page contains only furniture."""

    verdict = BreakVerdict(
        caption_links=[],
        containers=[],
        continues=False,
        mismatched_boxes=[],
        pieces=[],
        reason=f"{_pages_phrase(empty)} no content items, so nothing can carry on "
        "across the break.",
    )
    failures = run_checks(
        earlier=planned.earlier.page_file,
        later=planned.later.page_file,
        verdict=verdict,
    )
    return _break_file(
        first=_KeptVerdict(
            checks=check_results(attempts=0, failures=failures), verdict=verdict
        ),
        judgment="no_content",
        planned=planned,
        previous=previous,
    )


def _pages_phrase(page_indexes: Sequence[int]) -> str:
    """Name one or two pages as the subject of a sentence about them.

    Parameters
    ----------
    page_indexes
        One or two pages (0-based), in page order.

    Returns
    -------
    str
        Such as ``Page 5 has`` or ``Pages 4 and 5 have``.
    """

    numbers = [index + 1 for index in page_indexes]
    if len(numbers) == 1:
        return f"Page {numbers[0]} has"
    return f"Pages {numbers[0]} and {numbers[1]} have"


def _pages_without_content(*, earlier: PageFile, later: PageFile) -> list[int]:
    """Find either page with no item outside the page furniture."""

    return [
        page.page_index
        for page in (earlier, later)
        if all(item.role == "artifact" for item in page.items)
    ]


def _plan_break(
    *,
    earlier: "CurrentPage",
    inputs: BreakInputs,
    later: "CurrentPage",
    source: _Source | None,
    verify: bool,
) -> "PlannedBreak":
    """Separate the current file links from the evidence for each judgment."""

    images = None
    empty = _pages_without_content(earlier=earlier.page_file, later=later.page_file)
    if not empty:
        images = (earlier.visible, later.visible)
    prompts = judge_break(
        context=inputs.context, earlier=earlier.page_file, later=later.page_file
    )
    digest = (
        break_prompt(
            agent=JUDGE,
            images=images,
            inputs=inputs,
            prompts=prompts,
            recover_obscured=earlier.page_file.inputs.recover_obscured,
        )
        if images is not None
        else prompt_hash(inputs, empty)
    )
    planned = PlannedBreak(
        _images=images,
        _prompts=prompts,
        earlier=earlier,
        fingerprint=digest,
        inputs=inputs,
        later=later,
    )
    if empty:
        previous = (
            source.result if source and source.result.judgment == "no_content" else None
        )
        result = _no_content_break(empty=empty, planned=planned, previous=previous)
        planned = replace(
            planned, _available_for_assembly=result == previous, result=result
        )
    else:
        planned = _replay(planned=planned, source=source)
    return planned._requested(verify=verify)


def _replay(*, planned: "PlannedBreak", source: _Source | None) -> "PlannedBreak":
    """Select either judgment even when the other needs a fresh request."""

    first = second = None
    previous = source.result if source is not None else None
    if (
        source is not None
        and source.result.judgment == "model"
        and source.result.inputs.prompt_version == planned.inputs.prompt_version
    ):
        first = _judgment(
            agent=JUDGE, planned=planned, record=source.records[0], result=source.result
        )
        if source.result.verification is not None:
            second = _judgment(
                agent=VERIFIER,
                planned=planned,
                record=source.records[1],
                result=source.result.verification,
            )
    result = None
    if first is not None:
        result = _break_file(
            first=first,
            judgment="model",
            planned=planned,
            previous=previous,
            second=second,
        )
    return replace(
        planned,
        _available_for_assembly=result is not None and result == previous,
        _first=first,
        _second=second,
        jobs=(JUDGE,) if first is None else (),
        result=result,
    )


def _save_break(
    break_file: BreakFile,
    *,
    folder: OutputFolder,
    hold: bool = False,
    model: StepModel | None = None,
) -> None:
    """Write a break's verdict file, out of sight while its review is pending."""

    name = break_file_name(break_file.earlier_page_index)
    record = folder.record(name)
    requests = issue_requests(
        break_file,
        completed={} if model is None else model.model.completed,
        origin=folder.origin(name, key=break_file.fingerprint),
        previous=[] if record is None else record.requests,
        visibility_sha256=page_visibility_sha256(),
    )
    folder.save(
        name, replace(_basis(break_file), requests=requests), data=break_file, hold=hold
    )


def _saved_break(
    earlier_page_index: int, *, folder: OutputFolder, quiet: bool
) -> _Source | None:
    """Return the saved judgments of a break, each with the record that proves it."""

    name = break_file_name(earlier_page_index)
    saved = prove_requests(
        folder.saved(name, model_type=BreakFile),
        visibility_sha256=page_visibility_sha256(),
    )
    if saved is not None:
        return _Source(records=saved.records, result=saved.file)
    if not quiet and folder.damaged(name):
        number = earlier_page_index + 1
        warn(
            f"{folder.problem(name, model_type=BreakFile)}, judging the break after "
            f"page {number} (pages {number} and {number + 1}) again",
            code="damaged_output",
            details={"file": name},
        )
    return None


def _text_chars(prompts: BreakPrompts) -> int:
    """Count the characters of a request's instructions and text parts.

    Parameters
    ----------
    prompts
        The request's prompts.

    Returns
    -------
    int
        The length of the instructions and both page texts.
    """

    return (
        len(prompts.system_message)
        + len(prompts.earlier_text)
        + len(prompts.later_text)
    )


def _verifier_outcome(verification: BreakVerification | None) -> str:
    """Describe the verifier's judgment for the break's log line.

    Parameters
    ----------
    verification
        The verifier's second judgment, or ``None`` when no verifier ran.

    Returns
    -------
    str
        ``verifier agrees`` when its verdict matches the kept verdict, such as
        ``verifier differs in 2 places`` when it does not, or ``no verifier``.
    """

    if verification is None:
        return "no verifier"
    count = len(verification.differences)
    if not count:
        return "verifier agrees"
    return f"verifier differs in {count} place{'' if count == 1 else 's'}"


@dataclass(frozen=True)
class CurrentPage:
    """A current page file, as written, with the SHA-256 of its bytes.

    Attributes
    ----------
    page_file
        The page file.
    request
        The record of the request that gave the page's answer.
    sha256
        ``sha256:`` digest of the page file's bytes on disk.
    """

    page_file: PageFile
    request: ReviewRecord = field(repr=False)
    sha256: str

    @property
    def page_index(self) -> int:
        """The page (0-based)."""

        return self.page_file.page_index

    @cached_property
    def visible(self) -> PromptImage:
        """The page's own image as its extractor saw it."""

        image = target_image(inputs=self.page_file.inputs, record=self.request)
        if image is None:
            raise for_display(OutputError("Missing visible page image."))
        return image


@dataclass(frozen=True)
class PlannedBreak:
    """The two pages, their selected judgments and any pending requests."""

    earlier: CurrentPage
    fingerprint: str
    inputs: BreakInputs
    later: CurrentPage
    _images: tuple[PromptImage, PromptImage] | None
    _prompts: BreakPrompts
    _available_for_assembly: bool = False
    _first: _KeptVerdict | None = None
    jobs: tuple[str, ...] = ()
    result: BreakFile | None = None
    _second: _KeptVerdict | None = None

    @property
    def _recovers(self) -> bool:
        """Say whether the pages were read with their covered content."""

        return self.earlier.page_file.inputs.recover_obscured

    def _requested(self, *, verify: bool) -> "PlannedBreak":
        """Add a missing review only when requested for a nonempty pair."""

        if verify and self._images is not None and self._second is None:
            return replace(self, jobs=(*self.jobs, VERIFIER))
        return self

    @property
    def earlier_page_index(self) -> int:
        """The page before the break (0-based), which names the break."""

        return self.earlier.page_index

    @property
    def saved(self) -> BreakFile | None:
        """Return only a complete, unchanged file eligible for publication."""

        return self.result if self._available_for_assembly and not self.jobs else None


def break_file_name(earlier_page_index: int) -> str:
    """Name a break's verdict file relative to the output folder.

    Parameters
    ----------
    earlier_page_index
        The page before the break (0-based).

    Returns
    -------
    str
        Such as ``page_breaks/0003-0004.json``.
    """

    return (
        f"{BREAKS_FOLDER_NAME}/{earlier_page_index:04d}-{earlier_page_index + 1:04d}"
        ".json"
    )


def current_break(
    earlier_page_index: int,
    *,
    folder: OutputFolder,
    pages: Mapping[int, CurrentPage],
    survey: PdfSurvey,
) -> BreakFile | None:
    """Return a shown verdict if it still follows from its two pages.

    Parameters
    ----------
    earlier_page_index
        The page before the break (0-based).
    folder
        The output folder.
    pages
        The folder's current pages by index.
    survey
        The folder's survey.

    Returns
    -------
    BreakFile | None
        The verdict file, or None when it is missing or no longer current.
    """

    earlier = pages.get(earlier_page_index)
    later = pages.get(earlier_page_index + 1)
    source = _saved_break(earlier_page_index, folder=folder, quiet=True)
    if earlier is None or later is None or source is None:
        return None
    result = source.result
    records = [record for record in source.records if record is not None]
    if (
        len(records) == len(source.records)
        and folder.holds(break_file_name(earlier_page_index), _basis(result))
        and _current_break(
            pages=(earlier, later), records=records, result=result, survey=survey
        )
    ):
        return result
    return None


def current_pages(
    pages: Sequence[PlannedPage], *, folder: OutputFolder
) -> dict[int, CurrentPage]:
    """Identify the page files that page-break verification can judge breaks from.

    An estimate identifies a page that extraction would save again by the bytes it
    would write, and leaves the saved file untouched.

    Parameters
    ----------
    pages
        The planned pages. One that still needs a request is left out.
    folder
        The output folder.

    Returns
    -------
    dict[int, CurrentPage]
        The current page files by page index.
    """

    current = {}
    for planned in pages:
        page = (
            None if planned.saved is None else saved_page(planned.saved, folder=folder)
        )
        if page is None:
            continue
        if planned.rewrite:
            page = replace(page, sha256=digest(model_bytes(page.page_file)))
        current[planned.page_index] = page
    return current


def plan_breaks(
    *,
    config: Config,
    folder: OutputFolder,
    pages: Sequence[CurrentPage],
    quiet: bool = False,
    survey: PdfSurvey,
) -> list[PlannedBreak]:
    """Decide which breaks to judge and which verdict files to reuse.

    Each judgment must match its own request and pass the current retry rules.
    Local changes to the published links or findings require a rewrite.

    Parameters
    ----------
    config
        The run's settings.
    folder
        The output folder.
    pages
        The current page file of every page of the PDF, in page order.
    quiet
        Whether to plan without the warnings and the log lines, as an estimate does.
    survey
        The survey.

    Returns
    -------
    list[PlannedBreak]
        One entry per break, in page order.
    """

    context = _break_context(config=config, survey=survey)
    planned = []
    for earlier, later in pairwise(pages):
        inputs = _break_inputs(
            config=config, context=context, earlier=earlier, later=later, survey=survey
        )
        source = (
            None
            if config.overwrite
            else _saved_break(earlier.page_index, folder=folder, quiet=quiet)
        )
        one = _plan_break(
            earlier=earlier,
            inputs=inputs,
            later=later,
            source=source,
            verify=config.verify_page_breaks,
        )
        if not quiet and one.jobs == (VERIFIER,):
            logger.info(
                "{label}: no verifier judged it, so the verifier judges it now and the "
                "judge's verdict is kept"
                if one._available_for_assembly
                else "{label}: keeping the judge's verdict for a fresh review",
                label=_break_label(earlier.page_index),
            )
        planned.append(one)

    reused = sum(planned_break.saved is not None for planned_break in planned)
    if quiet:
        return planned
    logger.info(
        "Page-break verification: {breaks}, {reused} reused, {judge} to judge",
        breaks=f"{len(planned)} break" + ("" if len(planned) == 1 else "s"),
        judge=len(planned) - reused,
        reused=reused,
    )
    return planned


def possible_decisions(
    *,
    breaks: Sequence["PlannedBreak"] | None,
    config: Config,
    folder: OutputFolder,
    pdf: PdfIdentity,
) -> int:
    """Count breaks that might need arbitration before all verdicts are known.

    With new reviews off, a fresh first judgment can disagree with a retained
    second judgment. Until both pages are known, disclose that possibility.
    Once both are current, use their actual plans.

    Parameters
    ----------
    breaks
        The planned breaks, or ``None`` when the pages are not known yet.
    config
        The run's settings.
    folder
        The output folder.
    pdf
        The PDF and its number of pages.

    Returns
    -------
    int
        How many breaks can still need the third model.
    """

    count = pdf.page_count - 1
    if config.verify_page_breaks:
        return count
    if config.overwrite:
        return 0
    known = {item.earlier_page_index: item for item in breaks or ()}
    possible = 0
    for index in range(count):
        item = known.get(index)
        if item is None:
            possible += _can_disagree(
                config=config, folder=folder, index=index, pdf=pdf
            )
        elif item._second is not None:
            result = item.result
            if result is None or (
                result.verification is not None and result.verification.differences
            ):
                possible += 1
    return possible


def request_sizes(breaks: Sequence[PlannedBreak]) -> list[BreakRequestSize]:
    """Measure the requests of the breaks to judge, for the cost estimate.

    Parameters
    ----------
    breaks
        The breaks to judge, from `plan_breaks`. A break with a page that has no
        content items needs no request and is left out.

    Returns
    -------
    list[BreakRequestSize]
        The request size of each break the models would judge, in the order of
        ``breaks``. The judge and the verifier send the same request, and a break
        whose verdict file keeps the judge's verdict needs only the verifier's.
    """

    verdict_format = len(json.dumps(BreakVerdict.model_json_schema()))
    return [
        BreakRequestSize(
            chars=_text_chars(planned._prompts) + verdict_format,
            job=Job(
                agent=JUDGE,
                step="page_breaks",
                target=PageTarget(planned.earlier_page_index),
            ),
            judge=JUDGE in planned.jobs,
            verifier=VERIFIER in planned.jobs,
        )
        for planned in breaks
        if planned.jobs
    ]


def request_sizes_before_pages(
    *,
    config: Config,
    earlier_page_indexes: Sequence[int],
    facts: Facts,
    survey: PdfSurvey | None,
) -> list[BreakRequestSize]:
    """Size the request of breaks whose page files do not exist yet.

    The instructions are measured from the survey when it exists, and are otherwise
    an allowance with the user's instructions added. Each page adds an allowance
    plus twice its text-layer characters.

    Parameters
    ----------
    config
        The run's settings.
    earlier_page_indexes
        The breaks, each by the page before it (0-based).
    facts
        The measured facts, for each page's text-layer characters.
    survey
        The survey, or ``None`` before it has run.

    Returns
    -------
    list[BreakRequestSize]
        Each break's request size, in the order of ``earlier_page_indexes``. Each
        break needs the judge, since it has no verdict yet.
    """

    if survey is None:
        instructions = _INSTRUCTIONS_ALLOWANCE_CHARS + len(
            config.advanced.page_breaks.instructions or ""
        )
    else:
        context = _break_context(config=config, survey=survey)
        instructions = len(judge_instructions(context)) + len(
            json.dumps(BreakVerdict.model_json_schema())
        )
    return [
        BreakRequestSize(
            chars=instructions
            + sum(
                _PAGE_ALLOWANCE_CHARS + 2 * facts.pages[page_index].text.chars
                for page_index in (index, index + 1)
            ),
            judge=True,
            verifier=config.verify_page_breaks,
        )
        for index in earlier_page_indexes
    ]


def saved_page(page: PageFile, *, folder: OutputFolder) -> CurrentPage | None:
    """Identify a saved page file, for the breaks beside it and the document.

    Parameters
    ----------
    page
        The page file's contents.
    folder
        The output folder.

    Returns
    -------
    CurrentPage | None
        The page with its recorded request and digest, or None without a record.
    """

    record = folder.record(page_file_name(page.page_index))
    if record is None:
        return None
    return CurrentPage(page_file=page, request=record.requests[0], sha256=record.sha256)


def show_breaks(breaks: Sequence[PlannedBreak], *, folder: OutputFolder) -> None:
    """Show the checked verdicts and withdraw the others in one save.

    Parameters
    ----------
    breaks
        The planned breaks.
    folder
        The output folder.
    """

    folder.select(
        {
            break_file_name(planned.earlier_page_index): None
            if planned.saved is None
            else _basis(planned.saved)
            for planned in breaks
        }
    )


async def verify_breaks(
    breaks: Sequence[PlannedBreak],
    *,
    folder: OutputFolder,
    model: StepModel,
    on_written: Callable[[BreakFile], None],
    worker: PdfWorker,
) -> None:
    """Run the pending judgments, saving each completed break independently.

    Parameters
    ----------
    breaks
        The pairs with at least one pending judgment.
    folder
        The output folder.
    model
        The step's model and settings.
    on_written
        Record a complete result even if a later break fails.
    worker
        The run's PDF worker, which draws both upright page images.
    """

    limit = asyncio.Semaphore(model.settings.concurrent_breaks)
    run = _StepRun(folder=folder, model=model, worker=worker)

    async def limited(planned: PlannedBreak) -> None:
        """Judge a break once fewer than the limit are running."""

        async with limit:
            break_file = await _judge_break(planned=planned, run=run)
        on_written(break_file)

    await run_all([limited(planned) for planned in breaks])


def write_local_breaks(
    breaks: Sequence[PlannedBreak],
    *,
    folder: OutputFolder,
    on_written: Callable[[BreakFile], None],
) -> None:
    """Save the verdicts that need no request and differ from the saved ones.

    Parameters
    ----------
    breaks
        The planned breaks.
    folder
        The output folder.
    on_written
        Record each verdict once it is saved.
    """

    folder.make_folders([BREAKS_FOLDER_NAME])
    for planned in breaks:
        result = planned.result
        if planned.saved is not None or planned.jobs or result is None:
            continue
        _save_break(result, folder=folder)
        _log_break(break_file=result, outcome="no request, updated local verdict file")
        on_written(result)
