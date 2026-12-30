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

# Standard Library
from collections.abc import Callable, Sequence
from dataclasses import dataclass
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
)
from pydelity.assembling.prompts import (
    PROMPT_VERSION,
    ChainPrompts,
    DecisionPrompts,
    PlainBatch,
    arbiter_instructions,
    decide_break,
    join_chain,
    join_window,
    joiner_instructions,
    outliner_instructions,
    review_text,
    verifier_instructions,
)
from pydelity.assembling.schemas import (
    AnswerVerification,
    AssemblyCheckResult,
    AssemblyInputs,
    ChainAnswer,
    ChainInputs,
    ChainVerifierVerdict,
    DecisionInputs,
    DecisionVerifierVerdict,
    OutlineAnswer,
    OutlineInputs,
    OutlineVerifierVerdict,
    PdfAnswerVerification,
    PlainAnswer,
    PlainVerifierVerdict,
    TextOnlyPlainVerifierVerdict,
)
from pydelity.assembling.validators import (
    check_results,
    run_checks,
    run_outline_checks,
    run_plain_checks,
    run_window_checks,
)
from pydelity.assembling.wording import batch_messages
from pydelity.config.schemas import (
    AssemblyConfig,
    Config,
    ProjectionConfig,
    SchemaConfig,
    TranslationConfig,
)
from pydelity.costs.budget import (
    _PDF_TRANSPORT,
    _TEXT_FALLBACK,
    TYPICAL_OUTLINE_OUTPUT_TOKENS,
    AssemblyRequestSize,
)
from pydelity.costs.schemas import _Job
from pydelity.errors import (
    AssemblyError,
    ProjectionError,
    ProviderError,
    SchemaError,
    TranslationError,
)
from pydelity.extracting.rendering import UprightImage
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline import current as publication
from pydelity.providers.factory import _run_model
from pydelity.providers.ledger_model import (
    LedgerModel,
    _document_prompt,
    _fallback,
    _page_prompt,
    _Picture,
    _prepared,
)
from pydelity.providers.profiles import (
    ModelChoice,
    PdfTransport,
    _AnswerFormat,
    parse_model,
)
from pydelity.providers.uploads import (
    attach_pdf,
    is_missing_file,
    replace_missing_upload,
    with_upload_error,
)
from pydelity.review import AssemblyCheckName, BreakCheckName, CheckFailure
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.fingerprints import _ImagePart, _RequestInputs
from pydelity.utils.pdf import PdfInfo
from pydelity.utils.prompts import PromptPair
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
    page_index: int
    prompts: ChainPrompts
    target: str


@dataclass(frozen=True)
class _OutlineRequest:
    """Keep the rendered forms shared by planning, dispatch and inspection."""

    assembly: AssemblyInputs
    context: OutlineContext
    pdf: PromptPair
    text: PromptPair

    def _inputs(self, *, as_text: bool) -> OutlineInputs:
        """Describe the form actually sent to the outliner."""

        return OutlineInputs(
            instructions=self.assembly.instructions,
            model=self.assembly.model,
            pdf_sha256=None if as_text else self.assembly.pdf_sha256,
            prompt_version=PROMPT_VERSION,
            settings=self.assembly.settings,
            text=(self.text if as_text else self.pdf).user_message,
        )

    def _messages(self, *, as_text: bool, review: str | None) -> tuple[str, list[str]]:
        """Pair each agent's instructions with the evidence it sees."""

        pair = self.text if as_text else self.pdf
        if review is None:
            return pair.system_message, [pair.user_message]
        instructions = _outline_review_instructions(
            as_text=as_text, instructions=self.assembly.instructions
        )
        return instructions, [pair.user_message, review]

    def _prompt(self, *, as_text: bool, review: str | None) -> str:
        """Prepare one agent's actual form without attaching the source again."""

        inputs = self._inputs(as_text=as_text)
        choice = parse_model(inputs.model)
        settings = inputs.settings
        identity = _RequestInputs(
            agent=OUTLINER if review is None else VERIFIER,
            bounds=None,
            check_retries=settings.check_retries,
            model=inputs.model,
            page_index=None,
            pdf_sha256=self.assembly.pdf_sha256,
            recover_obscured=publication.authorized(),
            step="assembly",
            target=None,
        )
        instructions, texts = self._messages(as_text=as_text, review=review)
        effective, message, parameters = _prepared(
            answer=_AnswerFormat(
                check_retries=settings.check_retries,
                instructions=instructions,
                output_type=OutlineAnswer if review is None else OutlineVerifierVerdict,
                strict=None,
            ),
            choice=choice,
            content=[*texts, CachePoint()],
            settings=choice._settings(
                effort=settings.effort,
                max_output_tokens=settings.max_output_tokens,
                step=identity.step,
            ),
        )
        return _document_prompt(
            attachment=inputs.pdf_sha256,
            inputs=identity,
            message=message,
            parameters=parameters,
            settings=effective,
        )


