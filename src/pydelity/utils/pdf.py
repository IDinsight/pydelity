"""Opening a PDF, reading its text and cutting out some of its pages.

`open_pdf` checks that a PDF can be read and measures its identity. `TEXT_FLAGS` is how
every part of pydelity reads a page's stored text, so they all read the same text.
`cut_pages` copies consecutive pages of a PDF as a PDF of their own, for a request that
carries only those pages.
"""

# Standard Library
import hashlib

from contextlib import ContextDecorator
from dataclasses import dataclass, field
from pathlib import Path
from threading import Lock

# Third Party Library
import pymupdf

# Package Library
from pydelity.errors import PdfError
from pydelity.utils.fingerprints import fingerprint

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


_quiet_pdf_messages = _QuietPdfMessages()


@dataclass(frozen=True)
class _Snapshot:
    """Keep a call's immutable PDF bytes separate from its output metadata."""

    data: bytes = field(repr=False)
    path: Path
    sha256: str = field(init=False)

    def __post_init__(self) -> None:
        """Derive the digest from the buffer that the workers will open."""

        object.__setattr__(self, "sha256", hashlib.sha256(self.data).hexdigest())

    def _identity(self, document: pymupdf.Document) -> "PdfInfo":
        """Measure the opened document on the thread that owns it.

        Parameters
        ----------
        document
            An open handle over these bytes.

        Returns
        -------
        PdfInfo
            The identity used for permission, planning and publication.
        """

        return PdfInfo(
            bytes=len(self.data),
            page_count=_count_pages(document=document, path=self.path),
            path=self.path,
            sha256=self.sha256,
        )

    def _open(self, *, digest: str | None = None) -> pymupdf.Document:
        """Open a separate handle after verifying any expected identity.

        Parameters
        ----------
        digest
            The SHA-256 expected by the consumer, if already known.

        Returns
        -------
        pymupdf.Document
            A document to close on the same thread.

        Raises
        ------
        PdfError
            If the digest differs or the bytes cannot be opened as a PDF.
        """

        if digest is not None and self.sha256 != digest:
            raise PdfError(
                "The PDF changed after permission was checked."
            )._for_display()
        try:
            return pymupdf.open(filetype="pdf", stream=self.data)
        except (pymupdf.FileDataError, pymupdf.FileNotFoundError):
            raise PdfError(
                f"{self.path}: cannot be opened as a PDF"
            )._for_display() from None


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
    if document.page_count == 0:
        raise PdfError(f"{path}: the PDF has no pages")._for_display()
    return document.page_count


def _read_snapshot(path: Path) -> _Snapshot:
    """Read a PDF once without taking its size from a separate stat.

    Parameters
    ----------
    path
        The file to read.

    Returns
    -------
    _Snapshot
        The bytes and their digest.

    Raises
    ------
    PdfError
        If the input is missing, unreadable, empty or not a regular file.
    """

    if not path.exists():
        raise PdfError(f"{path}: no such file")._for_display()
    if not path.is_file():
        raise PdfError(f"{path}: not a file")._for_display()
    try:
        data = path.read_bytes()
    except OSError:
        raise PdfError(f"{path}: cannot be read")._for_display() from None
    if not data:
        raise PdfError(f"{path}: the file is empty")._for_display()
    return _Snapshot(data=data, path=path)


def _snapshot_sha256(pdf_sha256: str) -> str:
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
            "acquisition": "one buffer for size, count, digest, facts and page views",
            "pdf_sha256": pdf_sha256,
        }
    )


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
            "attachment": "same bytes for upload, replacement and inline requests",
            "ranges": "cut in memory from the verified original",
            "snapshot_sha256": _snapshot_sha256(pdf_sha256),
        }
    )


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

    _snapshot: _Snapshot = field(repr=False)
    first: int
    last: int
    pdf: PdfInfo
    source: PdfInfo

    @staticmethod
    def _label(*, first: int, last: int) -> str:
        """Name the pages consistently before and after cutting the PDF."""

        if first == last:
            return f"page {first + 1} (index {first})"
        return f"pages {first + 1} to {last + 1} (indexes {first} to {last})"

    @property
    def label(self) -> str:
        """Name the pages by their 1-based numbers and their 0-based indexes.

        Returns
        -------
        str
            Such as ``pages 3 to 5 (indexes 2 to 4)``, or ``page 3 (index 2)`` for a
            single page.
        """

        return self._label(first=self.first, last=self.last)


def cut_pages(
    document: pymupdf.Document,
    *,
    first: int,
    last: int,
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
    source
        The source PDF's identity, which ``document`` was opened from.

    Returns
    -------
    PdfRange
        The pages, with the new PDF's identity.

    Raises
    ------
    ValueError
        If the pages are not in the source PDF or ``last`` comes before ``first``.

    Examples
    --------
    ::

        async with PdfWorker(digest=pdf.sha256, path=pdf.path) as worker:
            pages = await worker.call(
                partial(cut_pages, first=2, last=4, source=pdf)
            )
        pages.pdf.page_count  # 3
    """

    if not 0 <= first <= last < document.page_count:
        raise ValueError(
            f"{source.name}: cannot cut page indexes {first} to {last} from a PDF of "
            f"{document.page_count} pages"
        )
    name = f"{source.path.stem}-pages-{first:04d}-{last:04d}.pdf"
    with pymupdf.open() as part:
        part.insert_pdf(document, from_page=first, to_page=last)
        snapshot = _Snapshot(
            data=part.tobytes(deflate=True, garbage=3), path=Path(name)
        )
        pdf = snapshot._identity(part)
    return PdfRange(_snapshot=snapshot, first=first, last=last, pdf=pdf, source=source)


@_quiet_pdf_messages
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

    snapshot = _read_snapshot(path)
    with snapshot._open() as document:
        return snapshot._identity(document)
