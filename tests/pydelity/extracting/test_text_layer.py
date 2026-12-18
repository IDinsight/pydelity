"""Tests for reading a page's text layer and writing its spelling guide.

Page furniture and images are found on the upright image's grid, so a page the PDF
shows turned must give the same places as the same page shown upright. The test PDFs
are the W-9 instructions and a copy whose second page has the rotation attribute 90,
and pages made in the test that place three images or store a line twice. The
spelling guide is written from stored lines only when the setting is on and the
survey rated the page's text layer ``good``.
"""

# Standard Library
from collections.abc import Callable, Mapping
from pathlib import Path

# Third Party Library
import pymupdf
import pytest

# Package Library
from pydelity.extracting.schemas import PageContext, PageRepeatedLine
from pydelity.extracting.text_layer import (
    PageText,
    StoredLine,
    guide_lines,
    read_lines,
    read_page_text,
)
from pydelity.styles import StyleRun
from pydelity.surveying.schemas import Angle, Facts

# The boxes on the upright grid of the images on the page `_images_pdf` writes that
# are large enough to count as pictures: 200 by 60 points, and 18 by 18 points.
_PICTURE_BOXES = ((163, 253, 490, 328), (654, 253, 683, 275))

# Stored lines a spelling guide is written from: a line with a ligature, a
# replacement character and a control character, a line of only spaces, and a plain
# line. Their boxes play no part in the guide.
_GUIDE_SOURCE = PageText(
    fills=(),
    furniture={},
    images=(),
    lines=(
        StoredLine(box=(100, 100, 400, 130), text="\ufb01nal cost\ufffd\u0007"),
        StoredLine(box=(100, 200, 400, 230), text="   "),
        StoredLine(box=(100, 300, 400, 330), text="Total due"),
    ),
    measured=False,
    styled_lines=(),
)

# The copy of `_UPRIGHT` whose second page the PDF shows a quarter turn clockwise.
_TURNED = "irs_w9_instructions_rotated.pdf"

# The W-9 instructions, every page shown upright.
_UPRIGHT = "irs_w9_instructions.pdf"


def _furniture(
    path: Path,
    *,
    line: PageRepeatedLine,
    page_context: Callable[..., PageContext],
    rotation: Angle,
) -> tuple[PageContext, Mapping[str, tuple[tuple[int, ...], ...]]]:
    """Find where a furniture line sits on the second page of a PDF.

    Parameters
    ----------
    path
        The PDF.
    line
        The furniture line.
    page_context
        The fixture that builds a page context.
    rotation
        The clockwise turn that makes the displayed page upright.

    Returns
    -------
    tuple[PageContext, Mapping[str, tuple[tuple[int, ...], ...]]]
        The page's context, with its displayed size and rotation attribute, and
        the line's places on the upright image's grid.
    """

    with pymupdf.open(path) as document:
        page = document[1]
        context = page_context(
            height_pt=page.rect.height,
            page_count=len(document),
            page_index=1,
            repeated_lines=[line],
            rotation=rotation,
            rotation_attribute=page.rotation,
            width_pt=page.rect.width,
        )
        return context, read_page_text(document, context=context).furniture


def _images_pdf(*, rotation_attribute: Angle) -> Path:
    """Write a one-page PDF that places a large, a small and a too-narrow image.

    On the US Letter page as it is stored, the images sit at 200 by 60 points, 18 by
    18 points, and 17 by 40 points.

    Parameters
    ----------
    rotation_attribute
        The page's rotation attribute, the clockwise turn the PDF shows it with.

    Returns
    -------
    Path
        The PDF, ``images.pdf`` in the current folder.
    """

    path = Path("images.pdf")
    pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 4, 4), False)
    pixmap.clear_with(128)
    with pymupdf.open() as document:
        page = document.new_page(height=792, width=612)
        for rect in [(100, 200, 300, 260), (400, 200, 418, 218), (400, 300, 417, 340)]:
            page.insert_image(pymupdf.Rect(rect), keep_proportion=False, pixmap=pixmap)
        page.set_rotation(rotation_attribute)
        document.save(path)
    return path


def test_a_line_stored_twice_in_one_place_is_read_once(
    page_context: Callable[..., PageContext],
) -> None:
    """A line the PDF stores twice in one box counts once, and in two places twice.

    The page stores "Total due" twice at the same point and once lower down, then
    "Signed". The repeat in the same place is left out, and the copy lower down,
    which sits in another box, is kept.
    """

    with pymupdf.open() as document:
        page = document.new_page(height=792, width=612)
        for point in [(72, 100), (72, 100), (72, 400)]:
            page.insert_text(point, "Total due", fontsize=12)
        page.insert_text((72, 500), "Signed", fontsize=12)
        lines = read_lines(document, context=page_context())

    assert [line.text for line in lines] == ["Total due", "Total due", "Signed"]
    assert lines[0].box != lines[1].box
    assert len(set(lines)) == len(lines)


