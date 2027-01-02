"""The cost records: ``cost.jsonl`` lines, the estimate and ``max_cost`` checks.

Money is a `decimal.Decimal` in US dollars. In JSON files it is written as a number.
"""

# Standard Library
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum, unique
from typing import Annotated, Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, PrivateAttr

# Package Library
from pydelity.utils.pdf import PdfRange

# Check the initial or revised plan, or the reservation for one model request.
type MaxCostCheck = Literal["plan", "request"]

# A sum of money in US dollars, written as a JSON number.
type Money = Annotated[
    Decimal, PlainSerializer(float, return_type=float, when_used="json")
]


class _Record(BaseModel):
    """Base for the cost records."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class AccountingSummary(_Record):
    """Confirmed responses and separate evidence of possible or missing charges."""

    cost_usd: Money
    """Known subtotal of the confirmed responses, including zero charges."""

    history_incomplete: bool
    """Whether some response history is missing or cannot be verified."""

    missing_cost_usd: Money
    """Previously recorded charges for missing responses, excluded from the subtotal."""

    missing_responses: int
    """How many missing responses can be established from surviving records."""

    missing_unpriced_requests: int
    """Missing responses previously recorded without a known price."""

    requests: int
    """Complete, distinct responses in the ledger."""

    unpriced_requests: int
    """Confirmed responses without a known price."""

    unresolved_attempts: int
    """Possible charges with neither a confirmed response nor a definitive rejection."""


class RunAccounting(AccountingSummary):
    """Attribute one run's responses and outstanding evidence to its steps."""

    by_step: dict[str, AccountingSummary]
    """Amounts and counts for each identifiable step."""


class Accounting(RunAccounting):
    """Output folder accounting, including earlier runs and standalone requests."""

    by_run: dict[str, RunAccounting]
    """Amounts and counts by run ID, with step details within each run."""


@dataclass(frozen=True)
class JobTarget:
    """What a request is about. The base class stands for the whole document.

    Compare targets by value. The properties write the text that people, saved
    files and fingerprints see, and nothing reads that text back.
    """

    @property
    def label(self) -> str | None:
        """The words for logs and errors, which name the page separately."""

        return self.recorded

    @property
    def name(self) -> str | None:
        """The text in request fingerprints and saved proof."""

        return None

    @property
    def page_index(self) -> int | None:
        """The page, or the first of several, that the request is recorded with."""

        return None

    @property
    def recorded(self) -> str | None:
        """The text in ``cost.jsonl``."""

        return self.name


@dataclass(frozen=True)
class BatchTarget(JobTarget):
    """A numbered batch of texts.

    Concurrent batches can share a number, so the hash of the texts tells them
    apart.
    """

    number: int
    texts_sha256: str
    total: int

    @property
    def name(self) -> str:
        """Include the texts, which the number alone does not identify."""

        return f"batch {self.number} of {self.total} {self.texts_sha256}"

    @property
    def recorded(self) -> str:
        """Keep the hash out of the ledger."""

        return f"batch {self.number}"


@dataclass(frozen=True)
class ChainTarget(JobTarget):
    """A chain of pages, or a window of them when ``last`` is set."""

    first: int
    unit: str
    last: int | None = None

    @property
    def name(self) -> str:
        """Add the page indexes of a window to the unit's ID."""

        if self.last is None:
            return self.unit
        return f"{self.unit}, page indexes {self.first} to {self.last}"

    @property
    def page_index(self) -> int:
        """Record the request with its first page."""

        return self.first


@unique
class Growth(Enum):
    """Why a step can need more requests, with the sentence its estimate shows.

    Compare the members. The sentences are only for display.
    """

    BREAK_DISAGREEMENT = (
        "A disagreement between break judgments can require arbitration."
    )
    CHAIN_COUNT = "One break can link several independent chains."
    CHAIN_WINDOWS = "Long chains can split into more windows to fit the context."
    CHANGED_ASSEMBLY = "Changed pages can require new document assembly."
    CHANGED_BREAKS = "A changed page can require new judgments at adjacent breaks."
    CHANGED_SCHEMA = "A changed document can require a new schema or mapping."
    CHANGED_VIEW = (
        "Rechecking a saved supplementary view can change the page "
        "evidence and require a new extraction."
    )
    CHANGED_WINDOW = (
        "A change to one chain window can require a new answer for the next window."
    )
    JOINED_OUTLINE = "Joins or corrections can change the outline request."
    JOINED_PLAIN = "Joined text can require new plain-text batches."
    PDF_TRANSPORT = (
        "A missing upload can require resending the PDF and repeating the request."
    )
    PROJECTION_WINDOWS = (
        "A new or corrected schema or mapping can invalidate saved answers "
        "or split the document into more projection windows."
    )
    REMOVED_PAUSE = (
        "An assembly correction can remove the need for a new answer "
        "and let the run reach this step without pausing."
    )
    SURVEY_PREFIX = "An earlier answer or correction can change later survey requests."
    SURVEY_RANGES = (
        "Requests that exceed the context window can split into page ranges."
    )
    TEXT_FALLBACK = (
        "If the PDF exceeds the context window, the request can run again as text."
    )
    TRANSLATED_PLAIN = (
        "New translations or corrections can require new plain-text batches."
    )
    TRANSLATION_BATCHES = "Changes to the assembled text can add translation batches."


