"""Asking the model about breaks, chains, the outline and plain versions.

A decision request carries the break's two pages, each a text part and its upright
image, then a text part with both judgments and the survey's hints. A chain request
carries, for each of the chain's pages, a text part about it and its upright image,
then a text part with what the verdicts say about the chain. When that request is
longer than the model's context window, the chain is joined in windows of pages that
share a page, in reading order, one request each, and a window whose request is still
too long is cut in two the same way. A window after the first carries, before the
text about the verdicts, the units of the earlier windows that it continues, and its
answer is checked with the earlier units. The outline request
carries the whole PDF, attached as the survey attaches it, then a text part with the
heading and contents-page units, the bookmarks and the survey's profile. When the
provider rejects it as longer than the model's context window, its text form goes
instead, one text part with every unit of the document too and no PDF. A
plain-version request carries one text part with a batch of texts. Translation sends
its plain-version requests through `ask_simplifier` and `verify_plain` too, with its
own model and settings in `StepModel`, so their errors are translation's. The domain
schema sends its requests through `run_with_pdf_or_text` with its own model and
settings, so their errors are the domain schema's, and projection sends its requests
through `run_agent` with its own model and settings, so their errors are
projection's. A verifier request carries the
request of the answer it reviews, then a text part with that answer and the checks it
still fails. Every request ends with a cache point, so retries read all of it from the
provider's prompt cache. Anthropic requests also cache the instructions, which are the
same for every request of one kind in a run. Google and OpenAI cache such prefixes
themselves. Every request streams, since an answer may hold up to the step's
``max_output_tokens`` tokens.
"""

# Standard Library
import json

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from functools import partial
from typing import Literal

# Third Party Library
from loguru import logger
from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.exceptions import (
    ContentFilterError,
    OutputTokenLimitExceeded,
    UnexpectedModelBehavior,
)
from pydantic_ai.messages import CachePoint, UserContent

# Package Library
from pydelity.assembling.agents import (
    OUTLINE_LABEL,
    chain_label,
    create_chain_agent,
    create_outline_agent,
    create_plain_agent,
    create_verifier_agent,
    plain_label,
    window_label,
)
from pydelity.assembling.chains import (
    ChainContext,
    OutlineContext,
    WindowContext,
    window_context,
)
from pydelity.assembling.prompts import (
    ChainPrompts,
    DecisionPrompts,
    PlainBatch,
    arbiter_instructions,
    decide_break,
    join_chain,
    join_window,
    joiner_instructions,
    outline_request,
    outliner_instructions,
    plain_request,
    review_text,
    simplifier_instructions,
    verifier_instructions,
)
from pydelity.assembling.schemas import (
    AnswerVerification,
    AssemblyCheckResult,
    ChainAnswer,
    ChainUnit,
    ChainVerifierVerdict,
    ChainWindow,
    DecisionVerifierVerdict,
    OutlineAnswer,
    OutlineVerifierVerdict,
    PdfAnswerVerification,
    PlainAnswer,
    PlainVerifierVerdict,
    TextOnlyPlainAnswer,
    TextOnlyPlainVerifierVerdict,
)
from pydelity.assembling.validators import (
    check_results,
    run_checks,
    run_outline_checks,
    run_plain_checks,
    run_window_checks,
)
from pydelity.config.schemas import (
    AssemblyConfig,
    Config,
    ProjectionConfig,
    SchemaConfig,
    TranslationConfig,
)
from pydelity.costs.budget import (
    _CHAIN_WINDOWS,
    _PDF_TRANSPORT,
    _TEXT_FALLBACK,
    TYPICAL_CHAIN_OUTPUT_TOKENS,
    TYPICAL_OUTLINE_OUTPUT_TOKENS,
    AssemblyRequestSize,
    _Job,
    estimate_assembly,
)
from pydelity.errors import (
    AssemblyError,
    ProjectionError,
    ProviderError,
    SchemaError,
    TranslationError,
)
from pydelity.extracting.rendering import UprightImage
from pydelity.extracting.schemas import PageFile
from pydelity.providers.factory import _run_model
from pydelity.providers.ledger_model import LedgerModel, _fallback, _Picture
from pydelity.providers.profiles import ModelChoice, PdfTransport
from pydelity.providers.uploads import (
    attach_pdf,
    is_missing_file,
    replace_missing_upload,
    with_upload_error,
)
from pydelity.review import AssemblyCheckName, BreakCheckName, CheckFailure
from pydelity.utils.check_retries import RetryRule, mark_kept
from pydelity.utils.fingerprints import prompt_hash
from pydelity.utils.pdf import PdfInfo
from pydelity.verifying.agents import create_break_agent
from pydelity.verifying.llm import BreakAnswer
from pydelity.verifying.schemas import BreakCheckResult, BreakFile, BreakVerdict
from pydelity.verifying.validators import check_results as break_check_results
from pydelity.verifying.validators import run_checks as run_break_checks

# The error each step raises when it gets no usable answer, by `StepModel.step`.
_ERROR_TYPES: dict[
    str, type[AssemblyError | ProjectionError | SchemaError | TranslationError]
] = {
    "assembly": AssemblyError,
    "projection": ProjectionError,
    "schema": SchemaError,
    "translation": TranslationError,
}

# The fewest pages a window of a chain's pages holds: a window shares its first page
# with the window before it, so it is never cut smaller.
_WINDOW_PAGES = 2

# The names of assembly's agents that decide a break, join a chain, make the outline,
# write plain versions and review an answer, in the ledger and in errors.
ARBITER = "arbiter"
JOINER = "joiner"
OUTLINER = "outliner"
SIMPLIFIER = "simplifier"
VERIFIER = "verifier"


@dataclass(frozen=True)
class _ChainRequest:
    """One request about a chain, or about one window of its pages.

    Attributes
    ----------
    about
        What the request is about, for the log and errors, such as ``Chain
        u-p0003-007 across pages 4 to 6``.
    checks
        Each check's failures on an answer, from `run_checks` for a whole chain or
        `run_window_checks` for a window.
    images
        The upright image of each of the request's pages, in page order.
    page_index
        The request's first page (0-based), for the ledger.
    prompts
        The request's prompts.
    target
        What the ledger records the request as being about, such as
        ``u-p0003-007``.
    """

    about: str
    checks: Callable[[ChainAnswer], dict[AssemblyCheckName, list[CheckFailure]]]
    images: list[UprightImage]
    page_index: int
    prompts: ChainPrompts
    target: str


