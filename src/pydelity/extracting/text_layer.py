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

On a page whose text layer is readable, the text layer is read a second time for its
styles, so two more hints can compare them with the answer's. They are compared only
when most of the page's characters are drawn on the page. OCR tools write a scan's
text invisibly over the page image, with no styles, and a scan has no drawn fills, so
an OCR'd page gets neither hint. A line's characters are bold or italic as their font
is, and colored when their color is not like the page's main text color. PyMuPDF
also marks characters it finds a drawn line under or through, but table rules, box
edges and dashed leaders get those marks too, and some underlines, such as thin
filled rectangles, get none. A character counts as underlined or struck through only
when a thin drawn line under it, or through it, ends within two points of the ends of
the text it runs along, and either PyMuPDF marks the character so or nothing else is
drawn at the line's ends. The page's drawings also give its fills, from the filled
shapes that do not cover nearly the whole page. A shape that is white or the color of
the page's background is no fill, but it still hides what is drawn behind it, so a
white box drawn on a grey box has no fill.
"""

# Standard Library
import math
import unicodedata

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, NamedTuple

# Third Party Library
import pymupdf

# Package Library
from pydelity.extracting.rendering import points_box_to_grid
from pydelity.extracting.schemas import PageContext
from pydelity.styles import StyleRun, colors_alike, normalize_runs
from pydelity.surveying.probe import line_boxes
from pydelity.utils.text import normalize_line
from pydelity.utils.visibility import (
    PageMeasurements,
    _visible_graphics,
    visible_blocks,
)

# The share of a page's area a filled shape must cover to be taken as the page's
# background rather than a fill.
_BACKGROUND_SHARE = 0.9

# PyMuPDF's marks for a character drawn on the page, filled or stroked. OCR tools
# write a scan's text invisibly over the page image, so its characters have neither.
_DRAWN = pymupdf.mupdf.FZ_STEXT_FILLED | pymupdf.mupdf.FZ_STEXT_STROKED

# The Unicode categories kept for comparison: letters, marks and numbers.
_KEPT_CATEGORIES = ("L", "M", "N")

# How far, in points, a drawn line's ends may lie from the ends of the text it runs
# along for it to count as that text's underline or strikethrough. A table rule or a
# box edge usually runs well past its text.
_LINE_END_REACH = 2

# The thickest a drawn shape may be, in points, to count as a line under or through
# text rather than a fill.
_LINE_THICKNESS = 2.5

# How far, in points, the end of another drawn segment or the corner of another shape
# may lie from either end of a drawn line before the line no longer counts as drawn
# alone. A table rule or a box edge meets other drawings at its ends.
_LONE_END_REACH = 1.5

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

# Where a drawn line must sit to count as a strikethrough: how far below the
# baseline, in font sizes, from the first value to the second. A negative value is
# above the baseline.
_STRIKETHROUGH_BAND = (-0.6, -0.1)

# PyMuPDF's mark on a span that it finds a drawn line through.
_STRUCK = pymupdf.mupdf.FZ_STEXT_STRIKEOUT

# Where a drawn line must sit to count as an underline, in the same measure.
_UNDERLINE_BAND = (-0.1, 0.4)

# PyMuPDF's mark on a span that it finds a drawn line under.
_UNDERLINED = pymupdf.mupdf.FZ_STEXT_UNDERLINE

# The Unicode categories the survey counts as unreadable besides `_REPLACEMENT`:
# control, unassigned and private-use characters.
_UNREADABLE_CATEGORIES = frozenset({"Cc", "Cn", "Co"})

# White, which is never a fill.
_WHITE = "#ffffff"


class _Style(NamedTuple):
    """The style of one character of the text layer."""

    bold: bool
    """Whether the character's font is bold."""

    color: str | None
    """The character's color as ``#rrggbb`` when it is not like the page's main text
    color, else ``None``."""

    italic: bool
    """Whether the character's font is italic."""

    strikethrough: bool
    """Whether a drawn line strikes the character through."""

    underline: bool
    """Whether a drawn line underlines the character."""


def _clear_of_controls(rect: pymupdf.Rect, *, controls: Sequence[pymupdf.Rect]) -> bool:
    """Exclude uncertain marks, including horizontal strokes with zero height."""

    return all(
        rect.x1 < box.x0 or rect.x0 > box.x1 or rect.y1 < box.y0 or rect.y0 > box.y1
        for box in controls
    )