def test_a_thin_line_drawn_alone_under_text_underlines_it_without_pymupdf_s_mark(
    monkeypatch: pytest.MonkeyPatch, page_context: Callable[..., PageContext]
) -> None:
    """A thin rectangle under text, with nothing drawn at its ends, underlines it.

    PyMuPDF leaves its underline mark off some drawn underlines, such as thin filled
    rectangles in some PDFs. It marks the ones this test draws, so the test clears
    the mark from every span it reads. The first line's rectangle runs from the
    text's start to its end with nothing else drawn there, so the whole line is
    underlined. The second line's rectangle meets a rule drawn down from its right
    end, as a table's rules meet, so without the mark its line is not underlined.
    Neither line has a letter that reaches below its baseline, so neither rectangle
    is drawn over a letter's ink.
    """

    get_text = pymupdf.Page.get_text

    def unmarked(self: pymupdf.Page, *args: object, **kwargs: object) -> object:
        """Read the page's text, then clear PyMuPDF's underline mark from each span."""

        read = get_text(self, *args, **kwargs)
        if isinstance(read, dict):
            for block in read.get("blocks", []):
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        if "char_flags" in span:
                            span["char_flags"] &= ~pymupdf.mupdf.FZ_STEXT_UNDERLINE
        return read

    monkeypatch.setattr(pymupdf.Page, "get_text", unmarked)
    texts = [("Infant formula:", 120.0), ("Cow milk ration", 200.0)]
    with pymupdf.open() as document:
        page = document.new_page(height=792, width=612)
        for text, baseline in texts:
            page.insert_text((72, baseline), text, fontsize=12)
            right = 72 + pymupdf.get_text_length(text, fontsize=12)
            page.draw_rect(
                pymupdf.Rect(72, baseline + 1.2, right, baseline + 2),
                color=None,
                fill=(0, 0, 0),
            )
        # The rule starts at the right end of the second line's rectangle.
        page.draw_line((right, baseline + 1.6), (right, baseline + 60), width=0.5)
        page_text = read_page_text(document, context=page_context(styles=True))

    runs = {line.text: line.runs for line in page_text.styled_lines}
    assert runs == {
        "Infant formula:": (
            StyleRun(
                bold=False,
                color=None,
                end=15,
                italic=False,
                start=0,
                strikethrough=False,
                underline=True,
            ),
        ),
        "Cow milk ration": (),
    }


def test_furniture_on_a_turned_page_is_found_at_its_upright_place(
    facts_of: Callable[[str], Facts],
    page_context: Callable[..., PageContext],
    pdf_path: Callable[[str], Path],
) -> None:
    """A running footer on a page shown turned is found where the upright page has it.

    The PDF shows the page a quarter turn clockwise, so a turn of 270 degrees
    clockwise makes it upright. On the upright image the footer sits at the bottom
    of the page, at the same grid place as on the copy shown upright.
    """

    footer = next(
        line
        for line in facts_of(_TURNED).repeated_lines
        if line.text.startswith("Instr. for Req. of Form W-9")
    )
    line = PageRepeatedLine(
        id=footer.id, normalized=footer.normalized, text=footer.text, use="artifact"
    )

    turned, found = _furniture(
        pdf_path(_TURNED), line=line, page_context=page_context, rotation=270
    )
    upright, expected = _furniture(
        pdf_path(_UPRIGHT), line=line, page_context=page_context, rotation=0
    )

    assert 1 in footer.pages
    assert (turned.rotation_attribute, upright.rotation_attribute) == (90, 0)
    assert (turned.width_pt, turned.height_pt) == (upright.height_pt, upright.width_pt)
    assert len(found[line.id]) == 1
    assert found[line.id][0][1] > 900
    assert found == expected


@pytest.mark.parametrize(
    ("rotation_attribute", "rotation"), [(0, 0), (90, 270)], ids=["upright", "turned"]
)
def test_images_are_found_at_their_upright_place_and_narrow_ones_are_left_out(
    page_context: Callable[..., PageContext], rotation: Angle, rotation_attribute: Angle
) -> None:
    """Each image at least 18 points on its shorter side is kept, on the upright grid.

    The page shown turned a quarter turn clockwise, made upright by a turn of 270
    degrees, gives the boxes the upright page gives. The image 17 points wide is
    left out.
    """

    with pymupdf.open(_images_pdf(rotation_attribute=rotation_attribute)) as document:
        page = document[0]
        context = page_context(
            height_pt=page.rect.height,
            rotation=rotation,
            rotation_attribute=page.rotation,
            width_pt=page.rect.width,
        )
        found = read_page_text(document, context=context)

    assert context.rotation_attribute == rotation_attribute
    assert found.images == _PICTURE_BOXES


@pytest.mark.parametrize(
    ("spelling_guide", "text_quality", "expected"),
    [
        (True, "good", ["final cost", "Total due"]),
        (False, "good", []),
        (True, "garbled", []),
        (True, "none", []),
    ],
    ids=["on", "off", "garbled", "none"],
)
def test_the_spelling_guide_is_written_only_for_a_good_text_layer_with_the_setting_on(
    expected: list[str],
    page_context: Callable[..., PageContext],
    spelling_guide: bool,
    text_quality: str,
) -> None:
    """The guide gives the stored lines when it applies, and nothing otherwise.

    With the setting on and a good text layer, the ligature is written as its
    letters, the replacement and control characters are left out, and the line of
    only spaces is dropped. With the setting off, or a text layer rated garbled or
    none, the guide is empty.
    """

    context = page_context(spelling_guide=spelling_guide, text_quality=text_quality)

    assert guide_lines(_GUIDE_SOURCE, context=context) == expected
