"""A page's text layer, and the form text is compared in.

The text layer is the text a PDF stores for a page. The models read the page image.
Of the stored text, a page request carries the page's repeated lines and its form
fields' values, as hints the image overrides. With the spelling guide on, a page
whose text layer is readable also sends its stored lines, cleaned of unreadable
characters, as a spelling guide. With the verifier on, its request also quotes the
stored lines that a text difference is about. Page extraction's text
hints compare the text layer's lines with the items' text to find text the answer
dropped or added. Each line is read with its box on the upright image's grid. A line
whose text and box equal a line already read on the page is read once, since some
PDFs store one printed line twice. The text layer also shows where the page furniture
the survey found sits on the page, from the stored text alone, so the furniture hint
compares boxes rather than text. Read with it, the page's image placements show where
its pictures sit, so a hint can list a picture inside a table that no figure item
holds. A hint difference never sends an answer back.

Text is compared as overlapping runs of three characters, after Unicode NFKC
normalization and case folding, keeping only letters, marks and digits. Spaces,
punctuation and line breaks drop out, so scripts written without spaces between words
compare the same way as others, and no word list or tokenizer is needed.
"""

# Standard Library
import unicodedata

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, NamedTuple

# Third Party Library
import pymupdf

# Package Library
from pydelity.extracting.rendering import points_box_to_grid
from pydelity.extracting.schemas import PageContext
from pydelity.surveying.probe import line_boxes
from pydelity.utils.pdf import TEXT_FLAGS
from pydelity.utils.text import normalize_line

# The Unicode categories kept for comparison: letters, marks and numbers.
_KEPT_CATEGORIES = ("L", "M", "N")

# The shorter side, in points on the displayed page, an image placement needs to
# count as a picture. Smaller images are taken as icons, bullets, checkboxes or parts
# of a larger picture.
_MIN_IMAGE_SIDE = 18

# How far apart, in line thicknesses, two pieces of text along one writing direction
# may be and still count as one line.
_MAX_GAP_THICKNESSES = 2

# The presentation-form blocks: ligatures and shaped letters of Latin, Armenian, Hebrew
# and Arabic (U+FB00 to U+FDFF), and shaped Arabic letters (U+FE70 to U+FEFF).
_PRESENTATION_FORMS = (range(0xFB00, 0xFE00), range(0xFE70, 0xFF00))

# The character a PDF's text gives for a glyph with no known character.
_REPLACEMENT = "�"

# The Unicode categories the survey counts as unreadable besides `_REPLACEMENT`:
# control, unassigned and private-use characters.
_UNREADABLE_CATEGORIES = frozenset({"Cc", "Cn", "Co"})


def _continues(previous: dict[str, Any], line: dict[str, Any]) -> bool:
    """Tell whether a stored line continues the one before it along its direction.

    PyMuPDF can store one visual line as several lines: each character of a column
    of vertical text, or the pieces of a horizontal line with gaps in it. A piece
    continues the line before it when both run the same way, they line up across
    the direction, and the gap between them along it is at most
    `_MAX_GAP_THICKNESSES` line thicknesses.

    Parameters
    ----------
    previous
        The line before, from ``page.get_text("dict")``.
    line
        The line after it.

    Returns
    -------
    bool
        Whether the two are pieces of one line.
    """

    direction = tuple(round(value) for value in line["dir"])
    if direction != tuple(round(value) for value in previous["dir"]):
        return False
    px0, py0, px1, py1 = previous["bbox"]
    x0, y0, x1, y1 = line["bbox"]
    if direction[0] != 0:
        thickness = min(py1 - py0, y1 - y0)
        overlap = min(py1, y1) - max(py0, y0)
        gap = x0 - px1 if direction[0] > 0 else px0 - x1
    else:
        thickness = min(px1 - px0, x1 - x0)
        overlap = min(px1, x1) - max(px0, x0)
        gap = y0 - py1 if direction[1] > 0 else py0 - y1
    return (
        thickness > 0
        and overlap > thickness / 2
        and -thickness / 2 <= gap <= _MAX_GAP_THICKNESSES * thickness
    )