@dataclass
class _InWindows:
    """A chain's pages joined in windows, one request each, in reading order.

    Attributes
    ----------
    context
        The chain's context.
    images
        The upright image of each of the chain's pages, in page order.
    model
        The step's model and settings.
    saved
        Earlier window answers to reuse when their inputs still match.
    verify
        Whether assembly's verifier reviews each window's answer.
    attempts
        How many answers the joiner gave for the windows asked so far.
    joined
        Whether every kept answer so far joins the chain.
    originals
        The joiner decisions made in this run, by window target.
    reasons
        The reason of each window's kept answer, in order, or only the reason of the
        answer that cannot join the chain.
    stopped
        Whether no more windows are asked: a window's kept answer cannot join the
        chain or still fails a check, so the chain stays split.
    units
        The chain so far: the units of the windows' kept answers.
    windows
        Each window's record, in order.
    """

    context: ChainContext
    images: list[UprightImage]
    model: "StepModel"
    verify: bool
    saved: Sequence[ChainWindow]
    attempts: int = 0
    joined: bool = True
    originals: dict[str, "ChainResult"] = field(default_factory=dict)
    reasons: list[str] = field(default_factory=list)
    stopped: bool = False
    units: list[ChainUnit] = field(default_factory=list)
    windows: list[ChainWindow] = field(default_factory=list)

    async def _answer(
        self, request: _ChainRequest, *, key: str
    ) -> tuple[ChainAnswer, int, list[AssemblyCheckResult]]:
        """Keep each window answer with its own attempts and check results."""

        for saved in self.saved:
            if saved.fingerprint == key:
                return saved.answer, saved.attempts, saved.checks
        with _fallback(
            condition=_CHAIN_WINDOWS,
            reason="Joining a chain window",
            typical=TYPICAL_CHAIN_OUTPUT_TOKENS,
        ):
            result = await _ask_chain(request, model=self.model)
        self.originals[request.target] = result
        checks = check_results(attempts=result.attempts, failures=result.failures)
        return result.answer, result.attempts, checks

    async def _forecast(
        self, parent: _Job, *, windows: Sequence[tuple[int, int]]
    ) -> None:
        """Price the windows added by a split or a corrected stopping point."""

        children = {}
        answer_format = len(json.dumps(ChainAnswer.model_json_schema()))
        for start, end in windows:
            window = self._window(end=end, start=start)
            prompts = join_window(window, instructions=self.model.settings.instructions)
            size = _chain_size(prompts, answer_format=answer_format, review=None)
            job = self._job(agent=JOINER, first=start, last=end)
            children[job] = estimate_assembly(
                chains=[size], config=self.model.model._config
            )
        await self.model.model._split(parent, children=children)

    @staticmethod
    def _halves(*, first: int, last: int) -> list[tuple[int, int]]:
        """Keep the middle page in both windows to cover every break."""

        middle = (first + last + 1) // 2
        return [(first, middle), (middle, last)]

    def _job(self, *, agent: str, first: int, last: int) -> _Job:
        """Identify the whole chain or a window by the pages it covers."""

        chain = self.context.chain
        pages = chain.pages
        target = chain.unit_id
        if first or last != len(pages) - 1:
            target = _window_target(target, first=pages[first], last=pages[last])
        return _Job(agent=agent, page_index=pages[first], target=target)

    def _window(self, *, end: int, start: int) -> WindowContext:
        """Gather the current context for a window in the chain."""

        pages = self.context.chain.pages
        return window_context(
            self.context,
            first_page_index=pages[start],
            last_page_index=pages[end],
            so_far=self.units,
        )

    async def ask(self, start: int, end: int) -> bool:
        """Ask about the window of the chain's pages at positions ``start`` to ``end``.

        When the verifier is on, it reviews the window's answer right away, and its
        correction is kept when the chain so far passes every check with it.

        Parameters
        ----------
        start
            The position of the window's first page among the chain's pages.
        end
            The position of its last page, inclusive.

        Returns
        -------
        bool
            ``True`` when the window's answer was kept, ``False`` when the window's
            request was too long and its pages are to be cut in two.

        Raises
        ------
        AssemblyError
            If the joiner or the verifier refuses, runs out of output tokens, or never
            gives an answer that matches its format.
        ProviderError
            If a request fails for another reason than its length, the window of two
            pages is too long, or the verifier's request is too long.
        """

        window = self._window(end=end, start=start)
        request = _window_request(
            window,
            images=self.images[start : end + 1],
            instructions=self.model.settings.instructions,
        )
        key = prompt_hash(request.prompts, window.earlier)
        try:
            answer, attempts, checks = await self._answer(key=key, request=request)
        except ProviderError as error:
            _cut_in_two(
                error, about=request.about, model=self.model, pages=len(window.pages)
            )
            return False
        kept = answer
        verification = None
        if self.verify:
            with _fallback(
                condition=_CHAIN_WINDOWS,
                reason="Reviewing a chain window",
                typical=TYPICAL_CHAIN_OUTPUT_TOKENS,
            ):
                verification = await _review_chain(
                    request, answer=kept, model=self.model
                )
            corrected = verification.verdict.corrected
            if verification.correction_applied and corrected is not None:
                kept = corrected
        failures = mark_kept(
            failures=request.checks(kept), review=verification, saved=checks
        )
        self.attempts += attempts
        self.windows.append(
            ChainWindow(
                answer=answer,
                attempts=attempts,
                checks=check_results(attempts=attempts, failures=failures),
                fingerprint=key,
                first_page_index=window.first_page_index,
                last_page_index=window.last_page_index,
                verification=verification,
            )
        )
        if kept.joined:
            self.units = [*window.earlier, *kept.units]
            self.reasons.append(kept.reason)
        else:
            self.joined = False
            self.reasons = [kept.reason]
        self.stopped = not kept.joined or any(failures.values())
        return True

    async def each(self) -> None:
        """Join the chain in page order, keeping saved cuts until a new split.

        When a review corrects the last saved window to keep joining, the
        remaining windows need both answers and reviews.

        Raises
        ------
        AssemblyError
            If the joiner or the verifier gives no usable answer.
        ProviderError
            If a request fails for another reason than its length, a window of two
            pages is too long, or a verifier's request is too long.
        """

        pages = self.context.chain.pages
        last = len(pages) - 1
        pending = self._halves(first=0, last=last)
        if not self.saved:
            await self._forecast(
                self._job(agent=JOINER, first=0, last=last), windows=pending
            )

        while pending and not self.stopped:
            start, end = pending.pop(0)
            was_split = any(
                item.first_page_index == pages[start]
                and item.last_page_index < pages[end]
                for item in self.saved
            )
            if was_split:
                pending[:0] = self._halves(first=start, last=end)
            elif not await self.ask(end=end, start=start):
                halves = self._halves(first=start, last=end)
                await self._forecast(
                    self._job(agent=JOINER, first=start, last=end), windows=halves
                )
                pending[:0] = halves
            elif (
                pending
                and not self.stopped
                and self.saved
                and pages[end] == self.saved[-1].last_page_index
            ):
                await self._forecast(
                    self._job(agent=VERIFIER, first=start, last=end), windows=pending
                )