def _color(values: Sequence[float] | None) -> str | None:
    """Write a drawing's color as ``#rrggbb``.

    Parameters
    ----------
    values
        The color as PyMuPDF gives it: one gray value or three RGB values, each from 0
        to 1, or ``None``.

    Returns
    -------
    str | None
        The color, or ``None`` for no color or a color with another number of values.

    Examples
    --------
    >>> _color((1.0, 0.5, 0.0)), _color((0.2,)), _color(None)
    ('#ff8000', '#333333', None)
    """

    if not values or len(values) not in {1, 3}:
        return None
    channels = tuple(values) * 3 if len(values) == 1 else tuple(values)
    return "#" + "".join(f"{round(value * 255):02x}" for value in channels)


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


def _alone(
    ends: Sequence[tuple[float, float]],
    *,
    own: int,
    points: Sequence[tuple[float, float, int]],
    xs: Sequence[float],
) -> bool:
    """Tell whether nothing else is drawn at the ends of a drawn line.

    Parameters
    ----------
    ends
        The line's two ends, as x and y on the unrotated page, in points.
    own
        The number of the drawn item the line is, whose own points are left out.
    points
        Every drawn segment end and shape corner on the page, as x, y and the number
        of its item, sorted by x.
    xs
        The x of each of ``points``, in the same order.

    Returns
    -------
    bool
        Whether no point of another item lies within `_LONE_END_REACH` points of
        either end.
    """

    for x, y in ends:
        first = bisect_left(xs, x - _LONE_END_REACH)
        last = bisect_right(xs, x + _LONE_END_REACH)
        for point_x, point_y, item in points[first:last]:
            near = math.hypot(point_x - x, point_y - y) <= _LONE_END_REACH
            if item != own and near:
                return False
    return True


def _drawn_lines(
    drawings: Iterable[dict[str, Any]],
) -> list[tuple[float, float, float, bool]]:
    """Find the thin lines drawn across a page, which can underline or strike text.

    A line counts when it is a stroked segment whose ends differ in height by at most
    `_LINE_THICKNESS` points, or a rectangle or four-sided shape at most that high and
    wider than it is high. A line is drawn alone when no end of another drawn segment
    or curve and no corner of another rectangle or four-sided shape lies within
    `_LONE_END_REACH` points of either of its ends.

    Parameters
    ----------
    drawings
        The page's drawings, from ``page.get_drawings()``.

    Returns
    -------
    list[tuple[float, float, float, bool]]
        Each line's left end, right end and height on the unrotated page, in points,
        and whether it is drawn alone.
    """

    found = []
    points = []
    items = (item for drawing in drawings for item in drawing["items"])
    for number, item in enumerate(items):
        if item[0] == "l":
            start, end = item[1], item[2]
            points += [(start.x, start.y, number), (end.x, end.y, number)]
            if abs(start.y - end.y) <= _LINE_THICKNESS:
                xs = sorted((start.x, end.x))
                found.append((xs[0], xs[1], (start.y + end.y) / 2, number))
        elif item[0] == "c":
            points += [(item[1].x, item[1].y, number), (item[4].x, item[4].y, number)]
        elif item[0] in {"qu", "re"}:
            corners = item[1] if item[0] == "qu" else item[1].quad
            points += [(corner.x, corner.y, number) for corner in corners]
            rect = corners.rect
            if rect.height <= _LINE_THICKNESS and rect.width > rect.height:
                found.append((rect.x0, rect.x1, (rect.y0 + rect.y1) / 2, number))
    points.sort()
    xs = [x for x, _, _ in points]
    return [
        (
            left,
            right,
            y,
            _alone(((left, y), (right, y)), own=number, points=points, xs=xs),
        )
        for left, right, y, number in found
    ]


