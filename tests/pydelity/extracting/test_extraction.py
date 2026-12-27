"""Tests for the page extraction step: page files, the verifier, reuse and failures.

Each test makes a small PDF of its own, surveys it and extracts its pages against the
stand-in provider server, whose answers the test writes. Blank pages have no text
layer, so their text is not compared; the text pages have a running header on every
page and three lines of their own.
"""

# Standard Library
import asyncio
import base64
import hashlib
import json
import re

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Literal

# Third Party Library
import pymupdf
import pytest

# Package Library
import pydelity

from pydelity.config.loading import resolve_config
from pydelity.errors import ExtractionError, ProviderError, PydelityWarning
from pydelity.extracting.extraction import page_context as make_page_context
from pydelity.extracting.prompts import (
    SUPPLEMENT,
    VISIBLE_TARGET,
    extract_page,
    verify_page,
)
from pydelity.extracting.rendering import RENDERING_SETTINGS, PdfWorker
from pydelity.extracting.schemas import (
    AnswerItem,
    PageAnswer,
    PageContext,
    PageFile,
    PageRepeatedLine,
)
from pydelity.extracting.text_layer import PageText, StoredLine, guide_lines
from pydelity.extracting.validators import check_form_fields
from pydelity.surveying.schemas import Angle, FormField
from tests.fixtures.mock_providers import MockProviders, RecordedRequest

# A code item's text, with indentation and a line break to keep.
_CODE = "def total(values):\n    return sum(values)  # all of them"

# How the label of a neighboring page's image ends.
_CONTEXT_ONLY = "It is for context only, and nothing from it goes in the answer."

# How the spelling guide's paragraph opens in the rules of a page that sends a guide.
_GUIDE_RULES = "Spelling guide. The page's stored lines come with the page"

# The running header at the top of every text page.
_HEADER = "Quarterly Notice Header"

# How the text about the page to extract names its image.
_IMAGES_LINE = "The image right after this text is the page to extract."

# How the user message ends on each page of a 5-page PDF, after the sentence naming
# the page's own image, by how many neighboring pages each request shows and the page.
_IMAGES_ENDINGS = {
    **{(0, index): "" for index in range(5)},
    (2, 0): " The last two images show the two pages after it, for context only.",
    (2, 1): (
        " The image before this text shows the page before it, and the last two "
        "images the two pages after it, all for context only."
    ),
    (2, 2): (
        " The two images before this text show the two pages before it, and the last "
        "two images the two pages after it, all for context only."
    ),
    (2, 3): (
        " The two images before this text show the two pages before it, and the last "
        "image the page after it, all for context only."
    ),
    (2, 4): (
        " The two images before this text show the two pages before it, for context "
        "only."
    ),
}

# The sentence that tells both page extraction models what decides an item's kind.
_KIND_RULE = "An item's kind follows the rules above, never a label's description."

# The spelling guide's sentence on a symbol the stored text lacks.
_LACKING_SYMBOL_RULE = (
    "A symbol the stored text lacks, such as a check box, an arrow or a star drawn as "
    "a graphic, is still written, with the character the image shows."
)

# How the legend before the verifier's marked copies of the page starts.
_LEGEND = (
    "Proposal legend in answer order. Each position starts at 1 within its kind.\n"
)

# The rest of the paragraph on neighboring pages, after its first sentence.
_NEIGHBORING_PAGES_REST = (
    "The text right before each image says which page it shows, and each image is "
    "turned upright. The neighboring pages are for context only. They show how a box, "
    "table, list or paragraph that runs across the page's edge carries on. Give only "
    "the content of the page to extract, with no item, text, ref or box from a "
    "neighboring page."
)

# The paragraph on neighboring pages when each request shows one page on each side.
_NEIGHBORING_PAGES_ONE = (
    "Neighboring pages. The image of the page to extract comes between images of the "
    "page before it and the page after it, where the PDF has them. "
    f"{_NEIGHBORING_PAGES_REST}"
)

# The paragraph on neighboring pages when each request shows two pages on each side.
_NEIGHBORING_PAGES_TWO = (
    "Neighboring pages. The image of the page to extract comes between images of up "
    "to two pages before it and up to two pages after it, where the PDF has them, in "
    f"page order. {_NEIGHBORING_PAGES_REST}"
)

# How the text about the page ends in an extraction request that shows one page on
# each side of it.
_ONE_EACH_SIDE = (
    " The image before this text shows the page before it, and the last image the "
    "page after it, both for context only."
)

# The verdict of a verifier that finds nothing wrong.
_PASSED = {"corrected": None, "passed": True, "problems": []}

# What PydanticAI puts around a retry message in the request that follows it.
_RETRY_FEEDBACK = re.compile(
    r"<pyai:retry_feedback>(.*?)</pyai:retry_feedback>", flags=re.DOTALL
)

# The sentence of the Text rule, which every page gets, on writing each symbol.
_SYMBOL_RULE = (
    "Write every symbol the image shows, with the character the image shows, such as "
    "a check box, an arrow, a pointer or a star drawn as a graphic."
)

# The lines of each text page, below its header.
_TEXT_LINES = (
    (
        "Payments are due by the end of March.",
        "Late payments add a penalty of five percent.",
        "Ask the office for a form.",
    ),
    (
        "Refunds arrive within six weeks.",
        "Keep copies of every receipt.",
        "Write to the office with questions.",
    ),
    (
        "Sign the return before mailing it.",
        "Mail it to the address shown below.",
        "Attach every page of the return.",
    ),
)

# The spelling guide section of the middle text page's requests: its header and lines
# as the PDF stores them.
_MIDDLE_PAGE_GUIDE = (
    "Spelling guide from the PDF's stored text, which the image overrides. The page's "
    "stored lines, in the order the PDF stores them, one JSON string per line:\n"
    + "\n".join(json.dumps(line) for line in [_HEADER, *_TEXT_LINES[1]])
)

# The heading of the checks section in a page verifier's request.
_VERIFIER_CHECKS = "Checks it still fails, which a correction must pass:\n"

# The heading of the hint differences section in a page verifier's request.
_VERIFIER_HINTS = "Differences from the hints, which the page image overrides:\n"

# How the text about the page ends in a verifier's request that shows neighboring
# pages, before the legend and the marked copies.
_VERIFIER_NEIGHBORS = (
    " Use the labeled neighboring pages for context only. Any marked copies after "
    "the legend show the target."
)


def _answer(
    *items: AnswerItem, containers: Sequence[dict[str, object]] = ()
) -> dict[str, object]:
    """Write a page answer as the model would send it.

    Parameters
    ----------
    *items
        The items, in reading order.
    containers
        The containers.

    Returns
    -------
    dict[str, object]
        The answer, as JSON-ready data.
    """

    return {
        "column_order": None,
        "containers": list(containers),
        "items": [item.model_dump(mode="json") for item in items],
    }


def _blank_pdf(*, pages: int) -> Path:
    """Write a PDF of blank US Letter pages, with no text layer.

    Parameters
    ----------
    pages
        How many pages.

    Returns
    -------
    Path
        The PDF, ``blank.pdf`` in the current folder.
    """

    path = Path("blank.pdf")
    with pymupdf.open() as document:
        for _ in range(pages):
            document.new_page(height=792, width=612)
        document.save(path)
    return path


def _boxes_pdf(*, pages: int) -> Path:
    """Write a PDF whose pages each show one black box at a height of their own.

    The pages have no text layer, so their text is not compared, and no two pages
    render the same image.

    Parameters
    ----------
    pages
        How many pages, at most 5.

    Returns
    -------
    Path
        The PDF, ``boxes.pdf`` in the current folder.
    """

    path = Path("boxes.pdf")
    with pymupdf.open() as document:
        for index in range(pages):
            page = document.new_page(height=792, width=612)
            top = 72 + 130 * index
            page.draw_rect(
                pymupdf.Rect(72, top, 540, top + 60), color=(0, 0, 0), fill=(0, 0, 0)
            )
        document.save(path)
    return path


def _covered_scan_pdf() -> Path:
    """Write a 2-page PDF of placed scans, the first partly under a gray box.

    Each page places a raster with two black rules across the middle of the page.
    The first page then draws an opaque gray box over part of both rules. Neither
    page has a text layer.

    Returns
    -------
    Path
        The PDF, ``covered.pdf`` in the current folder.
    """

    scan = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 400, 200), False)
    scan.set_rect(scan.irect, (255, 255, 255))
    for x in range(40, 360):
        for y in (80, 81, 82, 83, 120, 121, 122, 123):
            scan.set_pixel(x, y, (0, 0, 0))
    path = Path("covered.pdf")
    with pymupdf.open() as document:
        for index in range(2):
            page = document.new_page(height=792, width=612)
            page.insert_image(pymupdf.Rect(106, 296, 506, 496), pixmap=scan)
            if index == 0:
                page.draw_rect(
                    pymupdf.Rect(200, 350, 400, 450), color=None, fill=(0.5, 0.5, 0.5)
                )
        document.save(path)
    return path


def _evidence_parts(
    request: RecordedRequest, *, image: bytes, legend: str, provider: str
) -> list[str | bytes]:
    """Give a request's parts that come before any legend and marked copies.

    A verifier's request must end with a legend that starts as given, then the label
    and image of each marked copy of the page to extract, numbered from 1. Each copy
    has the size of the page image but is not the same image. Any other request's
    parts are given whole.

    Parameters
    ----------
    request
        The extraction model's or the verifier's request.
    image
        The image of the page to extract, as the request sends it unmarked.
    legend
        How the verifier's legend starts.
    provider
        The provider the request went to.

    Returns
    -------
    list[str | bytes]
        The parts before the legend.
    """

    parts = _parts(request, provider=provider)
    if request.agent != "verifier":
        return parts

    start = next(
        index
        for index, part in enumerate(parts)
        if isinstance(part, str) and part.startswith(_LEGEND)
    )
    assert str(parts[start]).startswith(legend)
    sheets = parts[start + 1 :]
    count = len(sheets) // 2
    assert count >= 1
    assert sheets[::2] == [
        f"Marked copy of the target, sheet {number} of {count}."
        for number in range(1, count + 1)
    ]
    page = pymupdf.Pixmap(image)
    for sheet in sheets[1::2]:
        assert isinstance(sheet, bytes)
        assert sheet != image
        marked = pymupdf.Pixmap(sheet)
        assert (marked.width, marked.height) == (page.width, page.height)
    return parts[:start]


def _figure_page(answer_item: Callable[..., AnswerItem]) -> dict[str, object]:
    """Write the answer for a page that is one picture.

    Parameters
    ----------
    answer_item
        The fixture that builds an item.

    Returns
    -------
    dict[str, object]
        One figure item covering the page.
    """

    return _answer(
        answer_item(
            box=[0, 0, 1000, 1000],
            figure={
                "cell": None,
                "description": "A photograph.",
                "description_language": "en",
                "styles": None,
                "text": None,
            },
            kind="figure",
            label="Figure",
            language=None,
            ref="f1",
            text=None,
        )
    )


def _instructions(request: RecordedRequest, *, provider: str) -> str:
    """Give the instructions a model request sent, as one text.

    Parameters
    ----------
    request
        The recorded request.
    provider
        ``anthropic`` (a ``system`` list of text blocks) or ``openai`` (the
        ``system`` messages at the start of ``input``).

    Returns
    -------
    str
        The instructions.
    """

    if provider == "anthropic":
        return json.dumps(request.body["system"], ensure_ascii=False)
    messages = request.body["input"]
    assert isinstance(messages, list)
    return "\n\n".join(
        str(message["content"]) for message in messages if message["role"] == "system"
    )


def _page_images(path: Path, *, rotations: Sequence[Angle]) -> list[bytes]:
    """Render each page of a PDF upright, as page extraction renders a page image.

    Parameters
    ----------
    path
        The PDF.
    rotations
        Each page's clockwise turn, in page order.

    Returns
    -------
    list[bytes]
        Each page's JPEG image.
    """

    async def render() -> list[bytes]:
        """Open the PDF in a worker and render each page."""

        async with PdfWorker(path) as worker:
            return [
                (await worker.page_image(page_index=index, rotation=rotation)).data
                for index, rotation in enumerate(rotations)
            ]

    return asyncio.run(render())


