"""Opening a PDF, reading its text and cutting out some of its pages.

`open_pdf` checks that a PDF can be read and measures its identity. `TEXT_FLAGS` is how
every part of pydelity reads a page's stored text, so they all read the same text.
`cut_pages` copies consecutive pages of a PDF as a PDF of their own, for a request that
carries only those pages.
"""

# Standard Library
import hashlib
import re

from contextlib import ContextDecorator
from dataclasses import dataclass, field
from pathlib import Path
from stat import S_ISREG
from threading import Lock
from typing import TYPE_CHECKING, Any

# Third Party Library
import pymupdf

# Package Library
from pydelity.errors import PdfError
from pydelity.utils.fingerprints import fingerprint

if TYPE_CHECKING:
    # Package Library
    from pydelity.providers.profiles import PdfTransport

# The bytes used for a survey range depend on these save options.
_DEFLATE = True
_GARBAGE = 3

# Surveyors and their reviewers receive an inclusive cut from the verified
# document. Only cuts depend on the cutter and both PDF runtimes.
PDF_RANGE_VERSION = 1

# Uploads and inline PDF requests use the verified attachment bytes on every
# send, including replacements and retries.
PDF_TRANSPORT_VERSION = 1

# Facts, page views, reports and attachments come from the same immutable
# buffer used to establish the source's size, page count and identity.
SNAPSHOT_VERSION = 1

# How a page's stored text is read: ligatures and whitespace as written, only text
# inside the page's CropBox (PyMuPDF clips to the page's displayed area, despite the
# flag's name), and no images. Without TEXT_USE_CID_FOR_UNKNOWN_UNICODE, a glyph
# with no known character comes out as U+FFFD, which the survey's garbled-text
# measure counts.
TEXT_FLAGS = (
    pymupdf.TEXT_PRESERVE_LIGATURES
    | pymupdf.TEXT_PRESERVE_WHITESPACE
    | pymupdf.TEXT_MEDIABOX_CLIP
)


class _QuietPdfMessages(ContextDecorator):
    """Keep document data in MuPDF messages out of the application's output."""

    def __init__(self) -> None:
        """Share the process-wide display settings across overlapping calls."""
        self._lock = Lock()
        self._active = 0
        self._errors = False
        self._warnings = False

    def __enter__(self) -> None:
        """Disable direct printing while PDF operations are in progress."""
        # MuPDF can print resource names without going through our logger.
        # Lock only the display settings so independent workers can proceed.
        with self._lock:
            if not self._active:
                self._errors = pymupdf.TOOLS.mupdf_display_errors()
                self._warnings = pymupdf.TOOLS.mupdf_display_warnings()
                pymupdf.TOOLS.mupdf_display_errors(False)
                pymupdf.TOOLS.mupdf_display_warnings(False)
            self._active += 1

    def __exit__(self, *_args: object) -> None:
        """Restore the caller's choices when the last operation ends."""
        with self._lock:
            self._active -= 1
            if not self._active:
                pymupdf.TOOLS.mupdf_display_errors(self._errors)
                pymupdf.TOOLS.mupdf_display_warnings(self._warnings)


quiet_pdf_messages = _QuietPdfMessages()


def _attachment_sha256(
    *, bounds: tuple[int, int] | None, pdf_sha256: str, source_sha256: str
) -> str:
    """Bind the actual bytes to the source and, for cuts, the page selection.

    Parameters
    ----------
    bounds
        Inclusive source page indexes or ``None`` for the original.
    pdf_sha256
        The digest of the PDF that went to the provider.
    source_sha256
        The digest of the verified source.

    Returns
    -------
    str
        The attachment proof before choosing inline delivery or upload.
    """

    for digest in (pdf_sha256, source_sha256):
        if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Invalid PDF digest.")
    transport = _transport_sha256(source_sha256)
    if bounds is None:
        if pdf_sha256 != source_sha256:
            raise ValueError("The attachment differs from the source PDF.")
        return transport

    if not isinstance(bounds, tuple):
        raise ValueError("Invalid page range.")
    first, last = bounds
    if type(first) is not int or type(last) is not int or not 0 <= first <= last:
        raise ValueError("Invalid page range.")
    return fingerprint(
        {
            "bounds": bounds,
            "deflate": _DEFLATE,
            "garbage": _GARBAGE,
            "pdf_sha256": pdf_sha256,
            "range_version": PDF_RANGE_VERSION,
            "renderer": [pymupdf.VersionBind, pymupdf.VersionFitz],
            "transport_sha256": transport,
        }
    )


