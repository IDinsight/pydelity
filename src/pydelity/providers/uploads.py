"""Uploading the PDF to the provider, reusing the upload, and the in-request fallback.

The PDF is uploaded once through the provider's Files API and kept there until the
provider's expiry (``advanced.uploads.expiry_hours``, or the provider's maximum).
``uploads.json`` in the output folder records each upload, and a later run reuses it
while at least an hour is left. Each step uploads to its own model's provider, so a
step whose model is on the survey's provider reuses the survey's upload. Uploads are
free, so they are not in ``cost.jsonl``.

Google keeps every upload for 48 hours, with no expiry setting, and processes a file
after its upload. pydelity waits until Google has done so, within the step's request
timeout.

When the upload fails, the PDF is sent inside each request instead, for the rest of the
step. That includes a file Google fails to process or does not finish processing in
time. Two upload errors stop the run instead, because the request would fail the same
way: an authentication failure, and a PDF rejected as too large (HTTP 413).
"""

# Standard Library
import asyncio
import io

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import cache
from importlib.metadata import version
from pathlib import Path
from typing import TYPE_CHECKING, cast

# Third Party Library
import anthropic
import httpx2
import openai

from google.genai import Client
from google.genai.errors import APIError as GoogleAPIError
from google.genai.types import FileState, UploadFileConfig
from loguru import logger
from pydantic_ai.messages import BinaryContent, UploadedFile
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.models.openai import OpenAIResponsesModel

# Package Library
from pydelity.config.schemas import Config
from pydelity.errors import ProviderError, _http_status
from pydelity.pipeline import current as publication
from pydelity.providers.profiles import ModelChoice, PdfTransport
from pydelity.providers.schemas import Upload, Uploads
from pydelity.schema_versions import UPLOADS_SCHEMA_VERSION
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, write_model_atomic
from pydelity.utils.fingerprints import fingerprint
from pydelity.utils.pdf import (
    PdfInfo,
    PdfRange,
    _pdf_evidence,
    _PdfEvidence,
)

if TYPE_CHECKING:
    # Third Party Library
    from openai.types import FilePurpose

    # Package Library
    from pydelity.providers.ledger_model import LedgerModel

# The lowest HTTP status code of a server error, which the SDKs retry.
_FIRST_SERVER_ERROR_CODE = 500

# The reason in a Google error's details for an invalid API key, which Google sends
# with HTTP 400.
_GOOGLE_INVALID_KEY_REASON = "API_KEY_INVALID"

# HTTP statuses Google answers a request with when it names an upload Google no longer
# has: 404, as Google's troubleshooting guide gives for a file the request refers to,
# and 403, with "You do not have permission to access the File <id> or it may not
# exist", which requests naming an expired upload get.
_GOOGLE_MISSING_FILE_STATUS_CODES = frozenset({403, 404})

# How long to wait, in seconds, before asking Google again whether it has processed an
# upload.
_GOOGLE_POLL_SECONDS = 1.0

# Upload errors from Google that stop the run instead of falling back: an API key
# without access (401 or 403) and a file too large (413). Google sends an invalid key
# as 400 with the reason `_GOOGLE_INVALID_KEY_REASON`, which stops the run too.
_GOOGLE_STOP_STATUS_CODES = frozenset({401, 403, 413})

# The PDF's media type, for uploads and for the in-request fallback.
_PDF_MEDIA_TYPE = "application/pdf"

# Upload errors that stop the run instead of falling back: an authentication failure,
# and a PDF the provider rejects as too large.
_STOP_STATUS_CODES = frozenset({401, 413})

# HTTP status codes below 500 that the SDKs treat as temporary and retry.
_TEMPORARY_STATUS_CODES = frozenset({408, 409, 429})

# What a failed upload raises: the SDKs' API errors, and for Google, the HTTP library's
# connection errors, which google-genai does not wrap, and a file Google did not finish
# processing.
type _UploadError = (
    anthropic.APIError
    | openai.APIError
    | GoogleAPIError
    | httpx2.TransportError
    | "_FileNotReadyError"
)