def _fills(
    drawings: Iterable[dict[str, Any]], *, context: PageContext, page: pymupdf.Page
) -> list["DrawnFill"]:
    """Find the shapes filled behind a page's text and boxes, and their colors.

    A filled shape counts unless it is thinner than `_LINE_THICKNESS`, which makes it
    a line, or covers at least `_BACKGROUND_SHARE` of the page, which makes its color
    one of the page's backgrounds. A shape that is white or the color of a background
    is kept with no color, since it hides what is drawn behind it but is no fill.

    Parameters
    ----------
    drawings
        The page's drawings, from ``page.get_drawings()``.
    context
        The page's context: its size and rotation.
    page
        The page.

    Returns
    -------
    list[DrawnFill]
        Each shape, in the order the page draws them.
    """

    page_area = page.rect.get_area()
    backgrounds = {_WHITE}
    shapes = []
    for drawing in drawings:
        color = _color(drawing.get("fill"))
        rect = drawing["rect"]
        if (
            color is None
            or drawing.get("fill_opacity") == 0
            or min(rect.width, rect.height) <= _LINE_THICKNESS
        ):
            continue
        if rect.get_area() >= _BACKGROUND_SHARE * page_area:
            backgrounds.add(color)
        else:
            shapes.append((rect, color))
    return [
        DrawnFill(
            box=_grid_box(rect, context=context, page=page),
            color=None if color in backgrounds else color,
        )
        for rect, color in shapes
    ]


def _graphics(
    page: pymupdf.Page, *, kept: PageMeasurements, measured: bool
) -> tuple[list[pymupdf.Rect], list[dict[str, Any]]]:
    """Use only placements and drawings backed by displayed paint."""

    images = [pymupdf.Rect(info["bbox"]) for info in page.get_image_info()]
    drawings = page.get_drawings() if measured else []
    if not images and not drawings:
        return [], []

    # Drawings carry a paint sequence number. Images have only a placement,
    # so count the displayed operations at that position.
    controls, paint = _visible_graphics(page, kept=kept)
    placements = set(images)
    return [
        rect
        for kind, rect in paint.values()
        if kind in {"fill-image", "fill-imgmask"}
        and rect in placements
        and _clear_of_controls(rect, controls=controls)
    ], [
        drawing
        for drawing in drawings
        if drawing["seqno"] in paint
        and paint[drawing["seqno"]][0] in {"fill-path", "stroke-path"}
        and _clear_of_controls(drawing["rect"], controls=controls)
    ]


def _grid_box(
    rect: pymupdf.Rect, *, context: PageContext, page: pymupdf.Page
) -> tuple[int, int, int, int]:
    """Place a box from the unrotated page on the upright image's grid.

    Parameters
    ----------
    rect
        The box on the unrotated page, in points, as PyMuPDF gives it.
    context
        The page's context: its size and rotation.
    page
        The page.

    Returns
    -------
    tuple[int, int, int, int]
        The box on the grid, as ``(x0, y0, x1, y1)``.
    """

    displayed = rect * page.rotation_matrix
    x0, y0, x1, y1 = points_box_to_grid(
        [displayed.x0, displayed.y0, displayed.x1, displayed.y1],
        height_pt=context.height_pt,
        rotation=context.rotation,
        width_pt=context.width_pt,
    )
    return (x0, y0, x1, y1)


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


def _line_styles(
    line: dict[str, Any],
    *,
    drawn: Sequence[tuple[float, float, float, bool]],
    main: str,
) -> tuple[str, list[_Style]]:
    """Read a stored line's text and the style of each of its characters.

    A character is underlined or struck through only when `_ruled_chars` finds a
    drawn line under it or through it, which it looks for only on lines that run left
    to right on the unrotated page.

    Parameters
    ----------
    line
        The line, from ``page.get_text("rawdict")`` read with style collection enabled.
    drawn
        The page's drawn lines, from `_drawn_lines`.
    main
        The page's main text color, from `_main_color`.

    Returns
    -------
    tuple[str, list[_Style]]
        The line's text and one style for each of its code points.
    """

    chars = [(char, span) for span in line["spans"] for char in span["chars"]]
    across = tuple(round(value) for value in line["dir"]) == (1, 0)
    x0, y0, x1, y1 = line["bbox"]
    height = y1 - y0
    near = [
        (left, right, y, alone)
        for left, right, y, alone in drawn
        if across and y0 - height <= y <= y1 + height and left < x1 and right > x0
    ]
    underlined = _ruled_chars(chars, band=_UNDERLINE_BAND, drawn=near, mark=_UNDERLINED)
    struck = _ruled_chars(chars, band=_STRIKETHROUGH_BAND, drawn=near, mark=_STRUCK)
    styles: list[_Style] = []
    for index, (char, span) in enumerate(chars):
        color = f"#{span['color']:06x}"
        style = _Style(
            bold=bool(span["flags"] & pymupdf.TEXT_FONT_BOLD),
            color=None if colors_alike(color, main) else color,
            italic=bool(span["flags"] & pymupdf.TEXT_FONT_ITALIC),
            strikethrough=index in struck,
            underline=index in underlined,
        )
        styles += [style] * len(char["c"])
    return "".join(char["c"] for char, _ in chars), styles


