"""A stand-in for the Anthropic, Gemini and OpenAI APIs, on the loopback interface.

The provider SDKs read ``ANTHROPIC_BASE_URL``, ``GOOGLE_GEMINI_BASE_URL`` and
``OPENAI_BASE_URL``. With them pointed at this server, pydelity sends its uploads and
model requests here instead of to a provider, so a run needs no real API key and costs
nothing. The server answers:

- Anthropic: ``POST /v1/messages`` (Messages API) and ``POST /v1/files`` (Files API);
- Google: ``POST /<version>/models/<model>:generateContent`` and
  ``:streamGenerateContent``, ``POST /upload/<version>/files`` (a resumable upload:
  one request starts it, the next sends the file's bytes) and
  ``GET /<version>/files/<id>`` (Gemini API, any version such as ``v1beta``);
- OpenAI: ``POST /v1/responses`` (Responses API) and ``POST /v1/files`` (Files API).

A model request gets the next survey answer the caller gave, as the reply's text, with
the caller's usage figures. A request whose text holds the survey answer to review gets
the next survey verdict the caller gave. A page extraction request, whose text names
its page with ``Page index N (``, gets that page's answer for the extraction model or,
when its text holds the extraction to review, for the verifier. A page-break request,
whose text names its break with ``Page break between page indexes N and``, gets that
break's next answer, since the judge's and the verifier's requests are the same. A
page's or break's answers do not depend on how its requests interleave with other
pages' and breaks'.

Assembly's and translation's requests are told apart by their first line. A chain
request (``Chain <unit id> across page indexes``) gets that chain's next answer, a
decision request (``Break to decide between page indexes N and``) that break's next
decision, and the outline request (``Outline of the document's headings.``) the next
outline answer. A plain-version request (``Plain versions, batch``) and a translation
request (``Translation into <tag>, batch``) list their texts as JSON lines with IDs.
Unless the caller gives answers for them, the reply gives each text ID the plain
version the caller set for its text, or null (no change), and the translation the
caller set for its text, or the text after ``[<tag>] ``, each with no styles.

The domain schema's requests are told apart by their first line too. A proposal
request (``Domain schema proposal.``) gets the caller's next proposal answer and a
mapping request (``Domain schema mapping.``) the next mapping answer. With none given,
the reply is made from the evidence pack the request carries: a proposal whose schema
holds only the place for text that fits no record type, with every section, and the
text before the first heading when the pack has some, mapped to it, or a mapping that
leaves them all out. Neither gives a unit or box a place of its own.

A projection request's text starts ``Projection window <window id>.``. It gets the
caller's next answer for that window or, with none given, an answer whose value is null,
which fills nothing. A request of assembly, translation, the domain schema or projection
whose text holds "The answer to review:" is that step's verifier, and gets the caller's
next verdict on the agent whose answer it reviews, or a verdict that passes the answer.

The answer `REFUSAL` makes the reply a refusal with no text, and `OUTPUT_LIMIT` a reply
cut off at the output token limit. A model request that the caller's ``too_long`` test
says is too long, from its agent and the PDF pages and images it carries, gets the
provider's HTTP 400 for a request longer than the model's context window, and uses up
no answer. An upload succeeds and gets a new file ID; a Gemini upload is logged once,
when its bytes are in, and its file is ``ACTIVE`` from then on. A model request that
names a file the server does not hold gets HTTP 404 naming its ID, or Google's HTTP 403
naming the file's ID, which is how the providers answer once an upload has expired.
Gemini's requests for a file's state are answered from the files the server holds and
are not logged. Faults the caller adds make requests fail; an upload fault stops the
request that starts a Gemini upload. Temporary faults (408, 409, 429 and 5xx) carry a
``retry-after-ms`` header of one millisecond, which the Anthropic and OpenAI SDKs
honor, so their retries do not wait. The Google SDK ignores it and waits its own
back-off. Every request is logged without its headers, apart from the read timeout the
SDK states in one, so no key is ever recorded.

A model request with ``"stream": true``, or a Gemini request to
``:streamGenerateContent``, gets the same reply as server-sent events: Anthropic's
Messages stream (``message_start`` to ``message_stop``), Gemini's stream of partial
responses, the last with the finish reason, or OpenAI's Responses stream
(``response.created`` to ``response.completed`` or ``response.incomplete``), with the
reply's text in several pieces and its usage in the events that carry usage. A stream
the caller asks to drop stops part way and the connection closes, as a dropped
connection does.

The bodies follow the response and stream event types of the installed ``anthropic``,
``google-genai`` and ``openai`` SDKs (``Message``, ``FileMetadata``,
``GenerateContentResponse``, ``Response`` and ``FileObject``) and their error formats.
The module uses the standard library only, so a script can start the server with any
Python, before pydelity is installed.

Examples
--------
In Python::

    with MockProviders(answers=[answer]) as mock:
        os.environ.update(mock.environment())
        pydelity.run(pdf, model="openai:gpt-6.2-astra", yes=True)
        statuses = [request.status for request in mock.requests]

From the command line, at the repository root, with an answer file such as
``tests/fixtures/survey_answers/irs_form_1040a_1965_scan.json``, for page
extraction a page answers file such as
``tests/fixtures/extraction_answers/irs_form_1040a_1965_scan.json``, for
page-break verification a break answers file such as
``tests/fixtures/break_answers/irs_form_1040a_1965_scan.json`` and, for assembly, an
assembly answers file such as
``tests/fixtures/assembly_answers/irs_form_1040a_1965_scan.json``::

    python -m tests.fixtures.mock_providers --answer <answer JSON file> \
        --page-answers <page answers JSON file> \
        --break-answers <break answers JSON file> \
        --assembly-answers <assembly answers JSON file>
"""

# Standard Library
import argparse
import json
import re
import sys
import threading
import time
import uuid

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from email import policy
from email.parser import BytesParser
from http.client import responses
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import TracebackType
from typing import Literal, Self, cast
from urllib.parse import parse_qs, urlsplit

# Text that only assembly's, translation's, the domain schema's and projection's
# verifier requests hold: the heading of the answer they review.
_ANSWER_VERIFIER_TEXT = "The answer to review:"

# Anthropic's error type for each HTTP status that has its own type in the SDK. Other
# statuses get ``invalid_request_error`` below 500 and ``api_error`` from 500.
_ANTHROPIC_ERROR_TYPES = {
    401: "authentication_error",
    402: "billing_error",
    403: "permission_error",
    404: "not_found_error",
    429: "rate_limit_error",
    504: "timeout_error",
    529: "overloaded_error",
}

# The line before the boxes a domain schema request lists, after its outline sections.
_BOXES_HEADING = "\nThe document's boxes, one per line:\n"

# The line that starts the text of each page-break request, naming the page before
# its break.
_BREAK_LINE = re.compile(r"Page break between page indexes (\d+) and ")

# The line that starts the text of each chain request, naming the chain's unit.
_CHAIN_LINE = re.compile(r"Chain (u-\S+) across page indexes \d+ to \d+\.")

# The messages each provider gives a request longer than the model's context window.
# PydanticAI reads Anthropic's message and OpenAI's error code to tell them apart.
_CONTEXT_WINDOW_MESSAGES: dict[str, str] = {
    "anthropic": "prompt is too long: 1000001 tokens > 1000000 maximum",
    "google": (
        "The input token count (1000001) exceeds the maximum number of tokens allowed "
        "(1000000)."
    ),
    "openai": (
        "Your input exceeds the context window of this model. Please adjust your input "
        "and try again."
    ),
}

# The line that starts the text of each decision request, naming the page before its
# break.
_DECISION_LINE = re.compile(r"Break to decide between page indexes (\d+) and ")

# The domain schema the reply to a proposal request holds when the caller gave no
# proposal answers: only the place for text that fits no record type.
_DEFAULT_DOMAIN_SCHEMA: dict[str, object] = {
    "additionalProperties": False,
    "properties": {
        "other_text": {
            "items": {
                "additionalProperties": False,
                "properties": {
                    "kind": {"type": "string"},
                    "text": {"type": "string", "x-verbatim": True},
                },
                "required": ["text", "kind"],
                "type": "object",
            },
            "type": "array",
            "x-key": ["text"],
        }
    },
    "required": ["other_text"],
    "type": "object",
}

# The schema node the reply to a proposal request maps every section, and the text
# before the first heading, to when the caller gave no proposal answers.
_DEFAULT_SECTION_PATH = "/properties/other_text"

# The reason the reply to a mapping request gives for leaving each section, and the text
# before the first heading, out when the caller gave no mapping answers.
_DEFAULT_SECTION_REASON = "Left out by the mock provider."

# The lowest HTTP status code of a server error, which the SDKs retry.
_FIRST_SERVER_ERROR_CODE = 500

# The line before the page furniture a domain schema request lists, after its units.
_FURNITURE_HEADING = "\nPage furniture outside the reading flow, one per line:\n"

# Google's error status for each HTTP status the server may send; others get UNKNOWN.
_GOOGLE_ERROR_STATUSES = {
    400: "INVALID_ARGUMENT",
    401: "UNAUTHENTICATED",
    403: "PERMISSION_DENIED",
    404: "NOT_FOUND",
    409: "ABORTED",
    429: "RESOURCE_EXHAUSTED",
    500: "INTERNAL",
    501: "UNIMPLEMENTED",
    503: "UNAVAILABLE",
    504: "DEADLINE_EXCEEDED",
}

# How long Google keeps an uploaded file, in hours.
_GOOGLE_FILE_HOURS = 48

# The path of a request for a Gemini file's state, after the server's address: the API
# version, then the file's name, ``files/<id>``.
_GOOGLE_FILE_PATH = re.compile(r"/google/v1[a-z0-9]*/(files/[^/]+)")

# What comes before a Gemini file's name, ``files/<id>``, in its URI. Model requests
# name an uploaded file by this URI.
_GOOGLE_FILE_URI = "https://generativelanguage.googleapis.com/v1beta/"

# Google's message for a file it does not hold, as it answers once an upload expires,
# with the file's ID in place of ``{}``.
_GOOGLE_MISSING_FILE = (
    "You do not have permission to access the File {} or it may not exist."
)

# The path of a Gemini model request, after the server's address: the API version, the
# model, then ``generateContent``, or ``streamGenerateContent`` for a streamed reply.
_GOOGLE_MODEL_PATH = re.compile(
    r"/google/v1[a-z0-9]*/models/([^/:]+):(generateContent|streamGenerateContent)"
)

# The path of a Gemini upload, after the server's address. The request that starts an
# upload has no query string; the request that sends the file's bytes names the upload
# with ``upload_id``.
_GOOGLE_UPLOAD_PATH = re.compile(r"/google/upload/v1[a-z0-9]*/files")

