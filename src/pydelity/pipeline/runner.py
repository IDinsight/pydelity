"""The run: open the PDF, prepare the output folder, run the steps, write ``run.json``.

`run_pipeline` is the whole run: the survey, page extraction, page-break
verification, assembly, translation when ``translate_to`` is set, then the domain
schema unless ``document_only`` is on, then projection unless ``document_only`` or
``schema_only`` is on. Which schema the domain schema uses is settled at the start of
a run that includes it, before any request. With ``pause`` on, a run stops after a
step that wrote new output, a new survey, new page files or new verdict files, so
that output can be checked before the next step is paid for. It also stops before
translation and the domain schema when assembly asked the model for a decision, a
chain or the outline, before the domain schema when translation asked for new
translations, and before projection when the domain schema asked for a new proposal
or mapping. Page-break verification, assembly, the domain schema and projection run
only when every page of the PDF has a current page file, and a PDF of one page has no
breaks to verify but is assembled. `run_measure`, `run_estimate`, `run_survey_step`,
`run_extraction_step`, `run_page_breaks_step`, `run_assembly_step`,
`run_translation_step`, `run_schema_step` and `run_projection_step` do parts of it
for the Python API's ``measure``, ``estimate``, ``survey``, ``extract``,
``verify_breaks``, ``assemble``, ``translate``, ``propose_schema`` and ``project``,
which write no ``run.json`` and no report and never pause. `load_run` reads a folder
back.

The initial spending decision covers the pending requests and disclosed
conditions through this call's endpoint. Only models with planned requests
need keys. An estimate can use a checked first judgment while its independent
review is pending. A disagreement can change arbitration, joins and later
requests. The run checks the revised plan, credentials and ``max_cost`` before
sending changed work.

``run.json`` is written when the run starts, with status ``running``, and again when
it ends: ``completed``, ``paused`` (after a new survey, new page files or new verdict
files, or before translation, the domain schema or projection), ``failed``,
``stopped`` (a ``max_cost`` no or a declined confirmation) or ``interrupted`` (Ctrl+C,
or a canceled ``arun``). The run writes it, and then ``report.html``, before the error
goes on to the caller, so every file in the folder stays valid. The run then logs a
summary of how it ended, what it cost and the review issues.
"""

# Standard Library
import asyncio
import json
import re
import secrets

from collections import Counter
from collections.abc import AsyncGenerator, Callable, Collection, Mapping, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from functools import partial
from importlib.metadata import version
from itertools import groupby
from pathlib import Path

# Third Party Library
from loguru import logger
from pydantic import BaseModel

# Package Library
from pydelity.assembling.assembly import (
    ASSEMBLY_FOLDER_NAME,
    DOCUMENT_FILE_NAME,
    AssemblyPlan,
    AssemblyResult,
    assemble_document,
    chain_request_sizes_before_verdicts,
    current_document,
    document_basis,
    outline_request_size_before_verdicts,
    plain_request_sizes_before_verdicts,
    plan_assembly,
)
from pydelity.assembling.chains import unit_texts
from pydelity.assembling.llm import StepModel as AssemblyStepModel
from pydelity.assembling.schemas import ChainAnswerFile, ChainWindow, DocumentFile
from pydelity.config.loading import read_api_key
from pydelity.config.schemas import Config, config_file, parse_pages
from pydelity.costs import accounting
from pydelity.costs.budget import (
    SUMMARY_LOG_KEY,
    TYPICAL_PACK_CHARS_PER_PAGE,
    ApprovedWork,
    AssemblyRequestSize,
    OverMaxCostDecision,
    SpendDeclinedError,
    SpendGuard,
    conditional_batches,
    conditional_schema,
    dependent_estimates,
    estimate_assembly,
    estimate_extraction,
    estimate_page_breaks,
    estimate_projection,
    estimate_run,
    estimate_schema,
    estimate_translation,
    format_accounting,
    format_usd,
)
from pydelity.costs.ledger import LEDGER_FILE_NAME
from pydelity.costs.schemas import (
    Accounting,
    CostEstimate,
    Growth,
    JobTarget,
    StepEstimate,
    caller_estimate,
    conditional_estimate,
    is_incomplete,
)
from pydelity.errors import (
    BudgetExceededError,
    ConfigError,
    OutputError,
    PdfError,
    PydelityError,
    display_message,
    for_display,
)
from pydelity.extracting.extraction import (
    FIGURES_FOLDER_NAME,
    PAGES_FOLDER_NAME,
    PlannedPage,
    check_page_writes,
    current_page,
    extract_pages,
    has_page,
    page_file_name,
    prepare_prompts,
    report_pages,
    request_sizes,
    request_sizes_before_survey,
    restore_pages,
    show_pages,
)
from pydelity.extracting.llm import StepModel
from pydelity.extracting.rendering import PdfWorker
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline.current import (
    Basis,
    OutputFolder,
    inspect_output,
    open_output,
)
from pydelity.pipeline.schemas import (
    RUN_FILE_NAME,
    BreakCounts,
    PageCounts,
    PdfRecord,
    RunCost,
    RunRecord,
    RunResult,
    RunStatus,
    StepRecord,
    StepStatus,
    WarningItem,
)
from pydelity.projecting.projection import (
    DOMAIN_COVERAGE_FILE_NAME,
    DOMAIN_FILE_NAME,
    PROJECTION_FOLDER_NAME,
    ProjectionPlan,
    ProjectionResult,
    current_projection,
    make_projection,
    plan_projection,
    window_request_sizes_before_notes,
)
from pydelity.projecting.schemas import DomainCoverageFile, DomainFile
from pydelity.proposing.domain_schema import (
    SCHEMA_FOLDER_NAME,
    SCHEMA_NOTES_FILE_NAME,
    SCHEMA_PROPOSED_FILE_NAME,
    SchemaPlan,
    SchemaResult,
    SchemaSource,
    current_notes,
    make_schema,
    plan_schema,
    resolve_schema_source,
    schema_changed,
)
from pydelity.proposing.prompts import (
    mapper_instructions,
    proposer_instructions,
)
from pydelity.proposing.schemas import MappingAnswer, ProposalAnswer, SchemaNotesFile
from pydelity.providers.factory import build_model, output_mode
from pydelity.providers.ledger_model import LedgerContext, LedgerModel
from pydelity.providers.profiles import PdfTransport, parse_model
from pydelity.report.html import ReportInputs, recovery_notice, write_report
from pydelity.report.images import render_pages
from pydelity.report.schemas import ReportManifest
from pydelity.review import ReviewIssue
from pydelity.schema_versions import RUN_SCHEMA_VERSION
from pydelity.surveying.facts import (
    FACTS_FILE_NAME,
    current_facts,
    measure_facts,
)
from pydelity.surveying.schemas import PdfFacts, PdfSurvey
from pydelity.surveying.survey import (
    SURVEY_FILE_NAME,
    current_survey,
    plan_survey,
    publish_survey,
    run_survey,
)
from pydelity.translating.translation import (
    TRANSLATION_FOLDER_NAME,
    TranslationPlan,
    TranslationResult,
    current_translations,
    is_current_translation,
    plan_translation,
    retained_plain_hashes,
    translate_document,
    translation_plain_request_sizes_before_document,
    translation_request_sizes_before_document,
)
from pydelity.utils.coroutines import (
    IssuedWarning,
    collect_warnings,
    run_in_daemon_thread,
    running_step,
    wait_for_worker,
    warn,
)
from pydelity.utils.files import DamagedFileError
from pydelity.utils.fingerprints import fingerprint
from pydelity.utils.pdf import PdfInfo, PdfSnapshot, read_snapshot
from pydelity.verifying.llm import StepModel as BreakStepModel
from pydelity.verifying.prompts import json_line
from pydelity.verifying.schemas import BreakFile
from pydelity.verifying.verification import (
    BREAKS_FOLDER_NAME,
    CurrentPage,
    PlannedBreak,
    break_file_name,
    current_break,
    current_pages,
    plan_breaks,
    possible_decisions,
    request_sizes_before_pages,
    saved_page,
    show_breaks,
    verify_breaks,
    write_local_breaks,
)
from pydelity.verifying.verification import request_sizes as break_request_sizes

# Assembly's name in ``run.json``, ``cost.jsonl`` and the review list.
_ASSEMBLY_STEP = "assembly"

# Page-break verification's name in ``run.json``, ``cost.jsonl`` and the review list.
_BREAKS_STEP = "page_breaks"

# Page extraction's name in ``run.json``, ``cost.jsonl`` and the review list.
_EXTRACTION_STEP = "extraction"

# Projection's name in ``run.json``, ``cost.jsonl`` and the review list.
_PROJECTION_STEP = "projection"

# Omitting the flag alone leaves a config file's overwrite setting in effect.
_RESUME_AFTER_OVERWRITE = (
    "With overwrite on, paid work starts again at the survey. "
    "--yes (-y) accepts that work without asking. To resume, omit --overwrite "
    "(-o) and set overwrite to false in your config file (overwrite=False in Python)."
)

# How many review issues the summary lists; ``run.json`` holds them all.
_REVIEW_ISSUES_LISTED = 10

# The domain schema's name in ``run.json``, ``cost.jsonl`` and the review list.
_SCHEMA_STEP = "schema"

# The survey step's name in ``run.json``, ``cost.jsonl`` and the review list.
_SURVEY_STEP = "survey"

# Translation's name in ``run.json``, ``cost.jsonl`` and the review list.
_TRANSLATION_STEP = "translation"

# What a step's requests depend on, for the log when they differ from the first plan.
_REASONS = {
    _ASSEMBLY_STEP: "Assembly after the break judgments",
    _BREAKS_STEP: "Break judgments with the extracted pages",
    _EXTRACTION_STEP: "Extraction with the surveyed pages",
    _PROJECTION_STEP: "Projection after schema mapping and window placement",
    _SCHEMA_STEP: "Domain schema with the assembled document",
    _SURVEY_STEP: "Survey of the selected PDF",
    _TRANSLATION_STEP: "Translation with the assembled text",
}

# Each step's title in the cost estimate's lines.
_TITLES = {
    _ASSEMBLY_STEP: "Assembly",
    _BREAKS_STEP: "Page-break verification",
    _EXTRACTION_STEP: "Extraction",
    _PROJECTION_STEP: "Projection",
    _SCHEMA_STEP: "Domain schema",
    _SURVEY_STEP: "Survey",
    _TRANSLATION_STEP: "Translation",
}

# Asks whether to go ahead and spend, given the cost estimate.
type SpendConfirmation = Callable[[CostEstimate], bool]


@dataclass(frozen=True)
class _BreakEstimate:
    """Keep known page pairs with their costs and any pause or pending input."""

    pages: Mapping[int, CurrentPage] = field(default_factory=dict)
    pending: bool = False
    planned: Sequence[PlannedBreak] = ()
    steps: list[StepEstimate] = field(default_factory=list)


@dataclass(frozen=True)
class _Opened:
    """The checked PDF and output folder that a call works with.

    Attributes
    ----------
    folder
        The output folder.
    journal
        What the output folder has spent.
    pdf
        The PDF.
    selected
        The page indexes selected for extraction.
    snapshot
        The PDF's bytes, as read when the call started.
    worker
        The PDF worker, open until the call ends.
    """

    folder: OutputFolder
    journal: accounting.Journal
    pdf: PdfInfo
    selected: list[int]
    snapshot: PdfSnapshot
    worker: PdfWorker


@dataclass(frozen=True)
class _Preview:
    """What every estimate of the steps ahead reads.

    Attributes
    ----------
    config
        The run's settings, with the last step and the pauses of this call.
    facts
        The facts, for the page count and each page's text-layer characters.
    folder
        The output folder, which an estimate only reads.
    source
        The schema the domain schema would use, or ``None`` when the run does not
        include the step.
    """

    config: Config
    facts: PdfFacts
    folder: OutputFolder
    source: SchemaSource | None


@dataclass
class _Step:
    """What one step of a run has done, for ``run.json``.

    Attributes
    ----------
    name
        The step, such as ``survey``.
    started_at
        When the step started (UTC).
    breaks
        How many breaks the step judged and reused, for page-break verification.
    ended_at
        When the step ended (UTC), once it has.
    error
        Why the step failed or stopped, if it did.
    outputs
        The files and folders the step wrote or reused, by name.
    pages
        How many pages the step selected, extracted and reused, for a step that
        works page by page.
    status
        How the step ended, or ``None`` while it runs.
    transport
        How the step's last request carried the PDF, when one did.
    """

    name: str
    started_at: datetime
    breaks: BreakCounts | None = None
    ended_at: datetime | None = None
    error: str | None = None
    outputs: list[str] = field(default_factory=list)
    pages: PageCounts | None = None
    status: StepStatus | None = None
    transport: PdfTransport | None = None

    def end(self, status: StepStatus, *, error: BaseException | None = None) -> None:
        """Record how the step ended, and when.

        Parameters
        ----------
        status
            How the step ended.
        error
            Why the step failed or stopped, if it did.
        """

        self.ended_at = datetime.now(UTC)
        self.error = None if error is None else _describe_error(error)
        self.status = status

    def record_transport(self, transport: PdfTransport) -> None:
        """Record how the step's requests carry the PDF, as soon as it is attached.

        Parameters
        ----------
        transport
            ``upload`` or ``request``.
        """

        self.transport = transport


@dataclass
class _Run:
    """What a run has done so far, for ``run.json``.

    Attributes
    ----------
    config
        The run's settings.
    folder
        The output folder.
    guard
        The run's ``max_cost`` guard, which every step's requests share, so the run
        asks for a decision at most once.
    journal
        What the output folder has spent.
    pdf
        The PDF.
    run_id
        The run's ID.
    snapshot
        The PDF's bytes, as read when the run started.
    started_at
        When the run started (UTC).
    worker
        The run's PDF worker, which every step shares. It is open until the run ends.
    warnings
        The warnings issued so far, in order, each with the step that issued it.
    break_pages
        The page files page-break verification read, by page index, which can include
        pages the run did not select.
    breaks
        The verdict files by the page before each break, reused or written so far.
    chains_asked
        How many chains assembly asked the model about, once it assembled the
        document.
    copied
        How many texts translation copied as their translations, already in the
        language, once it translated the document.
    decisions_asked
        How many breaks assembly asked the model to decide, once it assembled the
        document.
    document
        The document, once assembled or reused.
    domain
        The filled domain, once written or reused.
    domain_coverage
        The coverage report, once written or reused.
    facts
        The facts, once measured or reused.
    outline_asked
        Whether assembly asked the model for the outline, once it assembled the
        document.
    pages
        The page files by page index, reused or written so far. They include the
        current pages that were not selected.
    plain_asked
        How many texts assembly sent for their plain versions, once it assembled
        the document.
    planned
        What is decided for each page of the PDF, in page order. An entry is replaced
        once its page file is written.
    projects
        Whether the run includes projection, settled at its start.
    reviewed
        How many answers assembly's verifier reviewed, once it assembled the
        document.
    schema_asked
        Whether the domain schema asked for a proposal or a mapping, once it made
        its notes.
    schema_notes
        The domain schema's notes, once written or reused.
    schema_source
        The schema the domain schema uses, settled at the start of a run that
        includes the step, else ``None``.
    selected
        The selected pages' indexes, in order.
    steps
        The steps that started, in the order they started.
    survey
        The survey, once made or reused.
    translation_plain_asked
        How many translations translation sent for their plain versions, once it
        translated the document.
    translation_reviewed
        How many answers translation's verifier reviewed, once it translated the
        document.
    translations_asked
        How many texts translation sent for their translations, once it translated
        the document.
    windows_asked
        How many windows projection asked for their answers, once it wrote
        ``domain.json``.
    windows_reviewed
        How many windows' answers projection's verifier reviewed, once it wrote
        ``domain.json``.
    """

    config: Config
    folder: OutputFolder
    guard: SpendGuard
    journal: accounting.Journal
    pdf: PdfInfo
    run_id: str
    snapshot: PdfSnapshot
    started_at: datetime
    worker: PdfWorker
    warnings: list[IssuedWarning] = field(default_factory=list)
    break_pages: dict[int, PageFile] = field(default_factory=dict)
    breaks: dict[int, BreakFile] = field(default_factory=dict)
    chains_asked: int = 0
    copied: int = 0
    decisions_asked: int = 0
    document: DocumentFile | None = None
    domain: DomainFile | None = None
    domain_coverage: DomainCoverageFile | None = None
    facts: PdfFacts | None = None
    outline_asked: bool = False
    pages: dict[int, PageFile] = field(default_factory=dict)
    plain_asked: int = 0
    planned: list[PlannedPage] = field(default_factory=list)
    projects: bool = False
    reviewed: int = 0
    schema_asked: bool = False
    schema_notes: SchemaNotesFile | None = None
    schema_source: SchemaSource | None = None
    selected: list[int] = field(default_factory=list)
    steps: list[_Step] = field(default_factory=list)
    survey: PdfSurvey | None = None
    translation_plain_asked: int = 0
    translation_reviewed: int = 0
    translations_asked: int = 0
    windows_asked: int = 0
    windows_reviewed: int = 0

    def preview(self, *, pause: bool) -> _Preview:
        """Describe this call's own stopping point to the estimates of later steps.

        Parameters
        ----------
        pause
            Whether the run pauses after a step that asks for new answers.

        Returns
        -------
        _Preview
            What the estimates read.
        """

        if self.facts is None:
            raise RuntimeError("an estimate needs the facts")
        config = self.config.model_copy(
            update={
                "document_only": self.schema_source is None,
                "pause": pause,
                "schema_only": self.schema_source is not None and not self.projects,
            }
        )
        return _Preview(
            config=config,
            facts=self.facts,
            folder=self.folder,
            source=self.schema_source,
        )


