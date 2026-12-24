"""The report's page images: ``report/pages/<NNNN>.jpg``, about 1000 pixels wide.

Only the verified worker document supplies pixels. Check both the source and the
individual JPEG bytes before reusing a page.
"""

# Standard Library
import hashlib

from pathlib import Path

# Third Party Library
import pymupdf

from loguru import logger

# Package Library
from pydelity.extracting.rendering import _render_sha256
from pydelity.pipeline import current as publication
from pydelity.report.schemas import PageImage, ReportManifest
from pydelity.schema_versions import MANIFEST_SCHEMA_VERSION
from pydelity.utils.files import (
    load_model,
    write_model_atomic,
)
from pydelity.utils.pdf import _check_document, _snapshot_sha256

# The JPEG quality of the page images, from 0 to 100.
_JPEG_QUALITY = 80

# How wide each page image is, in pixels.
_PAGE_WIDTH_PX = 1000

# The manifest's file name in the report folder.
MANIFEST_FILE_NAME = "manifest.json"

# The report folder's name in the output folder.
REPORT_FOLDER_NAME = "report"


def _image_path(index: int) -> str:
    """Return a page image's path, relative to the output folder.

    Parameters
    ----------
    index
        The page's index.

    Returns
    -------
    str
        Such as ``report/pages/0007.jpg``.
    """

    return f"{REPORT_FOLDER_NAME}/pages/{index:04d}.jpg"


def _image_recipe(*, image: PageImage, pdf_sha256: str) -> str:
    """Identify a displayed report page independently of the extraction scale."""

    return _render_sha256(
        kind="report",
        page_index=image.index,
        pdf_sha256=pdf_sha256,
        rotation=0,
        settings=[_PAGE_WIDTH_PX, _JPEG_QUALITY, image.width_px, image.height_px],
    )


def _known_images(
    *, manifest_path: Path, page_count: int, pdf_sha256: str
) -> list[PageImage]:
    """Read the ordered list of images for this source, if proven.

    Parameters
    ----------
    manifest_path
        The selected report's manifest.
    page_count
        The number of pages on the worker.
    pdf_sha256
        The digest used to open the worker document.

    Returns
    -------
    list[PageImage]
        The candidates for individual byte checks, or an empty list.
    """

    saved = load_model(model_type=ReportManifest, path=manifest_path).model
    if (
        saved is None
        or not publication._owns_file(path=manifest_path)
        or saved.schema_version != MANIFEST_SCHEMA_VERSION
        or saved.pdf_sha256 != pdf_sha256
        or saved.snapshot_sha256 != _snapshot_sha256(pdf_sha256)
        or len(saved.pages) != page_count
    ):
        return []
    for index, image in enumerate(saved.pages):
        if image.index != index or image.file != _image_path(index):
            return []
    return saved.pages


def _render_page(
    *, document: pymupdf.Document, index: int, path: Path, pdf_sha256: str
) -> PageImage:
    """Render one displayed page as a JPEG image and save it atomically.

    Parameters
    ----------
    document
        The open PDF.
    index
        The page's index.
    path
        The image file to write.
    pdf_sha256
        The digest of the verified worker document.

    Returns
    -------
    PageImage
        The image's entry in the manifest.
    """

    page = document[index]
    # page.rect is the displayed page, with its rotation applied, as is the pixmap.
    zoom = _PAGE_WIDTH_PX / page.rect.width
    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
    data = pixmap.tobytes(jpg_quality=_JPEG_QUALITY, output="jpg")
    image = PageImage(
        file=_image_path(index),
        height_px=pixmap.height,
        index=index,
        sha256=hashlib.sha256(data).hexdigest(),
        width_px=pixmap.width,
    )
    publication._write_image(
        data=data, path=path, recipe=_image_recipe(image=image, pdf_sha256=pdf_sha256)
    )
    return image


def render_pages(
    document: pymupdf.Document, *, output_folder: Path, pdf_sha256: str
) -> ReportManifest:
    """Write page images and their manifest on the PDF worker.

    Parameters
    ----------
    document
        The worker's verified, open PDF.
    output_folder
        The selected output folder.
    pdf_sha256
        The digest checked when opening the worker.

    Returns
    -------
    ReportManifest
        The manifest published after all its images are ready.
    """

    _check_document(document=document, pdf_sha256=pdf_sha256)
    folder = output_folder / REPORT_FOLDER_NAME
    publication._check_destination(folder / "pages")
    manifest_path = folder / MANIFEST_FILE_NAME
    known = _known_images(
        manifest_path=manifest_path,
        page_count=document.page_count,
        pdf_sha256=pdf_sha256,
    )
    pending = {
        index: output_folder / _image_path(index)
        for index in range(document.page_count)
        if not known
        or not publication._image_matches(
            folder=output_folder,
            name=known[index].file,
            parent=f"{REPORT_FOLDER_NAME}/{MANIFEST_FILE_NAME}",
            recipe=_image_recipe(image=known[index], pdf_sha256=pdf_sha256),
            sha256=known[index].sha256,
        )
    }
    if pending:
        publication._check_image_writes([manifest_path, *pending.values()])
        publication._check_destination(folder / "pages")
        (folder / "pages").mkdir(exist_ok=True, parents=True)
    images = [
        _render_page(
            document=document, index=index, path=pending[index], pdf_sha256=pdf_sha256
        )
        if index in pending
        else known[index]
        for index in range(document.page_count)
    ]
    manifest = ReportManifest(
        pages=images,
        pdf_sha256=pdf_sha256,
        schema_version=MANIFEST_SCHEMA_VERSION,
        snapshot_sha256=_snapshot_sha256(pdf_sha256),
    )
    if not pending and known:
        return manifest
    write_model_atomic(model=manifest, path=manifest_path)
    logger.debug(
        "Page images: {rendered} rendered, {kept} kept",
        kept=len(images) - len(pending),
        rendered=len(pending),
    )
    return manifest