# The interface the server listens on.
_HOST = "127.0.0.1"

# The line that starts the text of each domain schema mapping request.
_MAPPING_LINE = "Domain schema mapping."

# The most characters of a reply's text that one streamed event carries.
_MAX_PIECE_CHARACTERS = 64

# The line before the outline sections a domain schema request lists, one JSON line
# each, or ``none``.
_OUTLINE_HEADING = "The document's outline, one section per line:\n"

# The line that starts the text of the outline request.
_OUTLINE_LINE = "Outline of the document's headings."

# The line that starts the text of each page extraction request, naming its page.
_PAGE_LINE = re.compile(r"Page index (\d+) \(")

# The verdict an assembly or translation verifier request gets when the caller gave
# none: the answer passes.
_PASSED: dict[str, object] = {"corrected": None, "passed": True, "problems": []}

# A page object in a PDF file, which the server counts to tell how many pages an
# uploaded PDF has. The PDFs the tests upload keep their page objects uncompressed.
_PDF_PAGE = re.compile(rb"/Type\s*/Page(?![A-Za-z])")

# The line that starts the text of each plain-version request, naming its batch.
_PLAIN_LINE = re.compile(r"Plain versions, batch (\d+) of \d+\.")

# How often the server checks whether it was asked to stop, so stopping takes at most
# this long.
_POLL_INTERVAL_SECONDS = 0.05

# The line that starts the text of each projection request, naming its window. It is
# matched at the start of each text the request holds, so a document that prints such a
# line does not route another step's request here.
_PROJECTION_LINE = re.compile(r"Projection window (\S+)\.\n")

# The answer a projection request gets when the caller gave none for its window: nothing
# in the window fills the schema.
_PROJECTION_NONE: dict[str, object] = {"value": None}

# The line that starts the text of each domain schema proposal request.
_PROPOSAL_LINE = "Domain schema proposal."

# Text that only the survey verifier's requests hold: the heading of the survey answer
# it reviews.
_SURVEY_VERIFIER_TEXT = "The survey answer to review:"

# HTTP status codes below 500 that the SDKs treat as temporary and retry.
_TEMPORARY_STATUS_CODES = frozenset({408, 409, 429})

# The streamed events that carry a piece of a reply's text.
_TEXT_EVENTS = frozenset({"content_block_delta", "response.output_text.delta"})

# The line before the units a domain schema request lists, after its boxes.
_UNITS_HEADING = "\nThe document's units in reading order, one per line:\n"

# The line before the texts of a plain-version or translation request, one JSON line
# each.
_TEXTS_HEADING = "The texts, one per line:\n"

# The line that starts the text of each translation request, naming the language and
# the batch.
_TRANSLATION_LINE = re.compile(r"Translation into ([^,\s]+), batch (\d+) of \d+\.")

# Text that only page extraction's verifier requests hold: the heading of the
# extraction it reviews.
_VERIFIER_TEXT = "The extraction to review:"

# The input tokens each model reply reports, unless the caller gives another figure.
DEFAULT_INPUT_TOKENS = 3_000

# The output tokens each model reply reports, unless the caller gives another figure.
DEFAULT_OUTPUT_TOKENS = 600

# A plain version or translation that makes the reply leave its text's ID out, as a
# model that misses a text would.
MISSING = "<mock provider: missing>"

# An answer that makes the reply stop with no text because the model used all its
# output tokens: Anthropic's ``max_tokens`` stop reason, or an OpenAI response left
# incomplete at ``max_output_tokens``.
OUTPUT_LIMIT = "<mock provider: output limit>"

# The value `MockProviders.environment` gives both API keys. pydelity refuses to start
# a run without a key, and the server never looks at it.
PLACEHOLDER_KEY = "mock-provider-placeholder"

# An answer that makes the reply a refusal with no text: Anthropic's ``refusal`` stop
# reason, or an OpenAI response left incomplete by its content filter.
REFUSAL = "<mock provider: refusal>"

# One server-sent event of a streamed reply: its event name, empty for a stream that
# names no events, and its JSON data.
type _Event = tuple[str, dict[str, object]]

# Which agent a model request comes from: ``surveyor`` or ``verifier`` for the survey,
# ``extractor`` or ``verifier`` for page extraction, ``arbiter``, ``joiner``,
# ``outliner``, ``simplifier`` or ``verifier`` for assembly, ``translator``,
# ``simplifier`` or ``verifier`` for translation, ``proposer``, ``mapper`` or
# ``verifier`` for the domain schema, and ``projector`` or ``verifier`` for projection.
# Page-break verification's judge and verifier send the same request, so its requests
# have no agent here.
type Agent = Literal[
    "arbiter",
    "extractor",
    "joiner",
    "mapper",
    "outliner",
    "projector",
    "proposer",
    "simplifier",
    "surveyor",
    "translator",
    "verifier",
]

# An answer to a model request: JSON data, sent as JSON, or text, sent as it is.
type Answer = Mapping[str, object] | str

# Which provider's API a request is for.
type Provider = Literal["anthropic", "google", "openai"]

# What a request does: ask the model, or upload a file.
type Route = Literal["model", "upload"]

# The provider and route of each path the server answers, after the base URL.
_ROUTES: dict[str, tuple[Provider, Route]] = {
    "/anthropic/v1/files": ("anthropic", "upload"),
    "/anthropic/v1/messages": ("anthropic", "model"),
    "/openai/v1/files": ("openai", "upload"),
    "/openai/v1/responses": ("openai", "model"),
}


@dataclass
class _Fault:
    """A failure the server gives requests on one route."""

    message: str | None
    """The error message, or ``None`` for one made from the status."""

    remaining: int | None
    """How many more requests get the failure, or ``None`` for every request."""

    route: Route
    """The route whose requests fail."""

    status: int
    """The HTTP status of the failure."""


class _Handler(BaseHTTPRequestHandler):
    """Answers one HTTP connection's requests from the `MockProviders` state."""

    protocol_version = "HTTP/1.1"

    def _send_events(self, reply: "_Reply") -> None:
        """Send a streamed reply as server-sent events, one chunk each.

        A reply that drops part way sends its first ``drop_after`` events, then the
        connection closes without the chunk that ends the reply.

        Parameters
        ----------
        reply
            The reply, with its events.
        """

        self.send_response(reply.status)
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        for count, (name, data) in enumerate(reply.events or ()):
            if count == reply.drop_after:
                self.wfile.flush()
                self.close_connection = True
                return
            line = f"event: {name}\n" if name else ""
            event = f"{line}data: {json.dumps(data)}\n\n".encode()
            self.wfile.write(f"{len(event):x}\r\n".encode() + event + b"\r\n")
            self.wfile.flush()
        self.wfile.write(b"0\r\n\r\n")

    def _send_json(self, reply: "_Reply") -> None:
        """Send a reply with its JSON body.

        Parameters
        ----------
        reply
            The reply.
        """

        data = json.dumps(reply.payload).encode()
        self.send_response(reply.status)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Type", "application/json")
        for name, value in reply.headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        """Answer a GET request, which only asks for a Gemini file's state."""

        mock = cast("_Server", self.server).mock
        self._send_json(mock._google_file_reply(self.path))

    def do_POST(self) -> None:
        """Read a POST request, get the stand-in's reply and send it."""

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        mock = cast("_Server", self.server).mock
        reply = mock._answer(
            body=body,
            content_type=self.headers.get("Content-Type", ""),
            path=self.path,
            read_timeout=self.headers.get("x-stainless-read-timeout"),
        )
        if reply.events is None:
            self._send_json(reply)
        else:
            self._send_events(reply)

    def log_message(self, format: str, *args: object) -> None:
        """Print the request line to stderr only when the stand-in is verbose.

        Parameters
        ----------
        format
            The message's format string.
        *args
            The values to put into it.
        """

        if cast("_Server", self.server).mock.verbose:
            super().log_message(format, *args)


@dataclass(frozen=True)
class _Reply:
    """What the server sends back for one request."""

    payload: dict[str, object]
    """The JSON body."""

    status: int
    """The HTTP status."""

    drop_after: int | None = None
    """For a streamed reply that stops part way, how many events are sent before the
    connection closes; otherwise ``None``."""

    events: tuple[_Event, ...] | None = None
    """For a streamed reply, the events to send in place of the JSON body; otherwise
    ``None``."""

    headers: dict[str, str] = field(default_factory=dict)
    """Headers besides ``Content-Type`` and ``Content-Length``."""


class _Server(ThreadingHTTPServer):
    """The HTTP server, which holds the `MockProviders` its handler answers for."""

    daemon_threads = True

    def __init__(self, *, mock: "MockProviders", port: int) -> None:
        """Bind the server to the loopback interface.

        Parameters
        ----------
        mock
            The stand-in whose state the handler uses.
        port
            The port, or 0 for any free port.
        """

        super().__init__(RequestHandlerClass=_Handler, server_address=(_HOST, port))
        self.mock = mock

    def handle_error(self, request: object, client_address: object) -> None:
        """Ignore a client that went away mid-request; report any other error.

        A test that cancels a run closes its connection while the server still waits
        to answer, so writing the reply then fails. That is expected, not a failure.

        Parameters
        ----------
        request
            The request's socket.
        client_address
            The client's address.
        """

        if isinstance(sys.exc_info()[1], ConnectionError):
            return
        super().handle_error(request, client_address)  # ty: ignore[invalid-argument-type]


@dataclass(frozen=True)
class _Target:
    """Which step's request a model request is, and which agent and page it is for."""

    agent: Agent | None
    """The agent the request came from, or ``None`` for a page-break request."""

    break_index: int | None
    """For a page-break request, the page before its break; otherwise ``None``."""

    page_index: int | None
    """For a page extraction request, the page it is about; otherwise ``None``."""

    reviews: Agent | None
    """For an assembly, translation, domain schema or projection verifier request, the
    agent whose answer it reviews; otherwise ``None``."""

    target: str | None
    """For an assembly, translation, domain schema or projection request, what it is
    about: the chain's unit ID, ``break <i>`` for the decision on the break after page
    index i, ``outline``, ``batch <n>`` for a plain-version or translation batch,
    ``proposal``, ``mapping``, or the window ID; otherwise ``None``."""


def _answer_list(given: Answer | Sequence[Answer]) -> list[str]:
    """Write one answer, or a list of answers, as the texts replies carry.

    Parameters
    ----------
    given
        An answer, or a sequence of answers.

    Returns
    -------
    list[str]
        Each answer's text, in order.
    """

    if isinstance(given, str | Mapping):
        return [_answer_text(given)]
    return [_answer_text(item) for item in given]


def _answer_text(answer: Answer) -> str:
    """Write an answer as the text a reply carries.

    Parameters
    ----------
    answer
        JSON data or text.

    Returns
    -------
    str
        The data as JSON, or the text as it is.
    """

    return answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False)


