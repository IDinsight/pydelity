"""Cost estimates and the ``max_cost`` check.

A run could exceed ``max_cost`` when the output folder's recorded spend plus what the
run may still spend is more than ``max_cost``. pydelity checks this before the run
spends anything, using the estimate's expected cost, and before each model request,
using that request's highest possible cost. Each request holds its highest possible
cost until its answer is recorded or it ends without one, and later checks count what
is held, so requests sent at the same time cannot go over ``max_cost`` together. A
model with no known price always fails the check, because its cost cannot be known.

When a check fails, the run logs a warning and asks for a decision, once per run. Yes
lets the rest of the run exceed ``max_cost`` without asking again. No raises
`BudgetExceededError` before anything is sent, and every later check in the run
raises it too, without asking.
"""

# Standard Library
import asyncio
import math

from collections import Counter
from collections.abc import AsyncGenerator, Callable, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Literal

# Third Party Library
from loguru import logger
from pydantic_ai.profiles.openai import openai_model_profile

# Package Library
from pydelity.config.schemas import Config
from pydelity.costs.accounting import _Attempt, _Journal, _reconcile
from pydelity.costs.pricing import price_usage
from pydelity.costs.schemas import (
    Accounting,
    AccountingSummary,
    CostEstimate,
    MaxCostCheck,
    MaxCostWarning,
    StepEstimate,
)
from pydelity.errors import BudgetExceededError, OutputError, PydelityError
from pydelity.pipeline import current as publication
from pydelity.providers.profiles import parse_model
from pydelity.utils.coroutines import run_in_daemon_thread, warn

_BREAK_DISAGREEMENT = "A disagreement between break judgments can require arbitration."
# A split needs two windows that share the page where the chain continues.
_MIN_CHAIN_PAGES_TO_SPLIT = 3
_PDF_TRANSPORT = (
    "A missing upload can require resending the PDF and repeating the request."
)
_TEXT_FALLBACK = (
    "If the PDF exceeds the context window, the request can run again as text."
)
_TRANSLATION_BATCHES = "Changes to the assembled text can add translation batches."

# Characters of prompt text per input token, for the estimate.
PROMPT_CHARS_PER_TOKEN = 4

# Mark estimates and the run summary for display even with progress hidden.
SUMMARY_LOG_KEY = "summary"

# Characters of a page's text layer per output token of its extraction, beyond
# `TYPICAL_PAGE_OUTPUT_TOKENS`, for the estimate. The answer repeats the text with an
# item's fields around it.
TEXT_CHARS_PER_OUTPUT_TOKEN = 2

# The output tokens of a typical page-break verdict, thinking included, for the
# estimate. The judge's and the verifier's verdicts are alike.
TYPICAL_BREAK_OUTPUT_TOKENS = 4_000

# The share of a possible chain's cost that assembly's expected cost counts before
# the verdicts exist, when the estimate sizes one chain across each page break. Most
# breaks join nothing. Six real runs with Anthropic's model had 3 chains in 29
# breaks, and one PDF of mostly running text had 5 chains in 6 breaks.
TYPICAL_CHAIN_BREAK_SHARE = Decimal("0.25")

# The output tokens of a typical chain answer, thinking included, for the estimate.
# Six real runs with Anthropic's model gave 130 to 1,370 tokens a chain.
TYPICAL_CHAIN_OUTPUT_TOKENS = 1_000

# The output tokens of a typical decision on a break whose two judgments differ,
# thinking included, for the estimate. A decision is a page-break verdict, so it is
# set to the same value as one.
TYPICAL_DECISION_OUTPUT_TOKENS = 4_000

# The output tokens of a typical mapping of the document to a schema the user gave or
# edited, thinking included, for the estimate. It is not measured yet. A mapping holds
# a schema path or a reason for each section and for the text before the first
# heading, and a schema path for each unit or box placed on its own.
TYPICAL_MAPPING_OUTPUT_TOKENS = 4_000

# The output tokens of a typical outline, thinking included, for the estimate. Six
# real runs with Anthropic's model gave 200 to 1,480 tokens an outline.
TYPICAL_OUTLINE_OUTPUT_TOKENS = 1_500

# The output tokens of a typical survey answer, thinking included, for the estimate.
TYPICAL_OUTPUT_TOKENS = 8_000

# The characters each page adds to the domain schema's evidence pack beyond its text
# layer, for unit IDs, structure, styled stretches and fills, when the pack is sized
# before ``document.json`` exists. Stretches and fills add a few hundred to a few
# thousand characters on a typical page.
# Allow for outline reasons, box paths, readings and cell links.
TYPICAL_PACK_CHARS_PER_PAGE = 6_200

# The output tokens of a typical page extraction, thinking included, before the
# page's text is counted, for the estimate.
# Include a short reading and its source coordinates.
TYPICAL_PAGE_OUTPUT_TOKENS = 4_100

# The input tokens of a typical PDF page in assembly's outline request, for the
# expected cost. Six real runs with Anthropic's model gave about 1,900 to 6,100
# tokens a page, 2,700 on average. The expected cost uses the provider's
# `pdf_tokens_per_page` instead when that is lower.
TYPICAL_PDF_TOKENS_PER_PAGE = 3_000

# The output tokens of a typical batch of plain versions, thinking included, for the
# estimate of assembly and of translation. Most texts need no change and are
# answered with null. Six real runs of assembly with Anthropic's model gave 70 to
# 1,850 tokens a batch.
TYPICAL_PLAIN_OUTPUT_TOKENS = 1_500

# The output tokens of a typical domain schema proposal, thinking included, for the
# estimate. It is not measured yet. A proposal holds the whole schema and a place for
# each section.
TYPICAL_PROPOSAL_OUTPUT_TOKENS = 16_000

# The output tokens of a typical verdict on the survey, thinking included, for the
# estimate: three quarters of a typical survey answer, as for a page.
TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS = 6_000

# The output tokens of a typical batch of translations, thinking included, for the
# estimate. It is not measured yet. A batch's answer gives each of its texts again in
# the other language, so it is set to the same value as a survey answer.
TYPICAL_TRANSLATION_OUTPUT_TOKENS = 8_000

# The output tokens of a typical verdict on a page, thinking included, for the
# estimate.
TYPICAL_VERDICT_OUTPUT_TOKENS = 3_000

