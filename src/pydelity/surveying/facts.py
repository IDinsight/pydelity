"""``pdf_facts.json``: the measured facts and their summary, saved before model calls.

The facts are measured right after the PDF is opened, before any API key check, cost
question or model call, so a run that is declined, fails or has no API key still
leaves them on disk. A valid file with a matching fingerprint is reused.
"""

# Standard Library
import json

from collections import Counter
from datetime import UTC, datetime
from functools import cache, partial
from importlib.metadata import version

# Third Party Library
from loguru import logger

# Package Library
from pydelity.errors import PdfError
from pydelity.extracting.rendering import PdfWorker
from pydelity.pipeline.current import Basis, OutputFolder, Saved
from pydelity.schema_versions import FACTS_SCHEMA_VERSION
from pydelity.surveying.probe import PROBE_VERSION, probe_pdf
from pydelity.surveying.schemas import (
    Facts,
    PageFacts,
    PdfFacts,
    PdfIdentity,
    PdfSurvey,
)
from pydelity.utils.coroutines import warn
from pydelity.utils.fingerprints import fingerprint
from pydelity.utils.pdf import PdfInfo, request_fingerprint
from pydelity.utils.visibility import _visibility_sha256

# How much of a repeated line the summary quotes.
_QUOTED_CHARS = 60

# How many of the most frequent repeated lines the summary names.
_REPEATED_LINES_NAMED = 3

# A page counts as mostly vertical writing from this share of vertical characters.
_VERTICAL_PAGE_SHARE = 0.5

# The facts file's name in the output folder.
FACTS_FILE_NAME = "pdf_facts.json"


def _basis(pdf_sha256: str) -> Basis:
    """Describe what the facts of a PDF depend on."""

    return Basis(key=facts_fingerprint(pdf_sha256))


def _bookmarks_line(facts: Facts) -> list[str]:
    """Summarize the bookmarks.

    Parameters
    ----------
    facts
        The measured facts.

    Returns
    -------
    list[str]
        One line, or none when the bookmarks could not be read.
    """

    if facts.bookmarks is None:
        return []
    if not facts.bookmarks:
        return ["Bookmarks: none."]
    top = sum(1 for bookmark in facts.bookmarks if bookmark.level == 1)
    return [f"Bookmarks: {len(facts.bookmarks)}, {top} at the top level."]


def _count(number: int, noun: str) -> str:
    """Write a count with its noun, plural when needed.

    Parameters
    ----------
    number
        The count.
    noun
        The noun in the singular.

    Returns
    -------
    str
        Such as ``1 page`` or ``3 pages``.
    """

    return f"{number:,} {noun}" + ("" if number == 1 else "s")


def _current_facts(measured: PdfFacts, *, digest: str) -> bool:
    """Check the facts used by both full and clipped survey requests."""

    count = measured.pdf.page_count
    if not (
        measured.pdf.sha256 == digest
        and measured.pdf.bytes > 0
        and count > 0
        and measured.fingerprint == facts_fingerprint(digest)
        and measured.probe_version == PROBE_VERSION
        and measured.schema_version == FACTS_SCHEMA_VERSION
        and _same_pages(facts=measured.facts, page_count=count)
    ):
        return False
    for number, line in enumerate(measured.facts.repeated_lines, start=1):
        if (
            line.id != f"R{number}"
            or not line.pages
            or sorted(set(line.pages)) != line.pages
            or line.pages[0] < 0
            or line.pages[-1] >= count
        ):
            return False
    return measured.summary == summarize(measured.facts)


def _direction_lines(pages: list[PageFacts]) -> list[str]:
    """Summarize the writing direction.

    Parameters
    ----------
    pages
        The page facts.

    Returns
    -------
    list[str]
        The inline direction by page count, and the pages with vertical writing.
    """

    counts = Counter(page.direction.inline for page in pages)
    parts = [
        f"{label} on {_count(counts[name], 'page')}"
        for name, label in (
            ("ltr", "left to right"),
            ("rtl", "right to left"),
            ("mixed", "mixed"),
            ("none", "no letters"),
        )
        if counts[name]
    ]
    lines = [f"Inline direction: {', '.join(parts)}."]
    vertical = [
        page.index
        for page in pages
        if page.direction.vertical_share >= _VERTICAL_PAGE_SHARE
    ]
    if vertical:
        lines.append(
            f"Mostly vertical (top-to-bottom) writing on pages {_ranges(vertical)}."
        )
    return lines


