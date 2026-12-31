"""Page images for the models, figure crops, and box coordinates.

Each page request carries one image of the page, turned upright by the clockwise
rotation the survey's profile gives for the page. The image is as large as every
supported provider reads without shrinking it, and at most
`RENDERING_SETTINGS.max_dpi`.

The model gives boxes on a grid of `GRID` units across and down the upright image,
from its top-left corner, whatever size the provider resizes the image to.
`grid_box_to_points` maps such a box to PDF points on the displayed page (the page
after its rotation attribute, origin top left), the coordinates the survey uses.
`points_box_to_grid` maps the other way, for boxes sent to the model as hints.

PyMuPDF is not safe to use from several threads at once, and page extraction works
on several pages at the same time. `PdfWorker` runs every PyMuPDF call of the step on
one thread, one call at a time, off the event loop.
"""

# Standard Library
import asyncio
import hashlib
import math

from collections.abc import Callable, Collection, Sequence
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import TracebackType
from typing import Literal, Self

# Third Party Library
import pymupdf

# Package Library
from pydelity.errors import PdfError
from pydelity.extracting.replay import replay
from pydelity.extracting.schemas import RenderingSettings, Supplement
from pydelity.pipeline import current as publication
from pydelity.providers.profiles import PROFILES
from pydelity.surveying.schemas import Angle
from pydelity.utils.coroutines import _wait_for_worker
from pydelity.utils.fingerprints import fingerprint
from pydelity.utils.pdf import (
    _quiet_pdf_messages,
    _read_snapshot,
    _Snapshot,
    _snapshot_sha256,
)
from pydelity.utils.visibility import PageMeasurements, _visibility_sha256

# PDF points per inch.
_POINTS_PER_INCH = 72

# How many halvings the search for the largest zoom makes; enough to settle on a
# zoom well under one pixel from the largest.
_ZOOM_SEARCH_STEPS = 40

# The units across and down the upright page image in which the model gives boxes.
GRID = 1000

# Page requests, figure crops and report images must come from the verified
# source page with the recorded transform, resolution and encoding.
PAGE_RENDER_VERSION = 1

# How page images and figure crops are made. Crops are 200 DPI PNG images that reach
# 12 points beyond the figure's box on every side. Page images are JPEG images at
# quality 90, never above 300 DPI, beyond which a page image shows no more detail.
# Crop settings affect the PNGs independently of the model's page image.
RENDERING_SETTINGS = RenderingSettings(
    crop_dpi=200, crop_margin_pt=12, jpeg_quality=90, max_dpi=300
)


@dataclass(frozen=True, kw_only=True)
class _PageView:
    """Keep a rendered view's provenance without retaining its JPEG."""

    compatibility: str
    dpi: float
    kind: Literal["visible", "supplement", "sheet"]
    page_index: int
    pdf_sha256: str
    rotation: Angle

    def _matches(self, *, height_px: int, sha256: str, width_px: int) -> bool:
        """Compare the current recipe and the actual bytes in a request."""

        return self.compatibility == _render_sha256(
            kind=self.kind,
            page_index=self.page_index,
            pdf_sha256=self.pdf_sha256,
            rotation=self.rotation,
            settings=[_page_settings(), self.dpi, width_px, height_px, sha256],
        )


def _clamp(value: float, *, high: float, low: float) -> float:
    """Limit a value to a range.

    Parameters
    ----------
    value
        The value.
    high
        The highest value allowed.
    low
        The lowest value allowed.

    Returns
    -------
    float
        The value, or the nearer end of the range when it is outside it.
    """

    return float(max(low, min(high, value)))


def _describe_supplement(
    document: pymupdf.Document, *, page_index: int, pdf_sha256: str, rotation: Angle
) -> tuple[Supplement, "UprightImage | None"]:
    """Bind an available supplement to its target, or say why there is none."""

    status: Literal["absent", "failed"] = "absent"
    try:
        image = _supplement(document, page_index=page_index, rotation=rotation)
        if image is not None:
            image = image._bound(
                kind="supplement",
                page_index=page_index,
                pdf_sha256=pdf_sha256,
                rotation=rotation,
            )
    except Exception:
        # The ordinary render has its own error path. Retry this one on resume.
        image, status = None, "failed"
    if image is None:
        return Supplement(
            status=status, sha256=None, height_px=None, width_px=None
        ), None
    return Supplement(
        status="present",
        sha256=hashlib.sha256(image.data).hexdigest(),
        height_px=image.height_px,
        width_px=image.width_px,
    ), image