# A recorded upload is reused only while at least this much time is left before it
# expires.
REUSE_MIN_REMAINING = timedelta(hours=1)

# The uploads file's name in the output folder.
UPLOADS_FILE_NAME = "uploads.json"


class _FileNotReadyError(Exception):
    """Google failed to process an uploaded PDF, or did not finish in time."""


class _InlinePdf(BinaryContent):
    """Carry the opened PDF's own bytes, with the identity they were read with."""

    def __init__(self, *, data: bytes, pdf: PdfInfo) -> None:
        """Attach the bytes that were hashed when the PDF was opened or cut."""

        super().__init__(data=data, media_type=_PDF_MEDIA_TYPE)
        self._pdf = pdf


class _UploadedPdf(UploadedFile):
    """Keep the upload receipt local while the provider sees its file reference."""

    def __init__(self, upload: Upload) -> None:
        """Associate this handle with the provider's original record."""

        super().__init__(
            file_id=upload.file_id,
            media_type=_PDF_MEDIA_TYPE,
            provider_name=upload.provider,
        )
        self._record = upload

    def _expired(self) -> bool:
        """Return whether the provider's recorded lifetime has ended."""

        expires = self._record.expires_at
        return expires is not None and expires <= datetime.now(UTC)

    def _matches(self, *, evidence: _PdfEvidence, pdf: PdfInfo) -> bool:
        """Check the file reference and its lifetime again on every attempt."""

        return self.file_id == self._record.file_id and _valid_upload(
            evidence=evidence,
            now=datetime.now(UTC),
            pdf=pdf,
            provider=self.provider_name,
            record=self._record,
        )


def _client(
    model: "LedgerModel",
) -> anthropic.AsyncAnthropic | openai.AsyncOpenAI | Client:
    """Return the SDK client of a model that `build_model` built.

    Uploads go through the same client as the model's requests, so they get the same
    retry count and timeout.

    Parameters
    ----------
    model
        The model.

    Returns
    -------
    anthropic.AsyncAnthropic | openai.AsyncOpenAI | Client
        The client.

    Raises
    ------
    TypeError
        If the model was not built by `build_model`.
    """

    wrapped = model.wrapped
    if isinstance(wrapped, AnthropicModel) and isinstance(
        wrapped.client, anthropic.AsyncAnthropic
    ):
        return wrapped.client
    if isinstance(wrapped, GoogleModel):
        return wrapped.client
    if isinstance(wrapped, OpenAIResponsesModel):
        return wrapped.client
    raise TypeError(f"{type(wrapped).__name__} is not a model build_model makes")


def _describe_expiry(expires_at: datetime | None) -> str:
    """Write an upload's expiry for the log.

    Parameters
    ----------
    expires_at
        When the upload expires, or ``None``.

    Returns
    -------
    str
        Such as ``expires 2027-02-16 14:15 UTC`` or ``no expiry``.
    """

    if expires_at is None:
        return "no expiry"
    return f"expires {expires_at.astimezone(UTC):%Y-%m-%d %H:%M} UTC"


def _error_facts(error: _UploadError) -> tuple[str, int | None, bool]:
    """Read a failed upload's provider message, HTTP status and whether it is temporary.

    Parameters
    ----------
    error
        The error the upload raised, after the SDK's retries.

    Returns
    -------
    tuple[str, int | None, bool]
        The provider's message, the HTTP status or ``None`` when there was no
        response, and whether the failure is of a kind the SDKs retry: a connection
        error, a timeout, or HTTP 408, 409, 429 or 5xx.
    """

    if isinstance(error, _FileNotReadyError):
        return str(error), None, False
    if isinstance(error, httpx2.TransportError):
        return str(error) or type(error).__name__, None, True
    if isinstance(error, GoogleAPIError):
        message = error.message or str(error)
        return message, error.code, _is_temporary_status(error.code)

    provider_message = error.message
    body = error.body
    if isinstance(body, dict):
        detail = body.get("error", body)
        if isinstance(detail, dict) and isinstance(detail.get("message"), str):
            provider_message = detail["message"]
    status_code = getattr(error, "status_code", None)
    temporary = isinstance(
        error, anthropic.APIConnectionError | openai.APIConnectionError
    ) or (status_code is not None and _is_temporary_status(status_code))
    return provider_message, status_code, temporary