def _page_requests(mock: MockProviders) -> list[tuple[int | None, str | None]]:
    """List the page and agent of each model request the stand-in received.

    Parameters
    ----------
    mock
        The stand-in server.

    Returns
    -------
    list[tuple[int | None, str | None]]
        Each model request's page index and agent, ``None`` and ``surveyor`` for the
        survey's.
    """

    return [
        (request.page_index, request.agent)
        for request in mock.requests
        if request.route == "model"
    ]


def _parts(request: RecordedRequest, *, provider: str) -> list[str | bytes]:
    """Give the texts and images of a model request's first user message, in order.

    Parameters
    ----------
    request
        The recorded request.
    provider
        ``anthropic`` or ``openai``.

    Returns
    -------
    list[str | bytes]
        Each text part as text and each image as its decoded bytes.
    """

    messages = request.body["messages" if provider == "anthropic" else "input"]
    assert isinstance(messages, list)
    first = next(message for message in messages if message["role"] == "user")
    parts: list[str | bytes] = []
    for part in first["content"]:
        if part["type"] in ("input_text", "text"):
            parts.append(part["text"])
        elif part["type"] == "image":
            parts.append(base64.b64decode(part["source"]["data"]))
        elif part["type"] == "input_image":
            parts.append(base64.b64decode(part["image_url"].split(",", 1)[1]))
    return parts


def _retry_messages(request: RecordedRequest) -> list[str]:
    """Give the retry messages a model request sends after earlier answers.

    Parameters
    ----------
    request
        The recorded request.

    Returns
    -------
    list[str]
        The text of each retry message, oldest first, as the request's JSON holds
        it.
    """

    return _RETRY_FEEDBACK.findall(json.dumps(request.body, ensure_ascii=False))


def _survey_answer(
    profile_labels: list[dict[str, object]], **changes: object
) -> dict[str, object]:
    """Write a survey answer whose labels are the test profile's.

    The running header of the text pages, the PDF's only repeated line, is page
    furniture.

    Parameters
    ----------
    profile_labels
        The labels.
    **changes
        Top-level keys to replace.

    Returns
    -------
    dict[str, object]
        The answer, as JSON-ready data.
    """

    answer: dict[str, object] = {
        "artifacts": [
            {
                "description": "The running header.",
                "id": "A1",
                "position": "top",
                "repeated_line_ids": ["R1"],
            }
        ],
        "continuation_notes": [],
        "labels": profile_labels,
        "languages": ["en"],
        "non_artifact_lines": [],
        "notes": [],
        "page_numbering": [],
        "regions": [],
        "rotation": [],
        "start_markers": [],
        "writing_direction": {"default": "ltr", "ranges": []},
    }
    answer.update(changes)
    return answer


def _table_picture_pdf() -> Path:
    """Write a one-page PDF that places one picture, 94 by 60 points, in a table.

    The page has no text layer, so its text is not compared. The picture's box on
    the grid is ``[500, 379, 654, 455]``.

    Returns
    -------
    Path
        The PDF, ``table.pdf`` in the current folder.
    """

    path = Path("table.pdf")
    pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 4, 4), False)
    pixmap.clear_with(128)
    with pymupdf.open() as document:
        page = document.new_page(height=792, width=612)
        page.draw_rect(pymupdf.Rect(61, 237, 551, 396), color=(0, 0, 0))
        page.insert_image(
            pymupdf.Rect(306, 300, 400, 360), keep_proportion=False, pixmap=pixmap
        )
        document.save(path)
    return path


def _text_answer(
    answer_item: Callable[..., AnswerItem], *, lines: Sequence[str]
) -> dict[str, object]:
    """Write a text page's answer: its header as page furniture, then its lines.

    Parameters
    ----------
    answer_item
        The fixture that builds an item.
    lines
        The lines to give as body text, one item each, ``t0``, ``t1`` and so on.

    Returns
    -------
    dict[str, object]
        The answer, with the header covering where the page prints it.
    """

    header = answer_item(
        box=[80, 20, 600, 70],
        label="Page furniture",
        ref="h",
        role="artifact",
        text=_HEADER,
    )
    body = [
        answer_item(
            box=[100, 120 + 50 * index, 900, 160 + 50 * index], ref=f"t{index}"
        ).model_copy(update={"text": line})
        for index, line in enumerate(lines)
    ]
    return _answer(header, *body)


def _styled_pdf() -> Path:
    """Write a 1-page PDF with a bold red word in a line and a pink box of text.

    Returns
    -------
    Path
        The PDF, ``styled.pdf`` in the current folder; its text layer is good. The
        line ``Refer URGENTLY to hospital`` sits at 120 points from the top with
        ``URGENTLY`` in bold red, and the line ``Classify as SEVERE`` sits inside a
        pink box from 300 to 400 points.
    """

    path = Path("styled.pdf")
    with pymupdf.open() as document:
        page = document.new_page(height=792, width=612)
        left = 72.0
        for text, font, color in [
            ("Refer ", "helv", (0, 0, 0)),
            ("URGENTLY", "hebo", (0.8, 0, 0)),
            (" to hospital", "helv", (0, 0, 0)),
        ]:
            page.insert_text((left, 120), text, color=color, fontname=font, fontsize=12)
            left += pymupdf.get_text_length(text, fontname=font, fontsize=12)
        page.draw_rect(
            pymupdf.Rect(72, 300, 540, 400), color=None, fill=(0.96, 0.71, 0.76)
        )
        page.insert_text((90, 340), "Classify as SEVERE", fontsize=12)
        document.save(path)
    return path


def _text_pdf() -> Path:
    """Write a 3-page PDF of text: a running header and three lines on each page.

    Returns
    -------
    Path
        The PDF, ``text.pdf`` in the current folder; its text layer is good.
    """

    path = Path("text.pdf")
    with pymupdf.open() as document:
        for lines in _TEXT_LINES:
            page = document.new_page(height=792, width=612)
            page.insert_text((72, 40), _HEADER, fontsize=10)
            for index, line in enumerate(lines):
                page.insert_text((72, 120 + 30 * index), line, fontsize=12)
        document.save(path)
    return path


def _user_text(request: RecordedRequest, *, provider: str) -> str:
    """Give the text a model request sent about the page to extract.

    Parameters
    ----------
    request
        The recorded request.
    provider
        ``anthropic`` or ``openai``.

    Returns
    -------
    str
        The text part of the request's first user message that starts with the
        page's ``Page index`` line.
    """

    return next(
        part
        for part in _parts(request, provider=provider)
        if isinstance(part, str) and part.startswith("Page index ")
    )


def _verifier_sections(mock: MockProviders) -> tuple[list[str], list[str]]:
    """Give the checks and hint differences of the first page verifier request.

    Parameters
    ----------
    mock
        The Anthropic stand-in server.

    Returns
    -------
    tuple[list[str], list[str]]
        The lines under the checks heading and under the hint differences heading.
    """

    request = next(r for r in mock.requests if r.agent == "verifier")
    checks, hints = (
        _user_text(request, provider="anthropic")
        .split(_VERIFIER_CHECKS)[1]
        .split(f"\n\n{_VERIFIER_HINTS}")
    )
    return checks.splitlines(), hints.split(f"\n\n{_IMAGES_LINE}")[0].splitlines()


def test_a_failed_page_stops_the_run_and_the_next_run_extracts_only_what_is_missing(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A page whose request fails stops the run; written page files stay valid.

    With one page at a time, the first page is written, the second fails with the
    provider's error, and the third never starts. The run is recorded as failed
    and its report is written. The next run reuses the survey and the first page,
    asks only for the other two, and pauses after the new page files.
    """

    pdf = _blank_pdf(pages=3)
    figure = _figure_page(answer_item)
    page_answers = {index: {"extractor": figure} for index in range(3)}
    survey = _survey_answer(profile_labels, artifacts=[])
    mock_providers(
        answers=[survey],
        page_answers={0: page_answers[0], 2: page_answers[2]},
    )
    advanced = {"extraction": {"concurrent_pages": 1}}

    with pytest.raises(
        ProviderError, match=r"HTTP 400 .* page 2 \(index 1\), extractor"
    ):
        pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)

    failed = pydelity.load("out")
    assert failed.record is not None
    assert failed.record.status == "failed"
    assert failed.record.error is not None
    assert "page 2 (index 1)" in failed.record.error
    assert [step.status for step in failed.record.steps] == ["completed", "failed"]
    assert [page.page_index for page in failed.pages] == [0]
    assert Path("out/report.html").is_file()

    retry = mock_providers(answers=[survey], page_answers=page_answers)
    result = pydelity.run(pdf, advanced=advanced, output_dir="out")

    assert result.record is not None
    assert result.record.status == "paused"
    assert [step.status for step in result.record.steps] == [
        "reused",
        "completed",
        "skipped",
        "skipped",
        "skipped",
        "skipped",
    ]
    assert sorted(_page_requests(retry)) == [(1, "extractor"), (2, "extractor")]
    assert [page.page_index for page in result.pages] == [0, 1, 2]


def test_a_form_field_with_no_width_or_height_is_left_out_of_the_page_context(
    mock_providers: Callable[..., MockProviders],
    no_page_text: PageText,
    profile_labels: list[dict[str, object]],
) -> None:
    """A form field that cannot be seen is left out of the request and of the hint.

    The survey's facts give the first page a visible field, a field with no width
    and a field with no height. The page's context, and so the request's list of
    fields, holds only the visible one. The ``form_fields`` hint on an answer with
    no field items names the visible field alone.
    """

    pdf = _text_pdf()
    mock_providers(answers=[_survey_answer(profile_labels)])
    survey = pydelity.survey(pdf, output_dir="out")
    visible = FormField.model_validate(
        {
            "bbox": (100.0, 100.0, 300.0, 120.0),
            "checked": None,
            "name": "city",
            "options": [],
            "page_index": 0,
            "type": "text",
            "value": "Springfield",
        }
    )
    narrow = visible.model_copy(update={"bbox": (400.0, 100.0, 400.0, 120.0)})
    flat = visible.model_copy(update={"bbox": (100.0, 200.0, 300.0, 200.0)})
    facts = survey.facts.model_copy(
        update={
            "form_fields": [
                visible,
                narrow.model_copy(update={"name": "narrow"}),
                flat.model_copy(update={"name": "flat"}),
            ]
        }
    )

    context = make_page_context(
        config=resolve_config(pdf=pdf, settings={"output_dir": "out"}),
        page_index=0,
        survey=survey.model_copy(update={"facts": facts}),
    )

    assert context.form_fields == [visible]
    fields = extract_page(context, guide=[]).user_message.split("\n\n")[2]
    assert [line.split(",")[0] for line in fields.splitlines()[1:]] == ['- "city"']
    differences = check_form_fields(
        PageAnswer(column_order=None, containers=[], items=[]), context, no_page_text
    )
    assert [difference.message for difference in differences] == [
        "form_fields: the form field 'city' is on the page 1 time(s), but 0 field "
        "item(s) name it in fillable_name"
    ]


def test_a_model_that_never_answers_in_the_format_fails_its_page(
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """An extraction model that never gives an answer raises `ExtractionError`.

    The error names the page and the model's role, after every check retry.
    """

    pdf = _blank_pdf(pages=1)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": "I cannot read this page."}},
    )

    with pytest.raises(ExtractionError) as raised:
        pydelity.extract(pdf, output_dir="out")

    assert str(raised.value).startswith(
        "Page 1 (index 0), extractor: the model gave no usable answer"
    )
    assert _page_requests(mock)[1:] == [(0, "extractor")] * 3
    assert not Path("out/pages/0000.json").exists()


@pytest.mark.parametrize("neighbor_pages", [0, 2])
def test_a_one_page_pdf_s_prompts_name_only_its_own_image_at_any_count(
    neighbor_pages: int, page_context: Callable[..., PageContext]
) -> None:
    """On a one-page PDF, both page prompts name the page's own image and no other.

    The instructions still describe the neighboring pages a request would show,
    since they are the same for every page of a run: none at 0, two on each side
    at 2.
    """

    context = page_context(neighbor_pages=neighbor_pages)
    empty = PageAnswer(column_order=None, containers=[], items=[])

    extractor = extract_page(context, guide=[])
    verifier = verify_page(context, answer=empty, differences={}, failures={}, guide=[])

    for prompts in (extractor, verifier):
        assert prompts.user_message.endswith(f"\n\n{_IMAGES_LINE}")
        assert "for context only" not in prompts.user_message
        assert ("Neighboring pages." in prompts.system_message) is bool(neighbor_pages)
    if neighbor_pages:
        assert _NEIGHBORING_PAGES_TWO in extractor.system_message


def test_a_one_page_pdf_s_requests_carry_only_its_page(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A one-page PDF's extractor and verifier requests send no neighboring page.

    Each request sends the text about the page and its image, and the text ends by
    naming that image as the page to extract, with nothing about other pages. The
    verifier's request then adds the legend of the proposed figure and one marked
    copy of the page.
    """

    pdf = _blank_pdf(pages=1)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": _figure_page(answer_item), "verifier": _PASSED}},
    )

    (page,) = pydelity.extract(
        pdf, advanced={"extraction": {"verify": True}}, output_dir="out"
    )

    requests = [r for r in mock.requests if r.agent in ("extractor", "verifier")]
    assert [request.agent for request in requests] == ["extractor", "verifier"]
    (image,) = _page_images(pdf, rotations=[0])
    for request in requests:
        text, sent_image = _evidence_parts(
            request,
            image=image,
            legend=f'{_LEGEND}I1 item 1 ref="f1" on sheet 1',
            provider="anthropic",
        )
        assert sent_image == image
        assert isinstance(text, str)
        assert text.startswith("Page index 0 (page 1 of 1)\n")
        assert text.endswith(f"\n\n{_IMAGES_LINE}")
        assert "for context only" not in text
    assert page.issues == []