def _main_color(blocks: Iterable[dict[str, Any]]) -> str:
    """Find a page's main text color, the color of most of its characters.

    Parameters
    ----------
    blocks
        The page's text blocks, from ``page.get_text("rawdict")``.

    Returns
    -------
    str
        The color of the most characters that are not whitespace, as ``#rrggbb``;
        black for a page with none.
    """

    counts: Counter[int] = Counter()
    for block in blocks:
        for line in block.get("lines", []):
            for span in line["spans"]:
                counts[span["color"]] += sum(
                    not char["c"].isspace() for char in span["chars"]
                )
    color = counts.most_common(1)[0][0] if counts.total() else 0
    return f"#{color:06x}"


def _mostly_drawn(blocks: Iterable[dict[str, Any]]) -> bool:
    """Tell whether most of a page's characters are drawn on the page.

    A born-digital page draws its text. A scan with an OCR text layer has its text
    written invisibly over the page image, so PyMuPDF marks none of it as drawn.

    Parameters
    ----------
    blocks
        The page's text blocks, from ``page.get_text("rawdict")`` read with
        style collection enabled, which gives each span's marks in ``char_flags``.

    Returns
    -------
    bool
        Whether more than half of the characters that are not whitespace are in spans
        PyMuPDF marks as filled or stroked; ``False`` for a page with none.
    """

    drawn = total = 0
    for block in blocks:
        for line in block.get("lines", []):
            for span in line["spans"]:
                count = sum(not char["c"].isspace() for char in span["chars"])
                total += count
                if span["char_flags"] & _DRAWN:
                    drawn += count
    return drawn > total / 2


def _ruled_chars(
    chars: Sequence[tuple[dict[str, Any], dict[str, Any]]],
    *,
    band: tuple[float, float],
    drawn: Iterable[tuple[float, float, float, bool]],
    mark: int,
) -> set[int]:
    """Find the characters of a line that a drawn line underlines or strikes through.

    A drawn line runs along the characters of the line whose centers lie between its
    ends, leaving out whitespace. It counts only when each of its ends lies within
    `_LINE_END_REACH` points of the ends of those characters. Then each character
    from the first of them to the last, whitespace between them included, whose
    baseline puts the drawn line inside the band is ruled, when PyMuPDF marked its
    span or the drawn line is drawn alone. PyMuPDF leaves some underlines unmarked,
    such as thin filled rectangles.

    Parameters
    ----------
    chars
        The line's characters, each with its span, from ``page.get_text("rawdict")``.
    band
        Where the drawn line must sit, as `_UNDERLINE_BAND` or `_STRIKETHROUGH_BAND`
        give it.
    drawn
        The drawn lines near the line, from `_drawn_lines`.
    mark
        PyMuPDF's mark for the style, `_UNDERLINED` or `_STRUCK`.

    Returns
    -------
    set[int]
        The positions in ``chars`` of the ruled characters.
    """

    ruled = set()
    for left, right, y, alone in drawn:
        along = [
            index
            for index, (char, _) in enumerate(chars)
            if not char["c"].isspace()
            and left <= (char["bbox"][0] + char["bbox"][2]) / 2 <= right
        ]
        if not along:
            continue
        start = min(chars[index][0]["bbox"][0] for index in along)
        end = max(chars[index][0]["bbox"][2] for index in along)
        if abs(start - left) > _LINE_END_REACH or abs(end - right) > _LINE_END_REACH:
            continue
        for index in range(along[0], along[-1] + 1):
            span = chars[index][1]
            if (alone or span["char_flags"] & mark) and span["size"] > 0:
                below = (y - span["origin"][1]) / span["size"]
                if band[0] <= below <= band[1]:
                    ruled.add(index)
    return ruled


