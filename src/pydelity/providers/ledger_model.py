"""``LedgerModel``: checks ``max_cost`` before each model request and records each one.

Every model pydelity builds is wrapped in a `LedgerModel`. Before a request is sent,
it asks the run's ``max_cost`` guard whether the request may go ahead, and the guard
holds the request's highest possible cost until the request ends. After a response
arrives, it prices the response's usage and appends a line to the output folder's
``cost.jsonl``, with the step, page and agent the request belongs to. A streamed
request is priced and recorded once its stream closes. A request that the provider
fails or rejects, after the SDK's retries, raises `pydelity.errors.ProviderError`,
which says when the provider rejected the request as longer than the model's context
window. A request that carries only some pages of the PDF, cut into a PDF of their
own, goes through a wrapper from `LedgerModel.for_range`, which counts only those
pages.
"""

# Standard Library
import asyncio
import hashlib
import json
import math
import re

from collections.abc import AsyncGenerator, Generator, Sequence
from contextlib import asynccontextmanager, contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from decimal import Decimal
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple

# Third Party Library
from loguru import logger
from pydantic_ai import AgentRunResult, RunContext
from pydantic_ai.exceptions import (
    ModelAPIError,
    ModelConnectionError,
    ModelContextWindowExceededError,
    ModelHTTPError,
    ModelRequestRejectedError,
)
from pydantic_ai.messages import (
    BinaryContent,
    CachePoint,
    DocumentUrl,
    ImageUrl,
    ModelMessage,
    ModelRequest,
    ModelResponse,
    SystemPromptPart,
    TextContent,
    UploadedFile,
    UserContent,
    UserPromptPart,
)
from pydantic_ai.models import Model, ModelRequestParameters, StreamedResponse
from pydantic_ai.models.wrapper import WrapperModel
from pydantic_ai.settings import ModelSettings
from pydantic_core import to_json

# Package Library
from pydelity.config.schemas import Config
from pydelity.costs.accounting import _Attempt
from pydelity.costs.budget import (
    _SURVEY_RANGES,
    PROMPT_CHARS_PER_TOKEN,
    TYPICAL_OUTPUT_TOKENS,
    TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS,
    SpendGuard,
    _Job,
    _outside_plan,
    _price,
    _Replacement,
    _Request,
    _step_estimate,
    format_usd,
)
from pydelity.costs.ledger import append_entry
from pydelity.costs.pricing import price_response, price_usage
from pydelity.costs.schemas import LedgerEntry, StepEstimate
from pydelity.errors import ProviderError, _http_status
from pydelity.pipeline import current as publication
from pydelity.providers.profiles import ModelChoice, _AnswerFormat, _RequestModel
from pydelity.providers.uploads import _UploadedPdf
from pydelity.schema_versions import LEDGER_SCHEMA_VERSION
from pydelity.utils.answers import _DecoderProof, _outcome_hash
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.fingerprints import (
    _Completed,
    _Evidence,
    _ImagePart,
    _PageMessage,
    _RequestInputs,
    _TextPart,
    fingerprint,
    prompt_hash,
)
from pydelity.utils.pdf import (
    PdfInfo,
    PdfRange,
    _pdf_evidence,
    _PdfEvidence,
    _snapshot_sha256,
)

if TYPE_CHECKING:
    # Package Library
    from pydelity.extracting.rendering import UprightImage, _PageView

# Ledger costs are rounded to this many decimal places of a US dollar.
_COST_QUANTUM = Decimal("0.000001")

# The agent can create its ledger wrapper before an upload fails. Scope the
# change to the replacement invocation, even when other chains run concurrently.
_FALLBACK = ContextVar[tuple[str, str, int] | None]("pydelity_fallback", default=None)

# The lowest HTTP status code of a server error, which the SDKs retry.
_FIRST_SERVER_ERROR_CODE = 500

# HTTP status codes below 500 that the SDKs treat as temporary and retry.
_TEMPORARY_STATUS_CODES = frozenset({408, 409, 429})


class _ContentSize(NamedTuple):
    """How much a request message or prompt holds.

    Attributes
    ----------
    chars
        Characters of text.
    documents
        Documents, such as PDFs, sent inline, by URL or as an uploaded file.
    images
        Images, sent inline or by URL.
    """

    chars: int
    documents: int
    images: int


class _Picture(BinaryContent):
    """Keep the render dimensions locally, outside the provider's image metadata."""

    def __init__(
        self,
        *,
        choice: ModelChoice,
        image: "UprightImage",
        kind: str = "visible",
        target: tuple[int, int] | None = None,
    ) -> None:
        """Attach one JPEG with the detail setting the provider accepts."""

        view = image._view
        if (
            view is None
            or view.kind != kind
            or view.dpi != image.dpi
            or (target is not None and target != (view.page_index, view.rotation))
        ):
            raise _outside_plan()
        detail = choice.profile.image_detail
        super().__init__(
            data=image.data,
            media_type="image/jpeg",
            vendor_metadata=None if detail is None else {"detail": detail},
        )
        self._view = view
        self.height_px = image.height_px
        self.width_px = image.width_px


@dataclass(frozen=True, repr=False)
class _Send:
    """The PydanticAI arguments, including any retry feedback."""

    messages: list[ModelMessage]
    parameters: ModelRequestParameters
    settings: ModelSettings | None
    streamed: bool

    def _initial(self, *, answer: _AnswerFormat, part_count: int) -> ModelRequest:
        """Separate a retry's framing note from the original user turn."""

        if not self.messages or not isinstance(first := self.messages[0], ModelRequest):
            raise _outside_plan()
        if first.instructions != answer.instructions:
            raise _outside_plan()
        # A retry can add a leading system note. Keep the original notes in the
        # identity and count every note when sizing the full history.
        if (
            self._retry()
            and len(first.parts) == part_count + 1
            and isinstance(first.parts[0], SystemPromptPart)
        ):
            return replace(first, parts=first.parts[1:])
        return first

    def _retry(self) -> bool:
        """Require each earlier answer to have a corresponding feedback turn."""

        if len(self.messages) % 2 != 1 or any(
            not isinstance(message, ModelResponse if index % 2 else ModelRequest)
            for index, message in enumerate(self.messages)
        ):
            raise _outside_plan()
        return len(self.messages) > 1


@dataclass(frozen=True)
class _Signature:
    """Match by attachment bytes across runs and by upload handle within a send."""

    attachment: _PdfEvidence | None
    fingerprint: str
    part_count: int
    prompt_sha256: str
    snapshot_sha256: str
    streamed: bool
    uploads: tuple[str, ...]
    views: tuple["_PageView", ...]
    # The live comparison still checks the complete content above. Retain
    # the section hashes for later inspection without the original PDF.
    page_sha256: str | None = field(compare=False, default=None)
    token: object = field(compare=False, default_factory=object, repr=False)