def _fits_every_provider(*, height_px: int, width_px: int) -> bool:
    """Tell whether every supported provider reads an image without shrinking it.

    Parameters
    ----------
    height_px
        The image's height in pixels.
    width_px
        The image's width in pixels.

    Returns
    -------
    bool
        Whether the image is within every provider profile's long-edge and patch
        limits. A limit that a profile does not state is not checked.
    """

    for profile in PROFILES.values():
        max_long_edge = profile.image_max_long_edge_px
        if max_long_edge is not None and max(height_px, width_px) > max_long_edge:
            return False
        max_patches = profile.image_max_patches
        if (
            max_patches is not None
            and profile.image_patches(height_px=height_px, width_px=width_px)
            > max_patches
        ):
            return False
    return True


def _page_settings() -> str:
    """Identify the JPEG encoding and limits used to choose the page scale."""

    edges = [
        p.image_max_long_edge_px
        for p in PROFILES.values()
        if p.image_max_long_edge_px is not None
    ]
    patches = sorted(
        (p.image_patch_px, p.image_max_patches)
        for p in PROFILES.values()
        if p.image_max_patches is not None and p.image_patch_px is not None
    )
    return fingerprint(
        {
            "jpeg_quality": RENDERING_SETTINGS.jpeg_quality,
            "long_edge": min(edges, default=None),
            "max_dpi": RENDERING_SETTINGS.max_dpi,
            "patches": patches,
            "points_per_inch": _POINTS_PER_INCH,
            "zoom_steps": _ZOOM_SEARCH_STEPS,
        }
    )


def _page_visibility_sha256() -> str:
    """Check the measured evidence and ordinary target used on every page."""

    return fingerprint([_visibility_sha256(), PAGE_RENDER_VERSION, _page_settings()])


def _render_crop(
    document: pymupdf.Document,
    *,
    box_pt: Sequence[float],
    page_index: int,
    rotation: Angle,
) -> bytes:
    """Render part of a page as an upright PNG image.

    Parameters
    ----------
    document
        The open PDF.
    box_pt
        The part to render, ``[x0, y0, x1, y1]`` in points on the displayed page.
    page_index
        The page (0-based).
    rotation
        The clockwise rotation that makes the page's content upright.

    Returns
    -------
    bytes
        The PNG image, at `RENDERING_SETTINGS.crop_dpi`.

    Raises
    ------
    ValueError
        If the box does not overlap the page.
    """

    page = document[page_index]
    # PyMuPDF takes the clip in the displayed page's coordinates.
    clip = pymupdf.Rect(box_pt) & page.rect
    if clip.is_empty:
        raise ValueError(f"the box {list(box_pt)} does not overlap page {page_index}")
    zoom = RENDERING_SETTINGS.crop_dpi / _POINTS_PER_INCH
    matrix = pymupdf.Matrix(zoom, zoom).prerotate(rotation)
    pixmap = page.get_pixmap(alpha=False, clip=clip, matrix=matrix)
    return pixmap.tobytes("png")


def _render_sha256(
    *, kind: str, page_index: int, pdf_sha256: str, rotation: Angle, settings: object
) -> str:
    """Bind an image to its source, page, turn and applicable render settings."""

    return fingerprint(
        {
            "kind": kind,
            "page_index": page_index,
            "render_version": PAGE_RENDER_VERSION,
            "renderer": [pymupdf.VersionBind, pymupdf.VersionFitz],
            "rotation": rotation,
            "settings": settings,
            "snapshot_sha256": _snapshot_sha256(pdf_sha256),
        }
    )