def _accounting_warnings(history: Accounting) -> list[WarningItem]:
    """Describe gaps separately from responses whose model has no price."""

    items: list[WarningItem] = []
    if is_incomplete(history):
        message = (
            "Spend history is incomplete. "
            f"The output folder has a {format_accounting(history)}."
        )
        affected = _affected_runs(history)
        if affected:
            message += f" Affected runs include {affected}."
        items.append(
            WarningItem(
                code="incomplete_accounting",
                details=history.model_dump(exclude={"by_run", "by_step"}, mode="json"),
                message=message,
                step=None,
            )
        )
    if history.unpriced_requests:
        count = history.unpriced_requests
        items.append(
            WarningItem(
                code="unpriced_model",
                details={"unpriced_requests": history.unpriced_requests},
                message=(
                    f"The price is unknown for {count} recorded "
                    f"response{'' if count == 1 else 's'} in this output folder."
                ),
                step=None,
            )
        )
    return items


def _affected_runs(history: Accounting) -> str:
    """Show only generated run IDs and recognized step names in warnings."""

    labels = []
    for run_id, run in history.by_run.items():
        if not is_incomplete(run) or not re.fullmatch(
            r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}", run_id
        ):
            continue
        steps = ", ".join(
            name
            for name, group in run.by_step.items()
            if name in _TITLES and is_incomplete(group)
        )
        labels.append(f"{run_id} ({steps})" if steps else run_id)
    return ", ".join(labels)


def _after_assembly(plan: AssemblyPlan, *, preview: _Preview) -> list[StepEstimate]:
    """Disclose later steps a review could bring forward into this run."""

    config, source = preview.config, preview.source
    estimates = _after_kept_answers(plan, preview=preview)
    if not config.pause or not plan.verify or plan.decisions_to_ask:
        return estimates

    # A new decision always pauses the run. Only a review of a saved
    # decision can remove the need to ask about a pending chain.
    if plan.to_ask and not plan.decisions_to_send:
        return estimates
    included = {step.name for step in estimates}
    # An outline correction can change the schema input, but it cannot
    # remove a pending translation or the pause after it.
    reviews_outline = plan.outline_to_send is not None and _SCHEMA_STEP in included
    if not (plan.decisions_to_send or plan.chains_to_send or reviews_outline):
        return estimates

    if config.translate_to is not None and _TRANSLATION_STEP not in included:
        translation = estimate_translation(config=config, plain=(), translations=())
        estimates.append(
            conditional_estimate(
                translation,
                [Growth.REMOVED_PAUSE, *conditional_batches(config)],
                verify=config.verify_translation,
            )
        )
    if source is None:
        return estimates
    if _SCHEMA_STEP not in included:
        kind = "proposal" if source.schema is None else "mapping"
        schema = estimate_schema(config=config, kind=kind, size=None)
        estimates.append(
            conditional_estimate(
                conditional_schema(schema, config=config),
                [Growth.REMOVED_PAUSE],
                verify=config.verify_schema,
            )
        )
    if not config.schema_only and _PROJECTION_STEP not in included:
        projection = estimate_projection(config=config, windows=())
        estimates.append(
            conditional_estimate(
                projection, [Growth.REMOVED_PAUSE], verify=config.verify_projection
            )
        )
    return estimates


def _after_kept_answers(plan: AssemblyPlan, *, preview: _Preview) -> list[StepEstimate]:
    """Estimate later requests assuming pending reviews keep their answers.

    Build a preview only from current inputs. Execution plans each step again
    from the actual kept answers, including any corrections.
    """

    config = preview.config
    if config.translate_to is None and preview.source is None:
        return []
    document = plan.estimate_document()
    if document is not None and plan.saved is None:
        document = current_translations(
            document,
            config=config,
            folder=preview.folder,
            previous=plan.previous,
            publish=False,
        )
    if document is None and config.pause:
        return []
    estimates = []
    if document is None:
        estimates = _translation_before_document(preview)
    elif config.translate_to is not None:
        translation = plan_translation(
            document, config=config, folder=preview.folder, quiet=True
        )
        estimate = translation.estimate(config)
        # An outline review can change the schema pack, but translation reads
        # the units themselves. Only decisions and joins can change those texts.
        if plan.decisions_to_send or plan.chains_to_send:
            estimate = conditional_estimate(
                estimate, conditional_batches(config), verify=config.verify_translation
            )
        estimates.append(estimate)
        if config.pause and _new_translations_planned(translation):
            return estimates
    if preview.source is not None:
        later = _schema_estimate(
            document, preview=preview, projects=not config.schema_only
        )
        # A decision or join correction can change the printed evidence.
        if document is not None and (plan.decisions_to_send or plan.chains_to_send):
            later[0] = conditional_schema(later[0], config=config)
        estimates += later
    return estimates


def _after_pages(
    *,
    follows: Collection[str] | None = None,
    pages: Mapping[int, CurrentPage],
    preview: _Preview,
    survey: PdfSurvey | None,
    to_extract: Collection[int],
) -> list[StepEstimate]:
    """Preview breaks and reachable document work for estimates and consent.

    A standalone call can stop at the breaks or before a later document step.
    A full estimate uses the configured pauses and endpoint.
    """

    breaks = _breaks_estimate(
        pages=pages, preview=preview, survey=survey, to_extract=to_extract
    )
    if not breaks.steps and preview.facts.pdf.page_count > 1:
        return []
    if follows is not None and _ASSEMBLY_STEP not in follows:
        return breaks.steps
    later = _assembly_estimate(breaks=breaks, preview=preview, survey=survey)
    if follows is not None:
        later = [step for step in later if step.name in follows]
    return breaks.steps + later


def _after_survey(
    planned: Sequence[PlannedPage],
    *,
    preview: _Preview,
    selected: Sequence[int],
    survey: PdfSurvey,
) -> list[StepEstimate]:
    """Estimate page extraction, then the later steps up to the next pause.

    Parameters
    ----------
    planned
        What is decided for each page of the PDF, in page order.
    preview
        What the estimates read.
    selected
        The selected pages' indexes.
    survey
        The saved survey.

    Returns
    -------
    list[StepEstimate]
        The estimates, in step order.
    """

    config, folder = preview.config, preview.folder
    plan = [planned[index] for index in selected]
    to_extract = [page for page in plan if page.saved is None]
    extraction = estimate_extraction(
        config=config, pages=request_sizes(to_extract, survey=survey)
    )
    if folder.recover_obscured and any(
        page.evidence.source is not None for page in plan
    ):
        extraction = conditional_estimate(
            extraction, [Growth.CHANGED_VIEW], verify=config.verify_extraction
        )
    if config.pause and (to_extract or any(page.rewrite for page in plan)):
        return [extraction]
    # A run saves the pages that changed without a request before it goes on.
    current = [*plan, *_unselected_pages(planned, selected=selected)]
    check_page_writes(current, folder=folder)
    return [
        extraction,
        *_after_pages(
            pages=current_pages(current, folder=folder),
            preview=preview,
            survey=survey,
            to_extract={page.page_index for page in to_extract},
        ),
    ]


def _amount_text(step: StepEstimate) -> str:
    """Write how many pages or breaks a step's estimate covers, for its line.

    Parameters
    ----------
    step
        The step's estimate.

    Returns
    -------
    str
        Such as ``8 pages, `` or ``7 breaks, ``, or nothing for the survey.
    """

    if step.pages is not None:
        return f"{_pages_text(step.pages)}, "
    if step.breaks is not None:
        return f"{_breaks_text(step.breaks)}, "
    return ""


async def _ask_before_spending(
    run: _Run, *, confirm: SpendConfirmation | None, steps: list[StepEstimate]
) -> None:
    """Check all remaining work against the spending decision and ``max_cost``.

    If the expected cost would take the folder over ``max_cost``, only the guard's
    over-``max_cost`` question is asked. Otherwise ``confirm`` is called, if given.
    Later steps refine their estimates without repeating the question.

    Parameters
    ----------
    run
        The run, for its ``max_cost`` guard.
    confirm
        Returns whether to continue. ``None`` continues without asking.
    steps
        Current estimates through the next pause or the selected endpoint, starting
        with the step about to run.

    Raises
    ------
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    MissingApiKeyError
        If a model with planned requests has no key.
    SpendDeclinedError
        If ``confirm`` declines or the work falls outside the selected plan.
    """

    if run.guard.plan.approval is not None:
        current, *following = dependent_estimates(config=run.config, steps=steps)
        await run.guard.revise(
            current, following=following, reason=_REASONS[current.name]
        )
        return

    estimate = _estimate_cost(
        config=run.config, guard=run.guard, journal=run.journal, steps=steps
    )
    # Check the actual spending plan without delaying validation of a
    # reusable survey when an interrupted run is inspected.
    await asyncio.to_thread(
        _check_outputs, follows={step.name for step in estimate.steps}, run=run
    )
    # Conditional work needs a key only if replanning adds a request.
    for step in estimate.steps:
        if step.planned_requests:
            read_api_key(parse_model(step.model).provider)
    summary = logger.bind(**{SUMMARY_LOG_KEY: True})
    summary.info(
        "This plan covers PDF {digest} for this run only. "
        "Selected pages for extraction are {pages}. The survey and document "
        "steps can use the whole PDF. The first spending decision covers only "
        "the listed steps, models, reviews and conditional work.",
        digest=run.pdf.sha256[:12],
        pages=_page_ranges(run.selected) or "none",
    )
    await run.guard.check(check="plan", upper_bound_usd=estimate.expected_usd)
    if not run.guard.allowed and confirm is not None:
        # The caller can keep or edit its copy.
        shown = caller_estimate(estimate)
        accepted = await run_in_daemon_thread(lambda: confirm(shown))
        if not accepted:
            raise for_display(
                SpendDeclinedError(
                    "Stopped before any model request, so nothing was spent. The "
                    "measured facts are saved."
                )
            )
    run.guard.plan.approve(
        ApprovedWork(
            config=run.config,
            pdf=run.pdf,
            recover_obscured=run.folder.recover_obscured,
            run_id=run.run_id,
            selected=frozenset(run.selected),
            steps={step.name: step for step in estimate.steps},
        )
    )


async def _assembly(
    run: _Run,
    *,
    confirm: SpendConfirmation | None,
    follows: Collection[str],
    pause: bool,
) -> None:
    """Run assembly: reuse ``document.json``, or build it and write it.

    The step is skipped when page-break verification was skipped because a page has
    no current page file, which its warning names. It is added to ``run.steps`` when
    it starts and ended when ``document.json`` is reused or written; a step that
    raises is ended by the caller.

    Parameters
    ----------
    run
        The run, which the step updates, after page-break verification. Its survey
        is set.
    confirm
        Called with the cost estimate, when no earlier step of the run made one and
        a break is to be decided, a chain asked about, the outline asked for, a text
        sent for its plain version or an answer reviewed; returns whether to
        continue. ``None`` continues without asking.
    follows
        The later steps of this run, translation, the domain schema and projection,
        that come after assembly unless the run pauses first, so an estimate made
        here covers those the run is expected to reach and checks their API keys.
    pause
        Whether the run pauses after assembly when it asks for a decision, a chain
        or the outline, before the domain schema when translation asks for new
        translations, and before projection when the domain schema asks for a
        proposal or a mapping.
    """

    config, folder, survey = run.config, run.folder, run.survey
    if survey is None:
        raise RuntimeError("assembly needs the survey")
    step = _Step(name=_ASSEMBLY_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_ASSEMBLY_STEP):
        pages = _assembly_pages(run)
        if pages is None:
            step.end("skipped")
            return
        plan = plan_assembly(
            breaks=run.breaks,
            config=config,
            folder=folder,
            pages=pages,
            survey=survey,
            translated=partial(is_current_translation, folder=folder),
        )
        plan.show_answers(folder)
        if not plan.asks_model:
            await run.guard.revise(
                plan.estimate(config), reason=_REASONS[_ASSEMBLY_STEP]
            )
        saved = plan.saved
        if (
            plan.chains
            or plan.decisions
            or plan.outline is not None
            or plan.plain_answers
            or plan.plain_batches
        ):
            step.outputs.append(f"{ASSEMBLY_FOLDER_NAME}/")
        step.outputs.append(DOCUMENT_FILE_NAME)
        if saved is not None:
            plan.show_plain(saved, folder=folder)
            # Translation checks and saves this document itself. Doing it here as well
            # could write the file twice.
            run.document = (
                saved
                if _TRANSLATION_STEP in follows
                else _publish_assembly(saved, config=config, folder=folder, plan=plan)
            )
            step.end("reused")
            return
        if plan.asks_model:
            result = await _ask_assembly_model(
                plan,
                confirm=confirm,
                follows=follows,
                pause=pause,
                run=run,
                step=step,
            )
        else:
            result = await assemble_document(
                plan,
                config=config,
                folder=folder,
                model=None,
                on_attached=step.record_transport,
                pdf=run.pdf,
                worker=run.worker,
            )
        run.document = _publish_assembly(
            result.document, config=config, folder=folder, plan=plan
        )
        run.chains_asked = result.chains_asked
        run.decisions_asked = result.decisions_asked
        run.outline_asked = result.outline_asked
        run.plain_asked = result.plain_asked
        run.reviewed = result.reviewed
    step.end("completed")


def _assembly_before_verdicts(
    *, breaks: Sequence[PlannedBreak] | None, preview: _Preview
) -> list[StepEstimate]:
    """Estimate assembly while some page files or verdicts are still pending.

    Parameters
    ----------
    breaks
        Breaks between current pages, or ``None`` before the survey.
    preview
        What the estimates read.

    Returns
    -------
    list[StepEstimate]
        The step's estimate: a possible chain across each break's two pages, the
        outline and the batches of plain versions while ``plain_text`` is on.
        A disagreement can add an arbiter request after independent review.
    """

    config, facts = preview.config, preview.facts
    estimate = estimate_assembly(
        config=config,
        outline=outline_request_size_before_verdicts(config=config, facts=facts.facts),
        plain=plain_request_sizes_before_verdicts(config=config, facts=facts.facts),
        possible_chains=chain_request_sizes_before_verdicts(
            config=config, facts=facts.facts
        ),
        possible_decisions=possible_decisions(
            breaks=breaks, config=config, folder=preview.folder, pdf=facts.pdf
        ),
    )
    if config.plain_text:
        estimate = conditional_estimate(
            estimate, [Growth.JOINED_PLAIN], verify=config.verify_assembly
        )
    return [estimate]


def _assembly_estimate(
    *, breaks: _BreakEstimate, preview: _Preview, survey: PdfSurvey | None
) -> list[StepEstimate]:
    """Estimate assembly from the current first judgment at every break.

    An independent judgment can still change the links. Keep this preview
    private and replan after all requested judgments are available.

    Parameters
    ----------
    breaks
        The current pages, the available judgments and any pending work or pause.
    preview
        What the estimates read.
    survey
        The saved survey, when available.

    Returns
    -------
    list[StepEstimate]
        The estimate of assembly, then of translation while ``translate_to`` is
        set, then of the domain schema while the run includes it, then of projection
        unless ``schema_only`` is on, leaving out each step the run would not reach.
    """

    config = preview.config
    if (
        breaks.pending
        or survey is None
        or any(one.result is None for one in breaks.planned)
    ):
        return (
            []
            if config.pause
            else _document_before_verdicts(breaks=breaks.planned, preview=preview)
        )
    count = preview.facts.pdf.page_count
    if len(breaks.pages) != count:
        return []
    # A local survey change can hide even an unchanged break on disk.
    # Use the judgments already checked against the previewed pages.
    plan = plan_assembly(
        breaks={
            one.earlier_page_index: one.result
            for one in breaks.planned
            if one.result is not None
        },
        config=config,
        folder=preview.folder,
        pages=[breaks.pages[index] for index in range(count)],
        quiet=True,
        survey=survey,
        translated=partial(is_current_translation, folder=preview.folder),
    )
    return [plan.estimate(config), *_after_assembly(plan, preview=preview)]