def _count_pages(document: pymupdf.Document, *, path: Path) -> int:
    """Count the pages of a readable PDF.

    Parameters
    ----------
    document
        A handle opened on the captured bytes.
    path
        The original path for error messages.

    Returns
    -------
    int
        The number of pages, at least one.

    Raises
    ------
    PdfError
        If the input is not a PDF, needs a password or has no pages.
    """

    if not document.is_pdf:
        raise PdfError(f"{path}: cannot be opened as a PDF")._for_display()
    if document.needs_pass:
        raise PdfError(f"{path}: the PDF is password-protected")._for_display()
    count = document.page_count
    if count == 0:
        raise PdfError(f"{path}: the PDF has no pages")._for_display()
    return count


def _transport_sha256(pdf_sha256: str) -> str:
    """Identify PDF requests built from the captured bytes.

    Parameters
    ----------
    pdf_sha256
        The digest of the original PDF.

    Returns
    -------
    str
        The source proof for original uploads, retries and range requests.
    """

    return fingerprint(
        {
            "transport_version": PDF_TRANSPORT_VERSION,
            "snapshot_sha256": snapshot_digest(pdf_sha256),
        }
    )


@dataclass(frozen=True, kw_only=True)
class PdfEvidence:
    """Identify an actual PDF attachment independently of its upload handle."""

    compatibility: str
    pdf_sha256: str
    transport: "PdfTransport"

    def _matches(self, *, bounds: tuple[int, int] | None, source_sha256: str) -> bool:
        """Compare the recorded bytes and today's inputs without another cut."""

        try:
            return self == pdf_evidence(
                bounds=bounds,
                pdf_sha256=self.pdf_sha256,
                source_sha256=source_sha256,
                transport=self.transport,
            )
        except ValueError:
            return False


@dataclass(frozen=True)
class PdfInfo:
    """A PDF's identity and size, read when it is opened.

    Attributes
    ----------
    bytes
        The file's size in bytes.
    page_count
        The number of pages, at least 1.
    path
        The path the PDF was opened from, as given.
    sha256
        The full SHA-256 hex digest of the file (64 characters), which identifies the
        PDF in every output.
    """

    bytes: int
    page_count: int
    path: Path
    sha256: str

    @property
    def name(self) -> str:
        """The PDF's file name, without its folder."""

        return self.path.name


@dataclass(frozen=True)
class PdfSnapshot:
    """Keep a call's immutable PDF bytes separate from its output metadata."""

    data: bytes = field(repr=False)
    path: Path
    sha256: str = field(init=False)
    snapshot_sha256: str = field(init=False)

    def __post_init__(self) -> None:
        """Derive the digest from the buffer that the workers will open."""

        if not isinstance(self.data, bytes):
            raise PdfError("The PDF needs an immutable buffer.")._for_display()
        object.__setattr__(self, "sha256", hashlib.sha256(self.data).hexdigest())
        object.__setattr__(self, "snapshot_sha256", snapshot_digest(self.sha256))

    def check_document(self, document: pymupdf.Document) -> None:
        """Require a handle over the same immutable bytes.

        Drawing a form field marks the open PDF as changed, because MuPDF makes the
        appearance the file leaves out. The bytes and later drawings stay the same.
        """

        if document.stream is not self.data:
            raise PdfError("The open PDF differs from the snapshot.")._for_display()

    def checked_bytes(self, pdf: "PdfInfo") -> bytes:
        """Select the retained bytes by identity. Each send checks its payload."""

        if (
            self.sha256 != pdf.sha256
            or len(self.data) != pdf.bytes
            or self.snapshot_sha256 != snapshot_digest(pdf.sha256)
        ):
            raise PdfError(
                "The attachment does not match the opened PDF."
            )._for_display()
        return self.data

    def identity(self, document: pymupdf.Document) -> "PdfInfo":
        """Measure the opened document on the thread that owns it.

        Parameters
        ----------
        document
            A handle just opened over these bytes.

        Returns
        -------
        PdfInfo
            The identity used for permission, planning and publication.
        """

        self.check_document(document)
        if document.is_dirty:
            raise PdfError("The open PDF differs from the snapshot.")._for_display()
        return PdfInfo(
            bytes=len(self.data),
            page_count=_count_pages(document=document, path=self.path),
            path=self.path,
            sha256=self.sha256,
        )

    def open(self) -> pymupdf.Document:
        """Open a separate handle over these bytes.

        Returns
        -------
        pymupdf.Document
            A document to close on the same thread.

        Raises
        ------
        PdfError
            If the bytes cannot be opened as a PDF.
        """

        try:
            return pymupdf.open(filetype="pdf", stream=self.data)
        except pymupdf.FileDataError:
            raise PdfError(
                f"{self.path}: cannot be opened as a PDF"
            )._for_display() from None