def _guide_line(text: str) -> str:
    r"""Write a stored line in the form the spelling guide sends it.

    Parameters
    ----------
    text
        The stored line's text.

    Returns
    -------
    str
        The text without the characters the survey counts as unreadable, and with
        each presentation-form character in its NFKC form. Whitespace is kept.

    Examples
    --------
    A ligature is written as its letters, and a control character and a
    replacement character are left out:

    >>> _guide_line("\ufb01nal cost\ufffd\u0007")
    'final cost'
    """

    kept = []
    for char in text:
        if not char.isspace() and (
            char == _REPLACEMENT or unicodedata.category(char) in _UNREADABLE_CATEGORIES
        ):
            continue
        presentation = any(ord(char) in block for block in _PRESENTATION_FORMS)
        kept.append(unicodedata.normalize("NFKC", char) if presentation else char)
    return "".join(kept)


def _joined_lines(lines: Sequence[dict[str, Any]]) -> list[tuple[str, pymupdf.Rect]]:
    """Join the stored lines of one block that are pieces of one visual line.

    Parameters
    ----------
    lines
        A block's lines, from ``page.get_text("dict")``, in stored order.

    Returns
    -------
    list[tuple[str, pymupdf.Rect]]
        Each visual line's text, and the box that holds all its pieces on the
        unrotated page.
    """

    joined: list[tuple[str, pymupdf.Rect]] = []
    previous = None
    for line in lines:
        text = "".join(span["text"] for span in line["spans"])
        rect = pymupdf.Rect(line["bbox"])
        if previous is not None and joined and _continues(previous, line):
            joined_text, joined_rect = joined[-1]
            joined[-1] = (joined_text + text, joined_rect | rect)
        else:
            joined.append((text, rect))
        previous = line
    return joined


class StoredLine(NamedTuple):
    """A line of a page's text layer, with where it sits."""

    text: str
    """The line's text, its spans joined."""

    box: tuple[int, int, int, int]
    """The line's box on the upright image's grid, as ``(x0, y0, x1, y1)``."""


@dataclass(frozen=True)
class PageText:
    """What a page's text layer gives the hints."""

    furniture: Mapping[str, tuple[tuple[int, ...], ...]]
    """Where the page furniture the survey found sits on the upright image's grid:
    the box of each line that holds it, by repeated line ID. A furniture line the
    page's stored text does not hold is absent."""

    images: tuple[tuple[int, ...], ...]
    """The box on the upright image's grid of each image the page places, inline
    images included, whose shorter side is at least 18 points on the displayed
    page."""

    lines: tuple[StoredLine, ...]
    """The page's text-layer lines with their grid boxes, from `read_lines`."""


def comparison_form(text: str) -> str:
    """Write text in the form it is compared in.

    Parameters
    ----------
    text
        The text as printed or stored.

    Returns
    -------
    str
        The text NFKC-normalized and case-folded, with only its letters, marks and
        digits (Unicode categories L, M and N).

    Examples
    --------
    >>> comparison_form("Section 3 \u2014 Notes (draft)")
    'section3notesdraft'
    """

    folded = unicodedata.normalize("NFKC", text).casefold()
    return "".join(
        char
        for char in folded
        if unicodedata.category(char).startswith(_KEPT_CATEGORIES)
    )


def guide_lines(page_text: PageText, *, context: PageContext) -> list[str]:
    """Write the stored lines a page's requests send as its spelling guide.

    The guide applies to a page when ``advanced.extraction.spelling_guide`` is on and
    the page's text layer is readable, that is when ``text_quality`` is ``good``.
    Each line leaves out the characters the survey counts as unreadable: control,
    private-use and unassigned characters, and U+FFFD. Characters of the
    presentation-form blocks, such as ligatures and shaped Arabic letters, are
    written in their NFKC form, so an answer never copies them from the guide. A line
    left with only whitespace is dropped.

    Parameters
    ----------
    page_text
        The page's text layer.
    context
        The page's context: the setting and the text layer's quality.

    Returns
    -------
    list[str]
        The lines in the order the PDF stores them; empty when the guide does not
        apply to the page.
    """

    if not context.spelling_guide or context.text_quality != "good":
        return []
    lines = (_guide_line(line.text) for line in page_text.lines)
    return [line for line in lines if line.strip()]


