"""Exceptions, the warning category, and the codes for warnings and exit status.

Every error pydelity raises deliberately is a `PydelityError`, so callers can catch
all of them with one ``except`` clause, or each kind separately. `WarningCode` names
each kind of `PydelityWarning` as ``run.json`` records it, and `ExitCode` gives the
``pydelity`` command's exit status.
"""

# Standard Library
from enum import IntEnum
from http.client import responses
from typing import Literal

# The kinds of user-facing warning, as ``run.json`` records them.
type WarningCode = Literal[
    "damaged_output",
    "incomplete_accounting",
    "max_cost_exceeded",
    "missing_page_files",
    "other_pdf_in_folder",
    "probe_unavailable",
    "unpriced_model",
    "upload_fallback",
]


class PydelityError(Exception):
    """Base class for every error pydelity raises deliberately."""

    # Only an error's producer knows which facts are safe to publish. An
    # exception from a caller or dependency can contain an entire request.
    _diagnostic = "The operation failed."


class AssemblyError(PydelityError):
    """Assembly could not get a usable answer, or could not account for every piece.

    The model refused, ran out of output tokens, or never gave an answer that matches
    the answer format. The message names the model's role and the chain, page break,
    outline or batch of texts the request was about. Or ``document.json`` would leave
    out, add or repeat a piece of a page file, and the message names those pieces. In
    either case no ``document.json`` is written.
    """


class BudgetExceededError(PydelityError):
    """A run would go over ``max_cost`` and the caller did not allow it."""


class ConfigError(PydelityError):
    """One or more settings are invalid, or a domain schema the user gave is unusable.

    A domain schema given with ``schema``, or a ``schema_proposed.json`` the user
    edited, is unusable when it cannot be read, is not valid JSON, or fails one of the
    checks a domain schema the user gave must pass. The message names the file and
    each problem.
    """


class ExitCode(IntEnum):
    """The ``pydelity`` command's exit status."""

    COMPLETED = 0
    """The run completed, with or without review issues."""

    FAILED = 1
    """The run failed: a provider error, a survey, page extraction, page-break
    verification, assembly, translation, domain schema or projection error, or an
    unexpected error."""

    INTERRUPTED = 130
    """The run was interrupted with Ctrl+C."""

    INVALID_INPUT = 2
    """A setting, the API key, the PDF or a domain schema the user gave is invalid."""

    STOPPED = 3
    """The run stopped at the user's answer, or because input is not a terminal and
    ``--yes`` was not given."""


class ExtractionError(PydelityError):
    """Page extraction could not get a usable answer for a page.

    The model refused, ran out of output tokens, or never gave an answer that matches
    the answer format. The message names the page and the model's role in it, the
    extraction model or the verifier.
    """


class MissingApiKeyError(PydelityError):
    """The API key for the selected model provider is missing or empty."""


class OutputError(PydelityError):
    """An output folder, or a file in it, cannot be read back."""


class PageBreakError(PydelityError):
    """Page-break verification could not get a usable verdict for a page break.

    The model refused, ran out of output tokens, or never gave a verdict that matches
    the answer format. The message names the break's two pages and the model's role
    in it, the judge or the verifier.
    """


class PdfError(PydelityError):
    """The PDF is empty, password-protected or cannot be opened."""


class ProjectionError(PydelityError):
    """Projection could not get a usable answer for a window of the document.

    The model refused, ran out of output tokens, or never gave an answer that matches
    the answer format. The message names the window and the model's role in it, the
    projector or the verifier.
    """


class ProviderError(PydelityError):
    """A model provider failed or rejected a request after its retries.

    Parameters
    ----------
    message
        The request outcome, with its safe location and retry count.
    context_window_exceeded
        Whether the provider rejected the request as longer than the model's context
        window.
    model
        The model ID the request was for.
    provider
        The provider, ``anthropic``, ``google`` or ``openai``.
    provider_message
        The provider's own error message, unchanged, or the exception's text when the
        provider sent none. Keep this field out of diagnostics.
    status_code
        The HTTP status code, or ``None`` for a connection error or timeout.
    temporary
        Whether the failure is of a kind the provider's SDK retries: a connection
        error, a timeout, or HTTP 408, 409, 429 or 5xx.
    upload_error
        The earlier upload error, when the request fell back to sending the PDF in
        the request itself; otherwise ``None``.
    """

    def __init__(  # noqa: PLR0913 - one argument per field the error carries
        self,
        message: str,
        *,
        context_window_exceeded: bool = False,
        model: str,
        provider: str,
        provider_message: str,
        status_code: int | None,
        temporary: bool,
        upload_error: str | None = None,
    ) -> None:
        """Set the error's message and fields."""

        super().__init__(message)
        self.context_window_exceeded = context_window_exceeded
        self.model = model
        self.provider = provider
        self.provider_message = provider_message
        self.status_code = status_code
        self.temporary = temporary
        self.upload_error = upload_error


class PydelityWarning(UserWarning):
    """A problem the user should know about that does not stop the run."""


class SchemaError(PydelityError):
    """The domain schema could not get a usable answer.

    The model refused, ran out of output tokens, or never gave an answer that matches
    the answer format. The message names the request and the model's role in it, the
    proposer, the mapper or the verifier.
    """


class SurveyError(PydelityError):
    """The survey step could not produce a usable answer."""


class TranslationError(PydelityError):
    """Translation could not get a usable answer for a batch of texts.

    The model refused, ran out of output tokens, or never gave an answer that matches
    the answer format. The message names the model's role and the batch.
    """


def display_message(error: PydelityError) -> str:
    """Give the message of an error that logs and run errors can show.

    Parameters
    ----------
    error
        The error.

    Returns
    -------
    str
        The message chosen with `for_display`, or a general one without it.
    """

    return error._diagnostic


def for_display[ErrorT: PydelityError](
    error: ErrorT, diagnostic: str | None = None
) -> ErrorT:
    """Choose the message for logs and run errors at the point of creation.

    Parameters
    ----------
    error
        The new error.
    diagnostic
        A separate summary when the exception includes private details.
        Omit it only for a message built entirely from safe facts.

    Returns
    -------
    ErrorT
        The same error with its diagnostic set.
    """

    error._diagnostic = str(error) if diagnostic is None else diagnostic
    return error


def http_status(code: int) -> str:
    """Describe an HTTP result from its code alone.

    Parameters
    ----------
    code
        The HTTP status from the provider.

    Returns
    -------
    str
        The status code with its standard reason phrase when one exists.
    """

    reason = responses.get(code)
    return f"HTTP {code} ({reason})" if reason else f"HTTP {code}"
