"""Estimate costs and check each request against the approved work and budget.

One decision covers the disclosed work for this invocation. Before each send,
combine prior spending, live holds and the expected cost of pending work.
Replace the sending job's estimate with a conservative reservation until it
settles or ends without an answer. An unknown price can exceed any limit.

The separate decision about exceeding ``max_cost`` applies at most once per
run. Accepting it keeps the original scope. Refusing it stops further spending.
"""

# Standard Library
import asyncio
import math

from collections import Counter
from collections.abc import AsyncGenerator, Callable, Generator, Iterable, Sequence
from contextlib import asynccontextmanager, contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from decimal import Decimal
from pathlib import Path
from typing import Literal

# Third Party Library
from loguru import logger
from pydantic_ai.profiles.openai import openai_model_profile

# Package Library
from pydelity.config.loading import read_api_key
from pydelity.config.schemas import Config
from pydelity.costs import accounting as _accounting
from pydelity.costs.accounting import _Attempt, _Journal
from pydelity.costs.pricing import price_usage
from pydelity.costs.schemas import (
    Accounting,
    AccountingSummary,
    CostEstimate,
    MaxCostCheck,
    MaxCostWarning,
    StepEstimate,
    _Job,
    _RequestCost,
)
from pydelity.errors import (
    BudgetExceededError,
    MissingApiKeyError,
    OutputError,
    PydelityError,
)
from pydelity.pipeline import current as publication
from pydelity.providers.profiles import parse_model
from pydelity.utils.coroutines import run_in_daemon_thread, warn
from pydelity.utils.fingerprints import _RequestInputs
from pydelity.utils.pdf import PdfInfo, PdfRange

