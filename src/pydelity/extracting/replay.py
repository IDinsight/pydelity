"""Replay authorized display operations on a temporary MuPDF drawing surface."""

# Standard Library
from functools import partialmethod

# Third Party Library
import pymupdf

from pymupdf import mupdf

_PAINT = (
    "fill_path",
    "stroke_path",
    "fill_text",
    "stroke_text",
    "ignore_text",
    "fill_shade",
    "fill_image",
    "fill_image_mask",
)
_CLIP = (
    "clip_path",
    "clip_stroke_path",
    "clip_text",
    "clip_stroke_text",
    "clip_image_mask",
    "end_mask",  # The finished soft mask clips paint until pop_clip.
)
_STATE = (
    *_CLIP,
    "pop_clip",
    "begin_group",
    "end_group",
    "begin_mask",
    "begin_tile",
    "end_tile",
    "render_flags",
    "set_default_colorspaces",
)
_DETAIL = 24
_MARGIN = 3
_RGB = 3


class _Surface:
    """Record changed samples only where earlier paint has local detail."""

    def __init__(self, target: pymupdf.Pixmap) -> None:
        """Use the same raster origin, dimensions and channels as the clean view."""
        self.target = target
        self.earlier = bytearray(target.stride * target.height)
        self.mask = bytearray(target.width * target.height)
        self.last = bytearray(target.width * target.height)

    def _detail(self, before: bytes, *, offset: int, stride: int) -> bool:
        """Look for a stroke or other contrast across neighboring samples."""
        for delta in (stride, _RGB):
            for step in (-_MARGIN, -1, 1, _MARGIN):
                other = offset + step * delta
                if other < 0 or other >= len(before):
                    continue
                if delta == _RGB and other // stride != offset // stride:
                    continue
                if any(
                    abs(before[offset + i] - before[other + i]) >= _DETAIL
                    for i in range(_RGB)
                ):
                    return True
        return False

    def combine(self, visible: pymupdf.Pixmap) -> pymupdf.Pixmap | None:
        """Copy unambiguous earlier samples into the final displayed composite."""
        if self.target.samples != visible.samples:
            raise ValueError("Replay differs from displayed paint")
        if 1 not in self.mask:
            return None
        data = bytearray(visible.samples)
        offset = self.mask.find(1)
        while offset >= 0:
            start = offset * _RGB
            data[start : start + _RGB] = self.earlier[start : start + _RGB]
            offset = self.mask.find(1, offset + 1)
        if data == visible.samples:
            return None
        result = pymupdf.Pixmap(
            pymupdf.csRGB, visible.width, visible.height, bytes(data), False
        )
        result.set_origin(visible.x, visible.y)
        return result

    def exclude(self, box: pymupdf.IRect) -> None:
        """Leave uncertain groups visible even if they overlap earlier candidates."""
        for y in range(box.y0, box.y1):
            start = (y - self.target.y) * self.target.width + box.x0 - self.target.x
            self.mask[start : start + box.width] = bytes([2]) * box.width

    def record(self, *, before: bytes, box: pymupdf.IRect, kind: int) -> bool:
        """Record the covering paint's mask and report whether the target changed."""
        after = self.snapshot(box)
        if before == after:
            return False
        stride = box.width * _RGB
        for row in range(box.height):
            start = row * stride
            if before[start : start + stride] == after[start : start + stride]:
                continue
            index = (
                (box.y0 - self.target.y + row) * self.target.width
                + box.x0
                - self.target.x
            )
            for col in range(box.width):
                offset = start + col * _RGB
                if before[offset : offset + _RGB] == after[offset : offset + _RGB]:
                    continue
                pos = index + col
                if self.mask[pos]:
                    # Consecutive text marks can belong to one covering run.
                    if kind != self.last[pos] or kind != _PAINT.index("fill_text") + 1:
                        self.mask[pos] = 2
                elif self._detail(before, offset=offset, stride=stride):
                    self.mask[pos] = 1
                    self.last[pos] = kind
                    self.earlier[pos * _RGB : (pos + 1) * _RGB] = before[
                        offset : offset + _RGB
                    ]

        return True

    def snapshot(
        self, box: pymupdf.IRect, *, samples: memoryview | None = None
    ) -> bytes:
        """Copy the affected rows with a small margin for the contrast check."""
        first = (box.y0 - self.target.y) * self.target.stride + (
            box.x0 - self.target.x
        ) * _RGB
        view = self.target.samples_mv if samples is None else samples
        return b"".join(
            view[start : start + box.width * _RGB]
            for start in range(
                first, first + box.height * self.target.stride, self.target.stride
            )
        )


