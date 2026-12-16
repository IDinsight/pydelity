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

from collections.abc import AsyncGenerator, Callable, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Literal

# Package Library
from pydelity.config.schemas import Config
from pydelity.costs.ledger import read_ledger
from pydelity.costs.pricing import price_usage
from pydelity.costs.schemas import (
    CostEstimate,
    MaxCostCheck,
    MaxCostWarning,
    StepEstimate,
)
from pydelity.errors import BudgetExceededError, PydelityError
from pydelity.utils.coroutines import run_in_daemon_thread, warn

# Characters of prompt text per input token, for the estimate.
PROMPT_CHARS_PER_TOKEN = 4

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
TYPICAL_PACK_CHARS_PER_PAGE = 5_000

# The output tokens of a typical page extraction, thinking included, before the
# page's text is counted, for the estimate.
TYPICAL_PAGE_OUTPUT_TOKENS = 4_000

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
TYPICAL_WINDOW_OUTPUT_TOKENS = 1_000

# Returns whether a run may exceed max_cost, given the warning's details.
type OverMaxCostDecision = Callable[[MaxCostWarning], bool]


def _over_message(
    *, max_cost: Decimal, projected: Decimal | None, spent: Decimal
) -> str:
    """Write the ``max_cost_exceeded`` warning.

    Parameters
    ----------
    max_cost
        The ``max_cost`` setting.
    projected
        The spend the run could reach, or ``None`` when the model is unpriced.
    spent
        What the output folder has recorded so far.

    Returns
    -------
    str
        The warning's text.
    """

    if projected is None:
        return (
            f"max_cost is {format_usd(max_cost)}, but no price is known for the model, "
            "so this run's spend cannot be held to it"
        )
    return (
        f"This run could go over max_cost: {format_usd(spent)} already spent in the "
        f"output folder plus what this run may still spend makes "
        f"{format_usd(projected)}, over max_cost {format_usd(max_cost)}"
    )


def _price(
    *,
    cache_read_tokens: int = 0,
    config: Config,
    input_tokens: int,
    model: str,
    output_tokens: int,
) -> Decimal | None:
    """Price one request's token counts.

    Parameters
    ----------
    cache_read_tokens
        The request's input tokens read from the prompt cache, counted in
        `input_tokens` too.
    config
        The run's settings, for any price overrides.
    input_tokens
        The request's input tokens, cache reads included.
    model
        The model, as ``<provider>:<model-id>``.
    output_tokens
        The answer's output tokens.

    Returns
    -------
    Decimal | None
        The cost in US dollars, or ``None`` when no price is known for the model.
    """

    return price_usage(
        cache_read_tokens=cache_read_tokens,
        input_tokens=input_tokens,
        model=model,
        output_tokens=output_tokens,
        overrides=config.advanced.models,
    )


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
    )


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
        f"No price is known for {model}, so its cost will not be recorded; set its "
        f'prices under advanced.models."{model}" to track it'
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
    """

    answered: bool
    chars: int
    images: int
    pdf_pages: int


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
        How many page images each of the page's requests carries: the page's own
        and those of up to ``advanced.extraction.neighbor_pages`` pages before it
        and as many after it, where the PDF has them, 1 to 5.
    text_chars
        The page's measured text-layer characters, which an answer's text roughly
        matches.
    verifier_chars
        The verifier's instructions, the page's details, the neighboring pages'
        labels and the verdict format, in characters, without the images and the
        answer it reviews.
    """

    extractor_chars: int
    images: int
    text_chars: int
    verifier_chars: int


class SpendDeclinedError(PydelityError):
    """The user chose not to start spending on model requests."""


class SpendGuard:
    """Enforce ``max_cost`` for one run, asking for a decision at most once.

    Each model request goes through `reserve`, which holds the request's highest
    possible cost while it runs, so requests sent at the same time are checked
    together.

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
        self._max_cost = max_cost
        self._reserved = Decimal(0)
        self.allowed = False
        self.warnings: list[MaxCostWarning] = []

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
        spent = read_ledger(self._ledger_path).spent_usd
        projected = (
            None
            if upper_bound_usd is None
            else spent + self._reserved + upper_bound_usd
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
        allowed = await run_in_daemon_thread(lambda: self._decide(warning))
        issued.details["allowed"] = allowed
        self.warnings.append(warning.model_copy(update={"allowed": allowed}))
        if not allowed:
            self._declined = True
            raise _stopped_error(max_cost)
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

        held = Decimal(0)
        if self._max_cost is not None and not self.allowed:
            # Check and hold under one lock, so a request sent at the same time sees
            # this one's cost.
            async with self._lock:
                if not self.allowed:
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
    """

    answered: bool
    own_chars: int
    printed_chars: int
    shared_chars: int


