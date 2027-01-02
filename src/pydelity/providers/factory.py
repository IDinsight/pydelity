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

from collections.abc import AsyncGenerator, AsyncIterable, Iterator, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import Any

# Third Party Library
from anthropic import AsyncAnthropic
from google.genai import Client
from google.genai.types import HttpOptions, HttpRetryOptions
from openai import AsyncOpenAI
from openai.types import responses
from pydantic import BaseModel
from pydantic_ai import Agent, AgentRunResult, NativeOutput, PromptedOutput, RunContext
from pydantic_ai.capabilities import AbstractCapability
from pydantic_ai.messages import (
    AgentStreamEvent,
    ModelResponse,
    ModelResponseStreamEvent,
    TextPart,
    UserContent,
)
from pydantic_ai.models import Model
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.models.openai import (
    OpenAIResponsesModel,
    OpenAIResponsesStreamedResponse,
)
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
from pydelity.providers.profiles import (
    OPENAI_STREAM_VERSION,
    AnswerFormat,
    ModelChoice,
    OutputMode,
)
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.fingerprints import DecoderProof

# Milliseconds in a second, for google-genai's timeout.
_MS_PER_SECOND = 1_000


@dataclass
class _ProjectionStream(OpenAIResponsesStreamedResponse):
    """Require the streamed projection to agree with the completed response.

    PydanticAI builds text parts from deltas. A missing delta can leave valid
    JSON with a different value. Keep the provider's final text for this
    request until we can compare it with what the agent will receive.
    """

    _deltas: dict[tuple[int, int], list[str]] = field(default_factory=dict, init=False)
    _text_done: list[tuple[int, int, str]] = field(default_factory=list, init=False)
    _parts: list[tuple[int, int, str]] = field(default_factory=list, init=False)
    _messages: list[tuple[int, tuple[str, ...]]] = field(
        default_factory=list, init=False
    )
    _completed: dict[int, tuple[str, ...]] | None = field(default=None, init=False)
    _conflict: bool = field(default=False, init=False)

    def _agrees(self, response: ModelResponse) -> bool:
        """Compare the assembled deltas and each finished message and part."""

        if not self._completed or self._messages != list(self._completed.items()):
            return False
        expected = [
            (output, content, text)
            for output, parts in self._completed.items()
            for content, text in enumerate(parts)
        ]
        # A missing or repeated event can leave the concatenated text unchanged.
        deltas = [
            (output, content, "".join(chunks))
            for (output, content), chunks in self._deltas.items()
        ]
        return deltas == self._text_done == self._parts == expected and "".join(
            text for _, _, text in expected
        ) == "".join(
            part.content for part in response.parts if isinstance(part, TextPart)
        )

    def _map_event(
        self, chunk: responses.ResponseStreamEvent
    ) -> Iterator[ModelResponseStreamEvent]:
        """Keep final copies of the text before the adapter discards them."""

        if isinstance(chunk, responses.ResponseTextDeltaEvent):
            position = (chunk.output_index, chunk.content_index)
            self._deltas.setdefault(position, []).append(chunk.delta)
        elif isinstance(chunk, responses.ResponseTextDoneEvent):
            self._text_done.append(
                (chunk.output_index, chunk.content_index, chunk.text)
            )
        elif isinstance(chunk, responses.ResponseContentPartDoneEvent):
            if isinstance(chunk.part, responses.ResponseOutputText):
                self._parts.append(
                    (chunk.output_index, chunk.content_index, chunk.part.text)
                )
        elif isinstance(chunk, responses.ResponseOutputItemDoneEvent):
            if isinstance(chunk.item, responses.ResponseOutputMessage):
                self._messages.append((chunk.output_index, self._texts(chunk.item)))
        elif isinstance(chunk, responses.ResponseCompletedEvent):
            if self._completed is not None:
                # Each completion carries the full usage for this request.
                # Passing it on twice would charge the same response twice.
                self._conflict = True
                return iter(())
            self._conflict |= chunk.response.status != "completed"
            self._completed = {
                index: self._texts(item)
                for index, item in enumerate(chunk.response.output)
                if isinstance(item, responses.ResponseOutputMessage)
            }
        return super()._map_event(chunk)

    def _stream_version(self, response: ModelResponse) -> int | None:
        """Attest only to completed text that agrees with this attempt's deltas."""

        if self._conflict or not self._agrees(response):
            return None
        return OPENAI_STREAM_VERSION

    def _texts(self, message: responses.ResponseOutputMessage) -> tuple[str, ...]:
        """Require a complete message of text parts."""

        texts = tuple(
            part.text
            for part in message.content
            if isinstance(part, responses.ResponseOutputText)
        )
        if (
            message.status != "completed"
            or len(texts) != len(message.content)
            or not all(isinstance(text, str) for text in texts)
        ):
            self._conflict = True
        return texts

    def get(self) -> ModelResponse:
        """Preserve usage and route inconsistent text through format retries."""

        response = super().get()
        if (
            response.state == "complete"
            and response.finish_reason == "stop"
            and self._stream_version(response) is None
        ):
            response.state = "incomplete"
        return response


