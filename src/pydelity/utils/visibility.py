"""Match measured characters to visible paint before deriving page hints."""

# Standard Library
import math
import sys

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import wraps
from typing import Any, Concatenate

# Third Party Library
import pymupdf

from pymupdf import mupdf

# Package Library
from pydelity.utils.fingerprints import fingerprint
from pydelity.utils.pdf import TEXT_FLAGS, _quiet_pdf_messages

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
_MAX_CONTROL_SIDE = 1024
# Bound the work for a single-channel opacity or clipping mask.
_MAX_MASK_PIXELS = 3000 * 3000
_MAX_SIDE = 20_000
_MIN_CONTRAST = 24
_MIN_COVERAGE = 16
_OPAQUE = 255
_SAMPLE_DPI = 144
_TEXT_FIELDS = (
    pymupdf.PDF_WIDGET_TYPE_COMBOBOX,
    pymupdf.PDF_WIDGET_TYPE_LISTBOX,
    pymupdf.PDF_WIDGET_TYPE_TEXT,
)
_TILE = 32

type _Character = tuple[int, float, float]

VISIBILITY_SHA256 = fingerprint(
    {
        "controls": [
            "isolated widget, normal appearances, displayed ink and distinct interiors",
            "reject overlap and extra clips, count visible spans",
            "allow only thin rectangular frames outside whole interior pixels",
            "separate labels from uncertain controls and text and choice fields",
            "check path clips, image and soft masks, groups and shading over graphics",
            "at uncertain controls require independent page or annotation graphics",
            "require self-contained resources and visible layers for both appearances",
            _CONTROL_MARGIN,
            _CONTROL_STATES,
            _MAX_CONTROL_SIDE,
        ],
        "glyphs": [
            "uncovered glyph coverage with displayed contrast and complete spans",
            "measure image, path and text coverage inside clips at overlaps",
            "require exposed ink on shaped fills, stencils and transformed images",
            "exclude covered glyphs before measuring page lines and replacements",
            "ignore transparent paint, groups and empty opacity masks",
            _MAX_MASK_PIXELS,
            "keep complete field spans after opaque replacement of earlier text",
            "keep visible list options without inferring a selection",
            _MAX_SIDE,
            _MIN_COVERAGE,
            TEXT_FLAGS | pymupdf.TEXT_IGNORE_ACTUALTEXT,
        ],
        "minimum_contrast": _MIN_CONTRAST,
        "renderer": [pymupdf.VersionBind, pymupdf.VersionFitz],
        "sample_dpi": _SAMPLE_DPI,
    }
)
VISIBLE_PAGE = (
    "Use only the displayed pages and supplied evidence. Never search the PDF for "
    "hidden layers, covered text or undisplayed form values."
)