# The output tokens of a window answer beyond one per printed character of the window,
# thinking included, for the estimate. An answer repeats the window's printed text
# inside the schema's structure, with the places each value cites. On 11 real
# documents, windows over 10,000 printed characters took from 0.33 to 1.8 output
# tokens per printed character, and small windows more, since an answer's structure
# costs tokens whatever its text.
# Include several support references with pointers and source details.
TYPICAL_WINDOW_OUTPUT_TOKENS = 1_150

# Returns whether a run may exceed max_cost, given the warning's details.
type OverMaxCostDecision = Callable[[MaxCostWarning], bool]


def _assembly_conditions(
    *,
    chains: Sequence["AssemblyRequestSize"],
    changing_links: bool,
    outline: bool,
    plain_text: bool,
) -> list[str]:
    """Describe how break decisions and joined units can change later requests."""

    conditions = []
    if changing_links:
        conditions.append("One break can link several independent chains.")
    if changing_links or any(
        chain.images >= _MIN_CHAIN_PAGES_TO_SPLIT for chain in chains
    ):
        conditions.append("Long chains can split into more windows to fit the context.")
    if changing_links or chains:
        if outline:
            conditions.append("Joins or corrections can change the outline request.")
        if plain_text:
            conditions.append("Joined text can require new plain-text batches.")
    if outline:
        conditions.extend([_PDF_TRANSPORT, _TEXT_FALLBACK])
    return conditions


def _cache_assumptions(sending: Sequence[StepEstimate]) -> list[str]:
    """Describe pricing assumptions for planned and conditional requests."""

    if not sending:
        return []
    notes = []
    models = dict.fromkeys(step.model for step in sending if step.name != "schema")
    for model in models:
        retention = _cache_retention(model)
        if retention is None:
            notes.append(f"{model} uses ordinary input prices for new text and images.")
        else:
            notes.append(
                f"{model} assumes cold cache writes through the prompt marker "
                f"with {retention} retention. An unset write rate uses the input rate."
            )
    if any(step.name == "schema" for step in sending):
        notes.append("The rough domain schema estimate uses ordinary input prices.")
    if any(step.name == "projection" for step in sending):
        notes.append(
            "Projection assumes cache reads only after the first concurrent "
            "requests for each shared prefix, separately for answers and reviews."
        )
    notes.append(
        "No other read discount is assumed. Cache hits and retention can vary. "
        "Costs assume one attempt per invocation. Each producer and reviewer "
        "has its own check retries. Counts exclude provider retries."
    )
    return notes


def _cache_retention(model: str) -> str | None:
    """Return the assumed retention for the explicit cache points we send."""

    choice = parse_model(model)
    if choice.provider == "anthropic":
        return "5-minute"
    if choice.provider == "openai" and openai_model_profile(choice.model_id).get(
        "openai_supports_prompt_cache_breakpoints", False
    ):
        return "30-minute"
    return None


def _conditional_schema(schema: StepEstimate, *, config: Config) -> StepEstimate:
    """Allow for a changed document invalidating a saved proposal or mapping."""

    return schema._conditional(
        reasons=[
            "A changed document can require a new schema or mapping.",
            _PDF_TRANSPORT,
            _TEXT_FALLBACK,
        ],
        verify=config.verify_schema,
    )


def _dependent_estimates(
    *, config: Config, steps: Sequence[StepEstimate]
) -> list[StepEstimate]:
    """Mark work that depends on preliminary results in this run.

    An independent break judgment can change an otherwise reusable document.
    Schema and projection use its source text, so translation corrections do
    not invalidate either one.
    """

    planned = {step.name: step for step in steps}
    extraction = planned.get("extraction")
    breaks = planned.get("page_breaks")
    assembly = planned.get("assembly")
    if extraction and extraction.conditions and breaks:
        breaks = breaks._conditional(
            reasons=["A changed page can require new judgments at adjacent breaks."],
            verify=config.verify_page_breaks,
        )
        planned["page_breaks"] = breaks

    reasons = []
    if breaks and breaks.verifier:
        reasons.append(_BREAK_DISAGREEMENT)
    if extraction and extraction.conditions:
        reasons.append("Changed pages can require new document assembly.")
    if assembly and reasons:
        reasons.extend(
            _assembly_conditions(
                chains=(),
                changing_links=breaks is not None,
                outline=True,
                plain_text=config.plain_text,
            )
        )
        assembly = assembly._conditional(reasons=reasons, verify=config.verify_assembly)
        planned["assembly"] = assembly
        if translation := planned.get("translation"):
            planned["translation"] = translation._conditional(
                reasons=[_TRANSLATION_BATCHES], verify=config.verify_translation
            )

    schema = planned.get("schema")
    if schema and assembly and assembly.conditions:
        schema = _conditional_schema(schema, config=config)
        planned["schema"] = schema
    projection = planned.get("projection")
    if projection and schema and not schema.reused:
        planned["projection"] = projection._conditional(
            reasons=[
                "A new or corrected schema or mapping can invalidate saved answers "
                "or split the document into more projection windows."
            ],
            verify=config.verify_projection,
        )
    return list(planned.values())


def _format_accounting(group: AccountingSummary | None, *, folder: bool = False) -> str:
    """Identify an incomplete subtotal even when the ledger has no rows."""

    if group is None:
        return "no requests"
    if not group._incomplete():
        return format_usd(
            group.cost_usd,
            requests=None if folder else group.requests,
            unpriced=group.unpriced_requests,
        )

    amount = format_usd(group.cost_usd, unpriced=group.unpriced_requests)
    parts = [
        f"known subtotal {amount}",
        f"{group.requests} confirmed response{'' if group.requests == 1 else 's'}",
    ]
    if group.unresolved_attempts:
        count = group.unresolved_attempts
        parts.append(f"{count} unresolved attempt{'' if count == 1 else 's'}")
    if group.history_incomplete:
        parts.append("incomplete history")
    if group.missing_responses:
        count = group.missing_responses
        parts.append(f"{count} missing response{'' if count == 1 else 's'}")
    if (
        group.missing_responses
        or group.missing_cost_usd
        or group.missing_unpriced_requests
    ):
        parts.append(_missing_charges(group))
    return ", ".join(parts)