def _anthropic_events(message: Mapping[str, object]) -> list[_Event]:
    """Write a ``Message`` body as the events of Anthropic's Messages stream.

    The first event carries the message with no content and the input usage, as the
    API's ``message_start`` does, and ``message_delta`` carries the stop reason and
    the output tokens.

    Parameters
    ----------
    message
        The ``Message`` body an unstreamed reply would carry.

    Returns
    -------
    list[_Event]
        The events, in order.
    """

    usage = cast("dict[str, object]", message["usage"])
    blocks = cast("list[dict[str, object]]", message["content"])
    opening = dict(message) | {
        "content": [],
        "stop_reason": None,
        "stop_sequence": None,
        "usage": usage | {"output_tokens": 1},
    }
    events: list[_Event] = [
        ("message_start", {"message": opening, "type": "message_start"})
    ]
    for index, block in enumerate(blocks):
        events.append(
            (
                "content_block_start",
                {
                    "content_block": {"citations": None, "text": "", "type": "text"},
                    "index": index,
                    "type": "content_block_start",
                },
            )
        )
        if index == 0:
            events.append(("ping", {"type": "ping"}))
        events.extend(
            (
                "content_block_delta",
                {
                    "delta": {"text": piece, "type": "text_delta"},
                    "index": index,
                    "type": "content_block_delta",
                },
            )
            for piece in _pieces(str(block["text"]))
        )
        events.append(
            ("content_block_stop", {"index": index, "type": "content_block_stop"})
        )
    events.append(
        (
            "message_delta",
            {
                "delta": {
                    "stop_reason": message["stop_reason"],
                    "stop_sequence": None,
                },
                "type": "message_delta",
                "usage": {"output_tokens": usage["output_tokens"]},
            },
        )
    )
    events.append(("message_stop", {"type": "message_stop"}))
    return events


def _anthropic_file(*, fields: dict[str, str], upload: dict[str, object]) -> _Reply:
    """Make the reply to an Anthropic upload: a ``FileMetadata`` body.

    Parameters
    ----------
    fields
        The upload's form fields; ``expires_in_seconds`` sets the expiry.
    upload
        The uploaded file's name, media type and size.

    Returns
    -------
    _Reply
        The reply, with a new file ID.
    """

    now = datetime.now(UTC)
    seconds = fields.get("expires_in_seconds")
    expires_at = (
        (now + timedelta(seconds=int(seconds))).isoformat() if seconds else None
    )
    payload: dict[str, object] = {
        "created_at": now.isoformat(),
        "downloadable": False,
        "expires_at": expires_at,
        "filename": upload["filename"],
        "id": _new_id("file_"),
        "mime_type": upload["content_type"],
        "size_bytes": upload["bytes"],
        "type": "file",
    }
    return _Reply(payload=payload, status=200)


def _anthropic_message(*, answer: str, model: str, usage: tuple[int, int]) -> _Reply:
    """Make the reply to an Anthropic model request: a ``Message`` body.

    Parameters
    ----------
    answer
        The reply's text, or `REFUSAL` or `OUTPUT_LIMIT` for a reply that stops with
        no text.
    model
        The model the request named.
    usage
        The input and output tokens to report.

    Returns
    -------
    _Reply
        The reply.
    """

    input_tokens, output_tokens = usage
    stop_reason = {REFUSAL: "refusal", OUTPUT_LIMIT: "max_tokens"}.get(answer)
    content = (
        [] if stop_reason else [{"citations": None, "text": answer, "type": "text"}]
    )
    payload: dict[str, object] = {
        "content": content,
        "id": _new_id("msg_"),
        "model": model,
        "role": "assistant",
        "stop_reason": stop_reason or "end_turn",
        "stop_sequence": None,
        "type": "message",
        "usage": {
            "cache_creation_input_tokens": 0,
            "cache_read_input_tokens": 0,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "server_tool_use": None,
            "service_tier": "standard",
        },
    }
    return _Reply(payload=payload, status=200)


def _assembly_target(text: str) -> tuple[Agent, str] | None:
    """Tell which assembly or translation agent a model request is for, from its text.

    Parameters
    ----------
    text
        The request's JSON body, as text.

    Returns
    -------
    tuple[Agent, str] | None
        The agent whose request it is, or whose answer a verifier request reviews, and
        what the request is about. ``None`` for a request of an earlier step.
    """

    match = _CHAIN_LINE.search(text)
    if match is not None:
        return "joiner", match[1]
    match = _DECISION_LINE.search(text)
    if match is not None:
        return "arbiter", f"break {match[1]}"
    if _OUTLINE_LINE in text:
        return "outliner", "outline"
    match = _PLAIN_LINE.search(text)
    if match is not None:
        return "simplifier", f"batch {match[1]}"
    match = _TRANSLATION_LINE.search(text)
    if match is not None:
        return "translator", f"batch {match[2]}"
    return None


def _error(
    *, code: str | None = None, message: str, provider: Provider, status: int
) -> _Reply:
    """Make an error reply in the provider's error format.

    Parameters
    ----------
    code
        OpenAI's error code, such as ``context_length_exceeded``, or ``None``. The
        other providers' formats have no such code.
    message
        The error message.
    provider
        The provider whose format to use.
    status
        The HTTP status.

    Returns
    -------
    _Reply
        The reply, with a ``retry-after-ms`` header when the SDKs retry the status.
    """

    server_error = status >= _FIRST_SERVER_ERROR_CODE
    payload: dict[str, object]
    if provider == "anthropic":
        default_type = "api_error" if server_error else "invalid_request_error"
        error_type = _ANTHROPIC_ERROR_TYPES.get(status, default_type)
        payload = {
            "error": {"message": message, "type": error_type},
            "type": "error",
        }
    elif provider == "google":
        payload = {
            "error": {
                "code": status,
                "message": message,
                "status": _GOOGLE_ERROR_STATUSES.get(status, "UNKNOWN"),
            }
        }
    else:
        error_type = "server_error" if server_error else "invalid_request_error"
        payload = {
            "error": {
                "code": code,
                "message": message,
                "param": None,
                "type": error_type,
            }
        }

    temporary = server_error or status in _TEMPORARY_STATUS_CODES
    headers = {"retry-after-ms": "1"} if temporary else {}
    return _Reply(headers=headers, payload=payload, status=status)


def _file_ids(value: object) -> list[str]:
    """Find every file a request body names, at any depth.

    Anthropic and OpenAI name a file by its ``file_id``, Gemini by its ``file_uri``
    (``fileUri`` in the API's own spelling).

    Parameters
    ----------
    value
        The parsed JSON body, or any part of it.

    Returns
    -------
    list[str]
        The file IDs and URIs, in the order they appear.

    Examples
    --------
    ``_file_ids({"input": [{"content": [{"file_id": "file-1"}]}]})`` returns
    ``["file-1"]``.
    """

    if isinstance(value, dict):
        found = [
            value[key]
            for key in ("fileUri", "file_id", "file_uri")
            if isinstance(value.get(key), str)
        ]
        return found + [
            file_id for item in value.values() for file_id in _file_ids(item)
        ]
    if isinstance(value, list):
        return [file_id for item in value for file_id in _file_ids(item)]
    return []


def _google_call(path: str) -> tuple[str, bool] | None:
    """Read a Gemini model request's model and reply form from its path.

    Parameters
    ----------
    path
        The request's path, with any query string.

    Returns
    -------
    tuple[str, bool] | None
        The model, and whether the reply is streamed, or ``None`` for a path that is
        no Gemini model request.

    Examples
    --------
    ``_google_call("/google/v1beta/models/gemini-4-neon:streamGenerateContent?alt=sse")``
    returns ``("gemini-4-neon", True)``.
    """

    match = _GOOGLE_MODEL_PATH.fullmatch(urlsplit(path).path)
    if match is None:
        return None
    return match[1], match[2] == "streamGenerateContent"


def _google_events(response: Mapping[str, object]) -> list[_Event]:
    """Write a ``GenerateContentResponse`` body as the chunks of Gemini's stream.

    Each chunk is a response of its own that carries the next piece of the text and
    the usage. Only the last carries the finish reason. A response with no text is
    one chunk. Gemini's stream names no events.

    Parameters
    ----------
    response
        The ``GenerateContentResponse`` body an unstreamed reply would carry.

    Returns
    -------
    list[_Event]
        The events, in order, each with an empty name.
    """

    candidate = cast("list[dict[str, object]]", response["candidates"])[0]
    content = cast("dict[str, object] | None", candidate.get("content"))
    parts = [] if content is None else cast("list[dict[str, object]]", content["parts"])
    pieces = _pieces("".join(str(part["text"]) for part in parts))
    if not pieces:
        return [("", dict(response))]
    unfinished = {
        key: value for key, value in candidate.items() if key != "finishReason"
    }
    events: list[_Event] = []
    for number, piece in enumerate(pieces, start=1):
        chunk = unfinished | {"content": {"parts": [{"text": piece}], "role": "model"}}
        if number == len(pieces):
            chunk["finishReason"] = candidate["finishReason"]
        events.append(("", dict(response) | {"candidates": [chunk]}))
    return events


def _google_file(*, display_name: str, mime_type: str, size: int) -> dict[str, object]:
    """Make a Gemini ``File`` body for a finished upload, with a new ID.

    Parameters
    ----------
    display_name
        The name the upload gave the file.
    mime_type
        The file's media type.
    size
        The file's size in bytes.

    Returns
    -------
    dict[str, object]
        The file, ``ACTIVE`` and ready for model requests until it expires.
    """

    now = datetime.now(UTC)
    name = f"files/{_new_id('')}"
    return {
        "createTime": now.isoformat(),
        "displayName": display_name,
        "expirationTime": (now + timedelta(hours=_GOOGLE_FILE_HOURS)).isoformat(),
        "mimeType": mime_type,
        "name": name,
        "sizeBytes": str(size),
        "source": "UPLOADED",
        "state": "ACTIVE",
        "updateTime": now.isoformat(),
        "uri": f"{_GOOGLE_FILE_URI}{name}",
    }


