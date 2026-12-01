"""Asking the model about breaks, chains, the outline and plain versions.

A decision request carries the break's two pages, each a text part and its upright
image, then a text part with both judgments and the survey's hints. A chain request
carries, for each of the chain's pages, a text part about it and its upright image,
then a text part with what the verdicts say about the chain. The outline request
carries the whole PDF, attached as the survey attaches it, then a text part with the
heading and contents-page units, the bookmarks and the survey's profile. A
plain-version request carries one text part with a batch of texts. Every request
ends with a cache point, so retries read all of it from the provider's prompt cache.
Anthropic requests also cache the instructions, which are the same for every request
of one kind in a run. OpenAI caches such prefixes itself.
"""

# Standard Library
from collections.abc import Callable
from dataclasses import dataclass

# Third Party Library
from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.exceptions import (
    ContentFilterError,
    OutputTokenLimitExceeded,
    UnexpectedModelBehavior,
)
from pydantic_ai.messages import BinaryContent, CachePoint, UserContent
from pydantic_ai.models.anthropic import AnthropicModelSettings
from pydantic_ai.settings import ModelSettings

# Package Library
from pydelity.assembling.agents import (
    OUTLINE_LABEL,
    chain_label,
    create_chain_agent,
    create_outline_agent,
    create_plain_agent,
    plain_label,
)
from pydelity.assembling.chains import ChainContext, OutlineContext
from pydelity.assembling.prompts import (
    ChainPrompts,
    PlainBatch,
    decide_break,
    join_chain,
    outline_request,
    plain_request,
)
from pydelity.assembling.schemas import ChainAnswer, OutlineAnswer, PlainAnswer
from pydelity.assembling.validators import (
    run_checks,
    run_outline_checks,
    run_plain_checks,
)
from pydelity.config.schemas import AssemblyConfig, Config
from pydelity.errors import AssemblyError, ProviderError
from pydelity.extracting.rendering import UprightImage
from pydelity.extracting.schemas import PageFile
from pydelity.providers.ledger_model import LedgerModel
from pydelity.providers.profiles import ModelChoice, PdfTransport
from pydelity.providers.uploads import (
    PdfAttachment,
    attach_pdf,
    is_missing_file,
    replace_missing_upload,
    with_upload_error,
)
from pydelity.review import AssemblyCheckName, CheckFailure
from pydelity.utils.pdf import PdfInfo
from pydelity.verifying.agents import create_break_agent
from pydelity.verifying.llm import BreakAnswer
from pydelity.verifying.schemas import BreakFile
from pydelity.verifying.validators import run_checks as run_break_checks

# The names of assembly's agents that decide a break, join a chain, make the outline
# and write plain versions, in the ledger and in errors.
ARBITER = "arbiter"
JOINER = "joiner"
OUTLINER = "outliner"
SIMPLIFIER = "simplifier"


def _chain_content(
    *, choice: ModelChoice, images: list[UprightImage], prompts: ChainPrompts
) -> list[UserContent]:
    """Put together a chain request's content: each page's text and image, the links.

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
        Each page's text and image, the text about the verdicts, and a cache point.
        Each image carries the provider's detail value, if it takes one.
    """

    content: list[UserContent] = []
    for text, image in zip(prompts.page_texts, images, strict=True):
        content += [text, _image(choice=choice, image=image)]
    return [*content, prompts.links_text, CachePoint()]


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


async def _run[OutputT](
    agent: Agent[None, OutputT],
    *,
    content: list[UserContent],
    model: "StepModel",
    upload_error: str | None = None,
    where: str,
) -> AgentRunResult[OutputT]:
    """Run an agent once, turning a failed answer into an `AssemblyError`.

    Parameters
    ----------
    agent
        The arbiter's, the joiner's, the outliner's or the simplifier's agent.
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
        that matches the answer format. The message starts with ``where``.
    ProviderError
        If a request fails after the provider retries. With ``upload_error`` set,
        the error also gives the upload error.
    """

    try:
        return await agent.run(content, model_settings=_model_settings(model.choice))
    except ProviderError as error:
        if upload_error is None:
            raise
        raise with_upload_error(error, upload_error) from error.__cause__
    except ContentFilterError as error:
        raise AssemblyError(f"{where}: the model refused. {error.message}") from error
    except OutputTokenLimitExceeded as error:
        raise AssemblyError(
            f"{where}: the model used all {model.settings.max_output_tokens:,} output "
            "tokens before finishing its answer. Raise "
            "advanced.assembly.max_output_tokens, or lower advanced.assembly.effort."
        ) from error
    except UnexpectedModelBehavior as error:
        raise AssemblyError(
            f"{where}: the model gave no usable answer: {error.message}"
        ) from error