async def _ask_chain(
    request: _ChainRequest, *, images: Sequence[UprightImage], model: "StepModel"
) -> "ChainResult":
    """Ask the joiner about a chain or a window of its pages, with the checks enforced.

    Parameters
    ----------
    request
        The request.
    images
        The ordered views of the requested pages.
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
                images=[_Picture(choice=model.choice, image=image) for image in images],
                prompts=request.prompts,
                review=None,
            )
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


def _chain_content[ImageT](
    *, images: Sequence[ImageT], prompts: ChainPrompts, review: str | None
) -> list[str | ImageT | CachePoint]:
    """Interleave the ordered views with their text for both dispatch and replay."""

    content: list[str | ImageT | CachePoint] = []
    for text, image in zip(prompts.page_texts, images, strict=True):
        content.extend((text, image))
    if prompts.continued_text is not None:
        content.append(prompts.continued_text)
    content.append(prompts.links_text)
    if review is not None:
        content.append(review)
    content.append(CachePoint())
    return content


def _chain_prompt(
    request: _ChainRequest,
    *,
    images: Sequence[_ImagePart],
    inputs: ChainInputs,
    review: str | None,
) -> str:
    """Prepare the joiner or review request with the actual provider settings."""

    choice = parse_model(inputs.model)
    settings = inputs.settings
    identity = _RequestInputs(
        agent=JOINER if review is None else VERIFIER,
        bounds=None,
        check_retries=settings.check_retries,
        model=inputs.model,
        page_index=request.page_index,
        pdf_sha256=inputs.pdf_sha256,
        recover_obscured=publication.authorized(),
        step="assembly",
        target=request.target,
    )
    return _page_prompt(
        answer=_AnswerFormat(
            check_retries=settings.check_retries,
            instructions=request.prompts.system_message
            if review is None
            else _chain_review_instructions(inputs.instructions),
            output_type=ChainAnswer if review is None else ChainVerifierVerdict,
            strict=None,
        ),
        choice=choice,
        content=_chain_content(images=images, prompts=request.prompts, review=review),
        inputs=identity,
        settings=choice._settings(
            effort=settings.effort,
            max_output_tokens=settings.max_output_tokens,
            step=identity.step,
        ),
        streamed=True,
    )


def _chain_review_instructions(instructions: str | None) -> str:
    """Use the same review instructions for saved and new joins."""

    return verifier_instructions(
        joiner_instructions(None), instructions=instructions, subject="assembly"
    )


def _chain_size(
    prompts: ChainPrompts, *, answer_format: int, job: _Job, review: int | None
) -> AssemblyRequestSize:
    """Measure one join request, including units carried from an earlier window."""

    return AssemblyRequestSize(
        _job=job,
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


def _decision_content[ImageT](
    *, images: tuple[ImageT, ImageT], prompts: DecisionPrompts, review: str | None
) -> list[str | ImageT | CachePoint]:
    """Keep both judgments and ordered views identical on dispatch and replay."""

    return [
        prompts.earlier_text,
        images[0],
        prompts.later_text,
        images[1],
        prompts.judgments_text,
        *([review] if review is not None else []),
        CachePoint(),
    ]


def _decision_images(
    *, choice: ModelChoice, images: list[UprightImage], pages: tuple[PageFile, PageFile]
) -> tuple[_Picture, _Picture]:
    """Require the correct upright page in each position."""

    earlier, later = images
    return (
        _Picture(
            choice=choice,
            image=earlier,
            target=(pages[0].page_index, pages[0].rotation),
        ),
        _Picture(
            choice=choice, image=later, target=(pages[1].page_index, pages[1].rotation)
        ),
    )


def _decision_prompt(
    *,
    images: tuple[_ImagePart, _ImagePart],
    inputs: DecisionInputs,
    prompts: DecisionPrompts,
    review: str | None,
) -> str:
    """Rebuild the prepared request for the arbiter or its reviewer."""

    choice = parse_model(inputs.model)
    settings = inputs.settings
    request = _RequestInputs(
        agent=ARBITER if review is None else VERIFIER,
        bounds=None,
        check_retries=settings.check_retries,
        model=inputs.model,
        page_index=inputs.earlier.page_index,
        pdf_sha256=inputs.pdf_sha256,
        recover_obscured=publication.authorized(),
        step="assembly",
        target=None,
    )
    return _page_prompt(
        answer=_AnswerFormat(
            check_retries=settings.check_retries,
            instructions=prompts.system_message
            if review is None
            else _decision_review_instructions(inputs.instructions),
            output_type=BreakVerdict if review is None else DecisionVerifierVerdict,
            strict=None,
        ),
        choice=choice,
        content=_decision_content(images=images, prompts=prompts, review=review),
        inputs=request,
        settings=choice._settings(
            effort=settings.effort,
            max_output_tokens=settings.max_output_tokens,
            step=request.step,
        ),
        streamed=True,
    )


def _decision_review_instructions(instructions: str | None) -> str:
    """Give the reviewer the arbitration rules and user instructions once."""

    return verifier_instructions(
        arbiter_instructions(None), instructions=instructions, subject="assembly"
    )


def _outline_review_instructions(*, as_text: bool, instructions: str | None) -> str:
    """Use the rules of the form the reviewer actually sees."""

    return verifier_instructions(
        outliner_instructions(None, as_text=as_text),
        instructions=instructions,
        subject="assembly",
    )


async def _review_chain(
    request: _ChainRequest,
    *,
    answer: ChainAnswer,
    images: Sequence[UprightImage],
    model: "StepModel",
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
    images
        The ordered views of the requested pages.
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
        instructions=_chain_review_instructions(model.settings.instructions),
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
                images=[_Picture(choice=model.choice, image=image) for image in images],
                prompts=request.prompts,
                review=review_text(answer, failures=request.checks(answer)),
            )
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


def _whole_request(context: ChainContext, *, instructions: str | None) -> _ChainRequest:
    """Make the request about a chain with every page.

    Parameters
    ----------
    context
        The chain's context.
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
        page_index=chain.pages[0],
        prompts=join_chain(context, instructions=instructions),
        target=chain.unit_id,
    )