def test_a_missing_crop_is_cut_again_from_the_pdf_without_a_request(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A figure image that is gone is cut again, and the page's answer is reused.

    The new crop has the same bytes as the first. Files that only look like
    leftovers of an interrupted write are left alone.
    """

    pdf = _blank_pdf(pages=1)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": _figure_page(answer_item)}},
    )
    first = pydelity.extract(pdf, output_dir="out")
    crop = Path("out/figures/p0000-001.png")
    image = crop.read_bytes()
    crop.unlink()
    sent = len(mock.requests)
    leftovers = [
        Path("out/pages/0000.json.tmp-0123456789abcdef"),
        Path("out/figures/p0000-001.png.tmp-0123456789abcdef"),
    ]
    for leftover in leftovers:
        leftover.write_bytes(b"partial")

    second = pydelity.extract(pdf, output_dir="out")

    assert len(mock.requests) == sent
    assert image.startswith(b"\x89PNG")
    assert crop.read_bytes() == image
    assert [page.items for page in second] == [page.items for page in first]
    assert all(leftover.read_bytes() == b"partial" for leftover in leftovers)


def test_a_page_file_whose_figure_has_no_cell_is_extracted_again(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A figure without the table cell it is shown in makes the page file damaged.

    The warning names the missing field, only that page is extracted again, and its
    new page file holds the field. The page file of a page with no figure is reused.
    """

    pdf = _blank_pdf(pages=2)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={
            0: {"extractor": _figure_page(answer_item)},
            1: {"extractor": _answer(answer_item())},
        },
    )
    pydelity.extract(pdf, output_dir="out")
    first_page = Path("out/pages/0000.json")
    second_page = Path("out/pages/0001.json")
    stored = json.loads(first_page.read_text(encoding="utf-8"))
    del stored["items"][0]["figure"]["cell"]
    first_page.write_text(json.dumps(stored), encoding="utf-8")
    second_before = second_page.read_bytes()
    before = len(_page_requests(mock))

    with pytest.warns(PydelityWarning, match=r"cell: Field required"):
        pydelity.extract(pdf, output_dir="out")

    assert _page_requests(mock)[before:] == [(0, "extractor")]
    again = json.loads(first_page.read_text(encoding="utf-8"))
    assert "cell" in again["items"][0]["figure"]
    assert again["items"][0]["figure"]["cell"] is None
    assert second_page.read_bytes() == second_before


def test_a_page_file_whose_figure_has_no_description_language_is_extracted_again(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A figure without its description's language makes the page file damaged.

    The warning names the missing field, only that page is extracted again, and its
    new page file holds the language. The page file of a page with no figure is
    reused.
    """

    pdf = _blank_pdf(pages=2)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={
            0: {"extractor": _figure_page(answer_item)},
            1: {"extractor": _answer(answer_item())},
        },
    )
    pydelity.extract(pdf, output_dir="out")
    first_page = Path("out/pages/0000.json")
    second_page = Path("out/pages/0001.json")
    stored = json.loads(first_page.read_text(encoding="utf-8"))
    del stored["items"][0]["figure"]["description_language"]
    first_page.write_text(json.dumps(stored), encoding="utf-8")
    second_before = second_page.read_bytes()
    before = len(_page_requests(mock))

    with pytest.warns(PydelityWarning, match=r"description_language: Field required"):
        pydelity.extract(pdf, output_dir="out")

    assert _page_requests(mock)[before:] == [(0, "extractor")]
    again = json.loads(first_page.read_text(encoding="utf-8"))
    assert again["items"][0]["figure"]["description_language"] == "en"
    assert second_page.read_bytes() == second_before


def test_a_page_no_verifier_reviewed_keeps_its_extraction_and_lists_each_difference(
    answer_item: Callable[..., AnswerItem],
    log_messages: list[tuple[str, str]],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """With the verifier off, a page keeps its extraction and lists each difference.

    The extraction leaves out the page's last line and adds a line the page does not
    have, so it differs from both text hints but passes every check. It is kept at
    once, with no retry and no verifier request. Both differences are in the page
    file's hints and are review issues, the page file holds no verification, the
    ledger has one extractor line, and the page's log line says no verifier ran.
    """

    lines = _TEXT_LINES[0]
    added = "Bring a packed lunch."
    pdf = _text_pdf()
    mock = mock_providers(
        answers=[_survey_answer(profile_labels)],
        page_answers={
            0: {"extractor": _text_answer(answer_item, lines=[*lines[:2], added])}
        },
    )

    (page,) = pydelity.extract(pdf, output_dir="out", pages="1")

    assert _page_requests(mock)[1:] == [(0, "extractor")]
    assert [item.text for item in page.items] == [_HEADER, *lines[:2], added]
    assert all(check.passed and check.attempts == 1 for check in page.checks)
    assert [(hint.name, len(hint.differences)) for hint in page.hints] == [
        ("reading_order", 0),
        ("artifacts", 0),
        ("form_fields", 0),
        ("text_dropped", 1),
        ("text_added", 1),
        ("text_outside_box", 0),
        ("images_dropped", 0),
    ]
    assert [(issue.check, issue.message) for issue in page.issues] == [
        (hint.name, difference.message)
        for hint in page.hints
        for difference in hint.differences
    ]
    issues = {issue.check: issue.message for issue in page.issues}
    assert added in issues["text_added"]
    assert lines[2] in issues["text_dropped"]
    assert page.verification is None
    stored = json.loads(Path("out/pages/0000.json").read_text(encoding="utf-8"))
    assert stored["verification"] is None
    ledger = pydelity.load("out").ledger
    assert [line.agent for line in ledger if line.step == "extraction"] == ["extractor"]
    (logged,) = [
        text
        for _, text in log_messages
        if "review issues" in text and "index 0" in text
    ]
    assert ", 2 review issues, no verifier; " in logged


def test_a_page_s_rules_name_the_spelling_guide_only_when_it_sends_guide_lines(
    page_context: Callable[..., PageContext],
) -> None:
    """Both page prompts have the guide's rules only when the page sends guide lines.

    The setting is on and the text layer is good. A page whose stored line keeps its
    letters sends that line as its guide, and both prompts' rules hold the guide's
    paragraph, which says that a symbol the stored text lacks is still written. The
    rule to write every symbol the image shows is stated once, in the Text rule. A
    page whose only stored line holds characters the guide leaves out sends no line,
    and both prompts get the rules of a run with the setting off, which never name
    the guide.
    """

    empty = PageAnswer(column_order=None, containers=[], items=[])

    def instructions(context: PageContext, *, guide: list[str]) -> list[str]:
        """Give the extractor's and the verifier's instructions for one page."""

        return [
            extract_page(context, guide=guide).system_message,
            verify_page(
                context, answer=empty, differences={}, failures={}, guide=guide
            ).system_message,
        ]

    def one_line(text: str) -> PageText:
        """Give a text layer that stores one line."""

        line = StoredLine(box=(100, 100, 400, 130), text=text)
        return PageText(
            fills=(),
            furniture={},
            images=(),
            lines=(line,),
            measured=False,
            styled_lines=(),
        )

    context = page_context()
    readable = guide_lines(one_line("Total due"), context=context)
    unreadable = guide_lines(one_line("�\u0007  "), context=context)
    guide_off = instructions(page_context(spelling_guide=False), guide=[])

    assert (readable, unreadable) == (["Total due"], [])
    for system in instructions(context, guide=readable):
        (text_rule,) = [p for p in system.split("\n\n") if p.startswith("Text. ")]
        assert system.count(_GUIDE_RULES) == 1
        assert system.count(_LACKING_SYMBOL_RULE) == 1
        assert system.count("Write every symbol the image shows") == 1
        assert _SYMBOL_RULE in text_rule
    assert instructions(context, guide=unreadable) == guide_off
    assert all("spelling guide" not in system.casefold() for system in guide_off)


def test_a_page_with_no_guide_lines_gets_the_rule_to_write_every_drawn_symbol(
    page_context: Callable[..., PageContext],
) -> None:
    """A scanned page's prompts say to write each symbol drawn as a graphic.

    The spelling guide is on and the page has no text layer, as on a scan, so its
    requests send no guide lines. The Text rule of the extractor's and the verifier's
    instructions says once to write every symbol the image shows, naming a pointer
    among the drawn symbols, and the rule to ignore drawn lines stays.
    """

    context = page_context(text_quality="none")
    empty = PageAnswer(column_order=None, containers=[], items=[])
    extractor = extract_page(context, guide=[]).system_message
    verifier = verify_page(
        context, answer=empty, differences={}, failures={}, guide=[]
    ).system_message

    for system in (extractor, verifier):
        (text_rule,) = [p for p in system.split("\n\n") if p.startswith("Text. ")]
        assert _SYMBOL_RULE in text_rule
        assert system.count("Write every symbol the image shows") == 1
        assert "Ignore drawn lines and rules" in system
        assert _GUIDE_RULES not in system


def test_a_page_with_no_text_layer_gets_the_rules_used_with_the_spelling_guide_off(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A page whose text layer is rated none gets the guide-off rules.

    The spelling guide is on, as by default, and the blank page stores no text, so
    its requests send no guide lines. On OpenAI, the extraction model's and the
    verifier's instructions are those of a run with the setting off, and neither
    names the spelling guide.
    """

    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": _figure_page(answer_item), "verifier": _PASSED}},
    )

    (page,) = pydelity.extract(
        _blank_pdf(pages=1),
        advanced={"extraction": {"verify": True}},
        model="openai:gpt-6.2-astra",
        output_dir="out",
    )

    context = page.inputs.context
    assert (context.spelling_guide, context.text_quality) == (True, "none")
    guide_off = context.model_copy(update={"spelling_guide": False})
    empty = PageAnswer(column_order=None, containers=[], items=[])
    expected = {
        "extractor": extract_page(guide_off, guide=[]).system_message,
        "verifier": verify_page(
            guide_off, answer=empty, differences={}, failures={}, guide=[]
        ).system_message,
    }
    requests = [r for r in mock.requests if r.agent in expected]
    assert [request.agent for request in requests] == ["extractor", "verifier"]
    for request in requests:
        instructions = _instructions(request, provider="openai")
        assert instructions == expected[str(request.agent)]
        assert "spelling guide" not in instructions.casefold()


