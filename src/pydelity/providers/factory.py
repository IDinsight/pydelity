"""Building the models that pydelity's steps send requests to.

`build_model` builds the provider's SDK client itself, with the run's retry count and
request timeout, so one setting governs every retry and pydelity adds none of its own.
It also closes the client when the step is done with the model. The SDKs read
``ANTHROPIC_BASE_URL``, ``GOOGLE_GEMINI_BASE_URL`` and ``OPENAI_BASE_URL`` when set.
Every model is wrapped in `pydelity.providers.ledger_model.LedgerModel`. A step whose
answers may be long gives its agent runs `ignore_events`, which makes their requests
stream.
"""

# Standard Library
import math

from collections.abc import AsyncGenerator, AsyncIterable
from contextlib import asynccontextmanager

# Third Party Library
from anthropic import AsyncAnthropic
from google.genai import Client
from google.genai.types import HttpOptions, HttpRetryOptions
from openai import AsyncOpenAI
from pydantic_ai import NativeOutput, PromptedOutput, RunContext
from pydantic_ai.messages import AgentStreamEvent
from pydantic_ai.models import Model
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.models.openai import OpenAIResponsesModel
from pydantic_ai.providers.anthropic import AnthropicProvider
from pydantic_ai.providers.google import GoogleProvider
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.settings import ModelSettings

# Package Library
from pydelity.config.loading import read_api_key
from pydelity.config.schemas import (
    AssemblyConfig,
    Config,
    ExtractionConfig,
    PageBreaksConfig,
    ProjectionConfig,
    SchemaConfig,
    SurveyConfig,
    TranslationConfig,
)
from pydelity.providers.ledger_model import LedgerContext, LedgerModel
from pydelity.providers.profiles import PROFILES, ModelChoice, OutputMode

# Milliseconds in a second, for google-genai's timeout.
_MS_PER_SECOND = 1_000


async def _close(client: AsyncAnthropic | AsyncOpenAI | Client) -> None:
    """Close a provider's SDK client.

    Parameters
    ----------
    client
        The client, from `_sdk_client`. Google's client has a part for plain calls
        and a part for async calls, and each closes on its own, so both are closed.
    """

    if isinstance(client, Client):
        client.close()
        await client.aio.aclose()
        return
    await client.close()


def _provider_model(
    *,
    choice: ModelChoice,
    client: AsyncAnthropic | AsyncOpenAI | Client,
    settings: ModelSettings,
) -> Model:
    """Build the provider's model on its SDK client.

    Parameters
    ----------
    choice
        The provider and model ID.
    client
        The provider's SDK client, from `_sdk_client`.
    settings
        The model's request settings.

    Returns
    -------
    Model
        The Anthropic model, the Gemini model, or the OpenAI Responses model.
    """

    if isinstance(client, AsyncAnthropic):
        return AnthropicModel(
            choice.model_id,
            provider=AnthropicProvider(anthropic_client=client),
            settings=settings,
        )
    if isinstance(client, Client):
        return GoogleModel(
            choice.model_id, provider=GoogleProvider(client=client), settings=settings
        )
    return OpenAIResponsesModel(
        choice.model_id,
        provider=OpenAIProvider(openai_client=client),
        settings=settings,
    )


def _sdk_client(
    *, choice: ModelChoice, config: Config, request_timeout_seconds: float
) -> AsyncAnthropic | AsyncOpenAI | Client:
    """Build the provider's SDK client with the run's retry count and timeout.

    Parameters
    ----------
    choice
        The provider and model ID.
    config
        The run's settings, for the retry count.
    request_timeout_seconds
        How long one attempt at a request may take.

    Returns
    -------
    AsyncAnthropic | AsyncOpenAI | Client
        The client. The caller closes it. Google's client always uses the Gemini
        API, never Google Cloud's, whatever ``GOOGLE_GENAI_USE_ENTERPRISE`` says.

    Raises
    ------
    MissingApiKeyError
        If the provider's API key is not set.
    """

    api_key = read_api_key(choice.provider).get_secret_value()
    retries = config.advanced.provider_retries
    if choice.provider == "anthropic":
        return AsyncAnthropic(
            api_key=api_key, max_retries=retries, timeout=request_timeout_seconds
        )
    if choice.provider == "google":
        # google-genai counts the first attempt among its attempts, and takes the
        # timeout in whole milliseconds.
        return Client(
            api_key=api_key,
            enterprise=False,
            http_options=HttpOptions(
                retry_options=HttpRetryOptions(attempts=retries + 1),
                timeout=math.ceil(request_timeout_seconds * _MS_PER_SECOND),
            ),
        )
    return AsyncOpenAI(
        api_key=api_key, max_retries=retries, timeout=request_timeout_seconds
    )


