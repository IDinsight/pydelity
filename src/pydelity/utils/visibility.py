"""Match measured characters to visible paint before deriving page hints.

Several tests decide what a page displays, because each finds what the others miss.

- Paint order finds letters under later ink (`_uncovered`). The covering ink can have
  contrast of its own, so the displayed colors alone would accept them.
- Contrast on the displayed page finds letters in the color of their paper
  (`_contrast`). Nothing covers them, so paint order alone would accept them.
- A form field is drawn by itself (`_field_blocks`, `_control_state`). Its stored value
  can differ from what it shows.
- A graphic counts if any of its ink still shows (`_GraphicPaint`). The test for
  letters would drop a fill that is only partly covered.

A failure removes the evidence that depends on it, such as the page's text, one field's
text, a control's state or the graphics. The stored text never replaces what could not
be measured.

MuPDF calls the device classes with objects that it owns and colors as raw pointers.

- `ll_fz_keep_*` and `ll_pdf_keep_obj` take a reference before an object is wrapped. The
  wrapper gives one up when it is deleted, and without its own MuPDF would use freed
  memory.
- The functions in `mupdf._mupdf` accept a raw color. The public ones raise an error,
  and the page's text would be withheld.
"""

# Standard Library
import math
import sys

from array import array
from collections import defaultdict
from collections.abc import Callable, Generator
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from functools import partial, wraps
from itertools import batched, chain
from typing import Any, Concatenate, Literal

# Third Party Library
import pymupdf

from pymupdf import mupdf

# Package Library
from pydelity.utils.fingerprints import fingerprint
from pydelity.utils.pdf import TEXT_FLAGS, quiet_pdf_messages

# MuPDF passes the opacity of every mark just before its color parameters.
_ALPHA = -2
# Sample ordinary controls at the same resolution as glyphs. Ignore a printed
# outline up to one point wide when comparing the interiors of the two states.
_CONTROL_MARGIN = 1
_CONTROL_STATES = 2
_CONTROL_TYPES = (pymupdf.PDF_WIDGET_TYPE_CHECKBOX, pymupdf.PDF_WIDGET_TYPE_RADIOBUTTON)
# A malformed widget or appearance can prevent PyMuPDF from parsing the
# dictionary, computing its placement or drawing the control.
_FIELD_ERRORS = (
    ArithmeticError,
    AttributeError,
    LookupError,
    RuntimeError,
    TypeError,
    ValueError,
    mupdf.FzErrorBase,
)
# PyMuPDF's codes for a form field that the screen doesn't show. Code 2 is left out
# because it only stops the field from printing.
HIDDEN_DISPLAYS = (1, 3)
# Paint a shape's coverage at full opacity, without a color.
_INK: dict[str, Any] = {
    "alpha": 1,
    "color": None,
    "color_params": mupdf.FzColorParams(),
    "colorspace": mupdf.FzColorspace(None),
}
# Leave the state of a larger control unknown. Its side is in pixels.
_MAX_CONTROL_SIDE = 1024
# Bound the work for a single-channel opacity or clipping mask.
_MAX_MASK_PIXELS = 3000 * 3000
# Sample a large page at a lower resolution to keep its longer side within these pixels.
_MAX_SAMPLE_SIDE = 3000
# Measure nothing on a page with a longer side, in points.
_MAX_SIDE = 20_000
# The least difference between ink and paper that counts as displayed, out of 255.
_MIN_CONTRAST = 24
# The least coverage that counts as ink in a pixel, out of 255.
_MIN_COVERAGE = 16
_OPAQUE = 255
_SAMPLE_DPI = 144
_SAMPLE_SCALE = pymupdf.Matrix(_SAMPLE_DPI / 72, _SAMPLE_DPI / 72)
_SECOND_SAMPLE_DPI = 200
TEXT_FIELDS = (
    pymupdf.PDF_WIDGET_TYPE_COMBOBOX,
    pymupdf.PDF_WIDGET_TYPE_LISTBOX,
    pymupdf.PDF_WIDGET_TYPE_TEXT,
)
# Look for covers only among marks that share a tile. Its side is in points.
_TILE = 32

type _Character = tuple[int, float, float]
type _Draw = Callable[..., object]

# Facts, page text and model guides require evidence of displayed ink.
# Change this only when older measurements cannot establish that guarantee.
VISIBILITY_VERSION = 1

VISIBLE_PAGE = (
    "Use only the displayed pages and supplied evidence. Never search the PDF for "
    "hidden layers, covered text or undisplayed form values."
)


@dataclass
class _Clip:
    """Limit possible covers without treating a complex clip as proof of ink."""

    bounds: pymupdf.Rect
    start: int
    # Draws the clip's shape on a mask. Without it only the bounds are known.
    draw: _Draw | None = None
    kind: Literal["letters", "opacity", "path"] = "path"

    def _mask(self, box: pymupdf.IRect) -> bytes | None:
        """Measure only geometry or opacity on a blank mask."""
        if (
            self.draw is None
            or box.is_empty
            or box.width * box.height > _MAX_MASK_PIXELS
        ):
            return None
        return _coverage(box, draw=self.draw, scale=_SAMPLE_SCALE)

    @staticmethod
    def _overlaps(*, box: pymupdf.IRect, mask: bytes, region: pymupdf.IRect) -> bool:
        """Check for any coverage in the rows occupied by this mark."""
        if region.is_empty:
            # Rounding alone cannot rule out a possible cover.
            return True
        left = region.x0 - box.x0
        for y in range(region.y0, region.y1):
            start = (y - box.y0) * box.width + left
            if mask.count(0, start, start + region.width) < region.width:
                return True
        return False

    def allows(self, *, x: float, y: float) -> bool:
        """Check only the pixels touching a possible point of coverage."""
        left, top = x * _SAMPLE_SCALE.a, y * _SAMPLE_SCALE.d
        # Both neighbors matter when the point falls exactly on a pixel edge.
        pixels = self._mask(
            pymupdf.IRect(
                math.ceil(left) - 1,
                math.ceil(top) - 1,
                math.floor(left) + 1,
                math.floor(top) + 1,
            )
        )
        if pixels is None:
            return True
        return max(pixels) > self.threshold

    @classmethod
    def image(cls, *, ctm: mupdf.fz_matrix, image: object, start: int) -> "_Clip":
        """Retain only the opacity channel of a bounded image mask."""
        box = mupdf.ll_fz_transform_rect(mupdf.fz_unit_rect, ctm)
        limit = cls(bounds=_rect(box), kind="opacity", start=start)
        if (
            not isinstance(image, mupdf.fz_image)
            or not 0 < image.w * image.h <= _MAX_MASK_PIXELS
        ):
            return limit

        source = mupdf.FzImage(mupdf.ll_fz_keep_image(image))
        try:
            opacity = mupdf.fz_get_unscaled_pixmap_from_image(source)
            if image.use_colorkey:
                # MuPDF has already applied the color key. Only keep its alpha.
                opacity = mupdf.fz_new_pixmap_from_alpha_channel(opacity)
                source = mupdf.fz_new_image_from_pixmap(
                    mask=mupdf.FzImage(None), pixmap=opacity
                )
            if opacity.n() == 1 and opacity.alpha() == 1:
                if any(mupdf.fz_pixmap_samples_memoryview(opacity)):
                    limit.draw = partial(
                        mupdf.fz_fill_image_mask,
                        ctm=mupdf.FzMatrix(ctm),
                        image=source,
                        **_INK,
                    )
                else:
                    limit.bounds = pymupdf.Rect()
        except _FIELD_ERRORS:
            # An unreadable mask can still cover earlier ink.
            return limit
        return limit

    @classmethod
    def path(
        cls,
        *,
        ctm: mupdf.fz_matrix,
        path: object,
        rule: int,
        start: int,
        stroke: mupdf.fz_stroke_state | None = None,
    ) -> "_Clip":
        """Preserve holes and stroke gaps inside the path bounds."""
        limit = cls(
            bounds=_rect(mupdf.ll_fz_bound_path(path, stroke, ctm)), start=start
        )
        if stroke is None and mupdf.ll_fz_path_is_rect(path, ctm):
            return limit
        kept = {
            "ctm": mupdf.FzMatrix(ctm),
            "path": mupdf.FzPath(mupdf.ll_fz_keep_path(path)),
            **_INK,
        }
        if stroke is None:
            limit.draw = partial(mupdf.fz_fill_path, even_odd=rule, **kept)
        else:
            limit.draw = partial(
                mupdf.fz_stroke_path,
                stroke=mupdf.FzStrokeState(mupdf.ll_fz_keep_stroke_state(stroke)),
                **kept,
            )
        return limit

    @property
    def sampled(self) -> bool:
        """Return whether the clip needs more than a bounds check."""
        return self.draw is not None

    @classmethod
    def text(
        cls,
        *,
        ctm: mupdf.fz_matrix,
        start: int,
        stroke: mupdf.fz_stroke_state | None = None,
        text: mupdf.fz_text,
    ) -> "_Clip":
        """Keep the drawn parts of a text run as a clip or a possible cover."""
        box = mupdf.ll_fz_bound_text(text, stroke, ctm)
        letters = _Glyph(
            chars=[],
            fill=stroke is None,
            stroke=mupdf.FzStrokeState(mupdf.ll_fz_keep_stroke_state(stroke))
            if stroke is not None
            else None,
            text=mupdf.FzText(mupdf.ll_fz_keep_text(text)),
            transform=mupdf.FzMatrix(ctm),
        )
        return cls(bounds=_rect(box), draw=letters.draw, kind="letters", start=start)

    @property
    def threshold(self) -> int:
        """Distinguish opaque masks from shapes with any ink at a point."""
        # MuPDF can render a solid opacity mask as 254.
        return _OPAQUE - _MIN_CONTRAST if self.kind == "opacity" else 0

    def trim(
        self, *, marks: list[tuple[int | str, tuple[float, ...]]], omitted: set[int]
    ) -> None:
        """Keep only the part of each later mark that could cover earlier ink."""
        if self.start == len(marks):
            return

        # A large clip can surround just one letter. Sample only the area
        # occupied by marks inside it.
        bounds = pymupdf.Rect()
        if self.sampled:
            for index in range(self.start, len(marks)):
                bounds |= pymupdf.Rect(marks[index][1]) & self.bounds
        box = (bounds * _SAMPLE_SCALE).irect
        mask = self._mask(box)

        for index in range(self.start, len(marks)):
            kind, coords = marks[index]
            area = pymupdf.Rect(coords)
            shown = area & self.bounds
            if mask is not None and not shown.is_empty:
                region = (shown * _SAMPLE_SCALE).irect & box
                if not self._overlaps(box=box, mask=mask, region=region):
                    shown = pymupdf.Rect()
            if (
                (isinstance(kind, int) or kind == "stroke-text")
                and not area.is_empty
                and shown.is_empty
            ):
                omitted.add(index)
            marks[index] = kind, (shown.x0, shown.y0, shown.x1, shown.y1)


