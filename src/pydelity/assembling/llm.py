"""Asking the model about breaks, chains, the outline and plain versions.

A decision request carries the break's two pages, each a text part and its upright
image, then a text part with both judgments and the survey's hints. A chain request
carries, for each of the chain's pages, a text part about it and its upright image,
then a text part with what the verdicts say about the chain. The outline request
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
same for every request of one kind in a run. OpenAI caches such prefixes itself.
Assembly's, the domain schema's and projection's requests stream, since an answer may
hold up to the step's ``max_output_tokens`` tokens. Translation's do not.
"""

# Standard Library
from collections.abc import AsyncIterable, Callable, Sequence
from dataclasses import dataclass
from typing import Literal

# Third Party Library
from loguru import logger
from pydantic_ai import Agent, AgentRunResult, RunContext
from pydantic_ai.exceptions import (
    ContentFilterError,
    OutputTokenLimitExceeded,
    UnexpectedModelBehavior,
)
from pydantic_ai.messages import (
    AgentStreamEvent,
    BinaryContent,
    CachePoint,
    UserContent,
)
from pydantic_ai.models.anthropic import AnthropicModelSettings
from pydantic_ai.settings import ModelSettings

# Package Library
from pydelity.assembling.agents import (
    OUTLINE_LABEL,
    chain_label,
    create_chain_agent,
    create_outline_agent,
    create_plain_agent,
    create_verifier_agent,
    plain_label,
)
from pydelity.assembling.chains import ChainContext, OutlineContext
from pydelity.assembling.prompts import (
    ChainPrompts,
    DecisionPrompts,
    PlainBatch,
    arbiter_instructions,
    decide_break,
    join_chain,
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
    ChainVerifierVerdict,
    DecisionVerifierVerdict,
    OutlineAnswer,
    OutlineVerifierVerdict,
    PdfAnswerVerification,
    PlainAnswer,
    PlainVerifierVerdict,
)
from pydelity.assembling.validators import (
    check_results,
    run_checks,
    run_outline_checks,
    run_plain_checks,
)
from pydelity.config.schemas import (
    AssemblyConfig,
    Config,
    ProjectionConfig,
    SchemaConfig,
    TranslationConfig,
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
from pydelity.providers.ledger_model import LedgerModel
from pydelity.providers.profiles import ModelChoice, PdfTransport
from pydelity.providers.uploads import (
    attach_pdf,
    is_missing_file,
    replace_missing_upload,
    with_upload_error,
)
from pydelity.review import AssemblyCheckName, BreakCheckName, CheckFailure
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

# The names of assembly's agents that decide a break, join a chain, make the outline,
# write plain versions and review an answer, in the ledger and in errors.
ARBITER = "arbiter"
JOINER = "joiner"
OUTLINER = "outliner"
SIMPLIFIER = "simplifier"
VERIFIER = "verifier"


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


def _chain_content(
    *, choice: ModelChoice, images: list[UprightImage], prompts: ChainPrompts
) -> list[UserContent]:
    """Put together a chain request's parts: each page's text and image, the links.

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
        Each page's text and image, then the text about the verdicts. Each image
        carries the provider's detail value, if it takes one.
    """

    content: list[UserContent] = []
    for text, image in zip(prompts.page_texts, images, strict=True):
        content += [text, _image(choice=choice, image=image)]
    return [*content, prompts.links_text]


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
        _image(choice=choice, image=earlier_image),
        prompts.later_text,
        _image(choice=choice, image=later_image),
        prompts.judgments_text,
    ]


async def _ignore_events(
    _context: RunContext[None], events: AsyncIterable[AgentStreamEvent]
) -> None:
    """Read a streamed answer's events and drop them.

    Giving `Agent.run` this handler makes PydanticAI stream the run's requests. The
    answer and its usage come from the whole response once its stream ends, so the
    events themselves are not needed.

    Parameters
    ----------
    _context
        The agent run's context. It is not used.
    events
        The events of the model's streamed response.
    """

    async for _event in events:
        pass