def _attachment_evidence(
    *,
    documents: Sequence[BinaryContent | UploadedFile],
    inputs: _RequestInputs,
    live: bool,
    pdf: PdfInfo | None,
) -> _PdfEvidence | None:
    """Identify the one PDF in this request, independently of its handle."""

    if not documents:
        if inputs.step == "survey" or inputs.bounds is not None:
            raise _outside_plan()
        return None
    if len(documents) != 1 or pdf is None:
        raise _outside_plan()

    item = documents[0]
    evidence = _pdf_evidence(
        bounds=inputs.bounds,
        pdf_sha256=pdf.sha256,
        source_sha256=inputs.pdf_sha256,
        transport="upload" if isinstance(item, UploadedFile) else "request",
    )
    if (
        live
        and isinstance(item, UploadedFile)
        and (
            not isinstance(item, _UploadedPdf)
            or not item._matches(evidence=evidence, pdf=pdf)
        )
    ):
        raise _outside_plan()
    return evidence


def _checked_view(*, inputs: _RequestInputs, item: _Picture) -> "_PageView":
    """Require the right source, role and permission for the picture."""

    view = item._view
    if view.pdf_sha256 != inputs.pdf_sha256:
        raise _outside_plan()
    if view.kind != "visible":
        if inputs.step != "extraction" or inputs.page_index != view.page_index:
            raise _outside_plan()
        if view.kind == "supplement" and inputs.recover_obscured is not True:
            raise _outside_plan()
        if view.kind == "sheet" and inputs.agent != "verifier":
            raise _outside_plan()
    return view


def _content_part(item: UserContent, *, pdf: PdfInfo | None) -> str:
    """Hash an ordered part without keeping text, JPEGs or PDF data."""

    if isinstance(item, str):
        return fingerprint(("text", item))
    if isinstance(item, CachePoint):
        return fingerprint((item.kind, item.ttl))
    if isinstance(item, _Picture):
        digest = hashlib.sha256(item.data).hexdigest()
        if item.media_type != "image/jpeg" or not item._view._matches(
            height_px=item.height_px, sha256=digest, width_px=item.width_px
        ):
            raise _outside_plan()
        return fingerprint(
            (
                item.kind,
                item.media_type,
                len(item.data),
                digest,
                item.width_px,
                item.height_px,
                item.vendor_metadata,
            )
        )
    if pdf is None or not isinstance(item, UploadedFile | BinaryContent):
        raise _outside_plan()
    if item.media_type != "application/pdf":
        raise _outside_plan()
    if isinstance(item, UploadedFile):
        return fingerprint(
            (
                item.kind,
                item.provider_name,
                item.media_type,
                pdf.bytes,
                pdf.sha256,
                item.vendor_metadata,
            )
        )
    if not pdf._matches_bytes(item.data):
        raise _outside_plan()
    return fingerprint(
        (item.kind, item.media_type, pdf.bytes, pdf.sha256, item.vendor_metadata)
    )


def _definitive_rejection(error: ModelAPIError) -> bool:
    """Keep uncertainty for timeouts, connection failures and server errors."""

    # An SDK can map an error inside an open stream to a client status.
    if error.in_stream:
        return False
    if isinstance(error, ModelRequestRejectedError):
        return True
    return isinstance(error, ModelHTTPError) and error.status_code in {
        400,
        401,
        402,
        403,
        404,
        405,
        413,
        415,
        422,
        429,
    }


def _document_prompt(
    *,
    attachment: str | None,
    inputs: _RequestInputs,
    message: ModelRequest,
    parameters: ModelRequestParameters,
    settings: ModelSettings | None,
) -> str:
    """Compare a streamed PDF or text request without opening the source.

    The dispatch fingerprint also checks the exact size and bytes. The
    attachment proof binds the transport. Use the recorded range proof
    for surveys and the full PDF digest or no attachment for other documents.
    """

    parts = [fingerprint(message.instructions)]
    for part in message.parts:
        if isinstance(part, SystemPromptPart):
            parts.append(fingerprint((part.part_kind, part.content)))
            continue
        if not isinstance(part, UserPromptPart) or isinstance(part.content, str):
            raise ValueError("Unexpected document message.")
        items = part.content
        if items and isinstance(items[0], BinaryContent | UploadedFile):
            items = items[1:]
        values = [_content_part(item=item, pdf=None) for item in items]
        parts.append(fingerprint((part.part_kind, attachment, values)))
    return inputs._fingerprint(
        parameters=parameters, parts=parts, settings=settings, streamed=True
    )


def _evidence_parts(
    *, content: Sequence[UserContent], inputs: _RequestInputs
) -> list[_ImagePart | _TextPart]:
    """Keep the order of views and separately rendered sections."""

    parts: list[_ImagePart | _TextPart] = []
    marked = False
    for item in content:
        if isinstance(item, CachePoint):
            marked = True
        elif isinstance(item, _Picture):
            parts.append(_image_part(item))
        elif isinstance(item, _PageMessage):
            parts.extend(item.parts)
        elif isinstance(item, str) and inputs.step in (
            "extraction",
            "assembly",
        ):
            if inputs.step == "extraction":
                if not marked or any(part.kind == "legend" for part in parts):
                    continue
                kind = "legend"
            elif inputs.page_index is None or inputs._chain or inputs._decision:
                continue
            else:
                kind = "guide"
            parts.append(_TextPart(kind=kind, sha256=fingerprint(item)))
    return parts


@contextmanager
def _fallback(*, condition: str, reason: str, typical: int) -> Generator[None]:
    """Price a replacement invocation once its messages and tools exist."""

    token = _FALLBACK.set((condition, reason, typical))
    try:
        yield
    finally:
        _FALLBACK.reset(token)


def _feedback(messages: Sequence[ModelMessage]) -> bytes | None:
    """Keep retry feedback, history and usage unchanged while reserving its cost.

    The provider can add a note to the first turn when it renders a retry.
    This digest lasts for one send. Only the original request identifies the job.
    """

    if len(messages) <= 1:
        return None
    first = messages[0]
    if not isinstance(first, ModelRequest):
        raise _outside_plan()
    notes = [part.content for part in first.parts if isinstance(part, SystemPromptPart)]
    return hashlib.sha256(to_json((notes, messages[1:]), bytes_mode="base64")).digest()


