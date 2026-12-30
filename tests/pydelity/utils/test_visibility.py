"""Tests for keeping only the stored text a page displays."""

# Standard Library
from collections.abc import Callable
from pathlib import Path
from typing import Any

# Third Party Library
import pymupdf

# Package Library
from pydelity.utils.visibility import visible_blocks


def _spans(blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """List the spans of measured text blocks in reading order.

    Parameters
    ----------
    blocks
        The blocks `visible_blocks` keeps.

    Returns
    -------
    list[dict[str, Any]]
        Each span of each line of each block.
    """

    return [
        span for block in blocks for line in block["lines"] for span in line["spans"]
    ]


def test_text_under_later_paint_or_drawn_invisibly_is_left_out() -> None:
    """Only the line printed in the open is kept from a page with hidden lines.

    The page has a plainly filled line, a line drawn in the invisible text mode and a
    line that a black rectangle drawn after it covers. Only the first is kept.
    """

    document = pymupdf.open()
    page = document.new_page(height=200, width=300)
    page.insert_text((20, 40), "Shown in the open", fontsize=14)
    page.insert_text((20, 80), "Drawn invisibly", fontsize=14, render_mode=3)
    page.insert_text((20, 120), "Painted over", fontsize=14)
    page.draw_rect(pymupdf.Rect(15, 100, 200, 130), color=(0, 0, 0), fill=(0, 0, 0))

    kept = [span["text"] for span in _spans(visible_blocks(page))]

    assert kept == ["Shown in the open"]


def test_text_drawn_with_both_fill_and_outline_is_kept() -> None:
    """A line drawn filled and then outlined in the same color is kept.

    PDF writers draw bold this way when a font has no bold face. The outline of each
    letter is drawn over the letter itself and hides nothing.
    """

    document = pymupdf.open()
    page = document.new_page(height=100, width=300)
    page.insert_text((20, 40), "Shown in the open", fontsize=14)
    page.insert_text((20, 80), "Drawn in bold", fontsize=14, render_mode=2)

    kept = [span["text"] for span in _spans(visible_blocks(page))]

    assert kept == ["Shown in the open", "Drawn in bold"]


def test_white_text_on_white_paper_with_ink_inside_its_letters_is_left_out() -> None:
    """White digits drawn around black dots are left out, and a visible line is kept.

    Each white "0" is drawn on white paper around a black dot that sits inside the
    letter's opening. The digits change no pixel of the displayed page, so they are
    not kept, though each digit's box holds dark ink.
    """

    document = pymupdf.open()
    page = document.new_page(height=160, width=200)
    page.insert_text((30, 32), "Shown in the open", fontsize=13)
    width = pymupdf.get_text_length("0", fontsize=24)
    for index in range(5):
        page.draw_circle(
            (30 + (index + 0.5) * width, 71.5), 1, color=(0, 0, 0), fill=(0, 0, 0)
        )
    before = page.get_pixmap(matrix=pymupdf.Matrix(4, 4)).samples
    page.insert_text((30, 80), "00000", color=(1, 1, 1), fontsize=24)

    kept = [span["text"] for span in _spans(visible_blocks(page))]

    assert page.get_pixmap(matrix=pymupdf.Matrix(4, 4)).samples == before
    assert kept == ["Shown in the open"]


def test_a_visible_arabic_title_and_subtitle_are_kept(
    pdf_path: Callable[[str], Path],
) -> None:
    """The Arabic title and subtitle printed in the open on page 1 are kept.

    The title is two lines of 46 points, and the subtitle beneath it one line of 27
    points. Nothing is drawn over them. Their stored characters come from joined
    letter forms, so they do not match the painted glyphs one for one.
    """

    with pymupdf.open(pdf_path("irs_pub1_arabic.pdf")) as document:
        spans = _spans(visible_blocks(document[0]))

    sizes = [round(span["size"]) for span in spans if span["text"].strip()]
    assert sorted(size for size in sizes if size >= 20) == [27, 46, 46]