@dataclass(frozen=True)
class Job:
    """One producer's or reviewer's work, identified across the whole run."""

    agent: str
    step: str
    target: JobTarget = JobTarget()


@dataclass(frozen=True)
class PageTarget(JobTarget):
    """One page, or the break after it."""

    index: int

    @property
    def page_index(self) -> int:
        """The page's own index says everything."""

        return self.index


@dataclass(frozen=True)
class ProjectionTarget(JobTarget):
    """One projection window, by its ID."""

    window: str

    @property
    def label(self) -> None:
        """Leave the ID out. The step's own messages say which window it is."""

        return

    @property
    def name(self) -> str:
        """The window's ID is the same everywhere it is recorded."""

        return self.window


@dataclass(frozen=True)
class RangeTarget(JobTarget):
    """The first and last page index of a survey request in page ranges."""

    first: int
    last: int

    @property
    def name(self) -> str:
        """Use the words of the PDF cut from these pages."""

        return PdfRange.range_label(first=self.first, last=self.last)


@dataclass(frozen=True, kw_only=True)
class RequestCost:
    """A first attempt, possibly forecast before its target is known."""

    # A revised estimate can change targets without changing the disclosed
    # amounts or conditions. Admission always uses the job itself as the key.
    expected_usd: Decimal | None
    growth: Growth | None = None
    job: Job | None = field(compare=False)
    deferred: bool = field(compare=False, default=False)


class StepEstimate(_Record):
    """The cost estimate for one step."""

    # A run plans its requests from the reasons and the priced jobs. Public
    # estimates and the confirmation callback receive only the summary.
    _growth: tuple[Growth, ...] = PrivateAttr(default=())
    _work: tuple[RequestCost, ...] = PrivateAttr(default=())

    breaks: int | None
    """How many page breaks the step would judge, for page-break verification;
    ``None`` for the other steps."""

    conditions: list[str]
    """What could add requests to the current plan. Empty for a fixed count."""

    expected_usd: Money | None
    """The likely cost: one request per agent that runs (and per page or break, for
    a step that sends requests about each) with a typical answer; ``None`` when
    unpriced."""

    model: str
    """The model, as ``<provider>:<model-id>``."""

    name: str
    """The step, such as ``survey``."""

    pages: int | None
    """How many pages the step would send requests about, for a page step; ``None``
    for a step that reads the whole PDF at once, such as the survey."""

    planned_requests: int
    """One request plus its allowed check retries for each planned invocation.
    Producers and reviewers count separately. Provider retries are excluded."""

    requests_max: int | None
    """The planned count when no invocations can be added, otherwise ``None``."""

    reused: bool
    """Whether the step definitely needs no model requests."""

    verifier: bool
    """Whether the verifier is enabled for planned or conditional work."""


class CostEstimate(_Record):
    """A run's likely cost, estimated before it spends anything."""

    accounting: Accounting
    """Earlier responses and unresolved charges in the shared output folder."""

    cache_assumptions: list[str]
    """How pending requests count cache reads, writes and retention."""

    expected_usd: Money | None
    """The steps' likely cost; ``None`` when a model is unpriced."""

    max_cost: Money | None
    """The ``max_cost`` setting."""

    over_max_cost: bool
    """Whether pending work needs a spending decision under ``max_cost``.
    The total can exceed the limit or include unknown prior or pending charges."""

    output_folder_unpriced_requests: int
    """Earlier responses with unknown prices, in addition to the known spend."""

    priced: bool
    """Whether every pending request has an estimated price."""

    spent_usd: Money
    """The known subtotal of earlier runs in the output folder."""

    steps: list[StepEstimate]
    """The estimate for each step."""

    warnings: list[str]
    """Problems with the estimate, such as a model with no known price."""