def _google_response(*, answer: str, model: str, usage: tuple[int, int]) -> _Reply:
    """Make the reply to a Gemini model request: a ``GenerateContentResponse`` body.

    Parameters
    ----------
    answer
        The reply's text, or `REFUSAL` or `OUTPUT_LIMIT` for a reply that stops with
        no text, for safety or at the output token limit.
    model
        The model the request's path named.
    usage
        The input and output tokens to report.

    Returns
    -------
    _Reply
        The reply.
    """

    input_tokens, output_tokens = usage
    finish_reason = {REFUSAL: "SAFETY", OUTPUT_LIMIT: "MAX_TOKENS"}.get(answer)
    candidate: dict[str, object] = {"finishReason": finish_reason or "STOP", "index": 0}
    if finish_reason is None:
        candidate["content"] = {"parts": [{"text": answer}], "role": "model"}
    payload: dict[str, object] = {
        "candidates": [candidate],
        "modelVersion": model,
        "responseId": _new_id("resp_"),
        "usageMetadata": {
            "candidatesTokenCount": output_tokens,
            "promptTokenCount": input_tokens,
            "totalTokenCount": input_tokens + output_tokens,
        },
    }
    return _Reply(payload=payload, status=200)


def _new_id(prefix: str) -> str:
    """Make a new ID in the providers' style, such as ``file_`` and 24 characters.

    Parameters
    ----------
    prefix
        The ID's prefix.

    Returns
    -------
    str
        The ID.
    """

    return f"{prefix}mock{uuid.uuid4().hex[:20]}"


def _next_answer[Key](
    *, answers: Mapping[Key, list[str]], key: Key, sent: Counter[Key]
) -> str | None:
    """Take the next answer for a page and agent, or a break. Call with the lock held.

    Parameters
    ----------
    answers
        The answers, by page index and agent, or by break index.
    key
        The page index and the agent, or the break index.
    sent
        How many answers each key has had, which this adds one to.

    Returns
    -------
    str | None
        The answer, the last one repeating, or ``None`` when there is none.
    """

    given = answers.get(key)
    if not given:
        return None
    count = sent[key]
    sent[key] += 1
    return given[min(count, len(given) - 1)]


def _openai_events(response: Mapping[str, object]) -> list[_Event]:
    """Write a Responses API ``Response`` body as the events of its stream.

    The first events carry the response in progress, with no output and no usage, as
    the API's ``response.created`` and ``response.in_progress`` do. The last carries
    the whole response, usage included: ``response.completed``, or
    ``response.incomplete`` for a response left incomplete.

    Parameters
    ----------
    response
        The ``Response`` body an unstreamed reply would carry.

    Returns
    -------
    list[_Event]
        The events, in order, each with its ``sequence_number``.
    """

    started = dict(response) | {
        "incomplete_details": None,
        "output": [],
        "status": "in_progress",
        "usage": None,
    }
    events: list[_Event] = [
        ("response.created", {"response": started, "type": "response.created"}),
        ("response.in_progress", {"response": started, "type": "response.in_progress"}),
    ]
    items = cast("list[dict[str, object]]", response["output"])
    for output_index, item in enumerate(items):
        events.append(
            (
                "response.output_item.added",
                {
                    "item": item | {"content": [], "status": "in_progress"},
                    "output_index": output_index,
                    "type": "response.output_item.added",
                },
            )
        )
        parts = cast("list[dict[str, object]]", item["content"])
        for content_index, part in enumerate(parts):
            place = {
                "content_index": content_index,
                "item_id": item["id"],
                "output_index": output_index,
            }
            events.append(
                (
                    "response.content_part.added",
                    place
                    | {
                        "part": part | {"text": ""},
                        "type": "response.content_part.added",
                    },
                )
            )
            events.extend(
                (
                    "response.output_text.delta",
                    place
                    | {
                        "delta": piece,
                        "logprobs": [],
                        "type": "response.output_text.delta",
                    },
                )
                for piece in _pieces(str(part["text"]))
            )
            events.append(
                (
                    "response.output_text.done",
                    place
                    | {
                        "logprobs": [],
                        "text": part["text"],
                        "type": "response.output_text.done",
                    },
                )
            )
            events.append(
                (
                    "response.content_part.done",
                    place | {"part": part, "type": "response.content_part.done"},
                )
            )
        events.append(
            (
                "response.output_item.done",
                {
                    "item": item,
                    "output_index": output_index,
                    "type": "response.output_item.done",
                },
            )
        )
    last = (
        "response.incomplete"
        if response["status"] == "incomplete"
        else "response.completed"
    )
    events.append((last, {"response": dict(response), "type": last}))
    return [
        (name, data | {"sequence_number": number})
        for number, (name, data) in enumerate(events)
    ]


def _openai_file(*, fields: dict[str, str], upload: dict[str, object]) -> _Reply:
    """Make the reply to an OpenAI upload: a ``FileObject`` body.

    Parameters
    ----------
    fields
        The upload's form fields; ``purpose`` and ``expires_after[seconds]`` are used.
    upload
        The uploaded file's name and size.

    Returns
    -------
    _Reply
        The reply, with a new file ID.
    """

    now = int(time.time())
    seconds = fields.get("expires_after[seconds]")
    payload: dict[str, object] = {
        "bytes": upload["bytes"],
        "created_at": now,
        "expires_at": now + int(seconds) if seconds else None,
        "filename": upload["filename"],
        "id": _new_id("file-"),
        "object": "file",
        "purpose": fields.get("purpose", "user_data"),
        "status": "processed",
    }
    return _Reply(payload=payload, status=200)


def _openai_response(*, answer: str, model: str, usage: tuple[int, int]) -> _Reply:
    """Make the reply to an OpenAI model request: a Responses API ``Response`` body.

    Parameters
    ----------
    answer
        The reply's text, or `REFUSAL` or `OUTPUT_LIMIT` for a response left
        incomplete with no text.
    model
        The model the request named.
    usage
        The input and output tokens to report.

    Returns
    -------
    _Reply
        The reply.
    """

    input_tokens, output_tokens = usage
    incomplete = {REFUSAL: "content_filter", OUTPUT_LIMIT: "max_output_tokens"}.get(
        answer
    )
    message = {
        "content": [{"annotations": [], "text": answer, "type": "output_text"}],
        "id": _new_id("msg_"),
        "role": "assistant",
        "status": "completed",
        "type": "message",
    }
    payload: dict[str, object] = {
        "created_at": time.time(),
        "error": None,
        "id": _new_id("resp_"),
        "incomplete_details": None if incomplete is None else {"reason": incomplete},
        "model": model,
        "object": "response",
        "output": [] if incomplete else [message],
        "parallel_tool_calls": True,
        "status": "incomplete" if incomplete else "completed",
        "tool_choice": "auto",
        "tools": [],
        "usage": {
            "input_tokens": input_tokens,
            "input_tokens_details": {"cache_write_tokens": 0, "cached_tokens": 0},
            "output_tokens": output_tokens,
            "output_tokens_details": {"reasoning_tokens": 0},
            "total_tokens": input_tokens + output_tokens,
        },
    }
    return _Reply(payload=payload, status=200)


def _pack_entries(body: Mapping[str, object]) -> tuple[list[str], bool]:
    """Read what the evidence pack of a domain schema request gives entries for.

    Parameters
    ----------
    body
        The model request's JSON body.

    Returns
    -------
    tuple[list[str], bool]
        Each outline section's unit ID once, in the order the pack lists them, and
        whether the reading flow has text before the first heading: a unit with no
        ``section`` that is no section's heading. An empty list and ``False`` when
        the request carries no pack.
    """

    for value in _strings(body):
        if _OUTLINE_HEADING not in value:
            continue
        pack = value.split(_OUTLINE_HEADING, 1)[1]
        outline = pack.split(_BOXES_HEADING, 1)[0]
        flow = pack.split(_UNITS_HEADING, 1)[1].split(_FURNITURE_HEADING, 1)[0]
        sections = list(
            dict.fromkeys(
                str(json.loads(line)["section"])
                for line in outline.splitlines()
                if line.startswith("{")
            )
        )
        units = [json.loads(line) for line in flow.splitlines() if line.startswith("{")]
        before = any(
            "section" not in unit and unit["unit"] not in sections for unit in units
        )
        return sections, before
    return [], False


def _parse_json(body: bytes) -> dict[str, object]:
    """Read a JSON request body.

    Parameters
    ----------
    body
        The body's bytes.

    Returns
    -------
    dict[str, object]
        The body, or an empty dict when it is not a JSON object.
    """

    try:
        parsed = json.loads(body or b"{}")
    except ValueError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _parse_upload(*, body: bytes, content_type: str) -> dict[str, object]:
    """Read a multipart upload into its form fields and a summary of the file.

    Parameters
    ----------
    body
        The body's bytes.
    content_type
        The request's ``Content-Type``, which names the multipart boundary.

    Returns
    -------
    dict[str, object]
        ``fields`` (the text fields), and the file's ``filename``, ``content_type``,
        size in ``bytes`` and number of ``pages`` (0 for a file that is no PDF). The
        file's contents are not kept.
    """

    header = f"Content-Type: {content_type}\r\n\r\n".encode()
    message = BytesParser(policy=policy.HTTP).parsebytes(header + body)
    fields: dict[str, str] = {}
    summary: dict[str, object] = {
        "bytes": 0,
        "content_type": None,
        "filename": None,
        "pages": 0,
    }
    for part in message.iter_parts():
        payload = part.get_payload(decode=True)
        data = payload if isinstance(payload, bytes) else b""
        filename = part.get_filename()
        if filename is None:
            name = part.get_param("name", header="content-disposition")
            fields[str(name)] = data.decode()
        else:
            summary = {
                "bytes": len(data),
                "content_type": part.get_content_type(),
                "filename": filename,
                "pages": len(_PDF_PAGE.findall(data)),
            }
    return {"fields": fields, **summary}


def _pieces(text: str) -> list[str]:
    """Cut a reply's text into the pieces its streamed events carry.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    list[str]
        Pieces of at most `_MAX_PIECE_CHARACTERS` characters, in order, or no pieces
        for empty text.
    """

    size = _MAX_PIECE_CHARACTERS
    return [text[start : start + size] for start in range(0, len(text), size)]


def _projection_target(body: Mapping[str, object]) -> tuple[Agent, str] | None:
    """Tell whether a model request is projection's, and for which window.

    Parameters
    ----------
    body
        The model request's JSON body.

    Returns
    -------
    tuple[Agent, str] | None
        ``projector`` and the window ID for a request that fills or reviews a window,
        or ``None`` for another step's request.
    """

    for value in _strings(body):
        match = _PROJECTION_LINE.match(value)
        if match is not None:
            return "projector", match[1]
    return None