def _form_line(facts: Facts) -> list[str]:
    """Summarize the form fields.

    Parameters
    ----------
    facts
        The measured facts.

    Returns
    -------
    list[str]
        One line, or none when the form could not be read.
    """

    if facts.form_fields is None or facts.form is None:
        return []
    flags = (
        f"AcroForm {'yes' if facts.form.has_acroform else 'no'}, "
        f"XFA {'yes' if facts.form.has_xfa else 'no'}"
    )
    if not facts.form_fields:
        return [f"Form fields: none ({flags})."]
    types = Counter(form_field.type for form_field in facts.form_fields)
    kinds = ", ".join(f"{count} {name}" for name, count in sorted(types.items()))
    return [f"Form fields: {len(facts.form_fields)} ({kinds}); {flags}."]


def _numbering_lines(facts: Facts) -> list[str]:
    """Summarize the printed page numbers.

    Parameters
    ----------
    facts
        The measured facts.

    Returns
    -------
    list[str]
        One line per numbering range, or one saying none were found.
    """

    if not facts.page_numbering:
        return ["Printed page numbers: none found."]
    return [
        f"Printed page numbers ({numbering.style}) on pages "
        f"{numbering.first_page_index}-{numbering.last_page_index}: printed number = "
        f"page index {numbering.offset:+d} ({_count(numbering.pages_measured, 'page')} "
        "measured)."
        for numbering in facts.page_numbering
    ]


def _orientation_lines(pages: list[PageFacts]) -> list[str]:
    """Summarize which pages are turned, by rotation attribute and by measured text.

    Parameters
    ----------
    pages
        The page facts.

    Returns
    -------
    list[str]
        A line per measured angle other than 0, and one for rotation attributes.
    """

    lines = []
    for angle in (90, 180, 270):
        turned = [page.index for page in pages if page.orientation.dominant == angle]
        if turned:
            lines.append(
                f"Text runs {angle} degrees counterclockwise on pages "
                f"{_ranges(turned)}."
            )
    if not lines:
        lines.append("Text runs upright on every page with horizontal text.")
    for attribute in (90, 180, 270):
        rotated = [page.index for page in pages if page.rotation_attribute == attribute]
        if rotated:
            lines.append(
                f"Rotation attribute {attribute} degrees on pages {_ranges(rotated)}."
            )
    return lines


def _page_line(page: PageFacts) -> str:
    """Describe one page's facts on one line, for detailed logs.

    Parameters
    ----------
    page
        The page's facts.

    Returns
    -------
    str
        The page's text quality, orientation and direction.
    """

    orientation = page.orientation
    angle = "-" if orientation.dominant is None else str(orientation.dominant)
    sure = "" if orientation.confident else "?"
    return (
        f"page {page.index}: {page.text.chars} characters ({page.text.quality}), "
        f"orientation {angle}{sure}, direction {page.direction.inline}, "
        f"vertical {page.direction.vertical_share:.0%}"
    )


@cache
def _pydelity_version() -> str:
    """Return the installed pydelity's version.

    Returns
    -------
    str
        The version, read from the package metadata once.
    """

    return version("pydelity")


def _ranges(indexes: list[int]) -> str:
    """Write page indexes as ranges.

    Parameters
    ----------
    indexes
        Page indexes in increasing order.

    Returns
    -------
    str
        Such as ``0-3, 7, 9-10``.

    Examples
    --------
    >>> _ranges([0, 1, 2, 3, 7, 9, 10])
    '0-3, 7, 9-10'
    """

    parts = []
    start = previous = indexes[0]
    for index in [*indexes[1:], None]:
        if index is not None and index == previous + 1:
            previous = index
            continue
        parts.append(str(start) if start == previous else f"{start}-{previous}")
        if index is not None:
            start = previous = index
    return ", ".join(parts)