def _assembly_summary(document: DocumentFile, *, reused: bool, run: _Run) -> str:
    """Describe what assembly made or reused, for the step's summary line.

    Parameters
    ----------
    document
        The document assembly wrote or reused.
    reused
        Whether assembly reused ``document.json``.
    run
        The run, for the requests assembly made.

    Returns
    -------
    str
        Such as `` (40 units in the reading flow, 6 outside it; 3 chains: 2 joined,
        1 split, 1 reused)``.
    """

    count = len(document.units)
    text = (
        f" ({count} unit{'' if count == 1 else 's'} in the reading flow, "
        f"{len(document.furniture)} outside it"
    )
    answers = document.assembly.answers
    decisions = sum(answer.kind == "decision" for answer in answers)
    if decisions:
        made = 0 if reused else run.decisions_asked
        text += (
            f"; {decisions} decision{'' if decisions == 1 else 's'}: {made} made, "
            f"{decisions - made} reused"
        )
    chains = sum(answer.kind == "chain" for answer in answers)
    if chains:
        split = sum(issue.check == "chain_split" for issue in document.issues)
        joined = chains if reused else chains - run.chains_asked
        text += (
            f"; {chains} chain{'' if chains == 1 else 's'}: {chains - split} "
            f"joined, {split} split, {joined} reused"
        )
    if any(answer.kind == "outline" for answer in answers):
        headings = len(document.outline.nodes)
        made = run.outline_asked and not reused
        text += (
            f"; outline of {headings} heading{'' if headings == 1 else 's'}, "
            f"{'made' if made else 'reused'}"
        )
    if any(answer.kind == "plain" for answer in answers):
        plain = 0 if reused else run.plain_asked
        text += f"; {plain} plain version{'' if plain == 1 else 's'} made"
    reviewed = 0 if reused else run.reviewed
    if reviewed:
        text += (
            f"; {reviewed} answer{'' if reviewed == 1 else 's'} reviewed by the "
            "verifier"
        )
    return text + ")"


async def _ask_assembly_model(  # noqa: PLR0913 - the run and pause boundary
    plan: AssemblyPlan,
    *,
    confirm: SpendConfirmation | None,
    follows: Collection[str],
    pause: bool,
    run: _Run,
    step: _Step,
) -> AssemblyResult:
    """Ask the model about breaks, chains, the outline and plain versions, then build.

    When no earlier step of the run made the cost estimate, it is made here, before
    the first request.

    Parameters
    ----------
    plan
        Assembly's plan, with at least one break to decide, chain to ask about,
        outline to ask for or batch of plain versions to ask for.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    follows
        Later steps included in this run.
    pause
        Whether to stop when requests produce new answers.
    run
        The run.
    step
        Assembly's step, which records how the outline's request carries the PDF.

    Returns
    -------
    AssemblyResult
        The document, written, how many decisions and chains were asked about,
        whether the outline was asked for, and how many texts were sent for their
        plain versions.
    """

    config = run.config
    plan.plan_writes(run.folder)
    steps = [plan.estimate(config)]
    if follows:
        later = _after_assembly(plan, preview=run.preview(pause=pause))
        steps.extend(step for step in later if step.name in follows)
    # The outline's request carries the PDF. Decision and chain requests carry page
    # images. Plain-version requests carry text only.
    async with _step_model(run, confirm=confirm, pdf=run.pdf, steps=steps) as model:
        return await assemble_document(
            plan,
            config=config,
            folder=run.folder,
            model=AssemblyStepModel(
                choice=config.assembly_model,
                model=model,
                settings=config.advanced.assembly,
            ),
            on_attached=step.record_transport,
            pdf=run.pdf,
            worker=run.worker,
        )


async def _ask_projection_model(
    plan: ProjectionPlan, *, confirm: SpendConfirmation | None, run: _Run
) -> ProjectionResult:
    """Ask the model for the windows' answers or reviews, then write the outputs.

    When no earlier step of the run made the cost estimate, it is made here, before
    the first request.

    Parameters
    ----------
    plan
        Projection's plan, which asks the model.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    run
        The run.

    Returns
    -------
    ProjectionResult
        The filled domain and the coverage report, written, and that the model was
        asked.
    """

    config = run.config
    plan.plan_writes(run.folder)
    # Projection's requests carry text only.
    async with _step_model(
        run, confirm=confirm, steps=[plan.estimate(config)]
    ) as model:
        return await make_projection(
            plan,
            config=config,
            folder=run.folder,
            model=AssemblyStepModel(
                choice=config.projection_model,
                model=model,
                settings=config.advanced.projection,
            ),
        )


async def _ask_schema_model(
    plan: SchemaPlan,
    *,
    confirm: SpendConfirmation | None,
    projects: bool,
    run: _Run,
    step: _Step,
) -> SchemaResult:
    """Ask the model for the domain schema or its review, then write the step's outputs.

    When no earlier step of the run made the cost estimate, it is made here, before
    the first request.

    Parameters
    ----------
    plan
        The domain schema's plan, which asks the model.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    projects
        Whether projection follows in this run without a pause, so an estimate made
        here covers it and checks its API key.
    run
        The run.
    step
        The domain schema's step, which records how the request carries the PDF.

    Returns
    -------
    SchemaResult
        The notes, written, and that the model was asked.
    """

    config = run.config
    plan.answer.plan_write(run.folder)
    steps = [plan.estimate(config)]
    if projects:
        # Projection follows without a pause here, as the caller checked.
        steps += _projection_after_schema(plan, preview=run.preview(pause=False))
    # The initial request carries the PDF.
    async with _step_model(run, confirm=confirm, pdf=run.pdf, steps=steps) as model:
        return await make_schema(
            plan,
            config=config,
            folder=run.folder,
            model=AssemblyStepModel(
                choice=config.schema_model,
                model=model,
                settings=config.advanced.schema,
            ),
            on_attached=step.record_transport,
            pdf=run.pdf,
        )


async def _ask_translation_model(
    plan: TranslationPlan,
    *,
    confirm: SpendConfirmation | None,
    follows: Collection[str],
    pause: bool,
    run: _Run,
) -> TranslationResult:
    """Ask the model for translations and their plain versions, then write the document.

    When no earlier step of the run made the cost estimate, it is made here, before
    the first request.

    Parameters
    ----------
    plan
        Translation's plan, with at least one batch of texts or translations to ask
        for.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    follows
        The later steps, the domain schema and projection, that follow in this run
        unless it pauses before them, so an estimate made here covers them and
        checks their API keys.
    pause
        Whether the run pauses before projection when the domain schema asks for a
        proposal or a mapping, so that projection is then left out of the estimate.
    run
        The run.

    Returns
    -------
    TranslationResult
        The document, written, and how many texts were sent for their translations
        and plain versions.
    """

    config = run.config
    plan.plan_writes(run.folder)
    steps = [plan.estimate(config)]
    if _SCHEMA_STEP in follows:
        # The evidence pack leaves out translations, so the document as
        # assembled sizes the domain schema's request and projection's.
        steps += _schema_estimate(
            plan.document,
            preview=run.preview(pause=pause),
            projects=_PROJECTION_STEP in follows,
        )
    # Translation's requests carry text only.
    async with _step_model(run, confirm=confirm, steps=steps) as model:
        return await translate_document(
            plan,
            config=config,
            folder=run.folder,
            model=AssemblyStepModel(
                choice=config.translation_model,
                model=model,
                settings=config.advanced.translation,
            ),
        )


def _assembly_pages(run: _Run) -> list[CurrentPage] | None:
    """Read every page's current page file for assembly.

    Assembly needs a verdict for every break from this run's page-break verification,
    which page-break verification gives only when every page has a current page file.
    A PDF of one page has no breaks.

    Parameters
    ----------
    run
        The run, after page-break verification.

    Returns
    -------
    list[CurrentPage] | None
        Every page's current page file, in page order, or ``None`` when page-break
        verification was skipped or a page has no current page file.
    """

    count = run.pdf.page_count
    if len(run.breaks) != count - 1:
        return None
    current = _shown_pages(run)
    if len(current) != count:
        return None
    return [current[index] for index in range(count)]


def _breaks_between_saved_pages(
    *,
    config: Config,
    folder: OutputFolder,
    pages: dict[int, CurrentPage],
    survey: PdfSurvey,
) -> list[PlannedBreak]:
    """Plan only adjacent pairs that already have both current pages."""

    return [
        planned
        for index in pages
        if index + 1 in pages
        for planned in plan_breaks(
            config=config,
            folder=folder,
            pages=[pages[index], pages[index + 1]],
            quiet=True,
            survey=survey,
        )
    ]


def _breaks_estimate(
    *,
    pages: Mapping[int, CurrentPage],
    preview: _Preview,
    survey: PdfSurvey | None,
    to_extract: Collection[int],
) -> _BreakEstimate:
    """Estimate page-break verification before page extraction runs.

    Allow for both enabled judgments beside a pending page. Between current
    pages, count only pending requests. Local changes can cause a pause.

    Parameters
    ----------
    pages
        The current pages, from `current_pages`.
    preview
        What the estimates read.
    survey
        The survey, or ``None`` when it has not run yet.
    to_extract
        The pages (0-based) page extraction will extract.

    Returns
    -------
    _BreakEstimate
        The costs, pairs with current pages and any pending pages or pause.
    """

    config, facts = preview.config, preview.facts
    count = facts.pdf.page_count
    if count == 1:
        return _BreakEstimate(pages=pages, pending=bool(to_extract))
    if survey is None:
        estimates = _breaks_estimate_before_survey(
            preview=preview, to_extract=to_extract
        )
        return _BreakEstimate(pending=bool(estimates), steps=estimates)

    extracting = set(to_extract)
    if any(index not in pages and index not in extracting for index in range(count)):
        return _BreakEstimate()
    touched = [index for index in range(count - 1) if {index, index + 1} & extracting]
    unchanged = _breaks_between_saved_pages(
        config=config,
        folder=preview.folder,
        pages={i: page for i, page in pages.items() if i not in extracting},
        survey=survey,
    )
    to_judge = [planned for planned in unchanged if planned.saved is None]
    sizes = break_request_sizes(to_judge) + request_sizes_before_pages(
        config=config, earlier_page_indexes=touched, facts=facts.facts, survey=survey
    )
    return _BreakEstimate(
        pages=pages,
        pending=bool(touched) or (config.pause and bool(to_judge)),
        planned=unchanged,
        steps=[estimate_page_breaks(breaks=sizes, config=config)],
    )


def _breaks_estimate_before_survey(
    *, preview: _Preview, to_extract: Collection[int]
) -> list[StepEstimate]:
    """Estimate page-break verification before the survey runs.

    A new survey has page extraction redo the selected pages, so every break is
    counted when each other page has a page file made from this PDF, which page
    extraction might reuse. With ``overwrite`` set, it reuses none.

    Parameters
    ----------
    preview
        What the estimates read.
    to_extract
        The pages (0-based) page extraction will extract: the selected pages.

    Returns
    -------
    list[StepEstimate]
        The step's estimate, or nothing when a page that is not selected would have
        no page file to reuse.
    """

    config, facts = preview.config, preview.facts
    extracting = set(to_extract)
    others = [index for index in range(facts.pdf.page_count) if index not in extracting]
    if others and (
        config.overwrite
        or not all(has_page(index, folder=preview.folder) for index in others)
    ):
        return []
    sizes = request_sizes_before_pages(
        config=config,
        earlier_page_indexes=range(facts.pdf.page_count - 1),
        facts=facts.facts,
        survey=None,
    )
    return [estimate_page_breaks(breaks=sizes, config=config)]


def _breaks_text(count: int) -> str:
    """Write a number of breaks between pages.

    Parameters
    ----------
    count
        How many breaks.

    Returns
    -------
    str
        Such as ``1 break`` or ``7 breaks``.
    """

    return f"{count} break{'' if count == 1 else 's'}"


def _chain_windows(
    document: DocumentFile | None, *, folder: OutputFolder
) -> dict[str, list[ChainWindow]]:
    """Read the windows of each chain the document was joined from in windows.

    Only a chain answer with no review of the whole answer can have been joined in
    windows, so only those answer files are read.

    Parameters
    ----------
    document
        The document, or ``None`` when the run has none.
    folder
        The output folder.

    Returns
    -------
    dict[str, list[ChainWindow]]
        The windows of each chain answer file joined in windows of pages, by the
        file's path relative to the output folder. A file that is missing or
        damaged is left out.
    """

    found: dict[str, list[ChainWindow]] = {}
    answers = [] if document is None else document.assembly.answers
    for answer in answers:
        if answer.kind != "chain" or answer.verification is not None:
            continue
        saved = folder.saved(answer.file, model_type=ChainAnswerFile)
        if saved is not None and saved.model.windows:
            found[answer.file] = saved.model.windows
    return found


def _check_outputs(*, follows: Collection[str], run: _Run) -> None:
    """Check predictable destinations before the first request of a run."""

    names = [FACTS_FILE_NAME, SURVEY_FILE_NAME]
    if _EXTRACTION_STEP in follows:
        names += map(page_file_name, run.selected)
    if _BREAKS_STEP in follows:
        # Verification covers every adjoining pair once all pages are
        # available, even when extraction selects just one of them.
        names += map(break_file_name, range(run.pdf.page_count - 1))
    if _ASSEMBLY_STEP in follows or _TRANSLATION_STEP in follows:
        names.append(DOCUMENT_FILE_NAME)
    if _SCHEMA_STEP in follows:
        names.append(SCHEMA_NOTES_FILE_NAME)
    if _PROJECTION_STEP in follows:
        names += [DOMAIN_FILE_NAME, DOMAIN_COVERAGE_FILE_NAME]
    for name in names:
        run.folder.plan_write(name)


def _check_readable(
    name: str, *, folder: OutputFolder, model_type: type[BaseModel]
) -> None:
    """Name the damage in a shown file that its step could not use.

    Parameters
    ----------
    name
        The file's name in the output folder.
    folder
        The output folder.
    model_type
        The model the file must validate against.

    Raises
    ------
    OutputError
        If the file is not valid JSON or does not match its schema.
    """

    damage = folder.problem(name, model_type=model_type)
    if damage is not None:
        raise OutputError(f"{damage}; it cannot be read back")


def _cost(
    *, history: Accounting, run_id: str
) -> tuple[RunCost, Counter[str], Counter[str]]:
    """Select the confirmed responses for the current run and its steps."""

    requests: Counter[str] = Counter()
    unknown: Counter[str] = Counter()
    by_step: dict[str, Decimal] = {}
    run = history.by_run.get(run_id)
    if run is not None:
        for name, step in run.by_step.items():
            requests[name] = step.requests
            unknown[name] = step.unpriced_requests
            if step.requests > step.unpriced_requests:
                by_step[name] = step.cost_usd
    cost = RunCost(
        accounting=history,
        by_step=by_step,
        output_folder_unpriced_requests=history.unpriced_requests,
        output_folder_usd=history.cost_usd,
        run_usd=run.cost_usd if run else Decimal(0),
        unpriced_requests=run.unpriced_requests if run else 0,
    )
    return cost, requests, unknown


def _current_page_files(run: _Run) -> list[CurrentPage] | None:
    """Read every page's current page file, for page-break verification.

    A PDF of one page gets an info line, and a page without a current page file the
    ``missing_page_files`` warning, which says that assembly, and the domain schema
    and projection when the run includes them, need them too.

    Parameters
    ----------
    run
        The run, for its settings, the PDF and the pages it extracted.

    Returns
    -------
    list[CurrentPage] | None
        Every page's current page file, in page order, or ``None`` when the PDF has
        one page or a page has no current page file.
    """

    count = run.pdf.page_count
    if count == 1:
        logger.info("The PDF has one page and so no page breaks to verify")
        return None
    current = _shown_pages(run)
    missing = [index for index in range(count) if index not in current]
    if missing:
        ranges = _page_ranges(missing)
        subject, them = (
            (f"page {ranges} has", "it")
            if len(missing) == 1
            else (f"pages {ranges} have", "them")
        )
        needs, then = (
            "Page-break verification and assembly",
            " and assemble the document",
        )
        if run.projects:
            needs = (
                "Page-break verification, assembly, the domain schema and projection"
            )
            then = ", assemble the document, make the domain schema and fill it"
        elif run.schema_source is not None:
            needs = "Page-break verification, assembly and the domain schema"
            then = ", assemble the document and make the domain schema"
        if run.config.overwrite:
            advice = (
                f"{_RESUME_AFTER_OVERWRITE} Omit --pages (-p) and remove pages from "
                "your config file so the next run can use all matching page files."
            )
        else:
            advice = (
                "Run pydelity again without --pages (pages in the config file), or "
                f"with pages that include {them}, to verify the page breaks{then}."
            )
        warn(
            f"{needs} need a current page file for every page, and {subject} none. "
            f"{advice}",
            code="missing_page_files",
            details={"page_indexes": missing},
        )
        return None
    return [current[index] for index in range(count)]


def _describe_error(error: BaseException) -> str:
    """Describe a failed step or run without copying exception text.

    Parameters
    ----------
    error
        The error.

    Returns
    -------
    str
        The safe diagnostic for this outcome.
    """

    if isinstance(error, PydelityError):
        return f"{type(error).__name__}: {display_message(error)}"
    if isinstance(error, (KeyboardInterrupt, asyncio.CancelledError)):
        return "Interrupted"
    return "Unexpected error"