def _render_upright(
    document: pymupdf.Document, *, page_index: int, rotation: Angle
) -> "UprightImage":
    """Render a page turned upright, as large as every provider reads it.

    Parameters
    ----------
    document
        The open PDF.
    page_index
        The page (0-based).
    rotation
        The clockwise rotation that makes the page's content upright.

    Returns
    -------
    UprightImage
        The page image.
    """

    page = document[page_index]
    zoom = _upright_zoom(
        height_pt=page.rect.height, rotation=rotation, width_pt=page.rect.width
    )
    # PyMuPDF renders the displayed page, and prerotate turns the image clockwise.
    matrix = pymupdf.Matrix(zoom, zoom).prerotate(rotation)
    pixmap = page.get_pixmap(alpha=False, matrix=matrix)
    return UprightImage(
        data=pixmap.tobytes("jpeg", jpg_quality=RENDERING_SETTINGS.jpeg_quality),
        dpi=zoom * _POINTS_PER_INCH,
        height_px=pixmap.height,
        width_px=pixmap.width,
    )


def _supplement(
    document: pymupdf.Document, *, page_index: int, rotation: Angle
) -> "UprightImage | None":
    """Replay only this target with the ordinary display matrix and encoding."""
    page = document[page_index]
    zoom = _upright_zoom(
        height_pt=page.rect.height, rotation=rotation, width_pt=page.rect.width
    )
    matrix = pymupdf.Matrix(zoom, zoom).prerotate(rotation)
    display = page.get_displaylist(annots=True)
    visible = display.get_pixmap(alpha=False, matrix=matrix)
    view = replay(display=display.this, matrix=matrix, visible=visible)
    if view is None:
        return None
    data = view.tobytes("jpeg", jpg_quality=RENDERING_SETTINGS.jpeg_quality)
    if data == visible.tobytes("jpeg", jpg_quality=RENDERING_SETTINGS.jpeg_quality):
        return None
    return UprightImage(
        data=data,
        dpi=zoom * _POINTS_PER_INCH,
        height_px=view.height,
        width_px=view.width,
    )


def _to_displayed(*, rotation: Angle, u: float, v: float) -> tuple[float, float]:
    """Map a point on the upright image to the displayed page, as fractions.

    Parameters
    ----------
    rotation
        The clockwise rotation that turned the displayed page upright.
    u
        The point's distance from the upright image's left edge, as a fraction of
        its width.
    v
        The point's distance from its top edge, as a fraction of its height.

    Returns
    -------
    tuple[float, float]
        The point's distance from the displayed page's left edge and from its top
        edge, as fractions of its width and height.
    """

    if rotation == 0:
        return u, v
    if rotation == 90:  # noqa: PLR2004 - a rotation in degrees
        return v, 1 - u
    if rotation == 180:  # noqa: PLR2004 - a rotation in degrees
        return 1 - u, 1 - v
    return 1 - v, u


def _to_upright(*, rotation: Angle, s: float, t: float) -> tuple[float, float]:
    """Map a point on the displayed page to the upright image, as fractions.

    The reverse of `_to_displayed`.

    Parameters
    ----------
    rotation
        The clockwise rotation that turns the displayed page upright.
    s
        The point's distance from the displayed page's left edge, as a fraction of
        its width.
    t
        The point's distance from its top edge, as a fraction of its height.

    Returns
    -------
    tuple[float, float]
        The point's distance from the upright image's left edge and from its top
        edge, as fractions of its width and height.
    """

    if rotation == 0:
        return s, t
    if rotation == 90:  # noqa: PLR2004 - a rotation in degrees
        return 1 - t, s
    if rotation == 180:  # noqa: PLR2004 - a rotation in degrees
        return 1 - s, 1 - t
    return t, 1 - s