@pytest.mark.parametrize("verify", [False, True], ids=["no_verifier", "passed"])
def test_a_picture_left_out_of_a_table_is_listed_or_shown_to_the_verifier(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
    verify: bool,
) -> None:
    """A table whose picture no figure item covers differs from the images hint.

    The answer gives the table and leaves out the picture in its second row. The
    difference never sends the answer back. With the verifier off, the page lists it
    as a review issue naming the table's ID. With the verifier on, its request shows
    the difference under the hints heading, and a passing verdict lists nothing.
    """

    pdf = _table_picture_pdf()
    table = answer_item(
        box=[100, 300, 900, 500],
        kind="table",
        ref="t1",
        table={
            "header_rows": 1,
            "readings": [],
            "rows": [
                [
                    {
                        "col_span": 1,
                        "fill": None,
                        "row_span": 1,
                        "styles": None,
                        "text": "Animal",
                    },
                    {
                        "col_span": 1,
                        "fill": None,
                        "row_span": 1,
                        "styles": None,
                        "text": "Picture",
                    },
                ],
                [
                    {
                        "col_span": 1,
                        "fill": None,
                        "row_span": 1,
                        "styles": None,
                        "text": "Cat",
                    },
                    {
                        "col_span": 1,
                        "fill": None,
                        "row_span": 1,
                        "styles": None,
                        "text": None,
                    },
                ],
            ],
        },
        text=None,
    )
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": _answer(table), "verifier": _PASSED}},
    )
    difference = (
        "images_dropped: table 't1' holds an image at [500, 379, 654, 455] on the "
        "grid that no figure item covers"
    )

    (page,) = pydelity.extract(
        pdf, advanced={"extraction": {"verify": verify}}, output_dir="out"
    )

    assert _page_requests(mock)[1:] == [(0, "extractor")] + (
        [(0, "verifier")] if verify else []
    )
    assert all(check.passed and check.attempts == 1 for check in page.checks)
    hints = {hint.name: hint.differences for hint in page.hints if hint.differences}
    assert list(hints) == ["images_dropped"]
    assert hints["images_dropped"][0].details["box"] == [500, 379, 654, 455]
    if verify:
        assert _verifier_sections(mock) == (["none"], [f"- {difference}"])
        assert page.issues == []
    else:
        assert [
            (issue.check, issue.item_id, issue.page_index, issue.step, issue.message)
            for issue in page.issues
        ] == [("images_dropped", "p0000-001", 0, "extraction", difference)]


def test_a_styled_answer_s_pieces_become_runs_and_its_fills_are_kept(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
) -> None:
    """With ``styles`` on, every printed text's pieces become runs in the page file.

    The page has no text layer, so its styles and fills come from the answer alone.
    Item text, list entries, a table cell, a field's prompt, value and options, and
    the text in a figure each get runs with offsets into their text, a pink cell
    keeps its fill and the bold line in it, and a box keeps its fill. Colors are
    stored in lowercase, and a white cell and a white box are stored with no fill.
    Every text keeps its characters, a literal asterisk included, and the page file
    records the setting.
    """

    cell_text = "Classify as SEVERE\nGive first dose"
    items = [
        answer_item(
            box=[100, 50, 900, 100],
            ref="t1",
            styles=[
                style_piece("* Refer "),
                style_piece("URGENTLY", bold=True, color="#C00000"),
                style_piece(" to hospital"),
            ],
            text="* Refer URGENTLY to hospital",
        ),
        answer_item(
            box=[100, 120, 900, 200],
            entries=[
                {
                    "level": 0,
                    "marker": "-",
                    "styles": [
                        style_piece("Do not "),
                        style_piece("delay", italic=True),
                    ],
                    "text": "Do not delay",
                }
            ],
            kind="list",
            ref="l1",
            text=None,
        ),
        answer_item(
            box=[100, 250, 900, 400],
            kind="table",
            ref="tb",
            table={
                "header_rows": 0,
                "readings": [],
                "rows": [
                    [
                        {
                            "col_span": 1,
                            "fill": "#F4B6C2",
                            "row_span": 1,
                            "styles": [
                                style_piece("Classify as SEVERE\n"),
                                style_piece("Give first dose", bold=True),
                            ],
                            "text": cell_text,
                        },
                        {
                            "col_span": 1,
                            "fill": "#FFFFFF",
                            "row_span": 1,
                            "styles": None,
                            "text": "Give ORS",
                        },
                    ]
                ],
            },
            text=None,
        ),
        answer_item(
            box=[100, 450, 900, 520],
            field={
                "checked": None,
                "field_type": "choice",
                "fillable_name": None,
                "option_styles": [[style_piece("Yes", strikethrough=True)], None],
                "options": ["Yes", "No"],
                "prompt": "Referred?",
                "prompt_styles": [style_piece("Referred?", bold=True)],
                "value": "No",
                "value_styles": [style_piece("No", underline=True)],
            },
            kind="field",
            label="Form item",
            ref="f1",
            text=None,
        ),
        answer_item(
            box=[150, 560, 850, 900],
            container="c1",
            figure={
                "cell": None,
                "description": "A stop sign.",
                "description_language": "en",
                "styles": [style_piece("STOP", color="#FF0000")],
                "text": "STOP",
            },
            kind="figure",
            label="Figure",
            ref="fig",
            text=None,
        ),
    ]
    container: dict[str, object] = {
        "box": [120, 540, 880, 920],
        "container": None,
        "fill": "#FFFF00",
        "label": "Body",
        "ref": "c1",
    }
    white: dict[str, object] = {
        "box": [120, 930, 880, 980],
        "container": None,
        "fill": "#ffffff",
        "label": "Body",
        "ref": "c2",
    }
    pdf = _blank_pdf(pages=1)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": _answer(*items, containers=[container, white])}},
    )

    (page,) = pydelity.extract(pdf, output_dir="out", styles=True)

    (request,) = [r for r in mock.requests if r.agent == "extractor"]
    assert "prompt_styles" in json.dumps(request.body)
    text, listed, grid, field, figure = page.items
    runs = [
        (run.start, run.end, run.bold, run.italic, run.underline, run.color)
        for run in text.styles
    ]
    assert text.text == "* Refer URGENTLY to hospital"
    assert runs == [(8, 16, True, False, False, "#c00000")]
    assert listed.entries is not None
    (entry,) = listed.entries
    assert [(run.start, run.end, run.italic) for run in entry.styles] == [(7, 12, True)]
    assert grid.table is not None
    cell, plain = grid.table.rows[0]
    assert (cell.text, cell.fill) == (cell_text, "#f4b6c2")
    assert (plain.text, plain.fill) == ("Give ORS", None)
    assert [(run.start, run.end, run.bold) for run in cell.styles] == [(19, 34, True)]
    assert field.field is not None
    assert [(run.start, run.end, run.bold) for run in field.field.prompt_styles] == [
        (0, 9, True)
    ]
    assert [(run.end, run.underline) for run in field.field.value_styles] == [(2, True)]
    assert [
        [(run.end, run.strikethrough) for run in runs]
        for runs in field.field.option_styles
    ] == [[(3, True)], []]
    assert figure.figure is not None
    assert [(run.end, run.color) for run in figure.figure.styles] == [(4, "#ff0000")]
    assert [box.fill for box in page.containers] == ["#ffff00", None]
    assert page.inputs.context.styles
    assert page.text_comparison == "no_text_layer"
    assert {
        hint.name: hint.differences
        for hint in page.hints
        if hint.name in {"fills_differ", "styles_differ"}
    } == {"fills_differ": [], "styles_differ": []}
    assert all(check.passed for check in page.checks)