def _image_part(item: _Picture) -> _ImagePart:
    """Identify an ordered view by its actual bytes and dimensions."""

    return _ImagePart(
        height_px=item.height_px,
        kind=item._view.kind,
        sha256=f"sha256:{hashlib.sha256(item.data).hexdigest()}",
        width_px=item.width_px,
    )


def _input_tokens(
    *,
    image_tokens: int,
    messages: Sequence[ModelMessage],
    parameters: ModelRequestParameters,
    pdf_tokens: int,
) -> int:
    """Estimate a request's input tokens, as the cost estimate does.

    Text counts `PROMPT_CHARS_PER_TOKEN` characters per token, including the output
    and tool schemas. Each document counts ``pdf_tokens`` and each image
    ``image_tokens``. Each earlier answer counts the output tokens the provider
    reported for it or the size of its serialized parts, whichever is larger.

    Parameters
    ----------
    image_tokens
        Input tokens to count for each image the request carries.
    messages
        The messages the request sends.
    parameters
        The request's tools and output schema.
    pdf_tokens
        Estimated input tokens for each document the request carries.

    Returns
    -------
    int
        The estimated input tokens.
    """

    chars = _schema_chars(parameters)
    documents = 0
    images = 0
    earlier_output_tokens = 0
    for message in messages:
        if isinstance(message, ModelResponse):
            # Retry history can include a tool call or an answer without usage.
            # Count the serialized answer once, even when usage was reported.
            history = len(to_json(message.parts, bytes_mode="base64"))
            earlier_output_tokens += max(
                message.usage.output_tokens, math.ceil(history / PROMPT_CHARS_PER_TOKEN)
            )
            continue
        size = _request_size(message)
        chars += size.chars
        documents += size.documents
        images += size.images

    text_tokens = math.ceil(chars / PROMPT_CHARS_PER_TOKEN)
    return (
        text_tokens
        + documents * pdf_tokens
        + images * image_tokens
        + earlier_output_tokens
    )


def _is_temporary(error: ModelAPIError) -> bool:
    """Tell whether a failure is of a kind the provider SDKs retry.

    Parameters
    ----------
    error
        The error PydanticAI raised.

    Returns
    -------
    bool
        ``True`` for a connection error, a timeout, or HTTP 408, 409, 429 or 5xx.
    """

    if isinstance(error, ModelConnectionError):
        return True
    if isinstance(error, ModelHTTPError):
        code = error.status_code
        return code in _TEMPORARY_STATUS_CODES or code >= _FIRST_SERVER_ERROR_CODE
    return False


def _page_prompt(  # noqa: PLR0913 - one prepared image request and its delivery mode
    *,
    answer: _AnswerFormat,
    choice: ModelChoice,
    content: Sequence[UserContent | _ImagePart | _TextPart],
    inputs: _RequestInputs,
    settings: ModelSettings,
    streamed: bool,
) -> str:
    """Recompose a prepared page or break request from its ordered parts."""

    parts: list[UserContent] = []
    legend = False
    for item in content:
        if isinstance(item, _PageMessage):
            parts.append(item.sha256)
        elif isinstance(item, _Picture | _ImagePart):
            image = item if isinstance(item, _ImagePart) else _image_part(item)
            parts.append(prompt_hash("image/jpeg", choice.profile.image_detail, image))
        elif isinstance(item, CachePoint):
            parts.append(item)
            legend = True
        elif isinstance(item, _TextPart) and legend:
            parts.append(item.sha256)
            legend = False
        elif isinstance(item, str):
            parts.append(fingerprint(item) if legend else item)
            legend = False
        else:
            raise ValueError("Unexpected page content.")
    effective, message, parameters = _prepared(
        answer=answer, choice=choice, content=parts, settings=settings
    )
    hashes = [fingerprint(message.instructions)]
    for part in message.parts:
        if isinstance(part, SystemPromptPart):
            hashes.append(fingerprint((part.part_kind, part.content)))
        elif isinstance(part, UserPromptPart) and not isinstance(part.content, str):
            values = [_content_part(item=item, pdf=None) for item in part.content]
            hashes.append(fingerprint((part.part_kind, values)))
        else:
            raise ValueError("Unexpected page request.")
    return inputs._fingerprint(
        parameters=parameters, parts=hashes, settings=effective, streamed=streamed
    )


def _plan_request(  # noqa: PLR0913 - the offline inputs to one invocation
    *,
    answer: _AnswerFormat,
    choice: ModelChoice,
    content: Sequence[UserContent],
    inputs: _RequestInputs,
    pdf: PdfInfo | None,
    settings: ModelSettings,
    streamed: bool,
) -> _Signature:
    """Prepare a structured request using only local provider information."""

    if (
        inputs.model != choice.setting
        or inputs.check_retries != answer.check_retries
        or any(
            isinstance(item, UploadedFile) and item.provider_name != choice.provider
            for item in content
        )
    ):
        raise _outside_plan()
    effective, message, parameters = _prepared(
        answer=answer, choice=choice, content=content, settings=settings
    )
    planned = _signature(
        inputs=inputs,
        message=message,
        parameters=parameters,
        pdf=pdf,
        settings=effective,
        streamed=streamed,
    )
    if (
        inputs.step in ("extraction", "page_breaks")
        or inputs._chain
        or inputs._decision
    ):
        digest = _page_prompt(
            answer=answer,
            choice=choice,
            content=content,
            inputs=inputs,
            settings=settings,
            streamed=streamed,
        )
        return replace(planned, page_sha256=digest)
    return planned


def _prepared(
    *,
    answer: _AnswerFormat,
    choice: ModelChoice,
    content: Sequence[UserContent],
    settings: ModelSettings,
) -> tuple[ModelSettings | None, ModelRequest, ModelRequestParameters]:
    """Apply the same local adapter transforms on dispatch and replay."""

    model = _RequestModel(choice)
    effective, parameters = model._prepare(answer=answer, settings=settings)
    request = ModelRequest(
        instructions=answer.instructions, parts=[UserPromptPart(content=content)]
    )
    # A document can quote text that looks like a system instruction. The
    # provider adds notes about those quotations to the message it sends.
    messages = model.prepare_messages(
        messages=[request], model_request_parameters=parameters
    )
    if len(messages) != 1 or not isinstance(messages[0], ModelRequest):
        raise _outside_plan()
    return effective, messages[0], parameters


def _provider_message(error: ModelAPIError) -> str:
    """Return the provider's own error message, or the exception's text.

    Parameters
    ----------
    error
        The error PydanticAI raised.

    Returns
    -------
    str
        The ``message`` in the provider's error body (Anthropic nests it under
        ``error``), unchanged; otherwise the exception's text.
    """

    body = error.body
    if isinstance(body, dict):
        detail = body.get("error", body)
        if isinstance(detail, dict) and isinstance(detail.get("message"), str):
            return detail["message"]
    return error.message


