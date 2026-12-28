"""The cost records: ``cost.jsonl`` lines, the estimate and ``max_cost`` checks.

Money is a `decimal.Decimal` in US dollars. In JSON files it is written as a number.
"""

# Standard Library
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Self

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, PrivateAttr

# Check the initial or revised plan, or the reservation for one model request.
type MaxCostCheck = Literal["plan", "request"]

# A sum of money in US dollars, written as a JSON number.
type Money = Annotated[
    Decimal, PlainSerializer(float, return_type=float, when_used="json")
]


@dataclass(frozen=True)
class _Job:
    """One producer or reviewer invocation within a step."""

    agent: str
    page_index: int | None = None
    target: str | None = None


class _Record(BaseModel):
    """Base for the cost records."""

    model_config = ConfigDict(use_attribute_docstrings=True)


@dataclass(frozen=True, kw_only=True)
class _RequestCost:
    """A first attempt, possibly forecast before its target is known."""

    # A revised estimate can change targets without changing the disclosed
    # amounts or conditions. Admission always uses the job itself as the key.
    expected_usd: Decimal | None
    job: _Job | None = field(compare=False)
    reason: str = ""
    deferred: bool = field(compare=False, default=False)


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

    def _incomplete(self) -> bool:
        """Return whether confirmed responses can leave out charges."""

        return self.history_incomplete or self.unresolved_attempts > 0

    def _uncertain(self) -> bool:
        """Return whether a spending limit requires a decision for new work."""

        return self._incomplete() or self.unpriced_requests > 0


class _RunAccounting(AccountingSummary):
    """Attribute one run's responses and outstanding evidence to its steps."""

    by_step: dict[str, AccountingSummary]
    """Amounts and counts for each identifiable step."""


class Accounting(_RunAccounting):
    """Output folder accounting, including earlier runs and standalone requests."""

    by_run: dict[str, _RunAccounting]
    """Amounts and counts by run ID, with step details within each run."""


class StepEstimate(_Record):
    """The cost estimate for one step."""

    # Execution keeps the priced jobs in the spending grant. Public estimates
    # and the confirmation callback receive only the summary.
    _work: tuple[_RequestCost, ...] = PrivateAttr(default=())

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

    def _conditional(self, *, reasons: list[str], verify: bool) -> Self:
        """Keep the current count and price when later decisions can add work."""

        if not reasons:
            return self
        return self.model_copy(
            update={
                "conditions": list(dict.fromkeys([*self.conditions, *reasons])),
                "requests_max": None,
                "reused": False,
                "verifier": verify,
            }
        )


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
