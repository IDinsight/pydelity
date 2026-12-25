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

The cost estimate, the question before spending, the ``max_cost`` check on it and the
API-key checks cover every step the run will reach, once, before its first model
request: in the survey step when the survey runs, otherwise in page extraction when it
has pages to extract, otherwise in page-break verification when it has breaks to judge,
otherwise in assembly when it has a request to make, otherwise in translation, otherwise
in the domain schema, otherwise in projection. Before the verdicts exist, assembly is
estimated as one possible chain per break. A disagreement adds a decision.
The run refreshes each estimate from the jobs ready to send as the verdicts,
document, translations and schema mapping become available.
Before ``document.json`` exists, translation, the domain schema and projection are
estimated from every page's text layer, and translation is counted as sending every
text. With ``pause`` on, such an estimate counts the domain schema after translation
only when ``translation/`` holds a translation made with the run's translation inputs,
apart from its texts, and ``overwrite`` is off. The new document then most likely has
the texts those answers translated, so translation reuses them and the run goes on to
the domain schema.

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
import hashlib
import json
import re
import secrets

from collections import Counter
from collections.abc import AsyncGenerator, Callable, Collection, Generator, Sequence
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from functools import partial
from importlib.metadata import version
from itertools import groupby
from pathlib import Path

# Third Party Library
from loguru import logger
from pydantic import BaseModel, ValidationError

# Package Library
from pydelity.assembling.assembly import (
    ASSEMBLY_FOLDER_NAME,
    DOCUMENT_FILE_NAME,
    AssemblyPlan,
    AssemblyResult,
    assemble_document,
    chain_request_sizes,
    chain_request_sizes_before_verdicts,
    decision_request_sizes,
    outline_request_size,
    outline_request_size_before_verdicts,
    plain_request_sizes,
    plain_request_sizes_before_verdicts,
    plan_assembly,
)
from pydelity.assembling.chains import unit_texts
from pydelity.assembling.llm import StepModel as AssemblyStepModel
from pydelity.assembling.prompts import review_chars
from pydelity.assembling.schemas import ChainAnswerFile, ChainWindow, DocumentFile
from pydelity.config.loading import read_api_key
from pydelity.config.schemas import (
    AssemblyConfig,
    Config,
    ExtractionConfig,
    PageBreaksConfig,
    ProjectionConfig,
    SchemaConfig,
    SurveyConfig,
    TranslationConfig,
    parse_pages,
)
from pydelity.costs import accounting
from pydelity.costs.budget import (
    _CHAIN_WINDOWS,
    _JOINED_PLAIN,
    SUMMARY_LOG_KEY,
    TYPICAL_PACK_CHARS_PER_PAGE,
    AssemblyRequestSize,
    OverMaxCostDecision,
    SpendDeclinedError,
    SpendGuard,
    _conditional_batches,
    _conditional_schema,
    _format_accounting,
    _Grant,
    _Job,
    _Scope,
    estimate_assembly,
    estimate_extraction,
    estimate_page_breaks,
    estimate_projection,
    estimate_run,
    estimate_schema,
    estimate_survey,
    estimate_translation,
    format_usd,
)
from pydelity.costs.ledger import LEDGER_FILE_NAME, Ledger, read_ledger
from pydelity.costs.schemas import Accounting, CostEstimate, StepEstimate
from pydelity.errors import (
    BudgetExceededError,
    ConfigError,
    OutputError,
    PdfError,
    PydelityError,
)
from pydelity.extracting.extraction import (
    FIGURES_FOLDER_NAME,
    PAGES_FOLDER_NAME,
    PlannedPage,
    _pending_crops,
    _preview_pages,
    _restore_crops,
    extract_pages,
    page_file_path,
    plan_pages,
    prepare_prompts,
    request_sizes,
    request_sizes_before_survey,
)
from pydelity.extracting.llm import StepModel
from pydelity.extracting.rendering import PdfWorker
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline import current as publication
from pydelity.pipeline.schemas import (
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
    coverage_is_current,
    make_projection,
    plan_projection,
    window_request_sizes,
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
    make_schema,
    plan_schema,
    resolve_schema_source,
)
from pydelity.proposing.prompts import (
    evidence_pack,
    mapper_instructions,
    mapping_request,
    proposal_request,
    proposer_instructions,
)
from pydelity.proposing.schemas import MappingAnswer, ProposalAnswer, SchemaNotesFile
from pydelity.providers.factory import build_model, output_mode
from pydelity.providers.ledger_model import LedgerContext, LedgerModel
from pydelity.providers.profiles import ModelChoice, PdfTransport, parse_model
from pydelity.report.html import ReportInputs, write_report
from pydelity.report.images import REPORT_FOLDER_NAME, render_pages
from pydelity.report.schemas import ReportManifest
from pydelity.review import ReviewIssue
from pydelity.schema_versions import (
    BREAK_SCHEMA_VERSION,
    DOCUMENT_SCHEMA_VERSION,
    DOMAIN_COVERAGE_SCHEMA_VERSION,
    DOMAIN_SCHEMA_VERSION,
    FACTS_SCHEMA_VERSION,
    PAGE_SCHEMA_VERSION,
    RUN_SCHEMA_VERSION,
    SCHEMA_NOTES_SCHEMA_VERSION,
    SURVEY_SCHEMA_VERSION,
)
from pydelity.surveying.facts import (
    FACTS_FILE_NAME,
    _same_pages,
    _same_survey_source,
    facts_fingerprint,
    measure_facts,
)
from pydelity.surveying.prompts import PROMPT_VERSION, survey_pdf
from pydelity.surveying.schemas import ItemRole, PdfFacts, PdfSurvey
from pydelity.surveying.survey import (
    SURVEY_FILE_NAME,
    _prompt_lengths,
    plan_survey,
    publish_survey,
    run_survey,
)
from pydelity.translating.translation import (
    TRANSLATION_FOLDER_NAME,
    TranslationPlan,
    TranslationResult,
    current_translations,
    plan_translation,
    retained_plain_hashes,
    translate_document,
    translation_plain_request_sizes,
    translation_plain_request_sizes_before_document,
    translation_request_sizes,
    translation_request_sizes_before_document,
)
from pydelity.utils.coroutines import (
    IssuedWarning,
    collect_warnings,
    run_in_daemon_thread,
    running_step,
    warn,
)
from pydelity.utils.files import load_model, remove_stale_temp_files, write_model_atomic
from pydelity.utils.pdf import PdfInfo
from pydelity.verifying.llm import StepModel as BreakStepModel
from pydelity.verifying.prompts import json_line
from pydelity.verifying.schemas import BreakFile
from pydelity.verifying.verification import (
    BREAKS_FOLDER_NAME,
    CurrentPage,
    PlannedBreak,
    _pages_without_content,
    _possible_decisions,
    break_file_path,
    current_pages,
    plan_breaks,
    request_sizes_before_pages,
    verify_breaks,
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

# How many review issues the summary lists; ``run.json`` holds them all.
_REVIEW_ISSUES_LISTED = 10

# The domain schema's name in ``run.json``, ``cost.jsonl`` and the review list.
_SCHEMA_STEP = "schema"

# The survey step's name in ``run.json``, ``cost.jsonl`` and the review list.
_SURVEY_STEP = "survey"

# Translation's name in ``run.json``, ``cost.jsonl`` and the review list. It comes
# before `_TITLES`, which uses it.
_TRANSLATION_STEP = "translation"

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

# The run record's file name in the output folder.
RUN_FILE_NAME = "run.json"

# Asks whether to go ahead and spend, given the cost estimate.
type SpendConfirmation = Callable[[CostEstimate], bool]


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
    guard
        The run's ``max_cost`` guard, which every step's requests share, so the run
        asks for a decision at most once.
    pdf
        The PDF.
    run_id
        The run's ID.
    started_at
        When the run started (UTC).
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
    extracted
        The pages page extraction wrote a page file for in this run.
    facts
        The facts, once measured or reused.
    outline_asked
        Whether assembly asked the model for the outline, once it assembled the
        document.
    pages
        The selected pages' page files by page index, reused or written so far.
    plain_asked
        How many texts assembly sent for their plain versions, once it assembled
        the document.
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
    guard: SpendGuard
    pdf: PdfInfo
    run_id: str
    started_at: datetime
    warnings: list[IssuedWarning] = field(default_factory=list)
    break_pages: dict[int, PageFile] = field(default_factory=dict)
    breaks: dict[int, BreakFile] = field(default_factory=dict)
    chains_asked: int = 0
    copied: int = 0
    decisions_asked: int = 0
    document: DocumentFile | None = None
    domain: DomainFile | None = None
    domain_coverage: DomainCoverageFile | None = None
    extracted: set[int] = field(default_factory=set)
    facts: PdfFacts | None = None
    outline_asked: bool = False
    pages: dict[int, PageFile] = field(default_factory=dict)
    plain_asked: int = 0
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

    def _estimate_config(self, *, pause: bool) -> Config:
        """Use this call's stopping point when previewing later requests."""

        return self.config.model_copy(
            update={
                "document_only": self.schema_source is None,
                "pause": pause,
                "schema_only": self.schema_source is not None and not self.projects,
            }
        )

    def _scope(self) -> _Scope:
        """Identify the settings, PDF and extraction pages selected for this run."""

        return self.config, self.pdf, tuple(self.selected), self.run_id


def _accounting_warnings(history: Accounting) -> list[WarningItem]:
    """Describe gaps separately from responses whose model has no price."""

    items: list[WarningItem] = []
    if history._incomplete():
        message = (
            "Spend history is incomplete. "
            f"The output folder has a {_format_accounting(history)}."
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


def _admit_pages(*, folder: Path, pages: Collection[PageFile]) -> None:
    """Recheck the bytes and crops before restoring each selected page."""

    for page_file in pages:
        publication.page_prompts()[page_file.page_index].published = page_file
        path = page_file_path(output_folder=folder, page_index=page_file.page_index)
        if load_model(model_type=PageFile, path=path).model != page_file:
            raise OutputError(
                "The saved page changed before publication."
            )._for_display()


def _affected_runs(history: Accounting) -> str:
    """Show only generated run IDs and recognized step names in warnings."""

    labels = []
    for run_id, run in history.by_run.items():
        if not run._incomplete() or not re.fullmatch(
            r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}", run_id
        ):
            continue
        steps = ", ".join(
            name
            for name, group in run.by_step.items()
            if name in _TITLES and group._incomplete()
        )
        labels.append(f"{run_id} ({steps})" if steps else run_id)
    return ", ".join(labels)


def _after_assembly(
    plan: AssemblyPlan,
    *,
    config: Config,
    facts: PdfFacts,
    source: SchemaSource | None,
) -> list[StepEstimate]:
    """Disclose later steps a review could bring forward into this run."""

    estimates = _after_kept_answers(plan, config=config, facts=facts, source=source)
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

    reason = (
        "An assembly correction can remove the need for a new answer "
        "and let the run reach this step without pausing."
    )
    if config.translate_to is not None and _TRANSLATION_STEP not in included:
        translation = estimate_translation(config=config, plain=(), translations=())
        estimates.append(
            translation._conditional(
                reasons=[reason, *_conditional_batches(config)],
                verify=config.verify_translation,
            )
        )
    if source is None:
        return estimates
    if _SCHEMA_STEP not in included:
        kind = "proposal" if source.schema is None else "mapping"
        schema = estimate_schema(config=config, kind=kind, size=None)
        estimates.append(
            _conditional_schema(schema, config=config)._conditional(
                reasons=[reason], verify=config.verify_schema
            )
        )
    if not config.schema_only and _PROJECTION_STEP not in included:
        projection = estimate_projection(config=config, windows=())
        estimates.append(
            projection._conditional(reasons=[reason], verify=config.verify_projection)
        )
    return estimates


def _after_kept_answers(
    plan: AssemblyPlan,
    *,
    config: Config,
    facts: PdfFacts,
    source: SchemaSource | None,
) -> list[StepEstimate]:
    """Estimate later requests assuming pending reviews keep their answers.

    Build a preview only from current inputs. Execution plans each step again
    from the actual kept answers, including any corrections.
    """

    if config.translate_to is None and source is None:
        return []
    document = plan.estimate_document(config)
    if document is None and config.pause:
        return []
    estimates = []
    if document is None:
        estimates = _translation_before_document(config=config, facts=facts)
    elif config.translate_to is not None:
        translation = plan_translation(document, config=config, quiet=True)
        estimate = _planned_translation_estimate(translation, config=config)
        # An outline review can change the schema pack, but translation reads
        # the units themselves. Only decisions and joins can change those texts.
        if plan.decisions_to_send or plan.chains_to_send:
            estimate = estimate._conditional(
                reasons=_conditional_batches(config), verify=config.verify_translation
            )
        estimates.append(estimate)
        if config.pause and _new_translations_planned(translation):
            return estimates
    if source is not None:
        later = _schema_estimate(
            config=config,
            document=document,
            facts=facts,
            pause=config.pause,
            projects=not config.schema_only,
            source=source,
        )
        # A fixed number of chain reviews can still change the schema input.
        if document is not None and plan.chains_to_send:
            later[0] = _conditional_schema(later[0], config=config)
        estimates += later
    return estimates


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
    *, confirm: SpendConfirmation | None, estimate: CostEstimate, run: _Run
) -> None:
    """Check the estimate against ``max_cost`` and ask whether to continue.

    If the expected cost would take the folder over ``max_cost``, only the guard's
    over-``max_cost`` question is asked. Otherwise ``confirm`` is called, if given.
    Later steps refine their estimates without repeating the question.

    Parameters
    ----------
    confirm
        Returns whether to continue. ``None`` continues without asking.
    estimate
        The cost estimate, already logged.
    run
        The run, for its ``max_cost`` guard.

    Raises
    ------
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    SpendDeclinedError
        If ``confirm`` declines or the work falls outside the selected plan.
    """

    # Check the actual spending plan without delaying validation of a
    # reusable survey when an interrupted run is inspected.
    await asyncio.to_thread(
        _check_outputs, follows={step.name for step in estimate.steps}, run=run
    )
    grant = _Grant(estimate=estimate, scope=run._scope)
    for step in estimate.steps:
        step._work = ()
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
        if not await run_in_daemon_thread(lambda: confirm(estimate)):
            raise SpendDeclinedError(
                "Stopped before any model request, so nothing was spent. The measured "
                "facts are saved and will be reused next time."
            )._for_display()
        await asyncio.to_thread(publication._preflight)
    grant._check_scope()
    run.guard._grant = grant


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

    config, survey = run.config, run.survey
    if survey is None:
        raise RuntimeError("assembly needs the survey")
    step = _Step(name=_ASSEMBLY_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_ASSEMBLY_STEP):
        pages = _assembly_pages(run, survey=survey)
        if pages is None:
            step.end("skipped")
            return
        plan = plan_assembly(config=config, pages=pages, survey=survey)
        if run.guard._grant is not None:
            await run.guard._revise(
                _planned_estimate(plan, config=config),
                reason="Assembly after the break judgments",
            )
        saved = plan.saved
        if (
            plan.chains
            or plan.decisions
            or plan.outline is not None
            or plan.plain_answers
            or plan.plain_batches
            or (saved is not None and saved.assembly.answers)
        ):
            step.outputs.append(f"{ASSEMBLY_FOLDER_NAME}/")
        step.outputs.append(DOCUMENT_FILE_NAME)
        if saved is not None:
            run.document = (
                saved
                if _TRANSLATION_STEP in follows
                else _publish_assembly(saved, config=config, reused=True)
            )
            step.end("reused")
            return
        publication.invalidate(DOCUMENT_FILE_NAME)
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
                model=None,
                on_attached=step.record_transport,
                pdf=run.pdf,
            )
        run.document = _publish_assembly(result.document, config=config, reused=False)
        run.chains_asked = result.chains_asked
        run.decisions_asked = result.decisions_asked
        run.outline_asked = result.outline_asked
        run.plain_asked = result.plain_asked
        run.reviewed = result.reviewed
    step.end("completed")