def _request_size(
    *, body: Mapping[str, object], file_pages: Mapping[str, int], target: _Target
) -> "RequestSize":
    """Measure what a model request carries.

    Parameters
    ----------
    body
        The model request's JSON body.
    file_pages
        The page count of each uploaded file the provider holds, by file ID.
    target
        The request's agent and what it is about.

    Returns
    -------
    RequestSize
        The request's agent, the agent it reviews, the PDF pages of the files it
        names and the images it holds.
    """

    def images(value: object) -> int:
        """Count the image parts of a body or any part of it."""

        if isinstance(value, dict):
            inline = value.get("inlineData")
            media_type = (
                str(inline.get("mime_type", inline.get("mimeType", "")))
                if isinstance(inline, dict)
                else ""
            )
            own = (
                1
                if value.get("type") in {"image", "input_image"}
                or media_type.startswith("image/")
                else 0
            )
            return own + sum(images(item) for item in value.values())
        if isinstance(value, list):
            return sum(images(item) for item in value)
        return 0

    return RequestSize(
        agent=target.agent,
        images=images(body),
        pdf_pages=sum(file_pages.get(file_id, 0) for file_id in _file_ids(body)),
        reviews=target.reviews,
    )


def _request_target(body: Mapping[str, object]) -> _Target:
    """Tell which step, agent and page a model request is for.

    Parameters
    ----------
    body
        The model request's JSON body.

    Returns
    -------
    _Target
        The break's earlier page for a page-break request, the agent and the page for
        a page extraction request, and the agent alone for one of the survey's
        requests.
    """

    # Projection's and the domain schema's lines are looked for first, since their
    # requests carry the document's printed text, which another step's line could
    # appear in. Projection's line is matched only at the start of a text.
    text = json.dumps(body, ensure_ascii=False)
    found = _projection_target(body) or _schema_target(text) or _assembly_target(text)
    if found is not None:
        worker, about = found
        reviewing = _ANSWER_VERIFIER_TEXT in text
        return _Target(
            agent="verifier" if reviewing else worker,
            break_index=None,
            page_index=None,
            reviews=worker if reviewing else None,
            target=about,
        )
    match = _BREAK_LINE.search(text)
    if match is not None:
        return _Target(
            agent=None,
            break_index=int(match[1]),
            page_index=None,
            reviews=None,
            target=None,
        )
    match = _PAGE_LINE.search(text)
    if match is not None:
        agent: Agent = "verifier" if _VERIFIER_TEXT in text else "extractor"
        return _Target(
            agent=agent,
            break_index=None,
            page_index=int(match[1]),
            reviews=None,
            target=None,
        )
    agent = "verifier" if _SURVEY_VERIFIER_TEXT in text else "surveyor"
    return _Target(
        agent=agent, break_index=None, page_index=None, reviews=None, target=None
    )


def _route(path: str) -> tuple[Provider, Route] | None:
    """Tell which provider and route a request's path is for.

    Parameters
    ----------
    path
        The request's path, with any query string.

    Returns
    -------
    tuple[Provider, Route] | None
        The provider and route, or ``None`` for a path the server does not answer.
    """

    if _google_call(path) is not None:
        return "google", "model"
    if _GOOGLE_UPLOAD_PATH.fullmatch(urlsplit(path).path):
        return "google", "upload"
    return _ROUTES.get(urlsplit(path).path)


def _schema_target(text: str) -> tuple[Agent, str] | None:
    """Tell which domain schema agent a model request is for, from its text.

    Parameters
    ----------
    text
        The request's JSON body, as text.

    Returns
    -------
    tuple[Agent, str] | None
        ``proposer`` and ``proposal``, or ``mapper`` and ``mapping``, for a request
        that is or reviews a proposal or a mapping. ``None`` for another step's
        request.
    """

    if _PROPOSAL_LINE in text:
        return "proposer", "proposal"
    if _MAPPING_LINE in text:
        return "mapper", "mapping"
    return None


def _sent_texts(body: Mapping[str, object]) -> list[dict[str, object]]:
    """Read the texts a plain-version or translation request lists.

    Parameters
    ----------
    body
        The model request's JSON body.

    Returns
    -------
    list[dict[str, object]]
        Each text's ``id``, ``language`` and ``text``, in the order the request lists
        them, or an empty list when the request lists none.
    """

    for value in _strings(body):
        if _TEXTS_HEADING in value:
            lines = value.split(_TEXTS_HEADING, 1)[1].splitlines()
            return [json.loads(line) for line in lines if line.strip()]
    return []


def _streamed(*, drop: bool, provider: Provider, reply: _Reply) -> _Reply:
    """Turn a model request's reply into the same reply as a stream.

    Parameters
    ----------
    drop
        Whether the stream stops part way: after its first piece of text, or after
        its first event when it has no text. A Gemini stream's first event carries
        its first piece of text.
    provider
        The provider whose stream format to use.
    reply
        The reply an unstreamed request would get, with status 200.

    Returns
    -------
    _Reply
        The reply, with its events.
    """

    write = {
        "anthropic": _anthropic_events,
        "google": _google_events,
        "openai": _openai_events,
    }[provider]
    events = write(reply.payload)
    first_text = next(
        (count for count, (name, _) in enumerate(events) if name in _TEXT_EVENTS), 0
    )
    return _Reply(
        drop_after=first_text + 1 if drop else None,
        events=tuple(events),
        payload=reply.payload,
        status=reply.status,
    )


def _strings(value: object) -> list[str]:
    """Find every string in a request body, at any depth.

    Parameters
    ----------
    value
        The parsed JSON body, or any part of it.

    Returns
    -------
    list[str]
        The strings, in the order they appear.
    """

    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for item in value.values() for text in _strings(item)]
    if isinstance(value, list):
        return [text for item in value for text in _strings(item)]
    return []


def _upload_request(
    *, body: dict[str, object], path: str, provider: Provider, status: int
) -> "RecordedRequest":
    """Make the log entry for an upload.

    Parameters
    ----------
    body
        The upload's fields and file summary.
    path
        The request's path, with any query string.
    provider
        The provider the upload is for.
    status
        The HTTP status the server replied with.

    Returns
    -------
    RecordedRequest
        The entry, with no agent or target.
    """

    return RecordedRequest(
        agent=None,
        body=body,
        break_index=None,
        page_index=None,
        path=path,
        provider=provider,
        read_timeout=None,
        reviews=None,
        route="upload",
        status=status,
        target=None,
    )


@dataclass(frozen=True)
class RecordedRequest:
    """One request the server received, without its headers."""

    agent: Agent | None
    """For a model request of any step but page-break verification, the agent it came
    from; otherwise ``None``."""

    body: dict[str, object]
    """The JSON body of a model request. For an upload, its ``fields`` (for Gemini, the
    ``display_name`` and ``mime_type`` it gave) and the file's ``filename``,
    ``content_type`` and size in ``bytes``."""

    break_index: int | None
    """For a page-break request, the page before its break; otherwise ``None``."""

    page_index: int | None
    """For a page extraction request, the page it is about; otherwise ``None``."""

    path: str
    """The request's path, after the host."""

    provider: Provider | None
    """The provider the path belongs to, or ``None`` for a path the server does not
    answer."""

    read_timeout: float | None
    """The read timeout in seconds that the SDK gave the request, from its
    ``x-stainless-read-timeout`` header, or ``None`` without that header."""

    reviews: Agent | None
    """For an assembly, translation, domain schema or projection verifier request, the
    agent whose answer it reviews; otherwise ``None``."""

    route: Route | None
    """What the request did, or ``None`` for a path the server does not answer."""

    status: int
    """The HTTP status the server replied with."""

    target: str | None
    """For an assembly, translation, domain schema or projection request, what it is
    about: the chain's unit ID, ``break <i>`` for the decision on the break after page
    index i, ``outline``, ``batch <n>`` for a plain-version or translation batch,
    ``proposal``, ``mapping``, or the window ID; otherwise ``None``."""

    @property
    def file_ids(self) -> list[str]:
        """The file IDs a model request names, in order."""

        return _file_ids(self.body) if self.route == "model" else []

    @property
    def streamed(self) -> bool:
        """Whether a model request asked for its reply as a stream."""

        if self.route != "model":
            return False
        google = _google_call(self.path)
        return self.body.get("stream") is True if google is None else google[1]

    @property
    def texts(self) -> list[str]:
        """Every string a model request's body holds, at any depth, in order."""

        return _strings(self.body) if self.route == "model" else []


@dataclass(frozen=True)
class RequestSize:
    """What one model request carries, for the caller's ``too_long`` test."""

    agent: Agent | None
    """The agent the request came from, as `RecordedRequest.agent` gives it."""

    images: int
    """How many images the request holds, such as a chain request's page images."""

    pdf_pages: int
    """How many pages the uploaded PDFs it names have together; 0 for a request that
    carries no PDF."""

    reviews: Agent | None
    """The agent whose answer a verifier request reviews, as `RecordedRequest.reviews`
    gives it."""


