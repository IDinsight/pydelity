"""Tests for the supplementary view that shows content under later paint.

Each test builds a small PDF in memory, renders its displayed page as page
extraction does, and asks for the supplementary view of the same page. A pixel
counts as dark when its three color channels add up to less than 300, so the mid
gray covers used here are not dark and black ink is.
"""

# Third Party Library
import pymupdf

# Package Library
from pydelity.extracting.replay import replay

# The most a pixel's three channels may add up to and still count as ink.
_DARK = 300

# The mid gray of the covers drawn over earlier content.
_GRAY = (0.5, 0.5, 0.5)

# The covered line of text and where it is printed.
_LINE = "SECRET 12345"
_LINE_ORIGIN = (40, 100)
_LINE_SIZE = 20

# The cover drawn over that line, in points.
_LINE_COVER = pymupdf.Rect(30, 80, 200, 110)


def _changed(
    visible: pymupdf.Pixmap, supplement: pymupdf.Pixmap
) -> list[tuple[int, int]]:
    """List the pixels where the supplementary view differs from the visible page.

    Parameters
    ----------
    visible
        The visible page image.
    supplement
        The supplementary view, the same size.

    Returns
    -------
    list[tuple[int, int]]
        Each differing pixel's column and row, counted from the image's corner.
    """

    return [
        (x, y)
        for y in range(visible.height)
        for x in range(visible.width)
        if visible.pixel(x, y) != supplement.pixel(x, y)
    ]


def _dark(pixmap: pymupdf.Pixmap, *, box: pymupdf.IRect) -> int:
    """Count the dark pixels inside a box.

    Parameters
    ----------
    pixmap
        The image.
    box
        The pixels to count, counted from the image's corner.

    Returns
    -------
    int
        How many pixels in the box are dark.
    """

    return sum(
        1
        for y in range(box.y0, box.y1)
        for x in range(box.x0, box.x1)
        if sum(pixmap.pixel(x, y)) < _DARK
    )


def _views(
    page: pymupdf.Page, *, rotation: int = 0, zoom: float = 1
) -> tuple[pymupdf.Pixmap, pymupdf.Pixmap | None]:
    """Render a page and its supplementary view as page extraction does.

    Parameters
    ----------
    page
        The page.
    rotation
        The clockwise turn that shows the displayed page upright.
    zoom
        The scale from points to pixels.

    Returns
    -------
    tuple[pymupdf.Pixmap, pymupdf.Pixmap | None]
        The visible page image, then the supplementary view or ``None``.
    """

    matrix = pymupdf.Matrix(zoom, zoom).prerotate(rotation)
    display = page.get_displaylist(annots=True)
    visible = display.get_pixmap(alpha=False, matrix=matrix)
    return visible, replay(display=display.this, matrix=matrix, visible=visible)


def test_a_line_under_a_separate_box_shows_its_ink_in_the_supplement() -> None:
    """A gray box drawn over a line of text shows the line in the supplement.

    The visible page has no dark pixel under the box. The supplementary view has
    the same image size and exactly as many dark pixels there as the page renders
    without the box. Every pixel more than 4 pixels outside the box is as visible.
    """

    with pymupdf.open() as document, pymupdf.open() as reference:
        page = document.new_page(height=200, width=300)
        page.insert_text(_LINE_ORIGIN, _LINE, fontsize=_LINE_SIZE)
        page.draw_rect(_LINE_COVER, color=None, fill=_GRAY)
        uncovered = reference.new_page(height=200, width=300)
        uncovered.insert_text(_LINE_ORIGIN, _LINE, fontsize=_LINE_SIZE)

        visible, supplement = _views(page)
        expected = uncovered.get_pixmap(alpha=False)

    assert supplement is not None
    assert supplement.irect == visible.irect
    box = _LINE_COVER.irect
    assert _dark(visible, box=box) == 0
    assert _dark(supplement, box=box) == _dark(expected, box=box) > 0
    margin = pymupdf.IRect(box.x0 - 4, box.y0 - 4, box.x1 + 4, box.y1 + 4)
    assert all(margin.contains(pixel) for pixel in _changed(visible, supplement))


def test_a_placed_scan_under_later_text_shows_the_scan_s_strokes() -> None:
    """Gray text printed over a placed scan shows the scan's strokes under it.

    The scan is a raster with two black rules, placed in the middle of the page,
    and large gray text covers part of both rules. At twice the page's size, the
    supplementary view has as many dark pixels around the rules as the page renders
    without the text, and more than the visible page has.
    """

    scan = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 100), False)
    scan.set_rect(scan.irect, (255, 255, 255))
    for x in range(20, 180):
        for y in (40, 41, 42, 60, 61, 62):
            scan.set_pixel(x, y, (0, 0, 0))
    placed = pymupdf.Rect(50, 50, 250, 150)

    with pymupdf.open() as document, pymupdf.open() as reference:
        page = document.new_page(height=200, width=300)
        page.insert_image(placed, pixmap=scan)
        page.insert_text((60, 115), "WATERMARK", color=(0.6, 0.6, 0.6), fontsize=40)
        uncovered = reference.new_page(height=200, width=300)
        uncovered.insert_image(placed, pixmap=scan)

        visible, supplement = _views(page, zoom=2)
        expected = uncovered.get_pixmap(alpha=False, matrix=pymupdf.Matrix(2, 2))

    assert supplement is not None
    rules = pymupdf.IRect(100, 160, 500, 260)
    assert _dark(supplement, box=rules) == _dark(expected, box=rules)
    assert _dark(supplement, box=rules) > _dark(visible, box=rules)