def _google_reason(error: GoogleAPIError) -> str | None:
    """Read the reason a Google error's details give, such as ``API_KEY_INVALID``.

    Parameters
    ----------
    error
        The error.

    Returns
    -------
    str | None
        The first reason in the error's details, or ``None`` when they give none.
    """

    details = error.details
    detail = details.get("error", details) if isinstance(details, dict) else None
    entries = detail.get("details") if isinstance(detail, dict) else None
    if not isinstance(entries, list):
        return None
    for entry in entries:
        if isinstance(entry, dict) and isinstance(entry.get("reason"), str):
            return entry["reason"]
    return None


def _is_temporary_status(status_code: int) -> bool:
    """Tell whether an HTTP status is one the SDKs treat as temporary.

    Parameters
    ----------
    status_code
        The HTTP status.

    Returns
    -------
    bool
        ``True`` for 408, 409, 429 and 5xx.
    """

    return (
        status_code in _TEMPORARY_STATUS_CODES
        or status_code >= _FIRST_SERVER_ERROR_CODE
    )


def _provider_error(
    error: _UploadError,
    *,
    choice: ModelChoice,
    config: Config,
    pdf: PdfInfo,
) -> ProviderError:
    """Turn a failed upload's error into a `ProviderError`.

    Parameters
    ----------
    error
        The error the upload raised, after the SDK's retries.
    choice
        The step's model.
    config
        The run's settings, for the retry count.
    pdf
        The PDF the upload carried.

    Returns
    -------
    ProviderError
        The error, naming the provider and model, the outcome, the PDF
        and, for a temporary failure, the retries made. A connection error from
        Google gets no such count, since Google's SDK does not retry every request
        of an upload.
    """

    provider_message, status_code, temporary = _error_facts(error)
    status = "" if status_code is None else f" with {_http_status(status_code)}"
    pages = f"{pdf.page_count} page" + ("" if pdf.page_count == 1 else "s")
    sentences = [
        f"{choice.setting}: The upload of {pdf.name} ({pages}, {pdf.bytes:,} bytes) "
        f"failed{status}.",
    ]
    if temporary and not isinstance(error, httpx2.TransportError):
        retries = config.advanced.provider_retries
        word = "retry" if retries == 1 else "retries"
        sentences.append(
            f"It still failed after {retries} {word} (advanced.provider_retries)."
        )
    return ProviderError(
        " ".join(sentences),
        model=choice.model_id,
        provider=choice.provider,
        provider_message=provider_message,
        status_code=status_code,
        temporary=temporary,
    )._for_display()


@cache
def _pydelity_version() -> str:
    """Return the installed pydelity's version.

    Returns
    -------
    str
        The version, read from the package metadata once.
    """

    return version("pydelity")


def _read_uploads(path: Path) -> tuple[list[Upload], str | None]:
    """Read ``uploads.json``, treating a damaged or incompatible file as empty.

    Parameters
    ----------
    path
        The uploads file. A missing file holds no uploads.

    Returns
    -------
    tuple[list[Upload], str | None]
        The recorded uploads, and why the file was ignored, if it was.
    """

    loaded = load_model(model_type=Uploads, path=path)
    if loaded.damage is not None:
        return [], loaded.damage
    if loaded.model is None:
        return [], None
    major = loaded.model.schema_version.split(".")[0]
    if major != UPLOADS_SCHEMA_VERSION.split(".")[0]:
        return [], f"{path.name} has an incompatible schema version"
    return loaded.model.uploads, None


def _record_upload(path: Path, upload: Upload) -> None:
    """Write an upload to ``uploads.json``, replacing the PDF's earlier record.

    Parameters
    ----------
    path
        The uploads file.
    upload
        The new upload.
    """

    records, _ = _read_uploads(path)
    kept = [
        record
        for record in records
        if (record.provider, record.pdf_sha256) != (upload.provider, upload.pdf_sha256)
    ]
    uploads = Uploads(
        pydelity_version=_pydelity_version(),
        schema_version=UPLOADS_SCHEMA_VERSION,
        uploads=[*kept, upload],
    )
    write_model_atomic(model=uploads, path=path)