def _upright_zoom(*, height_pt: float, rotation: Angle, width_pt: float) -> float:
    """Find the largest zoom whose upright image every provider reads unshrunk.

    Parameters
    ----------
    height_pt
        The displayed page's height in points.
    rotation
        The clockwise rotation that makes the page's content upright.
    width_pt
        The displayed page's width in points.

    Returns
    -------
    float
        Pixels per point, at most `RENDERING_SETTINGS.max_dpi` / 72.
    """

    across, down = (
        (width_pt, height_pt) if rotation in {0, 180} else (height_pt, width_pt)
    )

    def fits(zoom: float) -> bool:
        """Tell whether the image at this zoom fits, counting part pixels as whole."""

        return _fits_every_provider(
            height_px=math.ceil(down * zoom), width_px=math.ceil(across * zoom)
        )

    highest = RENDERING_SETTINGS.max_dpi / _POINTS_PER_INCH
    if fits(highest):
        return highest
    # The image only grows with the zoom, so halve the range that holds the largest
    # zoom that fits.
    low, high = 0.0, highest
    for _ in range(_ZOOM_SEARCH_STEPS):
        middle = (low + high) / 2
        if fits(middle):
            low = middle
        else:
            high = middle
    return low


@dataclass(frozen=True)
class UprightImage:
    """A page image turned upright, as sent to the models.

    Attributes
    ----------
    data
        The JPEG image.
    dpi
        Its resolution, in pixels per inch of the page.
    height_px
        Its height in pixels.
    width_px
        Its width in pixels.
    """

    data: bytes = field(repr=False)
    dpi: float
    height_px: int
    width_px: int
    _view: _PageView | None = field(default=None, repr=False)

    def _bound(
        self,
        *,
        kind: Literal["visible", "supplement", "sheet"],
        page_index: int,
        pdf_sha256: str,
        rotation: Angle,
    ) -> Self:
        """Record the view on the worker immediately after encoding it."""

        digest = hashlib.sha256(self.data).hexdigest()
        view = _PageView(
            compatibility=_render_sha256(
                kind=kind,
                page_index=page_index,
                pdf_sha256=pdf_sha256,
                rotation=rotation,
                settings=[
                    _page_settings(),
                    self.dpi,
                    self.width_px,
                    self.height_px,
                    digest,
                ],
            ),
            dpi=self.dpi,
            kind=kind,
            page_index=page_index,
            pdf_sha256=pdf_sha256,
            rotation=rotation,
        )
        return replace(self, _view=view)

    def _marked(self, data: bytes) -> Self:
        """Keep marked copies distinct from both clean and supplementary views."""

        marked = replace(self, data=data)
        view = self._view
        if view is None:
            return marked
        if (
            view.kind != "visible"
            or self.dpi != view.dpi
            or not view._matches(
                height_px=self.height_px,
                sha256=hashlib.sha256(self.data).hexdigest(),
                width_px=self.width_px,
            )
        ):
            raise PdfError("A marked copy needs the original visible page.")
        return marked._bound(
            kind="sheet",
            page_index=view.page_index,
            pdf_sha256=view.pdf_sha256,
            rotation=view.rotation,
        )