def _log_revision(estimate: StepEstimate, *, reason: str) -> None:
    """Show the forecast for the named work, excluding requests already sent."""

    amount = estimate.expected_usd
    count = estimate.planned_requests
    logger.bind(**{SUMMARY_LOG_KEY: True}).info(
        "{reason}. Now planning {count} {noun} to {model}{review}{status}. "
        "Expected cost {cost}.",
        cost="unknown" if amount is None else f"about {format_usd(amount)}",
        count=count,
        model=estimate.model,
        noun="request" if count == 1 else "requests",
        reason=reason,
        review=" including review" if estimate.verifier else "",
        status=", conditional" if estimate.conditions else "",
    )


def _missing_charges(group: AccountingSummary) -> str:
    """Keep the recorded precision of evidence excluded from confirmed spend."""

    evidence = []
    if (
        group.missing_cost_usd
        or group.missing_responses > group.missing_unpriced_requests
    ):
        evidence.append(f"${group.missing_cost_usd:,.6f} previously recorded")
    if group.missing_unpriced_requests:
        evidence.append(f"{group.missing_unpriced_requests} without a known price")
    return f"{' and '.join(evidence)} for missing responses (excluded from subtotal)"


def _over_message(
    *, max_cost: Decimal, projected: Decimal | None, spent: Decimal
) -> str:
    """Write the ``max_cost_exceeded`` warning.

    Parameters
    ----------
    max_cost
        The ``max_cost`` setting.
    projected
        The projected spend, or ``None`` when any charge is unknown.
    spent
        What the output folder has recorded so far.

    Returns
    -------
    str
        The warning's text.
    """

    if projected is None:
        return (
            f"max_cost is {format_usd(max_cost)}. A previous or pending charge is "
            "unknown, so the total cannot be checked against this limit."
        )
    return (
        f"This run could go over max_cost: {format_usd(spent)} already spent in the "
        f"output folder plus what this run may still spend makes "
        f"{format_usd(projected)}, over max_cost {format_usd(max_cost)}"
    )


def _price(  # noqa: PLR0913 - expected usage and cache policy
    *,
    cache_read_tokens: int = 0,
    cold: bool = True,
    config: Config,
    input_tokens: int,
    model: str,
    output_tokens: int,
    uncached_tokens: int = 0,
) -> Decimal | None:
    """Price one request's token counts.

    Parameters
    ----------
    cache_read_tokens
        The request's input tokens read from the prompt cache, counted in
        `input_tokens` too.
    cold
        Count new input through the cache point as a write when supported.
    config
        The run's settings, for any price overrides.
    input_tokens
        The request's input tokens, cache reads included.
    model
        The model, as ``<provider>:<model-id>``.
    output_tokens
        The answer's output tokens.
    uncached_tokens
        Input after the cache marker, charged at the ordinary rate.

    Returns
    -------
    Decimal | None
        The cost in US dollars, or ``None`` when no price is known for the model.
    """

    writes = cold and _cache_retention(model) is not None
    return price_usage(
        cache_read_tokens=cache_read_tokens,
        cache_write_tokens=input_tokens - cache_read_tokens - uncached_tokens
        if writes
        else 0,
        input_tokens=input_tokens,
        model=model,
        output_tokens=output_tokens,
        overrides=config.advanced.models,
    )


def _projection(
    history: Accounting, *, pending: Decimal | None, reserved: Decimal = Decimal(0)
) -> Decimal | None:
    """Project spend only when both the earlier and pending charges are known."""

    if history._uncertain() or pending is None:
        return None
    return history.cost_usd + reserved + pending


def _share_of(cost: Decimal | None, share: Decimal) -> Decimal | None:
    """Take a share of a cost, unless the cost is unknown.

    Parameters
    ----------
    cost
        The cost, or ``None`` when no price is known.
    share
        The share to take, such as ``Decimal("0.25")``.

    Returns
    -------
    Decimal | None
        The share of the cost, or ``None`` when the cost is ``None``.

    Examples
    --------
    >>> _share_of(Decimal("2.00"), Decimal("0.25"))
    Decimal('0.5000')
    >>> _share_of(None, Decimal("0.25")) is None
    True
    """

    return None if cost is None else cost * share


def _step_estimate(  # noqa: PLR0913 - the step, its pending work and its settings
    *,
    breaks: int | None = None,
    check_retries: int,
    conditions: list[str],
    expected: Sequence[Decimal | None],
    model: str,
    name: str,
    pages: int | None = None,
    verify: bool,
) -> StepEstimate:
    """Count each priced or unpriced first attempt with its own check retries."""

    planned = len(expected) * (1 + check_retries)
    return StepEstimate(
        breaks=breaks,
        conditions=[],
        expected_usd=_sum_or_none(expected),
        model=model,
        name=name,
        pages=pages,
        planned_requests=planned,
        requests_max=planned,
        reused=planned == 0,
        verifier=verify and planned > 0,
    )._conditional(reasons=conditions, verify=verify)


def _stopped_error(max_cost: Decimal) -> BudgetExceededError:
    """Make the error that stops a run whose spend may not exceed ``max_cost``.

    Parameters
    ----------
    max_cost
        The ``max_cost`` setting.

    Returns
    -------
    BudgetExceededError
        The error, saying how to continue.
    """

    return BudgetExceededError(
        f"Stopped before spending more: this run could go over max_cost "
        f"({format_usd(max_cost)}). To continue, raise max_cost, pass --yes on the "
        "command line, or call with allow_over_max_cost=True."
    )._for_display()


def _sum_or_none(costs: Sequence[Decimal | None]) -> Decimal | None:
    """Add costs, unless one is unknown.

    Parameters
    ----------
    costs
        The costs; ``None`` where no price is known.

    Returns
    -------
    Decimal | None
        Their sum, or ``None`` when any is ``None``.
    """

    if any(cost is None for cost in costs):
        return None
    return sum((cost for cost in costs if cost is not None), Decimal(0))


def _unpriced_message(model: str) -> str:
    """Write the warning for a model with no known price.

    Parameters
    ----------
    model
        The model, as ``<provider>:<model-id>``.

    Returns
    -------
    str
        The warning's text, saying how to set a price.
    """

    return (
        f"No price is known for {model} in the estimate. Set prices under "
        f'advanced.models."{model}" to price its requests.'
    )