def estimate_assembly(  # noqa: PLR0913 - the sizes of each kind of request
    *,
    chains: Sequence[AssemblyRequestSize],
    config: Config,
    decisions: Sequence[AssemblyRequestSize],
    outline: AssemblyRequestSize | None,
    plain: Sequence[AssemblyRequestSize],
    possible_chains: Sequence[AssemblyRequestSize],
    possible_decisions: int,
) -> StepEstimate:
    """Estimate what assembly will cost, before anything is spent.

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
    the same share as its request. The expected cost ignores prompt caching, so it
    overestimates the input's cost. The request count is the first request and every
    check retry of each, possible chains and decisions included.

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
    plain
        The size of each batch of plain versions to ask for or review, none while
        ``plain_text`` is off.
    possible_chains
        The size of each chain request that could be made before the verdicts
        exist, one per break, counted at `TYPICAL_CHAIN_BREAK_SHARE` in the expected
        cost and in full in the request count.
    possible_decisions
        How many decision requests could be made, counted in the request count only.
        Before the verdicts exist, there is one per break when page-break
        verification's verifier is on.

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
    attempts = settings.check_retries + 1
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
                            input_tokens=request + answer,
                            model=model,
                            output_tokens=answer,
                        ),
                        share,
                    )
                )
    every = [*decisions, *chains, *possible_chains, *outlines, *plain]
    asked = [size for size in every if not size.answered]
    reviewed = every if verify else []
    # A possible decision is never answered, and its verifier request counts too.
    requests = len(asked) + len(reviewed) + possible_decisions * (1 + int(verify))

    reused = (
        not decisions
        and not chains
        and not possible_chains
        and outline is None
        and not plain
    )
    return StepEstimate(
        breaks=None,
        expected_usd=_sum_or_none(expected),
        model=model,
        name="assembly",
        pages=None,
        requests_max=requests * attempts,
        reused=reused,
        verifier=verify and not reused,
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
    page extraction's verifier is on, one verifier request, which reads that answer
    and gives `TYPICAL_VERDICT_OUTPUT_TOKENS`. The expected cost ignores prompt
    caching, so it overestimates the input's cost. The request count is the first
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
    attempts = settings.check_retries + 1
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

        verifier_input = (
            math.ceil(page.verifier_chars / PROMPT_CHARS_PER_TOKEN)
            + page.images * image_tokens
        )
        expected.append(
            _price(
                config=config,
                input_tokens=verifier_input + answer,
                model=model,
                output_tokens=min(longest, TYPICAL_VERDICT_OUTPUT_TOKENS),
            )
        )

    agents = 2 if verify else 1
    return StepEstimate(
        breaks=None,
        expected_usd=_sum_or_none(expected),
        model=model,
        name="extraction",
        pages=len(pages),
        requests_max=agents * attempts * len(pages),
        reused=not pages,
        verifier=verify and bool(pages),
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
    `TYPICAL_BREAK_OUTPUT_TOKENS` of output. The expected cost ignores prompt
    caching, so it overestimates the input's cost. The request count is the first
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
    attempts = settings.check_retries + 1
    image_tokens = 2 * choice.profile.image_tokens
    verify = config.verify_page_breaks

    expected: list[Decimal | None] = []
    requests_max = 0
    for size in breaks:
        input_tokens = math.ceil(size.chars / PROMPT_CHARS_PER_TOKEN) + image_tokens
        # Each agent that runs sends the same request, with its own retries. A break
        # whose verdict file keeps the judge's verdict runs the verifier alone.
        agents = int(size.judge) + int(verify)
        requests_max += agents * attempts
        expected += agents * [
            _price(
                config=config,
                input_tokens=input_tokens,
                model=model,
                output_tokens=min(longest, TYPICAL_BREAK_OUTPUT_TOKENS),
            )
        ]

    return StepEstimate(
        breaks=len(breaks),
        expected_usd=_sum_or_none(expected),
        model=model,
        name="page_breaks",
        pages=None,
        requests_max=requests_max,
        reused=not breaks,
        verifier=verify and bool(breaks),
    )


def estimate_projection(
    *, config: Config, windows: Sequence[WindowRequestSize]
) -> StepEstimate:
    """Estimate what projection will cost, before anything is spent.

    Each request's input tokens are its characters divided by
    `PROMPT_CHARS_PER_TOKEN`. The expected cost is one projector request per window
    whose answer is not saved. The part of the request every window sends alike is
    priced at the input price for the first ``concurrent_requests`` of them, and as a
    cache read for the others, which the provider serves from its prompt cache. The
    window's own text is priced at the input price. The output is one token per
    printed character of the window plus `TYPICAL_WINDOW_OUTPUT_TOKENS`, up to
    ``max_output_tokens``. While projection's verifier is on, each window also has
    one verifier request, priced the same way with the answer added to its own
    text, and a verdict as long as the answer. Its instructions are counted at the
    projector's length. The request count is the first request and every check
    retry of each.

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
    asked = 0
    for reviewed, window in enumerate(windows):
        shared = math.ceil(window.shared_chars / PROMPT_CHARS_PER_TOKEN)
        own = math.ceil(window.own_chars / PROMPT_CHARS_PER_TOKEN)
        answer = min(
            settings.max_output_tokens,
            window.printed_chars + TYPICAL_WINDOW_OUTPUT_TOKENS,
        )
        if not window.answered:
            expected.append(
                _price(
                    cache_read_tokens=(
                        shared if asked >= settings.concurrent_requests else 0
                    ),
                    config=config,
                    input_tokens=shared + own,
                    model=model,
                    output_tokens=answer,
                )
            )
            asked += 1
        if verify:
            expected.append(
                _price(
                    cache_read_tokens=(
                        shared if reviewed >= settings.concurrent_requests else 0
                    ),
                    config=config,
                    input_tokens=shared + own + answer,
                    model=model,
                    output_tokens=answer,
                )
            )
    reviews = len(windows) if verify else 0
    return StepEstimate(
        breaks=None,
        expected_usd=_sum_or_none(expected),
        model=model,
        name="projection",
        pages=None,
        requests_max=(asked + reviews) * (settings.check_retries + 1),
        reused=not windows,
        verifier=verify and bool(windows),
    )