class _Replay(mupdf.FzDevice2):
    """Forward MuPDF callbacks in order, preserving transforms and clip state."""

    def __init__(
        self,
        *,
        bounds: list[pymupdf.IRect | None],
        draw: mupdf.FzDevice,
        surface: _Surface,
    ) -> None:
        """Record one paint bound per operation including ignored text."""
        super().__init__()
        self.bounds = iter(bounds)
        self.draw = draw
        self.surface = surface
        self.clips: list[list[tuple[pymupdf.IRect, int]]] = []
        self.depth = 0
        self.failed = False
        for name in (*_PAINT, *_STATE):
            getattr(self, "use_virtual_" + name)()

    def _forward(self, name: str, _ctx: object, *args: object) -> int:
        """Pass borrowed native handles back to MuPDF inside their callback."""
        try:
            if name in _PAINT:
                return self._paint(name, *args)
            if name in _CLIP:
                self.clips.append([])
            if name == "pop_clip":
                return self._pop_clip()
            if name in {"begin_group", "begin_mask", "begin_tile"}:
                self.depth += 1
            if name in {"end_group", "end_mask", "end_tile"}:
                self.depth -= 1
            return self._send(name, *args)
        except Exception:
            # Never propagate a Python exception through a native callback.
            self.failed = True
            return 0

    def _observe(self, name: str, *args: object, box: pymupdf.IRect, kind: int) -> int:
        """Compare the target across a paint or the closing of its clip."""
        before = self.surface.snapshot(box)
        result = self._send(name, *args)
        self._record(before=before, box=box, kind=kind)
        return result

    def _paint(self, name: str, *args: object) -> int:
        """Observe eligible paint and keep uncertain groups visible."""
        box = next(self.bounds)
        if box and self.depth:
            self.surface.exclude(box)
        elif box and name != "ignore_text":
            return self._observe(name, *args, box=box, kind=_PAINT.index(name) + 1)
        return self._send(name, *args)

    def _pop_clip(self) -> int:
        """Check for pixels that MuPDF composites only when the clip closes."""
        pending = self.clips.pop()
        if not pending:
            return self._send("pop_clip")
        if len(pending) == 1:
            box, kind = pending[0]
            return self._observe("pop_clip", box=box, kind=kind)

        # Share one copy across overlapping bounds instead of keeping an image
        # per paint. Compare each bound separately to retain ambiguity checks.
        samples = memoryview(self.surface.target.samples)
        result = self._send("pop_clip")
        for box, kind in pending:
            before = self.surface.snapshot(box, samples=samples)
            self._record(before=before, box=box, kind=kind)
        return result

    def _record(self, *, before: bytes, box: pymupdf.IRect, kind: int) -> None:
        """Keep bounds alone while an enclosing clip may still hold the paint."""
        changed = self.surface.record(before=before, box=box, kind=kind)
        if not changed and self.clips:
            self.clips[-1].append((box, kind))

    def _send(self, name: str, *args: object) -> int:
        """Forward raw colors directly, without converting to an RGB tuple."""
        entry = {"begin_tile": "begin_tile_tid", "end_mask": "end_mask_tr"}.get(
            name, name
        )
        function = getattr(mupdf._mupdf, "ll_fz_" + entry)
        return function(self.draw.m_internal, *args) or 0


# Each virtual method has MuPDF's signature and forwards the original arguments.
for _name in (*_PAINT, *_STATE):
    setattr(_Replay, _name, partialmethod(_Replay._forward, _name))


def _candidates(
    display: mupdf.FzDisplayList, *, matrix: pymupdf.Matrix, rect: pymupdf.IRect
) -> list[pymupdf.IRect | None]:
    """Limit snapshots to potentially intersecting operations on the displayed page."""
    log = []
    device = pymupdf.JM_new_bbox_device_Device(log, False)
    _run(display, device=device)
    mupdf.fz_close_device(device)
    previous = pymupdf.IRect()
    bounds = []
    for kind, coords in log:
        box = (pymupdf.Rect(coords) * matrix).irect & rect
        overlap = box & previous
        if kind == "ignore-text" or box.is_empty:
            bounds.append(None)
            continue
        previous |= box
        bounds.append(
            None
            if overlap.is_empty
            else pymupdf.IRect(
                overlap.x0 - _MARGIN,
                overlap.y0 - _MARGIN,
                overlap.x1 + _MARGIN,
                overlap.y1 + _MARGIN,
            )
            & rect
        )
    return bounds


def _run(display: mupdf.FzDisplayList, *, device: mupdf.FzDevice) -> None:
    """Use the same display list coordinates as the ordinary drawing device."""
    mupdf.fz_run_display_list(
        display,
        device,
        mupdf.FzMatrix(),
        mupdf.FzRect(mupdf.FzRect.Fixed_INFINITE),
        mupdf.FzCookie(),
    )


def replay(
    *, display: mupdf.FzDisplayList, matrix: pymupdf.Matrix, visible: pymupdf.Pixmap
) -> pymupdf.Pixmap | None:
    """Return one aligned supplement, or no image when nothing can be isolated."""
    bounds = _candidates(display, matrix=matrix, rect=visible.irect)
    if not any(bounds):
        return None
    # Match the ordinary device's separations. A proofing device can defer
    # color conversion until close, hiding all intermediate paint.
    target = pymupdf.Pixmap(
        "raw",
        mupdf.fz_new_pixmap_with_bbox(
            pymupdf.csRGB.this, mupdf.FzIrect(*visible.irect), mupdf.FzSeparations(), 0
        ),
    )
    target.clear_with(255)
    surface = _Surface(target)
    draw = mupdf.fz_new_draw_device(mupdf.FzMatrix(*matrix), target.this)
    device = _Replay(bounds=bounds, draw=draw, surface=surface)
    try:
        _run(display, device=device)
    finally:
        mupdf.fz_close_device(device)
        mupdf.fz_close_device(draw)
    if device.failed or device.clips or device.depth or list(device.bounds):
        raise ValueError("Incomplete display replay")
    return surface.combine(visible)
