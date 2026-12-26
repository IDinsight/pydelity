"""Judge consecutive pages and compare two independent readings of each break.

Both file hashes identify the pages used for publication. Each judgment has its
own request and retry record. A change to page metadata can therefore require
new links while leaving both judgments usable. An empty page needs no request.
"""

# Standard Library
import asyncio
import hashlib
import json

from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from decimal import Decimal
from importlib.metadata import version
from itertools import pairwise
from pathlib import Path

# Third Party Library
from loguru import logger
from pydantic import ValidationError

# Package Library
from pydelity.config.schemas import Config
from pydelity.costs.budget import BreakRequestSize, format_usd
from pydelity.costs.ledger import LEDGER_FILE_NAME, read_ledger
from pydelity.errors import OutputError
from pydelity.extracting.extraction import page_file_path, plan_pages
from pydelity.extracting.llm import _target_image
from pydelity.extracting.rendering import RENDERING_SETTINGS, PdfWorker
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline import current as publication
from pydelity.schema_versions import BREAK_SCHEMA_VERSION
from pydelity.surveying.schemas import Facts, PdfIdentity, PdfSurvey
from pydelity.utils.coroutines import _run_all, warn
from pydelity.utils.files import load_model, remove_stale_temp_files, write_model_atomic
from pydelity.utils.fingerprints import _ImagePart, _Producer, _Review, prompt_hash
from pydelity.verifying.llm import (
    JUDGE,
    VERIFIER,
    BreakInput,
    StepModel,
    _break_prompt,
    ask_model,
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
    _rechecked,
    check_results,
    compare_verdicts,
    compare_with_hints,
    hint_results,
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
    records: Sequence[_Review | None]

    def _may_disagree(self) -> bool:
        """Exclude identical answers with the same eligibility before extraction."""

        review = self.result.verification
        if review is None:
            return False
        first, second = self.records
        return isinstance(second, _Producer) and (
            not isinstance(first, _Producer)
            or first.evidence != second.evidence
            or first.exhausted_strict != second.exhausted_strict
            or self.result.verdict != review.verdict
        )


@dataclass(frozen=True)
class _StepRun:
    """What the break tasks of one call to `verify_breaks` share.

    Attributes
    ----------
    entries_before
        How many entries ``cost.jsonl`` held when the step started, so a break's
        cost counts only this step's requests.
    model
        The step's model and settings.
    output_folder
        The output folder.
    worker
        The PyMuPDF worker, with the PDF open.
    """

    entries_before: int
    model: StepModel
    output_folder: Path
    worker: PdfWorker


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


def _break_file_name(earlier_page_index: int) -> str:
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


def _can_disagree(*, config: Config, index: int, pdf: PdfIdentity) -> bool:
    """Allow for a retained second judgment until both pages are known."""

    source = _saved_break(
        earlier_page_index=index, output_folder=config.output_folder, quiet=True
    )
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


def _cost_of_break(*, page_index: int, run: _StepRun) -> str:
    """Describe what this step's requests for one break cost.

    Parameters
    ----------
    page_index
        The page before the break (0-based), which the break's ledger lines carry.
    run
        The step's shared state, for the output folder and where this step's
        entries in ``cost.jsonl`` start.

    Returns
    -------
    str
        Such as ``$0.06 for 2 requests``, or ``unknown`` when a request's price is
        not known.
    """

    ledger = read_ledger(publication.root(run.output_folder) / LEDGER_FILE_NAME)
    entries = [
        entry
        for entry in ledger.entries[run.entries_before :]
        if entry.step == "page_breaks" and entry.page_index == page_index
    ]
    count = f"{len(entries)} request{'' if len(entries) == 1 else 's'}"
    costs = [entry.cost_usd for entry in entries]
    if any(cost is None for cost in costs):
        return f"unknown for {count}"
    total = sum((cost for cost in costs if cost is not None), start=Decimal(0))
    return f"{format_usd(total)} for {count}"


def _current_break(
    *, folder: Path, records: Sequence[_Review], result: BreakFile
) -> bool:
    """Rebuild a publication from the selected survey and current page bytes."""

    inputs = result.inputs
    survey = PdfSurvey.model_validate_json(publication.read(folder / "pdf_survey.json"))
    context = inputs.context
    if (
        _damage(result)
        or inputs.pdf_sha256 != survey.inputs.pdf_sha256
        or context.page_count != len(survey.facts.pages)
        or context.continuation_notes != survey.profile.continuation_notes
        or context.start_markers != survey.profile.start_markers
        or inputs.prompt_version != PROMPT_VERSION
    ):
        return False
    pages = []
    for link in (inputs.earlier, inputs.later):
        page = _read_current(
            page_file_path(output_folder=folder, page_index=link.page_index)
        )
        if page is None or page.sha256 != link.page_file_sha256:
            return False
        pages.append(page)
    plan = _plan_break(
        earlier=pages[0],
        inputs=inputs,
        later=pages[1],
        source=_Source(records=records, result=result),
        verify=result.verification is not None,
    )
    return plan.saved == result


def _damage(break_file: BreakFile) -> str | None:
    """Tell why a verdict file that loaded cannot be used, if it cannot.

    Parameters
    ----------
    break_file
        The loaded verdict file.

    Returns
    -------
    str | None
        Why the file is damaged, or ``None`` when it is not.
    """

    found_major = break_file.schema_version.split(".", maxsplit=1)[0]
    major = BREAK_SCHEMA_VERSION.split(".", maxsplit=1)[0]
    if found_major == major:
        return None
    name = _break_file_name(break_file.earlier_page_index)
    return (
        f"{name} has schema version {break_file.schema_version}; this pydelity "
        f"reads version {major}.x"
    )


async def _judge_break(planned: "PlannedBreak", *, run: _StepRun) -> BreakFile:
    """Request only missing judgments and save the first before a needed second."""

    request = await _break_input(planned=planned, run=run)
    first = planned._first
    second = planned._second
    if JUDGE in planned._jobs:
        judged = await ask_model(agent=JUDGE, model=run.model, request=request)
        first = _KeptVerdict(
            checks=check_results(attempts=judged.attempts, failures=judged.failures),
            verdict=judged.verdict,
        )
        if VERIFIER in planned._jobs:
            publication._hold_judgment(
                path=run.output_folder / _break_file_name(planned.earlier_page_index),
                result=_break_file(first=first, judgment="model", planned=planned),
            )
    if first is None:
        raise RuntimeError("Missing first break judgment.")
    if VERIFIER in planned._jobs:
        checked = await ask_model(agent=VERIFIER, model=run.model, request=request)
        second = _KeptVerdict(
            checks=check_results(attempts=checked.attempts, failures=checked.failures),
            verdict=checked.verdict,
        )
    break_file = _break_file(
        first=first, judgment="model", planned=planned, second=second
    )
    _save_break(break_file=break_file, output_folder=run.output_folder)
    _log_break(
        break_file=break_file,
        outcome=f"{len(break_file.issues)} review issues, "
        f"{_verifier_outcome(break_file.verification)}, "
        f"{_cost_of_break(page_index=planned.earlier_page_index, run=run)}",
    )
    return break_file


def _judgment(
    *,
    agent: str,
    planned: "PlannedBreak",
    record: _Review | None,
    result: BreakFile | BreakVerification,
) -> _KeptVerdict | None:
    """Require a matching request and recheck just this producer's answer."""

    if not isinstance(record, _Producer) or record.agent != agent:
        return None
    images = planned._images
    if images is None or record.evidence.parts != list(images):
        return None
    expected = (
        planned.fingerprint
        if agent == JUDGE
        else _break_prompt(
            agent=agent, images=images, inputs=planned.inputs, prompts=planned._prompts
        )
    )
    if record.prompt_sha256 != expected:
        return None
    checks = _rechecked(
        earlier=planned.earlier.page_file,
        later=planned.later.page_file,
        record=record,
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
        images = (_visible(earlier.page_file), _visible(later.page_file))
    plans = publication._break_plans()
    key = prompt_hash(inputs, images, source)
    if key in plans:
        return plans[key]._requested(verify=verify)
    prompts = judge_break(
        context=inputs.context, earlier=earlier.page_file, later=later.page_file
    )
    digest = (
        _break_prompt(agent=JUDGE, images=images, inputs=inputs, prompts=prompts)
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
            planned, _available_for_assembly=result == previous, _result=result
        )
    else:
        planned = _replay(planned=planned, source=source)
    plans[key] = planned
    return planned._requested(verify=verify)


def _possible_decisions(
    *, breaks: Sequence["PlannedBreak"] | None, config: Config, pdf: PdfIdentity
) -> int:
    """Count breaks that might need arbitration before all verdicts are known.

    With new reviews off, a fresh first judgment can disagree with a retained
    second judgment. Until both pages are known, disclose that possibility.
    Once both are current, use their actual plans.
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
            possible += _can_disagree(config=config, index=index, pdf=pdf)
        elif item._second is not None:
            result = item._result
            if result is None or (
                result.verification is not None and result.verification.differences
            ):
                possible += 1
    return possible


def _read_current(path: Path) -> "CurrentPage | None":
    """Read a page file with the SHA-256 of its bytes.

    Parameters
    ----------
    path
        The page file.

    Returns
    -------
    CurrentPage | None
        The page file and its hash, or ``None`` when the file is absent or does not
        validate.
    """

    try:
        data = publication.read(path)
    except FileNotFoundError:
        return None
    try:
        page_file = PageFile.model_validate_json(data)
    except ValidationError:
        return None
    return CurrentPage(
        page_file=page_file, sha256=f"sha256:{hashlib.sha256(data).hexdigest()}"
    )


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
        _jobs=(JUDGE,) if first is None else (),
        _result=result,
        _second=second,
    )


def _save_break(break_file: BreakFile, *, output_folder: Path) -> None:
    """Write a break's verdict file atomically.

    Parameters
    ----------
    break_file
        The verdict file.
    output_folder
        The output folder.
    """

    write_model_atomic(
        model=break_file,
        path=output_folder / _break_file_name(break_file.earlier_page_index),
    )


def _saved_break(
    *, earlier_page_index: int, output_folder: Path, quiet: bool
) -> _Source | None:
    """Inspect the owned answers without publishing either one."""

    name = _break_file_name(earlier_page_index)
    path = output_folder / name
    candidate = publication._page_result(model_type=BreakFile, path=path)
    if candidate is not None:
        result, records = candidate
        if not _damage(result):
            return _Source(records=records, result=result)
    if not quiet and (candidate is not None or publication.damaged(path)):
        damage = load_model(model_type=BreakFile, path=path).damage
        number = earlier_page_index + 1
        warn(
            f"{damage or name}, judging the break after page {number} "
            f"(pages {number} and {number + 1}) again",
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


def _visible(page: PageFile) -> _ImagePart:
    """Use the extractor's proven target, excluding neighbors and supplements."""

    image = _target_image(inputs=page.inputs, record=publication._page_record(page))
    if image is None:
        raise OutputError("Missing visible page image.")._for_display()
    return image


def _write_local_breaks(
    *,
    breaks: Sequence["PlannedBreak"],
    on_written: Callable[[BreakFile], None],
    output_folder: Path,
) -> None:
    """Publish local changes and empty breaks before any request or refusal."""

    folder = output_folder / BREAKS_FOLDER_NAME
    publication._check_destination(folder)
    folder.mkdir(exist_ok=True, parents=True)
    for leftover in remove_stale_temp_files(folder):
        logger.debug("Removed {path}, left by an interrupted write", path=leftover)

    for planned in breaks:
        if planned.saved is not None or planned._jobs:
            continue
        result = planned._result
        if result is None:
            raise RuntimeError("Missing local break result.")
        _save_break(break_file=result, output_folder=output_folder)
        _log_break(break_file=result, outcome="no request, updated local verdict file")
        on_written(result)


@dataclass(frozen=True)
class CurrentPage:
    """A current page file, as written, with the SHA-256 of its bytes.

    Attributes
    ----------
    page_file
        The page file.
    sha256
        ``sha256:`` digest of the page file's bytes on disk.
    """

    page_file: PageFile
    sha256: str

    @property
    def page_index(self) -> int:
        """The page (0-based)."""

        return self.page_file.page_index


@dataclass(frozen=True)
class PlannedBreak:
    """The two pages, their selected judgments and any pending requests."""

    earlier: CurrentPage
    fingerprint: str
    inputs: BreakInputs
    later: CurrentPage
    _images: tuple[_ImagePart, _ImagePart] | None
    _prompts: BreakPrompts
    _available_for_assembly: bool = False
    _first: _KeptVerdict | None = None
    _jobs: tuple[str, ...] = ()
    _result: BreakFile | None = None
    _second: _KeptVerdict | None = None

    def _requested(self, *, verify: bool) -> "PlannedBreak":
        """Add a missing review only when requested for a nonempty pair."""

        if verify and self._images is not None and self._second is None:
            return replace(self, _jobs=(*self._jobs, VERIFIER))
        return self

    @property
    def earlier_page_index(self) -> int:
        """The page before the break (0-based), which names the break."""

        return self.earlier.page_index

    @property
    def saved(self) -> BreakFile | None:
        """Return only a complete, unchanged file eligible for publication."""

        return self._result if self._available_for_assembly and not self._jobs else None


def break_file_path(*, earlier_page_index: int, output_folder: Path) -> Path:
    """Return the path of a break's verdict file.

    Parameters
    ----------
    earlier_page_index
        The page before the break (0-based).
    output_folder
        The output folder.

    Returns
    -------
    Path
        ``<output folder>/page_breaks/<NNNN>-<NNNN>.json``, with both page indexes
        in four or more digits.
    """

    return output_folder / _break_file_name(earlier_page_index)


def current_pages(
    *,
    config: Config,
    extracted: Collection[int],
    output_folder: Path,
    survey: PdfSurvey,
) -> dict[int, CurrentPage]:
    """Read the page files page-break verification may judge breaks from.

    Only a selected page can receive a local rewrite. During execution
    read its bytes after publication. For an estimate use the bytes that
    extraction would write, leaving the saved file untouched.

    Parameters
    ----------
    config
        The run's settings.
    extracted
        The pages (0-based) page extraction wrote a page file for in this run.
    output_folder
        The output folder.
    survey
        The survey.

    Returns
    -------
    dict[int, CurrentPage]
        The current page files by page index. A page missing from it lacks a
        current page file.
    """

    others = [
        page_index
        for page_index in range(len(survey.facts.pages))
        if page_index not in extracted
    ]
    planned = {
        page.page_index: page
        for page in plan_pages(
            config=config,
            output_folder=output_folder,
            page_indexes=others,
            quiet=True,
            survey=survey,
        )
    }

    current = {}
    for page_index in range(len(survey.facts.pages)):
        page = planned.get(page_index)
        path = page_file_path(output_folder=output_folder, page_index=page_index)
        if page is not None and page._stored is None:
            digest = publication._page_preview(path)
            if page.saved is not None and digest is not None:
                current[page_index] = CurrentPage(page_file=page.saved, sha256=digest)
            continue
        read = _read_current(path)
        if read is not None:
            current[page_index] = read
    return current


def plan_breaks(
    *,
    config: Config,
    output_folder: Path,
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
    output_folder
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
            else _saved_break(
                earlier_page_index=earlier.page_index,
                output_folder=output_folder,
                quiet=quiet,
            )
        )
        one = _plan_break(
            earlier=earlier,
            inputs=inputs,
            later=later,
            source=source,
            verify=config.verify_page_breaks,
        )
        if not quiet and one._jobs == (VERIFIER,):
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
            judge=JUDGE in planned._jobs,
            verifier=VERIFIER in planned._jobs,
        )
        for planned in breaks
        if planned._jobs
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


async def verify_breaks(
    *,
    breaks: Sequence[PlannedBreak],
    model: StepModel,
    on_written: Callable[[BreakFile], None],
    output_folder: Path,
    pdf_path: Path,
) -> None:
    """Run the pending judgments, saving each completed break independently.

    Parameters
    ----------
    breaks
        The pairs with at least one pending judgment.
    model
        The step's model and settings.
    on_written
        Record a complete result even if a later break fails.
    output_folder
        The selected result directory.
    pdf_path
        The source of both upright page images.
    """

    limit = asyncio.Semaphore(model.settings.concurrent_breaks)
    async with PdfWorker(digest=breaks[0].inputs.pdf_sha256, path=pdf_path) as worker:
        run = _StepRun(
            entries_before=len(
                read_ledger(publication.root(output_folder) / LEDGER_FILE_NAME).entries
            ),
            model=model,
            output_folder=output_folder,
            worker=worker,
        )

        async def limited(planned: PlannedBreak) -> None:
            """Judge a break once fewer than the limit are running."""

            async with limit:
                break_file = await _judge_break(planned=planned, run=run)
            on_written(break_file)

        await _run_all([limited(planned) for planned in breaks])