def test_a_turned_page_s_marked_copy_outlines_its_box_where_the_upright_image_shows_it(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A page the survey turns gets marked copies of its upright image.

    The survey turns the one page by 90 degrees, so its upright image is wider than
    tall. The verifier gets that image unmarked, then one marked copy of the same
    size. The proposed box from 100 to 400 across and 200 to 500 down the 0-1000
    grid is outlined there on the upright image, with no second turn, so the copy
    changes along the box's left and top edges and not in its middle or the far
    corner.
    """

    pdf = _blank_pdf(pages=1)
    mock = mock_providers(
        answers=[
            _survey_answer(
                profile_labels,
                rotation=[{"degrees": 90, "first_page_index": 0, "last_page_index": 0}],
            )
        ],
        page_answers={
            0: {
                "extractor": _answer(answer_item(box=[100, 200, 400, 500])),
                "verifier": _PASSED,
            }
        },
    )

    pydelity.extract(pdf, advanced={"extraction": {"verify": True}}, output_dir="out")

    (verifier,) = [request for request in mock.requests if request.agent == "verifier"]
    (image,) = _page_images(pdf, rotations=[90])
    parts = _parts(verifier, provider="anthropic")
    assert parts[1] == image
    assert parts[-2] == "Marked copy of the target, sheet 1 of 1."
    clean = pymupdf.Pixmap(image)
    marked = pymupdf.Pixmap(parts[-1])
    assert (marked.width, marked.height) == (clean.width, clean.height)
    assert clean.width > clean.height

    def changed(x: float, y: float) -> bool:
        """Tell whether the copy differs from the image at a fraction of its size."""

        before = clean.pixel(int(x * clean.width), int(y * clean.height))
        after = marked.pixel(int(x * clean.width), int(y * clean.height))
        return any(abs(a - b) > 40 for a, b in zip(before, after, strict=True))

    assert all(changed(0.1, y / 100) for y in range(25, 46, 5))
    assert all(changed(x / 100, 0.2) for x in range(15, 36, 5))
    assert not changed(0.25, 0.35)
    assert not changed(0.95, 0.95)


def test_a_verifier_correction_repeating_a_non_strict_failure_is_not_used_or_resent(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A correction that repeats only a failure a page could cause stops the retries.

    With the verifier on and two retries, the verifier's correction gives two lines
    the same box on every answer, which fails ``boxes`` and is not strict. The first
    correction goes back with that failure. The second gives it again, so it is not
    sent back again, with a retry left. A correction that fails a check is not
    applied, so the extraction is kept and the correction's failure is recorded.
    """

    extraction = _text_answer(answer_item, lines=_TEXT_LINES[0])
    corrected = _text_answer(answer_item, lines=_TEXT_LINES[0])
    items = corrected["items"]
    assert isinstance(items, list)
    items[2]["box"] = items[1]["box"]
    verdict = {
        "corrected": corrected,
        "passed": False,
        "problems": [
            {
                "category": "other",
                "description": "The boxes look off.",
                "item_ref": None,
            }
        ],
    }
    mock = mock_providers(
        answers=[_survey_answer(profile_labels)],
        page_answers={0: {"extractor": extraction, "verifier": verdict}},
    )

    (page,) = pydelity.extract(
        _text_pdf(),
        advanced={"extraction": {"verify": True}},
        output_dir="out",
        pages="1",
    )

    agents = [agent for _, agent in _page_requests(mock)[1:]]
    assert agents == ["extractor", "verifier", "verifier"]
    verification = page.verification
    assert verification is not None
    assert verification.correction_applied is False
    assert [
        (result.name, result.attempts) for result in verification.correction_failures
    ] == [("boxes", 2)]
    assert len({tuple(item.bbox) for item in page.items}) == len(page.items)
    assert all(check.passed for check in page.checks)
    verifier = [request for request in mock.requests if request.agent == "verifier"]
    (retry,) = _retry_messages(verifier[-1])
    assert "items 't0', 't1' have the same box" in retry


def test_an_answer_becomes_a_page_file_with_ids_points_and_links(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """Items get IDs by reading order, boxes in points, and the IDs they refer to.

    List entries get their list's ID and their position; a caption names its
    figure's ID, an item in a box names the container's ID, and a language tag is
    stored in standard form. Code keeps its whitespace and line breaks, a formula
    its LaTeX, and a field on a printed form its value.
    """

    items = [
        answer_item(
            box=[100, 50, 900, 100],
            label="Heading",
            language="en-us",
            ref="h1",
            role="heading",
        ),
        answer_item(
            box=[100, 120, 900, 200],
            entries=[
                {"level": 0, "marker": "1.", "styles": None, "text": "First point"},
                {"level": 1, "marker": "a)", "styles": None, "text": "Second point"},
            ],
            kind="list",
            ref="l1",
            text=None,
        ),
        answer_item(
            box=[150, 250, 850, 600],
            container="c1",
            figure={
                "cell": None,
                "description": "A bar chart.",
                "description_language": "en",
                "styles": None,
                "text": None,
            },
            kind="figure",
            label="Figure",
            language=None,
            ref="f1",
            text=None,
        ),
        answer_item(
            box=[150, 610, 850, 650],
            caption_of=["f1"],
            container="c1",
            label="Caption",
            ref="cap",
            role="caption",
            text="Sales by year.",
        ),
        answer_item(
            box=[100, 700, 900, 900],
            kind="table",
            ref="tb",
            table={
                "header_rows": 1,
                "readings": [],
                "rows": [
                    [
                        {
                            "col_span": 1,
                            "fill": None,
                            "row_span": 2,
                            "styles": None,
                            "text": "Year",
                        },
                        {
                            "col_span": 1,
                            "fill": None,
                            "row_span": 1,
                            "styles": None,
                            "text": "Sales",
                        },
                    ],
                    [
                        {
                            "col_span": 1,
                            "fill": None,
                            "row_span": 1,
                            "styles": None,
                            "text": "10",
                        }
                    ],
                ],
            },
            text=None,
        ),
        answer_item(box=[100, 910, 500, 940], kind="code", ref="code", text=_CODE),
        answer_item(
            box=[520, 910, 700, 940],
            kind="formula",
            latex=r"a^2 + b^2 = c^2",
            ref="eq",
            text="a2 + b2 = c2",
        ),
        answer_item(
            box=[720, 910, 900, 990],
            field={
                "checked": None,
                "field_type": "text",
                "fillable_name": None,
                "option_styles": [],
                "options": [],
                "prompt": "Name",
                "prompt_styles": None,
                "value": "Ana Ruiz",
                "value_styles": None,
            },
            kind="field",
            label="Form item",
            ref="name",
            text=None,
        ),
    ]
    container: dict[str, object] = {
        "box": [120, 230, 880, 670],
        "container": None,
        "fill": None,
        "label": "Body",
        "ref": "c1",
    }
    pdf = _blank_pdf(pages=1)
    mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": _answer(*items, containers=[container])}},
    )

    (page,) = pydelity.extract(pdf, output_dir="out")

    assert [item.id for item in page.items] == [f"p0000-00{n}" for n in range(1, 9)]
    heading, listed, figure, caption, table, code, formula, field = page.items
    assert heading.bbox == [61.2, 39.6, 550.8, 79.2]
    assert heading.language == "en-US"
    assert listed.entries is not None
    assert [(entry.id, entry.text) for entry in listed.entries] == [
        ("p0000-002.1", "First point"),
        ("p0000-002.2", "Second point"),
    ]
    assert [(c.id, c.bbox) for c in page.containers] == [
        ("p0000-c01", [73.44, 182.16, 538.56, 530.64])
    ]
    assert (figure.container, caption.container) == ("p0000-c01", "p0000-c01")
    assert caption.caption_of == [figure.id]
    assert table.table is not None
    assert table.table.rows[0][0].row_span == 2
    assert code.text == _CODE
    assert (formula.latex, formula.text) == (r"a^2 + b^2 = c^2", "a2 + b2 = c2")
    assert field.field is not None
    assert (field.field.value, field.field.fillable_name) == ("Ana Ruiz", None)
    assert page.text_comparison == "no_text_layer"
    assert page.issues == []
    assert all(check.passed for check in page.checks)


@pytest.mark.parametrize("verify", [False, True], ids=["no_verifier", "passed"])
def test_an_answer_failing_a_check_is_sent_back_then_kept_with_its_failure_listed(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
    verify: bool,
) -> None:
    """Only a check failure sends an answer back, and the last answer is kept.

    The extraction gives an item a label not in the profile and leaves out the
    page's last line, on every attempt. The label failure is strict, so each retry
    message names it among the problems to fix and nothing of the hint difference or
    the page's stored text. After the check retries the extraction is kept and the
    run completes. The label failure is a review issue with or without the verifier,
    marked as left when retries ran out. The left-out line is one only when no
    verifier passed the page, and the page file's hints keep it either way.
    """

    lines = _TEXT_LINES[0]
    extraction = _text_answer(answer_item, lines=lines[:2])
    items = extraction["items"]
    assert isinstance(items, list)
    items[2]["label"] = "Sidebar"
    pdf = _text_pdf()
    mock = mock_providers(
        answers=[_survey_answer(profile_labels)],
        page_answers={0: {"extractor": extraction, "verifier": _PASSED}},
    )

    result = pydelity.run(
        pdf,
        advanced={"extraction": {"verify": verify}},
        output_dir="out",
        pages="1",
        pause=False,
    )

    agents = [agent for _, agent in _page_requests(mock)[1:]]
    assert agents == ["extractor"] * 3 + ["verifier"] * verify
    extractor_requests = [r for r in mock.requests if r.agent == "extractor"]
    retries = _retry_messages(extractor_requests[-1])
    assert len(retries) == 2
    assert all(
        "labels: item 't1' has the label 'Sidebar'" in message
        and r"even where your answer matches the page:\n- labels: item 't1'" in message
        and "text_dropped" not in message
        and all(line not in message for line in [_HEADER, *lines])
        for message in retries
    )
    assert result.record is not None
    assert result.record.status == "completed"
    (page,) = result.pages
    # The returned verdict may be the text-only answer class, so the page is compared
    # with the stored one by what each holds.
    assert page.model_dump(mode="json") == PageFile.model_validate_json(
        Path("out/pages/0000.json").read_text(encoding="utf-8")
    ).model_dump(mode="json")
    assert [item.text for item in page.items] == [_HEADER, *lines[:2]]
    assert [
        (check.name, check.passed, check.attempts)
        for check in page.checks
        if not check.passed
    ] == [("labels", False, 3)]
    assert [hint.name for hint in page.hints if hint.differences] == ["text_dropped"]
    listed = [issue.check for issue in page.issues]
    assert listed == (["labels"] if verify else ["labels", "text_dropped"])
    assert (page.issues[0].item_id, page.issues[0].left_because) == (
        "p0000-003",
        "retries_ran_out",
    )
    assert result.record.review == page.issues
    if verify:
        checks, hints = _verifier_sections(mock)
        assert [line.split(":")[0] for line in checks] == ["- labels"]
        assert [line.split(":")[0] for line in hints] == ["- text_dropped"]


def test_an_answer_giving_a_non_strict_failure_again_is_kept_with_a_retry_left(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """An answer that repeats only a failure a page could cause is kept after one retry.

    The extraction gives two lines the same box on every attempt, which fails
    ``boxes``, and that failure is not strict. The first answer goes back with the
    failure among the problems to check against the page. The second answer gives it
    again, so it is kept with a retry left, and its review issue is marked as kept by
    the model.
    """

    extraction = _text_answer(answer_item, lines=_TEXT_LINES[0])
    items = extraction["items"]
    assert isinstance(items, list)
    items[2]["box"] = items[1]["box"]
    mock = mock_providers(
        answers=[_survey_answer(profile_labels)],
        page_answers={0: {"extractor": extraction}},
    )

    result = pydelity.run(_text_pdf(), output_dir="out", pages="1", pause=False)

    extractor_requests = [r for r in mock.requests if r.agent == "extractor"]
    assert len(extractor_requests) == 2
    (retry,) = _retry_messages(extractor_requests[-1])
    assert "Check each of these problems against the page." in retry
    assert "items 't0', 't1' have the same box" in retry
    assert "Fix each of these problems" not in retry
    (page,) = result.pages
    assert [
        (check.name, check.attempts) for check in page.checks if not check.passed
    ] == [("boxes", 2)]
    assert [
        (issue.check, issue.left_because)
        for issue in page.issues
        if issue.check == "boxes"
    ] == [("boxes", "model_kept")]


def test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """With recovery on, a covered page's two requests add the supplementary view.

    The first page draws a gray box over part of a placed scan, and the second
    covers nothing. With ``recover_obscured=True``, the verifier on and no
    neighboring pages, both of the first page's requests send the text about the
    page, ending by naming the displayed target, then its clean image, the
    supplementary view's label and the view itself, which has the clean image's
    size but is not the same image. Its
    page file records the view as present with the digest of the bytes sent. The
    second page's requests send its clean image alone, and its page file records
    the view as absent.
    """

    pdf = _covered_scan_pdf()
    answer = _answer(answer_item(box=[150, 350, 850, 650]))
    mock = mock_providers(
        answers=[_survey_answer(profile_labels)],
        page_answers={
            index: {"extractor": answer, "verifier": _PASSED} for index in (0, 1)
        },
    )

    pages = pydelity.extract(
        pdf,
        advanced={"extraction": {"neighbor_pages": 0, "verify": True}},
        output_dir="out",
        recover_obscured=True,
    )

    images = _page_images(pdf, rotations=[0, 0])
    by_page = {
        (request.page_index, request.agent): request
        for request in mock.requests
        if request.page_index is not None
    }
    sent = []
    for agent in ("extractor", "verifier"):
        text, image, label, view = _evidence_parts(
            by_page[0, agent], image=images[0], legend=_LEGEND, provider="anthropic"
        )
        assert isinstance(text, str)
        assert text.endswith(f"\n{VISIBLE_TARGET}")
        assert (image, label) == (images[0], SUPPLEMENT)
        assert isinstance(view, bytes)
        assert view != images[0]
        clean = pymupdf.Pixmap(images[0])
        shown = pymupdf.Pixmap(view)
        assert (shown.width, shown.height) == (clean.width, clean.height)
        sent.append(view)
        other_text, other_image = _evidence_parts(
            by_page[1, agent], image=images[1], legend=_LEGEND, provider="anthropic"
        )
        assert isinstance(other_text, str)
        assert VISIBLE_TARGET not in other_text
        assert other_image == images[1]
    assert sent[0] == sent[1]
    first, second = (page.inputs.supplement for page in pages)
    assert (first.status, first.sha256) == (
        "present",
        hashlib.sha256(sent[0]).hexdigest(),
    )
    assert (first.width_px, first.height_px) == (shown.width, shown.height)
    assert (second.status, second.sha256) == ("absent", None)


def test_an_inconsistent_survey_still_gives_every_page_a_context(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """Page extraction runs on a survey whose ranges and artifact lists disagree.

    Each page takes the first range inside the PDF that covers it, else the
    profile's default; a range past the PDF is ignored, and overlapping ranges
    give the earlier one. A repeated line listed as page furniture is furniture
    even when it is also listed twice, or as content, and an unknown line ID is
    ignored.
    """

    pdf = _text_pdf()
    survey = _survey_answer(
        profile_labels,
        artifacts=[
            {
                "description": "The running header.",
                "id": "A1",
                "position": "top",
                "repeated_line_ids": ["R1", "R1", "R9"],
            }
        ],
        non_artifact_lines=[{"reason": "It is a title.", "repeated_line_id": "R1"}],
        rotation=[
            {"degrees": 90, "first_page_index": 2, "last_page_index": 2},
            {"degrees": 180, "first_page_index": 2, "last_page_index": 2},
        ],
        writing_direction={
            "default": "ltr",
            "ranges": [
                {"direction": "rtl", "first_page_index": 0, "last_page_index": 1},
                {"direction": "ttb", "first_page_index": 1, "last_page_index": 5},
            ],
        },
    )
    mock_providers(
        answers=[survey],
        page_answers={
            index: {"extractor": _figure_page(answer_item)} for index in range(3)
        },
    )

    pages = pydelity.extract(
        pdf,
        advanced={
            "extraction": {"check_retries": 0},
            "survey": {"check_retries": 0},
        },
        output_dir="out",
    )

    assert [(page.writing_direction, page.rotation) for page in pages] == [
        ("rtl", 0),
        ("rtl", 0),
        ("ltr", 90),
    ]
    for page in pages:
        assert [(line.id, line.use) for line in page.inputs.context.repeated_lines] == [
            ("R1", "artifact")
        ]


def test_both_page_prompts_say_an_item_s_kind_follows_the_rules_not_a_label(
    page_context: Callable[..., PageContext],
) -> None:
    """Both page prompts say the rules, not a label's description, decide the kind.

    The sentence comes once in each prompt's instructions, after every rule and at
    the end of the labels heading, right before the first label line.
    """

    context = page_context()
    empty = PageAnswer(column_order=None, containers=[], items=[])

    extractor = extract_page(context, guide=[])
    verifier = verify_page(context, answer=empty, differences={}, failures={}, guide=[])

    for prompts in (extractor, verifier):
        system = prompts.system_message
        assert system.count(_KIND_RULE) == 1
        rules, labels = system.split(_KIND_RULE)
        assert "Labels. Give each item a label" in rules.rsplit("\n\n", 1)[1]
        for rule in ("Items. ", "Text. ", "Containers. ", "Languages. "):
            assert rule in rules
        assert labels.startswith('\n- "Body" (role body; kinds ')
        assert '\n- "' not in rules


def test_both_page_prompts_say_how_to_label_section_titles_and_cross_page_captions(
    page_context: Callable[..., PageContext],
) -> None:
    """Both page prompts tell a section title from a caption, and flag cross-page ones.

    The captions paragraph makes a line that titles a section of the document a
    heading, with no ``caption_of``, even when its section holds only the one table
    or figure it names. A line that only names a nearby item inside a section stays
    a caption. A caption whose table or figure is on the page before or after sets
    ``caption_of_page``, and the caption role says a caption can name such an item.
    The paragraph names no side or direction of the page. The verifier's review list
    names a section title given as a caption.
    """

    context = page_context()
    empty = PageAnswer(column_order=None, containers=[], items=[])

    extractor = extract_page(context, guide=[])
    verifier = verify_page(context, answer=empty, differences={}, failures={}, guide=[])

    for prompts in (extractor, verifier):
        system = prompts.system_message
        assert (
            "- caption: the caption of a specific item next to it, or of a table or "
            "figure on the page before or after\n"
        ) in system
        (captions,) = [
            part for part in system.split("\n\n") if part.startswith("Captions. ")
        ]
        assert (
            "A line that titles a section of the document, one that takes its place "
            "in the document's run of sections beside or under other headings, is a "
            "heading even when all its section holds is one table or figure and the "
            "line names it. Such a heading sets caption_of to null."
        ) in captions
        assert (
            "A line that only names a nearby item inside a section, such as a "
            "numbered table or figure title or a source line, is a caption."
        ) in captions
        assert (
            "When a caption names a table or figure on the page before or after this "
            "one"
        ) in captions
        assert (
            "set its caption_of_page to before or after, the page that item is on. "
            "Then list in caption_of only the items it also names on this page, or "
            "set it to null when it names none. Every other item sets "
            "caption_of_page to null."
        ) in captions
        words = set(re.findall(r"[a-z]+", captions.lower()))
        assert not words & {"above", "below", "bottom", "left", "right", "top"}
    assert "a section title given as a caption" not in extractor.system_message
    assert "a section title given as a caption" in verifier.system_message


@pytest.mark.parametrize("provider", ["anthropic", "openai"])
def test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
    provider: Literal["anthropic", "openai"],
) -> None:
    """Each page request sends its page between the neighboring pages' images.

    Only the middle page of three is selected, and the survey turns the last page
    by 90 degrees. With the verifier on, both of the page's requests send, in page
    order, a label and the image of the page before, the text about the page and its
    image, then a label and the image of the page after, each image upright as page
    extraction renders that page. Each label names its page and says it is for
    context only, and the text ends by naming the page's own image. No PDF and no
    neighboring page's stored text lines are sent. The page's own stored lines, which
    its readable text layer lets through, come after the hints as a spelling guide,
    one JSON string per line in stored order, and both models' rules end with the
    guide's paragraph. Each request is answered as the middle page's. Both requests
    give the writing direction as what the survey found, and the running header,
    with the survey's finding that it is page furniture, under a heading that calls
    it a hint the image overrides. Page extraction's
    instructions, with their rules on the neighboring pages and on a box that
    carries on, go to the extraction model and the verifier only, and the survey's
    to the survey only. Anthropic requests ask for the answer as JSON in the
    instructions; OpenAI requests ask for a JSON-schema answer and send each image
    at its original detail.
    """

    model = {"anthropic": "anthropic:claude-opus-5-5", "openai": "openai:gpt-6.2-astra"}
    pdf = _text_pdf()
    mock = mock_providers(
        answers=[
            _survey_answer(
                profile_labels,
                rotation=[{"degrees": 90, "first_page_index": 2, "last_page_index": 2}],
            )
        ],
        page_answers={
            1: {
                "extractor": _text_answer(answer_item, lines=_TEXT_LINES[1]),
                "verifier": _PASSED,
            }
        },
    )

    (page,) = pydelity.extract(
        pdf,
        advanced={
            "extraction": {"instructions": "Stamps are content.", "verify": True},
            "survey": {"instructions": "Margin notes are content."},
        },
        model=model[provider],
        output_dir="out",
        pages="2",
    )

    survey, extractor, verifier = [
        request for request in mock.requests if request.route == "model"
    ]
    assert (extractor.agent, verifier.agent) == ("extractor", "verifier")
    assert (extractor.page_index, verifier.page_index) == (1, 1)
    assert page.page_index == 1
    assert [item.text for item in page.items] == [_HEADER, *_TEXT_LINES[1]]
    assert page.text_comparison == "compared"
    assert all(check.passed for check in page.checks)
    images = _page_images(pdf, rotations=[0, 0, 90])
    for request in (extractor, verifier):
        sent = json.dumps(request.body, ensure_ascii=False)
        before, before_image, text, image, after, after_image = _evidence_parts(
            request,
            image=images[1],
            legend=f'{_LEGEND}I1 item 1 ref="',
            provider=provider,
        )
        assert (before_image, image, after_image) == tuple(images)
        assert before == (
            "The page before the page to extract: page 1 of 3, at page index 0. The "
            f"image shows the page as it is displayed. {_CONTEXT_ONLY}"
        )
        assert after == (
            "The page after the page to extract: page 3 of 3, at page index 2. The "
            f"image was turned 90 degrees clockwise to show the page upright. "
            f"{_CONTEXT_ONLY}"
        )
        assert isinstance(text, str)
        assert text.startswith("Page index 1 (page 2 of 3)\n")
        assert text.endswith(
            f"\n\n{_IMAGES_LINE}"
            + (_VERIFIER_NEIGHBORS if request is verifier else _ONE_EACH_SIDE)
        )
        assert re.findall(r"Page index \d+ \(", sent) == ["Page index 1 ("]
        assert "application/pdf" not in sent
        assert request.file_ids == []
        assert "The survey found the page written left to right." in text
        hints = text.split(
            "Hints from the PDF's stored text and the survey, which the image "
            "overrides."
        )[1]
        assert f'- R1: "{_HEADER}", page furniture' in hints
        instructions = _instructions(request, provider=provider)
        assert "Stamps are content." in instructions
        assert "Neighboring pages. The image of the page to extract comes between" in (
            instructions
        )
        assert "When a box or table carries on from or onto a neighboring page" in (
            instructions
        )
        assert instructions.count(_GUIDE_RULES) == 1
        assert f"\n\n{_MIDDLE_PAGE_GUIDE}\n\n" in hints
        assert "Margin notes are content." not in sent
        for line in [*_TEXT_LINES[0], *_TEXT_LINES[2]]:
            assert line not in sent
    assert (
        _user_text(verifier, provider=provider)
        .split("The extraction to review:")[0]
        .endswith(f"\n\n{_MIDDLE_PAGE_GUIDE}\n\n")
    )
    survey_instructions = _instructions(survey, provider=provider)
    assert "Margin notes are content." in survey_instructions
    assert "Stamps are content." not in json.dumps(survey.body)

    # With the styles setting off, page extraction answers with the text-only classes.
    for request, answer_name in (
        (survey, "SurveyAnswer"),
        (extractor, "TextOnlyPageAnswer"),
        (verifier, "TextOnlyVerifierVerdict"),
    ):
        if provider == "anthropic":
            output_config = request.body.get("output_config", {})
            assert isinstance(output_config, dict)
            assert "format" not in output_config
            assert "Always respond with a JSON object" in _instructions(
                request, provider=provider
            )
        else:
            text = request.body["text"]
            assert isinstance(text, dict)
            assert (text["format"]["type"], text["format"]["name"]) == (
                "json_schema",
                answer_name,
            )
    if provider == "openai":
        assert json.dumps(extractor.body).count('"detail": "original"') == 3


def test_each_page_request_with_the_spelling_guide_off_sends_no_stored_lines(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """With the spelling guide off, a readable page's requests carry none of its lines.

    The middle page of three has a good text layer, and the setting turns the guide
    off. Neither the extraction model's request nor the verifier's sends the page's
    stored lines, and neither prompt says anything of a spelling guide. The running
    header still comes as a repeated line, and the page file records the setting in
    the page's context.
    """

    mock = mock_providers(
        answers=[_survey_answer(profile_labels)],
        page_answers={
            1: {
                "extractor": _text_answer(answer_item, lines=_TEXT_LINES[1]),
                "verifier": _PASSED,
            }
        },
    )

    (page,) = pydelity.extract(
        _text_pdf(),
        advanced={"extraction": {"spelling_guide": False, "verify": True}},
        output_dir="out",
        pages="2",
    )

    requests = [r for r in mock.requests if r.agent in {"extractor", "verifier"}]
    assert [request.agent for request in requests] == ["extractor", "verifier"]
    assert page.inputs.context.spelling_guide is False
    for request in requests:
        text = _user_text(request, provider="anthropic")
        sent = text.split("The extraction to review:")[0]
        instructions = _instructions(request, provider="anthropic")
        assert "spelling guide" not in f"{instructions}\n{sent}".casefold()
        assert f'- R1: "{_HEADER}", page furniture' in sent
        assert all(line not in sent for line in _TEXT_LINES[1])


@pytest.mark.parametrize(
    ("neighbor_pages", "provider"), [(0, "openai"), (2, "anthropic")]
)
def test_each_request_shows_the_neighboring_pages_the_setting_asks_for(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    neighbor_pages: int,
    profile_labels: list[dict[str, object]],
    provider: Literal["anthropic", "openai"],
) -> None:
    """Each request shows up to ``neighbor_pages`` pages on each side of its page.

    All five pages of a PDF are extracted with the verifier on, and the survey
    turns the last page by 90 degrees. Each extractor and verifier request sends,
    in page order, a label and the image of each page before it that the setting
    and the PDF allow, the text about the page and its image, then the same for the
    pages after it. Each image is upright as page extraction renders that page, and
    each label names its page and whether it is next to the page or two away. The
    text ends by naming the images the request carries. At 2 the instructions say
    that up to two pages on each side are shown. At 0 they have no paragraph on
    neighboring pages and are otherwise the instructions at 1. Each page file
    records the count and holds only its own page's answer.
    """

    model = {"anthropic": "anthropic:claude-opus-5-5", "openai": "openai:gpt-6.2-astra"}
    pdf = _boxes_pdf(pages=5)
    turned = [{"degrees": 90, "first_page_index": 4, "last_page_index": 4}]
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[], rotation=turned)],
        page_answers={
            index: {"extractor": _figure_page(answer_item), "verifier": _PASSED}
            for index in range(5)
        },
    )

    pages = pydelity.extract(
        pdf,
        advanced={"extraction": {"neighbor_pages": neighbor_pages, "verify": True}},
        model=model[provider],
        output_dir="out",
    )

    images = _page_images(pdf, rotations=[0, 0, 0, 0, 90])
    assert len(set(images)) == 5
    assert [page.page_index for page in pages] == [0, 1, 2, 3, 4]
    for page in pages:
        assert page.inputs.context.neighbor_pages == neighbor_pages
        assert [item.kind for item in page.items] == ["figure"]
    requests = [r for r in mock.requests if r.agent in ("extractor", "verifier")]
    assert sorted((r.page_index, str(r.agent)) for r in requests) == [
        (index, agent) for index in range(5) for agent in ("extractor", "verifier")
    ]
    for request in requests:
        index = request.page_index
        assert index is not None
        before = range(max(0, index - neighbor_pages), index)
        after = range(index + 1, min(5, index + neighbor_pages + 1))
        parts = _evidence_parts(
            request,
            image=images[index],
            legend=f'{_LEGEND}I1 item 1 ref="f1" on sheet 1',
            provider=provider,
        )
        ending = _IMAGES_ENDINGS[neighbor_pages, index]
        verifier_ending = _VERIFIER_NEIGHBORS if ending else ""
        text = parts[2 * len(before)]
        assert isinstance(text, str)
        assert text.startswith(f"Page index {index} (page {index + 1} of 5)\n")
        assert text.endswith(
            f"\n\n{_IMAGES_LINE}"
            + (verifier_ending if request.agent == "verifier" else ending)
        )
        assert parts[1::2] == [images[other] for other in [*before, index, *after]]
        labels = [*parts[: 2 * len(before) : 2], *parts[2 * len(before) + 2 :: 2]]
        expected = []
        for other in [*before, *after]:
            side = "before" if other < index else "after"
            which = "The page" if abs(other - index) == 1 else "Two pages"
            turn = (
                "The image was turned 90 degrees clockwise to show the page upright."
                if other == 4
                else "The image shows the page as it is displayed."
            )
            expected.append(
                f"{which} {side} the page to extract: page {other + 1} of 5, at page "
                f"index {other}. {turn} {_CONTEXT_ONLY}"
            )
        assert labels == expected
        sent = json.dumps(request.body, ensure_ascii=False)
        assert re.findall(r"Page index \d+ \(", sent) == [f"Page index {index} ("]
        if provider == "openai":
            assert sent.count('"detail": "original"') == (
                1 + len(before) + len(after) + (request.agent == "verifier")
            )
        instructions = _instructions(request, provider=provider)
        assert "When a box or table carries on from or onto a neighboring page" in (
            instructions
        )
        if neighbor_pages == 2:
            assert _NEIGHBORING_PAGES_TWO in instructions
            assert _NEIGHBORING_PAGES_ONE not in instructions
        else:
            context = pages[index].inputs.context.model_copy(
                update={"neighbor_pages": 1}
            )
            empty = PageAnswer(column_order=None, containers=[], items=[])
            at_one = (
                extract_page(context, guide=[])
                if request.agent == "extractor"
                else verify_page(
                    context, answer=empty, differences={}, failures={}, guide=[]
                )
            ).system_message
            assert _NEIGHBORING_PAGES_ONE in at_one
            assert "Neighboring pages." not in instructions
            assert instructions == at_one.replace(f"{_NEIGHBORING_PAGES_ONE}\n\n", "")