@dataclass(frozen=True)
class AssemblyRequestSize:
    """How large a request of assembly, translation or the domain schema is.

    It is for their estimates.

    Attributes
    ----------
    answered
        Whether the answer is saved, so only the verifier's request is needed.
    chars
        The request's instructions, text parts and answer format, in characters,
        without the images and the PDF.
    images
        How many page images the request carries: two for a decision, one per page
        for a chain, none for the outline or a batch of plain versions or
        translations.
    pdf_pages
        How many pages of the PDF the request carries: every page for the outline and
        the domain schema's requests, none for the other requests.
    review_chars
        Characters in the saved answer and failures shown to the verifier.
    """

    answered: bool
    chars: int
    images: int
    pdf_pages: int
    review_chars: int | None = None

    def review_tokens(self, typical: int) -> int:
        """Use the saved review text when available."""
        if self.review_chars is None:
            return typical
        return math.ceil(self.review_chars / PROMPT_CHARS_PER_TOKEN)


@dataclass(frozen=True)
class BreakRequestSize:
    """How large one break's request is, for the page-break verification estimate.

    Attributes
    ----------
    chars
        The request's instructions, both pages' details and the verdict format, in
        characters, without the images. The judge and the verifier send the same
        request.
    judge
        Whether the break needs the judge's request. ``False`` when its verdict file
        keeps the judge's verdict and only the verifier's request is needed.
    """

    chars: int
    judge: bool


@dataclass(frozen=True)
class PageRequestSize:
    """How large one page's requests are, for the page extraction estimate.

    Attributes
    ----------
    extractor_chars
        The extraction model's instructions, the page's details, the neighboring
        pages' labels and the answer format, in characters, without the images.
    images
        Count of shared images for the target, available neighbors and any
        supplementary view. Review adds one expected marked sheet.
    text_chars
        The page's measured text-layer characters, which an answer's text roughly
        matches.
    verifier_chars
        The verifier's instructions, the page's details, the neighboring pages'
        labels and the verdict format, in characters, without the images and the
        answer it reviews.
    marked_chars
        The legend and sheet labels sent after the cache marker.
    """

    extractor_chars: int
    images: int
    text_chars: int
    verifier_chars: int
    marked_chars: int = 0


class SpendDeclinedError(PydelityError):
    """The user chose not to start spending on model requests."""


class SpendGuard:
    """Enforce ``max_cost`` for one run, asking for a decision at most once.

    Each model request holds its highest possible cost while it runs, so
    requests sent at the same time are checked together.

    Parameters
    ----------
    decide
        Returns whether the run may exceed ``max_cost``. It runs on a daemon thread,
        off the event loop, because it may wait for an answer on the terminal.
    ledger_path
        The output folder's ``cost.jsonl``. Its total, from every run, counts
        toward ``max_cost``.
    max_cost
        The ``max_cost`` setting. ``None`` turns the checks off.

    Attributes
    ----------
    allowed
        Whether the run may exceed ``max_cost``, after a yes decision.
    warnings
        The ``max_cost_exceeded`` warnings so far, with their decisions.
    """

    def __init__(
        self,
        *,
        decide: OverMaxCostDecision,
        ledger_path: Path,
        max_cost: Decimal | None,
    ) -> None:
        """Set up the guard for one run."""

        self._decide = decide
        self._declined = False
        self._ledger_path = ledger_path
        self._lock = asyncio.Lock()
        self._journal = _Journal(ledger_path=ledger_path, lock=self._lock)
        self._max_cost = max_cost
        self._reserved = Decimal(0)
        self._unpriced: set[str] = set()
        self.allowed = False
        self.warnings: list[MaxCostWarning] = []

    def _check_admission(self, path: Path) -> None:
        """Confirm the reservation still belongs to an allowed dispatch."""

        if path != self._ledger_path:
            raise OutputError(
                "The request and guard require the same ledger."
            )._for_display()
        if self._declined and self._max_cost is not None:
            raise _stopped_error(self._max_cost)

    @asynccontextmanager
    async def _dispatch(
        self,
        *,
        check: Callable[[], None],
        run_id: str,
        step: str,
        upper_bound_usd: Decimal | None,
    ) -> AsyncGenerator[_Attempt]:
        """Recheck any settlement between the initial reservation and dispatch."""

        async with self.reserve(upper_bound_usd):
            # Give queued requests a chance to reserve before any of them
            # sends. A denial can then stop the whole group without a charge.
            prior = self._journal._last
            async with self._lock:
                if (
                    prior is not self._journal._last
                    and self._max_cost is not None
                    and not self.allowed
                ):
                    # The outstanding holds already include this request.
                    await self._pass_or_ask(
                        check="request",
                        max_cost=self._max_cost,
                        upper_bound_usd=Decimal(0),
                    )
                attempt = await self._journal._register(
                    check=check, run_id=run_id, step=step
                )
            try:
                yield attempt
            finally:
                self._journal._live.discard(attempt.attempt_id)
                if self._journal._unresolved(attempt):
                    warn(
                        "Spend history is incomplete. A request ended without a "
                        "confirmed response or rejection.",
                        code="incomplete_accounting",
                        details={"unresolved_attempts": 1},
                    )

    async def _pass_or_ask(
        self, *, check: MaxCostCheck, max_cost: Decimal, upper_bound_usd: Decimal | None
    ) -> None:
        """Pass when the spend stays within ``max_cost``; otherwise warn and ask.

        Call it while holding the lock, so only one question is asked.

        Parameters
        ----------
        check
            ``plan`` before the run spends anything, or ``request`` before a request.
        max_cost
            The ``max_cost`` setting.
        upper_bound_usd
            The run's expected cost (``plan``) or the request's maximum
            (``request``); ``None`` when no price is known for the model.

        Raises
        ------
        BudgetExceededError
            If the spend could exceed ``max_cost`` and the decision is no, or an
            earlier decision in the run was no.
        """

        if self._declined:
            raise _stopped_error(max_cost)
        state, ledger = await asyncio.to_thread(
            _reconcile, ledger_path=self._ledger_path, repair=False
        )
        history = state._accounting(ledger, live=frozenset(self._journal._live))
        spent = history.cost_usd
        projected = _projection(
            history, pending=upper_bound_usd, reserved=self._reserved
        )
        if projected is not None and projected <= max_cost:
            return

        message = _over_message(max_cost=max_cost, projected=projected, spent=spent)
        warning = MaxCostWarning(
            allowed=None,
            check=check,
            max_cost=max_cost,
            projected_usd=projected,
            spent_usd=spent,
        )
        issued = warn(
            message,
            code="max_cost_exceeded",
            details=warning.model_dump(mode="json"),
        )
        # A canceled prompt must not allow another waiting request to ask again.
        self._declined = True
        allowed = await run_in_daemon_thread(lambda: self._decide(warning))
        issued.details["allowed"] = allowed
        self.warnings.append(warning.model_copy(update={"allowed": allowed}))
        if not allowed:
            raise _stopped_error(max_cost)
        await asyncio.to_thread(publication._preflight)
        self._declined = False
        self.allowed = True

    async def check(
        self, *, check: MaxCostCheck, upper_bound_usd: Decimal | None
    ) -> None:
        """Check that spending ``upper_bound_usd`` more stays within ``max_cost``.

        The output folder's recorded spend and the costs held by requests still
        running count too. Checks run one at a time, so concurrent checks ask for a
        decision only once.

        Parameters
        ----------
        check
            ``plan`` before the run spends anything, or ``request`` before a request.
        upper_bound_usd
            The run's expected cost (``plan``) or the request's maximum
            (``request``); ``None`` when no price is known for the model.

        Raises
        ------
        BudgetExceededError
            If the check fails and the decision is no.
        """

        if self._max_cost is None or self.allowed:
            return
        async with self._lock:
            if not self.allowed:
                await self._pass_or_ask(
                    check=check,
                    max_cost=self._max_cost,
                    upper_bound_usd=upper_bound_usd,
                )

    @asynccontextmanager
    async def reserve(self, upper_bound_usd: Decimal | None) -> AsyncGenerator[None]:
        """Check one model request and hold its highest cost while it runs.

        Use it in an ``async with`` block around sending the request and recording
        its answer. The cost is released when the block ends, also with an error or
        when the request is canceled.

        Parameters
        ----------
        upper_bound_usd
            The most the request can cost; ``None`` when no price is known for the
            model.

        Yields
        ------
        None
            Nothing; the cost is held while the block runs.

        Raises
        ------
        BudgetExceededError
            If the request could take the spend over ``max_cost`` and the decision is
            no; nothing is held.
        """

        async with self._lock:
            if self._max_cost is not None and not self.allowed:
                await self._pass_or_ask(
                    check="request",
                    max_cost=self._max_cost,
                    upper_bound_usd=upper_bound_usd,
                )
            held = upper_bound_usd or Decimal(0)
            self._reserved += held
        try:
            yield
        finally:
            self._reserved -= held

    def warn_unpriced(self, *, message: str, model: str) -> None:
        """Issue one warning per model across the estimate and its responses."""

        if model not in self._unpriced:
            self._unpriced.add(model)
            warn(message, code="unpriced_model", details={"model": model})