@dataclass
class _Cover:
    """A later mark bounded by its placement and any openings in its clips."""

    bounds: pymupdf.Rect
    clips: tuple[_Clip, ...]
    path: _Clip | None = None

    def _masks(self, region: pymupdf.IRect) -> list[tuple[bytes, int]]:
        """Sample each opening. Above the limit the whole mark can still cover."""
        clips = self.clips if self.path is None else (*self.clips, self.path)
        if region.width * region.height * len(clips) > _MAX_MASK_PIXELS:
            return []
        return [
            (pixels, clip.threshold)
            for clip in clips
            if (pixels := clip._mask(region)) is not None
        ]

    def contains(self, box: pymupdf.Rect, *, x: float, y: float) -> bool:
        """Check boundaries where adjacent marks can hide a graphic together."""
        # A circle can be fully covered even when its corners are clear.
        # Rule out a path only if it misses the whole earlier graphic.
        return (
            self.bounds.x0 <= x <= self.bounds.x1
            and self.bounds.y0 <= y <= self.bounds.y1
            and all(clip.allows(x=x, y=y) for clip in self.clips)
            and (self.path is None or self.intersects(box))
        )

    def hide(self, *, box: pymupdf.IRect, ink: bytearray) -> None:
        """Remove possible coverage from an earlier graphic's geometry."""
        region = (self.bounds * _SAMPLE_SCALE).irect & box
        if region.is_empty:
            return
        masks = self._masks(region)
        blank = bytes(region.width)
        for row in range(region.height):
            start = (region.y0 - box.y0 + row) * box.width + region.x0 - box.x0
            if not masks:
                ink[start : start + region.width] = blank
                continue
            offset = row * region.width
            for x in range(region.width):
                if ink[start + x] and all(
                    samples[offset + x] > threshold for samples, threshold in masks
                ):
                    ink[start + x] = 0

    def intersects(self, box: pymupdf.Rect) -> bool:
        """Require a common painted pixel inside the earlier mark."""
        other = self.bounds
        if (
            box.x0 >= other.x1
            or box.x1 <= other.x0
            or box.y0 >= other.y1
            or box.y1 <= other.y0
        ):
            return False
        if not self.clips and self.path is None:
            return True
        # A mark and its clip can reach the region on different sides.
        region = ((self.bounds & box) * _SAMPLE_SCALE).irect
        masks = [pixels for pixels, _ in self._masks(region)]
        return not masks or any(map(all, zip(*masks, strict=True)))


@dataclass
class _Fields:
    """Separate masked and covered fields, frontmost text and uncertain marks."""

    covered: list[pymupdf.Rect]
    excluded: list[pymupdf.Rect]
    front: list[tuple[mupdf.PdfAnnot, pymupdf.Rect]]
    uncertain: list[pymupdf.Rect]


@dataclass
class _Glyph:
    """Keep positioned text and any characters attributed to a single glyph."""

    chars: list[_Character]
    text: mupdf.FzText
    transform: mupdf.FzMatrix
    fill: bool = True
    stroke: mupdf.FzStrokeState | None = None

    def draw(self, dev: mupdf.FzDevice) -> None:
        """Draw only the glyph's coverage, filled, outlined or both."""
        if self.fill:
            mupdf.fz_fill_text(
                alpha=1,
                color=(0,),
                color_params=mupdf.FzColorParams(),
                colorspace=pymupdf.csGRAY.this,
                ctm=self.transform,
                dev=dev,
                text=self.text,
            )
        if self.stroke is not None:
            mupdf.fz_stroke_text(
                ctm=self.transform,
                dev=dev,
                stroke=self.stroke,
                text=self.text,
                **_INK,
            )


@dataclass(frozen=True, kw_only=True)
class _ShownText:
    """Say which letters show, without the native objects used to find out.

    Another layout of the same page can use it without drawing the page again.
    """

    bounds: pymupdf.Rect
    characters: array[float] = field(default_factory=lambda: array("f"))
    omitted: frozenset[int] = frozenset()
    remeasured: bool = False
    runs: tuple[range, ...] = ()
    spaces: frozenset[int] = frozenset()

    @property
    def visible(self) -> set[_Character]:
        """Unpack the characters. MuPDF's positions fit this precision exactly."""
        triples = batched(self.characters, 3, strict=True)
        return {(int(code), x, y) for code, x, y in triples}


def _guard_callback[Device: "_ClippedPaint | _ControlResources | _PageText", **P](
    callback: Callable[Concatenate[Device, P], None],
) -> Callable[Concatenate[Device, P], None]:
    """Discard a failed measurement before MuPDF can print the exception."""

    @wraps(callback)
    def _guarded(device: Device, /, *args: P.args, **kwargs: P.kwargs) -> None:
        """Stop collecting evidence after the first failed operation."""
        if device.failed:
            return
        try:
            callback(device, *args, **kwargs)
        except Exception:
            # The native callback bridge prints exceptions before returning
            # to the caller, even with the library's error display disabled.
            device.failed = True

    return _guarded


class _ControlResources(mupdf.PdfProcessor2):
    """Check each control's drawing dependencies without painting either state."""

    def __init__(self, *, doc: mupdf.PdfDocument, resources: mupdf.PdfObj) -> None:
        """Use the document's display settings and the form's own resources."""
        super().__init__()
        self._doc = doc
        self._resources = resources
        self.failed = False
        self.use_virtual_op_BDC()
        self.use_virtual_op_Do_form()
        self.use_virtual_op_Do_image()
        self.use_virtual_op_Tf()
        self.use_virtual_op_SC_pattern()
        self.use_virtual_op_gs_SMask()
        self.use_virtual_op_sc_pattern()

    def _hidden(self, layer: mupdf.PdfObj) -> bool:
        """Check a layer or a membership condition before copying the form."""
        return bool(
            mupdf.pdf_is_ocg_hidden(
                doc=self._doc, ocg=layer, rdb=mupdf.PdfResourceStack(), usage="View"
            )
        )

    @_guard_callback
    def op_BDC(self, _ctx: object, tag: str, _raw: object, layer: object) -> None:
        """Reject hidden marks and names that need resources outside the form."""
        if tag == "OC" and (
            layer is None or self._hidden(mupdf.PdfObj(mupdf.ll_pdf_keep_obj(layer)))
        ):
            self.failed = True

    def op_Do_form(self, *_args: object) -> None:
        """Reject nested forms with independent clips and layer settings."""
        self.failed = True

    @_guard_callback
    def op_Do_image(self, _ctx: object, name: str, _image: object) -> None:
        """Check the image layer even outside marked content."""
        image = self._resources.pdf_dict_gets("XObject").pdf_dict_gets(name)
        layer = image.pdf_dict_gets("OC")
        if image.pdf_is_null() or (not layer.pdf_is_null() and self._hidden(layer)):
            self.failed = True

    def op_SC_pattern(self, *_args: object) -> None:
        """Withhold the state when a stroke uses a separate pattern stream."""
        self.failed = True

    @_guard_callback
    def op_Tf(self, _ctx: object, name: str, *_args: object) -> None:
        """Reject unresolved fonts and Type 3 glyphs with their own instructions."""
        font = self._resources.pdf_dict_gets("Font").pdf_dict_gets(name)
        if font.pdf_is_null() or font.pdf_dict_gets("Subtype").pdf_to_name() == "Type3":
            self.failed = True

    def op_gs_SMask(self, *_args: object) -> None:
        """Reject a soft mask that could conceal a mark."""
        self.failed = True

    def op_sc_pattern(self, *_args: object) -> None:
        """Withhold the state when a fill uses a separate pattern stream."""
        self.failed = True