def _reusable_upload(
    *, output_folder: Path, pdf: PdfInfo, provider: str
) -> Upload | None:
    """Check the upload's provider, source, file ID and remaining lifetime.

    Parameters
    ----------
    output_folder
        The selected output folder.
    pdf
        The original PDF.
    provider
        The provider receiving the request.

    Returns
    -------
    Upload | None
        A matching upload with at least an hour left, if available.
    """

    records, damage = _read_uploads(publication.root(output_folder) / UPLOADS_FILE_NAME)
    if damage is not None:
        warn(
            f"{damage}, uploading the PDF again",
            code="damaged_output",
            details={"file": UPLOADS_FILE_NAME},
        )
    now = datetime.now(UTC)
    evidence = _pdf_evidence(
        bounds=None, pdf_sha256=pdf.sha256, source_sha256=pdf.sha256, transport="upload"
    )
    for record in records:
        if (
            record.expires_at is not None
            and record.expires_at - now < REUSE_MIN_REMAINING
        ):
            continue
        if _valid_upload(
            evidence=evidence, now=now, pdf=pdf, provider=provider, record=record
        ):
            return record
    return None


def _stops_run(error: _UploadError) -> bool:
    """Tell whether a failed upload stops the run instead of falling back.

    Parameters
    ----------
    error
        The error the upload raised.

    Returns
    -------
    bool
        ``True`` for an invalid API key or a PDF rejected as too large, which a
        request carrying the PDF would fail with too.
    """

    if isinstance(error, GoogleAPIError):
        return (
            error.code in _GOOGLE_STOP_STATUS_CODES
            or _google_reason(error) == _GOOGLE_INVALID_KEY_REASON
        )
    return getattr(error, "status_code", None) in _STOP_STATUS_CODES


async def _upload(  # noqa: PLR0913 - the provider, the PDF and the timeout
    *,
    choice: ModelChoice,
    client: anthropic.AsyncAnthropic | openai.AsyncOpenAI | Client,
    data: bytes,
    config: Config,
    pdf: PdfInfo,
    request_timeout_seconds: float,
) -> tuple[str, datetime | None]:
    """Upload the PDF through the provider's Files API.

    Parameters
    ----------
    choice
        The step's model, whose provider decides the longest expiry and the file's
        purpose.
    client
        The provider's SDK client.
    data
        The PDF's bytes.
    config
        The run's settings, for the expiry.
    pdf
        The PDF.
    request_timeout_seconds
        The step's request timeout, which bounds the wait for Google to process the
        upload.

    Returns
    -------
    tuple[str, datetime | None]
        The provider's file ID (for Google, the file's URI), and when the file
        expires.

    Raises
    ------
    _FileNotReadyError
        If Google fails to process the upload, or does not finish in time.
    """

    if isinstance(client, Client):
        return await _upload_to_google(
            client=client, data=data, pdf=pdf, wait_seconds=request_timeout_seconds
        )
    profile = choice.profile
    hours = config.advanced.uploads.expiry_hours or profile.max_upload_expiry_hours
    seconds = hours * 3600
    file = (pdf.name, data, _PDF_MEDIA_TYPE)
    if isinstance(client, anthropic.AsyncAnthropic):
        metadata = await client.files.upload(expires_in_seconds=seconds, file=file)
        return metadata.id, metadata.expires_at

    created = await client.files.create(
        expires_after={"anchor": "created_at", "seconds": seconds},
        file=file,
        purpose=cast("FilePurpose", profile.upload_purpose),
    )
    if created.expires_at is None:
        return created.id, None
    return created.id, datetime.fromtimestamp(created.expires_at, UTC)