class _ProjectionModel(OpenAIResponsesModel):
    """Check streamed text for the projector and window verifier."""

    @property
    def _streamed_response_cls(self) -> type[OpenAIResponsesStreamedResponse]:
        """Use a fresh comparison for each model request."""

        return _ProjectionStream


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
    projection: bool,
    settings: ModelSettings,
) -> Model:
    """Build the provider's model on its SDK client.

    Parameters
    ----------
    choice
        The provider and model ID.
    client
        The provider's SDK client, from `_sdk_client`.
    projection
        Whether to check the streamed text of a projection window.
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
    model = _ProjectionModel if projection else OpenAIResponsesModel
    return model(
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
    `LedgerModel.for_agent`, on the same client.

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

    settings = choice.settings(
        effort=step_settings.effort,
        max_output_tokens=step_settings.max_output_tokens,
        step=context.step,
    )
    client = _sdk_client(
        choice=choice,
        config=config,
        request_timeout_seconds=step_settings.request_timeout_seconds,
    )
    try:
        model = _provider_model(
            choice=choice,
            client=client,
            projection=isinstance(step_settings, ProjectionConfig),
            settings=settings,
        )
        yield LedgerModel(model, choice=choice, config=config, context=context)
    finally:
        await _close(client)


def create_agent[OutputT: BaseModel](  # noqa: PLR0913 - the output contract and optional decoder
    *,
    capabilities: Sequence[AbstractCapability[None]] = (),
    check_retries: int,
    instructions: str,
    model: LedgerModel,
    output_type: type[OutputT],
    retry_rule: RetryRule[Any] | None = None,
    strict: bool | None = None,
) -> Agent[None, OutputT]:
    """Create an agent, and tell its model what the answers look like.

    Parameters
    ----------
    capabilities
        Extra steps that PydanticAI runs around the request.
    check_retries
        How many times the model can answer again after a failed check.
    instructions
        The agent's instructions.
    model
        The model that the agent asks.
    output_type
        The answer's type.
    retry_rule
        What decides whether an answer goes back to the model, if anything does.
    strict
        Whether the provider must enforce the answer's schema, or ``None`` for its
        default.

    Returns
    -------
    Agent[None, OutputT]
        The agent.
    """

    model.rule = retry_rule
    model.answer = AnswerFormat(
        check_retries=check_retries,
        instructions=instructions,
        output_type=output_type,
        strict=strict,
    )
    return Agent(
        capabilities=capabilities,
        instructions=instructions,
        model=model,
        output_type=structured_output(
            model=model, output_type=output_type, strict=strict
        ),
        retries={"output": check_retries},
    )


def decoder_proof[OutputT](
    *, agent: Agent[None, OutputT], result: AgentRunResult[OutputT]
) -> DecoderProof | None:
    """Return the record of how the agent's final answer was read.

    Parameters
    ----------
    agent
        The agent that ran.
    result
        What the agent returned.

    Returns
    -------
    DecoderProof | None
        The record, or ``None`` when there is none for this result.
    """

    model = agent.model
    if not isinstance(model, LedgerModel) or model.decoder is None:
        return None
    run_id, proof = model.decoder
    if run_id != result.run_id or not proof.matches(
        attempts=result.usage.requests,
        decoder_sha256=proof.decoder_sha256,
        outcome=result.output,
    ):
        return None
    return proof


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


def output_mode(model: LedgerModel) -> OutputMode:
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

    return model.choice.output_mode(
        supports_schema=model.profile.get("supports_json_schema_output", False)
    )


async def run_model[OutputT](
    *, agent: Agent[None, OutputT], content: list[UserContent], streamed: bool
) -> AgentRunResult[OutputT]:
    """Run an agent once and record its completed request.

    Parameters
    ----------
    agent
        The agent.
    content
        The user message's parts.
    streamed
        Whether the answer arrives as a stream.

    Returns
    -------
    AgentRunResult[OutputT]
        What the agent returned.

    Raises
    ------
    RuntimeError
        If the agent's model does not keep a ledger.
    """

    model = agent.model
    if not isinstance(model, LedgerModel):
        raise RuntimeError("A model request requires a ledger.")
    async with model.planned(content=content, streamed=streamed):
        result = await agent.run(
            event_stream_handler=ignore_events if streamed else None,
            user_prompt=content,
        )
        model.record_completed(
            content=content,
            decoder=decoder_proof(agent=agent, result=result),
            result=result,
        )
        return result


def structured_output[OutputT](
    model: LedgerModel, output_type: type[OutputT], *, strict: bool | None = None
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