class PdfWorker:
    """Run every PyMuPDF call of a run on one thread, one at a time.

    Use it in an ``async with`` block, which opens the PDF on the worker's thread and
    closes it when the block ends. Every step of a run shares its worker, which
    measures and draws a page once and keeps the result while a later step can use
    it. Nothing is shared between workers or saved.

    Parameters
    ----------
    path
        The PDF selected for the call, or a standalone input.

    Attributes
    ----------
    measurements
        What the pages measured so far display, for use on the worker's thread.

    Examples
    --------
    ::

        async with PdfWorker(pdf.path) as worker:
            image = await worker.page_image(page_index=0, rotation=90)
    """

    def __init__(self, path: Path) -> None:
        """Hold the PDF path until the block starts."""

        self.measurements = PageMeasurements()
        self._document: pymupdf.Document | None = None
        self._executor = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="pydelity-pymupdf"
        )
        self._images: dict[tuple[int, Angle], UprightImage] = {}
        self._path = path
        self._source: _Snapshot | None = None
        self._supplements: dict[
            tuple[int, Angle], tuple[Supplement, UprightImage | None]
        ] = {}

    async def __aenter__(self) -> Self:
        """Open the PDF on the worker's thread.

        Returns
        -------
        Self
            The worker.
        """

        try:
            source = publication._source(self._path)
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(self._executor, self._open, source)
        except BaseException:
            # A canceled wait can leave the open running. Queue the close on
            # the same thread so it runs even if the caller never enters.
            await self._finish()
            raise
        return self

    async def __aexit__(
        self,
        error_type: type[BaseException] | None,
        error: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close the PDF on the worker's thread, after any call still running.

        Parameters
        ----------
        error_type
            The type of the error that ended the block, if one did.
        error
            The error, if one did.
        traceback
            Its traceback, if one did.
        """

        await self._finish()

    @_quiet_pdf_messages
    def _close(self) -> None:
        """Release the handle on the thread that opened it."""

        document, self._document = self._document, None
        self._source = None
        self.measurements = PageMeasurements()
        self._images.clear()
        self._supplements.clear()
        if document is not None:
            document.close()

    async def _finish(self) -> None:
        """Close after the last queued operation, even on cancellation."""

        try:
            loop = asyncio.get_running_loop()
            closing = loop.run_in_executor(executor=self._executor, func=self._close)
            await _wait_for_worker(closing)
        finally:
            self._executor.shutdown(wait=False)

    @_quiet_pdf_messages
    def _open(self, source: _Snapshot | None) -> None:
        """Open a worker-local handle without rereading a bound path.

        Parameters
        ----------
        source
            The call's immutable input, or None for a standalone worker.
        """

        if source is None:
            source = _read_snapshot(self._path)
        self._document = source._open()
        self._source = source

    @property
    def _snapshot(self) -> _Snapshot:
        """Return the immutable bytes and identity while the worker is open."""

        if self._source is None:
            raise RuntimeError("PdfWorker is used outside its async with block")
        return self._source

    async def call[ResultT](
        self, function: Callable[[pymupdf.Document], ResultT]
    ) -> ResultT:
        """Run a function of the open PDF on the worker's thread.

        Parameters
        ----------
        function
            Takes the open PDF and returns a result. It must not keep PyMuPDF
            objects for use outside the worker.

        Returns
        -------
        ResultT
            What the function returned.

        Raises
        ------
        RuntimeError
            If the PDF is not open, outside the ``async with`` block.
        """

        document = self._document
        if document is None:
            raise RuntimeError("PdfWorker is used outside its async with block")
        loop = asyncio.get_running_loop()

        @_quiet_pdf_messages
        def invoke() -> ResultT:
            """Run the operation with the worker's open PDF."""

            return function(document)

        # Report writes need the same publication session as the caller.
        return await loop.run_in_executor(self._executor, copy_context().run, invoke)

    async def crop(
        self, *, box_pt: Sequence[float], page_index: int, rotation: Angle
    ) -> bytes:
        """Render part of a page, such as a figure, as an upright PNG image.

        Parameters
        ----------
        box_pt
            The part to render, ``[x0, y0, x1, y1]`` in points on the displayed page.
        page_index
            The page (0-based).
        rotation
            The clockwise rotation that makes the page's content upright.

        Returns
        -------
        bytes
            The PNG image, at `RENDERING_SETTINGS.crop_dpi`.
        """

        return await self.call(
            lambda document: _render_crop(
                document, box_pt=box_pt, page_index=page_index, rotation=rotation
            )
        )

    async def page_image(self, *, page_index: int, rotation: Angle) -> UprightImage:
        """Render a page turned upright, as large as every provider reads it.

        Later requests for the same view share the image until `release_images`.

        Parameters
        ----------
        page_index
            The page (0-based).
        rotation
            The clockwise rotation that makes the page's content upright.

        Returns
        -------
        UprightImage
            The JPEG image and its size.
        """

        def draw(document: pymupdf.Document) -> UprightImage:
            """Look up and draw in one call, so two requests cannot both draw it."""

            view = (page_index, rotation)
            if view not in self._images:
                image = _render_upright(
                    document, page_index=page_index, rotation=rotation
                )
                self._images[view] = image._bound(
                    kind="visible",
                    page_index=page_index,
                    pdf_sha256=self._snapshot.sha256,
                    rotation=rotation,
                )
            return self._images[view]

        return await self.call(draw)

    async def release_images(self, *, keep: Collection[int] = ()) -> None:
        """Forget the images no later step can use.

        Parameters
        ----------
        keep
            The pages (0-based) whose visible images a later step can still use. No
            step after page extraction uses a supplementary view.
        """

        def release(_document: pymupdf.Document) -> None:
            """Change what is kept on the thread that adds to it."""

            for view in list(self._images):
                if view[0] not in keep:
                    del self._images[view]
            self._supplements.clear()

        await self.call(release)

    async def supplement(
        self, *, page_index: int, rotation: Angle
    ) -> tuple[Supplement, UprightImage | None]:
        """Return matching evidence and metadata for a permitted target only."""
        if not publication.authorized():
            raise PdfError("Supplementary rendering requires permission for this PDF.")
        # Check the permission on every request, including for a view already drawn.
        publication.check_identity(digest=self._snapshot.sha256, recovered=True)

        def draw(document: pymupdf.Document) -> tuple[Supplement, UprightImage | None]:
            """Draw the target once and describe the result."""

            view = (page_index, rotation)
            if view not in self._supplements:
                self._supplements[view] = _describe_supplement(
                    document,
                    page_index=page_index,
                    pdf_sha256=self._snapshot.sha256,
                    rotation=rotation,
                )
            return self._supplements[view]

        return await self.call(draw)


def grid_box_to_points(
    box: Sequence[int], *, height_pt: float, rotation: Angle, width_pt: float
) -> list[float]:
    """Map a box on the upright image's grid to points on the displayed page.

    Parameters
    ----------
    box
        ``[x0, y0, x1, y1]`` in `GRID` units across and down the upright image.
    height_pt
        The displayed page's height in points.
    rotation
        The clockwise rotation that turned the displayed page upright.
    width_pt
        The displayed page's width in points.

    Returns
    -------
    list[float]
        ``[x0, y0, x1, y1]`` in points on the displayed page, origin top left,
        inside the page and rounded to 0.01.

    Examples
    --------
    On a page whose content a quarter turn clockwise makes upright, a box in the
    upright image's top-left corner lies in the displayed page's bottom-left corner:

    >>> grid_box_to_points([0, 0, 100, 250], height_pt=792, rotation=90, width_pt=612)
    [0.0, 712.8, 153.0, 792.0]
    """

    corners = [
        _to_displayed(rotation=rotation, u=box[0] / GRID, v=box[1] / GRID),
        _to_displayed(rotation=rotation, u=box[2] / GRID, v=box[3] / GRID),
    ]
    xs = [_clamp(s * width_pt, high=width_pt, low=0) for s, _ in corners]
    ys = [_clamp(t * height_pt, high=height_pt, low=0) for _, t in corners]
    return [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)]