def _repeated_line_lines(facts: Facts) -> list[str]:
    """Summarize the repeated lines: how many, and the most frequent.

    Parameters
    ----------
    facts
        The measured facts.

    Returns
    -------
    list[str]
        The count, then the most frequent lines with their IDs.
    """

    if not facts.repeated_lines:
        return ["Repeated lines: none."]
    more = (
        " (more were found; only these are kept)"
        if facts.repeated_lines_truncated
        else ""
    )
    lines = [f"Repeated lines: {len(facts.repeated_lines)}{more}."]
    for line in facts.repeated_lines[:_REPEATED_LINES_NAMED]:
        quoted = line.text
        if len(quoted) > _QUOTED_CHARS:
            quoted = quoted[: _QUOTED_CHARS - 3] + "..."
        lines.append(
            f"{line.id} {json.dumps(quoted, ensure_ascii=False)} on "
            f"{_count(len(line.pages), 'page')}, "
            f"usually in the {line.band} band."
        )
    return lines


def _same_pages(facts: Facts, *, page_count: int) -> bool:
    """Check the count and order used to address pages in later requests.

    Parameters
    ----------
    facts
        The measured pages.
    page_count
        The count from the open PDF.

    Returns
    -------
    bool
        Whether each PDF page has measurements in its own position.
    """

    return len(facts.pages) == page_count and all(
        page.index == index for index, page in enumerate(facts.pages)
    )


def _same_survey_source(survey: PdfSurvey, *, facts: PdfFacts | None) -> bool:
    """Check that the survey used the current measurements of the same PDF.

    Parameters
    ----------
    survey
        The saved survey to check.
    facts
        The measurements for this PDF, if available.

    Returns
    -------
    bool
        Whether the identity, page order and measurements agree.
    """

    return (
        facts is not None
        and survey.inputs.facts_fingerprint == facts.fingerprint
        and survey.inputs.pdf_sha256 == facts.pdf.sha256
        and survey.inputs.pdf_bytes == facts.pdf.bytes
        and survey.inputs.page_count == facts.pdf.page_count
        and survey.facts == facts.facts
        and _same_pages(facts=survey.facts, page_count=facts.pdf.page_count)
    )


def _saved_facts(
    folder: OutputFolder, *, pdf: PdfInfo, save: bool
) -> tuple[Saved[PdfFacts], bool] | None:
    """Find current facts here or in the main folder, and say which one has them."""

    places = [False] if folder.folder == folder.root else [False, True]
    for shared in places:
        saved = folder.saved(FACTS_FILE_NAME, model_type=PdfFacts, shared=shared)
        if (
            saved is not None
            and folder.holds(FACTS_FILE_NAME, _basis(pdf.sha256), shared=shared)
            and _current_facts(digest=pdf.sha256, measured=saved.model)
            and saved.model.pdf.bytes == pdf.bytes
            and saved.model.pdf.page_count == pdf.page_count
        ):
            return saved, shared
    damage = folder.problem(FACTS_FILE_NAME, model_type=PdfFacts, shared=places[-1])
    if damage is not None:
        warn(
            f"{damage}; measuring the PDF again",
            code="damaged_output",
            details={"file": FACTS_FILE_NAME},
        )
        # New facts withdraw the survey, and measuring alone never reads it.
        if save and folder.damaged("pdf_survey.json"):
            warn(
                "The saved survey is damaged",
                code="damaged_output",
                details={"file": "pdf_survey.json"},
            )
    return None


def _structure_line(facts: Facts) -> list[str]:
    """Summarize the structure tags.

    Parameters
    ----------
    facts
        The measured facts.

    Returns
    -------
    list[str]
        One line, or none when the structure tree could not be read.
    """

    structure = facts.structure
    if structure is None:
        return []
    if not structure.tagged:
        return ["Structure tags: none."]
    capped = ", count capped" if structure.truncated else ""
    return [
        f"Structure tags: {structure.quality}, "
        f"{_count(structure.element_count, 'element')} covering "
        f"{_count(structure.pages_with_tagged_content, 'page')}{capped}."
    ]