class MockProviders:
    """A stand-in for the providers' APIs, run on a loopback port in a thread.

    Parameters
    ----------
    answers
        The survey answers, as dicts (sent as JSON) or as text (sent as it is). Each
        model request that names no page or break gets the next one; once they run
        out, the last one repeats.
    answer_verdicts
        The verdicts of assembly's, translation's, the domain schema's and
        projection's verifiers, by the agent whose answer they review (``arbiter``,
        ``joiner``, ``mapper``, ``outliner``, ``projector``, ``proposer``,
        ``simplifier`` or ``translator``): one verdict, or a list whose next item each
        verifier request for that agent gets, the last one repeating. A verifier
        request with none here gets a verdict that passes the answer.
    chain_answers
        Assembly's chain answers, by the chain's unit ID, such as ``u-p0000-018``: one
        answer, or a list whose next item each request for that chain gets, the last
        one repeating. A chain request without an answer here gets HTTP 400.
    decision_answers
        Assembly's decisions, by the index of the page before the decided break: one
        answer, or a list whose next item each request for that break gets, the last
        one repeating. A decision request without an answer here gets HTTP 400.
    outline_answers
        Assembly's outline answers. Each outline request gets the next one; once they
        run out, the last one repeats. An outline request with none here gets HTTP
        400.
    plain_answers
        Answers for plain-version requests, of assembly and translation alike. Each
        gets the next one, the last one repeating. With none here, the reply gives
        each text ID its text's plain version from ``plain_texts``.
    plain_texts
        Plain versions by text, for the replies made when ``plain_answers`` is empty.
        A text found here gets its plain version, or no entry at all when it is
        `MISSING`, and any other text gets null (no change).
    translation_answers
        Answers for translation requests. Each gets the next one, the last one
        repeating. With none here, the reply gives each text ID its translation from
        ``translation_texts``.
    translation_texts
        Translations by text, for the replies made when ``translation_answers`` is
        empty. A text found here gets its translation, with no styles, or the
        ``translation`` and ``translation_styles`` a mapping gives, or no entry at all
        when it is `MISSING`. Any other text gets the text after ``[<tag>] ``, where
        ``<tag>`` is the language the request names.
    page_answers
        Page extraction's answers, by page index and then agent (``extractor`` or
        ``verifier``): one answer, or a list whose next item each request for that
        page and agent gets, the last one repeating. A page request without an
        answer here gets HTTP 400.
    break_answers
        Page-break verification's answers, by the index of the page before the
        break: one answer, or a list whose next item each request for that break
        gets, whichever agent sent it, the last one repeating. A page-break request
        without an answer here gets HTTP 400.
    survey_verdicts
        The survey verifier's verdicts. Each survey verifier request gets the next
        one; once they run out, the last one repeats. A survey verifier request with
        none here gets HTTP 400.
    too_long
        Tells from a model request's `RequestSize` whether it is longer than the
        model's context window. Such a request gets the provider's HTTP 400 for that,
        and no answer is used up. With ``None``, no request is too long.
    input_tokens
        The input tokens each model reply reports.
    mapping_answers
        The domain schema's mapping answers. Each mapping request gets the next one;
        once they run out, the last one repeats. With none here, the reply leaves
        every section the request lists, and the text before the first heading when
        the request has some, out with a reason.
    projection_answers
        Projection's answers, by window ID, such as ``section:u-p0000-001``: one
        answer, or a list whose next item each request for that window gets, the last
        one repeating. A window with none here gets an answer whose value is null.
    proposal_answers
        The domain schema's proposal answers. Each proposal request gets the next one;
        once they run out, the last one repeats. With none here, the reply holds a
        schema with only ``other_text`` at its root, and maps every section the
        request lists, and the text before the first heading when the request has
        some, to it.
    output_tokens
        The output tokens each model reply reports.
    port
        The port to listen on, or 0 for any free port.
    verbose
        Whether to print each request line to stderr.
    delay_seconds
        How long to wait before answering each model request, so a test can act while
        a request is in flight.

    Attributes
    ----------
    delay_seconds
        How long to wait before answering each model request. A test may change it
        between runs.
    verbose
        Whether to print each request line to stderr.

    Raises
    ------
    ValueError
        If no answers, page answers or break answers are given.
    """

    def __init__(  # noqa: PLR0913 - one argument per option of the stand-in
        self,
        *,
        answer_verdicts: Mapping[str, Answer | Sequence[Answer]] | None = None,
        answers: Sequence[Answer],
        break_answers: Mapping[int, Answer | Sequence[Answer]] | None = None,
        chain_answers: Mapping[str, Answer | Sequence[Answer]] | None = None,
        decision_answers: Mapping[int, Answer | Sequence[Answer]] | None = None,
        delay_seconds: float = 0.0,
        input_tokens: int = DEFAULT_INPUT_TOKENS,
        mapping_answers: Sequence[Answer] = (),
        outline_answers: Sequence[Answer] = (),
        output_tokens: int = DEFAULT_OUTPUT_TOKENS,
        page_answers: Mapping[int, Mapping[str, Answer | Sequence[Answer]]]
        | None = None,
        plain_answers: Sequence[Answer] = (),
        plain_texts: Mapping[str, str] | None = None,
        port: int = 0,
        projection_answers: Mapping[str, Answer | Sequence[Answer]] | None = None,
        proposal_answers: Sequence[Answer] = (),
        survey_verdicts: Sequence[Answer] = (),
        too_long: Callable[[RequestSize], bool] | None = None,
        translation_answers: Sequence[Answer] = (),
        translation_texts: Mapping[str, str | Mapping[str, object]] | None = None,
        verbose: bool = False,
    ) -> None:
        """Hold the answers and settings; nothing listens until `start`."""

        if not answers and not page_answers and not break_answers:
            raise ValueError("MockProviders needs at least one answer")
        step_answers: dict[tuple[str, str | None], list[str]] = {
            ("verifier", agent): _answer_list(given)
            for agent, given in (answer_verdicts or {}).items()
        }
        step_answers.update(
            (("joiner", unit), _answer_list(given))
            for unit, given in (chain_answers or {}).items()
        )
        step_answers.update(
            (("arbiter", f"break {int(index)}"), _answer_list(given))
            for index, given in (decision_answers or {}).items()
        )
        step_answers[("mapper", "mapping")] = _answer_list(mapping_answers)
        step_answers[("outliner", "outline")] = _answer_list(outline_answers)
        step_answers.update(
            (("projector", window), _answer_list(given))
            for window, given in (projection_answers or {}).items()
        )
        step_answers[("proposer", "proposal")] = _answer_list(proposal_answers)
        step_answers[("simplifier", None)] = _answer_list(plain_answers)
        step_answers[("translator", None)] = _answer_list(translation_answers)
        self._answers = [_answer_text(item) for item in answers]
        self._answers_sent = 0
        self._break_answers: dict[int, list[str]] = {
            int(index): _answer_list(given)
            for index, given in (break_answers or {}).items()
        }
        self._break_answers_sent: Counter[int] = Counter()
        self._drops: int | None = 0
        self._in_flight = 0
        self._max_in_flight = 0
        self._page_answers: dict[tuple[int, str], list[str]] = {
            (int(page), agent): _answer_list(given)
            for page, by_agent in (page_answers or {}).items()
            for agent, given in by_agent.items()
        }
        self._page_answers_sent: Counter[tuple[int, str]] = Counter()
        self._plain_texts = dict(plain_texts or {})
        self._step_answers = step_answers
        self._step_answers_sent: Counter[tuple[str, str | None]] = Counter()
        self._faults: list[_Fault] = []
        self._file_pages: dict[Provider, dict[str, int]] = {
            "anthropic": {},
            "google": {},
            "openai": {},
        }
        self._files: dict[Provider, set[str]] = {
            "anthropic": set(),
            "google": set(),
            "openai": set(),
        }
        self._google_files: dict[str, dict[str, object]] = {}
        self._google_uploads: dict[str, tuple[dict[str, object], bytearray]] = {}
        self._lock = threading.Lock()
        self._model_request_seen = threading.Event()
        self._port = port
        self._requests: list[RecordedRequest] = []
        self._server: _Server | None = None
        self._survey_verdicts = [_answer_text(item) for item in survey_verdicts]
        self._survey_verdicts_sent = 0
        self._thread: threading.Thread | None = None
        self._too_long = too_long
        self._translation_texts = dict(translation_texts or {})
        self._usage = (input_tokens, output_tokens)
        self.delay_seconds = delay_seconds
        self.verbose = verbose

    def __enter__(self) -> Self:
        """Start the server.

        Returns
        -------
        Self
            The started stand-in.
        """

        self.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Stop the server.

        Parameters
        ----------
        exc_type
            The type of the exception that ended the block, if any.
        exc
            The exception, if any.
        traceback
            Its traceback, if any.
        """

        self.stop()

    def _answer(
        self, *, body: bytes, content_type: str, path: str, read_timeout: str | None
    ) -> _Reply:
        """Answer one POST request and log it; the handler calls this for each request.

        Parameters
        ----------
        body
            The request body.
        content_type
            The request's ``Content-Type``.
        path
            The request's path, with any query string.
        read_timeout
            The request's ``x-stainless-read-timeout`` header, if it has one.

        Returns
        -------
        _Reply
            The reply to send.
        """

        timeout = None if read_timeout is None else float(read_timeout)
        target = _route(path)
        if target is None:
            reply = _Reply(
                payload={"error": {"message": f"No such path: {path}"}}, status=404
            )
            with self._lock:
                self._requests.append(
                    RecordedRequest(
                        agent=None,
                        body={},
                        break_index=None,
                        page_index=None,
                        path=path,
                        provider=None,
                        read_timeout=timeout,
                        reviews=None,
                        route=None,
                        status=404,
                        target=None,
                    )
                )
            return reply

        provider, route = target
        if provider == "google" and route == "upload":
            return self._google_upload(body=body, path=path)
        if route == "model":
            self._model_request_seen.set()
            with self._lock:
                self._in_flight += 1
                self._max_in_flight = max(self._max_in_flight, self._in_flight)
            if self.delay_seconds:
                time.sleep(self.delay_seconds)
        parsed = (
            _parse_upload(body=body, content_type=content_type)
            if route == "upload"
            else _parse_json(body)
        )
        target = _request_target(parsed) if route == "model" else None
        with self._lock:
            if route == "model":
                self._in_flight -= 1
            fault = self._take_fault(route)
            if fault is not None:
                default = f"{responses.get(fault.status, 'Error')} (mock provider)"
                reply = _error(
                    message=fault.message or default,
                    provider=provider,
                    status=fault.status,
                )
            elif route == "upload":
                reply = self._upload_reply(body=parsed, provider=provider)
            else:
                reply = self._model_reply(body=parsed, path=path, provider=provider)
            self._requests.append(
                RecordedRequest(
                    agent=None if target is None else target.agent,
                    body=parsed,
                    break_index=None if target is None else target.break_index,
                    page_index=None if target is None else target.page_index,
                    path=path,
                    provider=provider,
                    read_timeout=timeout,
                    reviews=None if target is None else target.reviews,
                    route=route,
                    status=reply.status,
                    target=None if target is None else target.target,
                )
            )
        return reply

    def _google_file_reply(self, path: str) -> _Reply:
        """Answer a request for a Gemini file's state. Such requests are not logged.

        Parameters
        ----------
        path
            The request's path, which names the file.

        Returns
        -------
        _Reply
            The file, HTTP 403 for a file the server does not hold, as Google
            answers once an upload expires, or HTTP 404 for any other path.
        """

        match = _GOOGLE_FILE_PATH.fullmatch(urlsplit(path).path)
        if match is None:
            return _Reply(
                payload={"error": {"message": f"No such path: {path}"}}, status=404
            )
        with self._lock:
            file = self._google_files.get(match[1])
            payload = None if file is None else dict(file)
        if payload is None:
            message = _GOOGLE_MISSING_FILE.format(match[1].removeprefix("files/"))
            return _error(message=message, provider="google", status=403)
        return _Reply(payload=payload, status=200)

    def _google_upload(self, *, body: bytes, path: str) -> _Reply:
        """Answer a Gemini upload request: the start of an upload, or its bytes.

        Parameters
        ----------
        body
            The request body: JSON with the file's name, media type and size for
            the start, or the file's bytes.
        path
            The request's path; the bytes' path names the upload with ``upload_id``.

        Returns
        -------
        _Reply
            The reply, from `_google_upload_start` or `_google_upload_bytes`.
        """

        upload_ids = parse_qs(urlsplit(path).query).get("upload_id")
        if upload_ids is None:
            return self._google_upload_start(body=body, path=path)
        return self._google_upload_bytes(body=body, path=path, upload_id=upload_ids[0])

    def _google_upload_bytes(self, *, body: bytes, path: str, upload_id: str) -> _Reply:
        """Take the bytes of a Gemini upload, and finish it once they are all in.

        The finished upload is logged as one upload request, with the file's size and
        pages, and the server holds the file from then on.

        Parameters
        ----------
        body
            The next part of the file's bytes.
        path
            The request's path.
        upload_id
            The upload the bytes belong to.

        Returns
        -------
        _Reply
            The ``File`` body once every byte is in, with ``x-goog-upload-status``
            ``final``; before that, ``active`` and no body. HTTP 404 for an upload
            the server did not start.
        """

        with self._lock:
            pending = self._google_uploads.get(upload_id)
            if pending is None:
                message = f"No such upload: {upload_id}"
                return _error(message=message, provider="google", status=404)
            summary, data = pending
            data.extend(body)
            if len(data) < cast("int", summary["bytes"]):
                return _Reply(
                    headers={"x-goog-upload-status": "active"}, payload={}, status=200
                )
            del self._google_uploads[upload_id]
            file = _google_file(
                display_name=str(summary["filename"]),
                mime_type=str(summary["content_type"]),
                size=len(data),
            )
            uri = str(file["uri"])
            pages = len(_PDF_PAGE.findall(bytes(data)))
            self._files["google"].add(uri)
            self._file_pages["google"][uri] = pages
            self._google_files[str(file["name"])] = file
            self._requests.append(
                _upload_request(
                    body=summary | {"bytes": len(data), "pages": pages},
                    path=path,
                    provider="google",
                    status=200,
                )
            )
        return _Reply(
            headers={"x-goog-upload-status": "final"},
            payload={"file": file},
            status=200,
        )

    def _google_upload_start(self, *, body: bytes, path: str) -> _Reply:
        """Start a Gemini upload, unless an upload fault stops it.

        Parameters
        ----------
        body
            The JSON body, with the file's ``display_name``, ``mime_type`` and
            ``size_bytes``.
        path
            The request's path.

        Returns
        -------
        _Reply
            The reply, whose ``x-goog-upload-url`` header gives the address for the
            file's bytes, or the fault's error, which is logged as the upload.
        """

        given = _parse_json(body).get("file")
        file = given if isinstance(given, dict) else {}
        fields = {
            "display_name": str(file.get("display_name", "")),
            "mime_type": str(file.get("mime_type", "")),
        }
        summary: dict[str, object] = {
            "bytes": int(file.get("size_bytes", 0)),
            "content_type": fields["mime_type"],
            "fields": fields,
            "filename": fields["display_name"],
            "pages": 0,
        }
        with self._lock:
            fault = self._take_fault("upload")
            if fault is None:
                upload_id = _new_id("upload-")
                self._google_uploads[upload_id] = (summary, bytearray())
                url = (
                    f"{self.google_base_url}/upload/v1beta/files"
                    f"?upload_id={upload_id}&upload_protocol=resumable"
                )
                return _Reply(
                    headers={"x-goog-upload-url": url}, payload={}, status=200
                )
            default = f"{responses.get(fault.status, 'Error')} (mock provider)"
            reply = _error(
                message=fault.message or default, provider="google", status=fault.status
            )
            self._requests.append(
                _upload_request(
                    body=summary, path=path, provider="google", status=reply.status
                )
            )
        return reply

    def _model_reply(
        self, *, body: dict[str, object], path: str, provider: Provider
    ) -> _Reply:
        """Answer a model request that no fault stops. Call with the lock held.

        Parameters
        ----------
        body
            The request's JSON body.
        path
            The request's path, which names the model and the reply's form in a
            Gemini request.
        provider
            The provider the request is for.

        Returns
        -------
        _Reply
            HTTP 404 naming the first file ID the server does not hold (HTTP 403 from
            Google, naming the file's ID as Google does), HTTP 400 for
            a request the caller's ``too_long`` test finds too long, or else the
            answer for an assembly or translation request, the break's next answer
            for a page-break request, the page's answer for a page extraction
            request, the next survey verdict for a survey verifier request, or the
            next survey answer, as a stream when the request asks for one. HTTP 400
            when there is no such answer.
        """

        missing = [
            file_id
            for file_id in _file_ids(body)
            if file_id not in self._files[provider]
        ]
        if missing and provider == "google":
            file_id = missing[0].rsplit("/", 1)[-1]
            message = _GOOGLE_MISSING_FILE.format(file_id)
            return _error(message=message, provider=provider, status=403)
        if missing:
            return _error(
                message=f"File not found: {missing[0]}", provider=provider, status=404
            )

        target = _request_target(body)
        size = _request_size(
            body=body, file_pages=self._file_pages[provider], target=target
        )
        if self._too_long is not None and self._too_long(size):
            return _error(
                code="context_length_exceeded",
                message=_CONTEXT_WINDOW_MESSAGES[provider],
                provider=provider,
                status=400,
            )
        agent = target.agent
        if target.target is not None:
            answer, wanted = self._step_answer(body=body, target=target)
        elif target.break_index is not None:
            answer = _next_answer(
                answers=self._break_answers,
                key=target.break_index,
                sent=self._break_answers_sent,
            )
            wanted = f"answer for the break after page index {target.break_index}"
        elif target.page_index is not None and agent is not None:
            answer = _next_answer(
                answers=self._page_answers,
                key=(target.page_index, agent),
                sent=self._page_answers_sent,
            )
            wanted = f"{agent} answer for page index {target.page_index}"
        elif agent == "verifier":
            answer = self._survey_verdict()
            wanted = "survey verdict"
        else:
            answer = self._survey_answer()
            wanted = "survey answer"
        if answer is None:
            return _error(
                message=f"No {wanted} (mock provider)", provider=provider, status=400
            )
        google = _google_call(path)
        model, streamed = (
            (str(body.get("model", "mock-model")), body.get("stream") is True)
            if google is None
            else google
        )
        make = {
            "anthropic": _anthropic_message,
            "google": _google_response,
            "openai": _openai_response,
        }[provider]
        reply = make(answer=answer, model=model, usage=self._usage)
        if not streamed:
            return reply
        return _streamed(drop=self._take_drop(), provider=provider, reply=reply)

    def _step_answer(  # noqa: PLR0911 - one return for each kind of agent
        self, *, body: Mapping[str, object], target: _Target
    ) -> tuple[str | None, str]:
        """Answer a later step's request. Call with the lock held.

        A later step is assembly, translation, the domain schema or projection.

        Parameters
        ----------
        body
            The request's JSON body.
        target
            The request's agent and what it is about.

        Returns
        -------
        tuple[str | None, str]
            The answer, or ``None`` when the caller gave none for a chain, decision or
            outline request, and what was wanted, for the error message. A proposal or
            mapping request with no answer from the caller gets one made from the
            outline sections it lists, and a projection request one whose value is
            null.
        """

        agent = str(target.agent)
        if agent == "verifier":
            verdict = _next_answer(
                answers=self._step_answers,
                key=(agent, target.reviews),
                sent=self._step_answers_sent,
            )
            return (_answer_text(_PASSED) if verdict is None else verdict), "verdict"
        if agent in ("simplifier", "translator"):
            given = _next_answer(
                answers=self._step_answers,
                key=(agent, None),
                sent=self._step_answers_sent,
            )
            return (
                self._texts_answer(agent=agent, body=body) if given is None else given
            ), agent
        if agent == "projector":
            given = _next_answer(
                answers=self._step_answers,
                key=(agent, target.target),
                sent=self._step_answers_sent,
            )
            return (_answer_text(_PROJECTION_NONE) if given is None else given), agent
        if agent in ("mapper", "proposer"):
            given = _next_answer(
                answers=self._step_answers,
                key=(agent, target.target),
                sent=self._step_answers_sent,
            )
            if given is not None:
                return given, agent
            sections, before = _pack_entries(body)
            if agent == "mapper":
                return _answer_text(
                    {
                        "before_first_heading": (
                            {"path": None, "reason": _DEFAULT_SECTION_REASON}
                            if before
                            else None
                        ),
                        "parts": [],
                        "sections": [
                            {
                                "path": None,
                                "reason": _DEFAULT_SECTION_REASON,
                                "unit": unit,
                            }
                            for unit in sections
                        ],
                    }
                ), agent
            return _answer_text(
                {
                    "domain_schema": _DEFAULT_DOMAIN_SCHEMA,
                    "before_first_heading": (
                        {"path": _DEFAULT_SECTION_PATH, "reason": None}
                        if before
                        else None
                    ),
                    "parts": [],
                    "sections": [
                        {"path": _DEFAULT_SECTION_PATH, "reason": None, "unit": unit}
                        for unit in sections
                    ],
                }
            ), agent
        answer = _next_answer(
            answers=self._step_answers,
            key=(agent, target.target),
            sent=self._step_answers_sent,
        )
        return answer, f"{agent} answer for {target.target}"

    def _survey_answer(self) -> str | None:
        """Take the next survey answer. Call with the lock held.

        Returns
        -------
        str | None
            The answer, the last one repeating, or ``None`` when there is none.
        """

        if not self._answers:
            return None
        answer = self._answers[min(self._answers_sent, len(self._answers) - 1)]
        self._answers_sent += 1
        return answer

    def _survey_verdict(self) -> str | None:
        """Take the next survey verdict. Call with the lock held.

        Returns
        -------
        str | None
            The verdict, the last one repeating, or ``None`` when there is none.
        """

        if not self._survey_verdicts:
            return None
        verdicts = self._survey_verdicts
        verdict = verdicts[min(self._survey_verdicts_sent, len(verdicts) - 1)]
        self._survey_verdicts_sent += 1
        return verdict

    def _take_drop(self) -> bool:
        """Use up one of the streams to drop. Call with the lock held.

        Returns
        -------
        bool
            Whether the stream being answered stops part way.
        """

        if self._drops == 0:
            return False
        if self._drops is not None:
            self._drops -= 1
        return True

    def _take_fault(self, route: Route) -> _Fault | None:
        """Use up one request of the first fault on a route. Call with the lock held.

        Parameters
        ----------
        route
            The request's route.

        Returns
        -------
        _Fault | None
            The fault the request gets, or ``None``.
        """

        for fault in self._faults:
            if fault.route != route or fault.remaining == 0:
                continue
            if fault.remaining is not None:
                fault.remaining -= 1
            return fault
        return None

    def _texts_answer(self, *, agent: str, body: Mapping[str, object]) -> str:
        """Make the reply to a plain-version or translation request from its texts.

        Parameters
        ----------
        agent
            ``simplifier`` or ``translator``.
        body
            The request's JSON body.

        Returns
        -------
        str
            The answer as JSON: each text ID with its plain version or translation,
            with no styles unless ``translation_texts`` gives them, leaving out the
            IDs whose text the caller marked `MISSING`.
        """

        texts = [(str(sent["id"]), str(sent["text"])) for sent in _sent_texts(body)]
        if agent == "simplifier":
            plain = self._plain_texts
            return _answer_text(
                {
                    "texts": [
                        {
                            "id": text_id,
                            "plain": plain.get(text),
                            "plain_styles": None,
                        }
                        for text_id, text in texts
                        if plain.get(text) != MISSING
                    ]
                }
            )
        match = _TRANSLATION_LINE.search(json.dumps(body, ensure_ascii=False))
        tag = "?" if match is None else match[1]
        given = self._translation_texts

        def entry(text_id: str, text: str) -> dict[str, object]:
            """Write one text's entry: its translation, with any styles given."""

            translation = given.get(text, f"[{tag}] {text}")
            if isinstance(translation, Mapping):
                return {"id": text_id} | dict(translation)
            return {
                "id": text_id,
                "translation": translation,
                "translation_styles": None,
            }

        return _answer_text(
            {
                "texts": [
                    entry(text_id, text)
                    for text_id, text in texts
                    if given.get(text) != MISSING
                ]
            }
        )

    def _upload_reply(self, *, body: dict[str, object], provider: Provider) -> _Reply:
        """Accept an upload that no fault stops. Call with the lock held.

        Parameters
        ----------
        body
            The upload's fields and file summary, from `_parse_upload`.
        provider
            The provider the upload is for.

        Returns
        -------
        _Reply
            The provider's file object, whose ID the server now holds.
        """

        fields = cast("dict[str, str]", body["fields"])
        make = _anthropic_file if provider == "anthropic" else _openai_file
        reply = make(fields=fields, upload=body)
        file_id = str(reply.payload["id"])
        self._files[provider].add(file_id)
        self._file_pages[provider][file_id] = cast("int", body["pages"])
        return reply

    def add_fault(
        self,
        *,
        message: str | None = None,
        route: Route,
        status: int,
        times: int | None = 1,
    ) -> None:
        """Make requests on a route fail with an HTTP error.

        Faults apply in the order they were added. A model request that a fault does
        not stop is answered normally.

        Parameters
        ----------
        message
            The error message the provider gives, such as a message that rejects the
            PDF. ``None`` gives one made from the status, such as "Too Many Requests
            (mock provider)".
        route
            ``model`` for model requests, ``upload`` for uploads. A Gemini upload
            fails at the request that starts it.
        status
            The HTTP status, such as 429 or 503 (temporary, so the SDKs retry), 401,
            413 or 400.
        times
            How many requests fail, or ``None`` for every request from now on.

        Examples
        --------
        Fail the first three attempts at a model request, so that with two retries
        the request fails for good::

            mock.add_fault(route="model", status=429, times=3)

        Reject the PDF on every model request::

            mock.add_fault(message="The PDF is too large.", route="model",
                           status=400, times=None)
        """

        fault = _Fault(message=message, remaining=times, route=route, status=status)
        with self._lock:
            self._faults.append(fault)

    @property
    def anthropic_base_url(self) -> str:
        """The value for ``ANTHROPIC_BASE_URL``."""

        return f"{self.url}/anthropic"

    def drop_streams(self, *, times: int | None = 1) -> None:
        """Make streamed replies stop part way, as a dropped connection does.

        Each such reply sends its events up to its first piece of text, or only its
        first event when it has no text, then the connection closes before the reply
        ends. Faults the caller adds still apply first. Requests that are not
        streamed are answered whole.

        Parameters
        ----------
        times
            How many streamed replies stop part way, or ``None`` for every streamed
            reply from now on.
        """

        with self._lock:
            self._drops = times

    def environment(self) -> dict[str, str]:
        """Environment variables that send every provider's SDK to this server.

        Returns
        -------
        dict[str, str]
            Each provider's base URL, and `PLACEHOLDER_KEY` as each API key.
        """

        return {
            "ANTHROPIC_API_KEY": PLACEHOLDER_KEY,
            "ANTHROPIC_BASE_URL": self.anthropic_base_url,
            "GOOGLE_API_KEY": PLACEHOLDER_KEY,
            "GOOGLE_GEMINI_BASE_URL": self.google_base_url,
            "OPENAI_API_KEY": PLACEHOLDER_KEY,
            "OPENAI_BASE_URL": self.openai_base_url,
        }

    def forget_uploads(self) -> None:
        """Drop every uploaded file, as if each upload had expired.

        A later model request that names one of them gets HTTP 404 naming its ID, or
        HTTP 403 from Google, as each provider answers for an expired upload.
        """

        with self._lock:
            for file_ids in self._files.values():
                file_ids.clear()
            self._google_files.clear()

    @property
    def google_base_url(self) -> str:
        """The value for ``GOOGLE_GEMINI_BASE_URL``."""

        return f"{self.url}/google"

    @property
    def max_in_flight(self) -> int:
        """The most model requests the server has been answering at the same time."""

        return self._max_in_flight

    @property
    def openai_base_url(self) -> str:
        """The value for ``OPENAI_BASE_URL``."""

        return f"{self.url}/openai/v1"

    @property
    def requests(self) -> list[RecordedRequest]:
        """Every request received so far, oldest first."""

        with self._lock:
            return list(self._requests)

    def start(self) -> None:
        """Start listening, in a background thread.

        Raises
        ------
        RuntimeError
            If the server is already running.
        """

        if self._server is not None:
            raise RuntimeError("The mock provider server is already running")
        self._server = _Server(mock=self, port=self._port)
        self._thread = threading.Thread(
            daemon=True,
            kwargs={"poll_interval": _POLL_INTERVAL_SECONDS},
            name="mock-providers",
            target=self._server.serve_forever,
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop listening and wait for the background thread to end."""

        if self._server is None:
            return
        self._server.shutdown()
        self._server.server_close()
        if self._thread is not None:
            self._thread.join()
        self._server = None
        self._thread = None

    @property
    def url(self) -> str:
        """The server's address, such as ``http://127.0.0.1:50123``.

        Raises
        ------
        RuntimeError
            If the server is not running.
        """

        if self._server is None:
            raise RuntimeError("The mock provider server is not running")
        return f"http://{_HOST}:{self._server.server_address[1]}"

    def wait_for_model_request(self, timeout: float) -> bool:
        """Wait until the first model request arrives, or the timeout passes.

        Parameters
        ----------
        timeout
            The most seconds to wait.

        Returns
        -------
        bool
            Whether a model request arrived.
        """

        return self._model_request_seen.wait(timeout)


def main(argv: Sequence[str] | None = None) -> None:
    """Serve the stand-in until interrupted, printing the base URLs to use.

    Parameters
    ----------
    argv
        The command-line arguments, or ``None`` to read them from ``sys.argv``.
    """

    parser = argparse.ArgumentParser(
        description=(
            "Serve stand-ins for the Anthropic, Google Gemini and OpenAI APIs on "
            "127.0.0.1 until interrupted. Set any non-empty ANTHROPIC_API_KEY, "
            "GOOGLE_API_KEY or OPENAI_API_KEY."
        ),
        prog="python -m tests.fixtures.mock_providers",
    )
    parser.add_argument(
        "--answer",
        help=(
            "JSON file with the survey answer each model request that names no "
            "page or break gets"
        ),
        required=True,
        type=Path,
    )
    parser.add_argument(
        "--assembly-answers",
        help=(
            "JSON file with assembly's answers: chain answers by unit ID, decisions "
            "by the index of the page before the break, and the outline answer"
        ),
        type=Path,
    )
    parser.add_argument(
        "--break-answers",
        help=(
            "JSON file with page-break verification's answers, by the index of the "
            "page before the break"
        ),
        type=Path,
    )
    parser.add_argument(
        "--page-answers",
        help="JSON file with page extraction's answers, by page index and agent",
        type=Path,
    )
    parser.add_argument(
        "--port", default=0, help="port to listen on (default: any free port)", type=int
    )
    arguments = parser.parse_args(argv)

    answer = json.loads(arguments.answer.read_text(encoding="utf-8"))
    page_answers = (
        read_page_answers(arguments.page_answers)
        if arguments.page_answers is not None
        else None
    )
    break_answers = (
        read_break_answers(arguments.break_answers)
        if arguments.break_answers is not None
        else None
    )
    assembly_answers = (
        read_assembly_answers(arguments.assembly_answers)
        if arguments.assembly_answers is not None
        else {}
    )
    with MockProviders(
        answers=[answer],
        break_answers=break_answers,
        page_answers=page_answers,
        port=arguments.port,
        verbose=True,
        **assembly_answers,  # ty: ignore[invalid-argument-type]
    ) as mock:
        print(f"ANTHROPIC_BASE_URL={mock.anthropic_base_url}")
        print(f"GOOGLE_GEMINI_BASE_URL={mock.google_base_url}")
        print(f"OPENAI_BASE_URL={mock.openai_base_url}")
        print("Serving; press Ctrl+C to stop.", flush=True)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass


def read_assembly_answers(path: Path) -> dict[str, object]:
    """Read an assembly answers file: chain answers, decisions and outline answers.

    Parameters
    ----------
    path
        A JSON file with ``chains`` (answers by the chain's unit ID), ``decisions``
        (answers by the index of the page before the break) and ``outline`` (one
        answer or a list), each optional. Each value is an answer or a list of
        answers, which the requests get in the order they arrive.

    Returns
    -------
    dict[str, object]
        `MockProviders`' ``chain_answers``, ``decision_answers`` and
        ``outline_answers``, as keyword arguments.
    """

    data = json.loads(path.read_text(encoding="utf-8"))
    outline = data.get("outline", [])
    return {
        "chain_answers": dict(data.get("chains", {})),
        "decision_answers": {
            int(index): given for index, given in data.get("decisions", {}).items()
        },
        "outline_answers": outline if isinstance(outline, list) else [outline],
    }


def read_break_answers(path: Path) -> dict[int, Answer | list[Answer]]:
    """Read a break answers file: answers by the page before the break.

    Parameters
    ----------
    path
        A JSON file whose keys are the indexes of the pages before the breaks and
        whose values are an answer or a list of answers, which the break's requests
        get in the order they arrive.

    Returns
    -------
    dict[int, Answer | list[Answer]]
        The answers, for `MockProviders`' ``break_answers``.
    """

    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        int(index): cast("Answer | list[Answer]", given)
        for index, given in data.items()
    }


def read_page_answers(path: Path) -> dict[int, dict[str, Answer | list[Answer]]]:
    """Read a page answers file: answers by page index, then agent.

    Parameters
    ----------
    path
        A JSON file whose keys are page indexes and whose values map ``extractor``
        and ``verifier`` to an answer or a list of answers.

    Returns
    -------
    dict[int, dict[str, Answer | list[Answer]]]
        The answers, for `MockProviders`' ``page_answers``.
    """

    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        int(index): cast("dict[str, Answer | list[Answer]]", by_agent)
        for index, by_agent in data.items()
    }


if __name__ == "__main__":
    main()