def _assembly_ahead(
    *, breaks: Sequence[PlannedBreak] | None, config: Config, facts: PdfFacts
) -> list[StepEstimate]:
    """Estimate assembly in an earlier step, and check its API key.

    Parameters
    ----------
    breaks
        Breaks between current pages, or ``None`` before the survey.
    config
        The run's settings.
    facts
        The facts.

    Returns
    -------
    list[StepEstimate]
        The step's estimate before the verdicts exist.

    Raises
    ------
    MissingApiKeyError
        If the API key of the step's provider is not set.
    """

    estimates = _assembly_before_verdicts(breaks=breaks, config=config, facts=facts)
    read_api_key(config.assembly_model.provider)
    return estimates


def _assembly_before_verdicts(
    *, breaks: Sequence[PlannedBreak] | None, config: Config, facts: PdfFacts
) -> list[StepEstimate]:
    """Estimate assembly while some page files or verdicts are still pending.

    Parameters
    ----------
    breaks
        Breaks between current pages, or ``None`` before the survey.
    config
        The run's settings.
    facts
        The facts, for the page count and each page's text-layer characters.

    Returns
    -------
    list[StepEstimate]
        The step's estimate: a possible chain across each break's two pages, the
        outline and the batches of plain versions while ``plain_text`` is on.
        A disagreement can add an arbiter request after independent review.
    """

    estimate = estimate_assembly(
        config=config,
        outline=outline_request_size_before_verdicts(config=config, facts=facts.facts),
        plain=plain_request_sizes_before_verdicts(config=config, facts=facts.facts),
        possible_chains=chain_request_sizes_before_verdicts(
            config=config, facts=facts.facts
        ),
        possible_decisions=_possible_decisions(
            breaks=breaks, config=config, pdf=facts.pdf
        ),
    )
    if config.plain_text:
        estimate = estimate._conditional(
            reasons=[_JOINED_PLAIN], verify=config.verify_assembly
        )
    return [estimate]