async def _upload_or_fall_back(  # noqa: PLR0913 - the step's model, the PDF and the timeout
    *,
    choice: ModelChoice,
    config: Config,
    data: bytes,
    model: "LedgerModel",
    output_folder: Path,
    pdf: PdfInfo | PdfRange,
    request_timeout_seconds: float,
) -> "PdfAttachment":
    """Upload the PDF and record it, or fall back to sending it in each request.

    Parameters
    ----------
    choice
        The step's model, whose provider gets the upload.
    config
        The run's settings.
    data
        The verified bytes for this attachment.
    model
        The step's model, whose SDK client uploads the PDF.
    output_folder
        The output folder, which holds ``uploads.json``.
    pdf
        The PDF.
    request_timeout_seconds
        The step's request timeout, which bounds the wait for Google to process the
        upload.

    Returns
    -------
    PdfAttachment
        The uploaded file, or the PDF itself when the upload failed.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large.
    """

    is_range = isinstance(pdf, PdfRange)
    evidence = _pdf_evidence(
        bounds=(pdf.first, pdf.last) if is_range else None,
        pdf_sha256=pdf.pdf.sha256 if is_range else pdf.sha256,
        source_sha256=pdf.source.sha256 if is_range else pdf.sha256,
        transport="upload",
    )
    if is_range:
        pdf = pdf.pdf
    else:
        await asyncio.to_thread(
            publication._plan_write, publication.root(output_folder) / UPLOADS_FILE_NAME
        )
    await model._check_upload()
    try:
        file_id, expires_at = await _upload(
            choice=choice,
            client=_client(model),
            config=config,
            data=data,
            pdf=pdf,
            request_timeout_seconds=request_timeout_seconds,
        )
    except (
        anthropic.APIError,
        openai.APIError,
        GoogleAPIError,
        httpx2.TransportError,
        _FileNotReadyError,
    ) as error:
        failure = _provider_error(error, choice=choice, config=config, pdf=pdf)
        if _stops_run(error):
            raise failure from None
        warn(
            f"Uploading {pdf.name} to {choice.provider} failed, so the PDF is sent "
            f"inside each request instead. {failure._diagnostic}",
            code="upload_fallback",
            details={"provider": choice.provider, "upload_error": failure._diagnostic},
        )
        return PdfAttachment(
            content=_InlinePdf(data=data, pdf=pdf),
            transport="request",
            upload_error=failure._diagnostic,
        )

    uploaded_at = datetime.now(UTC)
    upload = Upload(
        bytes=pdf.bytes,
        expires_at=expires_at,
        file_id=file_id,
        pdf_name=pdf.name,
        pdf_sha256=pdf.sha256,
        provider=choice.provider,
        snapshot_sha256=_upload_sha256(
            evidence=evidence,
            expires_at=expires_at,
            file_id=file_id,
            provider=choice.provider,
            uploaded_at=uploaded_at,
        ),
        uploaded_at=uploaded_at,
    )
    # A range is scoped to its survey and verifier. Only originals are shared.
    if not is_range:
        _record_upload(
            path=publication.root(output_folder) / UPLOADS_FILE_NAME, upload=upload
        )
    logger.info(
        "Uploaded {name} to {provider}, {expiry}",
        expiry=_describe_expiry(expires_at),
        name=pdf.name,
        provider=choice.provider,
    )
    return PdfAttachment.uploaded(upload)


def _upload_sha256(
    *,
    evidence: _PdfEvidence,
    expires_at: datetime | None,
    file_id: str,
    provider: str,
    uploaded_at: datetime,
) -> str:
    """Bind the remote file reference to the verified attachment.

    Parameters
    ----------
    evidence
        The uploaded PDF's origin, selection and actual content.
    expires_at
        The provider's expiry, if any.
    file_id
        The ID returned by the upload.
    provider
        The provider that accepted them.
    uploaded_at
        When the upload finished.

    Returns
    -------
    str
        The proof stored with the reference for later requests.
    """

    return fingerprint(
        {
            "expires_at": expires_at.isoformat() if expires_at is not None else None,
            "file_id": file_id,
            "provider": provider,
            "snapshot_sha256": evidence.compatibility,
            "uploaded_at": uploaded_at.isoformat(),
        }
    )


