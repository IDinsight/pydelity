"""The run's data: ``run.json`` and the result a run returns.

Output models accept fields they do not know, so a ``run.json`` written by a newer
pydelity with the same major ``schema_version`` still loads.
"""

# Standard Library
from datetime import datetime
from pathlib import Path
from typing import Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict

# Package Library
from pydelity.assembling.schemas import DocumentFile
from pydelity.costs.schemas import Accounting, LedgerEntry, Money
from pydelity.errors import WarningCode
from pydelity.extracting.schemas import PageFile
from pydelity.projecting.schemas import DomainCoverageFile, DomainFile
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.providers.profiles import PdfTransport
from pydelity.review import ReviewIssue
from pydelity.surveying.schemas import PdfFacts, PdfSurvey
from pydelity.verifying.schemas import BreakFile

# How a run ended, or ``running`` while it lasts. A ``paused`` run stopped after a step
# that wrote new output, so it can be checked before the next step.
type RunStatus = Literal[
    "running", "completed", "paused", "failed", "stopped", "interrupted"
]

# How a step ended.
type StepStatus = Literal["completed", "reused", "failed", "stopped", "skipped"]

# The run record's file name in the output folder.
RUN_FILE_NAME = "run.json"


class _Output(BaseModel):
    """Base for the models stored in output files."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class BreakCounts(_Output):
    """How many breaks between pages page-break verification judged and reused."""

    judged: int
    """The breaks whose verdict file this run wrote, with or without a request."""

    reused: int
    """The breaks whose saved verdict file was reused."""

    total: int
    """The breaks in the PDF, one fewer than its pages."""


class PageCounts(_Output):
    """How many pages a page step selected, extracted and reused."""

    extracted: int
    """The selected pages extracted in this run."""

    reused: int
    """The selected pages whose saved output was reused."""

    selected: int
    """The pages selected with ``pages``; every page when it is unset."""


class PdfRecord(_Output):
    """The PDF a run processed."""

    bytes: int
    """The PDF's size in bytes."""

    page_count: int
    """The PDF's number of pages."""

    path: str
    """The PDF's path, as given."""

    sha256: str
    """The PDF's SHA-256 hex digest."""


class RunCost(_Output):
    """What a run's model requests cost, from ``cost.jsonl``."""

    accounting: Accounting
    """Confirmed subtotals and outstanding evidence across the output folder."""

    by_step: dict[str, Money]
    """This run's priced requests, summed by step."""

    output_folder_unpriced_requests: int
    """Requests without a known price across all runs in the output folder."""

    output_folder_usd: Money
    """Every priced request recorded in the output folder, from every run."""

    run_usd: Money
    """This run's priced requests."""

    unpriced_requests: int
    """How many of this run's requests have no known price."""


class StepRecord(_Output):
    """What one step of a run did."""

    breaks: BreakCounts | None
    """How many breaks the step judged and reused; ``None`` for a step other than
    page-break verification, and for a page-break verification step that was
    skipped."""

    cost_usd: Money
    """What the step's priced requests in this run cost."""

    ended_at: datetime | None
    """When the step ended (UTC)."""

    error: str | None
    """Why the step failed or stopped, if it did."""

    name: str
    """The step, such as ``survey``."""

    outputs: list[str]
    """The files the step wrote or reused, by name."""

    pages: PageCounts | None
    """How many pages the step selected, extracted and reused; ``None`` for a step
    other than page extraction, and for a page extraction step that was skipped."""

    pdf_transport: PdfTransport | None
    """How the PDF went to the model: ``upload`` or ``request``; ``None`` when no
    request carried it."""

    requests: int
    """How many model requests the step made in this run."""

    started_at: datetime
    """When the step started (UTC)."""

    status: StepStatus
    """How the step ended."""

    unpriced_requests: int
    """Requests in this step for which the cost is unknown."""


class WarningItem(_Output):
    """A user-facing warning the run issued."""

    code: WarningCode
    """The kind of warning."""

    details: dict[str, object]
    """The values the warning is about."""

    message: str
    """The warning's text."""

    step: str | None
    """The step that issued it, or ``None`` when no step was running."""


class RunRecord(_Output):
    """The contents of ``run.json``: one run on one PDF."""

    cost: RunCost
    """What the run's model requests cost."""

    ended_at: datetime | None
    """When the run ended (UTC); ``None`` while it runs."""

    error: str | None
    """Why the run failed, stopped or was interrupted, if it was."""

    pdf: PdfRecord
    """The PDF."""

    pydelity_version: str
    """The pydelity version that ran."""

    review: list[ReviewIssue]
    """The review issues of every step output the run used, reused ones included."""

    run_id: str
    """The run's ID: its start time (UTC) and a random suffix."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    settings: dict[str, object]
    """The resolved settings, which hold no API keys."""

    started_at: datetime
    """When the run started (UTC)."""

    status: RunStatus
    """How the run ended, or ``running``."""

    steps: list[StepRecord]
    """What each step did."""

    warnings: list[WarningItem]
    """The user-facing warnings, in the order they were issued."""


class RunResult(BaseModel):
    """What a run left in its output folder, read back as Python objects.

    A part is ``None``, or an empty ledger, when its file is absent.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    accounting: Accounting
    """Current output folder accounting, also available without ``run.json``."""

    breaks: list[BreakFile]
    """Verdict files, in break order. A run returns its verdicts, none when
    page-break verification was skipped. `pydelity.load` returns the verdict files
    made from the PDF in ``pdf_facts.json`` and from the page files it returns."""

    document: DocumentFile | None
    """The contents of ``document.json``. A run returns the document it assembled or
    reused, and ``None`` when assembly was skipped. `pydelity.load` returns it only
    when it was made from the PDF in ``pdf_facts.json`` and from every page file and
    verdict file it returns."""

    domain: DomainFile | None
    """The contents of ``domain.json``. A run returns the domain projection wrote
    or reused, and ``None`` when the step was skipped or not part of the run.
    `pydelity.load` returns it only when it was made from the ``document.json`` it
    returns, as written, and from the notes it returns, and the coverage report
    describes it."""

    domain_coverage: DomainCoverageFile | None
    """The contents of ``domain_coverage.json``, returned with ``domain`` and only
    when it describes it."""

    facts: PdfFacts | None
    """The contents of ``pdf_facts.json``."""

    ledger: list[LedgerEntry]
    """The lines of ``cost.jsonl``, in order."""

    output_dir: Path
    """The output folder."""

    pages: list[PageFile]
    """Page files, in page order. A run returns every page file that is current after
    it, including those of pages it did not select.
    `pydelity.load` returns the page files made from the PDF in ``pdf_facts.json``,
    and none when the folder has no ``pdf_facts.json``."""

    record: RunRecord | None
    """The contents of ``run.json``."""

    schema_notes: SchemaNotesFile | None
    """The contents of ``schema_notes.json``. A run returns the notes the domain
    schema wrote or reused, and ``None`` when the step was skipped or not part of the
    run. `pydelity.load` returns them only when they were made from the evidence pack
    of the document it returns."""

    survey: PdfSurvey | None
    """The contents of ``pdf_survey.json``."""