class LedgerEntry(_Record):
    """One model request that returned a response, as a line of ``cost.jsonl``."""

    agent: str
    """The step's agent that made the request: ``surveyor`` for the survey,
    ``extractor`` for page extraction, ``judge`` for page-break verification,
    ``arbiter``, ``joiner``, ``outliner`` or ``simplifier`` for assembly,
    ``translator`` or ``simplifier`` for translation, ``proposer`` or ``mapper`` for
    the domain schema, and ``verifier`` for a verifier's requests in any step."""

    attempt_id: Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")]
    """The unique dispatch identified by this response and its root receipt."""

    cache_read_tokens: int
    """Input tokens read from the provider's prompt cache (included in
    ``input_tokens``)."""

    cache_write_tokens: int
    """Input tokens written to the provider's prompt cache (included in
    ``input_tokens``)."""

    cost_usd: Money | None
    """What the request cost, rounded to 6 decimals; ``None`` when no price is known
    for the model."""

    input_tokens: int
    """All input tokens of the request."""

    model: str
    """The model ID pydelity asked for."""

    output_tokens: int
    """Output tokens, thinking included."""

    page_index: int | None
    """The page the request was about (0-based); for page-break verification, the
    page before the break; ``None`` for a request about the whole PDF, such as the
    survey's."""

    price_source: str | None
    """Where the price came from: ``genai-prices <version>``, ``config`` (prices set in
    ``advanced.models``), or ``None`` when unpriced."""

    provider: str
    """The provider, ``anthropic``, ``google`` or ``openai``."""

    request: int
    """The request's number, from 1, among this run's requests by the same step, page,
    agent and target."""

    response_model: str | None
    """The model name the provider reported, which may carry a date or version."""

    run_id: str
    """The run that made the request."""

    schema_version: str
    """The version of this line's schema, ``"MAJOR.MINOR"``."""

    step: str
    """The step that made the request, such as ``survey``."""

    target: str | None
    """What the request was about within its step and page, when the page does not
    say: for the survey in page ranges, the range's pages, such as ``pages 1 to 2
    (indexes 0 to 1)``; for assembly, the unit ID of a chain's request and of its
    verifier's, followed for a window of the chain's pages by its page indexes, such
    as ``u-p0000-002, page indexes 0 to 2``, and ``batch <n>`` for a batch of plain
    versions or translations; for projection, the window's ID; ``None`` otherwise."""

    timestamp: datetime
    """When the response arrived (UTC)."""


class MaxCostWarning(_Record):
    """The details of a ``max_cost_exceeded`` warning."""

    allowed: bool | None
    """Whether the run was allowed to go over ``max_cost``; ``None`` until decided."""

    check: MaxCostCheck
    """Whether the initial or revised forecast (``plan``) or one reservation
    (``request``) could exceed the limit."""

    max_cost: Money
    """The ``max_cost`` setting."""

    projected_usd: Money | None
    """Prior spend and live holds, including the proposed reservation for a
    request check. A plan check also includes the expected cost of unsent jobs.
    The projection is ``None`` when history is incomplete or a charge is unknown."""

    spent_usd: Money
    """What the output folder's ledger had recorded before the check."""


def caller_estimate(estimate: CostEstimate) -> CostEstimate:
    """Copy an estimate for a caller, without the jobs that only a run needs.

    Parameters
    ----------
    estimate
        The run's estimate.

    Returns
    -------
    CostEstimate
        The copy.
    """

    summary = estimate.model_copy(deep=True)
    for step in summary.steps:
        step._growth = ()
        step._work = ()
    return summary


def conditional_estimate(
    estimate: StepEstimate, growth: Sequence[Growth], *, verify: bool
) -> StepEstimate:
    """Keep the current count and price when later decisions can add work.

    Parameters
    ----------
    estimate
        The step's estimate.
    growth
        Why the step can need more requests.
    verify
        Whether a second model reviews the answers.

    Returns
    -------
    StepEstimate
        A copy with the added reasons, or the same estimate when there are none.
    """

    if not growth:
        return estimate
    reasons = tuple(dict.fromkeys([*estimate._growth, *growth]))
    changed = estimate.model_copy(
        update={
            "conditions": [reason.value for reason in reasons],
            "requests_max": None,
            "reused": False,
            "verifier": verify,
        }
    )
    changed._growth = reasons
    return changed


def is_incomplete(history: AccountingSummary) -> bool:
    """Return whether confirmed responses can leave out charges."""

    return history.history_incomplete or history.unresolved_attempts > 0


def is_uncertain(history: AccountingSummary) -> bool:
    """Return whether a spending limit requires a decision for new work."""

    return is_incomplete(history) or history.unpriced_requests > 0


def planned_growth(estimate: StepEstimate) -> tuple[Growth, ...]:
    """List the reasons that a step can need more requests."""

    return estimate._growth


def planned_work(estimate: StepEstimate) -> tuple[RequestCost, ...]:
    """List the priced first attempts that a step plans."""

    return estimate._work


def with_work(estimate: StepEstimate, work: Sequence[RequestCost]) -> StepEstimate:
    """Keep the priced first attempts with a new estimate.

    Parameters
    ----------
    estimate
        The new estimate.
    work
        The expected cost of each first attempt.

    Returns
    -------
    StepEstimate
        The same estimate with its planned work set.
    """

    estimate._work = tuple(work)
    return estimate
