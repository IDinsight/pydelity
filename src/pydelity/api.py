"""pydelity's Python API.

Each function has an async version whose name starts with ``a``, such as `arun`, and a
sync version without the ``a``, such as `run`. Both take the same arguments and give
the same results, errors and warnings. The sync version runs the async one with
`asyncio.run`, so it cannot be called while an event loop is running, as in a Jupyter
cell or async code. Await the async version there instead. `load` is sync only and
works anywhere.

- `measure` measures the PDF and saves ``pdf_facts.json``, with no API key or model.
- `estimate` estimates the cost of a run and writes nothing.
- `survey` runs the survey step alone and saves ``pdf_survey.json``.
- `extract` extracts the selected pages, running or reusing the survey first, and
  saves a page file for each in ``pages/``.
- `verify_breaks` verifies the breaks between pages, running or reusing the survey
  and page extraction first, and saves a verdict file for each break in
  ``page_breaks/``.
- `assemble` assembles the whole PDF as one document in reading order, running or
  reusing the earlier steps first, and saves it as ``document.json``.
- `translate` adds to ``document.json`` each text's translation into the language
  ``translate_to`` names, running or reusing the earlier steps first.
- `propose_schema` proposes the domain schema, a JSON Schema for the PDF's content,
  running or reusing the earlier steps first, and saves it as
  ``schema_proposed.json`` with ``schema_notes.json``.
- `project` fills the domain schema with the document's content, running or reusing
  the earlier steps first, and saves it as ``domain.json`` with
  ``domain_coverage.json``.
- `run` runs the whole pipeline and records it in ``run.json`` and ``report.html``.
- `load` reads an output folder back.

Each execution call authorizes only the selected work for that PDF, including
the conditional work described by the estimate. Changed work is logged and
checked before sending. Work outside that plan raises `SpendDeclinedError`.
An estimate grants no permission to send requests.

None of them prompts for input. The ``pydelity`` command calls `arun_with_questions`
instead, which can ask for confirmation on the terminal before spending money on model
requests. Every function except `load` turns PydanticAI's first-run banner off before
any model is asked, since pydelity's agents are its own.
"""

# Standard Library
import os

from pathlib import Path

# Third Party Library
import pydantic_ai

# Package Library
from pydelity.assembling.schemas import DocumentFile
from pydelity.config.loading import ConfigSource, resolve_config
from pydelity.config.schemas import Config
from pydelity.costs.budget import OverMaxCostDecision
from pydelity.costs.schemas import CostEstimate, MaxCostWarning
from pydelity.errors import ConfigError
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline import current
from pydelity.pipeline.runner import (
    SpendConfirmation,
    load_run,
    run_assembly_step,
    run_estimate,
    run_extraction_step,
    run_measure,
    run_page_breaks_step,
    run_pipeline,
    run_projection_step,
    run_schema_step,
    run_survey_step,
    run_translation_step,
)
from pydelity.pipeline.schemas import RunResult
from pydelity.projecting.schemas import DomainFile
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.surveying.schemas import PdfFacts, PdfSurvey
from pydelity.utils.coroutines import run_sync
from pydelity.verifying.schemas import BreakFile


def _fixed_decision(allowed: bool) -> OverMaxCostDecision:
    """Return an over-``max_cost`` decision that gives a fixed answer without asking.

    Parameters
    ----------
    allowed
        Whether a run may go over ``max_cost``.

    Returns
    -------
    OverMaxCostDecision
        The decision.
    """

    def decide(warning: MaxCostWarning) -> bool:
        """Return ``allowed``, whatever the warning says."""

        return allowed

    return decide