async def _upload_to_google(
    *, client: Client, data: bytes, pdf: PdfInfo, wait_seconds: float
) -> tuple[str, datetime | None]:
    """Upload the PDF through Google's Files API and wait until Google processes it.

    Parameters
    ----------
    client
        Google's SDK client.
    data
        The PDF's bytes.
    pdf
        The PDF, whose name the upload carries.
    wait_seconds
        How long to wait for Google to process the upload.

    Returns
    -------
    tuple[str, datetime | None]
        The file's URI, which requests name it by, and when Google deletes it.

    Raises
    ------
    _FileNotReadyError
        If Google fails to process the upload, or does not finish within
        ``wait_seconds``.
    """

    file = await client.aio.files.upload(
        config=UploadFileConfig(display_name=pdf.name, mime_type=_PDF_MEDIA_TYPE),
        file=io.BytesIO(data),
    )
    try:
        async with asyncio.timeout(wait_seconds):
            while file.state == FileState.PROCESSING:
                await asyncio.sleep(_GOOGLE_POLL_SECONDS)
                file = await client.aio.files.get(name=str(file.name))
    except TimeoutError as error:
        raise _FileNotReadyError(
            f"Google was still processing the upload after {wait_seconds:g} seconds"
        ) from error
    if file.state != FileState.ACTIVE or file.uri is None:
        reason = file.error.message if file.error and file.error.message else None
        state = file.state.value if file.state else "no state"
        raise _FileNotReadyError(
            f"Google could not process the upload ({state})"
            + (f": {reason}" if reason else "")
        )
    return file.uri, file.expiration_time


def _valid_upload(
    *,
    evidence: _PdfEvidence,
    now: datetime,
    pdf: PdfInfo,
    provider: str,
    record: Upload,
) -> bool:
    """Verify the handle separately from the identity of an answer it supplied."""

    return (
        record.provider == provider
        and record.pdf_sha256 == pdf.sha256
        and record.bytes == pdf.bytes
        and bool(record.file_id.strip())
        and record.uploaded_at <= now
        and (record.expires_at is None or now < record.expires_at)
        and record.snapshot_sha256
        == _upload_sha256(
            evidence=evidence,
            expires_at=record.expires_at,
            file_id=record.file_id,
            provider=provider,
            uploaded_at=record.uploaded_at,
        )
    )


@dataclass(frozen=True)
class PdfAttachment:
    """How the PDF goes into a step's requests.

    Attributes
    ----------
    content
        The uploaded file, or the PDF's bytes when it is sent inside each request.
    transport
        ``upload`` or ``request``.
    upload_error
        Why the upload failed, when the PDF is sent inside each request.
    """

    content: UploadedFile | BinaryContent
    transport: PdfTransport
    upload_error: str | None

    def _expired(self) -> bool:
        """Check the lifetime when a pending review shares a survey upload."""

        return isinstance(self.content, _UploadedPdf) and self.content._expired()

    @classmethod
    def uploaded(cls, upload: Upload) -> "PdfAttachment":
        """Refer to a PDF the provider already has.

        Parameters
        ----------
        upload
            The upload's record.

        Returns
        -------
        PdfAttachment
            The attachment, referring to the uploaded file.
        """

        return cls(content=_UploadedPdf(upload), transport="upload", upload_error=None)


async def attach_pdf(  # noqa: PLR0913 - the step's model, the PDF and the timeout
    *,
    choice: ModelChoice,
    config: Config,
    model: "LedgerModel",
    output_folder: Path,
    pdf: PdfInfo | PdfRange,
    request_timeout_seconds: float,
) -> PdfAttachment:
    """Reuse the PDF's upload, upload it, or fall back to sending it in each request.

    A recorded upload of the same PDF on the step's provider is reused while at
    least `REUSE_MIN_REMAINING` is left before it expires, so a step whose model is
    on the survey's provider reuses the survey's upload. A damaged ``uploads.json``
    is treated as empty, with a warning.

    Parameters
    ----------
    choice
        The step's model, whose provider gets the upload.
    config
        The run's settings.
    model
        The step's model, whose SDK client uploads the PDF.
    output_folder
        The output folder, which holds ``uploads.json``.
    pdf
        The PDF.
    request_timeout_seconds
        The step's request timeout, which bounds the wait for Google to process a
        new upload.

    Returns
    -------
    PdfAttachment
        What to put in the step's requests.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large.
    """

    data = await asyncio.to_thread(publication._attachment_bytes, pdf)
    if isinstance(pdf, PdfInfo):
        record = _reusable_upload(
            output_folder=output_folder, pdf=pdf, provider=choice.provider
        )
        if record is not None:
            logger.info(
                "Reusing upload of {name} on {provider}, {expiry}",
                expiry=_describe_expiry(record.expires_at),
                name=pdf.name,
                provider=choice.provider,
            )
            return PdfAttachment.uploaded(record)
    return await _upload_or_fall_back(
        choice=choice,
        config=config,
        data=data,
        model=model,
        output_folder=output_folder,
        pdf=pdf,
        request_timeout_seconds=request_timeout_seconds,
    )