def _text_lines(pages: list[PageFacts]) -> list[str]:
    """Summarize the text layer: pages without text and pages with garbled text.

    Parameters
    ----------
    pages
        The page facts.

    Returns
    -------
    list[str]
        One or two lines.
    """

    empty = [page.index for page in pages if page.text.quality == "none"]
    garbled = [page.index for page in pages if page.text.quality == "garbled"]
    lines = []
    if empty:
        lines.append(f"No text layer on pages {_ranges(empty)}.")
    else:
        lines.append("Every page has a text layer.")
    if garbled:
        lines.append(f"Garbled text on pages {_ranges(garbled)}.")
    return lines


def _unreadable_lines(facts: Facts) -> list[str]:
    """Name the facts that could not be read.

    Parameters
    ----------
    facts
        The measured facts.

    Returns
    -------
    list[str]
        One line per unreadable fact.
    """

    return [
        f"Could not read the {error.fact}: {error.message}"
        for error in facts.probe_errors
    ]


def current_facts(folder: OutputFolder, *, shared: bool = False) -> PdfFacts | None:
    """Return the folder's facts if they still hold.

    Parameters
    ----------
    folder
        The output folder.
    shared
        Whether to look in the main folder.

    Returns
    -------
    PdfFacts | None
        The facts, or None when they are missing or were measured another way.
    """

    saved = folder.saved(FACTS_FILE_NAME, model_type=PdfFacts, shared=shared)
    if (
        saved is not None
        and folder.holds(FACTS_FILE_NAME, _basis(folder.pdf_sha256), shared=shared)
        and _current_facts(digest=folder.pdf_sha256, measured=saved.model)
    ):
        return saved.model
    return None


def facts_digest(facts: PdfFacts) -> str:
    """Return the digest of what later steps read from the facts.

    Parameters
    ----------
    facts
        The measured facts.

    Returns
    -------
    str
        The ``sha256:`` digest. It ignores the PDF's name and when it was measured.
    """

    value = facts.model_dump(mode="json")
    return fingerprint(
        (
            value["fingerprint"],
            value["facts"],
            value["summary"],
            value["pdf"]["sha256"],
            value["pdf"]["bytes"],
            value["pdf"]["page_count"],
        )
    )


def facts_fingerprint(pdf_sha256: str) -> str:
    """Return the fingerprint of what the facts depend on.

    Parameters
    ----------
    pdf_sha256
        The PDF's SHA-256.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the snapshot, visibility rule,
        `PROBE_VERSION` and facts schema version.
    """

    return request_fingerprint(
        inputs={
            "pdf_sha256": pdf_sha256,
            "probe_version": PROBE_VERSION,
            "schema_version": FACTS_SCHEMA_VERSION,
        },
        prompt=None,
        visibility_sha256=_visibility_sha256(),
    )


async def measure_facts(
    *,
    folder: OutputFolder,
    overwrite: bool,
    pdf: PdfInfo,
    worker: PdfWorker,
    save: bool = True,
) -> PdfFacts:
    """Measure the PDF, or reuse its saved facts, and log the summary.

    A valid ``pdf_facts.json`` with a matching fingerprint is reused unless
    ``overwrite`` is set. A damaged one is measured again, with a warning. New facts
    are written atomically, unless ``save`` is false. Each fact the probe could not
    read gives a warning.

    Parameters
    ----------
    folder
        The output folder. It must exist when ``save`` is true.
    overwrite
        Whether to measure again even when the saved facts match.
    pdf
        The PDF, already opened and checked.
    worker
        The run's PDF worker, which keeps the page measurements for later steps.
    save
        Whether to write new facts to ``pdf_facts.json``. A cost estimate measures
        the PDF without writing anything.

    Returns
    -------
    PdfFacts
        The facts, as saved in ``pdf_facts.json`` or as they would be.

    Raises
    ------
    PdfError
        If the measured pages do not match the PDF's.
    """

    path = folder.folder / FACTS_FILE_NAME
    basis = _basis(pdf.sha256)
    saved = _saved_facts(folder, pdf=pdf, save=save)
    if saved is not None and not overwrite:
        facts_file, shared = saved
        result = facts_file.model
        if save and shared:
            folder.save(FACTS_FILE_NAME, basis, data=facts_file.data)
        elif save:
            folder.select({FACTS_FILE_NAME: basis})
        logger.info("Facts reused from {path}", path=path)
    else:
        facts = await worker.call(partial(probe_pdf, kept=worker.measurements))
        if not _same_pages(facts=facts, page_count=pdf.page_count):
            raise PdfError(
                "The measured pages do not match the opened PDF."
            )._for_display()
        result = PdfFacts(
            facts=facts,
            fingerprint=basis.key,
            measured_at=datetime.now(UTC),
            pdf=PdfIdentity(
                bytes=pdf.bytes,
                name=pdf.name,
                page_count=pdf.page_count,
                sha256=pdf.sha256,
            ),
            probe_version=PROBE_VERSION,
            pydelity_version=_pydelity_version(),
            schema_version=FACTS_SCHEMA_VERSION,
            summary=summarize(facts),
        )
        if save:
            if folder.can_share(FACTS_FILE_NAME):
                folder.save(FACTS_FILE_NAME, basis, data=result, shared=True)
            folder.save(FACTS_FILE_NAME, basis, data=result)
            logger.info("Facts measured and saved to {path}", path=path)
        else:
            logger.info("Facts measured, not saved")

    # The saved summary includes source lines for the survey request.
    for line in _text_lines(result.facts.pages):
        logger.info("  {line}", line=line)
    for error in result.facts.probe_errors:
        warn(
            f"Could not read the PDF's {error.fact}.",
            code="probe_unavailable",
            details={"fact": error.fact},
        )
    for page in result.facts.pages:
        logger.debug("  {page}", page=_page_line(page))
    return result