def _resolve(
    *,
    config: ConfigSource | None,
    pdf: str | os.PathLike[str] | None,
    recover_obscured: bool | None,
    settings: dict[str, object],
) -> Config:
    """Turn PydanticAI's banner off, then combine and check the settings.

    Parameters
    ----------
    config
        A config file, a `pydelity.config.schemas.Config`, or a mapping of settings.
    pdf
        The PDF, which overrides a ``pdf`` in ``config``.
    recover_obscured
        The permission for this call, or None to check the configuration.
    settings
        Settings by name, which override ``config``.

    Returns
    -------
    Config
        The checked settings.

    Raises
    ------
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read.
    """

    # PydanticAI documents setting this flag, but declares it without a type, so ty
    # reads it as always true.
    pydantic_ai.BANNER_ENABLED = False  # ty: ignore[invalid-assignment]
    if recover_obscured is not None:
        if not isinstance(recover_obscured, bool):
            raise ConfigError(
                "recover_obscured must be a boolean for a single call"
            )._for_display()
        # A direct decision supersedes even a malformed reusable grant.
        settings["recover_obscured"] = False
    if isinstance(config, (str, os.PathLike)):
        current._protect_input(label="configuration", path=Path(config).absolute())
    resolved = resolve_config(config=config, pdf=pdf, settings=settings)
    current._protect_input(label="configuration", path=resolved._config_path)
    current._protect_input(label="PDF", path=resolved.pdf)
    current._protect_input(label="schema", path=resolved.schema)
    return resolved


async def aassemble(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DocumentFile | None:
    """Assemble a PDF as one document in reading order, running earlier steps first.

    The survey, the page files and the verdict files are reused when their inputs
    are unchanged, and otherwise made, as `averify_breaks` makes them. Then the page
    files and verdicts are assembled into ``document.json``, which is reused when
    its inputs are unchanged. Every page of the PDF needs a current page file, so
    with ``pages`` set, the document is assembled only when each other page has a
    page file that page extraction would reuse. Otherwise a warning names the pages
    without one, and nothing is assembled. It never pauses, writes no ``run.json``
    and no report, and does not prompt for input.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``verify=True`` or
        ``advanced={"assembly": {"keep_page_furniture": True}}``. They override
        ``config``.

    Returns
    -------
    DocumentFile | None
        The document, or ``None`` when a page has no current page file.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page.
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
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    with current.session(direct=recover_obscured, neutral=False):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=recover_obscured, settings=settings
        )
        return await run_assembly_step(
            config=resolved, decide_over_max_cost=_fixed_decision(allow_over_max_cost)
        )


async def aestimate(
    pdf: str | os.PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> CostEstimate:
    """Estimate what a run on a PDF would cost, writing nothing and calling no model.

    Estimate the steps the run can reach with these settings and pauses.
    Check saved answers and reviews separately. If only an independent break
    judgment is missing, use the first judgment to estimate assembly until
    the second is available. A disagreement can change which requests follow.
    Use the measured pages to size requests whose inputs are still unknown.
    No API key is needed.

    Each step's ``planned_requests`` includes check retries for each producer and
    reviewer. Its ``requests_max`` is ``None`` when the listed ``conditions`` can add
    work, even when the current count is zero. A saved answer that fails a
    strict check for the first time may need another request and review.
    Expected cost prices first attempts. The estimate authorizes no spending.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``model="openai:gpt-6.2-astra"``. They override
        ``config``.

    Returns
    -------
    CostEstimate
        The expected cost, the folder's accounting and whether pending work
        requires a decision under ``max_cost``, including when history is incomplete.

    Raises
    ------
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    """

    with current.session(direct=recover_obscured, neutral=False):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=recover_obscured, settings=settings
        )
        return await run_estimate(config=resolved)


async def aextract(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> list[PageFile]:
    """Extract a PDF's selected pages, running or reusing the survey first.

    The survey saved in ``pdf_survey.json`` is reused when its inputs are unchanged;
    otherwise the survey runs. Then each selected page's page file is reused when
    its inputs are unchanged, and the other pages are extracted, several at a time,
    and saved in ``pages/``, with figure images in ``figures/``. It never pauses,
    writes no ``run.json`` and no report, and does not prompt for input.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``pages="1-5,8"`` or
        ``advanced={"extraction": {"concurrent_pages": 4}}``. They override
        ``config``.

    Returns
    -------
    list[PageFile]
        The selected pages' page files, in page order.

    Raises
    ------
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    with current.session(direct=recover_obscured, neutral=False):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=recover_obscured, settings=settings
        )
        return await run_extraction_step(
            config=resolved, decide_over_max_cost=_fixed_decision(allow_over_max_cost)
        )