def test_no_more_pages_run_at_once_than_the_limit(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """``advanced.extraction.concurrent_pages`` bounds the page requests in flight.

    With five pages and a limit of two, two pages run at once, and never more.
    """

    pdf = _blank_pdf(pages=5)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        delay_seconds=0.2,
        page_answers={
            index: {"extractor": _figure_page(answer_item)} for index in range(5)
        },
    )

    pages = pydelity.extract(
        pdf, advanced={"extraction": {"concurrent_pages": 2}}, output_dir="out"
    )

    assert [page.page_index for page in pages] == [0, 1, 2, 3, 4]
    assert mock.max_in_flight == 2
    assert all(page.issues == [] for page in pages)


def test_page_files_rerun_only_when_their_inputs_change(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """A page is extracted again only when what its requests are made from changes.

    Blank instructions count as none, so no instructions are sent. New page
    extraction instructions rerun the selected pages but not the survey;
    selecting more pages extracts only the new ones; ``overwrite`` redoes the
    survey and every selected page.
    """

    pdf = _blank_pdf(pages=3)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={
            index: {"extractor": _figure_page(answer_item)} for index in range(3)
        },
    )
    instructions: dict[str, object] = {
        "extraction": {"instructions": "Stamps are content."}
    }

    def requests_for(
        *, advanced: dict[str, object], overwrite: bool = False, pages: str
    ) -> list[tuple[int | None, str | None]]:
        """Extract with these settings and list the model requests it sent."""

        before = len(_page_requests(mock))
        pydelity.extract(
            pdf, advanced=advanced, output_dir="out", overwrite=overwrite, pages=pages
        )
        return sorted(_page_requests(mock)[before:], key=str)

    blank: dict[str, object] = {"extraction": {"instructions": "  "}}
    first = requests_for(advanced=blank, pages="1-2")
    extractor = next(r for r in mock.requests if r.agent == "extractor")
    assert "The user's instructions for this PDF follow" not in json.dumps(
        extractor.body
    )
    instructions_changed = requests_for(advanced=instructions, pages="1-2")
    unchanged = requests_for(advanced=instructions, pages="1-2")
    widened = requests_for(advanced=instructions, pages="1-3")
    overwritten = requests_for(advanced=instructions, overwrite=True, pages="1-3")

    both_pages = [(0, "extractor"), (1, "extractor")]
    assert first == [*both_pages, (None, "surveyor")]
    assert instructions_changed == both_pages
    assert unchanged == []
    assert widened == [(2, "extractor")]
    assert overwritten == [*both_pages, (2, "extractor"), (None, "surveyor")]