_BREAK_DISAGREEMENT = "A disagreement between break judgments can require arbitration."
_CHANGED_ASSEMBLY = "Changed pages can require new document assembly."
_CHANGED_BREAKS = "A changed page can require new judgments at adjacent breaks."
_CHANGED_SCHEMA = "A changed document can require a new schema or mapping."
_CHAIN_COUNT = "One break can link several independent chains."
_CHAIN_WINDOWS = "Long chains can split into more windows to fit the context."
_EXECUTING = ContextVar("pydelity_executing", default=False)
_JOINED_OUTLINE = "Joins or corrections can change the outline request."
_JOINED_PLAIN = "Joined text can require new plain-text batches."
# A split needs two windows that share the page where the chain continues.
_MIN_CHAIN_PAGES_TO_SPLIT = 3
_PDF_TRANSPORT = (
    "A missing upload can require resending the PDF and repeating the request."
)
_PROJECTION_WINDOWS = (
    "A new or corrected schema or mapping can invalidate saved answers "
    "or split the document into more projection windows."
)
_SURVEY_PREFIX = "An earlier answer or correction can change later survey requests."
_SURVEY_RANGES = "Requests that exceed the context window can split into page ranges."
_TEXT_FALLBACK = (
    "If the PDF exceeds the context window, the request can run again as text."
)
_TRANSLATED_PLAIN = (
    "New translations or corrections can require new plain-text batches."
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

type _Scope = tuple[Config, PdfInfo, tuple[int, ...], str]

# Returns whether a run may exceed max_cost, given the warning's details.
type OverMaxCostDecision = Callable[[MaxCostWarning], bool]


@dataclass(frozen=True)
class _Replacement:
    """One additional invocation after a disclosed transport or context change."""

    condition: str
    estimate: StepEstimate
    reason: str


@dataclass(frozen=True)
class _Request:
    """Identify the invocation independently of any provider response."""

    fingerprint: str
    invocation: object
    job: _Job
    model: str
    pages: PdfRange | None
    pdf: PdfInfo | None
    replacement: _Replacement | None
    retry: bool
    run_id: str
    step: str


@dataclass(frozen=True, kw_only=True)
class _RequestSize:
    """A measured request or a rough estimate made before its job is known."""

    _job: _Job | None = field(compare=False, default=None, repr=False)

    def _cost(
        self,
        expected_usd: Decimal | None,
        *,
        deferred: bool = False,
        reason: str = "",
        review: bool = False,
    ) -> _RequestCost:
        """Keep a review on the same page and target as its producer."""

        job = self._job
        if review and job is not None:
            job = replace(job, agent="verifier")
        return _RequestCost(
            deferred=deferred, expected_usd=expected_usd, job=job, reason=reason
        )


@dataclass(frozen=True, kw_only=True)
class _SurveyRequestSize(_RequestSize):
    """Prompt lengths for one whole survey or range, omitting saved roles."""

    page_count: int
    prompt_chars: int | None
    verifier_chars: int | None


class _Grant:
    """Keep one decision separate from subsequent forecasts and budget overrides."""

    def __init__(self, *, estimate: CostEstimate, scope: Callable[[], _Scope]) -> None:
        """Snapshot the plan before exposing the estimate to a confirmation callback."""

        self._scope = scope
        config, self._pdf, self._selected, self._run_id = scope()
        self._config = config.model_copy(deep=True)
        self._steps = {s.name: s.model_copy(deep=True) for s in estimate.steps}
        self._remaining = dict(self._steps)
        self._step = ""
        self._used = 0
        self._pending: dict[_Job, Decimal | None] = {}
        # Forecasting a split does not authorize its replacement requests.
        self._parts: dict[_Job, Decimal | None] = {}
        self._later: tuple[_RequestCost, ...] = ()
        self._attempts: dict[object, tuple[_Job, str, int]] = {}
        self._completed: set[tuple[str, _Job, str]] = set()
        self._started: set[tuple[_Job, str]] = set()
        self._chains: dict[str, tuple[int, ...]] = {}

    def _admit(self, request: _Request) -> None:
        """Consume one job or one of that invocation's own check retries."""

        self._check(request)
        job = request.job
        previous, key, count = self._attempts.get(
            request.invocation, (job, request.fingerprint, 0)
        )
        if (
            previous != job
            or key != request.fingerprint
            or request.retry != bool(count)
            or count >= self._limit()
        ):
            raise _outside_plan()
        if (self._step, job, request.fingerprint) in self._completed:
            raise _outside_plan()
        if not request.retry:
            replacement = request.replacement
            condition = "" if replacement is None else replacement.condition
            if (job, condition) in self._started:
                raise _outside_plan()
            if replacement is None:
                if job not in self._pending:
                    raise _outside_plan()
            else:
                self._check_replacement(request, replacement=replacement)
            if job in self._pending:
                self._used += self._limit()
                del self._pending[job]
            self._started.add((job, condition))
        self._attempts[request.invocation] = (job, key, count + 1)

    def _check(self, request: _Request) -> None:
        """Recheck the run and the actual wrapper at the durable dispatch boundary."""

        self._check_model(
            model=request.model,
            pdf=request.pdf,
            run_id=request.run_id,
            step=request.step,
        )
        if request.job.agent == "verifier" and not self._steps[self._step].verifier:
            raise _outside_plan()
        pages = request.pages
        if pages is not None and (
            self._step != "survey"
            or pages.source != self._pdf
            or not 0 <= pages.first <= pages.last < self._pdf.page_count
            or request.job.target != pages.label
        ):
            raise _outside_plan()

    def _check_attempt(self, request: _Request) -> None:
        """Reject an invocation retired between reservation and dispatch."""

        admitted = self._attempts.get(request.invocation)
        if (
            admitted is None
            or admitted[:2] != (request.job, request.fingerprint)
            or request.retry != (admitted[2] > 1)
        ):
            raise _outside_plan()

    def _check_growth(self, estimate: StepEstimate) -> None:
        """Compare each kind of invocation with the decision for this step."""

        original = self._steps[estimate.name]
        used = self._used if estimate.name == self._step else 0
        total = used + estimate.planned_requests
        if original.requests_max is not None and total > original.requests_max:
            raise _outside_plan()

        # A saved review can replace a producer. Spare calls for one kind of
        # work cannot authorize a different kind, even at the same total.
        before = Counter(cost.reason for cost in original._work)
        after = Counter(cost.reason for cost in estimate._work)
        if any(reason not in original.conditions for reason in after - before):
            raise _outside_plan()

    def _check_model(
        self, *, model: str, pdf: PdfInfo | None, run_id: str, step: str
    ) -> None:
        """Check the actual step and PDF before an upload or model request."""

        self._check_scope()
        if run_id != self._run_id or step != self._step or step not in self._steps:
            raise _outside_plan()
        source = self._pdf if step in ("survey", "schema", "assembly") else None
        if model != self._steps[step].model or pdf != source:
            raise _outside_plan()

    def _check_replacement(
        self, request: _Request, *, replacement: _Replacement
    ) -> None:
        """Allow only the disclosed alternatives for this job or its child ranges."""

        condition = replacement.condition
        step = self._steps[self._step]
        if condition not in step.conditions or step.requests_max is not None:
            raise _outside_plan()
        job = request.job
        if condition in (_PDF_TRANSPORT, _TEXT_FALLBACK):
            if not any(previous == job for previous, _ in self._started):
                raise _outside_plan()
        elif condition == _SURVEY_RANGES:
            if (
                job not in self._parts
                or request.pages is None
                or job.agent not in ("surveyor", "verifier")
            ):
                raise _outside_plan()
        elif condition == _CHAIN_WINDOWS:
            if job not in self._pending and job not in self._parts:
                raise _outside_plan()
            self._check_window(job)
        else:
            raise _outside_plan()
        self._parts.pop(job, None)

    def _check_scope(self) -> None:
        """Reject changes to the selected work during the run."""

        if self._scope() != (self._config, self._pdf, self._selected, self._run_id):
            raise _outside_plan()

    def _check_targets(self, jobs: Iterable[_Job]) -> None:
        """Respect page selection and the enabled roles for each concrete plan."""

        step = self._steps[self._step]
        selected = set(self._selected)
        for job in jobs:
            if self._step == "extraction" and job.page_index not in selected:
                raise _outside_plan()
            if job.agent == "verifier" and not step.verifier:
                raise _outside_plan()
            if job.agent == "simplifier" and not self._config.plain_text:
                raise _outside_plan()

    def _check_window(self, job: _Job) -> None:
        """Limit a split to a planned chain and its original pages."""

        if job.agent not in ("joiner", "verifier") or job.target is None:
            raise _outside_plan()
        unit, _, interval = job.target.partition(", page indexes ")
        pages = self._chains.get(unit, ())
        first = job.page_index
        if (
            first is None
            or first not in pages
            or not any(
                interval == f"{first} to {last}" for last in pages if last > first
            )
        ):
            raise _outside_plan()

    def _drop_review(self, *, page_index: int | None, target: str | None) -> None:
        """Remove only this review from the original or split forecast."""

        review = _Job(agent="verifier", page_index=page_index, target=target)
        self._pending.pop(review, None)
        self._parts.pop(review, None)

    def _end_windows(self, unit: str) -> None:
        """Drop unsent windows when a chain stops at an earlier answer."""

        for prices in (self._parts, self._pending):
            for job in list(prices):
                if job.target and job.target.startswith(f"{unit}, page indexes "):
                    del prices[job]

    def _expected(self) -> Decimal | None:
        """Exclude dispatched invocations, whose holds or receipts count separately."""

        return _sum_or_none(
            [
                *self._pending.values(),
                *self._parts.values(),
                *(cost.expected_usd for cost in self._later),
                *(s.expected_usd for s in self._remaining.values()),
            ]
        )

    def _finish(
        self, *, attempts: int, fingerprint: str, invocation: object, job: _Job
    ) -> None:
        """Match the accepted result to the actual sends admitted for this job."""

        key = self._step, job, fingerprint
        if key in self._completed or self._attempts.get(invocation) != (
            job,
            fingerprint,
            attempts,
        ):
            raise _outside_plan()
        self._completed.add(key)

    def _inputs(self, *, job: _Job, pages: PdfRange | None) -> _RequestInputs:
        """Keep the selected source even for agents that receive only text."""

        return _RequestInputs(
            agent=job.agent,
            bounds=None if pages is None else (pages.first, pages.last),
            check_retries=self._limit() - 1,
            model=self._steps[self._step].model,
            page_index=job.page_index,
            pdf_sha256=self._pdf.sha256,
            recover_obscured=None
            if self._step == "survey"
            else publication.authorized(),
            step=self._step,
            target=job.target,
        )

    def _limit(self) -> int:
        """Each job has one first attempt and the selected step's retries."""

        return 1 + getattr(self._config.advanced, self._step).check_retries

    def _plan(
        self,
        *,
        chains: dict[str, tuple[int, ...]] | None,
        step: str,
    ) -> None:
        """Admit only the priced jobs ready at this point in the step."""

        self._check_scope()
        if step not in self._remaining:
            raise _outside_plan()
        forecast = self._remaining.pop(step)
        self._check_growth(forecast)
        if step != self._step:
            self._step = step
            self._used = 0
        self._attempts.clear()
        self._started.clear()
        if chains is not None:
            self._chains = chains
        self._pending, self._later = self._prices(forecast)
        self._parts.clear()

    def _prices(
        self, estimate: StepEstimate
    ) -> tuple[dict[_Job, Decimal | None], tuple[_RequestCost, ...]]:
        """Separate dependent forecasts without relying on the order of requests."""

        if len(estimate._work) * self._limit() != estimate.planned_requests:
            raise _outside_plan()
        ready: dict[_Job, Decimal | None] = {}
        later = []
        for cost in estimate._work:
            if cost.job is None or cost.deferred:
                later.append(cost)
            elif cost.job in ready:
                raise _outside_plan()
            else:
                ready[cost.job] = cost.expected_usd
        self._check_targets(ready)
        return ready, tuple(later)

    def _refresh(
        self, estimate: StepEstimate, *, following: Sequence[StepEstimate]
    ) -> list[StepEstimate]:
        """Replace the forecast through the next pause before testing the limit."""

        steps = (estimate, *following)
        changed = [step for step in steps if self._revise(step)]
        if estimate.planned_requests:
            # A new answer can bring the next pause forward. Later work
            # outside this call can no longer contribute to the forecast.
            self._remaining = {
                step.name: self._remaining[step.name]
                for step in steps
                if step.name in self._remaining
            }
        return changed

    def _reprice_ranges(self, estimate: StepEstimate) -> bool:
        """Update only unsent children of an already approved survey split."""

        self._check_scope()
        if (
            self._step != "survey"
            or estimate.name != self._step
            or estimate.model != self._steps[self._step].model
        ):
            raise _outside_plan()
        prices, later = self._prices(estimate)
        if later or not prices.keys() <= self._parts.keys():
            raise _outside_plan()
        if all(self._parts[job] == price for job, price in prices.items()):
            return False
        self._parts.update(prices)
        return True

    def _reviews(self, step: str) -> int:
        """Count each completed review once across retries and fallbacks."""

        return sum(
            name == step and job.agent == "verifier" for name, job, _ in self._completed
        )

    def _revise(self, estimate: StepEstimate) -> bool:
        """Replace an unspent forecast only within the original disclosure."""

        self._check_scope()
        name = estimate.name
        original = self._steps.get(name)
        if original is None:
            if estimate.reused:
                return False
            raise _outside_plan()
        if estimate.model != original.model or (
            estimate.verifier and not original.verifier
        ):
            raise _outside_plan()
        self._attempts.clear()
        self._pending.clear()
        self._parts.clear()
        self._later = ()
        previous = self._remaining.get(name)
        if previous is None and self._step != name:
            raise _outside_plan()
        self._check_growth(estimate)
        self._remaining[name] = estimate.model_copy(deep=True)
        return previous != estimate

    def _split(
        self,
        parent: _Job,
        *,
        children: StepEstimate,
        review_targets: Sequence[str | None] = (),
    ) -> StepEstimate:
        """Replace the affected reviews and price the new ranges or windows."""

        self._check_scope()
        step = self._steps[self._step]
        condition = _SURVEY_RANGES if self._step == "survey" else _CHAIN_WINDOWS
        if (
            children.name != self._step
            or children.model != step.model
            or condition not in step.conditions
            or step.requests_max is not None
            or not any(job == parent for job, _ in self._started)
        ):
            raise _outside_plan()

        prices, later = self._prices(children)
        if later:
            raise _outside_plan()
        for target in review_targets or (parent.target,):
            self._drop_review(page_index=parent.page_index, target=target)
        if condition == _CHAIN_WINDOWS and parent.target is not None:
            # A chain supplies its entire remaining forecast after each
            # change. Replace it under the same lock as the new prices.
            self._end_windows(parent.target.partition(", page indexes ")[0])
        self._parts.update(prices)
        return _step_estimate(
            check_retries=self._limit() - 1,
            conditions=[condition],
            model=step.model,
            name=self._step,
            verify=step.verifier,
            work=children._work,
        )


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
        conditions.append(_CHAIN_COUNT)
    if changing_links or any(
        chain.images >= _MIN_CHAIN_PAGES_TO_SPLIT for chain in chains
    ):
        conditions.append(_CHAIN_WINDOWS)
    if changing_links or chains:
        if outline:
            conditions.append(_JOINED_OUTLINE)
        if plain_text:
            conditions.append(_JOINED_PLAIN)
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


def _conditional_batches(config: Config) -> list[str]:
    """Disclose dependent plain requests even when a translation is reused for now."""

    return (
        [_TRANSLATION_BATCHES, _TRANSLATED_PLAIN]
        if config.plain_text
        else [_TRANSLATION_BATCHES]
    )


def _conditional_schema(schema: StepEstimate, *, config: Config) -> StepEstimate:
    """Allow for a changed document invalidating a saved proposal or mapping."""

    return schema._conditional(
        reasons=[
            _CHANGED_SCHEMA,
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
            reasons=[_CHANGED_BREAKS],
            verify=config.verify_page_breaks,
        )
        planned["page_breaks"] = breaks

    reasons = []
    if breaks and breaks.verifier:
        reasons.append(_BREAK_DISAGREEMENT)
    if extraction and extraction.conditions:
        reasons.append(_CHANGED_ASSEMBLY)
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
                reasons=_conditional_batches(config), verify=config.verify_translation
            )

    schema = planned.get("schema")
    if schema and assembly and assembly.conditions:
        schema = _conditional_schema(schema, config=config)
        planned["schema"] = schema
    projection = planned.get("projection")
    if projection and schema and not schema.reused:
        planned["projection"] = projection._conditional(
            reasons=[_PROJECTION_WINDOWS],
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
        "{reason}. Now planning {count} {noun} for {step} "
        "with {model}{review}{status}. "
        "Expected cost {cost}.",
        cost="unknown" if amount is None else f"about {format_usd(amount)}",
        count=count,
        model=estimate.model,
        noun="request" if count == 1 else "requests",
        reason=reason,
        review=" including review" if estimate.verifier else "",
        status=", conditional" if estimate.conditions else "",
        step=estimate.name.replace("_", " "),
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


def _outside_plan() -> "SpendDeclinedError":
    """Stop before any unapproved request, with a safe message for the run record."""

    return SpendDeclinedError(
        "Stopped before a request outside the confirmed plan. "
        "Resume with overwrite off and review the new estimate before spending."
    )._for_display()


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


def _progress_cost(*, page_index: int | None = None, step: str) -> str:
    """Describe the settled requests for a survey, page or page break."""

    costs = _accounting._current()._charges.get((step, page_index), [])
    count = len(costs)
    total = sum((cost for cost in costs if cost is not None), start=Decimal(0))
    unpriced = costs.count(None)
    if unpriced:
        return format_usd(total, requests=count, unpriced=unpriced)
    return f"{format_usd(total)} for {count} request{'' if count == 1 else 's'}"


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
    model: str,
    name: str,
    pages: int | None = None,
    verify: bool,
    work: Sequence[_RequestCost],
) -> StepEstimate:
    """Count each priced or unpriced first attempt with its own check retries."""

    planned = len(work) * (1 + check_retries)
    estimate = StepEstimate(
        breaks=breaks,
        conditions=[],
        expected_usd=_sum_or_none([cost.expected_usd for cost in work]),
        model=model,
        name=name,
        pages=pages,
        planned_requests=planned,
        requests_max=planned,
        reused=planned == 0,
        verifier=verify and planned > 0,
    )._conditional(reasons=conditions, verify=verify)
    if _EXECUTING.get():
        estimate._work = tuple(work)
    return estimate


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
        f"Stopped before spending more. This run could go over max_cost "
        f"({format_usd(max_cost)}). Review the estimate with overwrite off before "
        "raising max_cost. --yes accepts the full plan and allows spending over "
        "max_cost. In Python, resume with overwrite=False. Set "
        "allow_over_max_cost=True only if you accept spending over the limit."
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


def _survey_estimate(
    *,
    config: Config,
    requests: Sequence[_SurveyRequestSize],
    split: bool,
) -> StepEstimate:
    """Price each pending range, including the proposal in a review alone."""

    model = config.survey_model.setting
    settings = config.advanced.survey
    longest = settings.max_output_tokens
    conditions = [_PDF_TRANSPORT] if requests else []
    if any(size.page_count > 1 for size in requests):
        conditions.append(_SURVEY_RANGES)
    if requests and split:
        conditions.append(_SURVEY_PREFIX)

    work = []
    reason = _SURVEY_PREFIX if split else ""
    for size in requests:
        pdf_tokens = size.page_count * config.survey_model.profile.pdf_tokens_per_page
        answer = 0
        if size.prompt_chars is not None:
            answer = min(longest, TYPICAL_OUTPUT_TOKENS)
            price = _price(
                config=config,
                input_tokens=pdf_tokens
                + math.ceil(size.prompt_chars / PROMPT_CHARS_PER_TOKEN),
                model=model,
                output_tokens=answer,
            )
            work.append(size._cost(expected_usd=price, reason=reason))
        if size.verifier_chars is not None:
            chars = size.verifier_chars
            price = _price(
                config=config,
                input_tokens=pdf_tokens
                + math.ceil(chars / PROMPT_CHARS_PER_TOKEN)
                + answer,
                model=model,
                output_tokens=min(longest, TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS),
            )
            work.append(size._cost(expected_usd=price, reason=reason, review=True))

    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=conditions,
        model=model,
        name="survey",
        verify=config.verify_survey,
        work=work,
    )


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
class AssemblyRequestSize(_RequestSize):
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

    def _costs(  # noqa: PLR0913 - the request's usage and cache assumptions
        self,
        *,
        answer: int,
        cold: bool = True,
        config: Config,
        deferred: bool = False,
        input_tokens: int,
        model: str,
        reason: str,
        share: Decimal | None = None,
        verify: bool,
    ) -> list[_RequestCost]:
        """Price a producer and its review, or just the review of a saved answer."""

        work = []
        for review in (False, True):
            if (review and not verify) or (not review and self.answered):
                continue
            extra = self.review_tokens(answer) if review else 0
            price = _price(
                cold=cold,
                config=config,
                input_tokens=input_tokens + extra,
                model=model,
                output_tokens=answer,
            )
            if share is not None:
                price = _share_of(cost=price, share=share)
            work.append(
                self._cost(
                    deferred=deferred, expected_usd=price, reason=reason, review=review
                )
            )
        return work

    def review_tokens(self, typical: int) -> int:
        """Use the saved review text when available."""
        if self.review_chars is None:
            return typical
        return math.ceil(self.review_chars / PROMPT_CHARS_PER_TOKEN)