def _document_before_verdicts(
    *, breaks: Sequence[PlannedBreak] | None, preview: _Preview
) -> list[StepEstimate]:
    """Estimate assembly and the later steps before the page files and verdicts exist.

    Parameters
    ----------
    breaks
        Breaks between current pages, or ``None`` before the survey.
    preview
        What the estimates read.

    Returns
    -------
    list[StepEstimate]
        The estimate of assembly, then of translation while ``translate_to`` is set,
        then of the domain schema while the run includes it, then of projection
        unless ``schema_only`` is on.
    """

    estimates = _assembly_before_verdicts(
        breaks=breaks, preview=preview
    ) + _translation_before_document(preview)
    if preview.source is not None:
        estimates += _schema_estimate(
            None, preview=preview, projects=not preview.config.schema_only
        )
    return estimates


async def _document_steps(
    run: _Run,
    *,
    confirm: SpendConfirmation | None,
    later: Sequence[str],
    pause: bool,
) -> RunStatus:
    """Run assembly, then translation, the domain schema and projection, or pause.

    Parameters
    ----------
    run
        The run, which the steps update, after page-break verification.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    later
        The steps to run after assembly, in order: translation, the domain schema
        and projection, each when the run includes it.
    pause
        Whether to stop after assembly when it asked for a decision, a chain or the
        outline, before the domain schema when translation asked for new
        translations, and before projection when the domain schema asked for a
        proposal or a mapping.

    Returns
    -------
    RunStatus
        ``paused`` when the run paused before translation, the domain schema or
        projection, otherwise ``completed``.
    """

    await _assembly(run, confirm=confirm, follows=later, pause=pause)
    await run.worker.release_images()
    # New plain versions or reviews alone do not pause the run.
    new_document = bool(run.decisions_asked or run.chains_asked or run.outline_asked)
    if pause and new_document and later:
        _skip_steps(run, later)
        return "paused"
    after = [name for name in later if name != _TRANSLATION_STEP]
    if _TRANSLATION_STEP in later:
        await _translation(run, confirm=confirm, follows=after, pause=pause)
    if not after:
        return "completed"
    if pause and run.translations_asked:
        _skip_steps(run, after)
        return "paused"
    projects = _PROJECTION_STEP in after
    await _schema(run, confirm=confirm, pause=pause, projects=projects)
    if not projects:
        return "completed"
    if pause and run.schema_asked:
        _skip_steps(run, [_PROJECTION_STEP])
        return "paused"
    await _projection(run, confirm=confirm)
    return "completed"


def _estimate_cost(
    *,
    config: Config,
    guard: SpendGuard | None = None,
    journal: accounting.Journal,
    steps: list[StepEstimate],
) -> CostEstimate:
    """Add up the steps' estimates, counting what the output folder has already spent.

    Parameters
    ----------
    config
        The run's settings.
    guard
        The run's spending guard, absent for a standalone estimate.
    journal
        What the output folder has spent.
    steps
        The estimate of each step the run will perform, in order.

    Returns
    -------
    CostEstimate
        The estimate, also logged with any warnings.
    """

    estimate = estimate_run(
        accounting=journal.admission(),
        config=config,
        steps=steps,
    )
    # One warning per model with no known price, in step order.
    unpriced = dict.fromkeys(
        step.model
        for step in estimate.steps
        if step.planned_requests and step.expected_usd is None
    )
    for model, message in zip(unpriced, estimate.warnings, strict=True):
        if guard is None:
            warn(message, code="unpriced_model", details={"model": model})
        else:
            guard.warn_unpriced(message=message, model=model)
    estimate.warnings.extend(
        item.message for item in _accounting_warnings(estimate.accounting)
    )
    _log_estimate(estimate)
    return estimate


async def _extraction(
    run: _Run,
    *,
    confirm: SpendConfirmation | None,
    extract_only: bool,
    follows: Collection[str],
) -> None:
    """Run page extraction: reuse page files, or extract the selected pages.

    The step is added to ``run.steps`` when it starts and ended when every page file
    is reused or written; a step that raises is ended by the caller. Its page counts,
    ``run.pages`` and ``run.planned`` follow each page written, so they stay right
    when a page fails.

    Parameters
    ----------
    run
        The run, which the step updates. Its facts and survey are set. The cost
        estimate, the question and the ``max_cost`` check happen here when the run
        has not made them, because the survey was reused.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    extract_only
        Whether this call ends after extraction without planning page breaks.
    follows
        The later steps that follow in this run without a pause, so an estimate made
        here covers them and checks their API keys.
    """

    config, folder, survey = run.config, run.folder, run.survey
    if survey is None:
        raise RuntimeError("page extraction needs the survey")
    step = _Step(
        name=_EXTRACTION_STEP,
        outputs=[f"{PAGES_FOLDER_NAME}/", f"{FIGURES_FOLDER_NAME}/"],
        started_at=datetime.now(UTC),
    )
    run.steps.append(step)
    with running_step(_EXTRACTION_STEP):
        plan = [run.planned[index] for index in run.selected]
        report_pages(plan, config=config, folder=folder)
        for page in await restore_pages(plan, folder=folder, worker=run.worker):
            run.planned[page.page_index] = page
        other = _unselected_pages(run.planned, selected=run.selected)
        run.pages = {
            page.page_index: page.saved
            for page in [*plan, *other]
            if page.saved is not None
        }
        show_pages(run.pages, folder=folder, page_count=run.pdf.page_count)
        if (extract_only or len(run.pages) != run.pdf.page_count) and run.pages:
            # Extraction can stop before the normal page-break plan runs. The run hid
            # every verdict at its start, and `load_run` would leave them out.
            show_breaks(
                _breaks_between_saved_pages(
                    config=config,
                    folder=folder,
                    pages=_shown_pages(run),
                    survey=survey,
                ),
                folder=folder,
            )
        to_extract = [page for page in plan if page.saved is None]
        counts = PageCounts(
            extracted=0, reused=len(plan) - len(to_extract), selected=len(plan)
        )
        step.pages = counts
        steps = [
            estimate_extraction(
                config=config, pages=request_sizes(to_extract, survey=survey)
            )
        ]
        if not to_extract:
            await run.guard.revise(steps[0], reason=_REASONS[_EXTRACTION_STEP])
            # A run with pauses stops after a completed step. The estimate stops at
            # pages written again without a request, so the run must stop there too.
            step.end("completed" if any(page.rewrite for page in plan) else "reused")
            return

        def written(page_file: PageFile) -> None:
            """Count a page file once it is written."""

            index = page_file.page_index
            run.planned[index] = run.planned[index].written(page_file)
            run.pages[index] = page_file
            counts.extracted += 1

        if _BREAKS_STEP in follows:
            steps += _after_pages(
                follows=follows,
                pages=_shown_pages(run),
                preview=run.preview(pause=False),
                survey=survey,
                to_extract={page.page_index for page in to_extract},
            )
        # Page requests carry an image of the page, never the PDF.
        async with _step_model(run, confirm=confirm, steps=steps) as model:
            await extract_pages(
                model=StepModel(
                    choice=config.extraction_model,
                    model=model,
                    settings=config.advanced.extraction,
                    verify=config.verify_extraction,
                ),
                on_written=written,
                pages=plan,
                worker=run.worker,
            )
    step.end("completed")


def _extraction_before_survey(
    *, preview: _Preview, selected: Sequence[int]
) -> StepEstimate:
    """Size selected pages while the survey can still change their inputs."""

    config = preview.config
    settings = config.advanced.extraction
    return estimate_extraction(
        config=config,
        pages=request_sizes_before_survey(
            facts=preview.facts.facts,
            instructions=settings.instructions,
            neighbor_pages=settings.neighbor_pages,
            page_indexes=selected,
            recover_obscured=preview.folder.recover_obscured,
            spelling_guide=settings.spelling_guide,
            styles=config.styles,
        ),
    )


async def _finish(
    run: _Run, *, error: BaseException | None, status: RunStatus
) -> RunRecord:
    """Write the run's final ``run.json`` and the report, and log the summary.

    A step still running when the run ends is recorded as ``failed`` when the run
    failed, and as ``stopped`` otherwise. After a write with an unknown outcome,
    the folder stays as it is until the next call checks it.

    Parameters
    ----------
    run
        What the run has done.
    error
        Why the run did not complete, if it did not.
    status
        How the run ended.

    Returns
    -------
    RunRecord
        The record, as written.
    """

    for step in run.steps:
        if step.status is None:
            step.end("failed" if status == "failed" else "stopped", error=error)
    record = _record(run, error=error, status=status)
    report = None
    if not run.folder.uncertain:
        _save_record(record, run=run)
        report = await _write_report(record, run=run)
    _log_summary(record, report=report, run=run)
    return record


async def _judge_breaks(
    planned: Sequence[PlannedBreak],
    *,
    confirm: SpendConfirmation | None,
    counts: BreakCounts,
    follows: Collection[str],
    run: _Run,
) -> None:
    """Judge the breaks that have no verdict file to reuse.

    Parameters
    ----------
    planned
        Every break, from `plan_breaks`.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    counts
        The step's break counts, which follow each verdict file written.
    follows
        The later steps that follow in this run without a pause, so an estimate made
        here covers them and checks their API keys.
    run
        The run, whose verdict files follow each one written. The cost estimate,
        the question and the ``max_cost`` check happen here when the run has not
        made them, because no earlier step made a request.
    """

    config = run.config

    def written(break_file: BreakFile) -> None:
        """Count a verdict file once it is written."""

        run.breaks[break_file.earlier_page_index] = break_file
        counts.judged += 1

    write_local_breaks(planned, folder=run.folder, on_written=written)
    to_judge = [one for one in planned if one.jobs]
    if not to_judge:
        return
    steps = [estimate_page_breaks(breaks=break_request_sizes(to_judge), config=config)]
    if _ASSEMBLY_STEP in follows:
        later = _assembly_estimate(
            breaks=_BreakEstimate(
                pages={
                    page.page_index: page
                    for one in planned
                    for page in (one.earlier, one.later)
                },
                planned=planned,
            ),
            preview=run.preview(pause=False),
            survey=run.survey,
        )
        steps.extend(step for step in later if step.name in follows)
    # Page-break requests carry images of two pages, never the PDF.
    async with _step_model(run, confirm=confirm, steps=steps) as model:
        await verify_breaks(
            to_judge,
            folder=run.folder,
            model=BreakStepModel(
                choice=config.page_breaks_model,
                model=model,
                settings=config.advanced.page_breaks,
            ),
            on_written=written,
            worker=run.worker,
        )


def _load_document(
    folder: OutputFolder,
    *,
    breaks: Mapping[int, BreakFile],
    pages: Mapping[int, PageFile],
) -> DocumentFile | None:
    """Return the shown document if it follows from every shown page and break.

    Parameters
    ----------
    folder
        The output folder.
    breaks
        The current verdict files, by the earlier page.
    pages
        The current page files, by page index.

    Returns
    -------
    DocumentFile | None
        The document, or ``None`` when it is missing or no longer current.
    """

    shown = [saved_page(pages[index], folder=folder) for index in sorted(pages)]
    document = current_document(
        breaks=breaks, folder=folder, pages=[page for page in shown if page is not None]
    )
    if document is None:
        _check_readable(DOCUMENT_FILE_NAME, folder=folder, model_type=DocumentFile)
        return None
    return document if is_current_translation(document, folder=folder) else None


def _load_domain(
    folder: OutputFolder, *, document: DocumentFile | None
) -> tuple[SchemaNotesFile | None, DomainFile | None, DomainCoverageFile | None]:
    """Return the shown notes and filled domain that follow from the document.

    Parameters
    ----------
    folder
        The output folder.
    document
        The current document, or ``None``.

    Returns
    -------
    tuple[SchemaNotesFile | None, DomainFile | None, DomainCoverageFile | None]
        The notes, the filled domain and its coverage report. The notes are ``None``
        when they are missing or no longer current. The other two are both ``None``
        when either file is.

    Raises
    ------
    OutputError
        If one of these files is not valid.
    """

    if document is None:
        return None, None, None
    notes = current_notes(document, folder=folder)
    if notes is None:
        _check_readable(
            SCHEMA_NOTES_FILE_NAME, folder=folder, model_type=SchemaNotesFile
        )
        return None, None, None
    outputs = current_projection(document, folder=folder, notes=notes)
    if outputs is None:
        # Each file is checked on its own, so a missing or outdated one does not hide
        # damage in the other.
        _check_readable(DOMAIN_FILE_NAME, folder=folder, model_type=DomainFile)
        _check_readable(
            DOMAIN_COVERAGE_FILE_NAME, folder=folder, model_type=DomainCoverageFile
        )
        return notes, None, None
    return notes, *outputs


def _load_facts(folder: OutputFolder) -> PdfFacts | None:
    """Return the shown facts, or stop when the PDF has to be measured again.

    Parameters
    ----------
    folder
        The output folder.

    Returns
    -------
    PdfFacts | None
        The facts, or ``None`` when they are missing or changed.

    Raises
    ------
    OutputError
        If the file is not valid, or another version of the measurement wrote it.
    """

    facts = current_facts(folder)
    if facts is None:
        _check_readable(FACTS_FILE_NAME, folder=folder, model_type=PdfFacts)
        if folder.intact([FACTS_FILE_NAME]):
            raise OutputError("Measure the PDF again to refresh the visible hints.")
    return facts


def _load_pages(
    folder: OutputFolder, *, page_count: int, survey: PdfSurvey
) -> tuple[dict[int, PageFile], dict[int, BreakFile]]:
    """Return the shown pages and verdicts that follow from the survey.

    Parameters
    ----------
    folder
        The output folder.
    page_count
        The number of pages in the PDF.
    survey
        The current survey.

    Returns
    -------
    tuple[dict[int, PageFile], dict[int, BreakFile]]
        The page files by page index, and the verdicts between two of them by the
        earlier page.

    Raises
    ------
    OutputError
        If a page or verdict file is not valid.
    """

    pages: dict[int, PageFile] = {}
    for index in range(page_count):
        page = current_page(index, folder=folder, survey=survey)
        if page is None:
            _check_readable(page_file_name(index), folder=folder, model_type=PageFile)
        else:
            pages[index] = page
    shown = {
        index: current
        for index, page in pages.items()
        if (current := saved_page(page, folder=folder)) is not None
    }
    breaks: dict[int, BreakFile] = {}
    for index in range(page_count - 1):
        if index not in shown or index + 1 not in shown:
            continue
        found = current_break(index, folder=folder, pages=shown, survey=survey)
        if found is None:
            _check_readable(break_file_name(index), folder=folder, model_type=BreakFile)
        else:
            breaks[index] = found
    return pages, breaks


def _load_record(folder: OutputFolder) -> RunRecord | None:
    """Return the shown run record while every file that it covers is unchanged.

    Parameters
    ----------
    folder
        The output folder.

    Returns
    -------
    RunRecord | None
        The record, or ``None`` when it is missing or no longer describes the files.
    """

    saved = folder.saved(RUN_FILE_NAME, model_type=RunRecord)
    if saved is None:
        _check_readable(RUN_FILE_NAME, folder=folder, model_type=RunRecord)
        return None
    return saved.model if folder.intact([RUN_FILE_NAME]) else None


def _load_result(folder: OutputFolder) -> RunResult:
    """Read the shown outputs in step order, each against the ones before it."""

    record, facts = _load_record(folder), _load_facts(folder)
    survey = None if facts is None else current_survey(facts, folder=folder)
    if facts is not None and survey is None:
        _check_readable(SURVEY_FILE_NAME, folder=folder, model_type=PdfSurvey)
    journal = _prepare_ledger(folder, repair=False)
    state, history = journal.inspect(failed=False)
    if (
        record is None
        and facts is None
        and survey is None
        and not (folder.root / LEDGER_FILE_NAME).exists()
        and not is_incomplete(history)
    ):
        raise OutputError(
            f"{folder.folder} holds none of {RUN_FILE_NAME}, {FACTS_FILE_NAME}, "
            f"{SURVEY_FILE_NAME} and {LEDGER_FILE_NAME}"
        )
    if record is not None:
        _reconcile(record, history=history, state=state)
    pages: dict[int, PageFile] = {}
    breaks: dict[int, BreakFile] = {}
    if facts is not None and survey is not None:
        pages, breaks = _load_pages(
            folder, page_count=facts.pdf.page_count, survey=survey
        )
    document = (
        _load_document(folder, breaks=breaks, pages=pages)
        if facts is not None
        and len(pages) == facts.pdf.page_count
        and len(breaks) == len(pages) - 1
        else None
    )
    notes, domain, coverage = _load_domain(folder, document=document)
    # An edited proposal leaves `run.json` intact but its notes out of date. Drop the
    # record, or it lists results that are not returned.
    if record is not None and any(
        (notes is None and SCHEMA_NOTES_FILE_NAME in step.outputs)
        or (domain is None and DOMAIN_FILE_NAME in step.outputs)
        for step in record.steps
    ):
        record = None
    return RunResult(
        accounting=history,
        breaks=list(breaks.values()),
        document=document,
        domain=domain,
        domain_coverage=coverage,
        facts=facts,
        ledger=journal.ledger.entries,
        output_dir=folder.folder,
        pages=list(pages.values()),
        record=record,
        schema_notes=notes,
        survey=survey,
    )