async def ameasure(
    pdf: str | os.PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    **settings: object,
) -> PdfFacts:
    """Measure a PDF and save ``pdf_facts.json``, or reuse the saved facts.

    No API key is needed and no model is called. Only the ``pdf``, ``output_dir``
    and ``overwrite`` settings matter, though every setting is checked.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    **settings
        Settings by name, such as ``output_dir="out/w9"``. They override ``config``.

    Returns
    -------
    PdfFacts
        The facts, as saved in ``pdf_facts.json``.

    Raises
    ------
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    """

    with current.session(direct=None, neutral=True):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=None, settings=settings
        )
        return await run_measure(config=resolved)


async def aproject(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DomainFile | None:
    """Fill the domain schema with a PDF's content, running earlier steps first.

    The steps up to the domain schema run or are reused as `apropose_schema` runs
    them. Then projection fills the domain schema from ``document.json``. The text of
    each top-level section of the outline, and the text before the first heading,
    is filled in its own request, a window, cut in parts when it is long. The model
    copies or quotes the printed text and cites the places each value comes from.
    Each window's answer is saved in ``projection/``, the answers merged in
    ``domain.json``, and the content nothing cites in ``domain_coverage.json``. A
    window's answer is reused when its printed text, the schema, the notes and
    projection's settings are unchanged, so a run after an interruption asks only
    for the windows with no saved answer. ``document_only`` and ``schema_only`` are
    ignored. With ``pages`` set, nothing is filled unless the document is
    assembled, as in `aassemble`. It never pauses, writes no ``run.json`` and no
    report, and does not prompt for input.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``schema="my_schema.json"`` or
        ``advanced={"projection": {"verify": True}}``. They override ``config``.

    Returns
    -------
    DomainFile | None
        The filled domain, or ``None`` when a page has no current page file.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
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
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If ``translate_to`` is set and the model refuses, runs out of output tokens,
        or never gives a usable answer for a batch of texts or translations.
    """

    with current.session(direct=recover_obscured, neutral=False):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=recover_obscured, settings=settings
        )
        return await run_projection_step(
            config=resolved, decide_over_max_cost=_fixed_decision(allow_over_max_cost)
        )


async def apropose_schema(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> SchemaNotesFile | None:
    """Propose a domain schema for a PDF's content, running earlier steps first.

    The survey, the page files, the verdict files and ``document.json`` are reused
    when their inputs are unchanged, and otherwise made, as `aassemble` makes them,
    and so are the translations when ``translate_to`` is set, as `atranslate` makes
    them. Then the model proposes a JSON Schema for the document's content from the
    PDF and the document, and says which part of the schema each section of the
    document's outline and the text before its first heading fill, or why they are
    left out, and which part each unit or box fills when it differs from its
    section's. The proposal is saved in ``schema/``, the schema in
    ``schema_proposed.json``, and the notes in ``schema_notes.json``. With
    ``schema`` set, or after you edit ``schema_proposed.json``, that schema is
    checked before any request, and the model maps the document to it instead;
    neither file is ever written. The answer and the notes are reused when the
    document's content, the PDF, the schema and the domain schema's settings are
    unchanged. With ``pages`` set, nothing is proposed unless the document is
    assembled, as in `aassemble`. It never pauses, writes no ``run.json`` and no
    report, and does not prompt for input.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``schema="my_schema.json"`` or
        ``advanced={"schema": {"instructions": "One record per learning outcome."}}``.
        They override ``config``.

    Returns
    -------
    SchemaNotesFile | None
        The domain schema's notes, which hold the schema, or ``None`` when a page has
        no current page file.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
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
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    SchemaError
        If the domain schema's model refuses, runs out of output tokens, or never
        gives a usable answer.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If ``translate_to`` is set and the model refuses, runs out of output tokens,
        or never gives a usable answer for a batch of texts or translations.
    """

    with current.session(direct=recover_obscured, neutral=False):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=recover_obscured, settings=settings
        )
        return await run_schema_step(
            config=resolved, decide_over_max_cost=_fixed_decision(allow_over_max_cost)
        )