def _style_runs(styles: Sequence[_Style]) -> tuple[StyleRun, ...]:
    """Turn the styles of a line's code points into the line's runs.

    Parameters
    ----------
    styles
        One style for each code point of the line.

    Returns
    -------
    tuple[StyleRun, ...]
        The runs, in the form `pydelity.styles.normalize_runs` gives.
    """

    return tuple(
        normalize_runs(
            StyleRun(**style._asdict(), end=index + 1, start=index)
            for index, style in enumerate(styles)
            if any(style)
        )
    )


def _styled_lines(
    blocks: Sequence[dict[str, Any]],
    *,
    context: PageContext,
    drawings: Iterable[dict[str, Any]],
    page: pymupdf.Page,
) -> list["StyledLine"]:
    """Read a page's text-layer lines with their styles, as `read_lines` reads lines.

    Parameters
    ----------
    blocks
        The page's text blocks, from ``page.get_text("rawdict")`` read with
        style collection enabled.
    context
        The page's context: its size and rotation.
    drawings
        The page's drawings, from ``page.get_drawings()``.
    page
        The page.

    Returns
    -------
    list[StyledLine]
        Each line's text, grid box and runs, in the order the PDF stores them,
        without lines that are only whitespace, and with a line whose text and grid
        box equal those of a line already read left out.
    """

    main = _main_color(blocks)
    drawn = _drawn_lines(drawings)
    lines: list[StyledLine] = []
    seen: set[tuple[str, tuple[int, int, int, int]]] = set()
    for block in blocks:
        for pieces in _visual_lines(block.get("lines", [])):
            text, styles = "", []
            for piece in pieces:
                piece_text, piece_styles = _line_styles(piece, drawn=drawn, main=main)
                text += piece_text
                styles += piece_styles
            box = _grid_box(_union(pieces), context=context, page=page)
            if text.strip() and (text, box) not in seen:
                seen.add((text, box))
                lines.append(StyledLine(box=box, runs=_style_runs(styles), text=text))
    return lines


def _union(lines: Iterable[dict[str, Any]]) -> pymupdf.Rect:
    """Find the box that holds the boxes of some stored lines.

    Parameters
    ----------
    lines
        The lines, at least one, from ``page.get_text``.

    Returns
    -------
    pymupdf.Rect
        The box on the unrotated page.
    """

    first, *rest = (pymupdf.Rect(line["bbox"]) for line in lines)
    for rect in rest:
        first |= rect
    return first