def _log_estimate(estimate: CostEstimate) -> None:
    """Log the cost estimate, the folder's spend so far and ``max_cost``.

    The lines are marked with `SUMMARY_LOG_KEY`. Each step is named by its title, and
    a step whose figures include its verifier's requests is named with it, such as
    ``Extraction with its verifier``.

    Parameters
    ----------
    estimate
        The estimate.
    """

    summary = logger.bind(**{SUMMARY_LOG_KEY: True})
    if any(step.conditions for step in estimate.steps):
        summary.info(
            "Conditional counts cover the current plan. Request counts and spend "
            "can grow for the reasons shown. Reuse is provisional when earlier "
            "decisions can change the inputs. A saved answer that fails a strict "
            "check for the first time may need a new request and review."
        )
    for step in estimate.steps:
        name = _TITLES[step.name] + (" with its verifier" if step.verifier else "")
        if step.reused:
            summary.info(
                "{name}: the saved output would be reused, nothing to spend", name=name
            )
            continue
        cost = (
            "unknown, no price is known"
            if step.expected_usd is None
            else f"about {format_usd(step.expected_usd)}"
        )
        noun = "request" if step.planned_requests == 1 else "requests"
        requests = (
            f"{step.planned_requests} planned {noun}"
            if step.requests_max is None
            else f"up to {step.requests_max} {noun}"
        )
        summary.info(
            "{name} cost estimate: {cost} ({amount}{requests} to {model}{status})",
            amount=_amount_text(step),
            cost=cost,
            model=step.model,
            name=name,
            requests=requests,
            status=", conditional" if step.conditions else "",
        )
        for condition in step.conditions:
            summary.info("{condition}", condition=condition)
    for assumption in estimate.cache_assumptions:
        summary.info("{assumption}", assumption=assumption)
    if estimate.cache_assumptions:
        amount = estimate.expected_usd
        summary.info(
            "Expected cost of pending requests is {expected}.",
            expected="unknown" if amount is None else f"about {format_usd(amount)}",
        )
    limit = "not set" if estimate.max_cost is None else format_usd(estimate.max_cost)
    summary.info(
        "Spent so far in this output folder: {spent}; max_cost: {limit}",
        limit=limit,
        spent=format_accounting(estimate.accounting, folder=True),
    )


def _log_pause(record: RunRecord, *, overwrite: bool, report: Path | None) -> None:
    """Log why the run paused and how to go on.

    The step the run paused after is the last one that was not skipped. The lines
    are marked with `SUMMARY_LOG_KEY`.

    Parameters
    ----------
    record
        The run's final record.
    overwrite
        Whether the run had ``overwrite`` set.
    report
        The report written for this run, if available.
    """

    summary = logger.bind(**{SUMMARY_LOG_KEY: True})
    ran = [step.name for step in record.steps if step.status != "skipped"]
    if ran[-1] == _SURVEY_STEP:
        wrote, check, then = "the new survey", SURVEY_FILE_NAME, "extract the pages"
    elif ran[-1] == _EXTRACTION_STEP:
        wrote, check = "page extraction wrote new page files", f"{PAGES_FOLDER_NAME}/"
        # A PDF of one page has no breaks, so assembly comes next.
        then = (
            "assemble the document"
            if record.pdf.page_count == 1
            else "verify the page breaks"
        )
    elif ran[-1] == _BREAKS_STEP:
        wrote = "page-break verification wrote new verdict files"
        check, then = f"{BREAKS_FOLDER_NAME}/", "assemble the document"
    elif ran[-1] == _ASSEMBLY_STEP:
        wrote, check = "assembly wrote a new document", DOCUMENT_FILE_NAME
        translates = any(step.name == _TRANSLATION_STEP for step in record.steps)
        then = "translate the document" if translates else "make the domain schema"
    elif ran[-1] == _SCHEMA_STEP:
        schema = next(step for step in record.steps if step.name == _SCHEMA_STEP)
        proposed = SCHEMA_PROPOSED_FILE_NAME in schema.outputs
        wrote = f"the domain schema wrote a new {'proposal' if proposed else 'mapping'}"
        check = (
            f"{SCHEMA_PROPOSED_FILE_NAME}, {SCHEMA_NOTES_FILE_NAME}"
            if proposed
            else SCHEMA_NOTES_FILE_NAME
        )
        then = "fill the domain schema"
    else:
        wrote = "translation wrote new translations"
        check, then = DOCUMENT_FILE_NAME, "make the domain schema"
    if report is not None:
        check = f"{check} and {report.name}"
    if overwrite:
        summary.info(
            "Paused after {wrote}. Check {check}. {resume} "
            "Then run pydelity again to {then}.",
            check=check,
            resume=_RESUME_AFTER_OVERWRITE,
            then=then,
            wrote=wrote,
        )
        return
    summary.info(
        "Paused after {wrote}. Check {check}, then run pydelity again "
        "to {then}, or pass --no-pause (pause=False in Python) to run every step at "
        "once.",
        check=check,
        then=then,
        wrote=wrote,
    )


def _log_review(issues: Sequence[ReviewIssue], *, recovered: bool) -> None:
    """Log the review issues by check, and the first of them.

    The lines are marked with `SUMMARY_LOG_KEY`.

    Parameters
    ----------
    issues
        The run's review issues, in order.
    recovered
        Whether the run may recover content that the PDF covers.
    """

    if not issues:
        return
    summary = logger.bind(**{SUMMARY_LOG_KEY: True})
    counts = Counter(issue.check for issue in issues)
    summary.info(
        "Review issues by check: {counts}",
        counts=", ".join(f"{check} {count}" for check, count in counts.items()),
    )
    for issue in issues[:_REVIEW_ISSUES_LISTED]:
        summary.info(
            "  {step}{page}, {check}",
            check=issue.check,
            page="" if issue.page_index is None else f", page {issue.page_index + 1}",
            step=issue.step,
        )
    if len(issues) > _REVIEW_ISSUES_LISTED:
        summary.info("  ...and {more} more", more=len(issues) - _REVIEW_ISSUES_LISTED)
    if recovered:
        summary.info("See the authorized run.json for review details.")
    else:
        summary.info("See run.json for review details.")


def _log_summary(record: RunRecord, *, report: Path | None, run: _Run) -> None:
    """Log how the run ended, what it cost, its review issues and its files.

    The lines are marked with `SUMMARY_LOG_KEY`.

    Parameters
    ----------
    record
        The run's final record.
    report
        The report, if it was written.
    run
        What the run has done, for the output folder.
    """

    summary = logger.bind(**{SUMMARY_LOG_KEY: True})
    history = record.cost.accounting
    current = history.by_run.get(record.run_id)
    steps = ", ".join(_step_summary(step, run=run) for step in record.steps)
    by_step = ", ".join(
        f"{step.name} {format_accounting(current.by_step[step.name])}"
        for step in record.steps
        if current and step.name in current.by_step
    )
    issues = len(record.review)
    summary.info(
        "Run {status}: {steps}; cost {run_usd} this run{by_step}, "
        "{folder} in the output folder; {issues} review issue{plural}",
        by_step=f" ({by_step})" if by_step else "",
        folder=format_accounting(history, folder=True),
        issues=issues,
        plural="" if issues == 1 else "s",
        run_usd=format_accounting(current),
        status=record.status,
        steps=steps,
    )
    _log_review(record.review, recovered=run.folder.recover_obscured)
    if record.status == "stopped":
        resume = (
            _RESUME_AFTER_OVERWRITE
            if run.config.overwrite
            else "Run pydelity again to continue with overwrite off."
        )
        summary.info(
            "{resume} The next run can reuse matching files, including earlier "
            "results. Spending in this folder still counts toward max_cost.",
            resume=resume,
        )
    if record.status == "paused":
        _log_pause(record, overwrite=run.config.overwrite, report=report)
    outputs = [name for step in record.steps for name in step.outputs]
    files = [RUN_FILE_NAME, *dict.fromkeys(outputs)]
    if report is not None:
        files.append(report.name)
    summary.info(
        "Output folder: {folder} ({files})",
        files=", ".join(files),
        folder=run.folder.folder,
    )


def _new_run(
    opened: _Opened, *, config: Config, decide_over_max_cost: OverMaxCostDecision
) -> _Run:
    """Withdraw unchecked results and start a run with its ``max_cost`` guard.

    Parameters
    ----------
    opened
        The checked PDF and output folder.
    config
        The run's settings.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.

    Returns
    -------
    _Run
        The run, with nothing done yet. Its ID is the UTC time and a random suffix,
        such as ``20261118T141500Z-9f86d081``.
    """

    # Standalone calls also prepare the survey and can stop before selection. Every
    # later result depends on the survey, so this hides them all.
    opened.folder.withdraw([SURVEY_FILE_NAME])
    return _Run(
        config=config,
        folder=opened.folder,
        guard=SpendGuard(
            decide=decide_over_max_cost,
            journal=opened.journal,
            ledger_path=opened.journal.ledger_path,
            max_cost=config.max_cost,
        ),
        journal=opened.journal,
        pdf=opened.pdf,
        run_id=f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}-{secrets.token_hex(4)}",
        selected=opened.selected,
        snapshot=opened.snapshot,
        started_at=datetime.now(UTC),
        worker=opened.worker,
    )


def _new_translations_planned(plan: TranslationPlan) -> bool:
    """Tell whether translation's plan asks for new translations.

    Parameters
    ----------
    plan
        Translation's plan.

    Returns
    -------
    bool
        Whether a batch of texts has no saved translation, which pauses the run
        before the domain schema when ``pause`` is on.
    """

    return any(batch.saved is None for batch in plan.translation_batches)


@asynccontextmanager
async def _open(
    config: Config,
    *,
    read_only: bool = False,
    recover_obscured: bool | None,
    select_pages: bool = True,
) -> AsyncGenerator[_Opened]:
    """Check the PDF, the pages and the output folder before changing any file.

    The PDF stays open for every step in the block, on one worker.

    Parameters
    ----------
    config
        The run's settings, for the PDF's path.
    read_only
        Inspect the accounting files without completing interrupted writes.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings, which names the PDF.
    select_pages
        Whether the operation selects pages for extraction. Measurement and
        survey always cover the whole PDF.

    Yields
    ------
    _Opened
        The PDF, its worker, the selected pages, the output folder and what it has
        spent.

    Raises
    ------
    ConfigError
        If a selected page is missing or the permission belongs to another PDF.
    OutputError
        If the output folder holds files that the call could not use or replace.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    """

    snapshot = await wait_for_worker(asyncio.to_thread(read_snapshot, config.pdf))
    grant = config.recover_obscured
    if recover_obscured is None:
        recover_obscured = grant == snapshot.sha256
    async with PdfWorker(
        config.pdf, recover_obscured=recover_obscured, source=snapshot
    ) as worker:
        pdf = await worker.call(snapshot.identity)
        # Even ledger repair can change a file. Reject invalid pages first.
        selected = _selected_pages(config=config, pdf=pdf) if select_pages else []
        if grant not in (False, pdf.sha256):
            raise for_display(
                ConfigError(
                    "recover_obscured must match the SHA-256 of the selected PDF"
                )
            )
        inputs = {"PDF": config.pdf}
        settings_path = config_file(config)
        if settings_path is not None:
            inputs["configuration"] = settings_path
        if config.schema is not None:
            inputs["schema"] = config.schema
        folder = await wait_for_worker(
            asyncio.to_thread(
                open_output,
                config.output_folder,
                inputs=inputs,
                overwrite=config.overwrite,
                pdf_sha256=pdf.sha256,
                recover_obscured=recover_obscured,
            )
        )
        config.output_dir = folder.folder
        logger.info("Settings OK")
        # Validate the ledger before any folder preparation, cleanup or spend.
        journal = await wait_for_worker(
            asyncio.to_thread(_prepare_ledger, folder, repair=not read_only)
        )
        logger.bind(**{SUMMARY_LOG_KEY: True}).info(recovery_notice(recover_obscured))
        logger.info(
            "Opened {name}: {pages}, {size:,} bytes, SHA-256 {sha256}",
            name=pdf.name,
            pages=f"{pdf.page_count} page" + ("" if pdf.page_count == 1 else "s"),
            sha256=pdf.sha256,
            size=pdf.bytes,
        )
        yield _Opened(
            folder=folder,
            journal=journal,
            pdf=pdf,
            selected=selected,
            snapshot=snapshot,
            worker=worker,
        )


@asynccontextmanager
async def _open_run(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None,
    with_schema: bool = False,
) -> AsyncGenerator[_Run]:
    """Open the PDF, prepare the output folder and start a run that writes no record.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.
    with_schema
        Settle the schema source before preparing any outputs.

    Yields
    ------
    _Run
        The run, with the selected pages and nothing done yet. Its PDF is open until
        the block ends.

    Raises
    ------
    ConfigError
        If the page selection or schema source cannot be used.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    """

    async with _open(config, recover_obscured=recover_obscured) as opened:
        source = (
            _schema_selection(config, folder=opened.folder) if with_schema else None
        )
        _prepare_folder(opened.folder)
        _warn_other_pdf(opened.folder)
        run = _new_run(opened, config=config, decide_over_max_cost=decide_over_max_cost)
        run.schema_source = source
        yield run


async def _page_breaks(
    run: _Run,
    *,
    confirm: SpendConfirmation | None,
    follows: Collection[str],
    pause: bool,
) -> RunStatus:
    """Run page-break verification: reuse verdict files, or judge the breaks.

    The step is skipped for a PDF of one page, for a page without a current page
    file, and when the run pauses after new page files, in that order. It is added
    to ``run.steps`` when it starts and ended when every verdict file is reused or
    written; a step that raises is ended by the caller. Its break counts and
    ``run.breaks`` follow each verdict file written, so they stay right when a break
    fails.

    Parameters
    ----------
    run
        The run, which the step updates. Its survey is set.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    follows
        The later steps that follow in this run without a pause, so an estimate made
        here covers them and checks their API keys.
    pause
        Whether the run pauses before judging, because page extraction wrote new
        page files and ``pause`` is on.

    Returns
    -------
    RunStatus
        ``paused`` when the run pauses here, otherwise ``completed``.
    """

    config, survey = run.config, run.survey
    if survey is None:
        raise RuntimeError("page-break verification needs the survey")
    step = _Step(name=_BREAKS_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_BREAKS_STEP):
        pages = _current_page_files(run)
        if pages is None or pause:
            step.end("skipped")
            return "completed" if pages is None else "paused"

        run.break_pages = {page.page_index: page.page_file for page in pages}
        step.outputs.append(f"{BREAKS_FOLDER_NAME}/")
        planned = plan_breaks(
            config=config, folder=run.folder, pages=pages, survey=survey
        )
        show_breaks(planned, folder=run.folder)
        if not any(one.jobs for one in planned):
            pending = [one for one in planned if one.saved is None]
            await run.guard.revise(
                estimate_page_breaks(
                    breaks=break_request_sizes(pending), config=config
                ),
                reason=_REASONS[_BREAKS_STEP],
            )
        run.breaks = {
            one.earlier_page_index: one.saved
            for one in planned
            if one.saved is not None
        }
        counts = BreakCounts(judged=0, reused=len(run.breaks), total=len(planned))
        step.breaks = counts
        if len(run.breaks) == len(planned):
            step.end("reused")
            return "completed"
        await _judge_breaks(
            planned, confirm=confirm, counts=counts, follows=follows, run=run
        )
    step.end("completed")
    return "completed"


def _page_ranges(page_indexes: Sequence[int]) -> str:
    """Write pages as ranges of page numbers.

    Parameters
    ----------
    page_indexes
        The pages (0-based), in increasing order.

    Returns
    -------
    str
        Such as ``1-3, 7, 9-10``.

    Examples
    --------
    >>> _page_ranges([0, 1, 2, 6, 8, 9])
    '1-3, 7, 9-10'
    """

    parts = []
    for _, group in groupby(
        enumerate(page_indexes), key=lambda pair: pair[1] - pair[0]
    ):
        numbers = [index + 1 for _, index in group]
        parts.append(
            str(numbers[0]) if len(numbers) == 1 else f"{numbers[0]}-{numbers[-1]}"
        )
    return ", ".join(parts)


def _pages_text(count: int) -> str:
    """Write a number of pages.

    Parameters
    ----------
    count
        How many pages.

    Returns
    -------
    str
        Such as ``1 page`` or ``8 pages``.
    """

    return f"{count} page{'' if count == 1 else 's'}"