async def arun(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> RunResult:
    """Run pydelity on a PDF.

    The run validates the settings, opens the PDF and measures it, or reuses the facts
    saved in ``pdf_facts.json`` in the output folder. It then reuses the survey saved
    in ``pdf_survey.json`` when its inputs are unchanged. Otherwise it checks the
    providers' API keys and the cost estimate against ``max_cost``, uploads the PDF
    (or reuses its upload from ``uploads.json``), asks the model to survey it and saves
    ``pdf_survey.json``. Page extraction then reuses or writes a page file in
    ``pages/`` for each selected page. When every page of the PDF has a current page
    file, page-break verification then reuses or writes a verdict file in
    ``page_breaks/`` for each break between two pages, and assembly reuses or writes
    ``document.json``, the whole PDF as one document in reading order. A PDF of one
    page has no breaks and is assembled. While ``translate_to`` is set, translation
    then adds each text's translation to ``document.json``, or reuses the saved
    translations. Then, unless ``document_only`` is on, the domain schema proposes a
    JSON Schema for the document's content, or maps the document to your ``schema``
    or an edited ``schema_proposed.json``, as `apropose_schema` does; a schema of yours
    is checked before any request. Last, unless ``document_only`` or ``schema_only``
    is on, projection fills the domain schema and writes ``domain.json`` and
    ``domain_coverage.json``, as `aproject` does. With ``pause`` on, the default, a
    run that made a new survey or wrote new page files or verdict files ends there
    with status ``paused``, so that output can be checked before the next step is
    paid for, and the next run goes on. A run also pauses before translation and the
    later steps when assembly asked the model for a decision, a chain or the
    outline, before the domain schema when translation asked for new translations,
    and before projection when the domain schema asked for a proposal or a mapping.
    The run is recorded in ``run.json`` and ``report.html``, also when it fails,
    stops or pauses, and does not prompt for input.

    Parameters
    ----------
    pdf
        The PDF to process. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``model="openai:gpt-6.2-astra"``, ``pages="1-5"``,
        ``pause=False`` or ``advanced={"survey": {"effort": "medium"}}``. They
        override ``config``.

    Returns
    -------
    RunResult
        The run's record, facts, survey, selected pages' page files, verdict files,
        document, domain schema notes, filled domain, coverage report and the
        output folder's ledger and accounting, including any unresolved charges.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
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
        If a request falls outside the selected work for this call.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    return await arun_with_questions(
        pdf,
        config=config,
        confirm=None,
        decide_over_max_cost=_fixed_decision(allow_over_max_cost),
        recover_obscured=recover_obscured,
        **settings,
    )


async def arun_with_questions(
    pdf: str | os.PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    confirm: SpendConfirmation | None,
    decide_over_max_cost: OverMaxCostDecision,
    recover_obscured: bool | None = None,
    **settings: object,
) -> RunResult:
    """Run pydelity on a PDF, calling the given functions to ask before spending.

    The ``pydelity`` command uses this to ask its questions on the terminal. `arun`
    calls it with a fixed answer instead.

    Parameters
    ----------
    pdf
        The PDF to process. Overrides a ``pdf`` in ``config``.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    confirm
        Called at most once before spending. An initial decision to exceed
        the limit also covers the plan. ``None`` accepts the plan without asking.
    decide_over_max_cost
        Called with the warning's details when the run could exceed ``max_cost``;
        returns whether to continue.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    RunResult
        The run's record, facts, survey, selected pages' page files, verdict files,
        document, domain schema notes, filled domain, coverage report and the
        output folder's ledger and accounting, including any unresolved charges.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and the decision is no.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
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
        If ``confirm`` declines or a request falls outside the selected work.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    with current.session(direct=recover_obscured, neutral=False):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=recover_obscured, settings=settings
        )
        return await run_pipeline(
            config=resolved, confirm=confirm, decide_over_max_cost=decide_over_max_cost
        )


async def asurvey(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    **settings: object,
) -> PdfSurvey:
    """Run the survey step alone and save ``pdf_survey.json``, or reuse the saved one.

    It writes ``pdf_facts.json``, ``pdf_survey.json`` and the ledger lines of its
    requests, but no ``run.json`` and no report. It does not prompt for input.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the survey could exceed
        ``max_cost``. If false, such a survey raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    **settings
        Settings by name, such as ``model="openai:gpt-6.2-astra"``. They override
        ``config``.

    Returns
    -------
    PdfSurvey
        The survey, as saved in ``pdf_survey.json``.

    Raises
    ------
    BudgetExceededError
        If the survey could go over ``max_cost`` and ``allow_over_max_cost`` is not
        set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read.
    MissingApiKeyError
        If the selected provider's API key is not set.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the survey's answer format.
    """

    with current.session(direct=None, neutral=True):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=None, settings=settings
        )
        return await run_survey_step(
            config=resolved, decide_over_max_cost=_fixed_decision(allow_over_max_cost)
        )