def _image(*, choice: ModelChoice, image: UprightImage) -> BinaryContent:
    """Wrap a page image for a request, with the provider's detail value.

    Parameters
    ----------
    choice
        The step's model, whose provider decides the image's detail value.
    image
        The upright page image.

    Returns
    -------
    BinaryContent
        The JPEG image, carrying the provider's detail value, if it takes one.
    """

    detail = choice.profile.image_detail
    metadata = None if detail is None else {"detail": detail}
    return BinaryContent(
        data=image.data, media_type="image/jpeg", vendor_metadata=metadata
    )


def _model_settings(choice: ModelChoice) -> ModelSettings | None:
    """Return the request settings that cache the instructions, where needed.

    Parameters
    ----------
    choice
        The step's model.

    Returns
    -------
    ModelSettings | None
        Anthropic's instruction caching for Anthropic models, and ``None`` for
        OpenAI, which caches such prefixes itself.
    """

    if choice.provider != "anthropic":
        return None
    settings: AnthropicModelSettings = {"anthropic_cache_instructions": True}
    return settings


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


@dataclass(frozen=True)
class ChainResult:
    """The joiner's accepted answer for a chain.

    Attributes
    ----------
    answer
        The accepted answer.
    attempts
        How many answers the model gave: 1 plus the retries used.
    failures
        Each check's failures on the accepted answer, in the order the checks run.
    """

    answer: ChainAnswer
    attempts: int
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
    failures
        Each check's failures on the accepted answer, in the order the checks run.
    """

    answer: OutlineAnswer
    as_text: bool
    attempts: int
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
    failures
        The check's failures on the accepted answer.
    """

    answer: PlainAnswer
    attempts: int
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

    The decision is checked with page-break verification's checks. A decision that
    fails one is sent back while retries remain, and the last one is accepted as it
    is.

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
    created = create_break_agent(
        agent=ARBITER,
        check_retries=model.settings.check_retries,
        earlier=earlier,
        instructions=prompts.system_message,
        later=later,
        model=model.model.for_page(agent=ARBITER, page_index=earlier.page_index),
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
        failures=run_break_checks(result.output, earlier, later),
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

    chain = context.chain
    prompts = join_chain(context, instructions=model.settings.instructions)
    created = create_chain_agent(
        check_retries=model.settings.check_retries,
        context=context,
        instructions=prompts.system_message,
        model=model.model.for_target(
            agent=JOINER, page_index=chain.pages[0], target=chain.unit_id
        ),
    )
    result = await run_agent(
        created,
        content=[
            *_chain_content(choice=model.choice, images=images, prompts=prompts),
            CachePoint(),
        ],
        model=model,
        where=f"{chain_label(context)}, {JOINER}",
    )
    return ChainResult(
        answer=result.output,
        attempts=result.usage.requests,
        failures=run_checks(result.output, context),
    )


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
        )
        return created, [prompts.user_message]

    sent = await run_with_pdf_or_text(
        request,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        where=f"{OUTLINE_LABEL}, {OUTLINER}",
    )
    result = sent.result
    return OutlineResult(
        answer=result.output,
        as_text=sent.as_text,
        attempts=result.usage.requests,
        failures=run_outline_checks(result.output, context),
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
    created = create_plain_agent(
        batch=batch,
        check_retries=model.settings.check_retries,
        instructions=prompts.system_message,
        model=model.model.for_target(
            agent=SIMPLIFIER, page_index=None, target=f"batch {batch.number}"
        ),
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
        failures=run_plain_checks(result.output, batch.texts),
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

    Assembly's, the domain schema's and projection's requests stream, since their
    answers may be long. Translation's do not.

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
    handler = None if model.step == "translation" else _ignore_events
    try:
        return await agent.run(
            content,
            event_stream_handler=handler,
            model_settings=_model_settings(model.choice),
        )
    except ProviderError as error:
        if upload_error is None:
            raise
        raise with_upload_error(error, upload_error) from error.__cause__
    except ContentFilterError as error:
        raise error_type(f"{where}: the model refused. {error.message}") from error
    except OutputTokenLimitExceeded as error:
        raise error_type(
            f"{where}: the model used all {model.settings.max_output_tokens:,} output "
            f"tokens before finishing its answer. Raise "
            f"advanced.{model.step}.max_output_tokens, or lower "
            f"advanced.{model.step}.effort."
        ) from error
    except UnexpectedModelBehavior as error:
        raise error_type(
            f"{where}: the model gave no usable answer: {error.message}"
        ) from error


async def run_with_pdf[OutputT](  # noqa: PLR0913 - the request's parts and the PDF
    agent: Agent[None, OutputT],
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    texts: Sequence[str],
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
    )
    on_attached(attachment.transport)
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
        result = await run_agent(
            created, content=[*texts, CachePoint()], model=model, where=where
        )
    except ProviderError as error:
        if not error.context_window_exceeded:
            raise
        raise _ERROR_TYPES[model.step](
            f"{where}: the document's text is too long for one request to the "
            f"{model.step} model, {setting}, even with no PDF. Set {model.step}_model "
            "to a model with a larger context window."
        ) from error
    return PdfOrText(as_text=True, result=result)


async def verify_chain(
    context: ChainContext,
    *,
    answer: ChainAnswer,
    images: list[UprightImage],
    model: StepModel,
) -> AnswerVerification[ChainVerifierVerdict]:
    """Ask the verifier to review a chain's answer, with the checks enforced.

    The verifier's correction is checked, and sent back while retries remain when it
    fails a check.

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

    def check_correction(
        verdict: ChainVerifierVerdict,
    ) -> dict[AssemblyCheckName, list[CheckFailure]]:
        """Run the checks on the verdict's correction, if it has one."""

        corrected = verdict.corrected
        return {} if corrected is None else run_checks(corrected, context)

    chain = context.chain
    label = f"{chain_label(context)}, {VERIFIER}"
    prompts = join_chain(context, instructions=None)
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
            agent=VERIFIER, page_index=chain.pages[0], target=chain.unit_id
        ),
        verdict_type=ChainVerifierVerdict,
    )
    result = await run_agent(
        created,
        content=[
            *_chain_content(choice=model.choice, images=images, prompts=prompts),
            review_text(answer, failures=run_checks(answer, context)),
            CachePoint(),
        ],
        model=model,
        where=label,
    )
    attempts = result.usage.requests
    return _verification(
        result.output,
        attempts=attempts,
        checks=check_results(check_correction(result.output), attempts=attempts),
        verification_type=AnswerVerification[ChainVerifierVerdict],
    )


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
    sent back while retries remain when it fails one.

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
    created = create_verifier_agent(
        check_retries=model.settings.check_retries,
        correction_failures=check_correction,
        instructions=verifier_instructions(
            arbiter_instructions(None),
            instructions=model.settings.instructions,
            subject=model.step,
        ),
        label=label,
        model=model.model.for_page(agent=VERIFIER, page_index=earlier.page_index),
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
    attempts = result.usage.requests
    return _verification(
        result.output,
        attempts=attempts,
        checks=break_check_results(check_correction(result.output), attempts=attempts),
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
            model=model.model.for_agent(agent=VERIFIER),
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
        where=label,
    )
    result = sent.result
    attempts = result.usage.requests
    review = _verification(
        result.output,
        attempts=attempts,
        checks=check_results(check_correction(result.output), attempts=attempts),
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
        The texts sent.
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
        return {} if corrected is None else run_plain_checks(corrected, batch.texts)

    label = f"{plain_label(batch)}, {VERIFIER}"
    created = create_verifier_agent(
        check_retries=model.settings.check_retries,
        correction_failures=check_correction,
        instructions=verifier_instructions(
            simplifier_instructions(None, subject=model.step),
            instructions=model.settings.instructions,
            subject=model.step,
        ),
        label=label,
        model=model.model.for_target(
            agent=VERIFIER, page_index=None, target=f"batch {batch.number}"
        ),
        verdict_type=PlainVerifierVerdict,
    )
    result = await run_agent(
        created,
        content=[
            plain_request(batch, instructions=None, subject=model.step).user_message,
            review_text(answer, failures=run_plain_checks(answer, batch.texts)),
            CachePoint(),
        ],
        model=model,
        where=label,
    )
    attempts = result.usage.requests
    return _verification(
        result.output,
        attempts=attempts,
        checks=check_results(check_correction(result.output), attempts=attempts),
        verification_type=AnswerVerification[PlainVerifierVerdict],
    )