def range_facts(facts: Facts, *, first: int, last: int, lines_through: int) -> Facts:
    """Keep the facts a survey request about a range of pages is sent and checked with.

    Parameters
    ----------
    facts
        The measured facts of every page.
    first
        The range's first page (0-based).
    last
        The range's last page, inclusive.
    lines_through
        The last page whose repeated lines are kept: ``last`` for a request to the
        surveyor, or the last page of the answer a range the verifier reviews is cut
        from.

    Returns
    -------
    Facts
        The facts of the range's pages: its pages, its printed-number ranges cut to
        it, the bookmarks and form fields on its pages, and every repeated line found
        on pages 0 to ``lines_through``, with only those pages. The form, the
        structure tags and the facts that could not be read are kept as they are.
    """

    numbering = []
    for found in facts.page_numbering:
        start = max(found.first_page_index, first)
        end = min(found.last_page_index, last)
        if start <= end:
            numbering.append(
                found.model_copy(
                    update={
                        "first_page_index": start,
                        "last_page_index": end,
                        "pages_measured": min(found.pages_measured, end - start + 1),
                    }
                )
            )
    lines = []
    for line in facts.repeated_lines:
        pages = [page for page in line.pages if page <= lines_through]
        if pages:
            lines.append(line.model_copy(update={"pages": pages}))
    return facts.model_copy(
        update={
            "bookmarks": None
            if facts.bookmarks is None
            else [
                bookmark
                for bookmark in facts.bookmarks
                if bookmark.page_index is not None
                and first <= bookmark.page_index <= last
            ],
            "form_fields": None
            if facts.form_fields is None
            else [
                form_field
                for form_field in facts.form_fields
                if first <= form_field.page_index <= last
            ],
            "page_numbering": numbering,
            "pages": [page for page in facts.pages if first <= page.index <= last],
            "repeated_lines": lines,
        }
    )


def summarize(facts: Facts) -> list[str]:
    """Describe the facts as plain-text lines.

    The survey request and the report's facts section use these lines. They
    include source text, so the log uses separate counts and page locations.
    `range_facts` supplies the facts for a request about a page range.

    Parameters
    ----------
    facts
        The measured facts.

    Returns
    -------
    list[str]
        The summary lines.
    """

    pages = facts.pages
    last = f" (indexes {pages[0].index}-{pages[-1].index})" if pages else ""
    return [
        f"{_count(len(pages), 'page')}{last}; page indexes start at 0.",
        *_text_lines(pages),
        *_direction_lines(pages),
        *_orientation_lines(pages),
        *_numbering_lines(facts),
        *_repeated_line_lines(facts),
        *_bookmarks_line(facts),
        *_form_line(facts),
        *_structure_line(facts),
        *_unreadable_lines(facts),
    ]