@dataclass(frozen=True)
class WindowRequestSize:
    """How large one projection window's requests are, for projection's estimate.

    Attributes
    ----------
    answered
        Whether the window's answer is saved, so only the verifier's request is
        needed.
    own_chars
        The window's text, in characters.
    printed_chars
        The printed characters of the window's units, which an answer's text roughly
        matches.
    shared_chars
        The part of the request every window sends alike, the projector's
        instructions with the answer form and the answer format, in characters.
    prompt_sha256
        Hash of the projector's shared prefix once the prompt exists.
    review_chars
        The saved answer and its checks, in characters, for a review-only request.
    verification_fingerprint
        Hash of the verifier's shared prefix once the prompt exists.
    verifier_chars
        The verifier's instructions and verdict format, in characters. Early
        estimates use the projector's length when these are unknown.
    """

    answered: bool
    own_chars: int
    printed_chars: int
    shared_chars: int
    prompt_sha256: str | None = None
    review_chars: int | None = None
    verification_fingerprint: str | None = None
    verifier_chars: int | None = None


def estimate_assembly(  # noqa: PLR0913 - the sizes of each kind of request
    *,
    chains: Sequence[AssemblyRequestSize] = (),
    config: Config,
    decisions: Sequence[AssemblyRequestSize] = (),
    outline: AssemblyRequestSize | None = None,
    outline_may_change: bool = False,
    plain: Sequence[AssemblyRequestSize] = (),
    possible_chains: Sequence[AssemblyRequestSize] = (),
    possible_decisions: int = 0,
) -> StepEstimate:
    """Estimate the pending assembly requests from the available inputs.

    Each request's input tokens are its size divided by `PROMPT_CHARS_PER_TOKEN`,
    plus the provider's tokens per image for each of its page images, plus
    `TYPICAL_PDF_TOKENS_PER_PAGE` for each page of the PDF it carries, or the
    provider's ``pdf_tokens_per_page`` when that is lower. The expected cost is one
    arbiter request per decision with
    `TYPICAL_DECISION_OUTPUT_TOKENS` of output, one joiner request per chain with
    `TYPICAL_CHAIN_OUTPUT_TOKENS`, `TYPICAL_CHAIN_BREAK_SHARE` of one joiner
    request per possible chain, one outliner request with
    `TYPICAL_OUTLINE_OUTPUT_TOKENS`, and one simplifier request per batch of plain
    versions with `TYPICAL_PLAIN_OUTPUT_TOKENS`, leaving out the requests whose
    answer is saved. While assembly's verifier is on, each request also has one
    verifier request, which sends the same request with the answer added and gives
    a verdict as long as the answer; a possible chain's verifier request counts at
    the same share as its request. New input assumes a cold write when the
    provider supports explicit caching. Before the verdicts exist, the estimate
    uses one possible chain per break. A disagreement adds a decision only once
    the judgments differ.

    Parameters
    ----------
    chains
        The size of each chain's request, for the chains with no answer to reuse
        or one to review.
    config
        The run's settings.
    decisions
        The size of each decision's request, for the breaks whose two judgments
        differ and whose decision has no answer to reuse or one to review.
    outline
        The size of the outline's request, or ``None`` when no outline is to be
        asked for or reviewed.
    outline_may_change
        Whether a join can still change the set of headings.
    plain
        The size of each batch of plain versions to ask for or review, none while
        ``plain_text`` is off.
    possible_chains
        The size of each chain request that could be made before the verdicts
        exist, one per break, counted at `TYPICAL_CHAIN_BREAK_SHARE` in the expected
        cost and in full in the request count.
    possible_decisions
        How many breaks could need a decision after independent review.

    Returns
    -------
    StepEstimate
        The step's expected cost and request count; reused when no decision, chain,
        possible chain, outline or plain version is to be asked for or reviewed.
    """

    choice = config.assembly_model
    model = choice.setting
    settings = config.advanced.assembly
    longest = settings.max_output_tokens
    verify = config.verify_assembly
    typical_pdf = min(TYPICAL_PDF_TOKENS_PER_PAGE, choice.profile.pdf_tokens_per_page)

    def input_tokens(size: AssemblyRequestSize) -> int:
        """Count a request's input tokens: its text, page images and PDF pages."""

        return (
            math.ceil(size.chars / PROMPT_CHARS_PER_TOKEN)
            + size.images * choice.profile.image_tokens
            + size.pdf_pages * typical_pdf
        )

    outlines = [] if outline is None else [outline]

    whole = Decimal(1)
    expected: list[Decimal | None] = []
    for sizes, typical, share in (
        (decisions, TYPICAL_DECISION_OUTPUT_TOKENS, whole),
        (chains, TYPICAL_CHAIN_OUTPUT_TOKENS, whole),
        (possible_chains, TYPICAL_CHAIN_OUTPUT_TOKENS, TYPICAL_CHAIN_BREAK_SHARE),
        (outlines, TYPICAL_OUTLINE_OUTPUT_TOKENS, whole),
        (plain, TYPICAL_PLAIN_OUTPUT_TOKENS, whole),
    ):
        answer = min(longest, typical)
        for size in sizes:
            request = input_tokens(size)
            if not size.answered:
                expected.append(
                    _share_of(
                        _price(
                            config=config,
                            input_tokens=request,
                            model=model,
                            output_tokens=answer,
                        ),
                        share,
                    )
                )
            if verify:
                expected.append(
                    _share_of(
                        _price(
                            config=config,
                            input_tokens=request + size.review_tokens(answer),
                            model=model,
                            output_tokens=answer,
                        ),
                        share,
                    )
                )
    conditions = _assembly_conditions(
        chains=chains,
        changing_links=bool(decisions or possible_decisions or possible_chains),
        outline=outline is not None or outline_may_change,
        plain_text=config.plain_text,
    )
    if possible_decisions:
        conditions.append(_BREAK_DISAGREEMENT)
    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=conditions,
        expected=expected,
        model=model,
        name="assembly",
        verify=verify,
    )