def _request_size(message: ModelRequest) -> _ContentSize:
    """Measure one request message: its text characters, documents and images.

    Parameters
    ----------
    message
        The request message.

    Returns
    -------
    _ContentSize
        What the message holds.
    """

    chars = len(message.instructions or "")
    documents = 0
    images = 0
    for part in message.parts:
        if isinstance(part, UserPromptPart):
            size = _user_content_size(part.content)
            chars += size.chars
            documents += size.documents
            images += size.images
        else:
            chars += len(str(getattr(part, "content", "")))
    return _ContentSize(chars=chars, documents=documents, images=images)


def _schema_chars(parameters: ModelRequestParameters) -> int:
    """Count the request's tools and answer format, including their descriptions."""

    chars = 0
    for tool in [*parameters.function_tools, *parameters.output_tools]:
        chars += len(tool.name) + len(tool.description or "")
        chars += len(json.dumps(tool.parameters_json_schema))
    for native in parameters.native_tools:
        chars += len(str(native))
    if instructions := parameters.prompted_output_instructions:
        return chars + len(instructions)
    output = parameters.output_object
    if output is not None:
        chars += len(output.name or "") + len(output.description or "")
        chars += len(json.dumps(output.json_schema))
    return chars


def _signature(  # noqa: PLR0913 - the prepared request and its source
    *,
    inputs: _RequestInputs,
    live: bool = False,
    message: ModelRequest,
    parameters: ModelRequestParameters,
    pdf: PdfInfo | None,
    settings: ModelSettings | None,
    streamed: bool,
) -> _Signature:
    """Compare the complete initial request separately from any later attempts."""

    parts: list[str] = []
    documents: list[BinaryContent | UploadedFile] = []
    views: list[_PageView] = []
    try:
        for part in message.parts:
            if isinstance(part, SystemPromptPart):
                parts.append(fingerprint((part.part_kind, part.content)))
            elif isinstance(part, UserPromptPart):
                items = (
                    [part.content] if isinstance(part.content, str) else part.content
                )
                values = [_content_part(item=item, pdf=pdf) for item in items]
                parts.append(fingerprint((part.part_kind, values)))
                views.extend(
                    _checked_view(inputs=inputs, item=item)
                    for item in items
                    if isinstance(item, _Picture)
                )
                documents.extend(
                    item
                    for item in items
                    if isinstance(item, UploadedFile)
                    or (
                        isinstance(item, BinaryContent)
                        and item.media_type == "application/pdf"
                    )
                )
            else:
                raise _outside_plan()
        attachment = _attachment_evidence(
            documents=documents, inputs=inputs, live=live, pdf=pdf
        )
        key = inputs._fingerprint(
            parameters=parameters, parts=parts, settings=settings, streamed=streamed
        )
    except (TypeError, ValueError):
        raise _outside_plan() from None
    if inputs.step in ("schema", "survey") or inputs._outline:
        source = None
        if attachment is not None:
            source = (
                attachment.compatibility
                if inputs.step == "survey"
                else attachment.pdf_sha256
            )
        prompt = _document_prompt(
            attachment=source,
            inputs=inputs,
            message=message,
            parameters=parameters,
            settings=settings,
        )
    else:
        prompt = fingerprint([message.instructions, parts])
    return _Signature(
        attachment=attachment,
        fingerprint=key,
        part_count=len(parts),
        prompt_sha256=prompt,
        snapshot_sha256=_snapshot_sha256(inputs.pdf_sha256),
        streamed=streamed,
        uploads=tuple(
            fingerprint(item.file_id)
            for item in documents
            if isinstance(item, UploadedFile)
        ),
        views=tuple(views),
    )


def _user_content_size(content: str | Sequence[UserContent]) -> _ContentSize:
    """Measure a user prompt: its text characters, documents and images.

    Parameters
    ----------
    content
        The prompt's content.

    Returns
    -------
    _ContentSize
        What the prompt holds. Documents are PDFs or other document files, sent
        inline, by URL or as an uploaded file; images are sent inline or by URL.
    """

    if isinstance(content, str):
        return _ContentSize(chars=len(content), documents=0, images=0)
    chars = 0
    documents = 0
    images = 0
    for item in content:
        if isinstance(item, str):
            chars += len(item)
        elif isinstance(item, TextContent):
            chars += len(item.content)
        elif isinstance(item, DocumentUrl | UploadedFile) or (
            isinstance(item, BinaryContent) and item.is_document
        ):
            documents += 1
        elif isinstance(item, ImageUrl) or (
            isinstance(item, BinaryContent) and item.is_image
        ):
            images += 1
    return _ContentSize(chars=chars, documents=documents, images=images)


@dataclass(frozen=True)
class LedgerContext:
    """What a step's model requests are checked against and recorded with.

    Attributes
    ----------
    agent
        The step's agent that makes the requests, such as ``extractor``; ``None`` for
        the step's own wrapper, which sends no request itself. Each request goes
        through a wrapper from `LedgerModel.for_agent`, `LedgerModel.for_page` or
        `LedgerModel.for_target`.
    guard
        The run's ``max_cost`` guard.
    ledger_path
        The output folder's ``cost.jsonl``.
    page_index
        The page the requests are about (0-based), or ``None`` when they are about
        the whole PDF.
    pdf
        The PDF the step's requests carry, or ``None`` when they carry none.
    pdf_range
        The pages of ``pdf`` the requests carry instead of the whole PDF, cut into a
        PDF of their own, or ``None`` when they carry the whole PDF or none.
    run_id
        The run that makes the requests.
    step
        The step that makes them, such as ``survey``.
    target
        What the requests are about within the step and page, such as a unit's ID, or
        ``None`` when the page, or the whole PDF, says what they are about.
    """

    agent: str | None
    guard: SpendGuard
    ledger_path: Path
    page_index: int | None
    pdf: PdfInfo | None
    pdf_range: PdfRange | None
    run_id: str
    step: str
    target: str | None