class _ClippedPaint(mupdf.FzDevice2):
    """Track the clips, masks and paint order that decide what a page displays.

    MuPDF calls one method for each mark. They read the opacity and record the mark
    here. A subclass decides which marks count (`_paints`) and what to keep of each
    one (`_painted` and `_image`).
    """

    def __init__(self, bounds: pymupdf.Rect) -> None:
        """Start inside the page crop."""
        super().__init__()
        self.clips = [bounds]
        self._limits: dict[int, _Clip] = {}
        self._mask: _SoftMask | None = None
        self.failed = False
        self.result: list[tuple[int | str, tuple[float, ...]]] = []
        self._operations = (
            "fill_image",
            "fill_image_mask",
            "fill_path",
            "fill_shade",
            "fill_text",
            "ignore_text",
            "stroke_path",
            "stroke_text",
            "clip_path",
            "clip_stroke_path",
            "clip_text",
            "clip_stroke_text",
            "clip_image_mask",
            "pop_clip",
            "begin_group",
            "end_group",
            "begin_tile",
            "end_tile",
        )
        for name in self._operations:
            getattr(self, "use_virtual_" + name)()
        self.use_virtual_begin_mask()
        self.use_virtual_end_mask()

    def _capture(self, name: str) -> Callable[..., object]:
        """Forward mask operations to MuPDF before measuring their page positions."""
        callback = getattr(self, name)

        def _paint(ctx: object, *args: object) -> object:
            """Retain the mask's own clips, groups, images and drawing order."""
            if self._mask is not None and not self.failed:
                try:
                    self._mask.record(args=args, name=name)
                except Exception:
                    self.failed = True
            return callback(ctx, *args)

        return _paint

    def _exclude(self, *_args: object) -> None:
        """Treat an uncertain clip as empty until MuPDF restores the state."""
        self.clips.append(pymupdf.Rect())

    def _image(
        self, *, alpha: float, ctm: mupdf.fz_matrix, image: object, kind: str
    ) -> None:
        """Record a picture, given that some leave no ink."""
        raise NotImplementedError

    @staticmethod
    def _image_mask(
        *, ctm: mupdf.fz_matrix, image: object, index: int, kind: str
    ) -> _Clip | None:
        """Keep the actual outline of tilted images and the opacity of stencils."""
        if kind == "fill-imgmask" or (
            isinstance(image, mupdf.fz_image) and image.use_colorkey
        ):
            return _Clip.image(ctm=ctm, image=image, start=index)
        if (ctm.b == 0 and ctm.c == 0) or (ctm.a == 0 and ctm.d == 0):
            return None
        # The transformed unit square leaves empty corners in its bounds.
        path = mupdf.fz_new_path()
        mupdf.fz_rectto(path, 0, 0, 1, 1)
        return _Clip(
            bounds=_rect(mupdf.ll_fz_transform_rect(mupdf.fz_unit_rect, ctm)),
            draw=partial(
                mupdf.fz_fill_path,
                ctm=mupdf.FzMatrix(ctm),
                even_odd=0,
                path=path,
                **_INK,
            ),
            start=index,
        )

    def _painted(
        self, *, alpha: float, graphic: bool = True, mask: _Clip | None
    ) -> None:
        """Keep what later checks need of the mark just recorded."""
        raise NotImplementedError

    def _paints(self, alpha: float) -> bool:
        """Tell whether a mark with this opacity counts here."""
        raise NotImplementedError

    def _path(
        self,
        *,
        ctm: mupdf.fz_matrix,
        path: object,
        rule: int = 0,
        stroke: mupdf.fz_stroke_state | None = None,
    ) -> _Clip:
        """Keep the path and its drawing order for later overlap checks."""
        mask = _Clip.path(
            ctm=ctm, path=path, rule=rule, start=len(self.result), stroke=stroke
        )
        self._record(
            box=mask.bounds, kind="fill-path" if stroke is None else "stroke-path"
        )
        return mask

    def _record(self, *, box: mupdf.fz_rect | pymupdf.Rect, kind: str) -> None:
        """Keep the page's paint order using only the native bounds."""
        # PyMuPDF's bounding box callbacks can print a traceback themselves.
        self.result.append((kind, (box.x0, box.y0, box.x1, box.y1)))

    def _text(
        self,
        *,
        ctm: mupdf.fz_matrix,
        stroke: mupdf.fz_stroke_state | None = None,
        text: mupdf.fz_text,
    ) -> _Clip:
        """Record a text run in drawing order with its fill or stroke."""
        mask = _Clip.text(ctm=ctm, start=len(self.result), stroke=stroke, text=text)
        self._record(
            box=mask.bounds, kind="fill-text" if stroke is None else "stroke-text"
        )
        return mask

    def begin_group(
        self, _ctx: object, area: mupdf.fz_rect, _cs: object, *args: object
    ) -> None:
        """Disallow nontrivial blending and group opacity."""
        _, knockout, blend, alpha = args
        self.clips.append(
            pymupdf.Rect()
            if knockout or blend or alpha != 1
            else self.clips[-1] & _rect(area)
        )

    @_guard_callback
    def begin_mask(self, *args: object) -> None:
        """Separate mask construction from the later marks it governs."""
        self._exclude()
        if self._mask is not None:
            self._mask.record(args=args[1:], name="begin_mask")
            return
        self._mask = _SoftMask(args=args, depth=len(self.clips))
        # Only intercept native callbacks during construction. The page
        # measurement still needs the original operation order.
        for name in self._operations:
            setattr(self, name, self._capture(name))

    def begin_tile(self, *_args: object) -> int:
        """Exclude tiles with no unique page placement."""
        self._exclude()
        return 0

    @_guard_callback
    def clip_image_mask(
        self, _ctx: object, image: object, ctm: mupdf.fz_matrix, _area: object
    ) -> None:
        """Keep image opacity for checking later overlap inside the clip."""
        self._exclude()
        self._limits[len(self.clips)] = _Clip.image(
            ctm=ctm, image=image, start=len(self.result)
        )

    clip_stroke_path = clip_stroke_text = _exclude

    @_guard_callback
    def clip_path(
        self,
        _ctx: object,
        path: object,
        _rule: int,
        ctm: mupdf.fz_matrix,
        _area: object,
    ) -> None:
        """Keep the possible coverage separate from proof of a visible mark."""
        limit = _Clip.path(ctm=ctm, path=path, rule=_rule, start=len(self.result))
        limit.bounds &= self.clips[0]
        if limit.sampled:
            self._exclude()
        else:
            self.clips.append(self.clips[-1] & limit.bounds)
        self._limits[len(self.clips)] = limit

    @_guard_callback
    def clip_text(
        self, _ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *_args: object
    ) -> None:
        """Keep only the ink of the letters used to clip later marks."""
        self._exclude()
        self._limits[len(self.clips)] = _Clip.text(
            ctm=ctm, start=len(self.result), text=text
        )

    @_guard_callback
    def end_mask(self, _ctx: object, transfer: object) -> None:
        """Retain the mask until its matching clip ends."""
        depth = len(self.clips)
        if self._mask is None:
            raise ValueError("Missing mask.")
        if self._mask.depth != depth:
            self._mask.record(args=(transfer,), name="end_mask_tr")
            return
        for name in self._operations:
            delattr(self, name)
        self._limits[depth] = self._mask.finish(
            start=len(self.result), transfer=transfer
        )
        self._mask = None

    @_guard_callback
    def fill_image(
        self, _ctx: object, image: object, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Record a picture that can hide earlier ink."""
        if self._paints(alpha := args[_ALPHA]):
            self._image(alpha=alpha, ctm=ctm, image=image, kind="fill-image")

    @_guard_callback
    def fill_image_mask(
        self, _ctx: object, image: object, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Record a color painted through a stencil."""
        if self._paints(alpha := args[_ALPHA]):
            self._image(alpha=alpha, ctm=ctm, image=image, kind="fill-imgmask")

    @_guard_callback
    def fill_path(
        self,
        _ctx: object,
        path: object,
        rule: int,
        ctm: mupdf.fz_matrix,
        *args: float,
    ) -> None:
        """Record a fill, including a compound path with holes."""
        if self._paints(alpha := args[_ALPHA]):
            self._painted(alpha=alpha, mask=self._path(ctm=ctm, path=path, rule=rule))

    @_guard_callback
    def fill_shade(
        self, _ctx: object, shade: object, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Record a gradient by its bounds alone."""
        if self._paints(alpha := args[_ALPHA]):
            self._record(box=mupdf.ll_fz_bound_shade(shade, ctm), kind="fill-shade")
            self._painted(alpha=alpha, graphic=False, mask=None)

    @_guard_callback
    def fill_text(
        self, _ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Record lettering that can hide earlier ink."""
        if self._paints(alpha := args[_ALPHA]):
            mask = self._text(ctm=ctm, text=text)
            self._painted(alpha=alpha, graphic=False, mask=mask)

    @_guard_callback
    def ignore_text(
        self, _ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix
    ) -> None:
        """Keep nonprinting text in the sequence for layout measurement."""
        self._record(box=mupdf.ll_fz_bound_text(text, None, ctm), kind="ignore-text")

    @_guard_callback
    def pop_clip(self, *_args: object) -> None:
        """Restore the previous clip after a path, group or tile."""
        self._limits.pop(len(self.clips), None)
        self.clips.pop()

    end_group = end_tile = pop_clip

    @_guard_callback
    def stroke_path(
        self,
        _ctx: object,
        path: object,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: float,
    ) -> None:
        """Record a line or an outline."""
        if self._paints(alpha := args[_ALPHA]):
            mask = self._path(ctm=ctm, path=path, stroke=stroke)
            self._painted(alpha=alpha, mask=mask)

    @_guard_callback
    def stroke_text(
        self,
        _ctx: object,
        text: mupdf.fz_text,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: float,
    ) -> None:
        """Record outlined lettering that can hide earlier ink."""
        if self._paints(alpha := args[_ALPHA]):
            mask = self._text(ctm=ctm, stroke=stroke, text=text)
            self._painted(alpha=alpha, graphic=False, mask=mask)


class _SoftMask:
    """Record the drawing operations that determine a soft mask's opacity."""

    def __init__(self, *, args: tuple[object, ...], depth: int) -> None:
        """Keep the PDF's alpha or luminosity rule and its background."""
        area = args[1]
        if not isinstance(area, mupdf.fz_rect):
            raise ValueError("Missing mask bounds.")
        self._bounds = _rect(area)
        self.depth = depth
        self._paths = mupdf.fz_new_display_list(mupdf.FzRect(*self._bounds))
        self._device = mupdf.fz_new_list_device(self._paths)
        mupdf._mupdf.ll_fz_begin_mask(self._device.m_internal, *args[1:])

    def _draw(self, dev: mupdf.FzDevice) -> None:
        """Replay the finished mask, or reject it if any operation failed."""
        cookie = mupdf.FzCookie()
        mupdf.fz_run_display_list(
            cookie=cookie,
            ctm=mupdf.FzMatrix(1, 0, 0, 1, 0, 0),
            dev=dev,
            list=self._paths,
            scissor=mupdf.FzRect(*self._bounds),
        )
        if cookie.errors():
            raise ValueError("Incomplete opacity measurement.")

    def finish(self, *, start: int, transfer: object) -> _Clip:
        """Apply the mask to a solid rectangle for isolated opacity samples."""
        try:
            if transfer is None:
                mupdf.fz_end_mask(self._device)
            else:
                self.record(args=(transfer,), name="end_mask_tr")
            path = mupdf.fz_new_path()
            mupdf.fz_rectto(path, *self._bounds)
            mupdf.fz_fill_path(
                ctm=mupdf.FzMatrix(1, 0, 0, 1, 0, 0),
                dev=self._device,
                even_odd=0,
                path=path,
                **_INK,
            )
            mupdf.fz_pop_clip(self._device)
        finally:
            mupdf.fz_close_device(self._device)
        return _Clip(bounds=self._bounds, draw=self._draw, kind="opacity", start=start)

    def record(self, *, args: tuple[object, ...], name: str) -> None:
        """Send only mask construction to the opacity display list."""
        # The callback also passes two IDs, which only this function accepts.
        if name == "begin_tile":
            name = "begin_tile_tid"
        getattr(mupdf._mupdf, "ll_fz_" + name)(self._device.m_internal, *args)


class _GraphicPaint(_ClippedPaint):
    """Keep the paint order used by measured drawings and image placements."""

    def __init__(self, bounds: pymupdf.Rect) -> None:
        """Keep potential covers separate from the eligible hints."""
        super().__init__(bounds)
        self._covers: dict[int, _Cover] = {}
        self._eligible: dict[int, tuple[str, pymupdf.Rect, _Clip | None]] = {}

    def _cover(
        self, *, box: pymupdf.Rect, index: int, mask: _Clip | None = None
    ) -> None:
        """Retain the clip in effect when this mark was painted."""
        area = box & self.clips[0]
        shape = mask if mask is not None and mask.sampled else None
        path = shape if shape is not None and shape.kind == "path" else None
        shapes = [shape] if shape is not None and path is None else []
        for depth, clip in enumerate(self.clips[1:], start=2):
            limit = self._limits.get(depth)
            if limit is None:
                area &= clip
            else:
                area &= limit.bounds
                if limit.sampled:
                    shapes.append(limit)
        if not area.is_empty:
            self._covers[index] = _Cover(bounds=area, clips=tuple(shapes), path=path)

    @staticmethod
    def _exposed(
        box: pymupdf.Rect,
        *,
        earlier: _Cover | None,
        later: dict[int, list[_Cover]],
        mask: _Clip | None,
    ) -> bool:
        """Look for exposed ink between adjacent covers."""
        if mask is not None and mask.sampled:
            return _GraphicPaint._exposed_ink(box=box, later=later, mask=mask)
        center = (box.tl + box.br) / 2
        points = [box.tl, box.tr, box.bl, box.br, center]
        if earlier is not None and earlier.path is None and not earlier.clips:
            # A word can cross the center of a visible strip. Only a solid
            # rectangle guarantees paint at all four edge midpoints.
            points.extend(
                (
                    (box.tl + box.tr) / 2,
                    (box.bl + box.br) / 2,
                    (box.tl + box.bl) / 2,
                    (box.tr + box.br) / 2,
                )
            )
        for x, y in points:
            if not any(
                mark.contains(box=box, x=x, y=y)
                for mark in later.get(int(y) // _TILE, ())
            ):
                return True
        return False

    @staticmethod
    def _exposed_ink(
        *, box: pymupdf.Rect, later: dict[int, list[_Cover]], mask: _Clip
    ) -> bool:
        """Require uncovered paint where the graphic actually has ink."""
        region = (box * _SAMPLE_SCALE).irect
        pixels = mask._mask(region)
        if pixels is None:
            return False
        ink = bytearray(pixels)
        seen = set()
        for row in range(int(box.y0) // _TILE, int(box.y1) // _TILE + 1):
            for cover in later.get(row, ()):
                if id(cover) in seen:
                    continue
                seen.add(id(cover))
                cover.hide(box=region, ink=ink)
        return max(ink, default=0) >= _MIN_COVERAGE

    def _image(
        self, *, alpha: float, ctm: mupdf.fz_matrix, image: object, kind: str
    ) -> None:
        """Keep the sequence number even when the image makes no mark."""
        index = len(self.result)
        self._record(box=mupdf.ll_fz_transform_rect(mupdf.fz_unit_rect, ctm), kind=kind)
        if not alpha:
            return
        mask = self._image_mask(ctm=ctm, image=image, index=index, kind=kind)
        if mask is None or not mask.bounds.is_empty:
            # A picture with an unreadable mask can hide ink but proves none.
            self._painted(alpha=alpha, graphic=mask is None or mask.sampled, mask=mask)

    def _painted(
        self,
        *,
        alpha: float,
        covers: bool = True,
        graphic: bool = True,
        mask: _Clip | None,
    ) -> None:
        """Keep an opaque mark as a possible cover and a displayed graphic as a hint."""
        index = len(self.result) - 1
        kind, coords = self.result[index]
        box = pymupdf.Rect(coords)
        clip = self.clips[-1]
        if covers and alpha == 1:
            self._cover(box=box, index=index, mask=mask)
        if not graphic or not alpha or clip.is_empty or not clip.intersects(box):
            return
        # The same printed edge can differ slightly after transformation.
        # Require real overlap above and compare the rounded pixel bounds.
        if not clip.irect.contains(box.irect):
            return
        self._eligible[index] = (str(kind), box, mask)

    def _paints(self, alpha: float) -> bool:
        """Count every mark, so its number matches PyMuPDF's list of drawings."""
        return True

    @_guard_callback
    def begin_group(
        self, _ctx: object, area: mupdf.fz_rect, _cs: object, *args: object
    ) -> None:
        """Keep an opaque group's own bounds inside a complex clip."""
        super().begin_group(_ctx, area, _cs, *args)
        if args[-1] == 1:
            self._limits[len(self.clips)] = _Clip(
                bounds=_rect(area), start=len(self.result)
            )

    @_guard_callback
    def stroke_path(
        self,
        _ctx: object,
        path: object,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: float,
    ) -> None:
        """Count only a broad stroke as a cover.

        A thin rule or a frame with an open interior does not cover the area inside
        its bounds.
        """
        mask = self._path(ctm=ctm, path=path, stroke=stroke)
        width = stroke.linewidth * mupdf.ll_fz_matrix_max_expansion(ctm)
        bounds = mupdf.ll_fz_bound_path(path, None, ctm)
        frame = mupdf.ll_fz_path_is_rect(path, ctm) and width < min(
            bounds.x1 - bounds.x0, bounds.y1 - bounds.y0
        )
        self._painted(
            alpha=args[_ALPHA],
            covers=width > _CONTROL_MARGIN and not frame,
            mask=mask,
        )

    def visible(self, limit: int) -> dict[int, tuple[str, pymupdf.Rect]]:
        """Group possible covers by height and check the newest mark first."""
        later = defaultdict(list)
        kept = {}
        for index in reversed(range(len(self.result))):
            if index < limit and index in self._eligible:
                kind, box, mask = self._eligible[index]
                if self._exposed(
                    box=box, earlier=self._covers.get(index), later=later, mask=mask
                ):
                    kept[index] = (kind, box)
            if index in self._covers:
                mark = self._covers[index]
                area = mark.bounds
                for row in range(int(area.y0) // _TILE, int(area.y1) // _TILE + 1):
                    later[row].append(mark)
        return dict(reversed(kept.items()))


class _InkBounds(_ClippedPaint):
    """Exclude fully transparent paint from text and control overlap checks."""

    def __init__(self, bounds: pymupdf.Rect) -> None:
        """Track the outermost transparent group or mask through nested clips."""
        super().__init__(bounds)
        self._hidden: int | None = None
        self._masks: dict[int, tuple[_Clip, ...]] = {}
        self.invisible = False
        self.omitted: set[int] = set()

    def _image(
        self, *, alpha: float, ctm: mupdf.fz_matrix, image: object, kind: str
    ) -> None:
        """Keep opacity limits on images that can cover earlier ink."""
        mask = self._image_mask(ctm=ctm, image=image, index=len(self.result), kind=kind)
        if mask is not None and mask.bounds.is_empty:
            return
        self._record(box=mupdf.ll_fz_transform_rect(mupdf.fz_unit_rect, ctm), kind=kind)
        self._track(mask)

    def _painted(
        self, *, alpha: float, graphic: bool = True, mask: _Clip | None
    ) -> None:
        """Keep a mark's shape and clips. A gradient counts over its whole bounds."""
        if mask is not None:
            self._track(mask)

    def _paints(self, alpha: float) -> bool:
        """Skip mask construction and every fully transparent mark."""
        return self._mask is None and self._hidden is None and alpha != 0

    def _track(self, mask: _Clip | None) -> None:
        """Keep the mark and its active clips together after the clips end."""
        clips = [clip for clip in self._limits.values() if clip.sampled]
        if mask is not None and mask.sampled:
            clips.append(mask)
        if clips:
            self._masks[len(self.result) - 1] = tuple(clips)

    def begin_group(
        self, _ctx: object, area: mupdf.fz_rect, _cs: object, *args: object
    ) -> None:
        """Skip every mark inside a group with zero opacity."""
        super().begin_group(_ctx, area, _cs, *args)
        if self._hidden is None and args[-1] == 0:
            self._hidden = len(self.clips)

    @_guard_callback
    def clip_text(self, *args: object) -> None:
        """Bound later marks by the lettering used to clip them."""
        super().clip_text(*args)
        self.invisible = True

    def cover(self, *, box: pymupdf.Rect, index: int) -> _Cover:
        """Pair the final clipped bounds with the mark and its masks."""
        return _Cover(bounds=box, clips=self._masks.get(index, ()))

    @_guard_callback
    def pop_clip(self, *_args: object) -> None:
        """Apply the finished clip to its marks and restore the parent state."""
        limit = self._limits.get(len(self.clips))
        if limit is not None:
            limit.trim(marks=self.result, omitted=self.omitted)
        if self._hidden == len(self.clips):
            self._hidden = None
        super().pop_clip()

    end_group = end_tile = pop_clip


class _PagePaint(_InkBounds):
    """Distinguish narrow rectangular outlines from other page strokes."""

    @_guard_callback
    def stroke_path(
        self,
        _ctx: object,
        path: object,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: float,
    ) -> None:
        """Allow only one rectangle whose stroke fits the control margin."""

        start = len(self.result)
        super().stroke_path(_ctx, path, stroke, ctm, *args)
        if len(self.result) == start:
            return
        # A single stroke can draw both the frame and a mark inside it.
        # The outer bounds alone look the same in either case.
        if not mupdf.ll_fz_path_is_rect(path, ctm):
            return
        _, bounds = self.result[-1]
        center = mupdf.ll_fz_bound_path(path, None, ctm)
        half = _CONTROL_MARGIN / 2
        limit = pymupdf.Rect(
            center.x0 - half, center.y0 - half, center.x1 + half, center.y1 + half
        )
        if limit.contains(bounds):
            self.result[-1] = ("frame", bounds)


class _Paint(_InkBounds):
    """Collect glyph positions and intervening paint in unrotated points."""

    def __init__(self, bounds: pymupdf.Rect) -> None:
        """Start inside the page crop."""
        super().__init__(bounds)
        self.glyphs: dict[int, _Glyph] = {}
        self.runs: list[range] = []
        self.spaces: set[int] = set()
        self._fill: mupdf.FzText | None = None

    def _outline(self, *, ctm: mupdf.fz_matrix, stroke: mupdf.fz_stroke_state) -> None:
        """Include the stroke in each glyph's clip, overlap and contrast checks."""
        outline = mupdf.FzStrokeState(mupdf.ll_fz_keep_stroke_state(stroke))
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
            else:
                self.glyphs[index].stroke = outline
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
                    glyph.chars.append((item.ucs, pen.x, pen.y))
                continue

            matrix.e, matrix.f = item.x, item.y
            placed = mupdf.fz_concat(left=matrix, right=ctm)
            ink = mupdf.fz_bound_glyph(font=font, gid=item.gid, trm=placed)
            box = (ink.x0, ink.y0, ink.x1, ink.y1)
            origin, pen = _positions(
                advance=item.adv, pen=pen, placed=placed, vertical=vertical
            )
            if 0 <= item.ucs <= sys.maxunicode and chr(item.ucs).isspace():
                self.spaces.add(len(self.result))
            position = len(self.result)
            self.result.append((self._operation, box))
            complete = self.clips[-1].contains(box)
            # Glyph 0 is the box for a letter that the font lacks. It doesn't show the
            # stored letter.
            if item.gid <= 0 or (complete and alpha != 1):
                continue
            text = mupdf.fz_new_text()
            mupdf.fz_show_glyph(
                bidi_level=span.m_internal.bidi_level,
                font=font,
                glyph=item.gid,
                language=span.m_internal.language,
                markup_dir=span.m_internal.markup_dir,
                text=text,
                trm=matrix,
                unicode=item.ucs,
                wmode=span.m_internal.wmode,
            )
            glyph = _Glyph(
                chars=[(item.ucs, origin.x, origin.y)] if complete else [],
                text=text,
                transform=ctm,
            )
            if complete:
                self.glyphs[position] = glyph
            else:
                # A clip can lie entirely in the opening of a letter.
                self._track(
                    _Clip(
                        bounds=pymupdf.Rect(box),
                        draw=glyph.draw,
                        kind="letters",
                        start=position,
                    )
                )

    @_guard_callback
    def fill_text(
        self, _ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Keep the fill alive so only its own outline can share its identity."""
        if self._mask is not None:
            # MuPDF can skip masks on pictures when measuring text again.
            # Keep the sequence independent of all mask lettering.
            self._fill = None
            self.invisible = True
            return
        if not self._paints(args[_ALPHA]):
            # Match the corresponding callback when measuring the text again.
            self.runs.append(range(0))
            self._fill = None
            self.invisible = True
            return
        self._operation = len(self.result)
        self._fill = mupdf.FzText(mupdf.ll_fz_keep_text(text))
        self._transform = mupdf.FzMatrix(ctm)
        current = text.head
        while current:
            self._span(
                alpha=args[_ALPHA], ctm=self._transform, span=mupdf.FzTextSpan(current)
            )
            current = current.next
        self.runs.append(range(self._operation, len(self.result)))

    @_guard_callback
    def stroke_text(
        self,
        _ctx: object,
        text: mupdf.fz_text,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: float,
    ) -> None:
        """Keep an outline as covering paint for every operation except its fill."""
        if not self._paints(args[_ALPHA]):
            self._fill = None
            self.invisible = True
            return
        outline = mupdf.FzText(mupdf.ll_fz_keep_text(text))
        paired = (
            self._fill is not None
            and args[_ALPHA] == 1
            and self._fill.m_internal_value() == outline.m_internal_value()
            and self._transform == mupdf.FzMatrix(ctm)
            and len(self.result) > self._operation
            and self.result[-1][0] == self._operation
        )
        self._fill = None
        if paired:
            self._outline(ctm=ctm, stroke=stroke)
        super().stroke_text(_ctx, text, stroke, ctm, *args)
        if paired:
            self.result[-1] = (self._operation, self.result[-1][1])


class _FieldPaint(_Paint):
    """Group a field's letters only within the same visible layer."""

    def __init__(self, *, bounds: pymupdf.Rect, flags: int) -> None:
        """Use the page's coordinates and text options for this widget."""
        super().__init__(bounds)
        self._flags = flags
        self._start_text()

    def _masked_run(self) -> bool:
        """Separate a field overlay only when a clip blocks the entire run."""
        run = self.result[self._operation :]
        for limit in self._limits.values():
            replace(limit, start=0).trim(marks=run, omitted=set())
        if any(
            self.cover(box=area, index=i).intersects(area)
            for i, (_, box) in enumerate(run, start=self._operation)
            if not (area := pymupdf.Rect(box)).is_empty
        ):
            return False
        self._blocked.extend(
            area
            for _, box in self.result[self._operation :]
            if not (area := pymupdf.Rect(box)).is_empty
        )
        return True

    def _start_text(self) -> None:
        """Start measuring the text of a freshly painted field."""
        self._blocked: list[pymupdf.Rect] = []
        self._ink = pymupdf.Rect()
        self.text = mupdf.FzStextPage(mupdf.FzRect(*self.clips[0]))
        self.device = mupdf.fz_new_stext_device(
            options=mupdf.FzStextOptions(self._flags), page=self.text
        )

    @property
    def complete(self) -> bool:
        """Withhold a possible fragment if clipped letters extend the value."""
        return all(box.intersects(self._ink) for box in self._blocked)

    @_guard_callback
    def fill_path(
        self,
        _ctx: object,
        path: object,
        rule: int,
        ctm: mupdf.fz_matrix,
        *args: float,
    ) -> None:
        """Discard earlier text only when a solid rectangle replaces it all."""
        if (
            self._ink.is_empty
            or self._hidden is not None
            or args[_ALPHA] != 1
            or not mupdf.ll_fz_path_is_rect(path, ctm)
        ):
            return
        area = _rect(mupdf.ll_fz_bound_path(path, None, ctm)) & self.clips[-1]
        if area.contains(self._ink):
            mupdf.fz_close_device(self.device)
            self._start_text()

    @_guard_callback
    def fill_text(
        self, _ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Keep the whole span for the visibility check, including clipped ends."""
        if not self._paints(args[_ALPHA]):
            return
        super().fill_text(_ctx, text, ctm, *args)
        if self.failed or self._masked_run():
            return
        for _, box in self.result[self._operation :]:
            self._ink |= pymupdf.Rect(box) & self.clips[-1]
        mupdf._mupdf.ll_fz_fill_text(self.device.m_internal, text, ctm, *args)


class _PageText(mupdf.FzDevice2):
    """Measure the page without letting covered letters change line breaks."""

    def __init__(self, *, device: mupdf.FzDevice, shown: _ShownText) -> None:
        """Use the same page, transform and order as the visibility check."""
        super().__init__()
        self._mask_depth = 0
        self.use_virtual_begin_mask()
        self.use_virtual_end_mask()
        self.use_virtual_fill_path()
        self.use_virtual_fill_text()
        self.use_virtual_stroke_path()
        self.device = device
        self.failed = False
        self.runs = iter(shown.runs)
        self._omit = shown.omitted
        self._spaces = shown.spaces

    def _letters(self, *, run: range, text: mupdf.fz_text) -> mupdf.FzText:
        """Copy the remaining glyphs with their original advances and direction."""
        # A space before a covered word must not extend the label's box.
        kept = [i for i in run if i not in self._omit and i not in self._spaces]
        result = mupdf.fz_new_text()
        if not kept:
            return result
        position = run.start - 1
        current = text.head
        while current:
            span = mupdf.FzTextSpan(current)
            matrix = span.trm()
            font = span.font()
            for index in range(span.m_internal.len):
                item = span.items(index)
                # Extra characters of a ligature belong to the preceding glyph.
                if item.gid >= 0:
                    position += 1
                if not kept[0] <= position <= kept[-1] or position in self._omit:
                    continue
                matrix.e, matrix.f = item.x, item.y
                mupdf.fz_show_glyph_aux(
                    adv=item.adv,
                    bidi_level=span.m_internal.bidi_level,
                    cid=item.cid,
                    font=font,
                    glyph=item.gid,
                    lang=span.m_internal.language,
                    markup_dir=span.m_internal.markup_dir,
                    text=result,
                    trm=matrix,
                    unicode=item.ucs,
                    wmode=span.m_internal.wmode,
                )
            current = current.next
        if position + 1 != run.stop:
            self.failed = True
        return result

    def begin_mask(self, *_args: object) -> None:
        """Keep mask lettering and paths out of page layout."""
        self._mask_depth += 1

    def end_mask(self, *_args: object) -> None:
        """Resume page measurement after the mask definition."""
        self._mask_depth -= 1

    @_guard_callback
    def fill_path(self, _ctx: object, *args: object) -> None:
        """Keep drawn rules available to the style measurement."""
        if not self._mask_depth and args[_ALPHA]:
            mupdf._mupdf.ll_fz_fill_path(self.device.m_internal, *args)

    @_guard_callback
    def fill_text(
        self, _ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Leave intact runs to MuPDF and exclude covered glyphs before grouping."""
        if self._mask_depth:
            return
        run = next(self.runs)
        if not run:
            return
        if not self._omit.isdisjoint(run):
            letters = self._letters(run=run, text=text)
            if not letters.m_internal.head:
                return
            text = letters.m_internal
        mupdf._mupdf.ll_fz_fill_text(self.device.m_internal, text, ctm, *args)

    @_guard_callback
    def stroke_path(self, _ctx: object, *args: object) -> None:
        """Preserve MuPDF's underline and strikethrough marks."""
        if not self._mask_depth and args[_ALPHA]:
            mupdf._mupdf.ll_fz_stroke_path(self.device.m_internal, *args)


def _appearance(*, box: pymupdf.Rect, shape: mupdf.PdfObj) -> bytes:
    """Compare control graphics on white without ever removing page paint.

    The temporary page contains just a reference copy of one normal appearance.
    Its rectangle has the same subpixel alignment as the displayed widget.
    """

    bounds = box.irect
    rect = box * pymupdf.Matrix(1, 0, 0, -1, -bounds.x0, bounds.y1)
    with pymupdf.open() as sample:
        page = sample.new_page(height=bounds.height, width=bounds.width)
        copied = mupdf.pdf_graft_object(
            dst=mupdf.pdf_document_from_fz_document(sample.this), obj=shape
        )
        xref = sample.get_new_xref()
        sample.update_object(
            text=(
                f"<</Type/Annot/Subtype/Stamp/Rect [{' '.join(map(str, rect))}]"
                f"/AP<</N {copied.pdf_to_num()} 0 R>>>>"
            ),
            xref=xref,
        )
        sample.xref_set_key(key="Annots", value=f"[{xref} 0 R]", xref=page.xref)
        page = sample.reload_page(page)
        # MuPDF clips the form once to its own box. A second clip or a
        # transparency group can mask just the mark.
        paths = page.get_drawings(extended=True)
        if [p["type"] for p in paths if p["type"] in {"clip", "group"}] != ["clip"]:
            return b""
        return page.get_pixmap(colorspace=pymupdf.csGRAY).samples


def _box_contrast(box: pymupdf.Rect, *, image: pymupdf.Pixmap) -> bool:
    """Skip a second sample if even the whole box has too little contrast."""
    colors = image.color_count(clip=box, colors=True)
    return any(
        max(channel) - min(channel) >= _MIN_CONTRAST
        for channel in zip(*colors, strict=True)
    )


def _contrast(
    box: pymupdf.Rect,
    *,
    glyph: _Glyph,
    image: pymupdf.Pixmap,
    scale: pymupdf.Matrix,
) -> bool:
    """Check the displayed colors only where this glyph paints the page."""
    pixels = (box * scale).irect & image.irect
    if pixels.is_empty:
        return False
    mask = _coverage(pixels, draw=glyph.draw, scale=scale)
    samples = image.samples_mv
    channels, stride, width = image.n, image.stride, pixels.width
    start = (pixels.y0 - image.y) * stride + (pixels.x0 - image.x) * channels
    low, high = [255] * channels, [0] * channels
    # Antialiased edges show the contrast between ink and paper. Ignore
    # neighboring marks in holes and outside the outline, even inside the box.
    for offset, coverage in enumerate(mask):
        if coverage < _MIN_COVERAGE:
            continue
        row, col = divmod(offset, width)
        pos = start + row * stride + col * channels
        for channel in range(channels):
            value = samples[pos + channel]
            low[channel] = min(low[channel], value)
            high[channel] = max(high[channel], value)
            if high[channel] - low[channel] >= _MIN_CONTRAST:
                return True
    return False


def _control_shapes(
    *, page: pymupdf.Page, widget: pymupdf.Widget
) -> tuple[bool, mupdf.PdfObj, mupdf.PdfObj] | None:
    """Find the declared normal states before checking their displayed paint."""

    if page.parent is None:
        return None
    doc = mupdf.pdf_document_from_fz_document(page.parent.this)
    field = mupdf.pdf_load_object(doc=doc, num=widget.xref)
    normal = field.pdf_dict_getp("AP/N")
    state = field.pdf_dict_gets("AS")
    if (
        not state.pdf_is_name()
        or normal.pdf_dict_len() != _CONTROL_STATES
        or not field.pdf_dict_gets("OC").pdf_is_null()
        or field.pdf_dict_gets("F").pdf_to_int()
        & (
            pymupdf.PDF_ANNOT_IS_INVISIBLE
            | pymupdf.PDF_ANNOT_IS_NO_VIEW
            | pymupdf.PDF_ANNOT_IS_HIDDEN
            | pymupdf.PDF_ANNOT_IS_TOGGLE_NO_VIEW
        )
    ):
        return None

    shapes = {
        normal.pdf_dict_get_key(i).pdf_to_name(): normal.pdf_dict_get_val(i)
        for i in range(_CONTROL_STATES)
    }
    shown = state.pdf_to_name()
    if shown not in shapes or "Off" not in shapes:
        return None
    active = shapes.pop(shown)
    other = next(iter(shapes.values()))
    if active.pdf_to_num() == other.pdf_to_num() or not all(
        shape.pdf_is_stream()
        and shape.pdf_dict_gets("Subtype").pdf_to_name() == "Form"
        and shape.pdf_dict_gets("OC").pdf_is_null()
        and not mupdf.pdf_xobject_bbox(shape).fz_is_empty_rect()
        and _self_contained(doc=doc, shape=shape)
        for shape in (active, other)
    ):
        return None

    return shown != "Off", active, other


def _control_state(*, page: pymupdf.Page, widget: pymupdf.Widget) -> bool | None:
    """Match a displayed control to its active normal appearance only."""

    shapes = _control_shapes(page=page, widget=widget)
    if shapes is None:
        return None
    checked, active, other = shapes
    rect = pymupdf.Rect(widget.rect)
    box = rect * _SAMPLE_SCALE
    if max(box.width, box.height) > _MAX_CONTROL_SIDE:
        return None
    displayed = page.get_pixmap(
        clip=rect * page.rotation_matrix,
        colorspace=pymupdf.csGRAY,
        matrix=page.derotation_matrix * _SAMPLE_SCALE,
    )
    if displayed.irect != box.irect or not _box_contrast(box, image=displayed):
        return None
    ink = _appearance(box=box, shape=active)
    if not ink or max(ink) - min(ink) < _MIN_CONTRAST:
        return None
    if _distinct(
        active=ink,
        box=box,
        displayed=displayed,
        other=_appearance(box=box, shape=other),
    ):
        return checked
    return None


def _coverage(box: pymupdf.IRect, *, draw: _Draw, scale: pymupdf.Matrix) -> bytes:
    """Draw a shape on a blank mask and give how much of each pixel it paints."""
    mask = mupdf.fz_new_pixmap_with_bbox(
        alpha=1,
        bbox=mupdf.FzIrect(*box),
        colorspace=mupdf.FzColorspace(None),
        seps=mupdf.FzSeparations(),
    )
    mupdf.fz_clear_pixmap(mask)
    device = mupdf.fz_new_draw_device(dest=mask, transform=mupdf.FzMatrix(*scale))
    try:
        draw(dev=device)
    finally:
        mupdf.fz_close_device(device)
    return bytes(mupdf.fz_pixmap_samples_memoryview(mask))


def _covered(box: pymupdf.Rect, *, overlaps: list[pymupdf.Rect]) -> bool:
    """Allow several later marks to cover one glyph together.

    A glyph hidden at its corners and center leaves the layout, so it cannot join or
    split a visible line. Any other overlap keeps it there and rules out its span.
    """
    return all(
        any(area.x0 <= x <= area.x1 and area.y0 <= y <= area.y1 for area in overlaps)
        for x, y in (box.tl, box.tr, box.bl, box.br, (box.tl + box.br) / 2)
    )


def _distinct(
    *, active: bytes, box: pymupdf.Rect, displayed: pymupdf.Pixmap, other: bytes
) -> bool:
    """Require agreement with the displayed interior and a visible difference."""

    if len(active) != len(other):
        return False
    margin = round(_CONTROL_MARGIN * _SAMPLE_DPI / 72)
    pixels = displayed.samples_mv
    width = displayed.width
    differs = False
    # The pixmap rounds outward. A partial edge pixel can still include
    # part of the printed frame after removing the margin.
    left = math.ceil(box.x0) - displayed.x + margin
    right = math.floor(box.x1) - displayed.x - margin
    top = math.ceil(box.y0) - displayed.y + margin
    bottom = math.floor(box.y1) - displayed.y - margin
    for row in range(top, bottom):
        for col in range(left, right):
            i = row * width + col
            if abs(pixels[i] - active[i]) >= _MIN_CONTRAST:
                return False
            if abs(pixels[i] - other[i]) >= _MIN_CONTRAST:
                differs = True
    return differs


def _field_blocks(
    *, flags: int, page: pymupdf.Page, widget: mupdf.PdfAnnot
) -> list[dict[str, Any]]:
    """Keep a frontmost widget's lines separate from earlier text at the same spot."""

    # Read the drawing. The stored value can differ from what the field shows, and
    # MuPDF can merge letters even across a solid fill in the same field.
    paint = _FieldPaint(bounds=page.rect * page.derotation_matrix, flags=flags)
    try:
        with _recording(paint) as cookie:
            mupdf.pdf_run_annot(
                annot=widget,
                cookie=cookie,
                ctm=mupdf.FzMatrix(*page.derotation_matrix),
                dev=paint,
            )
    finally:
        mupdf.fz_close_device(paint.device)
    if paint.failed or not paint.complete:
        return []
    blocks = pymupdf.TextPage(paint.text).extractRAWDICT()["blocks"]
    for block in blocks:
        block["widget_xref"] = widget.pdf_annot_obj().pdf_to_num()
        block["listbox"] = widget.pdf_widget_type() == pymupdf.PDF_WIDGET_TYPE_LISTBOX
    return blocks


def _field_widgets(page: pymupdf.Page, *, kept: "PageMeasurements") -> _Fields:
    """Find frontmost text and choice widgets in the page's paint order."""

    # Include inline widgets even when they have no object number and
    # PyMuPDF cannot load them individually.
    widgets = []
    widget = mupdf.pdf_page_from_fz_page(page.this).pdf_first_widget()
    while widget:
        box = pymupdf.Rect(widget.pdf_bound_widget()) * page.derotation_matrix
        widgets.append((widget, box))
        widget = widget.pdf_next_widget()

    excluded = [annot.rect for annot in page.annots()]
    controls = []
    covered = []
    front = []
    later = []
    for widget, box in reversed(widgets):
        if _masked(page=page, widget=widget):
            excluded.append(box)
            covered.append(box)
        elif widget.pdf_widget_type() in _CONTROL_TYPES:
            controls.append((widget.pdf_annot_obj().pdf_to_num(), box))
        elif widget.pdf_widget_type() in TEXT_FIELDS:
            if any(box.intersects(other) for other in later):
                covered.append(box)
            else:
                front.append((widget, box))
        later.append(box)
    front.reverse()
    known = kept.controls(page) if controls else {}
    return _Fields(
        covered=covered,
        excluded=excluded,
        front=front,
        uncertain=[box for xref, box in controls if xref not in known],
    )


def _filter_spans(
    blocks: list[dict[str, Any]],
    *,
    excluded: list[pymupdf.Rect],
    visible: set[_Character],
) -> set[_Character]:
    """Keep whole spans with proven ink and return the characters used."""

    incomplete = set()
    used = set()
    for block in blocks:
        for line in block["lines"]:
            kept = []
            for span in line["spans"]:
                if span["alpha"] != _OPAQUE or any(
                    rect.intersects(span["bbox"]) for rect in excluded
                ):
                    continue
                chars = {
                    (ord(char["c"]), *char["origin"])
                    for char in span["chars"]
                    if not char["c"].isspace()
                }
                if chars <= visible:
                    span["text"] = "".join(char["c"] for char in span["chars"])
                    kept.append(span)
                    used.update(chars)
            if len(kept) != len(line["spans"]) and "widget_xref" in block:
                incomplete.add(block["widget_xref"])
            line["spans"] = kept
        block["lines"] = [line for line in block["lines"] if line["spans"]]
    # A surviving fragment cannot prove a full value. A list can still show
    # individual choices even when another row falls outside its window.
    for block in blocks:
        if block.get("widget_xref") in incomplete and not block["listbox"]:
            del block["widget_xref"]
    return used


def _isolated(
    *,
    annotations: list[pymupdf.Rect],
    box: pymupdf.Rect,
    page: pymupdf.Page,
    paint: list[tuple[str, _Cover]],
    widgets: list[pymupdf.Widget],
) -> bool:
    """Allow a narrow printed frame, with separate checks on its interior."""

    if box.is_empty or not page.rect.contains(box * page.rotation_matrix):
        return False
    if any(box.intersects(rect) for rect in annotations):
        return False
    if sum(box.intersects(peer.rect) for peer in widgets) != 1:
        return False
    margin = _CONTROL_MARGIN
    frame = pymupdf.Rect(
        box.x0 - margin, box.y0 - margin, box.x1 + margin, box.y1 + margin
    )
    return not any(
        kind != "ignore-text"
        and not cover.bounds.is_empty
        and cover.intersects(box)
        and not (
            kind == "frame"
            and cover.bounds.contains(box)
            and frame.contains(cover.bounds)
        )
        for kind, cover in paint
    )


def _masked(*, page: pymupdf.Page, widget: mupdf.PdfAnnot) -> bool:
    """Exclude masked or unreadable fields without losing other fields."""

    xref = widget.pdf_annot_obj().pdf_to_num()
    if not xref:
        return True
    try:
        field = page.load_widget(xref)
    except Exception:
        return True
    return bool(
        field.field_display in HIDDEN_DISPLAYS
        or field.field_flags & pymupdf.PDF_TX_FIELD_IS_PASSWORD
        or widget.pdf_annot_flags() & pymupdf.PDF_ANNOT_IS_INVISIBLE
    )


def _measure_text(
    *, flags: int, page: pymupdf.Page, shown: _ShownText
) -> pymupdf.TextPage:
    """Group displayed runs only after separating coincident layers."""
    text = mupdf.FzStextPage(mupdf.FzRect(*shown.bounds))
    device = mupdf.fz_new_stext_device(options=mupdf.FzStextOptions(flags), page=text)
    layout = _PageText(device=device, shown=shown)
    cookie = mupdf.FzCookie()
    try:
        mupdf.fz_run_page(
            page.this, layout, mupdf.FzMatrix(*page.derotation_matrix), cookie
        )
    finally:
        mupdf.fz_close_device(layout)
        mupdf.fz_close_device(device)
    if cookie.errors() or layout.failed or next(layout.runs, None) is not None:
        raise ValueError("Inconsistent page text measurement.")
    return pymupdf.TextPage(text)


def _page_blocks(
    page: pymupdf.Page, *, kept: "PageMeasurements", styles: bool = False
) -> tuple[list[dict[str, Any]], pymupdf.TextPage | None] | None:
    """Share the layout with the survey. Withhold it if measurement failed."""
    # Replacement text doesn't match the drawn letters, so its line would be lost.
    flags = TEXT_FLAGS | pymupdf.TEXT_IGNORE_ACTUALTEXT
    if styles:
        flags |= pymupdf.TEXT_COLLECT_STYLES
    try:
        shown = kept._shown(page)
        measured = (
            _measure_text(flags=flags, page=page, shown=shown)
            if shown.remeasured
            else None
        )
    except Exception:
        # A failed measurement cannot authorize the original layer's counts.
        return None
    try:
        raw = (
            measured.extractRAWDICT()
            if measured is not None
            else page.get_text("rawdict", flags=flags)
        )
        blocks = raw["blocks"]
        if not blocks:
            return [], measured
        fields = _field_widgets(page, kept=kept)
        visible = shown.visible
        # MuPDF can merge coincident letters across widgets. Measure the
        # frontmost fields separately, then require ink on the ordinary
        # composite and keep each displayed character just once.
        field_blocks = [
            block
            for widget, box in fields.front
            if not any(box.intersects(rect) for rect in fields.excluded)
            for block in _field_blocks(flags=flags, page=page, widget=widget)
        ]
        used = _filter_spans(field_blocks, excluded=fields.excluded, visible=visible)
        # A hidden entry can share a span with a printed label. Separate
        # them before checking the label, even if the field painted over
        # its own entry. Frontmost values have their own evidence above.
        boxes = fields.uncertain + fields.covered
        front = [box for _, box in fields.front]
        remaining = visible - used
        if boxes or front:
            for block in blocks:
                for line in block["lines"]:
                    _trim_line(line, controls=boxes, front=front, visible=remaining)
        _filter_spans(blocks, excluded=fields.excluded + boxes, visible=remaining)
        blocks.extend(field_blocks)
    except Exception:
        # Malformed appearances and unsupported device operations cost only hints.
        return [], measured
    return blocks, measured


def _page_glyphs(*, bounds: pymupdf.Rect, page: pymupdf.Page) -> _Paint:
    """Require a complete paint sequence before matching glyph positions."""
    paint = _Paint(bounds)
    with _recording(paint) as cookie:
        mupdf.fz_run_page(
            page.this, paint, mupdf.FzMatrix(*page.derotation_matrix), cookie
        )
    if paint.failed:
        raise ValueError("Incomplete page paint measurement.")
    return paint


def _page_paint(
    page: pymupdf.Page,
) -> list[tuple[str, _Cover]]:
    """Collect page marks and their opacity without rendering a background."""

    # A control's own drawing is an annotation. With annotations included, every
    # control would count as covered by itself.
    device = _PagePaint(page.rect * page.derotation_matrix)
    with _recording(device) as cookie:
        matrix = mupdf.FzMatrix(*page.derotation_matrix)
        mupdf.fz_run_page_contents(
            cookie=cookie, dev=device, page=page.this, transform=matrix
        )
    if device.failed:
        raise ValueError("Incomplete control overlap measurement.")
    return [
        (str(kind), device.cover(box=pymupdf.Rect(box), index=index))
        for index, (kind, box) in enumerate(device.result)
    ]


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


@contextmanager
def _recording(device: _ClippedPaint) -> Generator[mupdf.FzCookie]:
    """Close the device after drawing, and count an incomplete drawing as failed."""
    cookie = mupdf.FzCookie()
    try:
        yield cookie
    finally:
        mupdf.fz_close_device(device)
    if cookie.errors() or len(device.clips) != 1:
        device.failed = True


def _rect(box: mupdf.fz_rect) -> pymupdf.Rect:
    """Give a native box as a PyMuPDF rectangle."""
    return pymupdf.Rect(box.x0, box.y0, box.x1, box.y1)


@quiet_pdf_messages
def _self_contained(*, doc: mupdf.PdfDocument, shape: mupdf.PdfObj) -> bool:
    """Require the appearance to work with only the resources copied with it."""

    # A form can inherit opacity, colors or other settings from the page even
    # in a document with no layers. Missing settings can make a hidden mark
    # appear in the temporary PDF. Check both forms before copying either one.
    resources = shape.pdf_dict_gets("Resources")
    check = _ControlResources(doc=doc, resources=resources)
    cookie = mupdf.FzCookie()
    try:
        check.pdf_process_contents(cookie=cookie, doc=doc, res=resources, stm=shape)
    finally:
        check.pdf_close_processor()
    return not check.failed and not cookie.errors()


def _tiles(box: pymupdf.Rect) -> list[tuple[int, int]]:
    """Index nearby candidates without comparing every pair of glyphs."""
    return [
        (x, y)
        for x in range(int(box.x0) // _TILE, int(box.x1) // _TILE + 1)
        for y in range(int(box.y0) // _TILE, int(box.y1) // _TILE + 1)
    ]


def _trim_line(
    line: dict[str, Any],
    *,
    controls: list[pymupdf.Rect],
    front: list[pymupdf.Rect],
    visible: set[_Character],
) -> None:
    """Separate a label from a field on the same baseline."""

    nearby = [box for box in controls if box.intersects(line["bbox"])]
    fields = [box for box in front if box.intersects(line["bbox"])]
    if not nearby and not fields:
        return

    def independent(char: dict[str, Any]) -> bool:
        """Keep printed letters whose bounds just touch a frontmost field."""

        if char["synthetic"] or any(box.intersects(char["bbox"]) for box in nearby):
            return False
        if not any(box.intersects(char["bbox"]) for box in fields):
            return True
        return (ord(char["c"]), *char["origin"]) in visible and not any(
            box.contains(char["origin"]) for box in fields
        )

    # MuPDF can append a mark and a space to the label, even within one
    # span. Trim only the ends of the line so spaces between words stay.
    outside = [
        (i, j)
        for i, span in enumerate(line["spans"])
        for j, char in enumerate(span["chars"])
        if independent(char)
    ]
    if not outside:
        line["spans"] = []
        return

    (first, start), (last, end) = outside[0], outside[-1]
    spans = line["spans"][first : last + 1]
    spans[-1]["chars"] = spans[-1]["chars"][: end + 1]
    spans[0]["chars"] = spans[0]["chars"][start:]
    bounds = pymupdf.Rect()
    for span in spans:
        area = pymupdf.Rect()
        for char in span["chars"]:
            area |= char["bbox"]
        span["bbox"] = (area.x0, area.y0, area.x1, area.y1)
        bounds |= area
    # The survey matches raw totals by the original box. Only the trimmed
    # box belongs to the label. Spans still crossing a control fail below.
    line["source_bbox"] = line["bbox"]
    line["bbox"] = (bounds.x0, bounds.y0, bounds.x1, bounds.y1)
    line["spans"] = spans


def _uncovered(
    paint: _Paint, *, bounds: pymupdf.Rect
) -> list[tuple[pymupdf.Rect, int, bool]]:
    """Walk backward to rule out glyphs under later marks and annotations."""
    later = defaultdict(list)
    candidates = []
    for index in reversed(range(len(paint.result))):
        kind, coords = paint.result[index]
        box = pymupdf.Rect(coords) & bounds
        if kind == "ignore-text":
            paint.invisible = True
            continue
        if box.is_empty:
            continue
        tiles = _tiles(box)
        if index in paint.glyphs:
            overlaps = [
                other.bounds
                for tile in tiles
                for op, other in later[tile]
                if kind != op and other.intersects(box)
            ]
            if overlaps and _covered(box, overlaps=overlaps):
                paint.omitted.add(index)
            else:
                candidates.append((box, index, bool(overlaps)))
        cover = paint.cover(box=box, index=index)
        # Keep fully clipped letters out of line layout as well as overlap checks.
        if (
            index not in paint.glyphs
            and (isinstance(kind, int) or kind == "stroke-text")
            and not cover.intersects(box)
        ):
            paint.omitted.add(index)
            continue
        for tile in tiles:
            later[tile].append((kind, cover))
    return candidates


def _visible(page: pymupdf.Page) -> _ShownText:
    """Match uncovered glyphs to contrast on the ordinary page image."""
    bounds = page.rect * page.derotation_matrix
    if max(bounds.width, bounds.height) > _MAX_SIDE:
        return _ShownText(bounds=bounds)
    paint = _page_glyphs(bounds=bounds, page=page)
    if not paint.glyphs:
        return _ShownText(bounds=bounds)

    candidates = _uncovered(paint, bounds=bounds)
    # A narrow stroke can land on whole pixels at 144 dpi. Check its edges
    # at 200 dpi when the box has contrast but the mask is uniform.
    visible = set()
    limit = _MAX_SAMPLE_SIDE / max(bounds.width, bounds.height)
    for dpi in (_SAMPLE_DPI, _SECOND_SAMPLE_DPI):
        if not candidates:
            break
        zoom = min(dpi / 72, limit)
        scale = pymupdf.Matrix(zoom, zoom)
        image = page.get_pixmap(matrix=page.derotation_matrix * scale)
        pending = []
        for box, index, overlap in candidates:
            glyph = paint.glyphs[index]
            # A partial overlap rules out the span. A blank box contributes
            # no letters to the layout, even under another blank glyph.
            if not overlap and _contrast(box, glyph=glyph, image=image, scale=scale):
                visible.update(glyph.chars)
            elif not _box_contrast(box * scale, image=image):
                paint.omitted.add(index)
            elif not overlap and dpi == _SAMPLE_DPI and zoom < limit:
                pending.append((box, index, False))
        candidates = pending
    characters = array("f", chain.from_iterable(visible))
    # Letters that leave no ink can share a span with a visible label. Lay the text out
    # again without them, or the label would be lost too.
    if not paint.omitted and not paint.invisible:
        return _ShownText(bounds=bounds, characters=characters)
    return _ShownText(
        bounds=bounds,
        characters=characters,
        omitted=frozenset(paint.omitted),
        remeasured=True,
        runs=tuple(paint.runs),
        spaces=frozenset(paint.spaces),
    )


class PageMeasurements:
    """Measure what each page of one open PDF displays once, and keep the results.

    They hold no native objects, so they can outlive a page. Only the thread that
    opened the PDF uses them.
    """

    def __init__(self) -> None:
        """Start with no page measured."""
        self._controls: dict[int | None, dict[int, bool]] = {}
        self._lines: dict[int | None, list[dict[str, Any]]] = {}
        self._text: dict[int | None, _ShownText | None] = {}

    def _shown(self, page: pymupdf.Page) -> _ShownText:
        """Decide once which letters show. Repeat a failure instead of retrying it."""
        index = page.number
        if index not in self._text:
            self._text[index] = None
            self._text[index] = _visible(page)
        shown = self._text[index]
        if shown is None:
            raise ValueError("Incomplete page paint measurement.")
        return shown

    def controls(self, page: pymupdf.Page) -> dict[int, bool]:
        """Return the states of the page's controls, from `visible_controls`."""
        index = page.number
        if index not in self._controls:
            self._controls[index] = visible_controls(page)
        return self._controls[index]

    def lines(self, page: pymupdf.Page) -> list[dict[str, Any]]:
        """Return the blocks `measure` keeps, measuring the page if needed."""
        if page.number not in self._lines:
            self.measure(page)
        return self._lines[page.number]

    def measure(
        self, page: pymupdf.Page
    ) -> tuple[list[dict[str, Any]], pymupdf.TextPage | None] | None:
        """Lay out the page's visible text and keep each line's text and position.

        Returns
        -------
        tuple[list[dict[str, Any]], pymupdf.TextPage | None] | None
            The blocks, and the layout they came from when it leaves out hidden
            letters. ``None`` when the page could not be measured.
        """
        result = _page_blocks(page, kept=self)
        blocks = result[0] if result is not None else []
        for block in blocks:
            for line in block["lines"]:
                # A page's characters take far more memory than its lines.
                line["spans"] = [{"text": span["text"]} for span in line["spans"]]
        self._lines[page.number] = blocks
        return result

    def release(self, page: pymupdf.Page) -> None:
        """Forget a page after its last use."""
        for kept in (self._controls, self._lines, self._text):
            kept.pop(page.number, None)


def visibility_sha256() -> str:
    """Identify the rules that decide which text and form fields are visible.

    Returns
    -------
    str
        The digest, which changes when the rules or PyMuPDF do.
    """

    return fingerprint(
        {
            "control_margin": _CONTROL_MARGIN,
            "control_states": _CONTROL_STATES,
            "control_types": _CONTROL_TYPES,
            "max_control_side": _MAX_CONTROL_SIDE,
            "max_mask_pixels": _MAX_MASK_PIXELS,
            "max_sample_side": _MAX_SAMPLE_SIDE,
            "max_side": _MAX_SIDE,
            "minimum_contrast": _MIN_CONTRAST,
            "minimum_coverage": _MIN_COVERAGE,
            "opaque": _OPAQUE,
            "renderer": [pymupdf.VersionBind, pymupdf.VersionFitz],
            "sample_dpi": [_SAMPLE_DPI, _SECOND_SAMPLE_DPI],
            "text_fields": TEXT_FIELDS,
            "text_flags": TEXT_FLAGS | pymupdf.TEXT_IGNORE_ACTUALTEXT,
            "visibility_version": VISIBILITY_VERSION,
        }
    )


def visible_blocks(
    page: pymupdf.Page, *, kept: PageMeasurements | None = None, styles: bool = False
) -> list[dict[str, Any]]:
    """Keep complete measured spans with displayed ink for every printed character."""
    result = _page_blocks(page, kept=kept or PageMeasurements(), styles=styles)
    return result[0] if result is not None else []


def visible_controls(page: pymupdf.Page) -> dict[int, bool]:
    """Return only states with visible ink attributable to one control.

    A printed outline can surround a widget. Any other intersecting page mark,
    annotation or widget makes the state uncertain. Never sample a covered field.
    """

    try:
        widgets = list(page.widgets())
        controls = [
            widget
            for widget in widgets
            if widget.field_type in _CONTROL_TYPES
            and widget.field_display not in HIDDEN_DISPLAYS
            and not widget.field_flags & pymupdf.PDF_TX_FIELD_IS_PASSWORD
        ]
        if not controls or any(not ref for ref, *_ in page.annot_xrefs()):
            return {}
        paint = _page_paint(page)
        annotations = [annotation.rect for annotation in page.annots()]
    except _FIELD_ERRORS:
        # Without the other bounds no control on this page is proven isolated.
        return {}

    states = {}
    for widget in controls:
        box = widget.rect
        try:
            if not _isolated(
                annotations=annotations,
                box=box,
                page=page,
                paint=paint,
                widgets=widgets,
            ):
                continue
            state = _control_state(page=page, widget=widget)
        except _FIELD_ERRORS:
            # Unsupported or broken appearances cost only this measurement.
            state = None
        if state is not None:
            states[widget.xref] = state
    return states


def visible_graphics(
    page: pymupdf.Page, *, kept: "PageMeasurements"
) -> tuple[list[pymupdf.Rect], dict[int, tuple[str, pymupdf.Rect]]]:
    """Find the lines and shapes that nothing drawn later covers.

    Parameters
    ----------
    page
        The page.
    kept
        The text and form fields already measured on the page.

    Returns
    -------
    tuple[list[pymupdf.Rect], dict[int, tuple[str, pymupdf.Rect]]]
        The areas that form fields cover, and each visible graphic's kind and box by its
        place in the paint order. Both are empty when the page cannot be measured.
    """
    try:
        if any(
            not ref and kind == pymupdf.PDF_ANNOT_WIDGET
            for ref, kind, *_ in page.annot_xrefs()
        ):
            return [], {}
        fields = _field_widgets(page, kept=kept)
        boxes = fields.covered + fields.uncertain
        bounds = page.rect * page.derotation_matrix
        if max(bounds.width, bounds.height) > _MAX_SIDE:
            return [], {}
        device = _GraphicPaint(bounds)
        matrix = mupdf.FzMatrix(*page.derotation_matrix)
        with _recording(device) as cookie:
            # PyMuPDF draws in this order and numbers its drawings by it. Another order
            # would match them to the wrong marks.
            mupdf.fz_run_page_contents(page.this, device, matrix, cookie)
            mupdf.fz_run_page_annots(page.this, device, matrix, cookie)
            before_widgets = len(device.result)
            mupdf.fz_run_page_widgets(page.this, device, matrix, cookie)
        if device.failed:
            return [], {}
        limit = before_widgets if boxes else len(device.result)
        return boxes, device.visible(limit)
    except _FIELD_ERRORS:
        # Unknown positions prevent attribution anywhere on this page.
        return [], {}
