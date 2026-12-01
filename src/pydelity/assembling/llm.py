"""Asking the model to join one chain: the request, the run and its errors.

Each request carries the chain's pages and no PDF: for each page, a text part about
it and its upright image, then a text part with what the verdicts say about the
chain, and a cache point after them, so retries read all of it from the provider's
prompt cache. Anthropic requests also cache the instructions, which are the same for
every chain of a run. OpenAI caches such prefixes itself.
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
from pydelity.assembling.prompts import ChainPrompts, join_chain
from pydelity.assembling.schemas import ChainAnswer
from pydelity.assembling.validators import run_checks
from pydelity.config.schemas import AssemblyConfig
from pydelity.errors import AssemblyError
from pydelity.extracting.rendering import UprightImage
from pydelity.providers.ledger_model import LedgerModel
from pydelity.providers.profiles import ModelChoice
from pydelity.review import AssemblyCheckName, CheckFailure

# The name of assembly's agent that joins a chain, in the ledger and in errors.
JOINER = "joiner"


def _content(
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

    detail = choice.profile.image_detail
    metadata = None if detail is None else {"detail": detail}
    content: list[UserContent] = []
    for text, image in zip(prompts.page_texts, images, strict=True):
        content += [
            text,
            BinaryContent(
                data=image.data, media_type="image/jpeg", vendor_metadata=metadata
            ),
        ]
    return [*content, prompts.links_text, CachePoint()]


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


async def _run(
    agent: Agent[None, ChainAnswer],
    *,
    content: list[UserContent],
    context: ChainContext,
    model: "StepModel",
) -> AgentRunResult[ChainAnswer]:
    """Run the joiner once, turning a failed answer into an `AssemblyError`.

    Parameters
    ----------
    agent
        The joiner's agent.
    content
        The request's content.
    context
        The chain, for the error message.
    model
        The step's model and settings.

    Returns
    -------
    AgentRunResult[ChainAnswer]
        The run's result, whose output is the accepted answer.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format. The message names the chain and the agent.
    ProviderError
        If a request fails after the provider retries.
    """

    where = f"{chain_label(context)}, {JOINER}"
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
        content=_content(choice=model.choice, images=images, prompts=prompts),
        context=context,
        model=model,
    )
    return ChainResult(
        answer=result.output,
        attempts=result.usage.requests,
        failures=run_checks(result.output, context),
    )