def _prepare_folder(folder: OutputFolder) -> None:
    """Create the output folder and remove files left by interrupted writes.

    Parameters
    ----------
    folder
        The output folder.
    """

    for path in folder.prepare():
        logger.debug("Removed {path}, left by an interrupted write", path=path)


def _prepare_ledger(folder: OutputFolder, *, repair: bool) -> accounting.Journal:
    """Check the spending records against the folder's earlier run."""

    journal = accounting.Journal(
        ledger_path=folder.root / LEDGER_FILE_NAME,
        record=_previous_record(folder),
        repair=repair,
    )
    if damage := journal.ledger.damage:
        warn(damage, code="damaged_output", details={"file": LEDGER_FILE_NAME})
    _warn_accounting(journal.admission())
    return journal


def _previous_record(folder: OutputFolder) -> RunRecord | None:
    """Validate the saved run against its own PDF and permission before reuse."""

    try:
        saved = folder.previous_run(model_type=RunRecord)
    except DamagedFileError:
        raise for_display(
            OutputError("Cannot validate prior spend in run.json.")
        ) from None
    if saved is None:
        return None
    record, digest = saved
    if (
        record.pdf.sha256 != digest
        or record.settings.get("recover_obscured") is not folder.recover_obscured
    ):
        raise for_display(OutputError("Cannot verify prior spend in run.json."))
    return record


async def _projection(run: _Run, *, confirm: SpendConfirmation | None) -> None:
    """Run projection: reuse ``domain.json``, or fill the domain schema and write it.

    The step is skipped when the run has no current ``document.json``, which an
    earlier step's warning explains, or no notes on it. It is added to ``run.steps``
    when it starts and ended when its outputs are reused or written; a step that
    raises is ended by the caller.

    Parameters
    ----------
    run
        The run, which the step updates, after the domain schema.
    confirm
        Called with the cost estimate, when no earlier step of the run made one and
        a request is to be sent; returns whether to continue. ``None`` continues
        without asking.
    """

    config, folder = run.config, run.folder
    document, notes = run.document, run.schema_notes
    step = _Step(name=_PROJECTION_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_PROJECTION_STEP):
        if document is None or notes is None:
            step.end("skipped")
            return
        plan = plan_projection(document, config=config, folder=folder, notes=notes)
        if not plan.asks_model:
            await run.guard.revise(
                plan.estimate(config), reason=_REASONS[_PROJECTION_STEP]
            )
        plan.show(folder)
        if plan.asks_model:
            result = await _ask_projection_model(plan, confirm=confirm, run=run)
            run.windows_asked = sum(planned.saved is None for planned in plan.pending)
            run.windows_reviewed = result.reviewed
        else:
            result = await make_projection(
                plan, config=config, folder=folder, model=None
            )
        run.domain, run.domain_coverage = result.domain, result.coverage
        if result.domain.answers:
            step.outputs.append(f"{PROJECTION_FOLDER_NAME}/")
        step.outputs += [DOMAIN_FILE_NAME, DOMAIN_COVERAGE_FILE_NAME]
    step.end("reused" if plan.reused else "completed")


def _projection_after_schema(
    plan: SchemaPlan | None, *, preview: _Preview
) -> list[StepEstimate]:
    """Estimate projection after the domain schema.

    Parameters
    ----------
    plan
        The domain schema's plan, or ``None`` before ``document.json`` exists.
    preview
        What the estimates read.

    Returns
    -------
    list[StepEstimate]
        Projection's estimate: from its plan when the domain schema would use its
        notes as they are, otherwise from the document's reading flow, or from the
        text layer before ``document.json`` exists.
    """

    config, source = preview.config, preview.source
    notes = None if plan is None else plan.estimate_notes
    if plan is not None and notes is not None:
        planned = plan_projection(
            plan.document,
            config=config,
            folder=preview.folder,
            notes=notes,
            quiet=True,
        )
        return [planned.estimate(config)]
    sizes = window_request_sizes_before_notes(
        config=config,
        document=None if plan is None else plan.document,
        facts=preview.facts.facts,
        schema=None if source is None else source.schema,
    )
    return [estimate_projection(config=config, windows=sizes)]


def _projection_summary(
    domain: DomainFile, *, coverage: DomainCoverageFile, run: _Run
) -> str:
    """Describe what projection filled or reused, for the step's summary line.

    Parameters
    ----------
    domain
        The filled domain projection wrote or reused.
    coverage
        Its coverage report.
    run
        The run, for the windows projection asked about.

    Returns
    -------
    str
        Such as `` (12 windows, 3 asked, 9 reused; 140 objects; 6 uncited places;
        2 issues)``.
    """

    windows = len(domain.answers)
    asked = run.windows_asked
    text = (
        f" ({windows} window{'' if windows == 1 else 's'}, {asked} asked, "
        f"{windows - asked} reused"
    )
    reviewed = run.windows_reviewed
    if reviewed:
        text += f", {reviewed} reviewed by the verifier"
    objects = len(domain.objects)
    uncited = len(
        {
            part.place
            for section in coverage.sections
            for part in section.places
            if part.reason != "left_out"
        }
    )
    issues = len(domain.issues)
    return text + (
        f"; {objects} object{'' if objects == 1 else 's'}; {uncited} uncited "
        f"place{'' if uncited == 1 else 's'}; {issues} issue"
        f"{'' if issues == 1 else 's'})"
    )


def _publish_assembly(
    document: DocumentFile, *, config: Config, folder: OutputFolder, plan: AssemblyPlan
) -> DocumentFile:
    """Check held translations before a pause or standalone assembly can show them."""

    checked = current_translations(
        document, config=config, folder=folder, previous=plan.previous, publish=True
    )
    if plan.saved is not None and checked == plan.saved:
        folder.select({DOCUMENT_FILE_NAME: document_basis(document, folder=folder)})
        return document
    retained = retained_plain_hashes(
        checked, config=config, folder=folder, previous=plan.previous
    )
    if checked.translation is not None:
        kept = sum(
            text.translation is not None
            for unit in [*checked.units, *checked.furniture]
            for text in unit_texts(unit)
        )
        logger.info(
            "Assembly: {texts} keep the translations into {language} that {name} held",
            language=checked.translation.language,
            name=DOCUMENT_FILE_NAME,
            texts=f"{kept} text{'' if kept == 1 else 's'}",
        )
    folder.save(
        DOCUMENT_FILE_NAME,
        document_basis(checked, folder=folder, retained=retained),
        data=checked,
    )
    logger.info("Assembly: wrote {name}", name=DOCUMENT_FILE_NAME)
    return checked


def _reconcile(
    record: RunRecord, *, history: Accounting, state: accounting.LedgerState
) -> None:
    """Refresh the in-memory totals from the shared ledger without repricing."""

    record.cost, requests, unknown = _cost(history=history, run_id=record.run_id)
    record.warnings = _record_warnings(history, previous=record.warnings, state=state)
    for step in record.steps:
        step.cost_usd = record.cost.by_step.get(step.name, Decimal(0))
        step.requests = requests[step.name]
        step.unpriced_requests = unknown[step.name]


def _record(run: _Run, *, error: BaseException | None, status: RunStatus) -> RunRecord:
    """Build the run's record from what it has done.

    Parameters
    ----------
    run
        What the run has done.
    error
        Why the run did not complete, if it did not.
    status
        The run's status.

    Returns
    -------
    RunRecord
        The record for ``run.json``, with a record for each step that has ended.
    """

    ended_at = None if status == "running" else datetime.now(UTC)
    state, history = run.journal.inspect(failed=error is not None)
    cost, requests, unknown = _cost(history=history, run_id=run.run_id)
    steps = [
        StepRecord(
            breaks=step.breaks,
            cost_usd=cost.by_step.get(step.name, Decimal(0)),
            ended_at=step.ended_at,
            error=step.error,
            name=step.name,
            outputs=step.outputs,
            pages=step.pages,
            pdf_transport=step.transport,
            requests=requests[step.name],
            started_at=step.started_at,
            status=step.status,
            unpriced_requests=unknown[step.name],
        )
        for step in run.steps
        if step.status is not None
    ]
    warnings = [
        WarningItem(
            code=issued.code,
            details=issued.details,
            message=issued.message,
            step=issued.step,
        )
        for issued in run.warnings
    ]
    return RunRecord(
        cost=cost,
        ended_at=ended_at,
        error=None if error is None else _describe_error(error),
        pdf=PdfRecord(
            bytes=run.pdf.bytes,
            page_count=run.pdf.page_count,
            path=str(run.pdf.path),
            sha256=run.pdf.sha256,
        ),
        pydelity_version=version("pydelity"),
        review=_review(run),
        run_id=run.run_id,
        schema_version=RUN_SCHEMA_VERSION,
        # A call's own permission isn't in the settings. The next run compares this
        # value with the folder's and stops if they differ.
        settings=run.config.model_dump(mode="json")
        | {"recover_obscured": run.folder.recover_obscured},
        started_at=run.started_at,
        status=status,
        steps=steps,
        warnings=_record_warnings(history, previous=warnings, state=state),
    )


def _record_warnings(
    history: Accounting, *, previous: list[WarningItem], state: accounting.LedgerState
) -> list[WarningItem]:
    """Refresh folder warnings and preserve specific model and limit decisions."""

    # An `unpriced_model` warning without a model is an earlier folder total. It is
    # counted again below.
    items = [
        item
        for item in previous
        if item.code != "incomplete_accounting"
        and (item.code != "unpriced_model" or "model" in item.details)
    ]
    codes = {item.code for item in items}
    for item in _accounting_warnings(history):
        if item.code in codes:
            continue
        if item.code == "incomplete_accounting":
            # Retain only the ID or digest evidence after a torn row is
            # removed. The warning never contains the fragment itself.
            fragments = [
                gap.model_dump()
                for gap in state.history_gaps
                if gap.reason == "torn_row"
            ]
            if fragments:
                item.details["history_gaps"] = fragments
        items.append(item)
    return items


def _report_files(*, manifest: ReportManifest, record: RunRecord, run: _Run) -> Path:
    """Write the HTML after every image has been checked.

    Parameters
    ----------
    manifest
        The images of the verified PDF.
    record
        The run's final record.
    run
        What the run has done.

    Returns
    -------
    Path
        The report's path.
    """

    return write_report(
        ReportInputs(
            break_pages=run.break_pages,
            breaks=[run.breaks[index] for index in sorted(run.breaks)],
            chain_windows=_chain_windows(run.document, folder=run.folder),
            document=run.document,
            domain=run.domain,
            domain_coverage=run.domain_coverage,
            facts=run.facts,
            folder=run.folder,
            manifest=manifest,
            pages=[run.pages[index] for index in sorted(run.pages)],
            record=record,
            schema_notes=run.schema_notes,
            survey=run.survey,
        )
    )


def _review(run: _Run) -> list[ReviewIssue]:
    """List the run's review issues, from the survey to projection.

    Parameters
    ----------
    run
        What the run has done.

    Returns
    -------
    list[ReviewIssue]
        The survey's issues, then the issues of each page that has a current page
        file, in page order, then those of each break that has a verdict file, in
        break order, then the document's, then the domain schema's, then
        projection's.
    """

    issues = [] if run.survey is None else list(run.survey.issues)
    for page_index in sorted(run.pages):
        issues += run.pages[page_index].issues
    for page_index in sorted(run.breaks):
        issues += run.breaks[page_index].issues
    if run.document is not None:
        issues += run.document.issues
    if run.schema_notes is not None:
        issues += run.schema_notes.issues
    if run.domain is not None:
        issues += run.domain.issues
    return issues


def _save_record(record: RunRecord, *, run: _Run) -> None:
    """Save ``run.json`` with the files that it describes.

    A run's first record describes no file yet, so showing or withdrawing a step's
    results leaves it alone.

    Parameters
    ----------
    record
        The run's record.
    run
        What the run has done.
    """

    folder = run.folder
    names = {name for step in record.steps for name in step.outputs}
    links = {
        name: digest
        for name in folder.outputs
        if (name in names or f"{name.partition('/')[0]}/" in names)
        and (digest := folder.digest(name)) is not None
    }
    folder.save(
        RUN_FILE_NAME,
        Basis(key=fingerprint(record.settings), links=links),
        data=record,
    )


async def _schema(
    run: _Run, *, confirm: SpendConfirmation | None, pause: bool, projects: bool
) -> None:
    """Run the domain schema: reuse its outputs, or propose or map and write them.

    The step is skipped when the run has no current ``document.json``, which an
    earlier step's warning explains. It is added to ``run.steps`` when it starts and
    ended when its outputs are reused or written; a step that raises is ended by the
    caller.

    Parameters
    ----------
    run
        The run, which the step updates, after assembly and translation. Its schema
        source is set.
    confirm
        Called with the cost estimate, when no earlier step of the run made one and
        a request is to be sent; returns whether to continue. ``None`` continues
        without asking.
    pause
        Whether the run pauses before projection when the step asks for a proposal
        or a mapping.
    projects
        Whether projection comes after the step in this run, so an estimate made
        here covers it, unless the run is to pause before it, and checks its API
        key.
    """

    config, folder = run.config, run.folder
    document, source = run.document, run.schema_source
    if source is None:
        raise RuntimeError("the domain schema needs its source")
    step = _Step(name=_SCHEMA_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_SCHEMA_STEP):
        if document is None:
            step.end("skipped")
            return
        plan = plan_schema(document, config=config, folder=folder, source=source)
        if not plan.asks_model:
            await run.guard.revise(plan.estimate(config), reason=_REASONS[_SCHEMA_STEP])
        plan.show_notes(folder)
        if plan.asks_model:
            result = await _ask_schema_model(
                plan,
                confirm=confirm,
                projects=projects and not (pause and plan.asks_answer),
                run=run,
                step=step,
            )
            run.schema_asked = plan.asks_answer
        else:
            result = await make_schema(
                plan,
                config=config,
                folder=folder,
                model=None,
                on_attached=step.record_transport,
                pdf=run.pdf,
            )
        notes = run.schema_notes = result.notes
        if notes.answer is not None:
            step.outputs.append(f"{SCHEMA_FOLDER_NAME}/")
        if notes.schema_source == "proposed":
            step.outputs.append(SCHEMA_PROPOSED_FILE_NAME)
        step.outputs.append(SCHEMA_NOTES_FILE_NAME)
    step.end("reused" if plan.reused else "completed")


def _schema_before_document(*, preview: _Preview, source: SchemaSource) -> StepEstimate:
    """Estimate the domain schema before ``document.json`` exists, from the text layer.

    The evidence pack is sized as every page's text-layer characters plus
    `TYPICAL_PACK_CHARS_PER_PAGE` a page.

    Parameters
    ----------
    preview
        What the estimates read.
    source
        The schema the step would use.

    Returns
    -------
    StepEstimate
        The step's estimate, one proposal or mapping with no saved answer.
    """

    config, pages = preview.config, preview.facts.facts.pages
    pack = sum(page.text.chars + TYPICAL_PACK_CHARS_PER_PAGE for page in pages)
    instructions = config.advanced.schema.instructions
    if source.schema is None:
        fixed = len(proposer_instructions(instructions, styles=config.styles)) + len(
            json.dumps(ProposalAnswer.model_json_schema())
        )
    else:
        fixed = (
            len(mapper_instructions(instructions, styles=config.styles))
            + len(json_line(source.schema))
            + len(json.dumps(MappingAnswer.model_json_schema()))
        )
    size = AssemblyRequestSize(
        answered=False, chars=fixed + pack, images=0, pdf_pages=len(pages)
    )
    return estimate_schema(
        config=config,
        kind="proposal" if source.schema is None else "mapping",
        size=size,
    )


def _schema_estimate(
    document: DocumentFile | None, *, preview: _Preview, projects: bool
) -> list[StepEstimate]:
    """Size the schema and projection jobs through the next pause."""

    source = preview.source
    if source is None:
        return []
    plan = None
    if document is None:
        estimates = [_schema_before_document(preview=preview, source=source)]
    else:
        plan = plan_schema(
            document,
            config=preview.config,
            folder=preview.folder,
            quiet=True,
            source=source,
        )
        estimates = [plan.estimate(preview.config)]
    asks = plan is None or plan.asks_answer
    if projects and not (preview.config.pause and asks):
        estimates += _projection_after_schema(plan, preview=preview)
    return estimates


def _schema_selection(config: Config, *, folder: OutputFolder) -> SchemaSource:
    """Withdraw stale results when execution rejects the editable schema."""

    try:
        return resolve_schema_source(config, folder=folder)
    except ConfigError:
        if schema_changed(folder):
            _prepare_folder(folder)
            folder.withdraw([SCHEMA_NOTES_FILE_NAME])
        raise


