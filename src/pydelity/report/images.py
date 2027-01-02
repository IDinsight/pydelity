"""The report's page images: ``report/pages/<NNNN>.jpg``, about 1000 pixels wide.

Only the verified worker document supplies pixels. Check both the source and the
individual JPEG bytes before reusing a page.
"""

# Standard Library
import hashlib

# Third Party Library
import pymupdf

from loguru import logger

# Package Library
from pydelity.extracting.rendering import _render_sha256
from pydelity.pipeline.current import Basis, OutputFolder
from pydelity.report.schemas import PageImage, ReportManifest
from pydelity.schema_versions import MANIFEST_SCHEMA_VERSION
from pydelity.utils.pdf import _Snapshot, _snapshot_sha256

# The JPEG quality of the page images, from 0 to 100.
_JPEG_QUALITY = 80

# How wide each page image is, in pixels.
_PAGE_WIDTH_PX = 1000

# The report folder's name in the output folder.
REPORT_FOLDER_NAME = "report"

# The manifest's name in the output folder.
MANIFEST_FILE_NAME = f"{REPORT_FOLDER_NAME}/manifest.json"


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
    folder: OutputFolder, *, page_count: int, pdf_sha256: str
) -> list[PageImage]:
    """Read the ordered list of images for this source, if proven.

    Parameters
    ----------
    folder
        The output folder.
    page_count
        The number of pages on the worker.
    pdf_sha256
        The digest used to open the worker document.

    Returns
    -------
    list[PageImage]
        The candidates for individual byte checks, or an empty list.
    """

    saved = folder.saved(MANIFEST_FILE_NAME, model_type=ReportManifest)
    if (
        saved is None
        or saved.model.pdf_sha256 != pdf_sha256
        or saved.model.snapshot_sha256 != _snapshot_sha256(pdf_sha256)
        or len(saved.model.pages) != page_count
    ):
        return []
    for index, image in enumerate(saved.model.pages):
        if image.index != index or image.file != _image_path(index):
            return []
    return saved.model.pages


def _render_page(
    *, document: pymupdf.Document, folder: OutputFolder, index: int, pdf_sha256: str
) -> PageImage:
    """Render one displayed page as a JPEG image and save it atomically.

    Parameters
    ----------
    document
        The open PDF.
    folder
        The output folder.
    index
        The page's index.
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
    folder.save_image(
        image.file,
        data=data,
        recipe=_image_recipe(image=image, pdf_sha256=pdf_sha256),
    )
    return image


def render_pages(
    document: pymupdf.Document, *, folder: OutputFolder, snapshot: _Snapshot
) -> ReportManifest:
    """Write page images and their manifest on the PDF worker.

    Parameters
    ----------
    document
        The worker's verified, open PDF.
    folder
        The output folder.
    snapshot
        The immutable PDF checked when opening the worker.

    Returns
    -------
    ReportManifest
        The manifest published after all its images are ready.
    """

    snapshot._check_document(document)
    pdf_sha256 = snapshot.sha256
    known = _known_images(folder, page_count=document.page_count, pdf_sha256=pdf_sha256)
    pending = {
        index
        for index in range(document.page_count)
        if not known
        or not folder.holds_image(
            known[index].file,
            recipe=_image_recipe(image=known[index], pdf_sha256=pdf_sha256),
            sha256=known[index].sha256,
        )
    }
    if pending:
        for name in [MANIFEST_FILE_NAME, *map(_image_path, sorted(pending))]:
            folder.plan_write(name)
    images = [
        _render_page(
            document=document, folder=folder, index=index, pdf_sha256=pdf_sha256
        )
        if index in pending
        else known[index]
        for index in range(document.page_count)
    ]
    manifest = ReportManifest(
        pages=images,
        pdf_sha256=pdf_sha256,
        schema_version=MANIFEST_SCHEMA_VERSION,
        snapshot_sha256=snapshot.snapshot_sha256,
    )
    basis = Basis(
        key=manifest.snapshot_sha256,
        links={image.file: f"sha256:{image.sha256}" for image in images},
    )
    folder.save(MANIFEST_FILE_NAME, basis, data=manifest)
    if pending:
        logger.debug(
            "Page images: {rendered} rendered, {kept} kept",
            kept=len(images) - len(pending),
            rendered=len(pending),
        )
    return manifest