async def _ask_chain(request: _ChainRequest, *, model: "StepModel") -> "ChainResult":
    """Ask the joiner about a chain or a window of its pages, with the checks enforced.

    Parameters
    ----------
    request
        The request.
    model
        The step's model and settings. Requests are recorded for the request's first
        page, the joiner and the request's target.

    Returns
    -------
    ChainResult
        The accepted answer, the number of answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format.
    ProviderError
        If a request fails after the provider retries.
    """

    label = f"{request.about}, {JOINER}"
    retry_rule: RetryRule[AssemblyCheckName] = RetryRule()
    created = create_chain_agent(
        check_retries=model.settings.check_retries,
        checks=request.checks,
        instructions=request.prompts.system_message,
        label=label,
        model=model.model.for_target(
            agent=JOINER, page_index=request.page_index, target=request.target
        ),
        retry_rule=retry_rule,
    )
    result = await run_agent(
        created,
        content=[
            *_chain_content(
                choice=model.choice, images=request.images, prompts=request.prompts
            ),
            CachePoint(),
        ],
        model=model,
        where=label,
    )
    return ChainResult(
        answer=result.output,
        attempts=result.usage.requests,
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


def _break_label(earlier: PageFile) -> str:
    """Name a break for errors.

    Parameters
    ----------
    earlier
        The page file of the page before the break.

    Returns
    -------
    str
        Such as ``Break after page 3 (pages 3 and 4)``.
    """

    number = earlier.page_index + 1
    return f"Break after page {number} (pages {number} and {number + 1})"


def _cannot_cut(error: ProviderError, *, step: str) -> ProviderError:
    """Say what to do when a window of two pages of a chain is still too long.

    Parameters
    ----------
    error
        The provider's rejection of the window's request.
    step
        The step whose model rejected it, such as ``assembly``.

    Returns
    -------
    ProviderError
        A copy of ``error`` whose message ends with what to do.
    """

    return ProviderError(
        f"{error._diagnostic} Two pages are the smallest window of a chain's pages. "
        f"Set advanced.{step}.model to a model with a larger context window.",
        context_window_exceeded=True,
        model=error.model,
        provider=error.provider,
        provider_message=error.provider_message,
        status_code=error.status_code,
        temporary=error.temporary,
        upload_error=error.upload_error,
    )._for_display()


def _chain_content(
    *, choice: ModelChoice, images: list[UprightImage], prompts: ChainPrompts
) -> list[UserContent]:
    """Put together a chain request's parts: each page's text and image, the links.

    A window's request after the first also carries the units it continues before
    the links.

    Parameters
    ----------
    choice
        The step's model, whose provider decides the images' detail value.
    images
        The upright image of each of the chain's pages, in page order.
    prompts
        The request's prompts, for its text parts.

    Returns
    -------
    list[UserContent]
        Each page's text and image, then the earlier windows' units a window
        continues, when it has them, then the text about the verdicts. Each image
        carries the provider's detail value, if it takes one.
    """

    content: list[UserContent] = []
    for text, image in zip(prompts.page_texts, images, strict=True):
        content += [text, _Picture(choice=choice, image=image)]
    if prompts.continued_text is not None:
        content.append(prompts.continued_text)
    return [*content, prompts.links_text]


def _chain_size(
    prompts: ChainPrompts, *, answer_format: int, review: int | None
) -> AssemblyRequestSize:
    """Measure one join request, including units carried from an earlier window."""

    return AssemblyRequestSize(
        answered=review is not None,
        chars=len(prompts.system_message)
        + sum(map(len, prompts.page_texts))
        + len(prompts.continued_text or "")
        + len(prompts.links_text)
        + answer_format,
        images=len(prompts.page_texts),
        pdf_pages=0,
        review_chars=review,
    )


def _cut_in_two(
    error: ProviderError, *, about: str, model: "StepModel", pages: int
) -> None:
    """Raise a chain request's error unless it was too long and can be cut in two.

    Parameters
    ----------
    error
        The request's error.
    about
        What the request is about, for the log.
    model
        The step's model and settings.
    pages
        How many pages the request carried.

    Raises
    ------
    ProviderError
        ``error``, unless the request was longer than the model's context window,
        and then for a request about two pages, `_cannot_cut`'s.
    """

    if not error.context_window_exceeded:
        raise error
    if pages <= _WINDOW_PAGES:
        raise _cannot_cut(error, step=model.step) from error
    logger.info(
        "{about}, {agent}: the request is too long for the {step} model, {setting}, "
        "so its pages are cut into two windows that share a page",
        about=about,
        agent=JOINER,
        setting=model.choice.setting,
        step=model.step,
    )


def _decision_content(
    *, choice: ModelChoice, images: list[UprightImage], prompts: DecisionPrompts
) -> list[UserContent]:
    """Put together a decision request's parts: both pages, then the judgments.

    Parameters
    ----------
    choice
        The step's model, whose provider decides the images' detail value.
    images
        The upright images of the page before the break and the page after it.
    prompts
        The request's prompts, for its text parts.

    Returns
    -------
    list[UserContent]
        The text and image of the page before the break, the same for the page after
        it, then the text with both judgments and the survey's hints.
    """

    earlier_image, later_image = images
    return [
        prompts.earlier_text,
        _Picture(choice=choice, image=earlier_image),
        prompts.later_text,
        _Picture(choice=choice, image=later_image),
        prompts.judgments_text,
    ]


async def _review_chain(
    request: _ChainRequest, *, answer: ChainAnswer, model: "StepModel"
) -> AnswerVerification[ChainVerifierVerdict]:
    """Ask the verifier to review an answer about a chain or a window of its pages.

    The verifier's correction is checked with the request's checks, and the
    request's retry rule decides whether it goes back.

    Parameters
    ----------
    request
        The request the answer was given for.
    answer
        The joiner's accepted answer.
    model
        The step's model and settings. Requests are recorded for the request's first
        page, the verifier and the request's target.

    Returns
    -------
    AnswerVerification[ChainVerifierVerdict]
        The review, with whether its correction is used.

    Raises
    ------
    AssemblyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    def check_correction(
        verdict: ChainVerifierVerdict,
    ) -> dict[AssemblyCheckName, list[CheckFailure]]:
        """Run the checks on the verdict's correction, if it has one."""

        corrected = verdict.corrected
        return {} if corrected is None else request.checks(corrected)

    label = f"{request.about}, {VERIFIER}"
    retry_rule: RetryRule[AssemblyCheckName] = RetryRule()
    created = create_verifier_agent(
        check_retries=model.settings.check_retries,
        correction_failures=check_correction,
        instructions=verifier_instructions(
            joiner_instructions(None),
            instructions=model.settings.instructions,
            subject=model.step,
        ),
        label=label,
        model=model.model.for_target(
            agent=VERIFIER, page_index=request.page_index, target=request.target
        )._reviewing(answer),
        retry_rule=retry_rule,
        shown="the pages",
        verdict_type=ChainVerifierVerdict,
    )
    result = await run_agent(
        created,
        content=[
            *_chain_content(
                choice=model.choice, images=request.images, prompts=request.prompts
            ),
            review_text(answer, failures=request.checks(answer)),
            CachePoint(),
        ],
        model=model,
        where=label,
    )
    verdict, attempts = result.output, result.usage.requests
    return _verification(
        verdict,
        attempts=attempts,
        checks=check_results(
            {} if verdict.corrected is None else retry_rule.kept, attempts=attempts
        ),
        verification_type=AnswerVerification[ChainVerifierVerdict],
    )


def _verification[
    VerdictT: ChainVerifierVerdict
    | DecisionVerifierVerdict
    | OutlineVerifierVerdict
    | PlainVerifierVerdict
](
    verdict: VerdictT,
    *,
    attempts: int,
    checks: Sequence[AssemblyCheckResult | BreakCheckResult],
    verification_type: type[AnswerVerification[VerdictT]],
) -> AnswerVerification[VerdictT]:
    """Record the verifier's review, using its correction when it passes every check.

    Parameters
    ----------
    verdict
        The verdict the verifier gave.
    attempts
        How many verdicts the verifier gave.
    checks
        Each check's result on the verdict's correction, empty when it has none.
    verification_type
        The review's model for the kind of answer reviewed.

    Returns
    -------
    AnswerVerification[VerdictT]
        The review, with the checks a correction that is not used still fails.
    """

    applied = verdict.corrected is not None and all(check.passed for check in checks)
    return verification_type(
        attempts=attempts,
        correction_applied=applied,
        correction_failures=[]
        if applied
        else [check for check in checks if not check.passed],
        verdict=verdict,
    )


def _whole_request(
    context: ChainContext, *, images: list[UprightImage], instructions: str | None
) -> _ChainRequest:
    """Make the request about a chain with every page.

    Parameters
    ----------
    context
        The chain's context.
    images
        The upright image of each of the chain's pages, in page order.
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    _ChainRequest
        The request, checked with every check against the chain, and recorded for
        the chain's first page and unit ID.
    """

    chain = context.chain
    return _ChainRequest(
        about=chain_label(context),
        checks=partial(run_checks, context=context),
        images=images,
        page_index=chain.pages[0],
        prompts=join_chain(context, instructions=instructions),
        target=chain.unit_id,
    )


def _window_request(
    window: WindowContext, *, images: list[UprightImage], instructions: str | None
) -> _ChainRequest:
    """Make the request about one window of a chain's pages.

    Parameters
    ----------
    window
        The window.
    images
        The upright image of each of the window's pages, in page order.
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    _ChainRequest
        The request, checked with `run_window_checks`, and recorded for the window's
        first page and a target that names the chain and the window's pages.
    """

    return _ChainRequest(
        about=window_label(window),
        checks=partial(run_window_checks, window=window),
        images=images,
        page_index=window.first_page_index,
        prompts=join_window(window, instructions=instructions),
        target=_window_target(
            window.context.chain.unit_id,
            first=window.first_page_index,
            last=window.last_page_index,
        ),
    )


def _window_target(unit: str, *, first: int, last: int) -> str:
    """Identify a chain window in the estimate and the outgoing request."""

    return f"{unit}, page indexes {first} to {last}"


@dataclass(frozen=True)
class ChainResult:
    """The joiner's accepted answer for a chain.

    Attributes
    ----------
    answer
        The accepted answer.
    attempts
        How many answers the model gave: 1 plus the retries used.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        Each check's failures on the accepted answer, in the order the checks run,
        each with its ``left_because``.
    """

    answer: ChainAnswer
    attempts: int
    exhausted_strict: list[str]
    failures: dict[AssemblyCheckName, list[CheckFailure]]


@dataclass(frozen=True)
class OutlineResult:
    """The outliner's accepted answer.

    Attributes
    ----------
    answer
        The accepted answer.
    as_text
        Whether the request carried the document's text in place of the PDF.
    attempts
        How many answers the model gave: 1 plus the retries used.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        Each check's failures on the accepted answer, in the order the checks run,
        each with its ``left_because``.
    """

    answer: OutlineAnswer
    as_text: bool
    attempts: int
    exhausted_strict: list[str]
    failures: dict[AssemblyCheckName, list[CheckFailure]]


@dataclass(frozen=True)
class PdfOrText[OutputT]:
    """An agent's run, with the PDF or with the document's text in its place.

    Attributes
    ----------
    as_text
        Whether the request carried the document's text in place of the PDF,
        because the request with the PDF was too long for the model's context
        window.
    result
        The run's result, whose output is the accepted answer.
    """

    as_text: bool
    result: AgentRunResult[OutputT]


@dataclass(frozen=True)
class PlainResult:
    """The simplifier's accepted answer for a batch.

    Attributes
    ----------
    answer
        The accepted answer.
    attempts
        How many answers the model gave: 1 plus the retries used.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        The check's failures on the accepted answer, each with its
        ``left_because``.
    """

    answer: PlainAnswer
    attempts: int
    exhausted_strict: list[str]
    failures: dict[AssemblyCheckName, list[CheckFailure]]


@dataclass(frozen=True)
class StepModel:
    """A step's model and settings, shared by every request of a run.

    Assembly's requests use assembly's. Translation's plain-version requests use
    translation's, so their settings, instructions and errors are translation's. The
    domain schema's requests use the domain schema's, and projection's use
    projection's.

    Attributes
    ----------
    choice
        The model setting, split into its provider and model ID.
    model
        The model from `pydelity.providers.factory.build_model`. Each request gets
        its own ledger wrapper of it.
    settings
        The step's settings.
    """

    choice: ModelChoice
    model: LedgerModel
    settings: AssemblyConfig | ProjectionConfig | SchemaConfig | TranslationConfig

    @property
    def concurrent_requests(self) -> int:
        """How many of the step's requests may run at once, from its settings.

        The domain schema has no such setting and sends one request at a time.
        """

        if isinstance(self.settings, SchemaConfig):
            return 1
        return self.settings.concurrent_requests

    @property
    def step(self) -> Literal["assembly", "projection", "schema", "translation"]:
        """The step the requests belong to, from its settings."""

        if isinstance(self.settings, TranslationConfig):
            return "translation"
        if isinstance(self.settings, SchemaConfig):
            return "schema"
        if isinstance(self.settings, ProjectionConfig):
            return "projection"
        return "assembly"


@dataclass(frozen=True)
class WindowsResult:
    """A chain's answer joined in windows of pages.

    Attributes
    ----------
    answer
        The combined answer: the units of the windows' kept answers, the first
        window's first. When a window's kept answer cannot join the chain, that
        answer, with no units.
    attempts
        How many answers the joiner gave for every window.
    originals
        The joiner decisions made in this run, by window target.
    windows
        Each window's record, in reading order.
    """

    answer: ChainAnswer
    attempts: int
    originals: dict[str, ChainResult]
    windows: list[ChainWindow]


async def ask_arbiter(
    break_file: BreakFile,
    *,
    earlier: PageFile,
    images: list[UprightImage],
    later: PageFile,
    model: StepModel,
) -> BreakAnswer:
    """Ask the model to decide a break whose two judgments differ, with the checks.

    The decision is checked with page-break verification's checks, and the request's
    retry rule decides whether it goes back.

    Parameters
    ----------
    break_file
        The break's verdict file, with both judgments and the survey's hints.
    earlier
        The page file of the page before the break.
    images
        The upright images of the page before the break and the page after it.
    later
        The page file of the page after the break.
    model
        The step's model and settings. Requests are recorded for the page before the
        break and the arbiter.

    Returns
    -------
    BreakAnswer
        The accepted decision, the number of answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives a decision
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    prompts = decide_break(
        break_file,
        earlier=earlier,
        instructions=model.settings.instructions,
        later=later,
    )
    retry_rule: RetryRule[BreakCheckName] = RetryRule()
    created = create_break_agent(
        agent=ARBITER,
        check_retries=model.settings.check_retries,
        earlier=earlier,
        instructions=prompts.system_message,
        later=later,
        model=model.model.for_page(agent=ARBITER, page_index=earlier.page_index),
        retry_rule=retry_rule,
    )
    result = await run_agent(
        created,
        content=[
            *_decision_content(choice=model.choice, images=images, prompts=prompts),
            CachePoint(),
        ],
        model=model,
        where=f"{_break_label(earlier)}, {ARBITER}",
    )
    return BreakAnswer(
        attempts=result.usage.requests,
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
        verdict=result.output,
    )


async def ask_joiner(
    context: ChainContext, *, images: list[UprightImage], model: StepModel
) -> ChainResult:
    """Ask the model how a chain's items join, with the checks enforced.

    Parameters
    ----------
    context
        The chain's context.
    images
        The upright image of each of the chain's pages, in page order.
    model
        The step's model and settings. Requests are recorded for the chain's first
        page, the joiner and the chain's unit ID.

    Returns
    -------
    ChainResult
        The accepted answer, the number of answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format.
    ProviderError
        If a request fails after the provider retries.
    """

    request = _whole_request(
        context, images=images, instructions=model.settings.instructions
    )
    return await _ask_chain(request, model=model)


async def ask_outliner(
    context: OutlineContext,
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> OutlineResult:
    """Attach the PDF and ask the model for the outline, with the checks enforced.

    The PDF's upload on the step's provider is reused or made, or the PDF goes inside
    the request when the upload fails. If the provider answers that it no longer has
    the uploaded file, the PDF is uploaded again once and the request starts over.
    When the request with the PDF is too long for the model's context window, its
    text form goes instead, with every unit of the document and no PDF.

    Parameters
    ----------
    context
        The outline's context, with at least one heading unit.
    config
        The run's settings, for the upload and the output folder.
    model
        The step's model and settings. Requests are recorded for the outliner, with
        no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.

    Returns
    -------
    OutlineResult
        The accepted answer, whether it came from the text form, the number of
        answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, or the text form is too long for the
        model's context window too.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    """

    retry_rule: RetryRule[AssemblyCheckName] = RetryRule()

    def request(as_text: bool) -> tuple[Agent[None, OutlineAnswer], list[str]]:
        """Make the outliner's agent and text parts for one form of the request."""

        prompts = outline_request(
            context, as_text=as_text, instructions=model.settings.instructions
        )
        created = create_outline_agent(
            check_retries=model.settings.check_retries,
            context=context,
            instructions=prompts.system_message,
            model=model.model.for_agent(agent=OUTLINER),
            retry_rule=retry_rule,
        )
        return created, [prompts.user_message]

    sent = await run_with_pdf_or_text(
        request,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        typical=TYPICAL_OUTLINE_OUTPUT_TOKENS,
        where=f"{OUTLINE_LABEL}, {OUTLINER}",
    )
    result = sent.result
    return OutlineResult(
        answer=result.output,
        as_text=sent.as_text,
        attempts=result.usage.requests,
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


async def ask_simplifier(batch: PlainBatch, *, model: StepModel) -> PlainResult:
    """Ask the model for a batch's plain versions, with the check enforced.

    Parameters
    ----------
    batch
        The texts to send.
    model
        The step's model and settings. Requests are recorded for the simplifier with
        no page and the target ``batch <n>``.

    Returns
    -------
    PlainResult
        The accepted answer, the number of answers and the check's failures on it.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, for assembly's model.
    ProviderError
        If a request fails after the provider retries.
    TranslationError
        Instead of `AssemblyError`, for translation's model.
    """

    prompts = plain_request(
        batch, instructions=model.settings.instructions, subject=model.step
    )
    retry_rule: RetryRule[AssemblyCheckName] = RetryRule()
    created = create_plain_agent(
        batch=batch,
        check_retries=model.settings.check_retries,
        instructions=prompts.system_message,
        model=model.model.for_target(
            agent=SIMPLIFIER,
            batch=(batch.number, batch.total),
            page_index=None,
            target=f"batch {batch.number}",
        ),
        retry_rule=retry_rule,
    )
    result = await run_agent(
        created,
        content=[prompts.user_message, CachePoint()],
        model=model,
        where=f"{plain_label(batch)}, {SIMPLIFIER}",
    )
    return PlainResult(
        answer=result.output,
        attempts=result.usage.requests,
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


async def join_in_windows(  # noqa: PLR0913 - the chain, request and saved windows
    context: ChainContext,
    *,
    error: ProviderError | None,
    images: list[UprightImage],
    model: StepModel,
    saved: Sequence[ChainWindow],
    verify: bool,
) -> WindowsResult:
    """Join a chain in windows of pages when its request with every page is too long.

    The chain's pages are cut into two windows that share the middle page, and a
    window whose request is too long is cut in two the same way. Windows are asked
    in reading order, and each answer is checked with the earlier windows' units
    against the chain's content up to the window's last page. With ``verify``, each
    window's answer is reviewed right after it is accepted. Once a window's kept
    answer cannot join the chain or still fails a check, no more windows are asked.

    Parameters
    ----------
    context
        The chain's context.
    error
        The provider's error for the chain's request with every page.
    images
        The upright image of each of the chain's pages, in page order.
    model
        The step's model and settings. Requests are recorded for each window's first
        page and a target that names the chain and the window's pages.
    saved
        Earlier window answers to reuse when their inputs still match.
    verify
        Whether assembly's verifier is on.

    Returns
    -------
    WindowsResult
        The combined answer, the joiner's answers and each window's record.

    Raises
    ------
    AssemblyError
        If the joiner or the verifier refuses, runs out of output tokens, or never
        gives an answer that matches its format.
    ProviderError
        ``error``, unless the chain's request was longer than the model's context
        window. Also if a window of two pages is too long, a verifier's request is
        too long, or another request fails after the provider retries.
    """

    pages = len(context.chain.pages)
    if error is not None:
        _cut_in_two(error, about=chain_label(context), model=model, pages=pages)
    windows = _InWindows(
        context=context, images=images, model=model, saved=saved, verify=verify
    )
    await windows.each()
    if windows.stopped:
        await model.model._end_windows(context.chain.unit_id)
    return WindowsResult(
        answer=ChainAnswer(
            joined=windows.joined,
            reason=" ".join(windows.reasons),
            units=windows.units if windows.joined else [],
        ),
        attempts=windows.attempts,
        originals=windows.originals,
        windows=windows.windows,
    )


async def run_agent[OutputT](
    agent: Agent[None, OutputT],
    *,
    content: list[UserContent],
    model: StepModel,
    upload_error: str | None = None,
    where: str,
) -> AgentRunResult[OutputT]:
    """Run an agent once, turning a failed answer into the step's error.

    Every request streams, since its answer may be long.

    Parameters
    ----------
    agent
        The arbiter's, the joiner's, the outliner's, the simplifier's, one of the
        domain schema's, the projector's, or the verifier's agent.
    content
        The request's content.
    model
        The step's model and settings.
    upload_error
        Why the PDF's upload failed, when the request carries the PDF inside it.
    where
        What the request is about and the agent, for the error message, such as
        ``Chain u-p0003-007 across pages 4 to 6, joiner``.

    Returns
    -------
    AgentRunResult[OutputT]
        The run's result, whose output is the accepted answer.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, for assembly's model. The message starts
        with ``where``.
    ProjectionError
        Instead of `AssemblyError`, for projection's model.
    ProviderError
        If a request fails after the provider retries. With ``upload_error`` set,
        the error also gives the upload error.
    SchemaError
        Instead of `AssemblyError`, for the domain schema's model.
    TranslationError
        Instead of `AssemblyError`, for translation's model.
    """

    error_type = _ERROR_TYPES[model.step]
    try:
        return await _run_model(agent=agent, content=content, streamed=True)
    except ProviderError as error:
        if upload_error is None:
            raise
        raise with_upload_error(error, upload_error) from None
    except ContentFilterError:
        raise error_type(f"{where}: the model refused.")._for_display() from None
    except OutputTokenLimitExceeded:
        raise error_type(
            f"{where}: the model used all {model.settings.max_output_tokens:,} output "
            f"tokens before finishing its answer. Raise "
            f"advanced.{model.step}.max_output_tokens, or lower "
            f"advanced.{model.step}.effort."
        )._for_display() from None
    except UnexpectedModelBehavior:
        raise error_type(
            f"{where}: the model gave no usable answer."
        )._for_display() from None


async def run_with_pdf[OutputT](  # noqa: PLR0913 - the request's parts and the PDF
    agent: Agent[None, OutputT],
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    texts: Sequence[str],
    typical: int,
    where: str,
) -> AgentRunResult[OutputT]:
    """Attach the PDF and run an agent once, with the PDF, the texts and a cache point.

    The PDF's upload on the step's provider is reused or made, or the PDF goes inside
    the request when the upload fails. If the provider answers that it no longer has
    the uploaded file, the PDF is uploaded again once and the request starts over.

    Parameters
    ----------
    agent
        The agent: the outliner's, one of the domain schema's, or a verifier's for
        one of their answers.
    config
        The run's settings, for the upload and the output folder.
    model
        The step's model and settings.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.
    texts
        The text parts sent after the PDF.
    typical
        Expected output tokens for a replacement request.
    where
        What the request is about and the agent, for the error message.

    Returns
    -------
    AgentRunResult[OutputT]
        The run's result, whose output is the accepted answer.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, for assembly's model.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    SchemaError
        Instead of `AssemblyError`, for the domain schema's model.
    """

    attachment = await attach_pdf(
        choice=model.choice,
        config=config,
        model=model.model,
        output_folder=config.output_folder,
        pdf=pdf,
        request_timeout_seconds=model.settings.request_timeout_seconds,
    )
    on_attached(attachment.transport)
    try:
        return await run_agent(
            agent,
            content=[attachment.content, *texts, CachePoint()],
            model=model,
            upload_error=attachment.upload_error,
            where=where,
        )
    except ProviderError as error:
        if not is_missing_file(error, attachment):
            raise
    attachment = await replace_missing_upload(
        attachment=attachment,
        choice=model.choice,
        config=config,
        model=model.model,
        output_folder=config.output_folder,
        pdf=pdf,
        request_timeout_seconds=model.settings.request_timeout_seconds,
    )
    on_attached(attachment.transport)
    with _fallback(
        condition=_PDF_TRANSPORT,
        reason=f"{where} after replacing the PDF upload",
        typical=typical,
    ):
        return await run_agent(
            agent,
            content=[attachment.content, *texts, CachePoint()],
            model=model,
            upload_error=attachment.upload_error,
            where=where,
        )


async def run_with_pdf_or_text[OutputT](  # noqa: PLR0913 - the request's forms and the PDF
    request: Callable[[bool], tuple[Agent[None, OutputT], list[str]]],
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    typical: int,
    where: str,
) -> PdfOrText[OutputT]:
    """Run an agent with the PDF, or with the document's text when that is too long.

    The request goes first with the PDF, as `run_with_pdf` sends it. When the
    provider rejects it as longer than the model's context window, its text form goes
    instead, with the text parts and a cache point and no PDF.

    Parameters
    ----------
    request
        Makes the agent and the text parts of the request with the PDF when given
        ``False``, and of its text form when given ``True``.
    config
        The run's settings, for the upload and the output folder.
    model
        The step's model and settings.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.
    typical
        Expected output tokens for a replacement request.
    where
        What the request is about and the agent, for the log and error messages.

    Returns
    -------
    PdfOrText[OutputT]
        The run's result, and whether it came from the text form.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, or the text form is too long for the
        model's context window too, for assembly's model.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries for another reason than its
        length.
    SchemaError
        Instead of `AssemblyError`, for the domain schema's model.
    """

    created, texts = request(False)
    try:
        result = await run_with_pdf(
            created,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
            texts=texts,
            typical=typical,
            where=where,
        )
    except ProviderError as error:
        if not error.context_window_exceeded:
            raise
    else:
        return PdfOrText(as_text=False, result=result)
    setting = model.choice.setting
    logger.info(
        "{where}: the request with the PDF is too long for the {step} model, "
        "{setting}, so it goes again with the document's text in place of the PDF",
        setting=setting,
        step=model.step,
        where=where,
    )
    created, texts = request(True)
    try:
        with _fallback(
            condition=_TEXT_FALLBACK,
            reason=f"{where} with text after the PDF exceeded the context window",
            typical=typical,
        ):
            result = await run_agent(
                created, content=[*texts, CachePoint()], model=model, where=where
            )
    except ProviderError as error:
        if not error.context_window_exceeded:
            raise
        raise _ERROR_TYPES[model.step](
            f"{where}: the document's text is too long for one request to the "
            f"{model.step} model, {setting}, even with no PDF. Set "
            f"advanced.{model.step}.model to a model with a larger context window."
        )._for_display() from error
    return PdfOrText(as_text=True, result=result)


async def verify_chain(
    context: ChainContext,
    *,
    answer: ChainAnswer,
    images: list[UprightImage],
    model: StepModel,
) -> AnswerVerification[ChainVerifierVerdict]:
    """Ask the verifier to review a chain's answer, with the checks enforced.

    The verifier's correction is checked, and the request's retry rule decides
    whether it goes back.

    Parameters
    ----------
    context
        The chain's context.
    answer
        The joiner's accepted answer.
    images
        The upright image of each of the chain's pages, in page order.
    model
        The step's model and settings. Requests are recorded for the chain's first
        page, the verifier and the chain's unit ID.

    Returns
    -------
    AnswerVerification[ChainVerifierVerdict]
        The review, with whether its correction is used.

    Raises
    ------
    AssemblyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    request = _whole_request(context, images=images, instructions=None)
    return await _review_chain(request, answer=answer, model=model)


async def verify_decision(  # noqa: PLR0913 - the break's pages and verdict file
    break_file: BreakFile,
    *,
    answer: BreakVerdict,
    earlier: PageFile,
    images: list[UprightImage],
    later: PageFile,
    model: StepModel,
) -> AnswerVerification[DecisionVerifierVerdict]:
    """Ask the verifier to review a decision on a break, with the checks enforced.

    The verifier's correction is checked with page-break verification's checks, and
    the request's retry rule decides whether it goes back.

    Parameters
    ----------
    break_file
        The break's verdict file, with both judgments and the survey's hints.
    answer
        The arbiter's accepted decision.
    earlier
        The page file of the page before the break.
    images
        The upright images of the page before the break and the page after it.
    later
        The page file of the page after the break.
    model
        The step's model and settings. Requests are recorded for the page before the
        break and the verifier.

    Returns
    -------
    AnswerVerification[DecisionVerifierVerdict]
        The review, with whether its correction is used.

    Raises
    ------
    AssemblyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    def check_correction(
        verdict: DecisionVerifierVerdict,
    ) -> dict[BreakCheckName, list[CheckFailure]]:
        """Run page-break verification's checks on the verdict's correction."""

        corrected = verdict.corrected
        return {} if corrected is None else run_break_checks(corrected, earlier, later)

    label = f"{_break_label(earlier)}, {VERIFIER}"
    prompts = decide_break(break_file, earlier=earlier, instructions=None, later=later)
    retry_rule: RetryRule[BreakCheckName] = RetryRule()
    created = create_verifier_agent(
        check_retries=model.settings.check_retries,
        correction_failures=check_correction,
        instructions=verifier_instructions(
            arbiter_instructions(None),
            instructions=model.settings.instructions,
            subject=model.step,
        ),
        label=label,
        model=model.model.for_page(
            agent=VERIFIER, page_index=earlier.page_index
        )._reviewing(answer),
        retry_rule=retry_rule,
        shown="the two pages",
        verdict_type=DecisionVerifierVerdict,
    )
    result = await run_agent(
        created,
        content=[
            *_decision_content(choice=model.choice, images=images, prompts=prompts),
            review_text(answer, failures=run_break_checks(answer, earlier, later)),
            CachePoint(),
        ],
        model=model,
        where=label,
    )
    verdict, attempts = result.output, result.usage.requests
    return _verification(
        verdict,
        attempts=attempts,
        checks=break_check_results(
            {} if verdict.corrected is None else retry_rule.kept, attempts=attempts
        ),
        verification_type=AnswerVerification[DecisionVerifierVerdict],
    )


async def verify_outline(  # noqa: PLR0913 - the outline's parts and the PDF
    context: OutlineContext,
    *,
    answer: OutlineAnswer,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> PdfAnswerVerification[OutlineVerifierVerdict]:
    """Attach the PDF and ask the verifier to review the outline, checks enforced.

    The PDF is attached as for the outline's request, and the review's text form
    goes instead when the review with the PDF is too long for the model's context
    window.

    Parameters
    ----------
    context
        The outline's context.
    answer
        The outliner's accepted answer.
    config
        The run's settings, for the upload and the output folder.
    model
        The step's model and settings. Requests are recorded for the verifier, with
        no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.

    Returns
    -------
    PdfAnswerVerification[OutlineVerifierVerdict]
        The review, with whether its correction is used and the PDF its request
        carried.

    Raises
    ------
    AssemblyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format, or the text form is too long for the
        model's context window too.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    """

    def check_correction(
        verdict: OutlineVerifierVerdict,
    ) -> dict[AssemblyCheckName, list[CheckFailure]]:
        """Run the checks on the verdict's correction, if it has one."""

        corrected = verdict.corrected
        return {} if corrected is None else run_outline_checks(corrected, context)

    label = f"{OUTLINE_LABEL}, {VERIFIER}"
    retry_rule: RetryRule[AssemblyCheckName] = RetryRule()

    def request(
        as_text: bool,
    ) -> tuple[Agent[None, OutlineVerifierVerdict], list[str]]:
        """Make the verifier's agent and text parts for one form of the review."""

        created = create_verifier_agent(
            check_retries=model.settings.check_retries,
            correction_failures=check_correction,
            instructions=verifier_instructions(
                outliner_instructions(None, as_text=as_text),
                instructions=model.settings.instructions,
                subject=model.step,
            ),
            label=label,
            model=model.model.for_agent(agent=VERIFIER)._reviewing(answer),
            retry_rule=retry_rule,
            shown="the document",
            verdict_type=OutlineVerifierVerdict,
        )
        return created, [
            outline_request(context, as_text=as_text, instructions=None).user_message,
            review_text(answer, failures=run_outline_checks(answer, context)),
        ]

    sent = await run_with_pdf_or_text(
        request,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        typical=TYPICAL_OUTLINE_OUTPUT_TOKENS,
        where=label,
    )
    verdict, attempts = sent.result.output, sent.result.usage.requests
    review = _verification(
        verdict,
        attempts=attempts,
        checks=check_results(
            {} if verdict.corrected is None else retry_rule.kept, attempts=attempts
        ),
        verification_type=AnswerVerification[OutlineVerifierVerdict],
    )
    return PdfAnswerVerification[OutlineVerifierVerdict](
        **dict(review), pdf_sha256=None if sent.as_text else pdf.sha256
    )


async def verify_plain(
    batch: PlainBatch, *, answer: PlainAnswer, model: StepModel
) -> AnswerVerification[PlainVerifierVerdict]:
    """Ask the verifier to review a batch's plain versions, with the check enforced.

    Parameters
    ----------
    batch
        The texts sent. With its ``styles`` off, the verifier is shown the answer
        without its style fields and answers with `TextOnlyPlainVerifierVerdict`.
    answer
        The simplifier's accepted answer.
    model
        The step's model and settings. Requests are recorded for the verifier with
        no page and the target ``batch <n>``.

    Returns
    -------
    AnswerVerification[PlainVerifierVerdict]
        The review, with whether its correction is used.

    Raises
    ------
    AssemblyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format, for assembly's model.
    ProviderError
        If a request fails after the provider retries.
    TranslationError
        Instead of `AssemblyError`, for translation's model.
    """

    def check_correction(
        verdict: PlainVerifierVerdict,
    ) -> dict[AssemblyCheckName, list[CheckFailure]]:
        """Run the check on the verdict's correction, if it has one."""

        corrected = verdict.corrected
        if corrected is None:
            return {}
        return run_plain_checks(answer=corrected, original=answer, texts=batch.texts)

    label = f"{plain_label(batch)}, {VERIFIER}"
    retry_rule: RetryRule[AssemblyCheckName] = RetryRule()
    created = create_verifier_agent(
        check_retries=model.settings.check_retries,
        correction_failures=check_correction,
        instructions=verifier_instructions(
            simplifier_instructions(None, styles=batch.styles, subject=model.step),
            instructions=model.settings.instructions,
            subject=model.step,
        ),
        label=label,
        model=model.model.for_target(
            agent=VERIFIER,
            batch=(batch.number, batch.total),
            page_index=None,
            target=f"batch {batch.number}",
        )._reviewing(answer),
        retry_rule=retry_rule,
        shown="the texts",
        verdict_type=PlainVerifierVerdict
        if batch.styles
        else TextOnlyPlainVerifierVerdict,
    )
    # A saved answer reads back with its style fields as null, so it is shown as the
    # answer format of the request.
    shown = (
        answer
        if batch.styles
        else TextOnlyPlainAnswer.model_validate(answer.model_dump())
    )
    result = await run_agent(
        created,
        content=[
            plain_request(batch, instructions=None, subject=model.step).user_message,
            review_text(shown, failures=run_plain_checks(answer, batch.texts)),
            CachePoint(),
        ],
        model=model,
        where=label,
    )
    verdict, attempts = result.output, result.usage.requests
    return _verification(
        verdict,
        attempts=attempts,
        checks=check_results(
            {} if verdict.corrected is None else retry_rule.kept, attempts=attempts
        ),
        verification_type=AnswerVerification[PlainVerifierVerdict],
    )