def _schema_summary(notes: SchemaNotesFile) -> str:
    """Describe the domain schema's notes, for the step's summary line.

    Parameters
    ----------
    notes
        The notes the step wrote or reused.

    Returns
    -------
    str
        Such as `` (proposed schema; 9 sections mapped, 3 left out; 4 units and
        boxes placed on their own; 2 issues)``.
    """

    mapped = sum(section.path is not None for section in notes.sections)
    parts = len(notes.parts)
    placed = (
        "1 unit or box placed on its own"
        if parts == 1
        else f"{parts} units and boxes placed on their own"
    )
    issues = len(notes.issues)
    return (
        f" ({notes.schema_source} schema; {mapped} section"
        f"{'' if mapped == 1 else 's'} mapped, {len(notes.sections) - mapped} left "
        f"out; {placed}; {issues} issue{'' if issues == 1 else 's'})"
    )


def _selected_pages(*, config: Config, pdf: PdfInfo) -> list[int]:
    """Turn the ``pages`` setting into the indexes of the selected pages.

    Parameters
    ----------
    config
        The run's settings.
    pdf
        The opened PDF, for its page count.

    Returns
    -------
    list[int]
        The selected pages' 0-based indexes, in order; every page when ``pages`` is
        unset.

    Raises
    ------
    ConfigError
        If ``pages`` names a page past the PDF's last page.
    """

    count = pdf.page_count
    if config.pages is None:
        return list(range(count))

    ranges = parse_pages(config.pages)
    if ranges[-1][1] > count:
        noun = "page" if count == 1 else "pages"
        raise for_display(
            ConfigError(
                f"1 invalid setting:\n- pages: {config.pages} goes past the last page; "
                f"{pdf.name} has {count} {noun}"
            )
        )
    return [index for first, last in ranges for index in range(first - 1, last)]


def _shown_pages(run: _Run) -> dict[int, CurrentPage]:
    """Return the pages that the run reused or wrote, by page index."""

    return current_pages(
        [run.planned[index] for index in sorted(run.pages)], folder=run.folder
    )


def _skip_steps(run: _Run, names: Sequence[str]) -> None:
    """Record steps the run will not reach as skipped.

    Parameters
    ----------
    run
        The run.
    names
        The steps, in order.
    """

    # A new document can have the same evidence pack even when the selected
    # schema or its settings changed. Check saved notes before publishing the pause.
    if (
        _SCHEMA_STEP in names
        and run.document is not None
        and run.schema_source is not None
        and run.folder.record(SCHEMA_NOTES_FILE_NAME) is not None
    ):
        plan = plan_schema(
            run.document,
            config=run.config,
            folder=run.folder,
            quiet=True,
            source=run.schema_source,
        )
        plan.show_notes(run.folder)

    for name in names:
        step = _Step(name=name, started_at=datetime.now(UTC))
        step.end("skipped")
        run.steps.append(step)


@asynccontextmanager
async def _step_model(
    run: _Run,
    *,
    confirm: SpendConfirmation | None,
    pdf: PdfInfo | None = None,
    steps: list[StepEstimate],
) -> AsyncGenerator[LedgerModel]:
    """Settle the spending for a step, then open its model and log it.

    Every request of a run goes through a model opened here.

    Parameters
    ----------
    run
        The run.
    confirm
        Called with the cost estimate when no earlier step of the run made one;
        returns whether to continue. ``None`` continues without asking.
    pdf
        The PDF the step's requests carry, or ``None`` when they carry none.
    steps
        The estimate of the step, then of the steps after it that the run is
        expected to reach.

    Yields
    ------
    LedgerModel
        The model, until the block ends.
    """

    step = steps[0].name
    await _ask_before_spending(run, confirm=confirm, steps=steps)
    choice = getattr(run.config, f"{step}_model")
    settings = getattr(run.config.advanced, step)
    context = LedgerContext(
        agent=None,
        completed={},
        folder=run.folder,
        guard=run.guard,
        journal=run.journal,
        pdf=pdf,
        pdf_range=None,
        run_id=run.run_id,
        source=run.snapshot,
        step=step,
        target=JobTarget(),
    )
    async with build_model(
        choice=choice, config=run.config, context=context, step_settings=settings
    ) as model:
        logger.info(
            "Model ready: {model_id} from {provider}, effort {effort}, {mode} "
            "structured output",
            effort=settings.effort,
            mode=output_mode(model),
            model_id=choice.model_id,
            provider=choice.provider,
        )
        if step not in (_ASSEMBLY_STEP, _TRANSLATION_STEP):
            # Assembly and translation select their work in several rounds.
            await run.guard.select(step=step)
        yield model


def _step_summary(step: StepRecord, *, run: _Run) -> str:
    """Describe how a step ended, for the summary.

    Parameters
    ----------
    step
        The step's record.
    run
        The run, for the document it assembled, translated or reused and the
        requests it made.

    Returns
    -------
    str
        Such as ``survey reused``, ``extraction completed (8 pages selected: 6
        extracted, 2 reused)``, ``page_breaks completed (7 breaks: 5 judged, 2
        reused)``, ``assembly completed (40 units in the reading flow, 6 outside
        it; 1 decision: 1 made, 0 reused; 3 chains: 2 joined, 1 split, 1 reused;
        outline of 12 headings, made; 85 plain versions made)`` or ``translation
        completed (35 texts into fr: 30 sent, 4 reused, 1 already in it; 30 plain
        versions made)`` or ``schema completed (proposed schema; 9 sections mapped, 3
        left out; 2 issues)`` or ``projection completed (12 windows, 3 asked, 9
        reused; 140 objects; 6 uncited places; 2 issues)``.
    """

    text = f"{step.name} {step.status}"
    document = run.document
    if step.name == _ASSEMBLY_STEP and document is not None:
        text += _assembly_summary(document, reused=step.status == "reused", run=run)
    if step.name == _TRANSLATION_STEP and document is not None:
        text += _translation_summary(document, reused=step.status == "reused", run=run)
    notes = run.schema_notes
    if step.name == _SCHEMA_STEP and step.status != "skipped" and notes is not None:
        text += _schema_summary(notes)
    domain, coverage = run.domain, run.domain_coverage
    if step.name == _PROJECTION_STEP and domain is not None and coverage is not None:
        text += _projection_summary(domain, coverage=coverage, run=run)
    if step.pages is not None:
        pages = step.pages
        text += (
            f" ({_pages_text(pages.selected)} selected: {pages.extracted} "
            f"extracted, {pages.reused} reused)"
        )
    if step.breaks is not None:
        breaks = step.breaks
        text += (
            f" ({_breaks_text(breaks.total)}: {breaks.judged} judged, "
            f"{breaks.reused} reused)"
        )
    return text


async def _steps(
    run: _Run, *, confirm: SpendConfirmation | None, last: str, pause: bool
) -> RunStatus:
    """Run the survey and the steps after it up to ``last``, or pause.

    The step that makes the run's first request makes the cost estimate first: the
    survey when it runs, otherwise page extraction when it has pages to extract,
    otherwise page-break verification when it has breaks to judge, otherwise assembly
    when it has a request to make, otherwise translation, otherwise the domain
    schema, otherwise projection. Each step up to ``last`` that the run does not
    reach after a pause is recorded as skipped.

    Parameters
    ----------
    run
        The run, which the steps update.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    last
        The last step to run: page extraction, page-break verification, assembly,
        translation, the domain schema or projection. Translation runs before the
        domain schema only while ``translate_to`` is set.
    pause
        Whether to stop after a step that wrote new output, a new survey, new page
        files or new verdict files, before the next step, before translation and
        the later steps when assembly asked for a decision, a chain or the outline,
        before the domain schema when translation asked for new translations, and
        before projection when the domain schema asked for a proposal or a
        mapping.

    Returns
    -------
    RunStatus
        ``paused`` when the run paused, otherwise ``completed``.
    """

    steps = [_EXTRACTION_STEP, _BREAKS_STEP, _ASSEMBLY_STEP]
    if run.config.translate_to is not None:
        steps.append(_TRANSLATION_STEP)
    steps += [_SCHEMA_STEP, _PROJECTION_STEP]
    later = steps[: steps.index(last) + 1]
    # With pause on, a step that makes a request is the last one the run is sure to
    # reach, so its estimate covers no later step.
    follows = () if pause else later
    survey = await _survey(run, confirm=confirm, follows=follows)
    new_survey = run.steps[-1].status == "completed"
    if new_survey and pause:
        _skip_steps(run, later)
        return "paused"
    run.planned = await prepare_prompts(
        config=run.config,
        execute=True,
        folder=run.folder,
        survey=survey,
        worker=run.worker,
    )
    await _extraction(
        run, confirm=confirm, extract_only=last == _EXTRACTION_STEP, follows=follows
    )
    # Page breaks and joins can still need any page's visible image.
    await run.worker.release_images(keep=range(run.pdf.page_count))
    if last == _EXTRACTION_STEP:
        return "completed"
    new_pages = run.steps[-1].status == "completed"
    status = await _page_breaks(
        run, confirm=confirm, follows=follows, pause=pause and new_pages
    )
    if last == _BREAKS_STEP:
        return status
    # A PDF of one page has no breaks, so its new page files pause before assembly.
    wrote = run.steps[-1].status == "completed" or (
        new_pages and run.pdf.page_count == 1
    )
    if status == "paused" or (pause and wrote):
        _skip_steps(run, later[later.index(_ASSEMBLY_STEP) :])
        return "paused"
    after = later[later.index(_ASSEMBLY_STEP) + 1 :]
    return await _document_steps(run, confirm=confirm, later=after, pause=pause)


async def _survey(
    run: _Run, *, confirm: SpendConfirmation | None, follows: Collection[str]
) -> PdfSurvey:
    """Run the survey step: measure the PDF, then reuse or make the survey.

    A new survey first checks the API keys and the cost estimate of every step the
    run will reach, and asks before spending. The step is added to ``run.steps``
    when it starts and ended when it reuses or makes the survey; a step that raises
    is ended by the caller.

    Parameters
    ----------
    run
        The run, which the step updates.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    follows
        The later steps that run after a new survey in this run without a pause, so
        the estimate covers them and their API keys are checked before the survey
        spends anything: every selected page for page extraction, the breaks the run
        would judge, and assembly and translation before the verdicts exist.

    Returns
    -------
    PdfSurvey
        The survey, reused or new.
    """

    config = run.config
    step = _Step(name=_SURVEY_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_SURVEY_STEP):
        run.facts = await measure_facts(
            folder=run.folder,
            overwrite=config.overwrite,
            pdf=run.pdf,
            worker=run.worker,
        )
        step.outputs.append(FACTS_FILE_NAME)
        plan = plan_survey(config=config, facts=run.facts, folder=run.folder)
        if plan.result is not None:
            run.survey = publish_survey(plan, folder=run.folder)
            step.outputs.append(SURVEY_FILE_NAME)
            step.end("reused")
            return run.survey

        # The survey is asked for before any page is extracted, so no page can pause
        # the run here.
        preview = run.preview(pause=False)
        steps = [plan.estimate(config)]
        if _EXTRACTION_STEP in follows:
            steps.append(
                _extraction_before_survey(preview=preview, selected=run.selected)
            )
        if _BREAKS_STEP in follows:
            steps += _after_pages(
                follows=follows,
                pages={},
                preview=preview,
                survey=None,
                to_extract=run.selected,
            )
        async with _step_model(run, confirm=confirm, pdf=run.pdf, steps=steps) as model:
            run.survey, step.transport = await run_survey(
                config=config,
                model=model,
                on_attached=step.record_transport,
                pdf=run.pdf,
                plan=plan,
                worker=run.worker,
            )
    step.outputs.append(SURVEY_FILE_NAME)
    step.end("completed")
    return run.survey


async def _translation(
    run: _Run,
    *,
    confirm: SpendConfirmation | None,
    follows: Collection[str],
    pause: bool,
) -> None:
    """Run translation: reuse ``document.json``'s translations, or translate and write.

    The step is skipped when assembly was skipped, which its warning explains. It is
    added to ``run.steps`` when it starts and ended when the translations are reused
    or ``document.json`` is written; a step that raises is ended by the caller.

    Parameters
    ----------
    run
        The run, which the step updates, after assembly. ``translate_to`` is set.
    confirm
        Called with the cost estimate, when no earlier step of the run made one and
        a text is to be translated or a translation sent for its plain version;
        returns whether to continue. ``None`` continues without asking.
    follows
        The later steps of this run, the domain schema and projection, that come
        after translation unless the run pauses first, so an estimate made here
        covers those the run is expected to reach and checks their API keys.
    pause
        Whether the run pauses after translation when it asks for new
        translations, and before projection when the domain schema asks for a
        proposal or a mapping.
    """

    config, document, folder = run.config, run.document, run.folder
    step = _Step(name=_TRANSLATION_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_TRANSLATION_STEP):
        if document is None:
            step.end("skipped")
            return
        # A reused assembly can still hold the previous language. Keep it out
        # of the review and report if planning itself fails.
        run.document = None
        plan = plan_translation(document, config=config, folder=folder)
        if not plan.asks_model:
            await run.guard.revise(
                plan.estimate(config), reason=_REASONS[_TRANSLATION_STEP]
            )
        held = document.translation
        if (
            plan.asks_model
            or plan.translation_answers
            or plan.plain_answers
            or (plan.reused and held is not None and held.answers)
        ):
            step.outputs.append(f"{TRANSLATION_FOLDER_NAME}/")
        step.outputs.append(DOCUMENT_FILE_NAME)
        if plan.reused:
            plan.show_answers(document, folder=folder)
            folder.select({DOCUMENT_FILE_NAME: document_basis(document, folder=folder)})
            run.document = document
            step.end("reused")
            return
        # Model setup or a spending decision can stop the run before translation.
        folder.withdraw([DOCUMENT_FILE_NAME])
        if plan.asks_model:
            result = await _ask_translation_model(
                plan,
                confirm=confirm,
                follows=() if pause and _new_translations_planned(plan) else follows,
                pause=pause,
                run=run,
            )
        else:
            result = await translate_document(
                plan, config=config, folder=folder, model=None
            )
        run.copied = result.copied
        run.document = result.document
        run.translation_plain_asked = result.plain_asked
        run.translation_reviewed = result.reviewed
        run.translations_asked = result.translations_asked
    step.end("completed")


def _translation_before_document(preview: _Preview) -> list[StepEstimate]:
    """Estimate translation before ``document.json`` exists, from the text layer.

    Parameters
    ----------
    preview
        What the estimates read.

    Returns
    -------
    list[StepEstimate]
        The step's estimate, every page's text sent for its translation and, while
        ``plain_text`` is on, for the translation's plain version; nothing while
        ``translate_to`` is unset.
    """

    config, facts = preview.config, preview.facts
    if config.translate_to is None:
        return []
    return [
        conditional_estimate(
            estimate_translation(
                config=config,
                plain=translation_plain_request_sizes_before_document(
                    config=config, facts=facts.facts
                ),
                translations=translation_request_sizes_before_document(
                    config=config, facts=facts.facts
                ),
            ),
            conditional_batches(config),
            verify=config.verify_translation,
        )
    ]


def _translation_summary(document: DocumentFile, *, reused: bool, run: _Run) -> str:
    """Describe what translation made or reused, for the step's summary line.

    Parameters
    ----------
    document
        The document translation wrote or reused, with its translation record.
    reused
        Whether translation reused ``document.json``'s translations.
    run
        The run, for the texts translation sent and copied.

    Returns
    -------
    str
        Such as `` (35 texts into fr: 30 sent, 4 reused, 1 already in it; 1 without
        a translation; 30 plain versions made; 6 answers reviewed by the
        verifier)``, or `` (35 texts into fr)`` when the translations are reused.
        Empty when the document has no translation record.
    """

    record = document.translation
    if record is None:
        return ""
    texts = [
        text
        for unit in [*document.units, *document.furniture]
        for text in unit_texts(unit)
    ]
    count = len(texts)
    text = f" ({count} text{'' if count == 1 else 's'} into {record.language}"
    if not reused:
        sent, copied = run.translations_asked, run.copied
        text += f": {sent} sent, {count - sent - copied} reused, {copied} already in it"
    missing = sum(item.translation is None for item in texts)
    if missing:
        text += f"; {missing} without a translation"
    if not reused and any(answer.kind == "plain" for answer in record.answers):
        plain = run.translation_plain_asked
        text += f"; {plain} plain version{'' if plain == 1 else 's'} made"
    reviewed = 0 if reused else run.translation_reviewed
    if reviewed:
        text += (
            f"; {reviewed} answer{'' if reviewed == 1 else 's'} reviewed by the "
            "verifier"
        )
    return text + ")"


def _unselected_pages(
    pages: Sequence[PlannedPage], *, selected: Collection[int]
) -> list[PlannedPage]:
    """Retain only pages that need neither a request nor a local write."""

    return [
        page
        for page in pages
        if page.page_index not in selected
        and page.stored is not None
        and not page.crops
    ]


def _warn_accounting(history: Accounting) -> None:
    """Notify callers even on free reuse or inspection without a run record."""

    for item in _accounting_warnings(history):
        warn(item.message, code=item.code, details=item.details)