def _assembly_estimate(
    *,
    config: Config,
    facts: PdfFacts,
    pending: Sequence[PlannedBreak] | None,
    source: SchemaSource | None,
    survey: PdfSurvey,
) -> list[StepEstimate]:
    """Estimate assembly and the steps after it without running the earlier steps.

    It is for `run_estimate`.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The facts.
    pending
        While pages or judgments are pending, the breaks between current pages.
        An empty sequence means no pair is current. ``None`` means every judgment
        is available for assembly.
    source
        The schema the domain schema would use, or ``None`` when the run does not
        include the step.
    survey
        The saved survey.

    Returns
    -------
    list[StepEstimate]
        The estimate of assembly, then of translation while ``translate_to`` is
        set, then of the domain schema while ``source`` is set, then of projection
        unless ``schema_only`` is on, leaving out each step the run would not reach.
    """

    if pending is not None:
        return (
            []
            if config.pause
            else _document_before_verdicts(
                breaks=pending, config=config, facts=facts, source=source
            )
        )
    count = facts.pdf.page_count
    current = current_pages(
        config=config, extracted=(), output_folder=config.output_folder, survey=survey
    )
    if len(current) != count:
        return []
    # Each break has a current judgment, possibly awaiting independent review.
    plan = plan_assembly(
        config=config,
        pages=[current[index] for index in range(count)],
        quiet=True,
        survey=survey,
    )
    return [
        _planned_estimate(plan, config=config),
        *_after_assembly(plan, config=config, facts=facts, source=source),
    ]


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

    config, facts = run.config, run.facts
    if facts is None:
        raise RuntimeError("assembly needs the facts")
    settings = config.advanced.assembly
    # The outline's request carries the PDF. Decision and chain requests carry page
    # images. Plain-version requests carry text only.
    async with _step_model(
        choice=config.assembly_model,
        pdf=run.pdf,
        run=run,
        step=_ASSEMBLY_STEP,
        step_settings=settings,
    ) as model:
        if run.guard._grant is None:
            steps = [_planned_estimate(plan, config=config)]
            if follows:
                later = _after_assembly(
                    plan,
                    config=run._estimate_config(pause=pause),
                    facts=facts,
                    source=run.schema_source,
                )
                steps += _check_pending(later, follows=follows)
            cost = _estimate_cost(config=config, guard=run.guard, steps=steps)
            await _ask_before_spending(confirm=confirm, estimate=cost, run=run)
        return await assemble_document(
            plan,
            config=config,
            model=AssemblyStepModel(
                choice=config.assembly_model, model=model, settings=settings
            ),
            on_attached=step.record_transport,
            pdf=run.pdf,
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
    settings = config.advanced.projection
    # Projection's requests carry text only.
    async with _step_model(
        choice=config.projection_model,
        pdf=None,
        run=run,
        step=_PROJECTION_STEP,
        step_settings=settings,
    ) as model:
        if run.guard._grant is None:
            estimate = estimate_projection(
                config=config, windows=window_request_sizes(plan)
            )
            cost = _estimate_cost(config=config, guard=run.guard, steps=[estimate])
            await _ask_before_spending(confirm=confirm, estimate=cost, run=run)
        await run.guard._plan(
            jobs=[
                job
                for planned in plan.pending
                for job in _Job(
                    agent="projector", target=planned.request.window.id
                )._pending(answered=planned.saved is not None, verify=plan.verify)
            ],
            step=_PROJECTION_STEP,
        )
        return await make_projection(
            plan,
            config=config,
            model=AssemblyStepModel(
                choice=config.projection_model, model=model, settings=settings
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
    settings = config.advanced.schema
    # Every request of the step carries the PDF.
    async with _step_model(
        choice=config.schema_model,
        pdf=run.pdf,
        run=run,
        step=_SCHEMA_STEP,
        step_settings=settings,
    ) as model:
        if run.guard._grant is None:
            steps = [
                _planned_schema_estimate(plan, config=config, pages=run.pdf.page_count)
            ]
            if projects and run.facts is not None:
                steps += _projection_ahead(
                    plan, config=config, facts=run.facts, source=plan.source
                )
            cost = _estimate_cost(config=config, guard=run.guard, steps=steps)
            await _ask_before_spending(confirm=confirm, estimate=cost, run=run)
        agent = "proposer" if plan.source.schema is None else "mapper"
        await run.guard._plan(
            jobs=_Job(agent=agent)._pending(
                answered=not plan.asks_answer, verify=plan.verify
            ),
            step=_SCHEMA_STEP,
        )
        return await make_schema(
            plan,
            config=config,
            model=AssemblyStepModel(
                choice=config.schema_model, model=model, settings=settings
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
    settings = config.advanced.translation
    # Translation's requests carry text only.
    async with _step_model(
        choice=config.translation_model,
        pdf=None,
        run=run,
        step=_TRANSLATION_STEP,
        step_settings=settings,
    ) as model:
        source = run.schema_source
        if run.guard._grant is None:
            steps = [_planned_translation_estimate(plan, config=config)]
            if _SCHEMA_STEP in follows and run.facts is not None and source is not None:
                # The evidence pack leaves out translations, so the document as
                # assembled sizes the domain schema's request and projection's.
                steps += _schema_ahead(
                    config=config,
                    document=plan.document,
                    facts=run.facts,
                    pause=pause,
                    projects=_PROJECTION_STEP in follows,
                    source=source,
                )
            cost = _estimate_cost(config=config, guard=run.guard, steps=steps)
            await _ask_before_spending(confirm=confirm, estimate=cost, run=run)
        return await translate_document(
            plan,
            config=config,
            model=AssemblyStepModel(
                choice=config.translation_model, model=model, settings=settings
            ),
        )


def _assembly_pages(run: _Run, *, survey: PdfSurvey) -> list[CurrentPage] | None:
    """Read every page's current page file for assembly.

    Assembly needs a verdict for every break from this run's page-break verification,
    which page-break verification gives only when every page has a current page file.
    A PDF of one page has no breaks.

    Parameters
    ----------
    run
        The run, after page-break verification.
    survey
        The survey.

    Returns
    -------
    list[CurrentPage] | None
        Every page's current page file, in page order, or ``None`` when page-break
        verification was skipped or a page has no current page file.
    """

    count = run.pdf.page_count
    if len(run.breaks) != count - 1:
        return None
    current = current_pages(
        config=run.config,
        extracted=run.extracted,
        output_folder=run.config.output_folder,
        survey=survey,
    )
    if len(current) != count:
        return None
    return [current[index] for index in range(count)]


def _breaks_ahead(
    *,
    config: Config,
    facts: PdfFacts,
    survey: PdfSurvey | None,
    to_extract: Collection[int],
) -> tuple[list[StepEstimate], list[PlannedBreak]]:
    """Estimate page-break verification in an earlier step, and check its API key.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The facts.
    survey
        The survey, or ``None`` when the survey is about to run.
    to_extract
        The pages (0-based) page extraction will extract in this run.

    Returns
    -------
    tuple[list[StepEstimate], list[PlannedBreak]]
        The step's estimate, or nothing when the run will not reach the step,
        and the breaks between current pages.

    Raises
    ------
    MissingApiKeyError
        If the models would judge a break and the API key of the step's provider is
        not set.
    """

    estimates, _, planned = _breaks_estimate(
        config=config, facts=facts, survey=survey, to_extract=to_extract
    )
    if any(estimate.breaks for estimate in estimates):
        read_api_key(config.page_breaks_model.provider)
    return estimates, planned


def _breaks_between_saved_pages(
    *, config: Config, pages: dict[int, CurrentPage], survey: PdfSurvey
) -> list[PlannedBreak]:
    """Plan only adjacent pairs that already have both current pages."""

    return [
        planned
        for index in pages
        if index + 1 in pages
        for planned in plan_breaks(
            config=config,
            output_folder=config.output_folder,
            pages=[pages[index], pages[index + 1]],
            quiet=True,
            survey=survey,
        )
    ]


def _breaks_estimate(
    *,
    config: Config,
    facts: PdfFacts,
    survey: PdfSurvey | None,
    to_extract: Collection[int],
) -> tuple[list[StepEstimate], bool, list[PlannedBreak]]:
    """Estimate page-break verification before page extraction runs.

    A break with a page to extract is always judged. A break between two page files
    that are current now is judged unless its verdict file would be reused. A break
    beside a page with no content items gets a verdict file without a request.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The facts, for the page count and each page's text-layer characters.
    survey
        The survey, or ``None`` when it has not run yet.
    to_extract
        The pages (0-based) page extraction will extract.

    Returns
    -------
    tuple[list[StepEstimate], bool, list[PlannedBreak]]
        The step's estimate, or nothing when the run will not reach the step because
        the PDF has one page or a page would have no current page file. Then whether
        assembly needs a new judgment or the run pauses after a review.
        Finally, the breaks between pages that will be reused.
    """

    count = facts.pdf.page_count
    if count == 1:
        return [], False, []
    if survey is None:
        estimates = _breaks_estimate_before_survey(
            config=config, facts=facts, to_extract=to_extract
        )
        return estimates, bool(estimates), []

    extracting = set(to_extract)
    current = current_pages(
        config=config, extracted=(), output_folder=config.output_folder, survey=survey
    )
    if any(index not in current and index not in extracting for index in range(count)):
        return [], False, []
    touched = [index for index in range(count - 1) if {index, index + 1} & extracting]
    unchanged = _breaks_between_saved_pages(
        config=config,
        pages={i: page for i, page in current.items() if i not in extracting},
        survey=survey,
    )
    to_judge = [planned for planned in unchanged if planned.saved is None]
    sizes = break_request_sizes(to_judge) + request_sizes_before_pages(
        config=config, earlier_page_indexes=touched, facts=facts.facts, survey=survey
    )
    new = bool(touched) or any(not one._available_for_assembly for one in to_judge)
    stops = config.pause and bool(to_judge)
    return [estimate_page_breaks(breaks=sizes, config=config)], new or stops, unchanged


def _breaks_estimate_before_survey(
    *, config: Config, facts: PdfFacts, to_extract: Collection[int]
) -> list[StepEstimate]:
    """Estimate page-break verification before the survey runs.

    A new survey has page extraction redo the selected pages, so every break is
    counted when each other page has a page file made from this PDF, which page
    extraction might reuse. With ``overwrite`` set, it reuses none.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The facts, for the PDF's hash, the page count and each page's text-layer
        characters.
    to_extract
        The pages (0-based) page extraction will extract: the selected pages.

    Returns
    -------
    list[StepEstimate]
        The step's estimate, or nothing when a page that is not selected would have
        no page file to reuse.
    """

    extracting = set(to_extract)
    others = [index for index in range(facts.pdf.page_count) if index not in extracting]
    if others and (
        config.overwrite
        or not all(
            _has_page_file(
                output_folder=config.output_folder,
                page_index=index,
                sha256=facts.pdf.sha256,
            )
            for index in others
        )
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
    document: DocumentFile | None, *, output_folder: Path
) -> dict[str, list[ChainWindow]]:
    """Read the windows of each chain the document was joined from in windows.

    Only a chain answer with no review of the whole answer can have been joined in
    windows, so only those answer files are read.

    Parameters
    ----------
    document
        The document, or ``None`` when the run has none.
    output_folder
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
        loaded = load_model(
            model_type=ChainAnswerFile, path=output_folder / answer.file
        )
        if loaded.model is not None and loaded.model.windows:
            found[answer.file] = loaded.model.windows
    return found


def _check_outputs(*, follows: Collection[str], run: _Run) -> None:
    """Check predictable destinations before the first request of a run."""

    folder = run.config.output_folder
    publication._plan_write(folder / FACTS_FILE_NAME)
    publication._plan_write(folder / SURVEY_FILE_NAME)
    if _EXTRACTION_STEP in follows:
        for index in run.selected:
            publication._plan_write(
                page_file_path(output_folder=folder, page_index=index)
            )
    if _BREAKS_STEP in follows and run.config.verify_page_breaks:
        selected = set(run.selected)
        for index in run.selected:
            if index + 1 in selected:
                publication._plan_write(
                    break_file_path(earlier_page_index=index, output_folder=folder)
                )
    if _ASSEMBLY_STEP in follows or _TRANSLATION_STEP in follows:
        publication._plan_write(folder / DOCUMENT_FILE_NAME)
    if _SCHEMA_STEP in follows:
        publication._plan_write(folder / SCHEMA_NOTES_FILE_NAME)
    if _PROJECTION_STEP in follows:
        publication._plan_write(folder / DOMAIN_FILE_NAME)
        publication._plan_write(folder / DOMAIN_COVERAGE_FILE_NAME)


def _check_pending(
    estimates: Sequence[StepEstimate], *, follows: Collection[str]
) -> list[StepEstimate]:
    """Check credentials only for pending requests included in this call."""

    included = [step for step in estimates if step.name in follows]
    for step in included:
        if step.planned_requests:
            read_api_key(parse_model(step.model).provider)
    return included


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


def _current_page_files(run: _Run, *, survey: PdfSurvey) -> list[CurrentPage] | None:
    """Read every page's current page file, for page-break verification.

    A PDF of one page gets an info line, and a page without a current page file the
    ``missing_page_files`` warning, which says that assembly, and the domain schema
    and projection when the run includes them, need them too.

    Parameters
    ----------
    run
        The run, for its settings, the PDF and the pages it extracted.
    survey
        The survey.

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
    current = current_pages(
        config=run.config,
        extracted=run.extracted,
        output_folder=run.config.output_folder,
        survey=survey,
    )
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
        warn(
            f"{needs} need a current page file for every page, and {subject} none. "
            "Run pydelity again without --pages (pages in the config file), or with "
            f"pages that include {them}, to verify the page breaks{then}.",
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
        return f"{type(error).__name__}: {error._diagnostic}"
    if isinstance(error, (KeyboardInterrupt, asyncio.CancelledError)):
        return "Interrupted"
    return "Unexpected error"


def _document_ahead(
    *,
    breaks: Sequence[PlannedBreak] | None,
    config: Config,
    facts: PdfFacts,
    follows: Collection[str],
    source: SchemaSource | None,
) -> list[StepEstimate]:
    """Estimate assembly and the steps after it in an earlier step, and check API keys.

    Parameters
    ----------
    breaks
        Breaks between current pages, or ``None`` before the survey.
    config
        The run's settings.
    facts
        The facts.
    follows
        The later steps that follow in this run without a pause.
    source
        The schema the domain schema uses, or ``None`` when the run does not include
        the step.

    Returns
    -------
    list[StepEstimate]
        The estimate of assembly, then of translation, then of the domain schema,
        then of projection, each when it follows, before the verdicts exist.

    Raises
    ------
    MissingApiKeyError
        If the API key of a following step's provider is not set.
    """

    estimates = []
    if _ASSEMBLY_STEP in follows:
        estimates += _assembly_ahead(breaks=breaks, config=config, facts=facts)
    if _TRANSLATION_STEP in follows:
        estimates += _translation_ahead(config=config, facts=facts)
    if _SCHEMA_STEP in follows and source is not None:
        # The steps that follow come without a pause, so pause plays no part here.
        estimates += _schema_ahead(
            config=config,
            document=None,
            facts=facts,
            pause=False,
            projects=_PROJECTION_STEP in follows,
            source=source,
        )
    return estimates


def _document_before_verdicts(
    *,
    breaks: Sequence[PlannedBreak] | None,
    config: Config,
    facts: PdfFacts,
    source: SchemaSource | None,
) -> list[StepEstimate]:
    """Estimate assembly and the later steps before the page files and verdicts exist.

    It is for `run_estimate`, when the run would not pause before assembly.

    Parameters
    ----------
    breaks
        Breaks between current pages, or ``None`` before the survey.
    config
        The run's settings.
    facts
        The facts, for each page's text-layer characters.
    source
        The schema the domain schema would use, or ``None`` when the run does not
        include the step.

    Returns
    -------
    list[StepEstimate]
        The estimate of assembly, then of translation while ``translate_to`` is set,
        then of the domain schema while ``source`` is set, then of projection
        unless ``schema_only`` is on.
    """

    estimates = (
        _assembly_before_verdicts(breaks=breaks, config=config, facts=facts)
        + _translation_before_document(config=config, facts=facts)
        + _schema_before_document(config=config, facts=facts, source=source)
    )
    if source is not None and not config.schema_only:
        estimates += _projection_after_schema(
            None, config=config, facts=facts, source=source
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
    *, config: Config, guard: SpendGuard | None = None, steps: list[StepEstimate]
) -> CostEstimate:
    """Add up the steps' estimates, counting what the output folder has already spent.

    Parameters
    ----------
    config
        The run's settings.
    guard
        The run's spending guard, absent for a standalone estimate.
    steps
        The estimate of each step the run will perform, in order.

    Returns
    -------
    CostEstimate
        The estimate, also logged with any warnings.
    """

    state, ledger = _inspect_ledger(
        publication.root(config.output_folder) / LEDGER_FILE_NAME
    )

    estimate = estimate_run(
        accounting=state._accounting(ledger),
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
    if guard is None:
        for step in estimate.steps:
            step._work = ()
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
    ``run.pages`` and ``run.extracted`` follow each page written, so they stay right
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

    config, facts, survey = run.config, run.facts, run.survey
    if facts is None or survey is None:
        raise RuntimeError("page extraction needs the facts and the survey")
    step = _Step(
        name=_EXTRACTION_STEP,
        outputs=[f"{PAGES_FOLDER_NAME}/", f"{FIGURES_FOLDER_NAME}/"],
        started_at=datetime.now(UTC),
    )
    run.steps.append(step)
    with running_step(_EXTRACTION_STEP):
        plan = plan_pages(
            config=config,
            output_folder=config.output_folder,
            page_indexes=run.selected,
            survey=survey,
        )
        await _restore_crops(folder=config.output_folder, pages=plan, pdf=run.pdf)
        run.pages = {
            page.page_index: page.saved for page in plan if page.saved is not None
        }
        to_extract = [page for page in plan if page.saved is None]
        other = _unselected_pages(config=config, selected=run.selected, survey=survey)
        run.pages.update(
            {page.page_index: page.saved for page in other if page.saved is not None}
        )
        _admit_pages(folder=config.output_folder, pages=run.pages.values())
        publication.select_outputs(
            expected={
                f"{PAGES_FOLDER_NAME}/{index:04d}.json": (
                    run.pages[index].fingerprint if index in run.pages else None
                )
                for index in range(run.pdf.page_count)
            },
            folder=config.output_folder,
        )
        if (extract_only or len(run.pages) != run.pdf.page_count) and run.pages:
            # Extraction can stop before the normal page-break plan runs.
            current = current_pages(
                config=config,
                extracted=(),
                output_folder=config.output_folder,
                survey=survey,
            )
            _select_breaks(
                folder=config.output_folder,
                planned=_breaks_between_saved_pages(
                    config=config, pages=current, survey=survey
                ),
            )
        counts = PageCounts(
            extracted=0, reused=len(plan) - len(to_extract), selected=len(plan)
        )
        step.pages = counts
        if run.guard._grant is not None:
            await run.guard._revise(
                estimate_extraction(
                    config=config, pages=request_sizes(to_extract, survey=survey)
                ),
                reason="Extraction with the surveyed pages",
            )
        if not to_extract:
            step.end("completed" if any(page.rewrite for page in plan) else "reused")
            return

        def written(page_file: PageFile) -> None:
            """Count a page file once it is written."""

            run.extracted.add(page_file.page_index)
            run.pages[page_file.page_index] = page_file
            counts.extracted += 1

        settings = config.advanced.extraction
        # Page requests carry an image of the page, never the PDF.
        async with _step_model(
            choice=config.extraction_model,
            pdf=None,
            run=run,
            step=_EXTRACTION_STEP,
            step_settings=settings,
        ) as model:
            if run.guard._grant is None:
                steps = [
                    estimate_extraction(
                        config=config, pages=request_sizes(to_extract, survey=survey)
                    )
                ]
                if _BREAKS_STEP in follows:
                    breaks, planned = _breaks_ahead(
                        config=config,
                        facts=facts,
                        survey=survey,
                        to_extract={page.page_index for page in to_extract},
                    )
                    steps += breaks
                    # A PDF of one page has no breaks and goes on to assembly.
                    if breaks or facts.pdf.page_count == 1:
                        steps += _document_ahead(
                            breaks=planned,
                            config=config,
                            facts=facts,
                            follows=follows,
                            source=run.schema_source,
                        )
                cost = _estimate_cost(config=config, guard=run.guard, steps=steps)
                await _ask_before_spending(confirm=confirm, estimate=cost, run=run)
            await run.guard._plan(
                jobs=[
                    job
                    for page in to_extract
                    for job in _Job(
                        agent="extractor", page_index=page.page_index
                    )._pending(
                        answered=page.producer is not None,
                        verify=config.verify_extraction,
                    )
                ],
                step=_EXTRACTION_STEP,
            )
            await extract_pages(
                model=StepModel(
                    choice=config.extraction_model,
                    model=model,
                    settings=settings,
                    verify=config.verify_extraction,
                ),
                on_written=written,
                output_folder=config.output_folder,
                pages=plan,
                pdf_path=run.pdf.path,
            )
    step.end("completed")


def _file_sha256(path: Path) -> str:
    """Return the SHA-256 of a file's bytes, as output files record it.

    Parameters
    ----------
    path
        The file.

    Returns
    -------
    str
        ``sha256:`` and the hex digest.
    """

    return f"sha256:{hashlib.sha256(publication.read(path)).hexdigest()}"


async def _finish(
    run: _Run, *, error: BaseException | None, status: RunStatus
) -> RunRecord:
    """Write the run's final ``run.json`` and the report, and log the summary.

    A step still running when the run ends is recorded as ``failed`` when the run
    failed, and as ``stopped`` otherwise.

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
    try:
        publication._check_schema()
        record = _record(run, error=error, status=status)
        write_model_atomic(model=record, path=run.config.output_folder / RUN_FILE_NAME)
        publication._check_schema()
        report = await _write_report(record, run=run)
        publication._check_schema()
    except publication._SchemaChanged:
        if error is None:
            raise
        # Preserve cancellation, budget stops and the original failure.
        return _finish_without_schema(run, error=error, status=status)
    _log_summary(record, report=report, run=run)
    return record


def _finish_without_schema(
    run: _Run, *, error: BaseException, status: RunStatus
) -> RunRecord:
    """Record the spend and unaffected work without presenting stale outputs."""

    publication.invalidate(
        SCHEMA_NOTES_FILE_NAME, DOMAIN_FILE_NAME, DOMAIN_COVERAGE_FILE_NAME
    )
    run.schema_notes = None
    run.domain = None
    run.domain_coverage = None
    for step in run.steps:
        if step.name in (_SCHEMA_STEP, _PROJECTION_STEP) and step.status != "skipped":
            step.outputs.clear()
            step.end("failed" if status == "failed" else "stopped", error=error)
    record = _record(run, error=error, status=status)
    write_model_atomic(model=record, path=run.config.output_folder / RUN_FILE_NAME)
    _log_summary(record, report=None, run=run)
    return record


@contextmanager
def _guard_schema(run: _Run, *, record: bool) -> Generator[None]:
    """Check again after constructing the result, including on standalone calls."""

    try:
        yield
        publication._check_schema()
    except publication._SchemaChanged as conflict:
        error = ConfigError(str(conflict))._for_display()
        if record:
            _finish_without_schema(run, error=error, status="failed")
        else:
            publication.invalidate(
                SCHEMA_NOTES_FILE_NAME, DOMAIN_FILE_NAME, DOMAIN_COVERAGE_FILE_NAME
            )
        raise error from None


def _has_page_file(*, output_folder: Path, page_index: int, sha256: str) -> bool:
    """Tell whether a page has a valid page file made from the PDF.

    Parameters
    ----------
    output_folder
        The output folder.
    page_index
        The page (0-based).
    sha256
        The PDF's SHA-256 hex digest.

    Returns
    -------
    bool
        Whether the page's page file validates and was made from that PDF.
    """

    page_file = load_model(
        model_type=PageFile,
        path=page_file_path(output_folder=output_folder, page_index=page_index),
    ).model
    return page_file is not None and page_file.inputs.pdf_sha256 == sha256


def _inspect_ledger(path: Path) -> tuple[accounting._State, Ledger]:
    """Check prior attempts without modifying the inspected output folder."""

    state, ledger = accounting._reconcile(
        ledger_path=path, record=_previous_record(), repair=False
    )
    if ledger.damage is not None:
        warn(ledger.damage, code="damaged_output", details={"file": LEDGER_FILE_NAME})
    return state, ledger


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

    config, facts = run.config, run.facts
    if facts is None:
        raise RuntimeError("page-break verification needs the facts")

    def written(break_file: BreakFile) -> None:
        """Count a verdict file once it is written."""

        run.breaks[break_file.earlier_page_index] = break_file
        counts.judged += 1

    settings = config.advanced.page_breaks
    # Page-break requests carry images of two pages, never the PDF.
    async with _step_model(
        choice=config.page_breaks_model,
        pdf=None,
        run=run,
        step=_BREAKS_STEP,
        step_settings=settings,
    ) as model:
        to_judge = [one for one in planned if one.saved is None]
        sizes = [] if run.guard._grant is not None else break_request_sizes(to_judge)
        if sizes:
            steps = [estimate_page_breaks(breaks=sizes, config=config)]
            if (
                follows
                and run.survey is not None
                and all(one._available_for_assembly for one in to_judge)
            ):
                # A nonempty list of following steps means this call continues
                # past the judgment, even with the default full-run pause.
                later = _assembly_estimate(
                    config=run._estimate_config(pause=False),
                    facts=facts,
                    pending=None,
                    source=run.schema_source,
                    survey=run.survey,
                )
                steps += _check_pending(later, follows=follows)
            else:
                steps += _document_ahead(
                    breaks=planned,
                    config=config,
                    facts=facts,
                    follows=follows,
                    source=run.schema_source,
                )
            cost = _estimate_cost(config=config, guard=run.guard, steps=steps)
            await _ask_before_spending(confirm=confirm, estimate=cost, run=run)
        jobs = [
            job
            for planned_break in to_judge
            if not _pages_without_content(planned_break)
            for job in _Job(
                agent="judge", page_index=planned_break.earlier_page_index
            )._pending(
                answered=planned_break.unverified is not None,
                verify=config.verify_page_breaks,
            )
        ]
        if jobs:
            await run.guard._plan(jobs=jobs, step=_BREAKS_STEP)
        await verify_breaks(
            breaks=planned,
            model=BreakStepModel(
                choice=config.page_breaks_model,
                model=model,
                settings=settings,
                verify=config.verify_page_breaks,
            ),
            on_written=written,
            output_folder=config.output_folder,
            pdf_path=run.pdf.path,
        )


def _load_breaks(
    folder: Path, *, pages: Sequence[PageFile], survey: PdfSurvey | None
) -> list[BreakFile]:
    """Read verdicts that match both the current pages and the survey's hints.

    Parameters
    ----------
    folder
        The output folder.
    pages
        The page files `load_run` returns.
    survey
        The survey that supplied the continuation notes and start markers.

    Returns
    -------
    list[BreakFile]
        The verdicts for matching PDF and page hashes and survey hints, in
        break order. A new survey can change the hints without changing a page.

    Raises
    ------
    OutputError
        If a verdict file is not valid JSON, does not match its schema or has another
        major schema version.
    """

    if survey is None or not pages:
        return []
    hashes = {
        page.page_index: _file_sha256(
            page_file_path(output_folder=folder, page_index=page.page_index)
        )
        for page in pages
    }
    breaks = []
    for path in (folder / BREAKS_FOLDER_NAME).glob("*-*.json"):
        earlier, _, later = path.stem.partition("-")
        if not (earlier.isdigit() and later.isdigit()):
            continue
        break_file = _load_part(
            model_type=BreakFile, path=path, version=BREAK_SCHEMA_VERSION
        )
        if break_file is None:
            continue
        inputs = break_file.inputs
        if (
            inputs.pdf_sha256 == survey.inputs.pdf_sha256
            and inputs.context.continuation_notes == survey.profile.continuation_notes
            and inputs.context.start_markers == survey.profile.start_markers
            and hashes.get(inputs.earlier.page_index) == inputs.earlier.page_file_sha256
            and hashes.get(inputs.later.page_index) == inputs.later.page_file_sha256
        ):
            breaks.append(break_file)
    return sorted(breaks, key=lambda break_file: break_file.earlier_page_index)


def _load_document(
    folder: Path,
    *,
    breaks: Sequence[BreakFile],
    pages: Sequence[PageFile],
    sha256: str | None,
) -> DocumentFile | None:
    """Read ``document.json`` for `load_run`, if it was made from the files it returns.

    Parameters
    ----------
    folder
        The output folder.
    breaks
        The verdict files `load_run` returns.
    pages
        The page files `load_run` returns.
    sha256
        The SHA-256 of the PDF in ``pdf_facts.json``, or ``None`` when the folder has
        no facts, so which PDF it holds is unknown.

    Returns
    -------
    DocumentFile | None
        The document, when it was made from that PDF and its inputs name every page
        file and verdict file of ``pages`` and ``breaks`` with the SHA-256 of their
        bytes; otherwise ``None``.

    Raises
    ------
    OutputError
        If ``document.json`` is not valid JSON, does not match its schema or has
        another major schema version.
    """

    if sha256 is None:
        return None
    document = _load_part(
        model_type=DocumentFile,
        path=folder / DOCUMENT_FILE_NAME,
        version=DOCUMENT_SCHEMA_VERSION,
    )
    if document is None or document.pdf_sha256 != sha256:
        return None
    paths = [
        page_file_path(output_folder=folder, page_index=page.page_index)
        for page in pages
    ] + [
        break_file_path(
            earlier_page_index=break_file.earlier_page_index, output_folder=folder
        )
        for break_file in breaks
    ]
    files = {path.relative_to(folder).as_posix(): _file_sha256(path) for path in paths}
    return document if files == document.assembly.inputs.files else None


def _load_domain(
    folder: Path, *, document: DocumentFile | None, notes: SchemaNotesFile | None
) -> tuple[DomainFile | None, DomainCoverageFile | None]:
    """Read ``domain.json`` and its coverage report for `load_run`, when current.

    Parameters
    ----------
    folder
        The output folder.
    document
        The document `load_run` returns, or ``None``.
    notes
        The notes `load_run` returns, or ``None``.

    Returns
    -------
    tuple[DomainFile | None, DomainCoverageFile | None]
        The filled domain and the coverage report, or two ``None`` unless
        ``domain.json`` was made from ``document.json`` as written and from the
        notes, the windows still contain the mapped furniture and the report
        describes it.

    Raises
    ------
    OutputError
        If ``domain.json`` or ``domain_coverage.json`` is not valid JSON, does not
        match its schema, or has another major schema version. Also raised when
        the saved coverage needs to be rebuilt from the window answers.
    """

    if document is None or notes is None:
        return None, None
    domain = _load_part(
        model_type=DomainFile,
        path=folder / DOMAIN_FILE_NAME,
        version=DOMAIN_SCHEMA_VERSION,
    )
    if (
        domain is None
        or domain.inputs.notes_fingerprint != notes.fingerprint
        or domain.inputs.document_sha256 != _file_sha256(folder / DOCUMENT_FILE_NAME)
    ):
        return None, None
    coverage = _load_part(
        model_type=DomainCoverageFile,
        path=folder / DOMAIN_COVERAGE_FILE_NAME,
        version=DOMAIN_COVERAGE_SCHEMA_VERSION,
    )
    if coverage is None or coverage.domain_fingerprint != domain.fingerprint:
        return None, None
    if not coverage_is_current(
        document=document, domain=domain, folder=folder, notes=notes
    ):
        return None, None
    return domain, coverage


def _load_pages(folder: Path, *, sha256: str | None) -> list[PageFile]:
    """Read the page files of the folder's PDF for `load_run`.

    A page file made from another PDF is left out before its figure images are
    checked.

    Parameters
    ----------
    folder
        The output folder.
    sha256
        The SHA-256 of the PDF in ``pdf_facts.json``, or ``None`` when the folder has
        no facts, so which PDF it holds is unknown.

    Returns
    -------
    list[PageFile]
        The page files in ``pages/`` made from that PDF, in page order; empty when
        there are none or ``sha256`` is ``None``.

    Raises
    ------
    OutputError
        If a page file is not valid JSON, does not match its schema or has another
        major schema version, or a page file of that PDF names a figure image that
        is missing.
    """

    if sha256 is None:
        return []
    indexes = sorted(
        int(path.stem)
        for path in (folder / PAGES_FOLDER_NAME).glob("*.json")
        if path.stem.isdigit()
    )
    pages = []
    for index in indexes:
        path = page_file_path(output_folder=folder, page_index=index)
        page = _load_part(model_type=PageFile, path=path, version=PAGE_SCHEMA_VERSION)
        if page is None or page.inputs.pdf_sha256 != sha256:
            continue
        publication.check_identity(
            digest=page.inputs.pdf_sha256, recovered=page.inputs.recover_obscured
        )
        if _pending_crops(folder=folder, page=page):
            raise OutputError(
                f"Cannot verify a figure image for {PAGES_FOLDER_NAME}/{path.name}."
            )._for_display()
        pages.append(page)
    return pages


def _load_part[ModelT: BaseModel](
    *, model_type: type[ModelT], path: Path, version: str
) -> ModelT | None:
    """Read one output file for `load_run`, raising instead of reporting damage.

    Parameters
    ----------
    model_type
        The model the file must validate against. It has a ``schema_version``.
    path
        The file.
    version
        The schema version this pydelity writes; the file's major version must match.

    Returns
    -------
    ModelT | None
        The file's contents, or ``None`` when it does not exist.

    Raises
    ------
    OutputError
        If the file is not valid JSON, does not match its schema, or has another
        major schema version.
    """

    loaded = load_model(model_type=model_type, path=path)
    if loaded.damage is not None:
        raise OutputError(f"{loaded.damage}; it cannot be read back")
    found = getattr(loaded.model, "schema_version", None)
    major = version.split(".", maxsplit=1)[0]
    if found is not None and found.split(".", maxsplit=1)[0] != major:
        raise OutputError(
            f"{path.name} has schema version {found}, but this pydelity reads only "
            f"version {major}.x"
        )
    return loaded.model


def _load_result(folder: Path) -> RunResult:
    """Read the selected outputs after checking the directory binding."""

    record = _load_part(
        model_type=RunRecord, path=folder / RUN_FILE_NAME, version=RUN_SCHEMA_VERSION
    )
    facts = _load_part(
        model_type=PdfFacts,
        path=folder / FACTS_FILE_NAME,
        version=FACTS_SCHEMA_VERSION,
    )
    survey = _load_part(
        model_type=PdfSurvey,
        path=folder / SURVEY_FILE_NAME,
        version=SURVEY_SCHEMA_VERSION,
    )
    if record is not None:
        publication.check_identity(
            digest=record.pdf.sha256,
            recovered=record.settings.get("recover_obscured", "missing"),
        )
    if facts is not None:
        publication.check_identity(digest=facts.pdf.sha256)
        if facts.fingerprint != facts_fingerprint(facts.pdf.sha256) or not _same_pages(
            facts=facts.facts, page_count=facts.pdf.page_count
        ):
            raise OutputError("Measure the PDF again to refresh the visible hints.")
    if survey is not None:
        publication.check_identity(digest=survey.inputs.pdf_sha256)
        if not _same_survey_source(facts=facts, survey=survey):
            raise OutputError("Survey the PDF again to refresh its page measurements.")
    ledger_path = publication.root(folder) / LEDGER_FILE_NAME
    state, ledger = _inspect_ledger(ledger_path)
    history = state._accounting(ledger)
    if (
        record is None
        and facts is None
        and survey is None
        and not ledger_path.exists()
        and not history._incomplete()
    ):
        raise OutputError(
            f"{folder} holds none of {RUN_FILE_NAME}, {FACTS_FILE_NAME}, "
            f"{SURVEY_FILE_NAME} and {LEDGER_FILE_NAME}"
        )
    _warn_accounting(history)
    if record is not None:
        _reconcile(record, history=history, state=state)
    sha256 = None if facts is None else facts.pdf.sha256
    pages = _load_pages(folder, sha256=sha256) if survey is not None else []
    breaks = _load_breaks(folder=folder, pages=pages, survey=survey)
    document = _load_document(folder, breaks=breaks, pages=pages, sha256=sha256)
    notes = _load_schema_notes(folder, document=document)
    domain, coverage = _load_domain(folder, document=document, notes=notes)
    if (
        domain is None
        and record is not None
        and any(DOMAIN_FILE_NAME in step.outputs for step in record.steps)
    ):
        record = None
    return RunResult(
        accounting=history,
        breaks=breaks,
        document=document,
        domain=domain,
        domain_coverage=coverage,
        facts=facts,
        ledger=ledger.entries,
        output_dir=folder,
        pages=pages,
        record=record,
        schema_notes=notes,
        survey=survey,
    )


def _load_schema_notes(
    folder: Path, *, document: DocumentFile | None
) -> SchemaNotesFile | None:
    """Read ``schema_notes.json`` for `load_run`, when it was made from the document.

    Parameters
    ----------
    folder
        The output folder.
    document
        The document `load_run` returns, or ``None``.

    Returns
    -------
    SchemaNotesFile | None
        The notes, or ``None`` when there is no document or no notes, or the notes
        were made from another evidence pack.

    Raises
    ------
    OutputError
        If ``schema_notes.json`` is not valid JSON, does not match its schema, or
        has another major schema version.
    """

    if document is None:
        return None
    notes = _load_part(
        model_type=SchemaNotesFile,
        path=folder / SCHEMA_NOTES_FILE_NAME,
        version=SCHEMA_NOTES_SCHEMA_VERSION,
    )
    if notes is None or notes.inputs.evidence_sha256 != evidence_pack(document).sha256:
        return None
    return notes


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
            "can grow for the reasons shown, including when provisional reuse changes."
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
        spent=_format_accounting(estimate.accounting, folder=True),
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
    summary.info(
        "Paused after {wrote}. Check {check}, then run pydelity again "
        "to {then}, or pass --no-pause (pause=False in Python) to run every step at "
        "once.",
        check=check if report is None else f"{check} and {report.name}",
        then=then,
        wrote=wrote,
    )
    # With overwrite set the survey always runs, so a run that pauses pauses here.
    if overwrite:
        summary.info(
            "Leave --overwrite off next time, or the survey runs again; "
            "--overwrite --no-pause redoes every step in one run."
        )


def _log_review(issues: Sequence[ReviewIssue]) -> None:
    """Log the review issues by check, and the first of them.

    The lines are marked with `SUMMARY_LOG_KEY`.

    Parameters
    ----------
    issues
        The run's review issues, in order.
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
    if publication.authorized():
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
        f"{step.name} {_format_accounting(current.by_step[step.name])}"
        for step in record.steps
        if current and step.name in current.by_step
    )
    issues = len(record.review)
    summary.info(
        "Run {status}: {steps}; cost {run_usd} this run{by_step}, "
        "{folder} in the output folder; {issues} review issue{plural}",
        by_step=f" ({by_step})" if by_step else "",
        folder=_format_accounting(history, folder=True),
        issues=issues,
        plural="" if issues == 1 else "s",
        run_usd=_format_accounting(current),
        status=record.status,
        steps=steps,
    )
    _log_review(record.review)
    if record.status == "stopped":
        summary.info(
            "Run pydelity again to continue. The saved files are reused, and the "
            "spend so far still counts toward max_cost."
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
        folder=run.config.output_folder,
    )


def _new_run(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    pdf: PdfInfo,
    selected: list[int],
) -> _Run:
    """Suspend unchecked results and start a run with its ``max_cost`` guard.

    Parameters
    ----------
    config
        The run's settings.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    pdf
        The opened PDF.
    selected
        The selected pages' indexes.

    Returns
    -------
    _Run
        The run, with nothing done yet. Its ID is the UTC time and a random suffix,
        such as ``20261118T141500Z-9f86d081``.
    """

    # Standalone calls also prepare the survey and can stop before selection.
    publication.suspend_pages(config.output_folder, include_survey=True)
    return _Run(
        config=config,
        guard=SpendGuard(
            decide=decide_over_max_cost,
            ledger_path=publication.root(config.output_folder) / LEDGER_FILE_NAME,
            max_cost=config.max_cost,
        ),
        pdf=pdf,
        run_id=f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}-{secrets.token_hex(4)}",
        selected=selected,
        started_at=datetime.now(UTC),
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


async def _open(config: Config, *, read_only: bool = False) -> PdfInfo:
    """Open the PDF off the event loop and log its size, pages and SHA-256.

    Parameters
    ----------
    config
        The run's settings, for the PDF's path.
    read_only
        Inspect the accounting files without completing interrupted writes.

    Returns
    -------
    PdfInfo
        The opened PDF.

    Raises
    ------
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    """

    source = await publication._acquire(
        config_path=config._config_path, path=config.pdf, schema=config.schema
    )
    async with PdfWorker(config.pdf) as worker:
        pdf = await worker.call(source._identity)
    del source
    config.output_dir = await asyncio.to_thread(
        publication.bind,
        digest=pdf.sha256,
        grant=config.recover_obscured,
        overwrite=config.overwrite,
        root=config.output_folder,
        schema=config.schema,
    )
    # Validate the ledger before any folder preparation, cleanup or spend.
    ledger_path = publication.root(config.output_folder) / LEDGER_FILE_NAME
    canceled = await accounting._wait(
        asyncio.to_thread(_prepare_ledger, path=ledger_path, repair=not read_only)
    )
    if canceled is not None:
        raise canceled
    logger.bind(**{SUMMARY_LOG_KEY: True}).info(publication.notice())
    logger.info(
        "Opened {name}: {pages}, {size:,} bytes, SHA-256 {sha256}",
        name=pdf.name,
        pages=f"{pdf.page_count} page" + ("" if pdf.page_count == 1 else "s"),
        sha256=pdf.sha256,
        size=pdf.bytes,
    )
    return pdf


async def _open_run(
    *,
    config: Config,
    decide_over_max_cost: OverMaxCostDecision,
    with_schema: bool = False,
) -> _Run:
    """Open the PDF, prepare the output folder and start a run that writes no record.

    Parameters
    ----------
    config
        The run's settings, already checked.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    with_schema
        Settle the schema source before preparing any outputs.

    Returns
    -------
    _Run
        The run, with the selected pages and nothing done yet.

    Raises
    ------
    ConfigError
        If the page selection or schema source cannot be used.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    """

    pdf = await _open(config)
    selected = _selected_pages(config=config, pdf=pdf)
    source = _schema_selection(config) if with_schema else None
    _prepare_folder(config.output_folder)
    _warn_other_pdf(folder=config.output_folder, sha256=pdf.sha256)
    run = _new_run(
        config=config,
        decide_over_max_cost=decide_over_max_cost,
        pdf=pdf,
        selected=selected,
    )
    run.schema_source = source
    return run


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
        pages = _current_page_files(run, survey=survey)
        if pages is None or pause:
            step.end("skipped")
            return "completed" if pages is None else "paused"

        run.break_pages = {page.page_index: page.page_file for page in pages}
        step.outputs.append(f"{BREAKS_FOLDER_NAME}/")
        planned = plan_breaks(
            config=config,
            output_folder=config.output_folder,
            pages=pages,
            survey=survey,
        )
        _select_breaks(folder=config.output_folder, planned=planned)
        if run.guard._grant is not None:
            pending = [one for one in planned if one.saved is None]
            await run.guard._revise(
                estimate_page_breaks(
                    breaks=break_request_sizes(pending), config=config
                ),
                reason="Break judgments with the extracted pages",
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


def _planned_estimate(plan: AssemblyPlan, *, config: Config) -> StepEstimate:
    """Estimate assembly from its plan: the requests it expects to make.

    Parameters
    ----------
    plan
        Assembly's plan.
    config
        The run's settings.

    Returns
    -------
    StepEstimate
        The step's estimate.
    """

    # Joins take their roles from the page items. Without a heading on any
    # page a chain cannot add an outliner request or a PDF fallback.
    chains = plan.chains_to_send
    estimate = estimate_assembly(
        chains=chain_request_sizes(plan),
        config=config,
        decisions=decision_request_sizes(plan),
        outline=outline_request_size(plan),
        outline_may_change=bool(chains or plan.decisions_to_send)
        and any(
            item.role == ItemRole.HEADING for page in plan.pages for item in page.items
        ),
        plain=plain_request_sizes(plan),
    )
    if any(chain.saved and chain.saved.windows for chain in chains):
        return estimate._conditional(
            reasons=[
                _CHAIN_WINDOWS,
                "A correction to one chain window can require a new answer "
                "for the next window.",
            ],
            verify=plan.verify,
        )
    return estimate


def _planned_schema_estimate(
    plan: SchemaPlan, *, config: Config, pages: int
) -> StepEstimate:
    """Estimate the domain schema from its plan: the request it expects to make.

    Parameters
    ----------
    plan
        The domain schema's plan.
    config
        The run's settings.
    pages
        The PDF's page count, which the request carries.

    Returns
    -------
    StepEstimate
        The step's estimate: a proposal or mapping with no saved answer, its review
        while the verifier is on, or nothing.
    """

    schema = plan.source.schema
    kind = "proposal" if schema is None else "mapping"
    if not plan.asks_model:
        return estimate_schema(config=config, kind=kind, size=None)
    instructions = config.advanced.schema.instructions
    if schema is None:
        prompts = proposal_request(plan.pack, instructions=instructions)
        answer_format = ProposalAnswer.model_json_schema()
    else:
        prompts = mapping_request(plan.pack, instructions=instructions, schema=schema)
        answer_format = MappingAnswer.model_json_schema()
    size = AssemblyRequestSize(
        answered=not plan.asks_answer,
        chars=len(prompts.system_message)
        + len(prompts.user_message)
        + len(json.dumps(answer_format)),
        images=0,
        pdf_pages=pages,
        review_chars=review_chars(plan.saved),
    )
    return estimate_schema(config=config, kind=kind, size=size)


def _planned_translation_estimate(
    plan: TranslationPlan, *, config: Config
) -> StepEstimate:
    """Estimate translation from its plan: the requests it expects to make.

    Parameters
    ----------
    plan
        Translation's plan.
    config
        The run's settings.

    Returns
    -------
    StepEstimate
        The step's estimate.
    """

    return estimate_translation(
        config=config,
        plain=translation_plain_request_sizes(plan, config=config),
        translations=translation_request_sizes(plan),
    )


def _prepare_folder(folder: Path) -> None:
    """Create the output folder and remove files left by interrupted writes.

    Check recorded writes in the output and report folders. A separate
    shared root permits cleanup of interrupted upload cache writes only.

    Parameters
    ----------
    folder
        The output folder.
    """

    publication._check_destination(folder)
    folder.mkdir(exist_ok=True, parents=True)
    report = folder / REPORT_FOLDER_NAME
    places = [folder, report, report / "pages"]
    if publication.authorized():
        places.append(publication.root(folder))
    for place in places:
        for leftover in remove_stale_temp_files(place):
            logger.debug("Removed {path}, left by an interrupted write", path=leftover)


def _prepare_ledger(*, path: Path, repair: bool) -> None:
    """Keep the validated prefix for failure reporting if the file changes."""

    state, ledger = accounting._reconcile(
        ledger_path=path, record=_previous_record(), repair=repair
    )
    publication._remember_ledger(entries=ledger.entries, path=path)
    _warn_accounting(state._accounting(ledger))


def _previous_record() -> RunRecord | None:
    """Validate the saved run against its own PDF and permission before reuse."""

    saved = publication._previous_run()
    if saved is None:
        return None
    data, digest = saved
    try:
        record = RunRecord.model_validate_json(data)
    except ValidationError:
        raise OutputError(
            "Cannot validate prior spend in run.json."
        )._for_display() from None
    if (
        record.pdf.sha256 != digest
        or record.settings.get("recover_obscured") is not publication.authorized()
        or record.schema_version.split(".", 1)[0] != RUN_SCHEMA_VERSION.split(".", 1)[0]
    ):
        raise OutputError("Cannot verify prior spend in run.json.")._for_display()
    return record


async def _projection(run: _Run, *, confirm: SpendConfirmation | None) -> None:
    """Run projection: reuse ``domain.json``, or fill the domain schema and write it.

    The step is skipped when the run has no current ``document.json``, which an
    earlier step's warning explains, or no notes made from its evidence pack. It is
    added to ``run.steps`` when it starts and ended when its outputs are reused or
    written; a step that raises is ended by the caller.

    Parameters
    ----------
    run
        The run, which the step updates, after the domain schema.
    confirm
        Called with the cost estimate, when no earlier step of the run made one and
        a request is to be sent; returns whether to continue. ``None`` continues
        without asking.
    """

    config, document, notes = run.config, run.document, run.schema_notes
    step = _Step(name=_PROJECTION_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_PROJECTION_STEP):
        if (
            document is None
            or notes is None
            or notes.inputs.evidence_sha256 != evidence_pack(document).sha256
        ):
            step.end("skipped")
            return
        publication._check_schema()
        plan = plan_projection(document, config=config, notes=notes)
        if run.guard._grant is not None:
            await run.guard._revise(
                estimate_projection(config=config, windows=window_request_sizes(plan)),
                reason="Projection after schema mapping and window placement",
            )
        if plan.domain is not None:
            publication.select_outputs(
                expected={
                    DOMAIN_FILE_NAME: plan.domain.fingerprint,
                    DOMAIN_COVERAGE_FILE_NAME: plan.domain.fingerprint,
                },
                folder=config.output_folder,
            )
        else:
            publication.invalidate(DOMAIN_FILE_NAME, DOMAIN_COVERAGE_FILE_NAME)
        if plan.asks_model:
            result = await _ask_projection_model(plan, confirm=confirm, run=run)
            run.windows_asked = sum(planned.saved is None for planned in plan.pending)
            run.windows_reviewed = len(plan.pending) if plan.verify else 0
        else:
            result = await make_projection(plan, config=config, model=None)
        run.domain, run.domain_coverage = result.domain, result.coverage
        if result.domain.answers:
            step.outputs.append(f"{PROJECTION_FOLDER_NAME}/")
        step.outputs += [DOMAIN_FILE_NAME, DOMAIN_COVERAGE_FILE_NAME]
    step.end("reused" if plan.reused else "completed")


def _projection_after_schema(
    plan: SchemaPlan | None,
    *,
    config: Config,
    facts: PdfFacts,
    source: SchemaSource,
) -> list[StepEstimate]:
    """Estimate projection after the domain schema.

    Parameters
    ----------
    plan
        The domain schema's plan, or ``None`` before ``document.json`` exists.
    config
        The run's settings.
    facts
        The facts, for each page's text-layer characters.
    source
        The schema the domain schema uses.

    Returns
    -------
    list[StepEstimate]
        Projection's estimate: from its plan when the domain schema would use its
        notes as they are, otherwise from the document's reading flow, or from the
        text layer before ``document.json`` exists.
    """

    notes = None if plan is None else plan.estimate_notes
    if plan is not None and notes is not None:
        planned = plan_projection(plan.document, config=config, notes=notes, quiet=True)
        sizes = window_request_sizes(planned)
    else:
        sizes = window_request_sizes_before_notes(
            config=config,
            document=None if plan is None else plan.document,
            facts=facts.facts,
            schema=source.schema,
        )
    return [estimate_projection(config=config, windows=sizes)]


def _projection_ahead(
    plan: SchemaPlan | None,
    *,
    config: Config,
    facts: PdfFacts,
    source: SchemaSource,
) -> list[StepEstimate]:
    """Estimate projection in an earlier step, and check its API key.

    Parameters
    ----------
    plan
        The domain schema's plan, or ``None`` before ``document.json`` exists.
    config
        The run's settings.
    facts
        The facts.
    source
        The schema the domain schema uses.

    Returns
    -------
    list[StepEstimate]
        Projection's estimate, as `_projection_after_schema` makes it. The API key
        is checked only when a request is expected.

    Raises
    ------
    MissingApiKeyError
        If the API key of projection's provider is not set and a request is
        expected.
    """

    estimates = _projection_after_schema(
        plan, config=config, facts=facts, source=source
    )
    if any(estimate.planned_requests for estimate in estimates):
        read_api_key(config.projection_model.provider)
    return estimates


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


def _prompt_chars(*, config: Config, facts: PdfFacts) -> tuple[int, int]:
    """Measure the survey's prompt and its verifier's, for the cost estimate.

    The survey's prompt is logged in detail.

    Parameters
    ----------
    config
        The run's settings, for the user's instructions and languages.
    facts
        The facts, whose summary goes into the prompts.

    Returns
    -------
    tuple[int, int]
        Each prompt's length in characters: its messages and its answer's JSON
        schema, without the PDF. The verifier's leaves out the answer it reviews,
        which the estimate counts as the survey's answer.
    """

    prompts = survey_pdf(
        facts_summary=facts.summary,
        instructions=config.advanced.survey.instructions,
        languages=config.languages,
        page_count=facts.pdf.page_count,
        repeated_lines=facts.facts.repeated_lines,
    )
    logger.debug(
        "Survey prompt version {version}, {characters} characters",
        characters=len(prompts.system_message) + len(prompts.user_message),
        version=PROMPT_VERSION,
    )
    return _prompt_lengths(prompts, config=config)


def _publish_assembly(
    document: DocumentFile, *, config: Config, reused: bool
) -> DocumentFile:
    """Check held translations before a pause or standalone assembly can show them."""

    checked = current_translations(document, config=config)
    if reused and checked == document:
        _select_document(config=config, document=document)
        return document
    publication.retain_plain(
        retained_plain_hashes(checked, config=config, previous=document)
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
    write_model_atomic(model=checked, path=config.output_folder / DOCUMENT_FILE_NAME)
    logger.info("Assembly: wrote {name}", name=DOCUMENT_FILE_NAME)
    return checked


def _reconcile(
    record: RunRecord, *, history: Accounting, state: accounting._State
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
    history = run.guard._journal._inspect(failed=error is not None)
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
        settings=run.config.model_dump(mode="json")
        | {"recover_obscured": publication.authorized()},
        started_at=run.started_at,
        status=status,
        steps=steps,
        warnings=_record_warnings(
            history, previous=warnings, state=run.guard._journal._last
        ),
    )


def _record_warnings(
    history: Accounting, *, previous: list[WarningItem], state: accounting._State
) -> list[WarningItem]:
    """Refresh folder warnings and preserve specific model and limit decisions."""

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
            chain_windows=_chain_windows(
                run.document, output_folder=run.config.output_folder
            ),
            document=run.document,
            domain=run.domain,
            domain_coverage=run.domain_coverage,
            facts=run.facts,
            manifest=manifest,
            output_folder=run.config.output_folder,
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
        The survey's issues, then the issues of each selected page that has a page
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

    config, document, source = run.config, run.document, run.schema_source
    if source is None:
        raise RuntimeError("the domain schema needs its source")
    step = _Step(name=_SCHEMA_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_SCHEMA_STEP):
        if document is None:
            step.end("skipped")
            return
        plan = plan_schema(document, config=config, source=source)
        if run.guard._grant is not None:
            await run.guard._revise(
                _planned_schema_estimate(plan, config=config, pages=run.pdf.page_count),
                reason="Domain schema with the assembled document",
            )
        _select_notes(config=config, plan=plan)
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


def _schema_ahead(  # noqa: PLR0913 - the document and the steps that follow
    *,
    config: Config,
    document: DocumentFile | None,
    facts: PdfFacts,
    pause: bool,
    projects: bool,
    source: SchemaSource,
) -> list[StepEstimate]:
    """Estimate the domain schema and projection in an earlier step, and check keys.

    Parameters
    ----------
    config
        The run's settings.
    document
        The document as assembled, when it exists, else ``None``.
    facts
        The facts.
    pause
        Whether the run pauses before projection when the domain schema asks for a
        proposal or a mapping.
    projects
        Whether projection follows the domain schema in this run, unless the run
        pauses before it.
    source
        The schema the step uses.

    Returns
    -------
    list[StepEstimate]
        The domain schema's estimate: from the document's plan when it exists,
        otherwise from the text layer. Then projection's, when it follows and the
        run is not to pause before it. Before the document exists, the domain
        schema's estimate counts a new proposal or mapping, so with ``pause`` on
        projection is left out. Each API key is checked only when its step is
        expected to make a request.
    """

    estimates = _schema_estimate(
        config=config,
        document=document,
        facts=facts,
        pause=pause,
        projects=projects,
        source=source,
    )
    return _check_pending(estimates, follows=(_SCHEMA_STEP, _PROJECTION_STEP))


def _schema_before_document(
    *, config: Config, facts: PdfFacts, source: SchemaSource | None
) -> list[StepEstimate]:
    """Estimate the domain schema before ``document.json`` exists, from the text layer.

    The evidence pack is sized as every page's text-layer characters plus
    `TYPICAL_PACK_CHARS_PER_PAGE` a page.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The facts, for each page's text-layer characters.
    source
        The schema the step would use, or ``None`` when the run does not include the
        step.

    Returns
    -------
    list[StepEstimate]
        The step's estimate, one proposal or mapping with no saved answer, or
        nothing when ``source`` is ``None``.
    """

    if source is None:
        return []
    pages = facts.facts.pages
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
    return [
        estimate_schema(
            config=config,
            kind="proposal" if source.schema is None else "mapping",
            size=size,
        )
    ]


def _schema_estimate(  # noqa: PLR0913 - the document and the steps that follow
    *,
    config: Config,
    document: DocumentFile | None,
    facts: PdfFacts,
    pause: bool,
    projects: bool,
    source: SchemaSource,
) -> list[StepEstimate]:
    """Size the schema and projection jobs through the next pause."""

    plan = None
    if document is None:
        estimates = _schema_before_document(config=config, facts=facts, source=source)
    else:
        plan = plan_schema(document, config=config, quiet=True, source=source)
        estimates = [
            _planned_schema_estimate(plan, config=config, pages=facts.pdf.page_count)
        ]
    asks = plan is None or plan.asks_answer
    if projects and not (pause and asks):
        estimates += _projection_after_schema(
            plan, config=config, facts=facts, source=source
        )
    return estimates


def _schema_selection(config: Config) -> SchemaSource:
    """Withdraw stale results when execution rejects the editable schema."""

    folder = config.output_folder
    proposal = folder / SCHEMA_PROPOSED_FILE_NAME
    local = (
        config.schema is None
        or publication._schema_input(config.schema).resolved == proposal
    )
    try:
        return resolve_schema_source(config)
    except ConfigError:
        # Explicit selection can produce notes and a report without ever
        # writing the proposal. Each report still needs its own file proof.
        if (
            local
            and publication._independent_schema(proposal)
            and publication._owns_schema_result(folder)
            and publication._stale_schema(folder)
        ):
            publication.invalidate(SCHEMA_NOTES_FILE_NAME)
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


def _select_breaks(*, folder: Path, planned: Sequence[PlannedBreak]) -> None:
    """Expose only judgments that already satisfy the requested review."""

    publication.select_outputs(
        expected={
            break_file_path(
                earlier_page_index=one.earlier_page_index, output_folder=folder
            )
            .relative_to(folder)
            .as_posix(): one.fingerprint if one.saved is not None else None
            for one in planned
        },
        folder=folder,
    )


def _select_document(*, config: Config, document: DocumentFile) -> None:
    """Restore a saved document after checking assembly and translation."""

    publication.select_outputs(
        expected={
            DOCUMENT_FILE_NAME: publication.document_fingerprint(
                document.model_dump(mode="json")
            )
        },
        folder=config.output_folder,
    )


def _select_notes(*, config: Config, plan: SchemaPlan) -> None:
    """Check the chosen schema even when the document's text is unchanged."""

    if plan.notes is None:
        publication.invalidate(SCHEMA_NOTES_FILE_NAME)
    else:
        publication.select_outputs(
            expected={SCHEMA_NOTES_FILE_NAME: plan.notes.fingerprint},
            folder=config.output_folder,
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
        raise ConfigError(
            f"1 invalid setting:\n- pages: {config.pages} goes past the last page; "
            f"{pdf.name} has {count} {noun}"
        )._for_display()
    return [index for first, last in ranges for index in range(first - 1, last)]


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
        and (run.config.output_folder / SCHEMA_NOTES_FILE_NAME).is_file()
    ):
        plan = plan_schema(
            run.document, config=run.config, quiet=True, source=run.schema_source
        )
        _select_notes(config=run.config, plan=plan)

    for name in names:
        step = _Step(name=name, started_at=datetime.now(UTC))
        step.end("skipped")
        run.steps.append(step)


@asynccontextmanager
async def _step_model(
    *,
    choice: ModelChoice,
    pdf: PdfInfo | None,
    run: _Run,
    step: str,
    step_settings: AssemblyConfig
    | ExtractionConfig
    | PageBreaksConfig
    | ProjectionConfig
    | SchemaConfig
    | SurveyConfig
    | TranslationConfig,
) -> AsyncGenerator[LedgerModel]:
    """Build a step's model on the run's guard and ledger, and log it.

    Parameters
    ----------
    choice
        The step's model.
    pdf
        The PDF the step's requests carry, or ``None`` when they carry none.
    run
        The run.
    step
        The step's name.
    step_settings
        The step's settings.

    Yields
    ------
    LedgerModel
        The model, until the block ends.
    """

    context = LedgerContext(
        agent=None,
        guard=run.guard,
        ledger_path=publication.root(run.config.output_folder) / LEDGER_FILE_NAME,
        page_index=None,
        pdf=pdf,
        pdf_range=None,
        run_id=run.run_id,
        step=step,
        target=None,
    )
    async with build_model(
        choice=choice, config=run.config, context=context, step_settings=step_settings
    ) as model:
        logger.info(
            "Model ready: {model_id} from {provider}, effort {effort}, {mode} "
            "structured output",
            effort=step_settings.effort,
            mode=output_mode(model),
            model_id=choice.model_id,
            provider=choice.provider,
        )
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
    with run.guard._invocation():
        survey = await _survey(run, confirm=confirm, follows=follows)
        new_survey = run.steps[-1].status == "completed"
        if new_survey and pause:
            _skip_steps(run, later)
            return "paused"
        await prepare_prompts(config=run.config, execute=True, survey=survey)
        await _extraction(
            run, confirm=confirm, extract_only=last == _EXTRACTION_STEP, follows=follows
        )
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
            output_folder=config.output_folder, overwrite=config.overwrite, pdf=run.pdf
        )
        step.outputs.append(FACTS_FILE_NAME)
        plan = plan_survey(config=config, facts=run.facts)
        if plan is not None and plan.result is not None:
            run.survey = publish_survey(plan, folder=config.output_folder)
            step.outputs.append(SURVEY_FILE_NAME)
            step.end("reused")
            return run.survey

        async with _step_model(
            choice=config.survey_model,
            pdf=run.pdf,
            run=run,
            step=_SURVEY_STEP,
            step_settings=config.advanced.survey,
        ) as model:
            steps = [
                _survey_estimate(config=config, facts=run.facts, reused=False)
                if plan is None
                else plan.estimate(config)
            ]
            if _EXTRACTION_STEP in follows:
                read_api_key(config.extraction_model.provider)
                steps.append(
                    estimate_extraction(
                        config=config,
                        pages=request_sizes_before_survey(
                            facts=run.facts.facts,
                            instructions=config.advanced.extraction.instructions,
                            neighbor_pages=config.advanced.extraction.neighbor_pages,
                            page_indexes=run.selected,
                            spelling_guide=config.advanced.extraction.spelling_guide,
                            styles=config.styles,
                        ),
                    )
                )
            if _BREAKS_STEP in follows:
                breaks, _ = _breaks_ahead(
                    config=config, facts=run.facts, survey=None, to_extract=run.selected
                )
                steps += breaks
                # A PDF of one page has no breaks and goes on to assembly.
                if breaks or run.facts.pdf.page_count == 1:
                    steps += _document_ahead(
                        breaks=None,
                        config=config,
                        facts=run.facts,
                        follows=follows,
                        source=run.schema_source,
                    )
            estimate = _estimate_cost(config=config, guard=run.guard, steps=steps)
            await _ask_before_spending(confirm=confirm, estimate=estimate, run=run)
            await run.guard._plan(
                jobs=(
                    _Job(agent="surveyor")._pending(verify=config.verify_survey)
                    if plan is None
                    else plan.jobs()
                ),
                step=_SURVEY_STEP,
            )
            run.survey, step.transport = await run_survey(
                config=config,
                facts=run.facts,
                model=model,
                on_attached=step.record_transport,
                pdf=run.pdf,
                plan=plan,
            )
    step.outputs.append(SURVEY_FILE_NAME)
    step.end("completed")
    return run.survey


def _survey_estimate(*, config: Config, facts: PdfFacts, reused: bool) -> StepEstimate:
    """Estimate the survey, measuring its prompt when it would run.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The facts the survey would use.
    reused
        Whether the saved survey would be reused, so nothing is sent.

    Returns
    -------
    StepEstimate
        The survey's estimate.
    """

    survey_chars, verifier_chars = (
        (0, 0) if reused else _prompt_chars(config=config, facts=facts)
    )
    return estimate_survey(
        config=config,
        page_count=facts.pdf.page_count,
        prompt_chars=survey_chars,
        reused=reused,
        verifier_chars=verifier_chars,
    )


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

    config, document = run.config, run.document
    step = _Step(name=_TRANSLATION_STEP, started_at=datetime.now(UTC))
    run.steps.append(step)
    with running_step(_TRANSLATION_STEP):
        if document is None:
            step.end("skipped")
            return
        # A reused assembly can still hold the previous language. Keep it out
        # of the review and report if planning itself fails.
        run.document = None
        plan = plan_translation(document, config=config)
        if run.guard._grant is not None:
            await run.guard._revise(
                _planned_translation_estimate(plan, config=config),
                reason="Translation with the assembled text",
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
            _select_document(config=config, document=document)
            run.document = document
            step.end("reused")
            return
        # Model setup or a spending decision can stop the run before translation.
        publication.invalidate(DOCUMENT_FILE_NAME)
        if plan.asks_model:
            result = await _ask_translation_model(
                plan,
                confirm=confirm,
                follows=() if pause and _new_translations_planned(plan) else follows,
                pause=pause,
                run=run,
            )
        else:
            result = await translate_document(plan, config=config, model=None)
        run.copied = result.copied
        run.document = result.document
        run.translation_plain_asked = result.plain_asked
        run.translation_reviewed = result.reviewed
        run.translations_asked = result.translations_asked
    step.end("completed")


def _translation_ahead(*, config: Config, facts: PdfFacts) -> list[StepEstimate]:
    """Estimate translation in an earlier step, and check its API key.

    Parameters
    ----------
    config
        The run's settings, with ``translate_to`` set.
    facts
        The facts.

    Returns
    -------
    list[StepEstimate]
        The step's estimate before ``document.json`` exists.

    Raises
    ------
    MissingApiKeyError
        If the API key of the step's provider is not set.
    """

    estimates = _translation_before_document(config=config, facts=facts)
    read_api_key(config.translation_model.provider)
    return estimates


def _translation_before_document(
    *, config: Config, facts: PdfFacts
) -> list[StepEstimate]:
    """Estimate translation before ``document.json`` exists, from the text layer.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The facts, for each page's text-layer characters.

    Returns
    -------
    list[StepEstimate]
        The step's estimate, every page's text sent for its translation and, while
        ``plain_text`` is on, for the translation's plain version; nothing while
        ``translate_to`` is unset.
    """

    if config.translate_to is None:
        return []
    return [
        estimate_translation(
            config=config,
            plain=translation_plain_request_sizes_before_document(
                config=config, facts=facts.facts
            ),
            translations=translation_request_sizes_before_document(
                config=config, facts=facts.facts
            ),
        )._conditional(
            reasons=_conditional_batches(config),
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
    *, config: Config, selected: Collection[int], survey: PdfSurvey
) -> list[PlannedPage]:
    """Retain only pages that need neither a request nor a local write."""

    others = plan_pages(
        config=config,
        output_folder=config.output_folder,
        page_indexes=sorted(set(range(len(survey.facts.pages))).difference(selected)),
        quiet=True,
        survey=survey,
    )
    return [
        page
        for page in others
        if (stored := page._stored) is not None
        and not _pending_crops(folder=config.output_folder, page=stored)
    ]


def _warn_accounting(history: Accounting) -> None:
    """Notify callers even on free reuse or inspection without a run record."""

    for item in _accounting_warnings(history):
        warn(item.message, code=item.code, details=item.details)


def _warn_other_pdf(*, folder: Path, sha256: str) -> None:
    """Warn when the output folder holds results for another PDF.

    Parameters
    ----------
    folder
        The output folder.
    sha256
        The SHA-256 of this run's PDF.
    """

    others = publication.previous(folder, digest=sha256)
    if others:
        warn(
            f"{folder} holds {' and '.join(others)} for another PDF. This run "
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
        async with PdfWorker(digest=run.pdf.sha256, path=run.pdf.path) as worker:
            manifest = await worker.call(
                partial(
                    render_pages,
                    output_folder=run.config.output_folder,
                    pdf_sha256=run.pdf.sha256,
                )
            )
        path = await asyncio.to_thread(
            _report_files, manifest=manifest, record=record, run=run
        )
    except (OSError, OutputError, PdfError, RuntimeError, ValueError):
        logger.error("The report could not be written.")
        return None
    publication._check_schema()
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
        when it was made from that document's evidence pack, and ``domain.json``
        and ``domain_coverage.json`` when the domain was made from that
        ``document.json`` as written and from those notes, and the report describes
        it. A part is ``None``, or empty, when its files are absent; the pages,
        verdicts, document, notes, domain and report are empty or ``None`` without
        ``pdf_facts.json``.

    Raises
    ------
    OutputError
        If the folder does not exist, holds none of those files, or holds one that
        is not valid JSON, does not match its schema or has another major schema
        version, verdict files, ``document.json``, ``schema_notes.json``,
        ``domain.json`` and ``domain_coverage.json`` included, or a page file of the
        folder's PDF names a figure image that is missing.
    """

    with publication.inspection(output_dir, digest=recover_obscured) as folder:
        result = _load_result(folder)
        if publication._stale_schema(folder):
            result.schema_notes = None
            result.domain = None
            result.domain_coverage = None
            if result.record is not None and any(
                SCHEMA_NOTES_FILE_NAME in step.outputs for step in result.record.steps
            ):
                result.record = None
        return result


async def run_assembly_step(
    *, config: Config, decide_over_max_cost: OverMaxCostDecision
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

    run = await _open_run(config=config, decide_over_max_cost=decide_over_max_cost)
    await _steps(run, confirm=None, last=_ASSEMBLY_STEP, pause=False)
    return run.document


async def run_estimate(*, config: Config) -> CostEstimate:
    """Estimate what a run would cost, writing nothing and calling no model.

    The saved facts are used when they match; otherwise the PDF is measured without
    saving the facts. A survey, page file or verdict file that would be reused costs
    nothing. When the survey would be reused, the estimate covers the selected pages
    that have no page file to reuse and the breaks whose verdict would not be
    reused. When it would run, it covers every selected page and every break too,
    unless the run would pause after it. Page-break verification is left out when
    the run would not reach it, because the PDF has one page, the run would pause
    before it, or a page would have no current page file. Assembly is left out when
    the run would not reach it, as when ``pause`` is on and page-break verification
    would write a verdict file, even one it writes without a request. It covers the
    chains with no saved answer when the page files and verdicts it reads would all
    be reused, and otherwise one chain across each break's two pages. Translation is
    covered while ``translate_to`` is set and the run would reach it: the texts with
    no saved translation when assembly would reuse ``document.json``, and otherwise
    every page's text-layer text. The domain schema is covered unless
    ``document_only`` is on, when the run would reach it: its request, unless its
    outputs or answer would be reused, from the saved ``document.json`` when assembly
    would reuse it, and otherwise from every page's text layer. With ``pause`` on and
    ``translate_to`` set, it is left out when translation would ask for new
    translations, which pauses the run before the domain schema. When assembly would
    reuse ``document.json``, translation's plan tells. Before ``document.json``
    exists, the step is counted only when ``translation/`` holds a translation made
    with the run's translation inputs, apart from its texts, and ``overwrite`` is
    off. Projection is covered unless ``document_only`` or ``schema_only`` is on,
    when the run would reach it: the windows with no saved answer when the domain
    schema would reuse its notes, and otherwise windows sized from the saved
    ``document.json`` or from every page's text layer. With ``pause`` on, it is left
    out when the domain schema would ask for a proposal or a mapping, which stops
    the run before projection, as it always would before ``document.json`` exists.

    Parameters
    ----------
    config
        The run's settings, already checked.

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

    pdf = await _open(config=config, read_only=True)
    selected = _selected_pages(config=config, pdf=pdf)
    source = None if config.document_only else resolve_schema_source(config)
    facts = await measure_facts(
        output_folder=config.output_folder,
        overwrite=config.overwrite,
        pdf=pdf,
        save=False,
    )
    survey_plan = plan_survey(config=config, facts=facts, quiet=True)
    survey = None if survey_plan is None else survey_plan.result
    steps = [
        _survey_estimate(config=config, facts=facts, reused=False)
        if survey_plan is None
        else survey_plan.estimate(config)
    ]
    if survey is not None:
        await prepare_prompts(config=config, execute=False, survey=survey)
        plan = plan_pages(
            config=config,
            output_folder=config.output_folder,
            page_indexes=selected,
            quiet=True,
            survey=survey,
        )
        to_extract = [page for page in plan if page.saved is None]
        extraction = estimate_extraction(
            config=config, pages=request_sizes(to_extract, survey=survey)
        )
        if publication.authorized() and any(
            publication.page_prompts()[page.page_index].source is not None
            for page in plan
        ):
            extraction = extraction._conditional(
                reasons=[
                    "Rechecking a saved supplementary view can change the page "
                    "evidence and require a new extraction."
                ],
                verify=config.verify_extraction,
            )
        steps.append(extraction)
        if not (config.pause and (to_extract or any(page.rewrite for page in plan))):
            other = _unselected_pages(config=config, selected=selected, survey=survey)
            _preview_pages(folder=config.output_folder, pages=[*plan, *other])
            breaks, writes, planned = _breaks_estimate(
                config=config,
                facts=facts,
                survey=survey,
                to_extract={page.page_index for page in to_extract},
            )
            steps += breaks
            # A PDF of one page has no breaks and goes on to assembly.
            if breaks or facts.pdf.page_count == 1:
                steps += _assembly_estimate(
                    config=config,
                    facts=facts,
                    pending=planned if to_extract or writes else None,
                    source=source,
                    survey=survey,
                )
    elif not config.pause:
        steps.append(
            estimate_extraction(
                config=config,
                pages=request_sizes_before_survey(
                    facts=facts.facts,
                    instructions=config.advanced.extraction.instructions,
                    neighbor_pages=config.advanced.extraction.neighbor_pages,
                    page_indexes=selected,
                    spelling_guide=config.advanced.extraction.spelling_guide,
                    styles=config.styles,
                ),
            )
        )
        breaks, _, _ = _breaks_estimate(
            config=config, facts=facts, survey=None, to_extract=selected
        )
        steps += breaks
        # A PDF of one page has no breaks and goes on to assembly.
        if breaks or facts.pdf.page_count == 1:
            steps += _document_before_verdicts(
                breaks=None, config=config, facts=facts, source=source
            )
    estimate = _estimate_cost(config=config, steps=steps)
    publication._check_schema()
    return estimate


async def run_extraction_step(
    *, config: Config, decide_over_max_cost: OverMaxCostDecision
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

    run = await _open_run(config=config, decide_over_max_cost=decide_over_max_cost)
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

    pdf = await _open(config)
    _prepare_folder(config.output_folder)
    _warn_other_pdf(folder=config.output_folder, sha256=pdf.sha256)
    return await measure_facts(
        output_folder=config.output_folder, overwrite=config.overwrite, pdf=pdf
    )


async def run_page_breaks_step(
    *, config: Config, decide_over_max_cost: OverMaxCostDecision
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

    run = await _open_run(config=config, decide_over_max_cost=decide_over_max_cost)
    await _steps(run, confirm=None, last=_BREAKS_STEP, pause=False)
    return [run.breaks[index] for index in sorted(run.breaks)]


async def run_pipeline(
    *,
    config: Config,
    confirm: SpendConfirmation | None,
    decide_over_max_cost: OverMaxCostDecision,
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

    Returns
    -------
    RunResult
        The run's record, facts, survey, selected pages' page files, verdict files,
        document, domain schema notes, filled domain, coverage report and the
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

    pdf = await _open(config)
    selected = _selected_pages(config=config, pdf=pdf)
    folder = config.output_folder
    source = None if config.document_only else _schema_selection(config)
    publication._plan_write(folder / RUN_FILE_NAME)
    _prepare_folder(folder)

    run = _new_run(
        config=config,
        decide_over_max_cost=decide_over_max_cost,
        pdf=pdf,
        selected=selected,
    )
    run.projects = not (config.document_only or config.schema_only)
    run.schema_source = source
    with collect_warnings() as collected, _guard_schema(run, record=True):
        run.warnings = collected
        _warn_other_pdf(folder=folder, sha256=pdf.sha256)
        write_model_atomic(
            model=_record(run, error=None, status="running"),
            path=folder / RUN_FILE_NAME,
        )
        try:
            last = _PROJECTION_STEP if run.projects else _SCHEMA_STEP
            if config.document_only:
                last = (
                    _ASSEMBLY_STEP if config.translate_to is None else _TRANSLATION_STEP
                )
            status = await _steps(run, confirm=confirm, last=last, pause=config.pause)
        except publication._SchemaChanged:
            raise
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
            ledger=read_ledger(publication.root(folder) / LEDGER_FILE_NAME).entries,
            output_dir=folder.resolve(),
            pages=[run.pages[index] for index in sorted(run.pages)],
            record=record,
            schema_notes=run.schema_notes,
            survey=run.survey,
        )


async def run_projection_step(
    *, config: Config, decide_over_max_cost: OverMaxCostDecision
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

    run = await _open_run(
        config=config, decide_over_max_cost=decide_over_max_cost, with_schema=True
    )
    run.projects = True
    with _guard_schema(run, record=False):
        await _steps(run, confirm=None, last=_PROJECTION_STEP, pause=False)
        return run.domain


async def run_schema_step(
    *, config: Config, decide_over_max_cost: OverMaxCostDecision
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

    run = await _open_run(
        config=config, decide_over_max_cost=decide_over_max_cost, with_schema=True
    )
    with _guard_schema(run, record=False):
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

    pdf = await _open(config)
    _prepare_folder(config.output_folder)
    _warn_other_pdf(folder=config.output_folder, sha256=pdf.sha256)
    run = _new_run(
        config=config, decide_over_max_cost=decide_over_max_cost, pdf=pdf, selected=[]
    )
    with run.guard._invocation():
        return await _survey(run, confirm=None, follows=())


async def run_translation_step(
    *, config: Config, decide_over_max_cost: OverMaxCostDecision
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
        raise ConfigError(
            "1 invalid setting:\n- translate_to: not set; translation needs the "
            'language to translate into, as a BCP-47 tag such as "fr"'
        )._for_display()
    run = await _open_run(config=config, decide_over_max_cost=decide_over_max_cost)
    await _steps(run, confirm=None, last=_TRANSLATION_STEP, pause=False)
    return run.document