def test_page_prompts_give_what_the_pdf_and_the_survey_say_as_hints(
    page_context: Callable[..., PageContext],
) -> None:
    """Both page prompts give the survey's findings and the PDF's data as hints.

    The writing direction is what the survey found. Each repeated line comes with
    its stored text and the survey's finding, and each fillable field with its
    stored value, under headings that call them hints the image overrides. Both
    prompts' rules say the image decides, and no sentence in them tells the model to
    put a repeated line in an item with role artifact. The extraction model is told
    that code checks form and consistency, and the verifier that a correction need
    not agree with the hints. Both user messages end by naming the page's image, the
    only one a one-page PDF's requests carry.
    """

    lines = [
        PageRepeatedLine(id="R1", normalized="#", text="12", use="artifact"),
        PageRepeatedLine(
            id="R2", normalized="chapter notes", text="Chapter notes", use="content"
        ),
        PageRepeatedLine(
            id="R3", normalized="draft copy", text="Draft copy", use="unclassified"
        ),
    ]
    field = FormField.model_validate(
        {
            "bbox": (100.0, 100.0, 300.0, 120.0),
            "checked": None,
            "name": "city",
            "options": [],
            "page_index": 0,
            "type": "text",
            "value": "Springfield",
        }
    )
    context = page_context(
        form_fields=[field], repeated_lines=lines, writing_direction="rtl"
    )
    empty = PageAnswer(column_order=None, containers=[], items=[])

    extractor = extract_page(context, guide=[])
    verifier = verify_page(context, answer=empty, differences={}, failures={}, guide=[])

    page, repeated, fields, images = extractor.user_message.split("\n\n")
    assert page == (
        "Page index 0 (page 1 of 1)\nThe survey found the page written right to "
        "left. The image shows the page as it is displayed."
    )
    assert repeated.splitlines() == [
        "Hints from the PDF's stored text and the survey, which the image overrides. "
        "Repeated lines on this page, with the text the PDF stores and what the "
        "survey found each one to be:",
        '- R1: "12", page furniture',
        '- R2: "Chapter notes", content',
        '- R3: "Draft copy", not decided',
    ]
    assert fields.splitlines()[0] == (
        "Hints from the PDF's stored form data, which the image overrides. Fillable "
        "form fields on this page, with the values the PDF stores:"
    )
    assert fields.splitlines()[1].startswith('- "city", text, value "Springfield", ')
    assert images == _IMAGES_LINE
    assert verifier.user_message.startswith(f"{page}\n\n{repeated}\n\n{fields}\n\n")
    assert verifier.user_message.endswith(f"\n\n{_IMAGES_LINE}")
    for prompts in (extractor, verifier):
        assert "Where a hint and the image disagree, give what the image shows." in (
            prompts.system_message
        )
        sentences = re.split(r"(?<=\.)\s+", prompts.system_message)
        assert [
            sentence
            for sentence in sentences
            if "repeated line" in sentence and "artifact" in sentence
        ] == []
    assert extractor.system_message.endswith(
        "Your answer is checked by code for form and consistency, and you will be "
        "told what the checks found if one fails."
    )
    assert "a correction need not agree with the hints" in verifier.system_message


@pytest.mark.parametrize("styles", [False, True], ids=["off", "on"])
def test_styles_and_fills_the_answer_misses_are_hints_only_with_the_setting_on(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    profile_labels: list[dict[str, object]],
    styles: bool,
) -> None:
    """On a born-digital page, a missed bold red word and pink box are hints.

    The answer gives no styles and no fills. With ``styles`` on, ``styles_differ``
    names the word and ``fills_differ`` the box. The answer is kept at once with no
    retry, and both differences are review issues. With ``styles`` off, the page's
    text layer is read with no styles and its drawings are never read, and neither
    hint runs. The text hints give the same results either way.
    """

    style_reads: list[str] = []
    get_drawings = pymupdf.Page.get_drawings
    get_text = pymupdf.Page.get_text

    def drawings(self: pymupdf.Page, *, extended: bool = False) -> object:
        """Record a read of the page's drawings."""

        style_reads.append("drawings")
        return get_drawings(self, extended=extended)

    def text(self: pymupdf.Page, *args: object, **kwargs: object) -> object:
        """Record a read of the page's text that collects styles."""

        flags = kwargs.get("flags")
        if isinstance(flags, int) and flags & pymupdf.TEXT_COLLECT_STYLES:
            style_reads.append("styled text")
        return get_text(self, *args, **kwargs)

    monkeypatch.setattr(pymupdf.Page, "get_drawings", drawings)
    monkeypatch.setattr(pymupdf.Page, "get_text", text)
    items = [
        answer_item(
            box=[100, 130, 900, 170], ref="t0", text="Refer URGENTLY to hospital"
        ),
        answer_item(
            box=[130, 405, 870, 450],
            container="c1",
            ref="t1",
            text="Classify as SEVERE",
        ),
    ]
    container: dict[str, object] = {
        "box": [118, 379, 882, 505],
        "container": None,
        "fill": None,
        "label": "Body",
        "ref": "c1",
    }
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": _answer(*items, containers=[container])}},
    )

    (page,) = pydelity.extract(_styled_pdf(), output_dir="out", styles=styles)

    assert _page_requests(mock)[1:] == [(0, "extractor")]
    assert page.text_comparison == "compared"
    assert all(check.passed and check.attempts == 1 for check in page.checks)
    found = {
        hint.name: [difference.message for difference in hint.differences]
        for hint in page.hints
        if hint.name in {"fills_differ", "styles_differ"}
    }
    issues = {issue.check for issue in page.issues}
    assert [
        (hint.name, len(hint.differences))
        for hint in page.hints
        if hint.name not in {"fills_differ", "styles_differ"}
    ] == [
        ("reading_order", 0),
        ("artifacts", 0),
        ("form_fields", 0),
        ("text_dropped", 0),
        ("text_added", 0),
        ("text_outside_box", 0),
        ("images_dropped", 0),
    ]
    if not styles:
        assert (found, issues, style_reads) == ({}, set(), [])
        return
    assert "drawings" in style_reads
    assert "styled text" in style_reads
    assert sorted(found) == ["fills_differ", "styles_differ"]
    (word,) = found["styles_differ"]
    assert '"URGENTLY" is bold in the text layer' in word
    (box,) = found["fills_differ"]
    assert "container 'c1' has no fill in the answer" in box
    assert issues == {"fills_differ", "styles_differ"}


def test_style_pieces_that_miss_their_text_or_a_color_not_in_hex_are_sent_back(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
) -> None:
    """A strict content failure sends the answer back, and a kept one loses the value.

    With ``styles`` on, the text's pieces join to a shorter text and a cell's fill is
    the word ``pink``. Each try fails ``content`` and goes back with the failures.
    Once the retries run out, the answer is kept: the text with no runs and the cell
    with no fill, its text unchanged, and the failure is listed.
    """

    items = [
        answer_item(
            box=[100, 50, 900, 100],
            ref="t1",
            styles=[style_piece("Refer URGENT", bold=True)],
            text="Refer URGENTLY",
        ),
        answer_item(
            box=[100, 250, 900, 400],
            kind="table",
            ref="tb",
            table={
                "header_rows": 0,
                "readings": [],
                "rows": [
                    [
                        {
                            "col_span": 1,
                            "fill": "pink",
                            "row_span": 1,
                            "styles": None,
                            "text": "SEVERE",
                        }
                    ]
                ],
            },
            text=None,
        ),
    ]
    pdf = _blank_pdf(pages=1)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": _answer(*items)}},
    )

    (page,) = pydelity.extract(pdf, output_dir="out", styles=True)

    requests = [r for r in mock.requests if r.agent == "extractor"]
    assert len(requests) == 3
    feedback = " ".join(_retry_messages(requests[1]))
    assert "whose pieces join to" in feedback
    assert "'pink'" in feedback
    text, grid = page.items
    assert (text.text, text.styles) == ("Refer URGENTLY", [])
    assert grid.table is not None
    (cell,) = grid.table.rows[0]
    assert (cell.text, cell.fill) == ("SEVERE", None)
    (content,) = [check for check in page.checks if check.name == "content"]
    assert not content.passed
    assert {issue.check for issue in page.issues} == {"content"}