def points_box_to_grid(
    box_pt: Sequence[float], *, height_pt: float, rotation: Angle, width_pt: float
) -> list[int]:
    """Map a box in points on the displayed page to the upright image's grid.

    The reverse of `grid_box_to_points`, rounded to whole grid units.

    Parameters
    ----------
    box_pt
        ``[x0, y0, x1, y1]`` in points on the displayed page, origin top left.
    height_pt
        The displayed page's height in points.
    rotation
        The clockwise rotation that turns the displayed page upright.
    width_pt
        The displayed page's width in points.

    Returns
    -------
    list[int]
        ``[x0, y0, x1, y1]`` in `GRID` units across and down the upright image,
        from 0 to `GRID`.

    Examples
    --------
    >>> points_box_to_grid([0, 712.8, 153, 792], height_pt=792, rotation=90,
    ...     width_pt=612)
    [0, 0, 100, 250]
    """

    corners = [
        _to_upright(rotation=rotation, s=box_pt[0] / width_pt, t=box_pt[1] / height_pt),
        _to_upright(rotation=rotation, s=box_pt[2] / width_pt, t=box_pt[3] / height_pt),
    ]
    us = [round(_clamp(u * GRID, high=GRID, low=0)) for u, _ in corners]
    vs = [round(_clamp(v * GRID, high=GRID, low=0)) for _, v in corners]
    return [min(us), min(vs), max(us), max(vs)]