class LedgerModel(WrapperModel):
    """A model that checks ``max_cost`` before each request and records each response.

    Parameters
    ----------
    wrapped
        The provider's model.
    choice
        The step's model, which prices its requests.
    config
        The run's settings, for the prices and the retry count.
    context
        The guard, ledger, PDF, run, step, page and agent the requests belong to.
    """

    def __init__(
        self,
        wrapped: Model,
        *,
        choice: ModelChoice,
        config: Config,
        context: LedgerContext,
    ) -> None:
        """Wrap a provider's model for one step of one run."""

        super().__init__(wrapped)
        self._choice = choice
        self._config = config
        self._context = context
        self._answer: _AnswerFormat | None = None
        self._batch: tuple[int, int, str] | None = None
        self._proposal_sha256: str | None = None
        self._rule: RetryRule[Any] | None = None
        self._decoder: tuple[str, _DecoderProof] | None = None
        self._invocation: _Signature | None = None
        self._stream: StreamedResponse | None = None
        self._requests = 0
        self._retry_digest: bytes | None = None

    def _agent(self) -> str:
        """Return the agent that makes this wrapper's requests.

        Returns
        -------
        str
            The agent's name, such as ``surveyor``.

        Raises
        ------
        RuntimeError
            If the wrapper names no agent, so a request through it could not be
            recorded with its agent. Requests go through `for_agent`, `for_page` or
            `for_target`.
        """

        agent = self._context.agent
        if agent is None:
            raise RuntimeError(
                f"{self._label()} requests must go through a wrapper that names their "
                "agent"
            )
        return agent

    def _attachment(self) -> PdfInfo | None:
        """Return the PDF whose bytes a file reference represents."""

        pages = self._context.pdf_range
        return self._context.pdf if pages is None else pages.pdf

    def _check_attachment(self, evidence: _PdfEvidence) -> None:
        """Require the admitted source and the retained bytes on each send."""

        pdf = self._context.pdf
        if pdf is None:
            raise _outside_plan()
        pages = self._context.pdf_range
        if pages is not None and pages.source != pdf:
            raise _outside_plan()
        # Inline bytes were hashed directly in the message. Check the retained
        # buffer for remote references and the cutter inputs for every range.
        if pages is not None or evidence.transport == "upload":
            publication._attachment_bytes(pages or pdf)

    def _check_dispatch(
        self, request: _Request | None = None, *, send: _Send | None = None
    ) -> None:
        """Recheck the selected schema and ledger before contacting a provider."""

        context = self._context
        grant = context.guard._approved()
        grant._check_model(
            model=self._choice.setting,
            pdf=context.pdf,
            run_id=context.run_id,
            step=context.step,
        )
        if (
            self.wrapped.model_name != self._choice.model_id
            or self.wrapped.system != self._choice.provider
        ):
            raise _outside_plan()
        if request is not None:
            if (
                send is None
                or request.job != self._job()
                or request.pages != context.pdf_range
                or self._invocation is None
                or request.invocation is not self._invocation.token
            ):
                raise _outside_plan()
            self._check_send(send)
            if self._invocation.attachment is None:
                publication._plan_text_answer(
                    inputs=self._inputs(), prompt_sha256=self._invocation.prompt_sha256
                )
        publication._check_call()
        if self._context.step in ("schema", "projection"):
            publication._check_schema()
        path = self._context.ledger_path
        self._context.guard._check_admission(path)
        publication._check_ledger(path)
        publication._check_ledger(path.with_name(publication._CHECKPOINT))

    def _check_send(
        self, send: _Send
    ) -> tuple[ModelSettings | None, ModelRequestParameters]:
        """Compare the live adapter's preparation with the client-free plan."""

        if self._answer is None or self._invocation is None:
            raise _outside_plan()
        settings, parameters = self.wrapped.prepare_request(
            model_request_parameters=send.parameters, model_settings=send.settings
        )
        actual = _signature(
            inputs=self._inputs(),
            live=True,
            message=send._initial(
                answer=self._answer, part_count=self._invocation.part_count
            ),
            parameters=parameters,
            pdf=self._attachment(),
            settings=settings,
            streamed=send.streamed,
        )
        if actual != self._invocation or _feedback(send.messages) != self._retry_digest:
            raise _outside_plan()
        if actual.attachment is not None:
            self._check_attachment(actual.attachment)
        return settings, parameters

    async def _check_upload(self) -> None:
        """Wait for any pending spending decision before approving a PDF upload."""

        async with self._context.guard._lock:
            await asyncio.to_thread(self._check_dispatch)

    def _completed[OutputT](
        self,
        *,
        content: Sequence[UserContent],
        decoder: _DecoderProof | None,
        result: AgentRunResult[OutputT],
    ) -> None:
        """Record only a typed outcome of this invocation, after all retries."""

        request = self._invocation
        if request is None:
            raise _outside_plan()
        inputs = self._inputs()
        producer = inputs.agent != "verifier" or inputs.step == "page_breaks"
        if producer and self._rule is None:
            raise _outside_plan()
        terminal = None
        if producer and self._rule is not None:
            terminal = self._rule._exhausted_strict(
                check_retries=inputs.check_retries, result=result
            )
        self._context.guard._approved()._finish(
            attempts=result.usage.requests,
            fingerprint=request.fingerprint,
            invocation=request.token,
            job=self._job(),
        )
        pdf = request.attachment
        number, total = self._batch[:2] if self._batch else (None, None)
        evidence = _Evidence(
            number=number,
            parts=_evidence_parts(content=content, inputs=inputs),
            pdf_sha256=pdf.pdf_sha256 if pdf else None,
            streamed=request.streamed,
            total=total,
            transport=pdf.transport if pdf else None,
        )
        publication._completed(
            _Completed(
                attempts=result.usage.requests,
                decoder_sha256=decoder.decoder_sha256 if decoder else None,
                evidence=evidence,
                exhausted_strict=terminal,
                fingerprint=request.fingerprint,
                inputs=inputs,
                outcome=_outcome_hash(result.output),
                prompt_sha256=request.page_sha256 or request.prompt_sha256,
                proposal_sha256=self._proposal_sha256,
                snapshot_sha256=request.snapshot_sha256,
                transport_sha256=pdf.compatibility if pdf else None,
                visibility_sha256=publication._visibility(inputs),
            )
        )

    def _decoded(
        self,
        *,
        ctx: RunContext[None],
        decoder_sha256: str,
        outcome: object,
        rejected: bool = False,
    ) -> None:
        """Bind an adapter check to the current request before local edits."""

        request = self._invocation
        if request is None or ctx.partial_output or ctx.run_id is None:
            return
        agent = self._agent()
        attempts = ctx.usage.requests
        self._decoder = (
            ctx.run_id,
            _DecoderProof(
                agent=agent,
                attempts=attempts,
                decoder_sha256=decoder_sha256,
                fingerprint=request.fingerprint,
                outcome=outcome,
                rejected=rejected,
                streamed=request.streamed,
            ),
        )

    @asynccontextmanager
    async def _dispatch(self, send: _Send) -> AsyncGenerator[_Attempt]:
        """Check the initial request on each send and price the complete history."""

        context = self._context
        invocation = self._invocation
        if invocation is None:
            raise _outside_plan()
        settings, parameters = await asyncio.to_thread(self._check_send, send=send)
        upper_bound, input_tokens = self._upper_bound(
            messages=send.messages,
            model_settings=settings,
            parameters=parameters,
        )
        retry = send._retry()
        request = _Request(
            fingerprint=invocation.fingerprint,
            invocation=invocation.token,
            job=self._job(),
            model=self._choice.setting,
            pages=context.pdf_range,
            pdf=context.pdf,
            replacement=None
            if retry
            else self._estimate_fallback(input_tokens=input_tokens),
            retry=retry,
            run_id=context.run_id,
            step=context.step,
        )
        async with context.guard._dispatch(
            check=lambda: self._check_dispatch(request=request, send=send),
            request=request,
            upper_bound_usd=upper_bound,
        ) as attempt:
            # A format or check retry cannot inherit evidence from the prior send.
            self._decoder = None
            self._stream = None
            yield attempt

    async def _end_windows(self, unit: str) -> None:
        """Release the forecast for skipped windows of a stopped chain."""

        await self._context.guard._end_windows(unit)

    def _estimate_fallback(self, *, input_tokens: int) -> _Replacement | None:
        """Count each new window, range or replacement with its own retry allowance."""

        change = _FALLBACK.get()
        pages = self._context.pdf_range
        review = self._context.agent == "verifier"
        if change is not None:
            condition, reason, typical = change
        elif pages is not None:
            condition = _SURVEY_RANGES
            reason = f"Survey of {pages.label}"
            typical = (
                TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS
                if review
                else TYPICAL_OUTPUT_TOKENS
            )
        else:
            return None
        step = self._context.step
        if step not in ("assembly", "schema", "survey"):
            raise _outside_plan()
        advanced = self._config.advanced
        settings = {
            "assembly": advanced.assembly,
            "schema": advanced.schema,
            "survey": advanced.survey,
        }[step]
        price = _price(
            cold=step != "schema",
            config=self._config,
            input_tokens=input_tokens,
            model=self._choice.setting,
            output_tokens=min(typical, settings.max_output_tokens),
        )
        return _Replacement(
            condition=condition,
            estimate=_step_estimate(
                check_retries=settings.check_retries,
                conditions=[],
                expected=[price],
                model=self._choice.setting,
                name=step,
                verify=review,
            ),
            reason=reason,
        )

    def _inputs(self) -> _RequestInputs:
        """Bind the logical request to the run's selected PDF and permission."""

        return self._context.guard._approved()._inputs(
            job=self._job(), pages=self._context.pdf_range
        )

    def _job(self) -> _Job:
        """Identify this agent's unit of work."""

        return _Job(
            agent=self._agent(),
            page_index=self._context.page_index,
            target=self._context.target if self._batch is None else self._batch[2],
        )

    def _label(self) -> str:
        """Name the requests' step, and their page, agent and target where they apply.

        Returns
        -------
        str
            Such as ``Survey, surveyor``, ``Extraction, page 4 (index 3), verifier``
            or ``Assembly, page 4 (index 3), joiner, u-p0003-007``.
        """

        context = self._context
        parts = [context.step.capitalize()]
        if context.page_index is not None:
            parts.append(f"page {context.page_index + 1} (index {context.page_index})")
        if context.agent is not None:
            parts.append(context.agent)
        if context.pdf_range is not None:
            parts.append(context.pdf_range.label)
        elif context.target is not None and re.fullmatch(
            r"u-p[0-9]{4,}-[0-9]{3,}(?:, page indexes [0-9]+ to [0-9]+)?"
            r"|batch [0-9]+|break [0-9]+|mapping|outline|proposal",
            context.target,
        ):
            parts.append(context.target)
        return ", ".join(parts)

    def _pdf_sentence(self, pdf: PdfInfo) -> str:
        """Say which PDF, or which of its pages, a failed request carried.

        Parameters
        ----------
        pdf
            The step's PDF.

        Returns
        -------
        str
            Such as ``The request carried report.pdf (42 pages, 1,024 bytes).`` or,
            for a page range, which the request's target names, ``The request carried
            those pages of report.pdf as a PDF of their own (3 pages, 512 bytes).``
        """

        pages = self._context.pdf_range
        carried = pdf if pages is None else pages.pdf
        count = f"{carried.page_count} page" + ("" if carried.page_count == 1 else "s")
        size = f"({count}, {carried.bytes:,} bytes)"
        if pages is None:
            return f"The request carried {pdf.name} {size}."
        return (
            f"The request carried those pages of {pdf.name} as a PDF of their own "
            f"{size}."
        )

    def _provider_error(
        self,
        error: ModelAPIError,
        messages: Sequence[ModelMessage],
        *,
        answer_started: bool,
    ) -> ProviderError:
        """Turn a failed request's error into a `ProviderError`.

        Parameters
        ----------
        error
            The error PydanticAI raised, after the SDK's retries.
        messages
            The messages the request sent, to tell whether it carried the PDF.
        answer_started
            Whether the request failed after its streamed answer had started. The
            SDKs do not retry such a request.

        Returns
        -------
        ProviderError
            The message gives the outcome, location and retry count. The original
            provider message stays available for handling missing uploads.
        """

        choice = self._choice
        provider_message = _provider_message(error)
        status_code = error.status_code if isinstance(error, ModelHTTPError) else None
        temporary = _is_temporary(error)

        if isinstance(error, ModelContextWindowExceededError):
            outcome = "The request exceeded the context window."
        elif status_code is not None:
            outcome = f"The request failed with {_http_status(status_code)}."
        else:
            outcome = "The request failed without an HTTP status."
        sentences = [f"{choice.setting}: {outcome}"]
        if self._context.page_index is not None or self._context.target is not None:
            sentences.append(f"The request was for {self._label().lower()}.")
        pdf = self._context.pdf
        documents = sum(
            _request_size(message).documents
            for message in messages
            if isinstance(message, ModelRequest)
        )
        if pdf is not None and documents:
            sentences.append(self._pdf_sentence(pdf))
        if answer_started:
            sentences.append(
                "The answer stopped part way. A request is not retried once its "
                "answer has started."
            )
        elif temporary:
            retries = self._config.advanced.provider_retries
            word = "retry" if retries == 1 else "retries"
            sentences.append(
                f"It still failed after {retries} {word} (advanced.provider_retries)."
            )
        return ProviderError(
            " ".join(sentences),
            context_window_exceeded=isinstance(error, ModelContextWindowExceededError),
            model=choice.model_id,
            provider=choice.provider,
            provider_message=provider_message,
            status_code=status_code,
            temporary=temporary,
        )._for_display()

    async def _plan(
        self,
        *,
        chains: dict[str, tuple[int, ...]] | None = None,
        estimate: StepEstimate | None = None,
        jobs: Sequence[_Job],
        reason: str = "",
    ) -> None:
        """Recheck dependent batches before starting their producers or reviewers."""

        await self._context.guard._plan(
            chains=chains,
            estimate=estimate,
            jobs=jobs,
            reason=reason,
            step=self._context.step,
        )

    @asynccontextmanager
    async def _planned(
        self, *, content: Sequence[UserContent], streamed: bool
    ) -> AsyncGenerator[None]:
        """Give each agent run its own plan, including a transport fallback."""

        if self._answer is None:
            raise _outside_plan()
        inputs = self._inputs()
        step = getattr(self._config.advanced, inputs.step)
        settings = self._choice._settings(
            effort=step.effort,
            max_output_tokens=step.max_output_tokens,
            step=inputs.step,
        )
        planned = await asyncio.to_thread(
            _plan_request,
            answer=self._answer,
            choice=self._choice,
            content=content,
            inputs=inputs,
            pdf=self._attachment(),
            settings=settings,
            streamed=streamed,
        )
        if self._invocation is not None:
            raise _outside_plan()
        self._decoder = None
        self._invocation = planned
        try:
            yield
        finally:
            self._retry_digest = None
            self._invocation = None
            self._stream = None

    async def _record(self, response: ModelResponse, *, attempt: _Attempt) -> None:
        """Price a returned response once and settle its original attempt."""

        choice = self._choice
        cost, source = price_response(
            model=choice.setting,
            overrides=self._config.advanced.models,
            response=response,
        )
        usage = response.usage
        self._requests += 1
        entry = LedgerEntry(
            agent=self._agent(),
            attempt_id=attempt.attempt_id,
            cache_read_tokens=usage.cache_read_tokens,
            cache_write_tokens=usage.cache_write_tokens,
            cost_usd=None if cost is None else cost.quantize(_COST_QUANTUM),
            input_tokens=usage.input_tokens,
            model=choice.model_id,
            output_tokens=usage.output_tokens,
            page_index=self._context.page_index,
            price_source=source,
            provider=choice.provider,
            request=self._requests,
            response_model=response.model_name,
            run_id=self._context.run_id,
            schema_version=LEDGER_SCHEMA_VERSION,
            step=self._context.step,
            target=self._context.target,
            timestamp=datetime.now(UTC),
        )
        await self._context.guard._journal._finish(
            attempt,
            append=partial(append_entry, entry=entry, path=self._context.ledger_path),
            cost_usd=entry.cost_usd,
        )
        if cost is None:
            returned = f"{choice.provider}:{response.model_name or choice.model_id}"
            self._context.guard.warn_unpriced(
                message=(
                    f"Cost unknown for the response from {returned} requested as "
                    f"{choice.setting}. Check the reported usage and model prices."
                ),
                model=returned,
            )
        logger.debug(
            "{label} request {number}: {input} input and {output} output tokens, "
            "{cost}",
            cost="price unknown"
            if entry.cost_usd is None
            else format_usd(entry.cost_usd),
            input=usage.input_tokens,
            label=self._label(),
            number=self._requests,
            output=usage.output_tokens,
        )

    async def _reuse_review(
        self, *, page_index: int | None = None, target: str | None = None
    ) -> None:
        """Retire the planned review without recording another request."""

        await self._context.guard._reuse_review(page_index=page_index, target=target)

    def _reviewing(self, proposal: object) -> "LedgerModel":
        """Keep the submitted proposal, including any clipping, as a digest."""

        self._proposal_sha256 = _outcome_hash(proposal)
        return self

    def _reviews(self) -> int:
        """Count the reviews completed during this step."""

        return self._context.guard._approved()._reviews(self._context.step)

    async def _split(self, parent: _Job, *, children: dict[_Job, StepEstimate]) -> None:
        """Check newly planned ranges or windows before preparing the requests."""

        await self._context.guard._split(parent, children=children)

    def _upper_bound(
        self,
        *,
        messages: Sequence[ModelMessage],
        model_settings: ModelSettings | None,
        parameters: ModelRequestParameters,
    ) -> tuple[Decimal | None, int]:
        """Price the most a request can cost.

        That is its estimated input, with each image at the provider's per-image
        token figure, and the longest answer allowed (its ``max_tokens``).

        Parameters
        ----------
        messages
            The messages the request sends.
        model_settings
            The request's settings, merged with the model's own.
        parameters
            The request's tools and output schema.

        Returns
        -------
        tuple[Decimal | None, int]
            The upper cost when priced, and the input tokens for a revised forecast.
        """

        profile = self._choice.profile
        pdf = self._context.pdf
        pages = self._context.pdf_range
        if pages is not None:
            pdf = pages.pdf
        pdf_tokens = 0 if pdf is None else pdf.page_count * profile.pdf_tokens_per_page
        input_tokens = _input_tokens(
            image_tokens=profile.image_tokens,
            messages=messages,
            parameters=parameters,
            pdf_tokens=pdf_tokens,
        )
        # Price each case at the tier for the entire request. A cache rate can
        # exceed ordinary input, including when the user supplies the prices.
        highest = Decimal(0)
        for reads, writes in ((0, 0), (input_tokens, 0), (0, input_tokens)):
            amount = price_usage(
                cache_read_tokens=reads,
                cache_write_tokens=writes,
                input_tokens=input_tokens,
                model=self._choice.setting,
                output_tokens=(model_settings or {}).get("max_tokens", 0),
                overrides=self._config.advanced.models,
            )
            if amount is None:
                return None, input_tokens
            highest = max(highest, amount)
        return highest, input_tokens

    def for_agent(self, *, agent: str) -> "LedgerModel":
        """Wrap the same provider model for one agent's requests about the whole PDF.

        The new wrapper shares the provider model, its SDK client, the step's PDF
        and the run's ``max_cost`` guard, and counts its own requests. Each request's
        highest possible cost therefore still counts the PDF's tokens.

        Parameters
        ----------
        agent
            The step's agent that makes the requests, such as ``surveyor``.

        Returns
        -------
        LedgerModel
            The wrapper for that agent.
        """

        return LedgerModel(
            self.wrapped,
            choice=self._choice,
            config=self._config,
            context=replace(self._context, agent=agent),
        )

    def for_page(self, *, agent: str, page_index: int) -> "LedgerModel":
        """Wrap the same provider model for one page's requests by one agent.

        The new wrapper shares the provider model, its SDK client and the run's
        ``max_cost`` guard, and counts its own requests.

        Parameters
        ----------
        agent
            The step's agent that makes the requests, such as ``extractor``.
        page_index
            The page the requests are about (0-based).

        Returns
        -------
        LedgerModel
            The wrapper for that page and agent.
        """

        return LedgerModel(
            self.wrapped,
            choice=self._choice,
            config=self._config,
            context=replace(self._context, agent=agent, page_index=page_index),
        )

    def for_range(self, *, agent: str, pages: PdfRange) -> "LedgerModel":
        """Wrap the same provider model for one agent's requests about a page range.

        Each request through the new wrapper carries the range's own PDF instead of
        the step's PDF, so its highest possible cost counts only the range's pages.
        The wrapper shares the provider model, its SDK client and the run's
        ``max_cost`` guard, counts its own requests, and records them with the range
        as their target, such as ``pages 3 to 5 (indexes 2 to 4)``.

        Parameters
        ----------
        agent
            The step's agent that makes the requests, such as ``surveyor``.
        pages
            The pages the requests carry, cut from the step's PDF.

        Returns
        -------
        LedgerModel
            The wrapper for that agent and range.
        """

        return LedgerModel(
            self.wrapped,
            choice=self._choice,
            config=self._config,
            context=replace(
                self._context,
                agent=agent,
                page_index=None,
                pdf_range=pages,
                target=pages.label,
            ),
        )

    def for_target(
        self,
        *,
        agent: str,
        batch: tuple[int, int, str] | None = None,
        page_index: int | None,
        target: str,
    ) -> "LedgerModel":
        """Wrap the same provider model for one agent's requests about one target.

        A target is what the requests are about when their page does not say, such as
        the unit a chain of pages joins into or a batch of texts. The new wrapper
        shares the provider model, its SDK client, the step's PDF and the run's
        ``max_cost`` guard, and counts its own requests.

        Parameters
        ----------
        agent
            The step's agent that makes the requests, such as ``joiner``.
        batch
            Printed number, total and unique dispatch target for a wording request.
        page_index
            The page the requests are about (0-based), such as a chain's first page,
            or ``None`` when no single page applies, such as for a batch of texts.
        target
            What the requests are about, such as ``u-p0003-007`` or ``batch 2``.

        Returns
        -------
        LedgerModel
            The wrapper for that agent and target.

        Examples
        --------
        ::

            joiner = model.for_target(agent="joiner", page_index=3,
                                      target="u-p0003-007")
        """

        model = LedgerModel(
            self.wrapped,
            choice=self._choice,
            config=self._config,
            context=replace(
                self._context, agent=agent, page_index=page_index, target=target
            ),
        )
        model._batch = batch
        return model

    def prepare_messages(
        self,
        messages: list[ModelMessage],
        model_request_parameters: ModelRequestParameters | None = None,
    ) -> list[ModelMessage]:
        """Remember the feedback the adapter rendered for this attempt."""

        prepared = super().prepare_messages(
            messages=messages, model_request_parameters=model_request_parameters
        )
        self._retry_digest = _feedback(prepared)
        return prepared

    async def request(
        self,
        messages: list[ModelMessage],
        model_settings: ModelSettings | None,
        model_request_parameters: ModelRequestParameters,
    ) -> ModelResponse:
        """Check ``max_cost``, send the request, and record the response.

        Parameters
        ----------
        messages
            The messages to send.
        model_settings
            The request's settings.
        model_request_parameters
            The request's tools and output schema.

        Returns
        -------
        ModelResponse
            The provider's response.

        Raises
        ------
        BudgetExceededError
            If the request could take the folder over ``max_cost`` and the decision
            is no; nothing is sent.
        ProviderError
            If the provider fails or rejects the request after the SDK's retries.
        RuntimeError
            If the wrapper names no agent, so the request cannot be sent.
        SpendDeclinedError
            If the request falls outside the approved work for this run.
        """

        send = _Send(
            messages=messages,
            parameters=model_request_parameters,
            settings=model_settings,
            streamed=False,
        )
        async with self._dispatch(send) as attempt:
            try:
                response = await super().request(
                    messages, model_settings, model_request_parameters
                )
            except ModelAPIError as error:
                if _definitive_rejection(error):
                    await self._context.guard._journal._finish(attempt)
                raise self._provider_error(
                    error, messages, answer_started=False
                ) from None
            await self._record(response, attempt=attempt)
        return response

    @asynccontextmanager
    async def request_stream(
        self,
        messages: list[ModelMessage],
        model_settings: ModelSettings | None,
        model_request_parameters: ModelRequestParameters,
        run_context: RunContext[Any] | None = None,
    ) -> AsyncGenerator[StreamedResponse]:
        """Check ``max_cost``, stream the response, and record it when its stream ends.

        The response is recorded once, when its stream closes, as `request` records
        an unstreamed one. That includes a stream that the run or the provider stops
        while it is open, with the usage the stream gave until then, since the
        provider may charge for it. A request that fails before its stream opens is
        not recorded.

        Parameters
        ----------
        messages
            The messages to send.
        model_settings
            The request's settings.
        model_request_parameters
            The request's tools and output schema.
        run_context
            The agent run's context, passed on to the wrapped model.

        Yields
        ------
        StreamedResponse
            The response as it streams.

        Raises
        ------
        BudgetExceededError
            If the request could take the folder over ``max_cost`` and the decision
            is no; nothing is sent.
        ProviderError
            If the provider fails or rejects the request after the SDK's retries, or
            the stream fails part way, which is not retried.
        RuntimeError
            If the wrapper names no agent, so the request cannot be sent.
        SpendDeclinedError
            If the request falls outside the approved work for this run.
        """

        send = _Send(
            messages=messages,
            parameters=model_request_parameters,
            settings=model_settings,
            streamed=True,
        )
        async with self._dispatch(send) as attempt:
            stream: StreamedResponse | None = None
            completed = False
            try:
                async with super().request_stream(
                    messages, model_settings, model_request_parameters, run_context
                ) as stream:
                    if (
                        self._context.step == "projection"
                        and self._choice.provider == "openai"
                    ):
                        self._stream = stream
                    yield stream
                completed = True
            except ModelAPIError as error:
                if stream is None and _definitive_rejection(error):
                    await self._context.guard._journal._finish(attempt)
                raise self._provider_error(
                    error, messages, answer_started=stream is not None
                ) from None
            finally:
                # The provider can update cumulative usage while closing the stream.
                if stream is not None:
                    response = stream.get()
                    if completed or response.usage.has_values() or response.parts:
                        await self._record(response, attempt=attempt)