@dataclass(frozen=True)
class PdfRange:
    """Consecutive pages of a PDF held in memory for the survey.

    Attributes
    ----------
    first
        The first page's index in the source PDF (0-based).
    last
        The last page's index in the source PDF.
    pdf
        The name, size, page count and SHA-256 of the attachment. Its name
        is used for upload only.
    source
        The PDF the pages were cut from.
    """

    _attachment_sha256: str = field(repr=False)
    _snapshot: PdfSnapshot = field(repr=False)
    first: int
    last: int
    pdf: PdfInfo
    source: PdfInfo

    def checked_bytes(self) -> bytes:
        """Recheck the retained cut and its origin before using its bytes."""

        digest = _attachment_sha256(
            bounds=(self.first, self.last),
            pdf_sha256=self.pdf.sha256,
            source_sha256=self.source.sha256,
        )
        if (
            self.last >= self.source.page_count
            or self.last - self.first + 1 != self.pdf.page_count
            or digest != self._attachment_sha256
        ):
            raise PdfError(
                "The attachment does not match the page range."
            )._for_display()
        return self._snapshot.checked_bytes(self.pdf)

    @property
    def label(self) -> str:
        """Name the pages by their 1-based numbers and their 0-based indexes.

        Returns
        -------
        str
            Such as ``pages 3 to 5 (indexes 2 to 4)``, or ``page 3 (index 2)`` for a
            single page.
        """

        return self.range_label(first=self.first, last=self.last)

    @staticmethod
    def range_label(*, first: int, last: int) -> str:
        """Name the pages consistently before and after cutting the PDF."""

        if first == last:
            return f"page {first + 1} (index {first})"
        return f"pages {first + 1} to {last + 1} (indexes {first} to {last})"


def cut_pages(
    document: pymupdf.Document,
    *,
    first: int,
    last: int,
    snapshot: PdfSnapshot,
    source: PdfInfo,
) -> PdfRange:
    """Cut a PDF attachment on the source document's worker thread.

    Keep the bytes through retries so a path change cannot alter the range.

    Parameters
    ----------
    document
        The open source PDF.
    first
        The first page to keep (0-based).
    last
        The last page to keep (0-based), at least ``first``.
    snapshot
        The buffer used to open the worker's document.
    source
        The expected identity of the source PDF.

    Returns
    -------
    PdfRange
        The pages, with the new PDF's identity.

    Raises
    ------
    PdfError
        If the open document differs from the source.
    ValueError
        If the pages are not in the source PDF or ``last`` comes before ``first``.

    Examples
    --------
    ::

        async with PdfWorker(pdf.path) as worker:
            pages = await worker.call(
                partial(
                    cut_pages, first=2, last=4, snapshot=worker._snapshot, source=pdf
                )
            )
        pages.pdf.page_count  # 3
    """

    snapshot.check_document(document)
    data = snapshot.checked_bytes(source)
    if (
        type(first) is not int
        or type(last) is not int
        or document.page_count != source.page_count
        or not 0 <= first <= last < document.page_count
    ):
        raise ValueError(
            f"{source.name}: cannot cut page indexes {first} to {last} from a PDF of "
            f"{document.page_count} pages"
        )
    name = f"{source.path.stem}-pages-{first:04d}-{last:04d}.pdf"
    # Copying form fields can change the source document. Give each cut its
    # own handle so the worker can verify the original again for later ranges.
    with pymupdf.open(filetype="pdf", stream=data) as reader, pymupdf.open() as part:
        part.insert_pdf(docsrc=reader, from_page=first, to_page=last)
        cut = PdfSnapshot(
            data=part.tobytes(deflate=_DEFLATE, garbage=_GARBAGE), path=Path(name)
        )
    # Measure the attachment from the serialized bytes the provider will get.
    with cut.open() as attachment:
        pdf = cut.identity(attachment)
    return PdfRange(
        _attachment_sha256=_attachment_sha256(
            bounds=(first, last), pdf_sha256=pdf.sha256, source_sha256=source.sha256
        ),
        _snapshot=cut,
        first=first,
        last=last,
        pdf=pdf,
        source=source,
    )