async def atranslate(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DocumentFile | None:
    """Translate a PDF's assembled text, running earlier steps first.

    The survey, the page files, the verdict files and ``document.json`` are reused
    when their inputs are unchanged, and otherwise made, as `aassemble` makes them.
    Then each text of ``document.json`` gets its translation into the language
    ``translate_to`` names and, while ``plain_text`` is on, the translation's plain
    version. A text already in that language is copied as its translation. The
    translations are reused when their inputs are unchanged, and a text's
    translation is reused while the text and translation's settings are unchanged.
    With ``pages`` set, nothing is translated unless the document is assembled, as
    in `aassemble`. It never pauses, writes no ``run.json`` and no report, and does
    not prompt for input.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``translate_to="fr"`` or
        ``advanced={"translation": {"instructions": "Keep product names."}}``. They
        override ``config``.

    Returns
    -------
    DocumentFile | None
        The document with its translations, or ``None`` when a page has no current
        page file.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        ``translate_to`` not being set, or ``pages`` naming a page past the PDF's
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
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    with current.session(direct=recover_obscured, neutral=False):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=recover_obscured, settings=settings
        )
        return await run_translation_step(
            config=resolved, decide_over_max_cost=_fixed_decision(allow_over_max_cost)
        )


async def averify_breaks(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> list[BreakFile]:
    """Verify the breaks between a PDF's pages, running or reusing earlier steps first.

    The survey and the selected pages' page files are reused when their inputs are
    unchanged, and otherwise made, as `aextract` makes them. Then each break between
    two consecutive pages gets a verdict on whether content continues across it and
    how it joins. A verdict file in ``page_breaks/`` is reused when its inputs are
    unchanged, and the other breaks are judged, several at a time. Every page of the
    PDF needs a current page file, so with ``pages`` set, the breaks are judged only
    when each other page has a page file that page extraction would reuse.
    Otherwise a warning names the pages without one, and no break is judged. It
    never pauses, writes no ``run.json`` and no report, and does not prompt for
    input.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``verify=True`` or
        ``advanced={"page_breaks": {"concurrent_breaks": 4}}``. They override
        ``config``.

    Returns
    -------
    list[BreakFile]
        Every break's verdict file, in break order, or none when the PDF has one
        page or a page has no current page file.

    Raises
    ------
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page.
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
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    with current.session(direct=recover_obscured, neutral=False):
        resolved = _resolve(
            config=config, pdf=pdf, recover_obscured=recover_obscured, settings=settings
        )
        return await run_page_breaks_step(
            config=resolved, decide_over_max_cost=_fixed_decision(allow_over_max_cost)
        )


def assemble(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DocumentFile | None:
    """Assemble a PDF as one document (the sync version of `aassemble`).

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    DocumentFile | None
        The document, or ``None`` when a page has no current page file.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page.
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
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.aassemble(...)`` there instead.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    return run_sync(
        aassemble,
        allow_over_max_cost=allow_over_max_cost,
        config=config,
        pdf=pdf,
        recover_obscured=recover_obscured,
        **settings,
    )


def estimate(
    pdf: str | os.PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> CostEstimate:
    """Estimate what a run on a PDF would cost (the sync version of `aestimate`).

    Each step lists its ``planned_requests``, including check retries. If more
    invocations are possible, ``requests_max`` is ``None``. The ``conditions`` list
    explains what can change. The estimate does not authorize spending.

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    CostEstimate
        The expected cost, the folder's accounting and whether pending work
        requires a decision under ``max_cost``, including when history is incomplete.

    Raises
    ------
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.aestimate(...)`` there instead.
    """

    return run_sync(
        aestimate, config=config, pdf=pdf, recover_obscured=recover_obscured, **settings
    )


def extract(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> list[PageFile]:
    """Extract a PDF's selected pages (the sync version of `aextract`).

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    list[PageFile]
        The selected pages' page files, in page order.

    Raises
    ------
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    MissingApiKeyError
        If the API key of a step's provider is not set.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.aextract(...)`` there instead.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    return run_sync(
        aextract,
        allow_over_max_cost=allow_over_max_cost,
        config=config,
        pdf=pdf,
        recover_obscured=recover_obscured,
        **settings,
    )


def load(
    output_dir: str | os.PathLike[str], *, recover_obscured: str | None = None
) -> RunResult:
    """Read an output folder back as Python objects.

    It calls no model, needs no API key and writes nothing, so it works anywhere,
    including in a running event loop. It checks the published results against
    their recorded inputs. It withholds results and dependent records when
    that evidence is incomplete or a new request is needed. Use `estimate` with
    the PDF and intended settings to check what a new run would reuse.

    Parameters
    ----------
    output_dir
        The output folder of an earlier `run`, `project`, `propose_schema`,
        `assemble`, `verify_breaks`, `extract`, `survey` or `measure`.

    recover_obscured
        The matching SHA-256 to read authorized results from the root or child.

    Returns
    -------
    RunResult
        The folder's accounting is available even without ``run.json``.
        The ledger lists confirmed responses only. Missing amounts and
        unresolved attempts appear separately in ``accounting``.

        The result includes ``run.json``, ``pdf_facts.json``, ``pdf_survey.json``,
        ``cost.jsonl``, the page files in ``pages/`` made from the PDF in
        ``pdf_facts.json``, in page order, the verdict files in ``page_breaks/``
        made from that PDF and from two of those page files as written, in break
        order, ``document.json`` when it was made from that PDF and from every
        page file and verdict file returned, as written, ``schema_notes.json``
        when it was made from that document's evidence pack, and ``domain.json``
        and ``domain_coverage.json`` when the domain was made from that
        ``document.json`` as written and from those notes, and the coverage report
        describes that domain. A part is ``None``, or empty, when its files are
        absent; the pages, verdicts, document, notes, domain and coverage report are
        empty or ``None`` without ``pdf_facts.json``.

    Raises
    ------
    OutputError
        If the folder does not exist, holds none of those files, or holds one that
        is not valid JSON, does not match its schema or has another major schema
        version, verdict files, ``document.json``, ``schema_notes.json``,
        ``domain.json`` and ``domain_coverage.json`` included, or a page file of the
        folder's PDF names a figure image that is missing.
    """

    return load_run(Path(output_dir), recover_obscured=recover_obscured)


def measure(
    pdf: str | os.PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    **settings: object,
) -> PdfFacts:
    """Measure a PDF and save ``pdf_facts.json`` (the sync version of `ameasure`).

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    PdfFacts
        The facts, as saved in ``pdf_facts.json``.

    Raises
    ------
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.ameasure(...)`` there instead.
    """

    return run_sync(ameasure, config=config, pdf=pdf, **settings)


def project(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DomainFile | None:
    """Fill a PDF's domain schema (the sync version of `aproject`).

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    DomainFile | None
        The filled domain, or ``None`` when a page has no current page file.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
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
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.aproject(...)`` there instead.
    SchemaError
        If the domain schema's model refuses, runs out of output tokens, or never
        gives a usable answer.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If ``translate_to`` is set and the model refuses, runs out of output tokens,
        or never gives a usable answer for a batch of texts or translations.
    """

    return run_sync(
        aproject,
        allow_over_max_cost=allow_over_max_cost,
        config=config,
        pdf=pdf,
        recover_obscured=recover_obscured,
        **settings,
    )


def propose_schema(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> SchemaNotesFile | None:
    """Propose a PDF's domain schema (the sync version of `apropose_schema`).

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    SchemaNotesFile | None
        The domain schema's notes, which hold the schema, or ``None`` when a page has
        no current page file.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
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
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.apropose_schema(...)`` there instead.
    SchemaError
        If the domain schema's model refuses, runs out of output tokens, or never
        gives a usable answer.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If ``translate_to`` is set and the model refuses, runs out of output tokens,
        or never gives a usable answer for a batch of texts or translations.
    """

    return run_sync(
        apropose_schema,
        allow_over_max_cost=allow_over_max_cost,
        config=config,
        pdf=pdf,
        recover_obscured=recover_obscured,
        **settings,
    )


def run(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> RunResult:
    """Run pydelity on a PDF (the sync version of `arun`).

    Parameters
    ----------
    pdf
        The PDF to process. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name, such as ``model="openai:gpt-6.2-astra"``, ``pages="1-5"``,
        ``pause=False`` or ``advanced={"survey": {"effort": "medium"}}``. They
        override ``config``.

    Returns
    -------
    RunResult
        The run's record, facts, survey, selected pages' page files, verdict files,
        document, domain schema notes, filled domain, coverage report and the
        output folder's ledger and accounting, including any unresolved charges.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page. Also before any request,
        naming the file and each problem, when the ``schema`` file or an edited
        ``schema_proposed.json`` is not valid JSON or fails a check.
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
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.arun(...)`` there instead.
    SchemaError
        If the domain schema's model refuses, runs out of output tokens, or never
        gives a usable answer.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    return run_sync(
        arun,
        allow_over_max_cost=allow_over_max_cost,
        config=config,
        pdf=pdf,
        recover_obscured=recover_obscured,
        **settings,
    )


def survey(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    **settings: object,
) -> PdfSurvey:
    """Run the survey step alone (the sync version of `asurvey`).

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the survey could exceed
        ``max_cost``. If false, such a survey raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    PdfSurvey
        The survey, as saved in ``pdf_survey.json``.

    Raises
    ------
    BudgetExceededError
        If the survey could go over ``max_cost`` and ``allow_over_max_cost`` is not
        set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read.
    MissingApiKeyError
        If the selected provider's API key is not set.
    PdfError
        If the PDF is empty, password-protected or cannot be opened.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.asurvey(...)`` there instead.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the survey's answer format.
    """

    return run_sync(
        asurvey,
        allow_over_max_cost=allow_over_max_cost,
        config=config,
        pdf=pdf,
        **settings,
    )


def translate(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DocumentFile | None:
    """Translate a PDF's assembled text (the sync version of `atranslate`).

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    DocumentFile | None
        The document with its translations, or ``None`` when a page has no current
        page file.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, the model refuses,
        runs out of output tokens, or never gives a usable answer for a chain, or
        the assembled document does not hold every piece of page content once.
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        ``translate_to`` not being set, or ``pages`` naming a page past the PDF's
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
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.atranslate(...)`` there instead.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a batch of texts or translations.
    """

    return run_sync(
        atranslate,
        allow_over_max_cost=allow_over_max_cost,
        config=config,
        pdf=pdf,
        recover_obscured=recover_obscured,
        **settings,
    )


def verify_breaks(
    pdf: str | os.PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> list[BreakFile]:
    """Verify the breaks between a PDF's pages (the sync version of `averify_breaks`).

    Parameters
    ----------
    pdf
        The PDF. Overrides a ``pdf`` in ``config``.
    allow_over_max_cost
        Whether to continue, with a warning, when the run could exceed ``max_cost``.
        If false, such a run raises `BudgetExceededError` instead.
    config
        A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a mapping
        of settings.
    recover_obscured
        Allow or deny recovery of intentionally concealed content for this PDF.
        Omit to use the configured digest. The default is off.
    **settings
        Settings by name. They override ``config``.

    Returns
    -------
    list[BreakFile]
        Every break's verdict file, in break order, or none when the PDF has one
        page or a page has no current page file.

    Raises
    ------
    BudgetExceededError
        If the run could go over ``max_cost`` and ``allow_over_max_cost`` is not set.
    ConfigError
        Listing every invalid setting, or naming a config file that cannot be read,
        or ``pages`` naming a page past the PDF's last page.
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
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries.
    RuntimeError
        If called while an event loop is running, as in Jupyter or async code. Use
        ``await pydelity.averify_breaks(...)`` there instead.
    SpendDeclinedError
        If a request falls outside the selected work for this call.
    SurveyError
        If the survey's model refuses, runs out of output tokens, or never gives an
        answer that matches the survey's answer format.
    """

    return run_sync(
        averify_breaks,
        allow_over_max_cost=allow_over_max_cost,
        config=config,
        pdf=pdf,
        recover_obscured=recover_obscured,
        **settings,
    )