def test_the_first_and_last_pages_show_only_the_neighbor_the_pdf_has(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """The first page's requests show only the next page, the last only the one before.

    With all three pages extracted, the first page's request sends its text and
    image, then the second page's label and image, and the last page's request
    sends the second page's label and image, then its text and image. Each text
    names its own image and the one neighboring page it has.
    """

    pdf = _blank_pdf(pages=3)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={
            index: {"extractor": _figure_page(answer_item)} for index in range(3)
        },
    )

    pydelity.extract(pdf, output_dir="out")

    requests = {r.page_index: r for r in mock.requests if r.agent == "extractor"}
    assert set(requests) == {0, 1, 2}
    first = _parts(requests[0], provider="anthropic")
    last = _parts(requests[2], provider="anthropic")
    assert [type(part) for part in first] == [str, bytes, str, bytes]
    assert [type(part) for part in last] == [str, bytes, str, bytes]
    first_text, _, after, _ = first
    before, _, last_text, _ = last
    assert isinstance(first_text, str)
    assert isinstance(last_text, str)
    assert first_text.startswith("Page index 0 (page 1 of 3)\n")
    assert first_text.endswith(
        f"\n\n{_IMAGES_LINE} The last image shows the page after it, for context only."
    )
    assert after == (
        "The page after the page to extract: page 2 of 3, at page index 1. The image "
        f"shows the page as it is displayed. {_CONTEXT_ONLY}"
    )
    assert before == (
        "The page before the page to extract: page 2 of 3, at page index 1. The "
        f"image shows the page as it is displayed. {_CONTEXT_ONLY}"
    )
    assert last_text.startswith("Page index 2 (page 3 of 3)\n")
    assert last_text.endswith(
        f"\n\n{_IMAGES_LINE} The image before this text shows the page before it, "
        "for context only."
    )


def test_the_same_answer_gives_the_same_items_and_containers_again(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """Extracting a page again from the same answer writes the same items exactly.

    The figure's crop is cut from the page each time and named after its item. It
    reaches the crop margin beyond the figure's box on each side, while the stored
    box stays as the answer gave it.
    """

    pdf = _blank_pdf(pages=1)
    answer = _answer(
        answer_item(box=[100, 50, 900, 100], ref="t1"),
        answer_item(
            box=[150, 250, 850, 600],
            container="c1",
            figure={
                "cell": None,
                "description": "A seal.",
                "description_language": "en",
                "styles": None,
                "text": "OFFICIAL",
            },
            kind="figure",
            label="Figure",
            ref="f1",
            text=None,
        ),
        containers=[
            {
                "box": [120, 230, 880, 670],
                "container": None,
                "fill": None,
                "label": "Body",
                "ref": "c1",
            }
        ],
    )
    mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={0: {"extractor": answer}},
    )

    def written() -> tuple[str, bytes]:
        """Extract the page anew and read back its items, containers and crop."""

        pydelity.extract(pdf, output_dir="out", overwrite=True)
        stored = json.loads(Path("out/pages/0000.json").read_text(encoding="utf-8"))
        parts = json.dumps([stored["items"], stored["containers"]], sort_keys=True)
        return parts, Path("out/figures/p0000-002.png").read_bytes()

    first, second = written(), written()

    assert first == second
    assert sorted(path.name for path in Path("out/figures").iterdir()) == [
        "p0000-002.png"
    ]
    crop = pymupdf.Pixmap(first[1])
    margin = RENDERING_SETTINGS.crop_margin_pt
    assert margin == 12
    assert crop.width == pytest.approx(
        (700 / 1000 * 612 + 2 * margin) * 200 / 72, abs=2
    )
    assert crop.height == pytest.approx(
        (350 / 1000 * 792 + 2 * margin) * 200 / 72, abs=2
    )
    (figure,) = [item for item in json.loads(first[0])[0] if item["kind"] == "figure"]
    assert figure["bbox"] == pytest.approx([91.8, 198.0, 520.2, 475.2])


@pytest.mark.parametrize(
    "outcome", ["passed", "correction_kept", "correction_rejected"]
)
def test_the_verifier_s_verdict_decides_the_kept_answer_and_its_issues(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    outcome: str,
    profile_labels: list[dict[str, object]],
) -> None:
    """A verdict keeps the extraction or its correction, and decides what is listed.

    With the verifier on, the extraction leaves out the page's last line. That is a
    hint difference, so the extraction is kept at once, and the verifier's request
    gives no check failure and quotes the left-out line under the hints heading. A
    passing verdict keeps the extraction and lists no hint difference. A correction
    that adds a line and gives the running header as body text differs from two
    hints but passes every check, so it is kept on the verifier's first answer, with
    nothing listed. A correction with a label not in the profile is sent back with
    the label failure alone and then rejected: the extraction is kept, and its hint
    difference and the verifier's problem, naming the item's ID, are listed. The
    page file's hints keep every difference on the kept answer either way.
    """

    lines = _TEXT_LINES[0]
    added = "Bring a packed lunch."
    extraction = _text_answer(answer_item, lines=lines[:2])
    corrected = _text_answer(answer_item, lines=[*lines, added])
    corrected_items = corrected["items"]
    assert isinstance(corrected_items, list)
    corrected_items[0].update({"label": "Body", "role": "body"})
    problem = {
        "category": "missing",
        "description": "A line is left out.",
        "item_ref": None,
    }
    if outcome == "correction_rejected":
        corrected = _text_answer(answer_item, lines=lines)
        corrected_items = corrected["items"]
        assert isinstance(corrected_items, list)
        corrected_items[2]["label"] = "Sidebar"
        problem = {
            "category": "label",
            "description": "It is a note.",
            "item_ref": "t1",
        }
    verdict = (
        _PASSED
        if outcome == "passed"
        else {"corrected": corrected, "passed": False, "problems": [problem]}
    )
    pdf = _text_pdf()
    mock = mock_providers(
        answers=[_survey_answer(profile_labels)],
        page_answers={0: {"extractor": extraction, "verifier": verdict}},
    )

    (page,) = pydelity.extract(
        pdf, advanced={"extraction": {"verify": True}}, output_dir="out", pages="1"
    )

    agents = [agent for _, agent in _page_requests(mock)[1:]]
    assert agents == ["extractor"] + ["verifier"] * (
        3 if outcome == "correction_rejected" else 1
    )
    checks, differences = _verifier_sections(mock)
    assert (checks, [line.split(":")[0] for line in differences]) == (
        ["none"],
        ["- text_dropped"],
    )
    assert lines[2] in differences[0]
    assert all(check.passed for check in page.checks)
    hints = {hint.name: hint.differences for hint in page.hints if hint.differences}
    verification = page.verification
    assert verification is not None
    if outcome == "passed":
        assert page.items[-1].text == lines[1]
        assert list(hints) == ["text_dropped"]
        assert verification.correction_applied is False
        assert page.issues == []
    elif outcome == "correction_kept":
        assert [(item.text, item.role) for item in page.items] == [
            (_HEADER, "body"),
            *((line, "body") for line in [*lines, added]),
        ]
        assert list(hints) == ["artifacts", "text_added"]
        assert added in hints["text_added"][0].message
        assert verification.correction_applied is True
        assert verification.correction_failures == []
        assert verification.verdict.problems[0].description == "A line is left out."
        assert page.issues == []
    else:
        assert page.items[-1].text == lines[1]
        assert list(hints) == ["text_dropped"]
        assert verification.correction_applied is False
        assert [result.name for result in verification.correction_failures] == [
            "labels"
        ]
        assert [(issue.check, issue.item_id) for issue in page.issues] == [
            ("text_dropped", None),
            ("verifier", "p0000-003"),
        ]
        assert lines[2] in page.issues[0].message
        last = [request for request in mock.requests if request.agent == "verifier"]
        assert [
            (
                "labels: item 't1' has the label 'Sidebar'" in message,
                "text_dropped" in message,
                lines[2] in message,
            )
            for message in _retry_messages(last[-1])
        ] == [(True, False, False)] * 2


def test_turning_the_verifier_on_extracts_again_only_pages_it_has_not_reviewed(
    answer_item: Callable[..., AnswerItem],
    log_messages: list[tuple[str, str]],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """Page files made without the verifier are made again once it is turned on.

    The survey is reused, and a log line says why each page is extracted again.
    Turning the verifier off keeps the reviewed page files, and turning it on again
    sends nothing. The page files' fingerprints stay the same throughout.
    """

    pdf = _blank_pdf(pages=2)
    mock = mock_providers(
        answers=[_survey_answer(profile_labels, artifacts=[])],
        page_answers={
            index: {"extractor": _figure_page(answer_item), "verifier": _PASSED}
            for index in range(2)
        },
    )
    verified: dict[str, object] = {"extraction": {"verify": True}}

    def extract(
        advanced: dict[str, object],
    ) -> tuple[list[PageFile], list[tuple[int | None, str | None]]]:
        """Extract with these settings; return the pages and the model requests."""

        before = len(_page_requests(mock))
        pages = pydelity.extract(pdf, advanced=advanced, output_dir="out")
        return pages, sorted(_page_requests(mock)[before:], key=str)

    unreviewed, first = extract({})
    reviewed, turned_on = extract(verified)
    kept, turned_off = extract({})
    _, turned_on_again = extract(verified)

    assert first == [(0, "extractor"), (1, "extractor"), (None, "surveyor")]
    assert turned_on == [
        (0, "extractor"),
        (0, "verifier"),
        (1, "extractor"),
        (1, "verifier"),
    ]
    assert (turned_off, turned_on_again) == ([], [])
    assert [page.verification for page in unreviewed] == [None, None]
    assert all(page.verification is not None for page in reviewed)
    assert [page.model_dump(mode="json") for page in kept] == [
        page.model_dump(mode="json") for page in reviewed
    ]
    assert [page.fingerprint for page in reviewed] == [
        page.fingerprint for page in unreviewed
    ]
    assert [text for _, text in log_messages if "no verifier reviewed" in text] == [
        f"Page {index + 1} (index {index}): no verifier reviewed its page file, so "
        "the page is extracted again with the verifier"
        for index in range(2)
    ]


def test_without_permission_a_covered_page_sends_no_supplement(
    answer_item: Callable[..., AnswerItem],
    mock_providers: Callable[..., MockProviders],
    profile_labels: list[dict[str, object]],
) -> None:
    """With recovery off, the same covered page sends only its clean image.

    With the verifier on and no neighboring pages, both of the first page's
    requests send the text about the page and its clean image, with no
    supplementary label or view and no mention of a displayed target, and its page
    file records the view as off.
    """

    pdf = _covered_scan_pdf()
    mock = mock_providers(
        answers=[_survey_answer(profile_labels)],
        page_answers={
            0: {
                "extractor": _answer(answer_item(box=[150, 350, 850, 650])),
                "verifier": _PASSED,
            }
        },
    )

    (page,) = pydelity.extract(
        pdf,
        advanced={"extraction": {"neighbor_pages": 0, "verify": True}},
        output_dir="out",
        pages="1",
    )

    (image,) = _page_images(pdf, rotations=[0])
    requests = [request for request in mock.requests if request.page_index == 0]
    assert [request.agent for request in requests] == ["extractor", "verifier"]
    for request in requests:
        text, sent_image = _evidence_parts(
            request, image=image, legend=_LEGEND, provider="anthropic"
        )
        assert isinstance(text, str)
        assert sent_image == image
        assert SUPPLEMENT not in request.texts
        assert VISIBLE_TARGET not in text
    assert (page.inputs.recover_obscured, page.inputs.supplement.status) == (
        False,
        "off",
    )