def is_missing_file(error: ProviderError, attachment: PdfAttachment) -> bool:
    """Tell whether a request failed because the provider no longer has the upload.

    Anthropic and OpenAI answer such a request with HTTP 404 and a message that names
    the file ID; a model that does not exist also gets 404, but without the file ID.
    Google answers with HTTP 403 or 404 and a message that names the last part of the
    file's URI; an API key without access also gets 403, but without it.

    Parameters
    ----------
    error
        The request's error.
    attachment
        How the request carried the PDF.

    Returns
    -------
    bool
        Whether the request referred to an uploaded file the provider does not have.
    """

    content = attachment.content
    if not isinstance(content, UploadedFile):
        return False
    if error.provider == "google":
        return (
            error.status_code in _GOOGLE_MISSING_FILE_STATUS_CODES
            and content.file_id.rsplit("/", 1)[-1] in error.provider_message
        )
    return (
        error.status_code == 404  # noqa: PLR2004 - HTTP Not Found
        and content.file_id in error.provider_message
    )


async def replace_missing_upload(  # noqa: PLR0913 - the step's model, the PDF and the timeout
    *,
    attachment: PdfAttachment,
    choice: ModelChoice,
    config: Config,
    model: "LedgerModel",
    output_folder: Path,
    pdf: PdfInfo | PdfRange,
    request_timeout_seconds: float,
) -> PdfAttachment:
    """Upload the PDF again after the provider answered that it no longer has it.

    This is done once per step run. If the new upload fails, the PDF is sent inside
    each request instead, as for a first upload.

    Parameters
    ----------
    attachment
        The attachment whose file the provider no longer has.
    choice
        The step's model, whose provider gets the upload.
    config
        The run's settings.
    model
        The step's model, whose SDK client uploads the PDF.
    output_folder
        The output folder, which holds ``uploads.json``.
    pdf
        The PDF.
    request_timeout_seconds
        The step's request timeout, which bounds the wait for Google to process the
        new upload.

    Returns
    -------
    PdfAttachment
        The new upload, or the PDF itself when the upload failed.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large.
    """

    data = await asyncio.to_thread(publication._attachment_bytes, pdf)
    logger.info(
        "{provider} no longer has the upload. Uploading {name} again.",
        name=pdf.pdf.name if isinstance(pdf, PdfRange) else pdf.name,
        provider=choice.provider,
    )
    return await _upload_or_fall_back(
        choice=choice,
        config=config,
        data=data,
        model=model,
        output_folder=output_folder,
        pdf=pdf,
        request_timeout_seconds=request_timeout_seconds,
    )


def with_upload_error(error: ProviderError, upload_error: str) -> ProviderError:
    """Add the earlier upload error to a request error after the fallback.

    Parameters
    ----------
    error
        The error of the request that carried the PDF inside it.
    upload_error
        Why the upload failed before the fallback.

    Returns
    -------
    ProviderError
        A copy of ``error`` with the upload failure recorded separately.
    """

    return ProviderError(
        f"{error._diagnostic} The upload had failed before.",
        context_window_exceeded=error.context_window_exceeded,
        model=error.model,
        provider=error.provider,
        provider_message=error.provider_message,
        status_code=error.status_code,
        temporary=error.temporary,
        upload_error=upload_error,
    )._for_display()