@dataclass
class _Clip:
    """Limit possible covers without treating a complex clip as proof of ink."""

    bounds: pymupdf.Rect
    start: int
    letters: "_Glyph | None" = None
    shape: tuple[mupdf.FzPath, int, mupdf.FzMatrix] | None = None
    soft: mupdf.FzDisplayList | None = None
    stencil: tuple[mupdf.FzImage, mupdf.FzMatrix] | None = None
    stroke: mupdf.FzStrokeState | None = None

    def _mask(self, box: pymupdf.IRect) -> bytes | None:
        """Measure only geometry or opacity on a blank mask."""
        if (
            not self.sampled
            or box.is_empty
            or box.width * box.height > _MAX_MASK_PIXELS
        ):
            return None
        zoom = _SAMPLE_DPI / 72
        if self.letters is not None:
            return self.letters.mask(box=box, scale=pymupdf.Matrix(zoom, zoom))
        empty = mupdf.FzColorspace(None)
        mask = mupdf.fz_new_pixmap_with_bbox(
            alpha=1,
            bbox=mupdf.FzIrect(*box),
            colorspace=empty,
            seps=mupdf.FzSeparations(),
        )
        mupdf.fz_clear_pixmap(mask)
        draw = mupdf.fz_new_draw_device(
            dest=mask, transform=mupdf.FzMatrix(zoom, 0, 0, zoom, 0, 0)
        )
        try:
            if self.shape is not None:
                path, rule, transform = self.shape
                if self.stroke is None:
                    mupdf.fz_fill_path(
                        alpha=1,
                        color=None,
                        color_params=mupdf.FzColorParams(),
                        colorspace=empty,
                        ctm=transform,
                        dev=draw,
                        even_odd=rule,
                        path=path,
                    )
                else:
                    mupdf.fz_stroke_path(
                        alpha=1,
                        color=None,
                        color_params=mupdf.FzColorParams(),
                        colorspace=empty,
                        ctm=transform,
                        dev=draw,
                        path=path,
                        stroke=self.stroke,
                    )
            elif self.soft is not None:
                cookie = mupdf.FzCookie()
                mupdf.fz_run_display_list(
                    cookie=cookie,
                    ctm=mupdf.FzMatrix(1, 0, 0, 1, 0, 0),
                    dev=draw,
                    list=self.soft,
                    scissor=mupdf.FzRect(*self.bounds),
                )
                if cookie.errors():
                    raise ValueError("Incomplete opacity measurement.")
            elif self.stencil is not None:
                image, transform = self.stencil
                mupdf.fz_fill_image_mask(
                    alpha=1,
                    color=None,
                    color_params=mupdf.FzColorParams(),
                    colorspace=empty,
                    ctm=transform,
                    dev=draw,
                    image=image,
                )
        finally:
            mupdf.fz_close_device(draw)
        return bytes(mupdf.fz_pixmap_samples_memoryview(mask))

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
        zoom = _SAMPLE_DPI / 72
        left, top = x * zoom, y * zoom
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
        limit = cls(bounds=pymupdf.Rect(box.x0, box.y0, box.x1, box.y1), start=start)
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
                    limit.stencil = (source, mupdf.FzMatrix(ctm))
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
        box = mupdf.ll_fz_bound_path(path, stroke, ctm)
        limit = cls(bounds=pymupdf.Rect(box.x0, box.y0, box.x1, box.y1), start=start)
        if stroke is None and mupdf.ll_fz_path_is_rect(path, ctm):
            return limit
        limit.shape = (
            mupdf.FzPath(mupdf.ll_fz_keep_path(path)),
            rule,
            mupdf.FzMatrix(ctm),
        )
        if stroke is not None:
            limit.stroke = mupdf.FzStrokeState(mupdf.ll_fz_keep_stroke_state(stroke))
        return limit

    @property
    def sampled(self) -> bool:
        """Return whether the clip needs more than a bounds check."""
        return (
            self.letters is not None
            or self.shape is not None
            or self.soft is not None
            or self.stencil is not None
        )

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
        return cls(
            bounds=pymupdf.Rect(box.x0, box.y0, box.x1, box.y1),
            letters=letters,
            start=start,
        )

    @property
    def threshold(self) -> int:
        """Distinguish opaque masks from shapes with any ink at a point."""
        # MuPDF can render a solid opacity mask as 254.
        if self.soft is not None or self.stencil is not None:
            return _OPAQUE - _MIN_CONTRAST
        return 0

    def trim(
        self, *, marks: list[tuple[int | str, tuple[float, ...]]], omitted: set[int]
    ) -> None:
        """Keep only the part of each later mark that could cover earlier ink."""
        if self.start == len(marks):
            return

        # A large clip can surround just one letter. Sample only the area
        # occupied by marks inside it.
        zoom = _SAMPLE_DPI / 72
        scale = pymupdf.Matrix(zoom, zoom)
        bounds = pymupdf.Rect()
        if self.sampled:
            for index in range(self.start, len(marks)):
                bounds |= pymupdf.Rect(marks[index][1]) & self.bounds
        box = (bounds * scale).irect
        mask = self._mask(box)

        for index in range(self.start, len(marks)):
            kind, coords = marks[index]
            area = pymupdf.Rect(coords)
            shown = area & self.bounds
            if mask is not None and not shown.is_empty:
                region = (shown * scale).irect & box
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

    def hide(
        self, *, box: pymupdf.IRect, ink: bytearray, scale: pymupdf.Matrix
    ) -> None:
        """Remove possible coverage from an earlier graphic's geometry."""
        region = (self.bounds * scale).irect & box
        if region.is_empty:
            return
        clips = self.clips if self.path is None else (*self.clips, self.path)
        masks = []
        # Above the sampling budget the whole overlap remains a possible cover.
        if region.width * region.height * len(clips) <= _MAX_MASK_PIXELS:
            for clip in clips:
                pixels = clip._mask(region)
                if pixels is not None:
                    masks.append((pixels, clip.threshold))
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
        clips = self.clips if self.path is None else (*self.clips, self.path)
        if not clips:
            return True
        zoom = _SAMPLE_DPI / 72
        region = ((self.bounds & box) * pymupdf.Matrix(zoom, zoom)).irect
        if (
            region.is_empty
            or region.width * region.height * len(clips) > _MAX_MASK_PIXELS
        ):
            return True

        # A mark and its clip can reach the region on different sides.
        masks = []
        for clip in clips:
            pixels = clip._mask(region)
            if pixels is not None:
                if not any(pixels):
                    return False
                masks.append(pixels)
        return len(masks) <= 1 or any(all(pixel) for pixel in zip(*masks, strict=True))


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

    def mask(self, *, box: pymupdf.IRect, scale: pymupdf.Matrix) -> bytes:
        """Rasterize only the glyph's coverage at the displayed pixel positions."""
        empty = mupdf.FzColorspace(None)
        mask = mupdf.fz_new_pixmap_with_bbox(
            alpha=1,
            bbox=mupdf.FzIrect(*box),
            colorspace=empty,
            seps=mupdf.FzSeparations(),
        )
        mupdf.fz_clear_pixmap(mask)
        draw = mupdf.fz_new_draw_device(dest=mask, transform=mupdf.FzMatrix(*scale))
        try:
            if self.fill:
                mupdf.fz_fill_text(
                    alpha=1,
                    color=(0,),
                    color_params=mupdf.FzColorParams(),
                    colorspace=pymupdf.csGRAY.this,
                    ctm=self.transform,
                    dev=draw,
                    text=self.text,
                )
            if self.stroke is not None:
                mupdf.fz_stroke_text(
                    alpha=1,
                    color=None,
                    color_params=mupdf.FzColorParams(),
                    colorspace=empty,
                    ctm=self.transform,
                    dev=draw,
                    stroke=self.stroke,
                    text=self.text,
                )
        finally:
            mupdf.fz_close_device(draw)
        return bytes(mupdf.fz_pixmap_samples_memoryview(mask))