def estimate_extraction(
    *, config: Config, pages: Sequence[PageRequestSize]
) -> StepEstimate:
    """Estimate what page extraction will cost, before anything is spent.

    Each page's input tokens are its request size divided by
    `PROMPT_CHARS_PER_TOKEN`, plus the provider's tokens per image for each page image
    its requests carry, the neighboring pages' included. The expected cost
    is one extractor request, whose answer is `TYPICAL_PAGE_OUTPUT_TOKENS` plus the
    page's text-layer characters divided by `TEXT_CHARS_PER_OUTPUT_TOKEN`, and, when
    page extraction's verifier is on, one verifier request, which reads that answer,
    a legend and one marked copy and gives `TYPICAL_VERDICT_OUTPUT_TOKENS`.
    New input assumes a cold write when the provider supports explicit caching.
    The request count is the first
    request and every check retry of each agent that runs.

    Parameters
    ----------
    config
        The run's settings.
    pages
        The size of each page's requests, for the pages to extract.

    Returns
    -------
    StepEstimate
        The step's expected cost and request count; reused when no page is to be
        extracted.
    """

    model = config.extraction_model.setting
    settings = config.advanced.extraction
    longest = settings.max_output_tokens
    image_tokens = config.extraction_model.profile.image_tokens
    verify = config.verify_extraction

    expected: list[Decimal | None] = []
    for page in pages:
        extractor_input = (
            math.ceil(page.extractor_chars / PROMPT_CHARS_PER_TOKEN)
            + page.images * image_tokens
        )
        answer = min(
            longest,
            TYPICAL_PAGE_OUTPUT_TOKENS
            + math.ceil(page.text_chars / TEXT_CHARS_PER_OUTPUT_TOKEN),
        )
        expected.append(
            _price(
                config=config,
                input_tokens=extractor_input,
                model=model,
                output_tokens=answer,
            )
        )
        if not verify:
            continue

        marked = math.ceil(page.marked_chars / PROMPT_CHARS_PER_TOKEN) + image_tokens
        verifier_input = (
            math.ceil(page.verifier_chars / PROMPT_CHARS_PER_TOKEN)
            + page.images * image_tokens
            + marked
        )
        expected.append(
            _price(
                config=config,
                input_tokens=verifier_input + answer,
                model=model,
                output_tokens=min(longest, TYPICAL_VERDICT_OUTPUT_TOKENS),
                uncached_tokens=marked,
            )
        )

    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=[],
        expected=expected,
        model=model,
        name="extraction",
        pages=len(pages),
        verify=verify,
    )


def estimate_page_breaks(
    *, breaks: Sequence[BreakRequestSize], config: Config
) -> StepEstimate:
    """Estimate what page-break verification will cost, before anything is spent.

    Each break's input tokens are its request size divided by
    `PROMPT_CHARS_PER_TOKEN`, plus the provider's tokens per image for each of its
    two page images. The expected cost is one judge request for each break that
    needs the judge and, when page-break verification's verifier is on, one
    verifier request, the same request sent again, each with
    `TYPICAL_BREAK_OUTPUT_TOKENS` of output. New input assumes a cold write
    when the provider supports explicit caching. The request count is the first
    request and every check retry of each agent that runs.

    Parameters
    ----------
    breaks
        The size of each break's request, for the breaks the models would judge.
        A break with a page that has no content items needs no request and is not
        among them.
    config
        The run's settings.

    Returns
    -------
    StepEstimate
        The step's expected cost and request count; reused when no break is to be
        judged.
    """

    choice = config.page_breaks_model
    model = choice.setting
    settings = config.advanced.page_breaks
    longest = settings.max_output_tokens
    image_tokens = 2 * choice.profile.image_tokens
    verify = config.verify_page_breaks

    expected: list[Decimal | None] = []
    for size in breaks:
        input_tokens = math.ceil(size.chars / PROMPT_CHARS_PER_TOKEN) + image_tokens
        # Each agent that runs sends the same request, with its own retries. A break
        # whose verdict file keeps the judge's verdict runs the verifier alone.
        agents = int(size.judge) + int(verify)
        expected += agents * [
            _price(
                config=config,
                input_tokens=input_tokens,
                model=model,
                output_tokens=min(longest, TYPICAL_BREAK_OUTPUT_TOKENS),
            )
        ]

    return _step_estimate(
        breaks=len(breaks),
        check_retries=settings.check_retries,
        conditions=[],
        expected=expected,
        model=model,
        name="page_breaks",
        verify=verify,
    )