@dataclass(frozen=True)
class BreakRequestSize(_RequestSize):
    """How large one break's request is, for the page-break verification estimate.

    Attributes
    ----------
    chars
        The request's instructions, both pages' details and the verdict format, in
        characters, without the images. The judge and the verifier send the same
        request.
    judge
        Whether the first judgment needs a request.
    verifier
        Whether the independent second judgment needs a request.
    """

    chars: int
    judge: bool
    verifier: bool


@dataclass(frozen=True)
class PageRequestSize(_RequestSize):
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
    review_only
        The request already includes a saved original and its differences.
    """

    extractor_chars: int
    images: int
    text_chars: int
    verifier_chars: int
    marked_chars: int = 0
    review_only: bool = False


class SpendDeclinedError(PydelityError):
    """A model request was declined or falls outside the plan for this invocation."""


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
        self._grant: _Grant | None = None
        self._stopped = False
        self._journal = publication._journal() or _Journal(ledger_path=ledger_path)
        self._ledger_path = self._journal._ledger_path
        self._check_admission(ledger_path)
        self._lock = self._journal._lock
        self._max_cost = max_cost
        self._reserved = Decimal(0)
        self._unpriced: set[str] = set()
        self.allowed = False
        self.warnings: list[MaxCostWarning] = []

    def _approved(self) -> _Grant:
        """Fail closed even if a caller skipped the first spending decision."""

        if self._declined and self._max_cost is not None:
            raise _stopped_error(self._max_cost)
        if self._grant is None or self._stopped:
            raise _outside_plan()
        return self._grant

    def _check_admission(self, path: Path) -> None:
        """Require the same ledger for the reservation and the response."""

        if path != self._ledger_path:
            raise OutputError(
                "The request and guard require the same ledger."
            )._for_display()

    async def _check_change(
        self, estimates: Sequence[StepEstimate], *, reason: str
    ) -> None:
        """Disclose changed steps and check the revised total once under the lock."""

        for estimate in estimates:
            self._disclose(estimate, reason=reason)
        if (
            any(step.planned_requests for step in estimates)
            and self._max_cost is not None
            and not self.allowed
        ):
            await self._pass_or_ask(
                check="plan",
                max_cost=self._max_cost,
                upper_bound_usd=self._approved()._expected(),
            )

    def _disclose(self, estimate: StepEstimate, *, reason: str) -> None:
        """Log the change and require a provider key only for pending requests."""

        _log_revision(estimate, reason=reason)
        if not estimate.planned_requests:
            return
        read_api_key(parse_model(estimate.model).provider)
        if estimate.expected_usd is None:
            self.warn_unpriced(
                message=_unpriced_message(estimate.model), model=estimate.model
            )

    @asynccontextmanager
    async def _dispatch(
        self,
        *,
        check: Callable[[], None],
        request: _Request,
        upper_bound_usd: Decimal | None,
    ) -> AsyncGenerator[_Attempt]:
        """Recheck any settlement between the initial reservation and dispatch."""

        async def check_request() -> None:
            """Check consent on the event loop after checking the payload."""

            await asyncio.to_thread(check)
            # Canceling a queued task can close admission while the worker runs.
            self._approved()

        async with self.reserve(upper_bound_usd, _request=request):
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
                    check=check_request, run_id=request.run_id, step=request.step
                )
            try:
                yield attempt
            finally:
                if self._journal._release(attempt):
                    warn(
                        "Spend history is incomplete. A request ended without a "
                        "confirmed response or rejection.",
                        code="incomplete_accounting",
                        details={"unresolved_attempts": 1},
                    )

    async def _end_windows(self, unit: str) -> None:
        """Remove a stopped chain's remaining costs before other jobs reserve."""

        async with self._lock:
            self._approved()._end_windows(unit)

    @contextmanager
    def _invocation(self) -> Generator[None]:
        """Collect job details during execution and revoke consent on every exit."""

        token = _EXECUTING.set(True)
        try:
            yield
        finally:
            self._grant = None
            _EXECUTING.reset(token)

    async def _pass_or_ask(
        self, *, check: MaxCostCheck, max_cost: Decimal, upper_bound_usd: Decimal | None
    ) -> None:
        """Ask once if the projected spend could exceed ``max_cost``.

        Call it while holding the lock, so only one question is asked.

        Parameters
        ----------
        check
            ``plan`` for the initial or revised plan, or ``request`` for one send.
        max_cost
            The ``max_cost`` setting.
        upper_bound_usd
            The expected remaining cost (``plan``) or the request's maximum
            (``request``); ``None`` when no price is known for the model.

        Raises
        ------
        BudgetExceededError
            If the spend could exceed ``max_cost`` and the decision is no, or an
            earlier decision in the run was no.
        """

        if self._declined:
            raise _stopped_error(max_cost)
        history = self._journal._admission()
        spent = history.cost_usd
        projected = _projection(
            history, pending=upper_bound_usd, reserved=self._reserved
        )
        if check == "request" and self._grant is not None:
            # Only unsent jobs remain in the forecast. Keep the reservation
            # warning if the holds alone already exceed the limit.
            forecast = _sum_or_none([projected, self._approved()._expected()])
            if projected is not None and (projected <= max_cost or forecast is None):
                check = "plan"
                projected = forecast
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
        # The lock blocks new sends. Other workers can still prepare requests
        # and finish earlier responses while the question is open.
        try:
            allowed = await run_in_daemon_thread(lambda: self._decide(warning))
            issued.details["allowed"] = allowed
            self.warnings.append(warning.model_copy(update={"allowed": allowed}))
            if not allowed:
                raise _stopped_error(max_cost)
            self.allowed = True
        finally:
            # Cancellation or an error in the callback also closes admission.
            self._declined = not self.allowed

    async def _plan(
        self,
        *,
        chains: dict[str, tuple[int, ...]] | None = None,
        estimate: StepEstimate | None = None,
        reason: str = "",
        step: str,
    ) -> None:
        """Select concrete work before the step starts concurrent requests."""

        async with self._lock:
            grant = self._approved()
            changed = estimate is not None and grant._revise(estimate)
            grant._plan(chains=chains, step=step)
            if changed and estimate is not None:
                await self._check_change([estimate], reason=reason)

    async def _reprice_ranges(self, estimate: StepEstimate) -> None:
        """Check revised split prices before reserving the next request."""

        async with self._lock:
            changed = self._approved()._reprice_ranges(estimate)
            # The next reservation checks the actual request. A separate
            # forecast matters when other changed prices will remain.
            if changed and len(estimate._work) > 1:
                await self._check_change(
                    estimates=[estimate],
                    reason="Rechecking survey ranges after an answer",
                )

    async def _reuse_review(
        self, *, page_index: int | None, target: str | None
    ) -> None:
        """Stop pricing a saved verdict once the fresh answer matches it."""

        async with self._lock:
            self._approved()._drop_review(page_index=page_index, target=target)

    async def _revise(
        self,
        estimate: StepEstimate,
        *,
        following: Sequence[StepEstimate] = (),
        reason: str,
    ) -> None:
        """Refresh the current step and its dependents before any new spend."""

        async with self._lock:
            changed = self._approved()._refresh(estimate, following=following)
            await self._check_change(changed, reason=reason)

    async def _split(
        self,
        parent: _Job,
        *,
        children: StepEstimate,
        review_targets: Sequence[str | None] = (),
    ) -> None:
        """Check the forecast before sending any new range or window."""

        async with self._lock:
            estimate = self._approved()._split(
                children=children, parent=parent, review_targets=review_targets
            )
            if estimate.name == "survey":
                reason = "Splitting the survey into two page ranges"
            elif parent.agent == "verifier":
                reason = "Continuing the chain after a window correction"
            else:
                reason = "Updating the remaining chain windows"
            await self._check_change([estimate], reason=reason)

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
            ``plan`` for the initial or revised plan, or ``request`` for one send.
        upper_bound_usd
            The expected remaining cost (``plan``) or the request's maximum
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
    async def reserve(
        self, upper_bound_usd: Decimal | None, *, _request: _Request | None = None
    ) -> AsyncGenerator[None]:
        """Check the remaining work and hold this request's cost while it runs.

        Use it in an ``async with`` block around sending the request and recording
        its answer. The cost is released when the block ends, also with an error or
        when the request is canceled.

        Parameters
        ----------
        upper_bound_usd
            The most the request can cost, or ``None`` for an unknown price.
        _request
            The invocation being admitted when reserving for an actual send.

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

        held = Decimal(0)
        try:
            async with self._lock:
                if _request is not None:
                    self._approved()._admit(_request)
                    if change := _request.replacement:
                        self._disclose(change.estimate, reason=change.reason)

                if self._max_cost is not None and not self.allowed:
                    await self._pass_or_ask(
                        check="request",
                        max_cost=self._max_cost,
                        upper_bound_usd=upper_bound_usd,
                    )
                held = upper_bound_usd or Decimal(0)
                self._reserved += held
            yield
        except (SpendDeclinedError, MissingApiKeyError, asyncio.CancelledError):
            # Cancellation can arrive while waiting for admission or after
            # reserving. Stop queued jobs before they can send in either case.
            self._stopped = True
            raise
        finally:
            self._reserved -= held

    def warn_unpriced(self, *, message: str, model: str) -> None:
        """Issue one warning per model across the estimate and its responses."""

        if model not in self._unpriced:
            self._unpriced.add(model)
            warn(message, code="unpriced_model", details={"model": model})


@dataclass(frozen=True)
class WindowRequestSize(_RequestSize):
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

    # Decisions can change the chains. Both can change the outline and wording.
    defer_text = bool(decisions or chains)
    whole = Decimal(1)
    work = []
    for sizes, typical, share, reason, deferred in (
        (decisions, TYPICAL_DECISION_OUTPUT_TOKENS, whole, _BREAK_DISAGREEMENT, False),
        (chains, TYPICAL_CHAIN_OUTPUT_TOKENS, whole, _CHAIN_COUNT, bool(decisions)),
        (
            possible_chains,
            TYPICAL_CHAIN_OUTPUT_TOKENS,
            TYPICAL_CHAIN_BREAK_SHARE,
            _CHAIN_COUNT,
            True,
        ),
        (outlines, TYPICAL_OUTLINE_OUTPUT_TOKENS, whole, _JOINED_OUTLINE, defer_text),
        (plain, TYPICAL_PLAIN_OUTPUT_TOKENS, whole, _JOINED_PLAIN, defer_text),
    ):
        for size in sizes:
            work.extend(
                size._costs(
                    answer=min(longest, typical),
                    config=config,
                    deferred=deferred,
                    input_tokens=input_tokens(size),
                    model=model,
                    reason=reason,
                    share=share,
                    verify=verify,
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
        model=model,
        name="assembly",
        verify=verify,
        work=work,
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

    work = []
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
        if not page.review_only:
            price = _price(
                config=config,
                input_tokens=extractor_input,
                model=model,
                output_tokens=answer,
            )
            work.append(page._cost(price))
        if not verify:
            continue

        marked = math.ceil(page.marked_chars / PROMPT_CHARS_PER_TOKEN) + image_tokens
        verifier_input = (
            math.ceil(page.verifier_chars / PROMPT_CHARS_PER_TOKEN)
            + page.images * image_tokens
            + marked
        )
        price = _price(
            config=config,
            input_tokens=verifier_input
            if page.review_only
            else verifier_input + answer,
            model=model,
            output_tokens=min(longest, TYPICAL_VERDICT_OUTPUT_TOKENS),
            uncached_tokens=marked,
        )
        work.append(page._cost(expected_usd=price, review=True))

    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=[],
        model=model,
        name="extraction",
        pages=len(pages),
        verify=verify,
        work=work,
    )


def estimate_page_breaks(
    *, breaks: Sequence[BreakRequestSize], config: Config
) -> StepEstimate:
    """Estimate what page-break verification will cost, before anything is spent.

    Each break's input tokens are its request size divided by
    `PROMPT_CHARS_PER_TOKEN`, plus the provider's tokens per image for each of its
    two page images. Count each missing judgment separately, each with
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
    verify = any(size.verifier for size in breaks)

    work = []
    for size in breaks:
        price = _price(
            config=config,
            input_tokens=math.ceil(size.chars / PROMPT_CHARS_PER_TOKEN) + image_tokens,
            model=model,
            output_tokens=min(longest, TYPICAL_BREAK_OUTPUT_TOKENS),
        )
        if size.judge:
            work.append(size._cost(expected_usd=price, reason=_CHANGED_BREAKS))
        if size.verifier:
            work.append(
                size._cost(expected_usd=price, reason=_CHANGED_BREAKS, review=True)
            )

    return _step_estimate(
        breaks=len(breaks),
        check_retries=settings.check_retries,
        conditions=[],
        model=model,
        name="page_breaks",
        verify=verify,
        work=work,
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
    work = []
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
            price = _price(
                cache_read_tokens=shared if warm else 0,
                config=config,
                input_tokens=shared + own + extra,
                model=model,
                output_tokens=answer,
            )
            work.append(
                window._cost(
                    expected_usd=price, reason=_PROJECTION_WINDOWS, review=review
                )
            )

    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=[],
        model=model,
        name="projection",
        verify=verify,
        work=work,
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
    # The confirmation callback can keep or edit its estimate. The guard
    # continues to use the journal as responses settle.
    return CostEstimate(
        accounting=accounting.model_copy(deep=True),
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
    work = []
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
        work = size._costs(
            answer=answer,
            cold=False,
            config=config,
            input_tokens=request,
            model=model,
            reason=_CHANGED_SCHEMA,
            verify=verify,
        )

    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=[_PDF_TRANSPORT, _TEXT_FALLBACK] if work else [],
        model=model,
        name="schema",
        verify=verify,
        work=work,
    )


def estimate_survey(
    *,
    config: Config,
    page_count: int,
    prompt_chars: int | None,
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
        The survey prompt's length without the PDF, or ``None`` when only the
        verifier needs to review a range's accepted answer.
    reused
        Whether the saved survey will be reused, so nothing is sent.
    verifier_chars
        The verifier prompt's length without the PDF. Include the answer when
        it is already known.

    Returns
    -------
    StepEstimate
        The step's expected cost and request count.
    """

    return _survey_estimate(
        config=config,
        requests=[]
        if reused
        else [
            _SurveyRequestSize(
                _job=_Job(agent="surveyor"),
                page_count=page_count,
                prompt_chars=prompt_chars,
                verifier_chars=verifier_chars if config.verify_survey else None,
            )
        ],
        split=False,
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

    work = []
    for sizes, typical, reason, deferred in (
        (translations, TYPICAL_TRANSLATION_OUTPUT_TOKENS, _TRANSLATION_BATCHES, False),
        (plain, TYPICAL_PLAIN_OUTPUT_TOKENS, _TRANSLATED_PLAIN, bool(translations)),
    ):
        for size in sizes:
            work.extend(
                size._costs(
                    answer=min(longest, typical),
                    config=config,
                    deferred=deferred,
                    input_tokens=math.ceil(size.chars / PROMPT_CHARS_PER_TOKEN),
                    model=model,
                    reason=reason,
                    verify=verify,
                )
            )
    conditions = []
    if translations and config.plain_text:
        conditions.append(_TRANSLATED_PLAIN)
    return _step_estimate(
        check_retries=settings.check_retries,
        conditions=conditions,
        model=model,
        name="translation",
        verify=verify,
        work=work,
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
