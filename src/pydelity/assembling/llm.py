"""Asking the model to decide a break or join a chain: the requests, runs and errors.

Each request carries page images and no PDF. A decision request carries the break's
two pages, each a text part and its upright image, then a text part with both
judgments and the survey's hints. A chain request carries, for each of the chain's
pages, a text part about it and its upright image, then a text part with what the
verdicts say about the chain. Both end with a cache point, so retries read all of it
from the provider's prompt cache. Anthropic requests also cache the instructions,
which are the same for every request of one kind in a run. OpenAI caches such
prefixes itself.
"""

# Standard Library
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
from pydelity.assembling.agents import chain_label, create_chain_agent
from pydelity.assembling.chains import ChainContext
from pydelity.assembling.prompts import ChainPrompts, decide_break, join_chain
from pydelity.assembling.schemas import ChainAnswer
from pydelity.assembling.validators import run_checks
from pydelity.config.schemas import AssemblyConfig
from pydelity.errors import AssemblyError
from pydelity.extracting.rendering import UprightImage
from pydelity.extracting.schemas import PageFile
from pydelity.providers.ledger_model import LedgerModel
from pydelity.providers.profiles import ModelChoice
from pydelity.review import AssemblyCheckName, CheckFailure
from pydelity.verifying.agents import create_break_agent
from pydelity.verifying.llm import BreakAnswer
from pydelity.verifying.schemas import BreakFile
from pydelity.verifying.validators import run_checks as run_break_checks

# The names of assembly's agents that decide a break and that join a chain, in the
# ledger and in errors.
ARBITER = "arbiter"
JOINER = "joiner"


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
    where: str,
) -> AgentRunResult[OutputT]:
    """Run an agent once, turning a failed answer into an `AssemblyError`.

    Parameters
    ----------
    agent
        The arbiter's or the joiner's agent.
    content
        The request's content.
    model
        The step's model and settings.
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
        If a request fails after the provider retries.
    """

    try:
        return await agent.run(content, model_settings=_model_settings(model.choice))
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
