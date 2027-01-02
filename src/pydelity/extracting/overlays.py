"""Draw proposed boxes on copies of the upright target for page review."""

# Standard Library
import json

from collections.abc import Iterator
from dataclasses import dataclass, field

# Third Party Library
import pymupdf

# Package Library
from pydelity.extracting import rendering
from pydelity.extracting.rendering import GRID, UprightImage
from pydelity.extracting.schemas import PageAnswer
from pydelity.extracting.validators import Proposal, proposals

_BLUE = (0.0, 0.24, 0.88)
_ORANGE = (0.85, 0.22, 0.0)
_WHITE = (1.0, 1.0, 1.0)

# One header and about twenty proposals on a typical page.
LEGEND_CHARS = 2200
LEGEND_HEADER = (
    "Proposal legend in answer order. Each position starts at 1 within its kind."
)
SHEET_LABEL = "Marked copy of the target, sheet"


@dataclass(frozen=True)
class _Mark:
    """Keep the outline and its label together on one sheet."""

    box: pymupdf.Rect
    label: str
    start: pymupdf.Point
    tag: pymupdf.Rect


@dataclass
class _Sheet:
    """Reserve the pixels used by outlines, labels and their leaders."""

    marks: list[_Mark] = field(default_factory=list)
    reserved: list[pymupdf.Rect] = field(default_factory=list)

    def place(
        self, *, box: pymupdf.Rect, label: str, page: pymupdf.Rect, size: float
    ) -> bool:
        """Try each label location before using a separate image."""
        margin = size / 5
        edges = _edges(box, margin=margin)
        if any(edge.intersects(old) for edge in edges for old in self.reserved):
            return False

        for start, tag in _locations(box, label=label, page=page, size=size):
            # The leader fits in the rectangle between the outline and tag.
            area = (tag | start) + (-margin, -margin, margin, margin)
            if any(area.intersects(old) for old in self.reserved):
                continue
            self.reserved.extend([*edges, area])
            self.marks.append(_Mark(box=box, label=label, start=start, tag=tag))
            return True
        return False


def _draw(mark: _Mark, *, page: pymupdf.Page, size: float) -> None:
    """Give each outline and leader a light rim against dark ink."""
    container = mark.label.startswith("C")
    color = _ORANGE if container else _BLUE
    dash = f"[{size / 2} {size / 4}] 0" if container else None
    end = (mark.tag.tl + mark.tag.br) / 2
    for ink, width in ((_WHITE, size / 4), (color, size / 7)):
        page.draw_rect(mark.box, color=ink, dashes=dash, width=width)
        page.draw_line(mark.start, end, color=ink, width=width)
    page.draw_rect(mark.tag, color=_WHITE, fill=color, width=size / 12)
    page.insert_text(
        (mark.tag.x0 + size / 4, mark.tag.y0 + size),
        mark.label,
        color=_WHITE,
        fontname="hebo",
        fontsize=size,
    )


def _edges(box: pymupdf.Rect, *, margin: float) -> list[pymupdf.Rect]:
    """Reserve only the border so nested boxes can share a sheet."""
    return [
        pymupdf.Rect(a.x - margin, a.y - margin, b.x + margin, b.y + margin)
        for a, b in (
            (box.tl, box.tr),
            (box.bl, box.br),
            (box.tl, box.bl),
            (box.tr, box.br),
        )
    ]


def _locations(
    box: pymupdf.Rect, *, label: str, page: pymupdf.Rect, size: float
) -> Iterator[tuple[pymupdf.Point, pymupdf.Rect]]:
    """Try outside the box first, then inside for page-spanning boxes."""
    width = pymupdf.get_text_length(label, fontname="hebo", fontsize=size) + size / 2
    height = 1.3 * size
    for fraction in (0.5, 0.15, 0.85):
        x = box.x0 + fraction * box.width
        y = box.y0 + fraction * box.height
        left = min(max(0, x - width / 2), page.width - width)
        top = min(max(0, y - height / 2), page.height - height)
        for anchor, u, v in (
            ((x, box.y0), left, box.y0 - size - height),
            ((x, box.y1), left, box.y1 + size),
            ((box.x0, y), box.x0 - size - width, top),
            ((box.x1, y), box.x1 + size, top),
        ):
            tag = pymupdf.Rect(u, v, u + width, v + height)
            if page.contains(tag):
                yield pymupdf.Point(anchor), tag

    left = (page.width - width) / 2
    yield (
        pymupdf.Point((box.x0 + box.x1) / 2, box.y0),
        pymupdf.Rect(left, box.y0 + size, left + width, box.y0 + size + height),
    )


def _place(
    entry: Proposal,
    *,
    label: str,
    page: pymupdf.Rect,
    sheets: list[_Sheet],
    size: float,
) -> int:
    """Scale the validated grid once on each axis, clipping tolerated overshoot."""
    box = pymupdf.Rect(entry.box) * pymupdf.Matrix(
        page.width / GRID, page.height / GRID
    )
    box &= page
    for number, sheet in enumerate(sheets, start=1):
        if sheet.place(box=box, label=label, page=page, size=size):
            return number
    sheet = _Sheet()
    sheet.place(box=box, label=label, page=page, size=size)
    sheets.append(sheet)
    return len(sheets)


def _render(sheet: _Sheet, *, image: UprightImage, size: float) -> UprightImage:
    """Use a temporary in-memory page with one point per target pixel."""
    with pymupdf.open() as document:
        page = document.new_page(height=image.height_px, width=image.width_px)
        page.insert_image(page.rect, keep_proportion=False, stream=image.data)
        for mark in sheet.marks:
            _draw(mark, page=page, size=size)
        data = page.get_pixmap().tobytes(
            "jpeg", jpg_quality=rendering.RENDERING_SETTINGS.jpeg_quality
        )
    return image.marked(data)


@dataclass(frozen=True)
class Overlays:
    """The exact proposal legend and its numbered copies, in request order."""

    legend: str
    sheets: list[UprightImage]


def mark_proposals(*, answer: PageAnswer, image: UprightImage) -> Overlays:
    """Lay out the submitted answer on the PDF worker before review retries."""
    legend, sheets, size = overlay_layout(
        answer=answer, height_px=image.height_px, width_px=image.width_px
    )
    return Overlays(
        legend=legend,
        sheets=[_render(sheet, image=image, size=size) for sheet in sheets],
    )


def overlay_layout(
    *, answer: PageAnswer, height_px: int, width_px: int
) -> tuple[str, list[_Sheet], float]:
    """Place each proposal's label without drawing any images.

    Parameters
    ----------
    answer
        The page's answer, whose boxes are marked.
    height_px
        The page image's height.
    width_px
        The page image's width.

    Returns
    -------
    tuple[str, list[_Sheet], float]
        The legend, the sheets with their labels, and the font size.
    """

    page = pymupdf.Rect(0, 0, width_px, height_px)
    size = min(
        page.width / 12, page.height / 12, max(12, max(page.width, page.height) / 90)
    )
    sheets: list[_Sheet] = []
    lines = [LEGEND_HEADER]
    for entry in proposals(answer):
        label = ("I" if entry.kind == "item" else "C") + str(entry.position)
        text = f"{label} {entry.kind} {entry.position} ref={json.dumps(entry.ref)}"
        if entry.ref_problem:
            text += f" (ref {entry.ref_problem})"
        if entry.problem:
            text += f" omitted because {entry.box} {entry.problem}"
        else:
            number = _place(
                entry=entry, label=label, page=page, sheets=sheets, size=size
            )
            text += f" on sheet {number}"
        lines.append(text)
    return "\n".join(lines), sheets, size