@quiet_pdf_messages
def open_pdf(path: Path) -> PdfInfo:
    """Open a PDF and return its size, page count and SHA-256.

    This reads the whole file, so async code should call it with `asyncio.to_thread`.

    Parameters
    ----------
    path
        The PDF to open.

    Returns
    -------
    PdfInfo
        The PDF's identity and size.

    Raises
    ------
    PdfError
        If the file is missing, not a file, empty, not a readable PDF,
        password-protected or without pages. The message names the file and the
        reason.

    Examples
    --------
    >>> info = open_pdf(Path("report.pdf"))  # doctest: +SKIP
    >>> info.page_count, info.sha256[:12]  # doctest: +SKIP
    (42, '9f86d081884c')
    """

    snapshot = read_snapshot(path)
    with snapshot.open() as document:
        return snapshot.identity(document)


def pdf_evidence(
    *,
    bounds: tuple[int, int] | None,
    pdf_sha256: str,
    source_sha256: str,
    transport: "PdfTransport",
) -> PdfEvidence:
    """Describe the PDF that a request attached.

    Parameters
    ----------
    bounds
        The first and last page index, when only a range was attached.
    pdf_sha256
        The digest of the attached bytes.
    source_sha256
        The digest of the whole PDF.
    transport
        Whether the PDF was uploaded or sent in the request.

    Returns
    -------
    PdfEvidence
        The PDF's digest and how it was sent.

    Raises
    ------
    ValueError
        If the delivery method is unknown.
    """

    if transport not in ("upload", "request"):
        raise ValueError("Unknown PDF transport.")
    digest = _attachment_sha256(
        bounds=bounds, pdf_sha256=pdf_sha256, source_sha256=source_sha256
    )
    return PdfEvidence(
        compatibility=fingerprint([transport, digest]),
        pdf_sha256=pdf_sha256,
        transport=transport,
    )


def read_snapshot(path: Path) -> PdfSnapshot:
    """Read a PDF once without taking its size from a separate stat.

    Parameters
    ----------
    path
        The file to read.

    Returns
    -------
    PdfSnapshot
        The bytes and their digest.

    Raises
    ------
    PdfError
        If the input is missing, unreadable, empty or not a regular file.
    """

    try:
        # Reading a named pipe could wait forever.
        if not S_ISREG(path.stat().st_mode):
            raise PdfError(f"{path}: not a file")._for_display()
        data = path.read_bytes()
    except FileNotFoundError:
        raise PdfError(f"{path}: no such file")._for_display() from None
    except OSError:
        raise PdfError(f"{path}: cannot be read")._for_display() from None
    if not data:
        raise PdfError(f"{path}: the file is empty")._for_display()
    return PdfSnapshot(data=data, path=path)


def request_fingerprint(
    *,
    inputs: dict[str, Any],
    prompt: object,
    transport: bool = False,
    visibility_sha256: str | None = None,
) -> str:
    """Return the fingerprint of what a result depends on.

    Parameters
    ----------
    inputs
        The result's own inputs. They include ``pdf_sha256`` when
        ``visibility_sha256`` is given.
    prompt
        The request that the inputs lead to, or None when a step has none.
    transport
        Whether the request carries the PDF itself.
    visibility_sha256
        The rules that decide what counts as visible, when the result uses them.

    Returns
    -------
    str
        The ``sha256:`` fingerprint.
    """

    key = fingerprint(inputs | {"prompt_sha256": fingerprint(prompt)})
    if visibility_sha256 is None:
        return key
    pdf_sha256 = inputs["pdf_sha256"]
    return fingerprint(
        {
            "prompt_sha256": key,
            "snapshot_sha256": _transport_sha256(pdf_sha256)
            if transport
            else snapshot_digest(pdf_sha256),
            "visibility_sha256": visibility_sha256,
        }
    )


def snapshot_digest(pdf_sha256: str) -> str:
    """Bind a saved input to both the PDF and its acquisition rule.

    Parameters
    ----------
    pdf_sha256
        The digest of the bytes used for the call.

    Returns
    -------
    str
        The proof used by writers and by inspection without opening the PDF.
    """

    return fingerprint(
        {
            "snapshot_version": SNAPSHOT_VERSION,
            "pdf_sha256": pdf_sha256,
        }
    )