def test_text_clipped_to_a_turned_shape_over_a_scan_shows_the_scan_s_strokes() -> None:
    """Gray text drawn inside a turned clip over a placed scan shows the scan under it.

    The scan and text are as in the test above, but the text is drawn inside a
    four-sided clip path whose edges are not level, as a slanted watermark can be.
    The visible page has fewer dark pixels around the rules than the page renders
    without the text. The supplementary view has exactly as many.
    """

    scan = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 100), False)
    scan.set_rect(scan.irect, (255, 255, 255))
    for x in range(20, 180):
        for y in (40, 41, 42, 60, 61, 62):
            scan.set_pixel(x, y, (0, 0, 0))
    placed = pymupdf.Rect(50, 50, 250, 150)
    # In PDF coordinates, with the origin at the bottom left: a slanted clip
    # around the text, then the text itself.
    clipped = (
        b"\nq 55 70 m 280 60 l 285 120 l 60 130 l h W n"
        b" BT /helv 40 Tf 0.6 0.6 0.6 rg 1 0 0 1 60 85 Tm (WATERMARK) Tj ET Q\n"
    )

    with pymupdf.open() as document, pymupdf.open() as reference:
        page = document.new_page(height=200, width=300)
        page.insert_image(placed, pixmap=scan)
        page.insert_font(fontname="helv")
        last = page.get_contents()[-1]
        document.update_stream(last, document.xref_stream(last) + clipped)
        uncovered = reference.new_page(height=200, width=300)
        uncovered.insert_image(placed, pixmap=scan)

        visible, supplement = _views(page, zoom=2)
        expected = uncovered.get_pixmap(alpha=False, matrix=pymupdf.Matrix(2, 2))

    rules = pymupdf.IRect(100, 160, 500, 260)
    assert _dark(visible, box=rules) < _dark(expected, box=rules)
    assert supplement is not None
    assert _dark(supplement, box=rules) == _dark(expected, box=rules)


def test_a_turned_page_s_supplement_lines_up_with_its_upright_image() -> None:
    """A page the PDF turns, turned again to be upright, keeps every pixel in place.

    The page has a 90-degree rotation and is turned another 90 degrees, as the
    survey can ask. The supplementary view has the visible image's size and
    position, and every pixel where it differs is the pixel the page renders there
    without the gray box.
    """

    with pymupdf.open() as document, pymupdf.open() as reference:
        page = document.new_page(height=200, width=300)
        page.insert_text(_LINE_ORIGIN, _LINE, fontsize=_LINE_SIZE)
        page.draw_rect(_LINE_COVER, color=None, fill=_GRAY)
        page.set_rotation(90)
        uncovered = reference.new_page(height=200, width=300)
        uncovered.insert_text(_LINE_ORIGIN, _LINE, fontsize=_LINE_SIZE)
        uncovered.set_rotation(90)

        visible, supplement = _views(page, rotation=90)
        expected = uncovered.get_pixmap(
            alpha=False, matrix=pymupdf.Matrix(1, 1).prerotate(90)
        )

    assert supplement is not None
    assert supplement.irect == visible.irect == expected.irect
    changed = _changed(visible, supplement)
    assert changed
    assert all(supplement.pixel(x, y) == expected.pixel(x, y) for x, y in changed)


def test_annotations_stay_and_content_outside_the_crop_is_left_out() -> None:
    """A visible annotation stays as it is, and covered text off the crop stays out.

    The crop box starts 50 points down the page. The covered line inside it shows
    in the supplement, at its place on the cropped image. A red square annotation
    beside it keeps every pixel. A second covered line below the crop box changes
    nothing, so no pixel changes outside the first line's box.
    """

    with pymupdf.open() as document:
        page = document.new_page(height=320, width=300)
        page.insert_text(_LINE_ORIGIN, _LINE, fontsize=_LINE_SIZE)
        page.draw_rect(_LINE_COVER, color=None, fill=_GRAY)
        page.insert_text((40, 300), "OUTSIDE 999", fontsize=_LINE_SIZE)
        page.draw_rect(pymupdf.Rect(30, 280, 200, 310), color=None, fill=_GRAY)
        annotation = page.add_rect_annot(pymupdf.Rect(220, 60, 280, 140))
        annotation.set_colors(stroke=(1, 0, 0))
        annotation.set_border(width=3)
        annotation.update()
        page.set_cropbox(pymupdf.Rect(0, 50, 300, 250))

        visible, supplement = _views(page)

    assert supplement is not None
    assert (visible.width, visible.height) == (300, 200)
    shown = pymupdf.IRect(26, 26, 204, 64)
    changed = _changed(visible, supplement)
    assert changed
    assert all(shown.contains(pixel) for pixel in changed)
    assert _dark(supplement, box=shown) > _dark(visible, box=shown) == 0
    assert visible.pixel(221, 50) == (255, 0, 0)
    assert all(
        visible.pixel(x, y) == supplement.pixel(x, y)
        for y in range(5, 95)
        for x in range(215, 285)
    )


def test_covered_content_the_pdf_no_longer_holds_gives_no_supplement() -> None:
    """A black box over text the PDF has removed gives no supplementary view.

    The page has a pale background. The line is redacted out of the page's
    content, keeping the background, then a black box is drawn where the line was.
    Only the plain background is left under the box, so the call returns no image
    rather than a view with something made up.
    """

    with pymupdf.open() as document:
        page = document.new_page(height=200, width=300)
        page.draw_rect(page.rect, color=None, fill=(1, 1, 0.8))
        page.insert_text(_LINE_ORIGIN, _LINE, fontsize=_LINE_SIZE)
        page.add_redact_annot(_LINE_COVER, fill=False)
        page.apply_redactions(graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
        page.draw_rect(_LINE_COVER, color=None, fill=(0, 0, 0))
        assert page.get_text() == ""
        assert len(page.get_bboxlog()) == 2

        _, supplement = _views(page)

    assert supplement is None