def estimate_projection(
    *, config: Config, windows: Sequence[WindowRequestSize]
) -> StepEstimate:
    """Estimate what projection will cost, before anything is spent.

    Each request's input tokens are its characters divided by
    `PROMPT_CHARS_PER_TOKEN`. The expected cost is one projector request per window
    whose answer is not saved. Each distinct prefix pays for a cold start
    through the first concurrent group. Only later requests with that prefix
    assume a read. Answers and verifier requests have separate prefixes.
    The verifier reads the saved answer and its checks when available.

    The output is one token per printed character of the window plus
    `TYPICAL_WINDOW_OUTPUT_TOKENS`, up to ``max_output_tokens``.
    Each pending request counts once plus its allowed check retries.

    Parameters
    ----------
    config
        The run's settings, with projection's model and settings.
    windows
        The size of each window to ask for its answer, or whose saved answer the
        verifier is to review, in the order they are sent.

    Returns
    -------
    StepEstimate
        The step's expected cost and request count; reused when nothing is to be
        sent.
    """

    model = config.projection_model.setting
    settings = config.advanced.projection
    verify = config.verify_projection
    expected: list[Decimal | None] = []
    prefixes: Counter[tuple[bool, str | None, int]] = Counter()
    for window in windows:
        own = math.ceil(window.own_chars / PROMPT_CHARS_PER_TOKEN)
        answer = min(
            settings.max_output_tokens,
            window.printed_chars + TYPICAL_WINDOW_OUTPUT_TOKENS,
        )
        for review in (False, True):
            if (review and not verify) or (not review and window.answered):
                continue
            chars = window.shared_chars
            digest = window.prompt_sha256
            extra = 0
            if review:
                chars = window.verifier_chars or chars
                digest = window.verification_fingerprint
                extra = (
                    answer
                    if window.review_chars is None
                    else math.ceil(window.review_chars / PROMPT_CHARS_PER_TOKEN)
                )

            # Before the schema exists every window in one estimate uses the
            # same assumed form. Once built, equal lengths alone prove nothing.
            key = (review, digest, chars)
            shared = math.ceil(chars / PROMPT_CHARS_PER_TOKEN)
            warm = prefixes[key] >= settings.concurrent_requests
            prefixes[key] += 1
            expected.append(
                _price(
                    cache_read_tokens=shared if warm else 0,
                    config=config,
                    input_tokens=shared + own + extra,
                    model=model,
                    output_tokens=answer,
                )
            )

    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=[],
        expected=expected,
        model=model,
        name="projection",
        verify=verify,
    )


def estimate_run(
    *,
    accounting: Accounting,
    config: Config,
    steps: Sequence[StepEstimate],
) -> CostEstimate:
    """Add up the estimates of the steps a run will perform.

    The run is over ``max_cost`` when it is set and the folder's spend plus the
    expected cost exceeds it, history is incomplete or a charge is unknown.
    When nothing is pending the run needs no spending decision.

    Parameters
    ----------
    accounting
        Confirmed responses and unresolved evidence in the shared output folder.
    config
        The run's settings.
    steps
        Each step's estimate, in the order the steps run.

    Returns
    -------
    CostEstimate
        The steps, their expected cost, the folder's spend, whether the run would go
        over ``max_cost``, and one warning per model with no known price, in step
        order.
    """

    steps = _dependent_estimates(config=config, steps=steps)
    sending = [step for step in steps if step.planned_requests]
    unpriced = list(
        dict.fromkeys(step.model for step in sending if step.expected_usd is None)
    )
    expected = _sum_or_none([step.expected_usd for step in sending])
    projected = _projection(accounting, pending=expected)
    over = (
        config.max_cost is not None
        and bool(sending)
        and (projected is None or projected > config.max_cost)
    )
    return CostEstimate(
        accounting=accounting,
        cache_assumptions=_cache_assumptions(
            [step for step in steps if not step.reused]
        ),
        expected_usd=expected,
        max_cost=config.max_cost,
        over_max_cost=over,
        output_folder_unpriced_requests=accounting.unpriced_requests,
        priced=not unpriced,
        spent_usd=accounting.cost_usd,
        steps=list(steps),
        warnings=[_unpriced_message(model) for model in unpriced],
    )


def estimate_schema(
    *,
    config: Config,
    kind: Literal["mapping", "proposal"],
    size: AssemblyRequestSize | None,
) -> StepEstimate:
    """Estimate what the domain schema will cost, before anything is spent.

    The request's input tokens are its size divided by `PROMPT_CHARS_PER_TOKEN`,
    plus `TYPICAL_PDF_TOKENS_PER_PAGE` for each page of the PDF, or the provider's
    ``pdf_tokens_per_page`` when that is lower. The expected cost is one proposer
    request with `TYPICAL_PROPOSAL_OUTPUT_TOKENS` of output, or one mapper request
    with `TYPICAL_MAPPING_OUTPUT_TOKENS`, unless its answer is saved. While the domain
    schema's verifier is on, one verifier request sends the same request with the
    answer added and gives a verdict as long as the answer. The expected cost prices
    the input at the plain input price, where a provider can charge it as a cache
    write, and counts the text and the PDF at typical rates, so it can come out lower
    or higher than what the step pays. The request count is the first request and
    every check retry of each.

    Parameters
    ----------
    config
        The run's settings, with the domain schema's model and settings.
    kind
        ``proposal`` or ``mapping``, the answer the request asks for.
    size
        The request's size, answered when only the verifier's review is to be sent,
        or ``None`` when nothing is to be sent.

    Returns
    -------
    StepEstimate
        The step's expected cost and request count; reused when nothing is to be
        sent.
    """

    choice = config.schema_model
    model = choice.setting
    settings = config.advanced.schema
    verify = config.verify_schema
    asked = size is not None and not size.answered
    reviewed = size is not None and verify
    expected: list[Decimal | None] = []
    if size is not None:
        typical = (
            TYPICAL_PROPOSAL_OUTPUT_TOKENS
            if kind == "proposal"
            else TYPICAL_MAPPING_OUTPUT_TOKENS
        )
        answer = min(settings.max_output_tokens, typical)
        typical_pdf = min(
            TYPICAL_PDF_TOKENS_PER_PAGE, choice.profile.pdf_tokens_per_page
        )
        request = (
            math.ceil(size.chars / PROMPT_CHARS_PER_TOKEN)
            + size.images * choice.profile.image_tokens
            + size.pdf_pages * typical_pdf
        )
        if asked:
            expected.append(
                _price(
                    cold=False,
                    config=config,
                    input_tokens=request,
                    model=model,
                    output_tokens=answer,
                )
            )
        if reviewed:
            expected.append(
                _price(
                    cold=False,
                    config=config,
                    input_tokens=request + size.review_tokens(answer),
                    model=model,
                    output_tokens=answer,
                )
            )

    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=[_PDF_TRANSPORT, _TEXT_FALLBACK] if expected else [],
        expected=expected,
        model=model,
        name="schema",
        verify=verify,
    )