def estimate_run(
    *, config: Config, spent_usd: Decimal, steps: Sequence[StepEstimate]
) -> CostEstimate:
    """Add up the estimates of the steps a run will perform.

    The run is over ``max_cost`` when it is set and the folder's spend plus the
    expected cost exceeds it, or a step that will send requests has no known price.

    Parameters
    ----------
    config
        The run's settings.
    spent_usd
        What the output folder has recorded so far.
    steps
        Each step's estimate, in the order the steps run.

    Returns
    -------
    CostEstimate
        The steps, their expected cost, the folder's spend, whether the run would go
        over ``max_cost``, and one warning per model with no known price, in step
        order.
    """

    sending = [step for step in steps if not step.reused]
    unpriced = list(
        dict.fromkeys(step.model for step in sending if step.expected_usd is None)
    )
    expected = _sum_or_none([step.expected_usd for step in sending])
    over = (
        config.max_cost is not None
        and bool(sending)
        and (expected is None or spent_usd + expected > config.max_cost)
    )
    return CostEstimate(
        expected_usd=expected,
        max_cost=config.max_cost,
        over_max_cost=over,
        priced=not unpriced,
        spent_usd=spent_usd,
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
                    config=config,
                    input_tokens=request,
                    model=model,
                    output_tokens=answer,
                )
            )
        if reviewed:
            expected.append(
                _price(
                    config=config,
                    input_tokens=request + answer,
                    model=model,
                    output_tokens=answer,
                )
            )

    requests = int(asked) + int(reviewed)
    return StepEstimate(
        breaks=None,
        expected_usd=_sum_or_none(expected),
        model=model,
        name="schema",
        pages=None,
        requests_max=requests * (settings.check_retries + 1),
        reused=not requests,
        verifier=reviewed,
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
    and gives `TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS`. The expected cost ignores prompt
    caching, so it overestimates the input's cost. The request count is the first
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
    if reused:
        return StepEstimate(
            breaks=None,
            expected_usd=Decimal(0),
            model=model,
            name="survey",
            pages=None,
            requests_max=0,
            reused=True,
            verifier=False,
        )

    settings = config.advanced.survey
    longest = settings.max_output_tokens
    attempts = settings.check_retries + 1
    verify = config.verify_survey
    pdf_tokens = page_count * config.survey_model.profile.pdf_tokens_per_page
    survey_input = pdf_tokens + math.ceil(prompt_chars / PROMPT_CHARS_PER_TOKEN)
    expected = [
        _price(
            config=config,
            input_tokens=survey_input,
            model=model,
            output_tokens=TYPICAL_OUTPUT_TOKENS,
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

    agents = 2 if verify else 1
    return StepEstimate(
        breaks=None,
        expected_usd=_sum_or_none(expected),
        model=model,
        name="survey",
        pages=None,
        requests_max=agents * attempts,
        reused=False,
        verifier=verify,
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
    gives a verdict as long as the answer. The expected cost ignores prompt caching,
    so it overestimates the input's cost. The request count is the first request and
    every check retry of each.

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
    attempts = settings.check_retries + 1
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
                        input_tokens=tokens + answer,
                        model=model,
                        output_tokens=answer,
                    )
                )
    every = [*translations, *plain]
    asked = [size for size in every if not size.answered]
    reviewed = every if verify else []

    return StepEstimate(
        breaks=None,
        expected_usd=_sum_or_none(expected),
        model=model,
        name="translation",
        pages=None,
        requests_max=(len(asked) + len(reviewed)) * attempts,
        reused=not every,
        verifier=verify and bool(every),
    )


def format_usd(amount: Decimal) -> str:
    """Format an amount of US dollars for display.

    Parameters
    ----------
    amount
        The amount.

    Returns
    -------
    str
        Cents for amounts from one cent up, four decimals below that.

    Examples
    --------
    >>> format_usd(Decimal("1.2345")), format_usd(Decimal("0.00412"))
    ('$1.23', '$0.0041')
    """

    if 0 < amount < Decimal("0.01"):
        return f"${amount:.4f}"
    return f"${amount:,.2f}"