def read_lines(document: pymupdf.Document, *, context: PageContext) -> list[StoredLine]:
    """Read a page's text-layer lines, in the order the PDF stores them.

    Pieces of one visual line that the PDF stores apart, such as each character of
    a column of vertical text, are joined into one line. A line whose text and grid
    box equal those of a line already read on the page is left out, so a line the
    PDF stores twice in one place counts once. The same text in another place is
    kept. Run it on the PyMuPDF worker
    (`pydelity.extracting.rendering.PdfWorker.call`).

    Parameters
    ----------
    document
        The open PDF.
    context
        The page's context: its index, size and rotation.

    Returns
    -------
    list[StoredLine]
        Each line's text, its spans joined, with its box on the upright image's
        grid, without lines that are only whitespace.
    """

    page = document[context.page_index]
    lines: list[StoredLine] = []
    seen: set[StoredLine] = set()
    for block in page.get_text("dict", flags=TEXT_FLAGS)["blocks"]:
        for text, rect in _joined_lines(block.get("lines", [])):
            if not text.strip():
                continue
            # PyMuPDF gives the box on the unrotated page.
            displayed = rect * page.rotation_matrix
            x0, y0, x1, y1 = points_box_to_grid(
                [displayed.x0, displayed.y0, displayed.x1, displayed.y1],
                height_pt=context.height_pt,
                rotation=context.rotation,
                width_pt=context.width_pt,
            )
            line = StoredLine(box=(x0, y0, x1, y1), text=text)
            if line not in seen:
                seen.add(line)
                lines.append(line)
    return lines


def read_page_text(document: pymupdf.Document, *, context: PageContext) -> PageText:
    """Read a page's text-layer lines and find where its page furniture and images sit.

    Each line the survey classed as page furniture is looked for among the page's
    lines as the survey's probe reads them, by the same normalized form, so stored
    text is only ever matched with stored text. Each image placement whose shorter
    side is at least 18 points is kept. Run it on the PyMuPDF worker
    (`pydelity.extracting.rendering.PdfWorker.call`).

    Parameters
    ----------
    document
        The open PDF.
    context
        The page's context: its index, size, rotation and repeated lines.

    Returns
    -------
    PageText
        The page's lines and the grid boxes of its furniture lines and of its
        images.
    """

    wanted = {
        line.normalized: line.id
        for line in context.repeated_lines
        if line.use == "artifact" and line.normalized
    }
    page = document[context.page_index]
    furniture: defaultdict[str, list[tuple[int, ...]]] = defaultdict(list)
    if wanted:
        for text, rect in line_boxes(page):
            line_id = wanted.get(normalize_line(text))
            if line_id is not None:
                box = points_box_to_grid(
                    [rect.x0, rect.y0, rect.x1, rect.y1],
                    height_pt=context.height_pt,
                    rotation=context.rotation,
                    width_pt=context.width_pt,
                )
                furniture[line_id].append(tuple(box))
    images = []
    for info in page.get_image_info():
        # PyMuPDF gives the box on the unrotated page.
        rect = pymupdf.Rect(info["bbox"]) * page.rotation_matrix
        if rect.is_empty or min(rect.width, rect.height) < _MIN_IMAGE_SIDE:
            continue
        box = points_box_to_grid(
            [rect.x0, rect.y0, rect.x1, rect.y1],
            height_pt=context.height_pt,
            rotation=context.rotation,
            width_pt=context.width_pt,
        )
        images.append(tuple(box))
    return PageText(
        furniture={line_id: tuple(boxes) for line_id, boxes in furniture.items()},
        images=tuple(images),
        lines=tuple(read_lines(document, context=context)),
    )


def trigrams(form: str) -> Counter[str]:
    """Count the runs of three characters in text already in comparison form.

    Parameters
    ----------
    form
        Text from `comparison_form`.

    Returns
    -------
    Counter[str]
        Each run of three consecutive characters, with how often it occurs; empty
        for text shorter than three characters.

    Examples
    --------
    >>> sorted(trigrams("abcab").items())
    [('abc', 1), ('bca', 1), ('cab', 1)]
    """

    return Counter(form[start : start + 3] for start in range(len(form) - 2))