def _warn_other_pdf(folder: OutputFolder) -> None:
    """Warn when the output folder holds results for another PDF.

    Parameters
    ----------
    folder
        The output folder.
    """

    others = folder.other_pdf
    if others:
        warn(
            f"{folder.folder} holds {' and '.join(others)} for another PDF. This run "
            "replaces them, and the folder's earlier spend still counts toward "
            "max_cost.",
            code="other_pdf_in_folder",
            details={"files": others},
        )


async def _write_report(record: RunRecord, *, run: _Run) -> Path | None:
    """Write the report off the event loop, logging an error instead of raising.

    A report that cannot be written does not change how the run ended.

    Parameters
    ----------
    record
        The run's final record.
    run
        What the run has done.

    Returns
    -------
    Path | None
        The report's path, or ``None`` when it could not be written.
    """

    try:
        manifest = await run.worker.call(
            partial(render_pages, folder=run.folder, snapshot=run.snapshot)
        )
        # The worker waits for pending writes on exit, even on cancellation.
        path = await run.worker.call(
            lambda _: _report_files(manifest=manifest, record=record, run=run)
        )
    except (OSError, OutputError, PdfError, RuntimeError, ValueError):
        logger.error("The report could not be written.")
        return None
    logger.info("Report written: {path}", path=path)
    return path


def load_run(output_dir: Path, *, recover_obscured: str | None = None) -> RunResult:
    """Read an output folder back as Python objects, with no model call.

    Parameters
    ----------
    output_dir
        The output folder.
    recover_obscured
        The PDF's SHA-256 digest to inspect its authorized result, or ``None``
        to read the ordinary output folder.

    Returns
    -------
    RunResult
        The folder's ``run.json``, ``pdf_facts.json``, ``pdf_survey.json``,
        ``cost.jsonl``, the page files in ``pages/`` made from the PDF in
        ``pdf_facts.json``, in page order, the verdict files in ``page_breaks/``
        made from that PDF and from two of those page files as written, in break
        order, ``document.json`` when it was made from that PDF and from every
        page file and verdict file returned, as written, ``schema_notes.json``
        when its schema, answer and rebuilt notes agree, and ``domain.json``
        and ``domain_coverage.json`` when the domain was made from that
        ``document.json`` as written and from those notes, and the report describes
        it. A part is ``None``, or empty, when its files are absent; the pages,
        verdicts, document, notes, domain and report are empty or ``None`` without
        ``pdf_facts.json``.

        If ``domain.json`` or ``domain_coverage.json`` is missing or no longer
        current, both are ``None``. A page whose figure image is missing or changed is
        left out, and so is every result that needs that page. The other pages are
        still returned.

    Raises
    ------
    OutputError
        If the folder does not exist, holds none of those files, or holds one that
        is not valid JSON or does not match its schema. The error names the file.
        ``domain.json`` and ``domain_coverage.json`` are read only when
        ``document.json`` and ``schema_notes.json`` are current.
    """

    return _load_result(inspect_output(output_dir, pdf_sha256=recover_obscured))


async def run_assembly_step(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None,
) -> DocumentFile | None:
    """Assemble ``document.json``, running or reusing the earlier steps first.

    The survey, page extraction and page-break verification run or are reused as in
    `run_page_breaks_step`. No ``run.json`` and no report are written, and the run
    never pauses, since the caller asked for assembly. Assembly is skipped when
    page-break verification was skipped because a page has no current page file,
    which its warning names. A PDF of one page has no breaks and is assembled.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.

    Returns
    -------
    DocumentFile | None
        The document, reused or new, or ``None`` when assembly was skipped.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    ConfigError
        If ``pages`` names a page past the PDF's last page.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PageBreakError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a break.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If a request fails after the provider retries.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    async with _open_run(
        config=config,
        decide_over_max_cost=decide_over_max_cost,
        recover_obscured=recover_obscured,
    ) as run:
        await _steps(run, confirm=None, last=_ASSEMBLY_STEP, pause=False)
        return run.document


async def run_estimate(
    *, config: Config, recover_obscured: bool | None
) -> CostEstimate:
    """Estimate what a run would cost, writing nothing and calling no model.

    Use the same page, break and document plans as the first spending
    decision. Count missing producers and reviews separately. Until the
    inputs are available, use the measured pages to size likely requests.
    Current first judgments can supply provisional links while independent
    judgments are pending. A later disagreement can change the work.

    Respect the configured stopping point, including a pause after local
    page or verdict writes. Read-only previews publish no results.

    Parameters
    ----------
    config
        The run's settings, already checked.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.

    Returns
    -------
    CostEstimate
        The estimate, also logged.

    Raises
    ------
    ConfigError
        If ``pages`` names a page past the PDF's last page, or the user's ``schema``
        or an edited ``schema_proposed.json`` cannot be used.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    """

    async with _open(
        config, read_only=True, recover_obscured=recover_obscured
    ) as opened:
        folder, worker = opened.folder, opened.worker
        source = (
            None
            if config.document_only
            else resolve_schema_source(config, folder=folder)
        )
        facts = await measure_facts(
            folder=folder,
            overwrite=config.overwrite,
            pdf=opened.pdf,
            save=False,
            worker=worker,
        )
        preview = _Preview(config=config, facts=facts, folder=folder, source=source)
        survey_plan = plan_survey(config=config, facts=facts, folder=folder, quiet=True)
        steps = [survey_plan.estimate(config)]
        if survey_plan.result is not None:
            planned = await prepare_prompts(
                config=config,
                execute=False,
                folder=folder,
                survey=survey_plan.result,
                worker=worker,
            )
            steps += _after_survey(
                planned,
                preview=preview,
                selected=opened.selected,
                survey=survey_plan.result,
            )
        elif not config.pause:
            steps.append(
                _extraction_before_survey(preview=preview, selected=opened.selected)
            )
            steps += _after_pages(
                pages={}, preview=preview, survey=None, to_extract=opened.selected
            )
        estimate = _estimate_cost(config=config, journal=opened.journal, steps=steps)
        return caller_estimate(estimate)


async def run_extraction_step(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None,
) -> list[PageFile]:
    """Extract the selected pages, running or reusing the survey first.

    No ``run.json`` and no report are written, and the run never pauses: the caller
    asked for page extraction. The estimate, the ``max_cost`` check on it and the
    API-key checks cover both steps before the first request, as in a full run.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.

    Returns
    -------
    list[PageFile]
        The selected pages' page files, reused or new, in page order.

    Raises
    ------
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    ConfigError
        If ``pages`` names a page past the PDF's last page.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If a request fails after the provider retries.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    async with _open_run(
        config=config,
        decide_over_max_cost=decide_over_max_cost,
        recover_obscured=recover_obscured,
    ) as run:
        await _steps(run, confirm=None, last=_EXTRACTION_STEP, pause=False)
        return [run.pages[index] for index in run.selected]


async def run_measure(*, config: Config) -> PdfFacts:
    """Prepare the output folder, then measure the PDF or reuse its saved facts.

    No API key is needed and no model is called.

    Parameters
    ----------
    config
        The run's settings, already checked.

    Returns
    -------
    PdfFacts
        The facts, as saved in ``pdf_facts.json``.

    Raises
    ------
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    """

    async with _open(config, recover_obscured=False, select_pages=False) as opened:
        _prepare_folder(opened.folder)
        _warn_other_pdf(opened.folder)
        return await measure_facts(
            folder=opened.folder,
            overwrite=config.overwrite,
            pdf=opened.pdf,
            worker=opened.worker,
        )


async def run_page_breaks_step(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None,
) -> list[BreakFile]:
    """Verify the page breaks, running or reusing the survey and page extraction first.

    No ``run.json`` and no report are written, and the run never pauses, since the
    caller asked for page-break verification. The estimate, the ``max_cost`` check on
    it and the API-key checks cover every step the run will reach before the first
    request, as in a full run. Page-break verification is skipped, with an info line
    or a warning, when the PDF has one page or a page has no current page file after
    page extraction.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.

    Returns
    -------
    list[BreakFile]
        Every break's verdict file, reused or new, in break order, or none when
        page-break verification was skipped.

    Raises
    ------
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    ConfigError
        If ``pages`` names a page past the PDF's last page.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PageBreakError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a break.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If a request fails after the provider retries.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    async with _open_run(
        config=config,
        decide_over_max_cost=decide_over_max_cost,
        recover_obscured=recover_obscured,
    ) as run:
        await _steps(run, confirm=None, last=_BREAKS_STEP, pause=False)
        return [run.breaks[index] for index in sorted(run.breaks)]


async def run_pipeline(
    *,
    config: Config,
    confirm: SpendConfirmation | None,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None,
) -> RunResult:
    """Run the pipeline on the PDF and record the run in ``run.json``.

    The PDF is opened, and ``pages`` checked against it, before anything is written.
    Then the output folder is prepared: created, cleared of temporary files left by
    interrupted writes, and checked for results of another PDF. Unless
    ``document_only`` is on, the schema the domain schema uses is settled before
    ``run.json`` is written. The survey runs, then page extraction, then page-break
    verification, then assembly, which asks the model how each chain of items the
    verdicts link joins, then translation while ``translate_to`` is set, then the
    domain schema unless ``document_only`` is on, then projection unless
    ``document_only`` or ``schema_only`` is on. With ``pause`` on, the run ends
    ``paused`` after a new survey, after page extraction wrote new page files, after
    page-break verification wrote new verdict files, before translation and the
    later steps when assembly asked for a decision, a chain or the outline, before
    the domain schema when translation asked for new translations, or before
    projection when the domain schema asked for a proposal or a mapping.

    Parameters
    ----------
    config
        The run's settings, already checked.
    confirm
        Called with the cost estimate; returns whether to continue. ``None``
        continues without asking.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.

    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.

    Returns
    -------
    RunResult
        The run's record, facts, survey, current page files, verdict files, document,
        domain schema notes, filled domain, coverage report and the
        folder's ledger.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    ConfigError
        If ``pages`` names a page past the PDF's last page, or the user's ``schema``
        or an edited ``schema_proposed.json`` cannot be used.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PageBreakError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a break.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProjectionError
        If projection's model refuses, runs out of output tokens, or never gives a
        usable answer for a window.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    SchemaError
        If the domain schema's model refuses, runs out of output tokens, or never
        gives a usable answer.
    SpendDeclinedError
        If ``confirm`` declines or the work falls outside the selected plan.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    async with _open(config, recover_obscured=recover_obscured) as opened:
        folder = opened.folder
        source = (
            None if config.document_only else _schema_selection(config, folder=folder)
        )
        folder.plan_write(RUN_FILE_NAME)
        _prepare_folder(folder)
        run = _new_run(opened, config=config, decide_over_max_cost=decide_over_max_cost)
        run.projects = not (config.document_only or config.schema_only)
        run.schema_source = source
        with collect_warnings() as collected:
            run.warnings = collected
            _warn_other_pdf(folder)
            _save_record(_record(run, error=None, status="running"), run=run)
            try:
                last = _PROJECTION_STEP if run.projects else _SCHEMA_STEP
                if config.document_only:
                    last = (
                        _ASSEMBLY_STEP
                        if config.translate_to is None
                        else _TRANSLATION_STEP
                    )
                status = await _steps(
                    run, confirm=confirm, last=last, pause=config.pause
                )
            except (BudgetExceededError, SpendDeclinedError) as error:
                await _finish(run, error=error, status="stopped")
                raise
            except (KeyboardInterrupt, asyncio.CancelledError) as error:
                await _finish(run, error=error, status="interrupted")
                raise
            except Exception as error:
                await _finish(run, error=error, status="failed")
                raise
            record = await _finish(run, error=None, status=status)

            return RunResult(
                accounting=record.cost.accounting,
                breaks=[run.breaks[index] for index in sorted(run.breaks)],
                document=run.document,
                domain=run.domain,
                domain_coverage=run.domain_coverage,
                facts=run.facts,
                ledger=run.journal.ledger.entries,
                output_dir=folder.folder,
                pages=[run.pages[index] for index in sorted(run.pages)],
                record=record,
                schema_notes=run.schema_notes,
                survey=run.survey,
            )


async def run_projection_step(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None,
) -> DomainFile | None:
    """Fill the domain schema, running or reusing the earlier steps first.

    The steps up to the domain schema run or are reused as in `run_schema_step`.
    Last, projection fills the domain schema from ``document.json``, one window at
    a time, and writes ``domain.json`` and ``domain_coverage.json``. ``document_only``
    and ``schema_only`` are ignored. No ``run.json`` and no report are written, and
    the run never pauses, since the caller asked for projection. Projection is
    skipped when assembly was skipped because a page has no current page file,
    which its warning names.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.

    Returns
    -------
    DomainFile | None
        The filled domain, reused or new, or ``None`` when assembly was skipped.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    ConfigError
        If ``pages`` names a page past the PDF's last page, or the user's ``schema``
        or an edited ``schema_proposed.json`` cannot be used.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PageBreakError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a break.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProjectionError
        If projection's model refuses, runs out of output tokens, or never gives a
        usable answer for a window.
    ProviderError
        If a request fails after the provider retries.
    SchemaError
        If the domain schema's model refuses, runs out of output tokens, or never
        gives a usable answer.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    async with _open_run(
        config=config,
        decide_over_max_cost=decide_over_max_cost,
        recover_obscured=recover_obscured,
        with_schema=True,
    ) as run:
        run.projects = True
        await _steps(run, confirm=None, last=_PROJECTION_STEP, pause=False)
        return run.domain


async def run_schema_step(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None,
) -> SchemaNotesFile | None:
    """Make the domain schema, running or reusing the earlier steps first.

    Which schema the step uses is settled first, before any request: the user's
    ``schema``, a proposal, or a ``schema_proposed.json`` the user edited. The
    survey, page extraction, page-break verification and assembly then run or are
    reused as in `run_assembly_step`, then translation as in `run_translation_step`
    when ``translate_to`` is set. Last, the model proposes a schema, or maps the
    outline to the user's or edited one. No ``run.json`` and no report are written,
    and the run never pauses, since the caller asked for the domain schema. The
    domain schema is skipped when assembly was skipped because a page has no current
    page file, which its warning names.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.

    Returns
    -------
    SchemaNotesFile | None
        The domain schema's notes, reused or new, or ``None`` when assembly was
        skipped.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    ConfigError
        If ``pages`` names a page past the PDF's last page, or the user's ``schema``
        or an edited ``schema_proposed.json`` cannot be used.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PageBreakError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a break.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If a request fails after the provider retries.
    SchemaError
        If the domain schema's model refuses, runs out of output tokens, or never
        gives a usable answer.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    async with _open_run(
        config=config,
        decide_over_max_cost=decide_over_max_cost,
        recover_obscured=recover_obscured,
        with_schema=True,
    ) as run:
        await _steps(run, confirm=None, last=_SCHEMA_STEP, pause=False)
        return run.schema_notes


async def run_survey_step(
    *, config: Config, decide_over_max_cost: OverMaxCostDecision
) -> PdfSurvey:
    """Run the survey step alone: no ``run.json`` and no report.

    It writes ``pdf_facts.json``, ``pdf_survey.json`` and the ledger lines of its
    requests, as the survey does in a full run.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the survey could exceed
        ``max_cost``; returns whether to continue.

    Returns
    -------
    PdfSurvey
        The survey, reused or new.

    Raises
    ------
    BudgetExceededError
        If the survey could go over ``max_cost`` and the decision is no.
    MissingApiKeyError
        If the selected provider's API key is not set.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the survey's answer format.
    """

    async with _open(config, recover_obscured=False, select_pages=False) as opened:
        _prepare_folder(opened.folder)
        _warn_other_pdf(opened.folder)
        run = _new_run(opened, config=config, decide_over_max_cost=decide_over_max_cost)
        return await _survey(run, confirm=None, follows=())


async def run_translation_step(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None,
) -> DocumentFile | None:
    """Translate ``document.json``'s texts, running or reusing the earlier steps first.

    The survey, page extraction, page-break verification and assembly run or are
    reused as in `run_assembly_step`. No ``run.json`` and no report are written, and
    the run never pauses, since the caller asked for translation. Translation is
    skipped when assembly was skipped because a page has no current page file, which
    its warning names.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    recover_obscured
        This call's own permission to recover covered content, or ``None`` to use
        the one in the settings.

    Returns
    -------
    DocumentFile | None
        The document with its translations, reused or new, or ``None`` when
        assembly was skipped.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    ConfigError
        If ``translate_to`` is not set, or ``pages`` names a page past the PDF's
        last page.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PageBreakError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a break.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If a request fails after the provider retries.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    if config.translate_to is None:
        raise for_display(
            ConfigError(
                "1 invalid setting:\n- translate_to: not set; translation needs the "
                'language to translate into, as a BCP-47 tag such as "fr"'
            )
        )
    async with _open_run(
        config=config,
        decide_over_max_cost=decide_over_max_cost,
        recover_obscured=recover_obscured,
    ) as run:
        await _steps(run, confirm=None, last=_TRANSLATION_STEP, pause=False)
        return run.document