@asynccontextmanager
async def build_model(
    *,
    choice: ModelChoice,
    config: Config,
    context: LedgerContext,
    step_settings: AssemblyConfig
    | ExtractionConfig
    | PageBreaksConfig
    | ProjectionConfig
    | SchemaConfig
    | SurveyConfig
    | TranslationConfig,
) -> AsyncGenerator[LedgerModel]:
    """Build one step's model, wrapped to check and record requests.

    Use it in an ``async with`` block. The step uses one SDK client, which uploads
    use too, and which is closed when the block ends, also when it ends with an error
    or is canceled. PydanticAI closes only the clients it creates itself. A step that
    sends requests about single pages makes a wrapper for each page and agent with
    `LedgerModel.for_page`, on the same client.

    Parameters
    ----------
    choice
        The step's model.
    config
        The run's settings: the retry count and any price overrides.
    context
        The guard, ledger, PDF, run and step the requests belong to.
    step_settings
        The step's settings: its effort (Anthropic's adaptive-thinking effort,
        Gemini's thinking level, or OpenAI's reasoning effort), the most tokens one
        answer may contain, thinking included, and how long one attempt at a request
        may take.

    Yields
    ------
    LedgerModel
        The model, ready for a PydanticAI agent. No request has been sent.

    Raises
    ------
    MissingApiKeyError
        If the provider's API key is not set.

    Examples
    --------
    ::

        async with build_model(choice=config.survey_model, config=config,
                               context=context,
                               step_settings=config.advanced.survey) as model:
            survey, transport = await run_survey(model=model, ...)
    """

    settings = choice.profile.effort_settings(step_settings.effort)
    settings["max_tokens"] = step_settings.max_output_tokens
    client = _sdk_client(
        choice=choice,
        config=config,
        request_timeout_seconds=step_settings.request_timeout_seconds,
    )
    try:
        model = _provider_model(choice=choice, client=client, settings=settings)
        yield LedgerModel(model, choice=choice, config=config, context=context)
    finally:
        await _close(client)


async def ignore_events(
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


def output_mode(model: Model) -> OutputMode:
    """Return how a model gives structured output.

    Parameters
    ----------
    model
        The model.

    Returns
    -------
    OutputMode
        ``prompted`` when the provider's profile asks for it (Anthropic and Google)
        or the model has no JSON-schema output, otherwise ``native``.
    """

    provider = PROFILES.get(model.system)
    if provider is not None and provider.output_mode == "prompted":
        return "prompted"
    return "native" if model.profile.get("supports_json_schema_output") else "prompted"


def structured_output[OutputT](
    model: Model, output_type: type[OutputT], *, strict: bool | None = None
) -> NativeOutput[OutputT] | PromptedOutput[OutputT]:
    """Ask a model for structured output in its `output_mode`.

    Parameters
    ----------
    model
        The model.
    output_type
        The Pydantic model the answer must match.
    strict
        Whether native output asks the provider to hold the answer to the schema in
        its strict mode, given to pydantic-ai's `NativeOutput` unchanged. ``None``
        leaves the choice to pydantic-ai, which asks for strict mode when it finds
        that the schema fits it. ``False`` is for a schema with a field that may hold
        any JSON, which pydantic-ai counts as fitting and OpenAI's strict mode
        rejects. Prompted output ignores it.

    Returns
    -------
    NativeOutput[OutputT] | PromptedOutput[OutputT]
        The agent's ``output_type``.
    """

    if output_mode(model) == "native":
        return NativeOutput(output_type, strict=strict)
    return PromptedOutput(output_type)
