"""Match measured characters to visible paint before deriving page hints."""

# Standard Library
from collections import defaultdict
from typing import Any

# Third Party Library
import pymupdf

from pymupdf import mupdf

# Package Library
from pydelity.utils.pdf import TEXT_FLAGS

_TILE = 32
_MIN_CONTRAST = 24
_MAX_SIDE = 20_000

type _Character = tuple[int, float, float]

VISIBLE_PAGE = (
    "Use only the displayed pages and supplied evidence. Never search the PDF for "
    "hidden layers, covered text or undisplayed form values."
)


class _Paint(pymupdf.JM_new_bbox_device_Device):
    """Collect glyph positions and intervening paint in unrotated points."""

    def __init__(self, bounds: pymupdf.Rect) -> None:
        """Start inside the page crop."""
        super().__init__([], False)
        self.clips = [bounds]
        self.glyphs: dict[int, list[_Character]] = {}
        self._fill: mupdf.FzText | None = None
        for name in (
            "clip_path",
            "clip_stroke_path",
            "clip_text",
            "clip_stroke_text",
            "clip_image_mask",
            "begin_mask",
            "pop_clip",
            "begin_group",
            "end_group",
            "begin_tile",
            "end_tile",
        ):
            getattr(self, "use_virtual_" + name)()

    def _outline(self, *, ctm: mupdf.fz_matrix, stroke: mupdf.fz_stroke_state) -> None:
        """Include the stroke in each glyph's clip, overlap and contrast checks."""
        for index in range(self._operation, len(self.result)):
            if index not in self.glyphs:
                continue
            rect = mupdf.FzRect(*self.result[index][1])
            if rect.fz_is_empty_rect():
                continue
            ink = mupdf.ll_fz_adjust_rect_for_stroke(
                ctm=ctm, rect=rect.internal(), stroke=stroke
            )
            box = (ink.x0, ink.y0, ink.x1, ink.y1)
            if not self.clips[-1].contains(box):
                del self.glyphs[index]
            self.result[index] = (self._operation, box)

    def _span(
        self, *, alpha: float, ctm: mupdf.FzMatrix, span: mupdf.FzTextSpan
    ) -> None:
        """Tie each measured character to the ink of its glyph."""
        pen = None
        font = span.font()
        matrix = span.trm()
        vertical = bool(span.m_internal.wmode)
        for index in range(span.m_internal.len):
            item = span.items(index)
            if item.gid < 0:
                # Extra characters of a ligature share its ink. MuPDF puts them
                # at the end of its advance, even in a reordered line.
                glyph = self.glyphs.get(len(self.result) - 1)
                if pen is not None and glyph is not None:
                    glyph.append((item.ucs, pen.x, pen.y))
                continue

            matrix.e, matrix.f = item.x, item.y
            placed = mupdf.fz_concat(left=matrix, right=ctm)
            ink = mupdf.fz_bound_glyph(font=font, gid=item.gid, trm=placed)
            box = (ink.x0, ink.y0, ink.x1, ink.y1)
            origin, pen = _positions(
                advance=item.adv, pen=pen, placed=placed, vertical=vertical
            )
            if alpha == 1 and item.gid > 0 and self.clips[-1].contains(box):
                self.glyphs[len(self.result)] = [(item.ucs, origin.x, origin.y)]
            self.result.append((self._operation, box))

    def begin_group(
        self, _ctx: object, area: mupdf.fz_rect, _cs: object, *args: object
    ) -> None:
        """Disallow nontrivial blending and group opacity."""
        _, knockout, blend, alpha = args
        clip = pymupdf.Rect(area.x0, area.y0, area.x1, area.y1)
        self.clips.append(
            pymupdf.Rect() if knockout or blend or alpha != 1 else self.clips[-1] & clip
        )

    def begin_mask(self, *_args: object) -> None:
        """Treat an uncertain clip as empty until MuPDF restores the state."""
        self.clips.append(pymupdf.Rect())

    clip_image_mask = clip_stroke_path = clip_stroke_text = clip_text = begin_mask

    def begin_tile(self, *_args: object) -> int:
        """Exclude tiles with no unique page placement."""
        self.begin_mask()
        return 0

    def clip_path(
        self,
        _ctx: object,
        path: object,
        _rule: int,
        ctm: mupdf.fz_matrix,
        _area: object,
    ) -> None:
        """Accept only clips known to fill their rectangular bounds."""
        if not mupdf.ll_fz_path_is_rect(path, ctm):
            self.begin_mask()
            return
        box = mupdf.ll_fz_bound_path(path, None, ctm)
        rect = pymupdf.Rect(box.x0, box.y0, box.x1, box.y1)
        self.clips.append(self.clips[-1] & rect)

    def fill_text(
        self, ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Keep the fill alive so only its own outline can share its identity."""
        self._operation = len(self.result)
        self._fill = mupdf.FzText(mupdf.ll_fz_keep_text(text))
        self._transform = mupdf.FzMatrix(ctm)
        current = text.head
        while current:
            self._span(
                alpha=args[-2], ctm=self._transform, span=mupdf.FzTextSpan(current)
            )
            current = current.next

    def pop_clip(self, *_args: object) -> None:
        """Return to the enclosing clip."""
        self.clips.pop()

    end_group = end_tile = pop_clip

    def stroke_text(
        self,
        ctx: object,
        text: mupdf.fz_text,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: object,
    ) -> None:
        """Keep an outline as covering paint for every operation except its fill."""
        outline = mupdf.FzText(mupdf.ll_fz_keep_text(text))
        paired = (
            self._fill is not None
            and self._fill.m_internal_value() == outline.m_internal_value()
            and self._transform == mupdf.FzMatrix(ctm)
            and len(self.result) > self._operation
            and self.result[-1][0] == self._operation
        )
        self._fill = None
        if paired:
            self._outline(ctm=ctm, stroke=stroke)
        super().stroke_text(ctx, text, stroke, ctm, *args)
        if paired:
            self.result[-1] = (self._operation, self.result[-1][1])


def _contrast(box: pymupdf.Rect, *, image: pymupdf.Pixmap) -> bool:
    """Require contrasting pixels in the final visible image."""
    colors = image.color_count(clip=(box.x0, box.y0, box.x1, box.y1), colors=True)
    return any(
        max(channel) - min(channel) >= _MIN_CONTRAST
        for channel in zip(*colors, strict=True)
    )


def _masked_widgets(page: pymupdf.Page) -> list[pymupdf.Rect]:
    """Exclude unreadable and masked fields without losing other fields."""
    masked = []
    for xref, kind, *_ in page.annot_xrefs():
        if kind != pymupdf.PDF_ANNOT_WIDGET or not xref:
            continue
        try:
            widget = page.load_widget(xref)
        except Exception:
            if page.parent is None:
                raise
            rect = page.parent.xref_get_key(xref, "Rect")[1].strip("[]")
            masked.append(
                pymupdf.Rect([float(x) for x in rect.split()])
                * page.transformation_matrix
            )
            continue
        if (
            widget.field_display in {1, 3}
            or widget.field_flags & pymupdf.PDF_TX_FIELD_IS_PASSWORD
        ):
            masked.append(widget.rect)
    return masked


def _positions(
    *,
    advance: float,
    pen: mupdf.FzPoint | None,
    placed: mupdf.FzMatrix,
    vertical: bool,
) -> tuple[mupdf.FzPoint, mupdf.FzPoint]:
    """Return the origin and next pen position used for measured text."""
    # A combining mark can paint away from the pen without advancing it.
    if advance == 0 and pen is not None:
        return pen, pen
    baseline = mupdf.FzPoint(placed.e, placed.f)
    if vertical:
        return mupdf.fz_transform_point_xy(m=placed, x=0, y=advance), baseline
    # Round only the final coordinates to MuPDF's precision. Rounding the
    # advance first can put a ligature's next character one float away.
    return baseline, mupdf.FzPoint(
        placed.e + advance * placed.a, placed.f + advance * placed.b
    )


def _tiles(box: pymupdf.Rect) -> list[tuple[int, int]]:
    """Index nearby candidates without comparing every pair of glyphs."""
    return [
        (x, y)
        for x in range(int(box.x0) // _TILE, int(box.x1) // _TILE + 1)
        for y in range(int(box.y0) // _TILE, int(box.y1) // _TILE + 1)
    ]


def _visible(page: pymupdf.Page) -> set[_Character]:
    """Walk backward so each glyph is checked against later marks and annotations."""
    bounds = page.rect * page.derotation_matrix
    if max(bounds.width, bounds.height) > _MAX_SIDE:
        return set()
    paint = _Paint(bounds)
    mupdf.fz_run_page(
        page.this, paint, mupdf.FzMatrix(*page.derotation_matrix), mupdf.FzCookie()
    )
    mupdf.fz_close_device(paint)
    if not paint.glyphs or len(paint.clips) != 1:
        return set()

    zoom = min(2, 3000 / max(bounds.width, bounds.height))
    matrix = page.derotation_matrix * pymupdf.Matrix(zoom, zoom)
    image = page.get_pixmap(matrix=matrix)
    later = defaultdict(list)
    visible = set()
    for index in reversed(range(len(paint.result))):
        kind, coords = paint.result[index]
        box = pymupdf.Rect(coords) & bounds
        if kind == "ignore-text" or box.is_empty:
            continue
        tiles = _tiles(box)
        if (
            index in paint.glyphs
            and not any(
                (
                    kind != op
                    and box.x0 < other.x1
                    and other.x0 < box.x1
                    and box.y0 < other.y1
                    and other.y0 < box.y1
                )
                for tile in tiles
                for op, other in later[tile]
            )
            and _contrast(box * pymupdf.Matrix(zoom, zoom), image=image)
        ):
            visible.update(paint.glyphs[index])
        for tile in tiles:
            later[tile].append((kind, box))
    return visible


def visible_blocks(page: pymupdf.Page, *, styles: bool = False) -> list[dict[str, Any]]:
    """Keep complete measured spans with displayed ink for every printed character."""
    flags = TEXT_FLAGS | pymupdf.TEXT_IGNORE_ACTUALTEXT
    if styles:
        flags |= pymupdf.TEXT_COLLECT_STYLES
    try:
        blocks = page.get_text("rawdict", flags=flags)["blocks"]
        if not blocks:
            return []
        visible = _visible(page)
        excluded = [annot.rect for annot in page.annots()]
        excluded.extend(_masked_widgets(page))
        for block in blocks:
            for line in block["lines"]:
                for span in line["spans"]:
                    span["text"] = "".join(char["c"] for char in span["chars"])
                line["spans"] = [
                    span
                    for span in line["spans"]
                    if not any(rect.intersects(span["bbox"]) for rect in excluded)
                    and all(
                        char["c"].isspace()
                        or (ord(char["c"]), *char["origin"]) in visible
                        for char in span["chars"]
                    )
                ]
            block["lines"] = [line for line in block["lines"] if line["spans"]]
    except Exception:
        # Malformed appearances and unsupported device operations cost only hints.
        return []
    return blocks