def _window_request(
    window: WindowContext, *, instructions: str | None
) -> _ChainRequest:
    """Make the request about one window of a chain's pages.

    Parameters
    ----------
    window
        The window.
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
            *_decision_content(
                images=_decision_images(
                    choice=model.choice, images=images, pages=(earlier, later)
                ),
                prompts=prompts,
                review=None,
            ),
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


async def ask_outliner(
    planned: _OutlineRequest,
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
    planned
        The rendered requests and at least one heading unit.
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

        instructions, texts = planned._messages(as_text=as_text, review=None)
        created = create_outline_agent(
            check_retries=model.settings.check_retries,
            context=planned.context,
            instructions=instructions,
            model=model.model.for_agent(agent=OUTLINER),
            retry_rule=retry_rule,
        )
        return created, texts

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

    instructions, content = batch_messages(
        batch=batch,
        instructions=model.settings.instructions,
        review=None,
        step=model.step,
        translate_to=None,
    )
    retry_rule: RetryRule[AssemblyCheckName] = RetryRule()
    created = create_plain_agent(
        batch=batch,
        check_retries=model.settings.check_retries,
        instructions=instructions,
        model=model.model.for_target(
            agent=SIMPLIFIER,
            batch=(batch.number, batch.total, batch._target),
            page_index=None,
            target=f"batch {batch.number}",
        ),
        retry_rule=retry_rule,
    )
    result = await run_agent(
        created,
        content=content,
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
        instructions=_decision_review_instructions(model.settings.instructions),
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
            *_decision_content(
                images=_decision_images(
                    choice=model.choice, images=images, pages=(earlier, later)
                ),
                prompts=prompts,
                review=review_text(
                    answer, failures=run_break_checks(answer, earlier, later)
                ),
            ),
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
    planned: _OutlineRequest,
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
    planned
        The rendered requests and the headings to check.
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
        return (
            {} if corrected is None else run_outline_checks(corrected, planned.context)
        )

    label = f"{OUTLINE_LABEL}, {VERIFIER}"
    retry_rule: RetryRule[AssemblyCheckName] = RetryRule()

    def request(
        as_text: bool,
    ) -> tuple[Agent[None, OutlineVerifierVerdict], list[str]]:
        """Make the verifier's agent and text parts for one form of the review."""

        instructions, texts = planned._messages(
            as_text=as_text,
            review=review_text(
                answer, failures=run_outline_checks(answer, planned.context)
            ),
        )
        created = create_verifier_agent(
            check_retries=model.settings.check_retries,
            correction_failures=check_correction,
            instructions=instructions,
            label=label,
            model=model.model.for_agent(agent=VERIFIER)._reviewing(answer),
            retry_rule=retry_rule,
            shown="the document",
            verdict_type=OutlineVerifierVerdict,
        )
        return created, texts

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
    batch: PlainBatch, *, answer: PlainAnswer, model: StepModel, shown: str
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
    shown
        The submitted answer with its current failures.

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
    instructions, content = batch_messages(
        batch=batch,
        instructions=model.settings.instructions,
        review=shown,
        step=model.step,
        translate_to=None,
    )
    created = create_verifier_agent(
        check_retries=model.settings.check_retries,
        correction_failures=check_correction,
        instructions=instructions,
        label=label,
        model=model.model.for_target(
            agent=VERIFIER,
            batch=(batch.number, batch.total, batch._target),
            page_index=None,
            target=f"batch {batch.number}",
        )._reviewing(answer),
        retry_rule=retry_rule,
        shown="the texts",
        verdict_type=PlainVerifierVerdict
        if batch.styles
        else TextOnlyPlainVerifierVerdict,
    )
    result = await run_agent(
        created,
        content=content,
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
