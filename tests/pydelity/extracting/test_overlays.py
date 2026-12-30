"""Tests for drawing a page answer's proposed boxes on copies of the page image."""

# Standard Library
from collections.abc import Callable

# Third Party Library
import pymupdf

# Package Library
from pydelity.extracting.overlays import mark_proposals
from pydelity.extracting.rendering import UprightImage
from pydelity.extracting.schemas import PageAnswer

# How far a pixel of a JPEG copy may drift from the original and still count as
# unchanged.
_TOLERANCE = 40


def _blank_image(*, height: int, width: int) -> UprightImage:
    """Make a white upright page image as a JPEG.

    Parameters
    ----------
    height
        Its height in pixels.
    width
        Its width in pixels.

    Returns
    -------
    UprightImage
        The image, at 72 pixels per inch.
    """

    pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, width, height), False)
    pixmap.set_rect(pixmap.irect, (255, 255, 255))
    return UprightImage(
        data=pixmap.tobytes("jpeg"), dpi=72, height_px=height, width_px=width
    )


def _changed(original: bytes, marked: bytes, *, x: int, y: int) -> bool:
    """Tell whether a marked copy differs from the original at one pixel.

    Parameters
    ----------
    original
        The original JPEG.
    marked
        The marked copy, the same size.
    x
        The pixel's column.
    y
        The pixel's row.

    Returns
    -------
    bool
        Whether any color channel differs by more than `_TOLERANCE`.
    """

    before = pymupdf.Pixmap(original).pixel(x, y)
    after = pymupdf.Pixmap(marked).pixel(x, y)
    return any(abs(a - b) > _TOLERANCE for a, b in zip(before, after, strict=True))


def test_a_box_on_a_wide_page_is_outlined_where_the_grid_puts_it(
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """The outline follows the box's grid position on a page wider than it is tall.

    The image is 1000 by 600 pixels, as a page turned upright from its side can be.
    The box from 100 to 400 across and 200 to 500 down the 0-1000 grid covers
    pixels 100 to 400 across and 120 to 300 down. Its edges change on the copy,
    while its middle and a far corner of the page stay as they were.
    """

    image = _blank_image(height=600, width=1000)
    answer = PageAnswer.model_validate(
        page_answer(page_item(box=[100, 200, 400, 500], ref="a", text="Name"))
    )

    overlays = mark_proposals(answer=answer, image=image)

    assert overlays.legend.splitlines()[1:] == ['I1 item 1 ref="a" on sheet 1']
    (sheet,) = overlays.sheets
    assert (sheet.width_px, sheet.height_px) == (1000, 600)
    marked = sheet.data
    assert all(_changed(image.data, marked, x=100, y=y) for y in range(140, 290, 30))
    assert all(_changed(image.data, marked, x=x, y=120) for x in range(130, 380, 50))
    assert not _changed(image.data, marked, x=250, y=210)
    assert not _changed(image.data, marked, x=950, y=560)


def test_a_malformed_box_or_shared_reference_is_named_and_not_drawn(
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A box with its corners swapped is listed as omitted and draws no sheet.

    Two items share one reference, so the legend says so for each. The first has a
    valid box and is drawn. The second has its corners swapped, so the legend says
    why it is left off and only one sheet is made.
    """

    image = _blank_image(height=800, width=600)
    answer = PageAnswer.model_validate(
        page_answer(
            page_item(box=[100, 100, 300, 200], ref="r", text="First"),
            page_item(box=[500, 600, 400, 700], ref="r", text="Second"),
        )
    )

    overlays = mark_proposals(answer=answer, image=image)

    assert overlays.legend.splitlines()[1:] == [
        'I1 item 1 ref="r" (ref is used 2 times) on sheet 1',
        'I2 item 2 ref="r" (ref is used 2 times) omitted because [500, 600, 400, '
        "700] needs x0 < x1 and y0 < y1",
    ]
    assert len(overlays.sheets) == 1


def test_boxes_whose_outlines_would_overlap_go_on_separate_sheets(
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """Two items with the same box are each drawn alone, on sheets 1 and 2."""

    image = _blank_image(height=800, width=600)
    box = [200, 200, 800, 400]
    answer = PageAnswer.model_validate(
        page_answer(
            page_item(box=box, ref="a", text="One"),
            page_item(box=box, ref="b", text="Two"),
        )
    )

    overlays = mark_proposals(answer=answer, image=image)

    assert overlays.legend.splitlines()[1:] == [
        'I1 item 1 ref="a" on sheet 1',
        'I2 item 2 ref="b" on sheet 2',
    ]
    assert len(overlays.sheets) == 2