def estimate_survey(
    *,
    config: Config,
    page_count: int,
    prompt_chars: int,
    reused: bool,
    verifier_chars: int,
) -> StepEstimate:
    """Estimate what the survey will cost, before anything is spent.

    Each request's input tokens are the page count times the provider's tokens per
    PDF page, plus its prompt's characters divided by `PROMPT_CHARS_PER_TOKEN`. The
    expected cost is one survey request with `TYPICAL_OUTPUT_TOKENS` of output and,
    when the survey's verifier is on, one verifier request, which reads that answer
    and gives `TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS`. New input assumes a cold write
    when the provider supports explicit caching. The request count is the first
    request and every check retry of each agent that runs.

    Parameters
    ----------
    config
        The run's settings.
    page_count
        The PDF's page count.
    prompt_chars
        The survey prompt's length in characters, without the PDF.
    reused
        Whether the saved survey will be reused, so nothing is sent.
    verifier_chars
        The verifier prompt's length in characters, without the PDF and the answer it
        reviews.

    Returns
    -------
    StepEstimate
        The step's expected cost and request count.
    """

    model = config.survey_model.setting
    settings = config.advanced.survey
    if reused:
        return _step_estimate(
            check_retries=settings.check_retries,
            conditions=[],
            expected=[],
            model=model,
            name="survey",
            verify=False,
        )

    longest = settings.max_output_tokens
    verify = config.verify_survey
    pdf_tokens = page_count * config.survey_model.profile.pdf_tokens_per_page
    survey_input = pdf_tokens + math.ceil(prompt_chars / PROMPT_CHARS_PER_TOKEN)
    expected = [
        _price(
            config=config,
            input_tokens=survey_input,
            model=model,
            output_tokens=min(longest, TYPICAL_OUTPUT_TOKENS),
        )
    ]
    if verify:
        verifier_input = pdf_tokens + math.ceil(verifier_chars / PROMPT_CHARS_PER_TOKEN)
        expected.append(
            _price(
                config=config,
                input_tokens=verifier_input + min(longest, TYPICAL_OUTPUT_TOKENS),
                model=model,
                output_tokens=min(longest, TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS),
            )
        )

    conditions = [_PDF_TRANSPORT]
    if page_count > 1:
        conditions.append(
            "Requests that exceed the context window can split into page ranges."
        )
    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=conditions,
        expected=expected,
        model=model,
        name="survey",
        verify=verify,
    )


def estimate_translation(
    *,
    config: Config,
    plain: Sequence[AssemblyRequestSize],
    translations: Sequence[AssemblyRequestSize],
) -> StepEstimate:
    """Estimate what translation will cost, before anything is spent.

    Each request's input tokens are its size divided by `PROMPT_CHARS_PER_TOKEN`.
    The expected cost is one translator request per batch of texts with
    `TYPICAL_TRANSLATION_OUTPUT_TOKENS` of output, and one simplifier request per
    batch of translations with `TYPICAL_PLAIN_OUTPUT_TOKENS`, except for a batch
    whose answer is saved. While translation's verifier is on, each batch also has
    one verifier request, which sends the same request with the answer added and
    gives a verdict as long as the answer. New input assumes a cold write
    when the provider supports explicit caching. Each agent counts once plus
    its allowed check retries.

    Parameters
    ----------
    config
        The run's settings, with translation's model and settings.
    plain
        The size of each batch of translations to send for their plain versions, or
        whose saved answer the verifier is to review; none while ``plain_text`` is
        off.
    translations
        The size of each batch of texts to send for their translations, or whose
        saved answer the verifier is to review.

    Returns
    -------
    StepEstimate
        The step's expected cost and request count; reused when nothing is to be
        sent.
    """

    model = config.translation_model.setting
    settings = config.advanced.translation
    longest = settings.max_output_tokens
    verify = config.verify_translation

    expected: list[Decimal | None] = []
    for sizes, typical in (
        (translations, TYPICAL_TRANSLATION_OUTPUT_TOKENS),
        (plain, TYPICAL_PLAIN_OUTPUT_TOKENS),
    ):
        answer = min(longest, typical)
        for size in sizes:
            tokens = math.ceil(size.chars / PROMPT_CHARS_PER_TOKEN)
            if not size.answered:
                expected.append(
                    _price(
                        config=config,
                        input_tokens=tokens,
                        model=model,
                        output_tokens=answer,
                    )
                )
            if verify:
                expected.append(
                    _price(
                        config=config,
                        input_tokens=tokens + size.review_tokens(answer),
                        model=model,
                        output_tokens=answer,
                    )
                )
    conditions = []
    if translations and config.plain_text:
        conditions.append(
            "New translations or corrections can require new plain-text batches."
        )
    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=conditions,
        expected=expected,
        model=model,
        name="translation",
        verify=verify,
    )


def format_usd(
    amount: Decimal, *, requests: int | None = None, unpriced: int = 0
) -> str:
    """Format an amount of US dollars for display.

    Parameters
    ----------
    amount
        The known amount.
    requests
        The number of responses, when displaying a run or a step.
    unpriced
        How many responses have no known cost.

    Returns
    -------
    str
        The amount with any unknown charges identified separately.

    Examples
    --------
    >>> format_usd(Decimal("1.2345")), format_usd(Decimal("0.00412"))
    ('$1.23', '$0.0041')
    """

    if requests == 0:
        return "no requests"
    if unpriced:
        count = (
            f"{unpriced} request{'' if unpriced == 1 else 's'} without a known price"
        )
        if requests == unpriced:
            return count
        return f"{format_usd(amount)} known, plus {count}"
    if 0 < amount < Decimal("0.0001"):
        return f"${amount:.6f}"
    if 0 < amount < Decimal("0.01"):
        return f"${amount:.4f}"
    return f"${amount:,.2f}"