def _visual_lines(lines: Sequence[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Group the stored lines of one block that are pieces of one visual line.

    Parameters
    ----------
    lines
        A block's lines, from ``page.get_text``, in stored order.

    Returns
    -------
    list[list[dict[str, Any]]]
        Each visual line's pieces, in stored order.
    """

    groups: list[list[dict[str, Any]]] = []
    for line in lines:
        if groups and _continues(groups[-1][-1], line):
            groups[-1].append(line)
        else:
            groups.append([line])
    return groups


class DrawnFill(NamedTuple):
    """A shape filled behind part of a page, from the page's drawings."""

    box: tuple[int, int, int, int]
    """The filled shape's box on the upright image's grid, as ``(x0, y0, x1, y1)``."""

    color: str | None
    """The fill's color, as ``#rrggbb``, or ``None`` for a shape that is white or the
    color of the page's background, which is no fill."""


class StoredLine(NamedTuple):
    """A line of a page's text layer, with where it sits."""

    text: str
    """The line's text, its spans joined."""

    box: tuple[int, int, int, int]
    """The line's box on the upright image's grid, as ``(x0, y0, x1, y1)``."""


class StyledLine(NamedTuple):
    """A line of a page's text layer, with where it sits and its styles."""

    box: tuple[int, int, int, int]
    """The line's box on the upright image's grid, as ``(x0, y0, x1, y1)``."""

    runs: tuple[StyleRun, ...]
    """The line's style runs, with offsets into ``text``."""

    text: str
    """The line's text, its characters joined."""


@dataclass(frozen=True)
class PageText:
    """What a page's text layer gives the hints."""

    fills: tuple[DrawnFill, ...]
    """The shapes filled behind the page's text and boxes, from its drawings; empty
    unless the page was measured (``measured``)."""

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

    measured: bool
    """Whether the page's styles and fills were measured. They are when the run
    extracts styles and fills, the page's text layer is readable and most of its
    characters are drawn on the page. A scan with an OCR text layer has its text
    written invisibly, so it is not measured."""

    styled_lines: tuple[StyledLine, ...]
    """The page's text-layer lines with their grid boxes and styles, read apart from
    ``lines``; empty unless the page was measured (``measured``)."""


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


def read_lines(
    document: pymupdf.Document,
    *,
    context: PageContext,
    kept: PageMeasurements | None = None,
) -> list[StoredLine]:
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
    kept
        The page measurements to share, or ``None`` to measure the page now.

    Returns
    -------
    list[StoredLine]
        Each line's text, its spans joined, with its box on the upright image's
        grid, without lines that are only whitespace.
    """

    page = document[context.page_index]
    lines: list[StoredLine] = []
    seen: set[StoredLine] = set()
    for block in (kept or PageMeasurements()).lines(page):
        for pieces in _visual_lines(block.get("lines", [])):
            text = "".join(span["text"] for piece in pieces for span in piece["spans"])
            if not text.strip():
                continue
            box = _grid_box(_union(pieces), context=context, page=page)
            line = StoredLine(box=box, text=text)
            if line not in seen:
                seen.add(line)
                lines.append(line)
    return lines


def read_page_text(
    document: pymupdf.Document,
    *,
    context: PageContext,
    kept: PageMeasurements | None = None,
) -> PageText:
    """Read a page's text-layer lines and find where its page furniture and images sit.

    Each line the survey classed as page furniture is looked for among the page's
    lines as the survey's probe reads them, by the same normalized form, so stored
    text is only ever matched with stored text. Each image placement whose shorter
    side is at least 18 points is kept. When the run extracts styles and fills and
    the page's text layer is readable, that is when ``text_quality`` is ``good``, its
    lines are read again with their styles. When most of the page's characters are
    drawn on the page, those styled lines are kept and the page's drawings give its
    fills. A scan with an OCR text layer has its text written invisibly, so it keeps
    neither. Run it on the PyMuPDF worker
    (`pydelity.extracting.rendering.PdfWorker.call`).

    Parameters
    ----------
    document
        The open PDF.
    context
        The page's context: its index, size, rotation and repeated lines, and
        whether the run extracts styles and fills.
    kept
        The page measurements to share, or ``None`` to measure the page now. They are
        released here, since no later request needs them.

    Returns
    -------
    PageText
        The page's lines, the grid boxes of its furniture lines and of its images,
        whether its styles and fills were measured, and its styled lines and fills.
    """

    wanted = {
        line.normalized: line.id
        for line in context.repeated_lines
        if line.use == "artifact" and line.normalized
    }
    kept = kept or PageMeasurements()
    page = document[context.page_index]
    furniture: defaultdict[str, list[tuple[int, ...]]] = defaultdict(list)
    if wanted:
        for text, rect in line_boxes(page, kept=kept):
            line_id = wanted.get(normalize_line(text))
            if line_id is not None:
                box = points_box_to_grid(
                    [rect.x0, rect.y0, rect.x1, rect.y1],
                    height_pt=context.height_pt,
                    rotation=context.rotation,
                    width_pt=context.width_pt,
                )
                furniture[line_id].append(tuple(box))
    blocks = (
        visible_blocks(page, kept=kept, styles=True)
        if context.styles and context.text_quality == "good"
        else []
    )
    measured = _mostly_drawn(blocks)
    placements, drawings = _graphics(page, kept=kept, measured=measured)
    images = []
    for rect in placements:
        displayed = rect * page.rotation_matrix
        if (
            displayed.is_empty
            or min(displayed.width, displayed.height) < _MIN_IMAGE_SIDE
        ):
            continue
        images.append(_grid_box(rect, context=context, page=page))
    lines = read_lines(document, context=context, kept=kept)
    kept.release(page)
    return PageText(
        fills=tuple(_fills(drawings, context=context, page=page)),
        furniture={line_id: tuple(boxes) for line_id, boxes in furniture.items()},
        images=tuple(images),
        lines=tuple(lines),
        measured=measured,
        styled_lines=tuple(
            _styled_lines(blocks, context=context, drawings=drawings, page=page)
            if measured
            else ()
        ),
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