async def _run_outliner(
    agent: Agent[None, OutlineAnswer],
    *,
    attachment: PdfAttachment,
    model: "StepModel",
    text: str,
) -> AgentRunResult[OutlineAnswer]:
    """Run the outliner's agent once, with the PDF, the text and a cache point.

    Parameters
    ----------
    agent
        The outliner's agent.
    attachment
        How the request carries the PDF.
    model
        The step's model and settings.
    text
        The text sent after the PDF.

    Returns
    -------
    AgentRunResult[OutlineAnswer]
        The run's result, whose output is the accepted answer.
    """

    return await _run(
        agent,
        content=[attachment.content, text, CachePoint()],
        model=model,
        upload_error=attachment.upload_error,
        where=f"{OUTLINE_LABEL}, {OUTLINER}",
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
    attempts
        How many answers the model gave: 1 plus the retries used.
    failures
        Each check's failures on the accepted answer, in the order the checks run.
    """

    answer: OutlineAnswer
    attempts: int
    failures: dict[AssemblyCheckName, list[CheckFailure]]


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
    """Assembly's model and settings, shared by every request of a run.

    Attributes
    ----------
    choice
        The model setting, split into its provider and model ID.
    model
        The model from `pydelity.providers.factory.build_model`. Each request gets
        its own ledger wrapper of it.
    settings
        Assembly's settings.
    """

    choice: ModelChoice
    model: LedgerModel
    settings: AssemblyConfig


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
    earlier_image, later_image = images
    number = earlier.page_index + 1
    result = await _run(
        created,
        content=[
            prompts.earlier_text,
            _image(choice=model.choice, image=earlier_image),
            prompts.later_text,
            _image(choice=model.choice, image=later_image),
            prompts.judgments_text,
            CachePoint(),
        ],
        model=model,
        where=f"Break after page {number} (pages {number} and {number + 1}), {ARBITER}",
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
    result = await _run(
        created,
        content=_chain_content(choice=model.choice, images=images, prompts=prompts),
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
        The accepted answer, the number of answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    """

    prompts = outline_request(context, instructions=model.settings.instructions)
    created = create_outline_agent(
        check_retries=model.settings.check_retries,
        context=context,
        instructions=prompts.system_message,
        model=model.model.for_agent(agent=OUTLINER),
    )
    attachment = await attach_pdf(
        choice=model.choice,
        config=config,
        model=model.model,
        output_folder=config.output_folder,
        pdf=pdf,
    )
    on_attached(attachment.transport)
    try:
        result = await _run_outliner(
            created, attachment=attachment, model=model, text=prompts.text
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
        result = await _run_outliner(
            created, attachment=attachment, model=model, text=prompts.text
        )
    return OutlineResult(
        answer=result.output,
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
        that matches the answer format.
    ProviderError
        If a request fails after the provider retries.
    """

    prompts = plain_request(batch, instructions=model.settings.instructions)
    created = create_plain_agent(
        batch=batch,
        check_retries=model.settings.check_retries,
        instructions=prompts.system_message,
        model=model.model.for_target(
            agent=SIMPLIFIER, page_index=None, target=f"batch {batch.number}"
        ),
    )
    result = await _run(
        created,
        content=[prompts.text, CachePoint()],
        model=model,
        where=f"{plain_label(batch)}, {SIMPLIFIER}",
    )
    return PlainResult(
        answer=result.output,
        attempts=result.usage.requests,
        failures=run_plain_checks(result.output, batch.texts),
    )