def _guard_callback[Device: "_ClippedPaint | _ControlResources", **P](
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
    """Track the rectangular clips that can display a mark on the page."""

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
        box = mupdf.ll_fz_transform_rect(mupdf.fz_unit_rect, ctm)
        path = mupdf.fz_new_path()
        mupdf.fz_rectto(path, 0, 0, 1, 1)
        return _Clip(
            bounds=pymupdf.Rect(box.x0, box.y0, box.x1, box.y1),
            shape=(path, 0, mupdf.FzMatrix(ctm)),
            start=index,
        )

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
        clip = pymupdf.Rect(area.x0, area.y0, area.x1, area.y1)
        self.clips.append(
            pymupdf.Rect() if knockout or blend or alpha != 1 else self.clips[-1] & clip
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
    def fill_shade(
        self,
        /,
        ctx: object,
        shade: object,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Record the bounds of shaded paint."""
        self._record(box=mupdf.ll_fz_bound_shade(shade, ctm), kind="fill-shade")

    @_guard_callback
    def ignore_text(
        self, ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix
    ) -> None:
        """Keep nonprinting text in the sequence for layout measurement."""
        self._record(box=mupdf.ll_fz_bound_text(text, None, ctm), kind="ignore-text")

    @_guard_callback
    def pop_clip(self, *_args: object) -> None:
        """Restore the previous clip after a path, group or tile."""
        self._limits.pop(len(self.clips), None)
        self.clips.pop()

    end_group = end_tile = pop_clip


class _SoftMask:
    """Record the drawing operations that determine a soft mask's opacity."""

    def __init__(self, *, args: tuple[object, ...], depth: int) -> None:
        """Keep the PDF's alpha or luminosity rule and its background."""
        area = args[1]
        if not isinstance(area, mupdf.fz_rect):
            raise ValueError("Missing mask bounds.")
        self._bounds = pymupdf.Rect(area.x0, area.y0, area.x1, area.y1)
        self.depth = depth
        self._paths = mupdf.fz_new_display_list(mupdf.FzRect(*self._bounds))
        self._device = mupdf.fz_new_list_device(self._paths)
        mupdf._mupdf.ll_fz_begin_mask(self._device.m_internal, *args[1:])

    def finish(self, *, start: int, transfer: object) -> _Clip:
        """Apply the mask to a solid rectangle for isolated opacity samples."""
        limit = _Clip(bounds=self._bounds, start=start)
        try:
            if transfer is None:
                mupdf.fz_end_mask(self._device)
            else:
                self.record(args=(transfer,), name="end_mask_tr")
            path = mupdf.fz_new_path()
            mupdf.fz_rectto(path, *self._bounds)
            mupdf.fz_fill_path(
                alpha=1,
                color=None,
                color_params=mupdf.FzColorParams(),
                colorspace=mupdf.FzColorspace(None),
                ctm=mupdf.FzMatrix(1, 0, 0, 1, 0, 0),
                dev=self._device,
                even_odd=0,
                path=path,
            )
            limit.soft = self._paths
            mupdf.fz_pop_clip(self._device)
        finally:
            mupdf.fz_close_device(self._device)
        return limit

    def record(self, *, args: tuple[object, ...], name: str) -> None:
        """Send only mask construction to the opacity display list."""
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
        shapes = (
            [mask]
            if mask is not None
            and (mask.stencil is not None or mask.letters is not None)
            else []
        )
        path = mask if mask is not None and mask.shape is not None else None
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
        zoom = _SAMPLE_DPI / 72
        scale = pymupdf.Matrix(zoom, zoom)
        region = (box * scale).irect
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
                cover.hide(box=region, ink=ink, scale=scale)
        return max(ink, default=0) >= _MIN_COVERAGE

    def _image(
        self, *, alpha: object, ctm: mupdf.fz_matrix, image: object, kind: str
    ) -> None:
        """Keep the sequence number even when the image makes no mark."""
        index = len(self.result)
        self._record(box=mupdf.ll_fz_transform_rect(mupdf.fz_unit_rect, ctm), kind=kind)
        if not alpha:
            return
        mask = self._image_mask(ctm=ctm, image=image, index=index, kind=kind)
        if mask is not None:
            if mask.bounds.is_empty:
                return
            if alpha == 1:
                self._cover(box=mask.bounds, index=index, mask=mask)
            if mask.sampled:
                self._mark(alpha=alpha, covers=False, mask=mask)
        else:
            self._mark(alpha=alpha, covers=alpha == 1)

    def _mark(self, *, alpha: object, covers: bool, mask: _Clip | None = None) -> None:
        """Require a displayed placement and limit covering ink to its clip."""
        index = len(self.result) - 1
        kind, coords = self.result[index]
        box = pymupdf.Rect(coords)
        clip = self.clips[-1]
        if covers:
            self._cover(box=box, index=index, mask=mask)
        if not alpha or clip.is_empty or not clip.intersects(box):
            return
        # The same printed edge can differ slightly after transformation.
        # Require real overlap above and compare the rounded pixel bounds.
        if not clip.irect.contains(box.irect):
            return
        self._eligible[index] = (str(kind), box, mask)

    @_guard_callback
    def begin_group(
        self, _ctx: object, area: mupdf.fz_rect, _cs: object, *args: object
    ) -> None:
        """Keep an opaque group's own bounds inside a complex clip."""
        super().begin_group(_ctx, area, _cs, *args)
        if args[-1] == 1:
            self._limits[len(self.clips)] = _Clip(
                bounds=pymupdf.Rect(area.x0, area.y0, area.x1, area.y1),
                start=len(self.result),
            )

    @_guard_callback
    def fill_image(
        self,
        /,
        ctx: object,
        image: object,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Check the image's opacity and placement before accepting its box."""
        alpha = kwargs["alpha"] if "alpha" in kwargs else args[0]
        self._image(alpha=alpha, ctm=ctm, image=image, kind="fill-image")

    @_guard_callback
    def fill_image_mask(
        self,
        /,
        ctx: object,
        image: object,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Keep only painted masks within the current clip."""
        alpha = kwargs["alpha"] if "alpha" in kwargs else args[2]
        self._image(alpha=alpha, ctm=ctm, image=image, kind="fill-imgmask")

    @_guard_callback
    def fill_path(
        self,
        /,
        ctx: object,
        path: object,
        even_odd: int,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Account for a later fill, including compound paths."""
        mask = self._path(ctm=ctm, path=path, rule=even_odd)
        alpha = kwargs["alpha"] if "alpha" in kwargs else args[2]
        self._mark(alpha=alpha, covers=alpha == 1, mask=mask)

    @_guard_callback
    def fill_shade(
        self,
        /,
        ctx: object,
        shade: object,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Count opaque gradients as possible covers within their clips."""
        self._record(box=mupdf.ll_fz_bound_shade(shade, ctm), kind="fill-shade")
        alpha = kwargs["alpha"] if "alpha" in kwargs else args[0]
        if alpha == 1:
            self._cover(
                box=pymupdf.Rect(self.result[-1][1]), index=len(self.result) - 1
            )

    @_guard_callback
    def fill_text(
        self, ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: object
    ) -> None:
        """Check for opaque lettering over an earlier graphic."""
        mask = self._text(ctm=ctm, text=text)
        if args[-2] == 1:
            self._cover(box=mask.bounds, index=mask.start, mask=mask)

    @_guard_callback
    def stroke_path(
        self,
        /,
        ctx: object,
        path: object,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Exclude lines drawn outside the clip from style comparisons."""
        mask = self._path(ctm=ctm, path=path, stroke=stroke)
        alpha = kwargs["alpha"] if "alpha" in kwargs else args[2]
        # A broad pen stroke can hide a picture. A thin rule or a frame
        # with an open interior does not cover the area inside its bounds.
        width = stroke.linewidth * mupdf.ll_fz_matrix_max_expansion(ctm)
        bounds = mupdf.ll_fz_bound_path(path, None, ctm)
        frame = mupdf.ll_fz_path_is_rect(path, ctm) and width < min(
            bounds.x1 - bounds.x0, bounds.y1 - bounds.y0
        )
        self._mark(
            alpha=alpha,
            covers=alpha == 1 and width > _CONTROL_MARGIN and not frame,
            mask=mask,
        )

    @_guard_callback
    def stroke_text(
        self,
        ctx: object,
        text: mupdf.fz_text,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: object,
    ) -> None:
        """Check for opaque text outlines over an earlier graphic."""
        mask = self._text(ctm=ctm, stroke=stroke, text=text)
        if args[-2] == 1:
            self._cover(box=mask.bounds, index=mask.start, mask=mask)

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

    def _image(self, *, ctm: mupdf.fz_matrix, image: object, kind: str) -> None:
        """Keep opacity limits on images that can cover earlier ink."""
        mask = self._image_mask(ctm=ctm, image=image, index=len(self.result), kind=kind)
        if mask is not None and mask.bounds.is_empty:
            return
        self._record(box=mupdf.ll_fz_transform_rect(mupdf.fz_unit_rect, ctm), kind=kind)
        self._track(mask)

    def _paints(self, args: tuple[object, ...], **kwargs: object) -> bool:
        """MuPDF passes opacity immediately before the color parameters."""
        alpha = kwargs["alpha"] if "alpha" in kwargs else args[-2]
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
    def fill_image(
        self,
        /,
        ctx: object,
        image: object,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Record a picture only if it can cover the page."""
        if self._paints(args, **kwargs):
            self._image(ctm=ctm, image=image, kind="fill-image")

    @_guard_callback
    def fill_image_mask(
        self,
        /,
        ctx: object,
        image: object,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Count only masks applied with nonzero opacity."""
        if self._paints(args, **kwargs):
            self._image(ctm=ctm, image=image, kind="fill-imgmask")

    @_guard_callback
    def fill_path(
        self,
        /,
        ctx: object,
        path: object,
        even_odd: int,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Count only fills that can cover earlier marks."""
        if self._paints(args, **kwargs):
            self._track(self._path(ctm=ctm, path=path, rule=even_odd))

    def fill_shade(
        self,
        ctx: object,
        shade: object,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Count only shading that can cover earlier marks."""
        if self._paints(args, **kwargs):
            super().fill_shade(ctx, shade, ctm, *args, **kwargs)

    @_guard_callback
    def fill_text(
        self, ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: object
    ) -> None:
        """Ignore transparent lettering near a control."""
        if self._paints(args):
            self._track(self._text(ctm=ctm, text=text))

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

    @_guard_callback
    def stroke_path(
        self,
        /,
        ctx: object,
        path: object,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Count only lines that can cover earlier marks."""
        if self._paints(args, **kwargs):
            self._track(self._path(ctm=ctm, path=path, stroke=stroke))

    @_guard_callback
    def stroke_text(
        self,
        ctx: object,
        text: mupdf.fz_text,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: object,
    ) -> None:
        """Ignore transparent outlines near a control."""
        if self._paints(args):
            self._track(self._text(ctm=ctm, stroke=stroke, text=text))


class _PagePaint(_InkBounds):
    """Distinguish narrow rectangular outlines from other page strokes."""

    @_guard_callback
    def stroke_path(
        self,
        /,
        ctx: object,
        path: object,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Allow only one rectangle whose stroke fits the control margin."""

        start = len(self.result)
        super().stroke_path(ctx, path, stroke, ctm, *args, **kwargs)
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
                    _Clip(bounds=pymupdf.Rect(box), letters=glyph, start=position)
                )

    @_guard_callback
    def fill_text(
        self, ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Keep the fill alive so only its own outline can share its identity."""
        if self._mask is not None:
            # MuPDF can skip masks on pictures when measuring text again.
            # Keep the sequence independent of all mask lettering.
            self._fill = None
            self.invisible = True
            return
        if not self._paints(args):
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
                alpha=args[-2], ctm=self._transform, span=mupdf.FzTextSpan(current)
            )
            current = current.next
        self.runs.append(range(self._operation, len(self.result)))

    @_guard_callback
    def stroke_text(
        self,
        ctx: object,
        text: mupdf.fz_text,
        stroke: mupdf.fz_stroke_state,
        ctm: mupdf.fz_matrix,
        *args: object,
    ) -> None:
        """Keep an outline as covering paint for every operation except its fill."""
        if not self._paints(args):
            self._fill = None
            self.invisible = True
            return
        outline = mupdf.FzText(mupdf.ll_fz_keep_text(text))
        paired = (
            self._fill is not None
            and args[-2] == 1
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

    def fill_path(
        self,
        ctx: object,
        path: object,
        even_odd: int,
        ctm: mupdf.fz_matrix,
        *args: object,
        **kwargs: object,
    ) -> None:
        """Discard earlier text only when a solid rectangle replaces it all."""
        try:
            alpha = kwargs["alpha"] if "alpha" in kwargs else args[2]
            if (
                self._ink.is_empty
                or self._hidden is not None
                or alpha != 1
                or not mupdf.ll_fz_path_is_rect(path, ctm)
            ):
                return
            box = mupdf.ll_fz_bound_path(path, None, ctm)
            area = pymupdf.Rect(box.x0, box.y0, box.x1, box.y1) & self.clips[-1]
            if area.contains(self._ink):
                mupdf.fz_close_device(self.device)
                self._start_text()
        except Exception:
            # Do not propagate Python errors through the native callback.
            self.failed = True

    def fill_text(
        self, ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Keep the whole span for the visibility check, including clipped ends."""
        try:
            if not self._paints(args):
                return
            super().fill_text(ctx, text, ctm, *args)
            if self.failed or self._masked_run():
                return
            for _, box in self.result[self._operation :]:
                self._ink |= pymupdf.Rect(box) & self.clips[-1]
            mupdf._mupdf.ll_fz_fill_text(self.device.m_internal, text, ctm, *args)
        except Exception:
            self.failed = True


class _PageText(mupdf.FzDevice2):
    """Measure the page without letting covered letters change line breaks."""

    def __init__(self, *, device: mupdf.FzDevice, paint: _Paint) -> None:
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
        self.runs = iter(paint.runs)
        self._omit = paint.omitted
        self._spaces = paint.spaces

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

    def fill_path(self, ctx: object, *args: object) -> None:
        """Keep drawn rules available to the style measurement."""
        try:
            if not self._mask_depth and args[-2]:
                mupdf._mupdf.ll_fz_fill_path(self.device.m_internal, *args)
        except Exception:
            self.failed = True

    def fill_text(
        self, ctx: object, text: mupdf.fz_text, ctm: mupdf.fz_matrix, *args: float
    ) -> None:
        """Leave intact runs to MuPDF and exclude covered glyphs before grouping."""
        if self._mask_depth:
            return
        try:
            run = next(self.runs)
            if not run:
                return
            if not self._omit.isdisjoint(run):
                letters = self._letters(run=run, text=text)
                if not letters.m_internal.head:
                    return
                text = letters.m_internal
            mupdf._mupdf.ll_fz_fill_text(self.device.m_internal, text, ctm, *args)
        except Exception:
            # Keep exceptions inside the native callback and reject this measurement.
            self.failed = True

    def stroke_path(self, ctx: object, *args: object) -> None:
        """Preserve MuPDF's underline and strikethrough marks."""
        try:
            if not self._mask_depth and args[-2]:
                mupdf._mupdf.ll_fz_stroke_path(self.device.m_internal, *args)
        except Exception:
            self.failed = True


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
    mask = glyph.mask(box=pixels, scale=scale)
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
    scale = pymupdf.Matrix(_SAMPLE_DPI / 72, _SAMPLE_DPI / 72)
    rect = pymupdf.Rect(widget.rect)
    box = rect * scale
    if max(box.width, box.height) > _MAX_CONTROL_SIDE:
        return None
    displayed = page.get_pixmap(
        clip=rect * page.rotation_matrix,
        colorspace=pymupdf.csGRAY,
        matrix=page.derotation_matrix * scale,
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


def _covered(box: pymupdf.Rect, *, overlaps: list[pymupdf.Rect]) -> bool:
    """Allow several later marks to cover one glyph together."""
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

    # MuPDF can merge letters even across a solid fill in the same field.
    paint = _FieldPaint(bounds=page.rect * page.derotation_matrix, flags=flags)
    cookie = mupdf.FzCookie()
    try:
        mupdf.pdf_run_annot(
            annot=widget,
            cookie=cookie,
            ctm=mupdf.FzMatrix(*page.derotation_matrix),
            dev=paint,
        )
    finally:
        mupdf.fz_close_device(paint)
        mupdf.fz_close_device(paint.device)
    if cookie.errors() or paint.failed or len(paint.clips) != 1 or not paint.complete:
        return []
    blocks = pymupdf.TextPage(paint.text).extractRAWDICT()["blocks"]
    for block in blocks:
        block["widget_xref"] = widget.pdf_annot_obj().pdf_to_num()
        block["listbox"] = widget.pdf_widget_type() == pymupdf.PDF_WIDGET_TYPE_LISTBOX
    return blocks


def _field_widgets(page: pymupdf.Page) -> _Fields:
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
        elif widget.pdf_widget_type() in _TEXT_FIELDS:
            if any(box.intersects(other) for other in later):
                covered.append(box)
            else:
                front.append((widget, box))
        later.append(box)
    front.reverse()
    known = visible_controls(page) if controls else {}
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
        field.field_display in {1, 3}
        or field.field_flags & pymupdf.PDF_TX_FIELD_IS_PASSWORD
        or widget.pdf_annot_flags() & pymupdf.PDF_ANNOT_IS_INVISIBLE
    )


def _measure_text(*, flags: int, page: pymupdf.Page, paint: _Paint) -> pymupdf.TextPage:
    """Group displayed runs only after separating coincident layers."""
    text = mupdf.FzStextPage(mupdf.FzRect(*paint.clips[0]))
    device = mupdf.fz_new_stext_device(options=mupdf.FzStextOptions(flags), page=text)
    layout = _PageText(device=device, paint=paint)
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
    page: pymupdf.Page, *, styles: bool = False
) -> tuple[list[dict[str, Any]], pymupdf.TextPage | None] | None:
    """Share the layout with the survey. Withhold it if measurement failed."""
    flags = TEXT_FLAGS | pymupdf.TEXT_IGNORE_ACTUALTEXT
    if styles:
        flags |= pymupdf.TEXT_COLLECT_STYLES
    try:
        visible, measured = _visible(page, flags=flags)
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
        fields = _field_widgets(page)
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
    cookie = mupdf.FzCookie()
    try:
        mupdf.fz_run_page(
            page.this, paint, mupdf.FzMatrix(*page.derotation_matrix), cookie
        )
    finally:
        mupdf.fz_close_device(paint)
    if cookie.errors() or paint.failed or len(paint.clips) != 1:
        raise ValueError("Incomplete page paint measurement.")
    return paint


def _page_paint(
    page: pymupdf.Page,
) -> list[tuple[str, _Cover]]:
    """Collect page marks and their opacity without rendering a background."""

    device = _PagePaint(page.rect * page.derotation_matrix)
    cookie = mupdf.FzCookie()
    try:
        matrix = mupdf.FzMatrix(*page.derotation_matrix)
        mupdf.fz_run_page_contents(
            cookie=cookie, dev=device, page=page.this, transform=matrix
        )
    finally:
        mupdf.fz_close_device(device)
    if cookie.errors() or device.failed or len(device.clips) != 1:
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


@_quiet_pdf_messages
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


def _visible(
    page: pymupdf.Page, *, flags: int
) -> tuple[set[_Character], pymupdf.TextPage | None]:
    """Match uncovered glyphs to contrast on the ordinary page image."""
    bounds = page.rect * page.derotation_matrix
    if max(bounds.width, bounds.height) > _MAX_SIDE:
        return set(), None
    paint = _page_glyphs(bounds=bounds, page=page)
    if not paint.glyphs:
        return set(), None

    candidates = _uncovered(paint, bounds=bounds)
    # A narrow stroke can land on whole pixels at 144 dpi. Check its edges
    # at 200 dpi when the box has contrast but the mask is uniform.
    visible = set()
    limit = 3000 / max(bounds.width, bounds.height)
    for dpi in (_SAMPLE_DPI, 200):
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
    if paint.omitted or paint.invisible:
        return visible, _measure_text(flags=flags, page=page, paint=paint)
    return visible, None


def _visible_graphics(
    page: pymupdf.Page,
) -> tuple[list[pymupdf.Rect], dict[int, tuple[str, pymupdf.Rect]]]:
    """Match graphics to the ordinary paint order, including widget covers."""
    try:
        if any(
            not ref and kind == pymupdf.PDF_ANNOT_WIDGET
            for ref, kind, *_ in page.annot_xrefs()
        ):
            return [], {}
        fields = _field_widgets(page)
        boxes = fields.covered + fields.uncertain
        bounds = page.rect * page.derotation_matrix
        if max(bounds.width, bounds.height) > _MAX_SIDE:
            return [], {}
        device = _GraphicPaint(bounds)
        cookie = mupdf.FzCookie()
        matrix = mupdf.FzMatrix(*page.derotation_matrix)
        try:
            mupdf.fz_run_page_contents(page.this, device, matrix, cookie)
            mupdf.fz_run_page_annots(page.this, device, matrix, cookie)
            before_widgets = len(device.result)
            mupdf.fz_run_page_widgets(page.this, device, matrix, cookie)
        finally:
            mupdf.fz_close_device(device)
        if cookie.errors() or device.failed or len(device.clips) != 1:
            return [], {}
        limit = before_widgets if boxes else len(device.result)
        return boxes, device.visible(limit)
    except _FIELD_ERRORS:
        # Unknown positions prevent attribution anywhere on this page.
        return [], {}


def visible_blocks(page: pymupdf.Page, *, styles: bool = False) -> list[dict[str, Any]]:
    """Keep complete measured spans with displayed ink for every printed character."""
    result = _page_blocks(page, styles=styles)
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
            and widget.field_display not in {1, 3}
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
