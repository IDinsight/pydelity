"""Tests for assembly's requests: checks sent back, decisions, the outline, verifiers.

Each test runs every step on a small PDF of blank pages against the stand-in, with
page answers and verdicts written for it, and checks what assembly asked, what it
kept and what it listed for review.
"""

# Standard Library
import asyncio
import base64
import json
import re

from collections import Counter
from collections.abc import Callable, Sequence
from decimal import Decimal
from pathlib import Path
from typing import Any

# Third Party Library
import pymupdf
import pytest

from typer.testing import Result

# Package Library
import pydelity

from pydelity.assembling.prompts import outliner_instructions
from pydelity.assembling.schemas import DocumentFile, Unit
from pydelity.cli import ExitCode
from pydelity.costs.pricing import price_usage
from pydelity.errors import AssemblyError, BudgetExceededError, PydelityWarning
from pydelity.extracting.rendering import PdfWorker
from pydelity.surveying.schemas import Angle
from tests.fixtures.mock_providers import (
    DEFAULT_INPUT_TOKENS,
    DEFAULT_OUTPUT_TOKENS,
    MISSING,
    OUTPUT_LIMIT,
    REFUSAL,
    MockProviders,
    RecordedRequest,
)

# What PydanticAI puts around a retry message in the request that follows it.
_RETRY_FEEDBACK = re.compile(
    r"<pyai:retry_feedback>(.*?)</pyai:retry_feedback>", flags=re.DOTALL
)

# A verdict that the two pages' lines are separate.
_SEPARATE = {
    "caption_links": [],
    "containers": [],
    "continues": False,
    "mismatched_boxes": [],
    "pieces": [],
    "reason": "Each page holds its own line.",
}

# The line before the texts of a plain-version request, one JSON line each.
_TEXTS_HEADING = "The texts, one per line:\n"


def _feedback(request: RecordedRequest) -> list[str]:
    """List the retry messages a model request carries.

    Parameters
    ----------
    request
        The recorded request.

    Returns
    -------
    list[str]
        Each retry message, in order.
    """

    return _RETRY_FEEDBACK.findall(json.dumps(request.body, ensure_ascii=False))


def _furnished(
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> list[dict[str, object]]:
    """Write two pages with a running header, a sentence and a page number each.

    Parameters
    ----------
    page_answer
        The fixture that writes a page answer.
    page_item
        The fixture that writes an item.

    Returns
    -------
    list[dict[str, object]]
        The two page answers. The sentence starts on the first page and ends on the
        second, between the first page's number and the second page's header.
    """

    def furniture(text: str) -> dict[str, object]:
        """Write one item of page furniture."""

        return page_item(label="Page furniture", role="artifact", text=text)

    return [
        page_answer(
            furniture("Chapter one"), page_item(text="The story"), furniture("1")
        ),
        page_answer(
            furniture("Chapter one"), page_item(text="goes on."), furniture("2")
        ),
    ]


def _images(request: RecordedRequest) -> list[bytes]:
    """List the images a model request's first message carries.

    Parameters
    ----------
    request
        The recorded Anthropic request.

    Returns
    -------
    list[bytes]
        Each image's decoded bytes, in order.
    """

    messages = request.body["messages"]
    assert isinstance(messages, list)
    return [
        base64.b64decode(part["source"]["data"])
        for part in messages[0]["content"]
        if part["type"] == "image"
    ]


def _limits(requests: Sequence[RecordedRequest]) -> set[tuple[bool, object, float]]:
    """Give how a group of model requests were sent.

    Parameters
    ----------
    requests
        The recorded requests.

    Returns
    -------
    set[tuple[bool, object, float]]
        For each request, whether it streamed, its output-token limit and the read
        timeout its SDK set, in seconds.
    """

    sent = set()
    for request in requests:
        assert request.read_timeout is not None
        limit = request.body.get("max_tokens", request.body.get("max_output_tokens"))
        sent.add((request.streamed, limit, request.read_timeout))
    return sent


def _renders(pdf: Path, *, rotations: Sequence[Angle]) -> list[bytes]:
    """Render each page of a PDF turned by a rotation, as page extraction renders it.

    Parameters
    ----------
    pdf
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

        async with PdfWorker(pdf) as worker:
            return [
                (await worker.page_image(page_index=index, rotation=rotation)).data
                for index, rotation in enumerate(rotations)
            ]

    return asyncio.run(render())


def _requests(mock: MockProviders, agent: str) -> list[RecordedRequest]:
    """List the stand-in's model requests from one agent.

    Parameters
    ----------
    mock
        The stand-in.
    agent
        The agent, such as ``joiner``.

    Returns
    -------
    list[RecordedRequest]
        Its requests, in the order they arrived.
    """

    return [request for request in mock.requests if request.agent == agent]


def _text_chain(
    *sources: str, joined: bool = True, separator: str | None = None
) -> dict[str, object]:
    """Write a chain answer with one text unit, or one that says it cannot join.

    Parameters
    ----------
    *sources
        The text slot's references, in order.
    joined
        Whether the chain could be joined; when not, the answer has no units.
    separator
        The slot's separator, for neighbors no piece of the verdicts joins.

    Returns
    -------
    dict[str, object]
        The answer, as JSON-ready data.
    """

    units = [
        {
            "entries": None,
            "item": None,
            "kind": "text",
            "table": None,
            "text": {"separator": separator, "sources": list(sources)},
        }
    ]
    return {
        "joined": joined,
        "reason": "The sentence carries on."
        if joined
        else "The second page starts a different sentence.",
        "units": units if joined else [],
    }


def _texts_sent(request: RecordedRequest) -> list[tuple[str, str]]:
    """List the texts a plain-version request sends.

    Parameters
    ----------
    request
        The recorded Anthropic request.

    Returns
    -------
    list[tuple[str, str]]
        Each text's ID and text, in the order the request lists them.
    """

    messages = request.body["messages"]
    assert isinstance(messages, list)
    for part in messages[0]["content"]:
        if part["type"] == "text" and _TEXTS_HEADING in part["text"]:
            lines = part["text"].split(_TEXTS_HEADING, 1)[1].splitlines()
            return [
                (sent["id"], sent["text"])
                for sent in map(json.loads, filter(str.strip, lines))
            ]
    return []


def _sentence(
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> list[dict[str, object]]:
    """Write two pages whose one line each reads as one sentence.

    Parameters
    ----------
    page_answer
        The fixture that writes a page answer.
    page_item
        The fixture that writes an item.

    Returns
    -------
    list[dict[str, object]]
        The two page answers.
    """

    return [
        page_answer(page_item(text="The first part")),
        page_answer(page_item(text="carries on.")),
    ]


def test_a_break_whose_judgments_differ_is_decided_by_one_request(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """The arbiter sees both judgments and both pages, and assembly follows it.

    The judge says nothing continues and the verifier that the sentence does. One
    arbiter request carries both judgments and both page images, its decision that
    the sentence continues is recorded with its reason, and the chain it links is
    joined.
    """

    joined = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="space"),
        reason="The verifier reads one sentence.",
    )
    split = {
        "caption_links": [],
        "containers": [],
        "continues": False,
        "mismatched_boxes": [],
        "pieces": [],
        "reason": "The judge reads two lines.",
    }
    decision = joined | {"reason": "The second line ends the first one's sentence."}

    mock, document = assemble_pdf(
        _sentence(page_answer, page_item),
        {0: [split, joined]},
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        decision_answers={0: decision},
        run={"advanced": {"page_breaks": {"verify": True}}},
    )

    (arbiter,) = _requests(mock, "arbiter")
    sent = json.dumps(arbiter.body, ensure_ascii=False)
    assert "The judge reads two lines." in sent
    assert "The verifier reads one sentence." in sent
    messages = arbiter.body["messages"]
    assert isinstance(messages, list)
    assert [part["type"] for part in messages[0]["content"]].count("image") == 2
    (recorded,) = document.decisions
    assert recorded.earlier_page_index == 0
    assert recorded.verdict.reason == "The second line ends the first one's sentence."
    unit = find_unit(document, "u-p0000-001")
    assert unit.text is not None
    assert (unit.joined, unit.text.text) == (True, "The first part carries on.")
    assert [answer.kind for answer in document.assembly.answers].count("decision") == 1


def test_a_caption_naming_both_parts_of_a_table_links_each_part_s_unit(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A caption that labels a table printed in two parts names both parts' units.

    The page prints a table in two parts, then one caption whose ``caption_of``
    lists both. The caption's unit names the units of both parts, in the caption's
    order, and the report shows the caption as the caption of both items.
    """

    _, document = assemble_pdf(
        [
            page_answer(
                page_item("table", table=table([["Month", "Rain"], ["May", "10"]])),
                page_item("table", table=table([["Month", "Rain"], ["June", "12"]])),
                page_item(
                    caption_of=["t1", "t2"],
                    label="other",
                    role="caption",
                    text="Table 1. Rainfall by month.",
                ),
            )
        ]
    )

    (caption,) = [unit for unit in document.units if unit.caption_of is not None]
    assert (caption.id, caption.caption_of) == (
        "u-p0000-003",
        ["u-p0000-001", "u-p0000-002"],
    )
    report = Path("out/report.html").read_text(encoding="utf-8")
    assert (
        'caption of <a class="ref" href="#box-p0000-001">p0000-001</a>, '
        '<a class="ref" href="#box-p0000-002">p0000-002</a>'
    ) in report


def test_a_chain_answer_naming_nothing_is_sent_back_with_its_failure(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A reference to an item that is not in the chain goes back to the model.

    The first answer uses every item of the chain once, in order, and adds an item
    from another page, so only the ``references`` check fails. The second request
    carries that failure, and its answer is kept.
    """

    mock, document = assemble_pdf(
        _sentence(page_answer, page_item),
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={
            "u-p0000-001": [
                _text_chain("p0000-001", "p0001-001", "p0009-001", separator="space"),
                _text_chain("p0000-001", "p0001-001"),
            ]
        },
    )

    first, second = _requests(mock, "joiner")
    assert _feedback(first) == []
    (retry,) = _feedback(second)
    assert "references:" in retry
    assert "p0009-001" in retry
    assert all(
        f"{name}:" not in retry for name in ("kinds", "coverage", "verdict_joins")
    )
    assert "hint" not in retry.lower()
    unit = find_unit(document, "u-p0000-001")
    assert unit.text is not None
    assert (unit.joined, unit.text.text) == (True, "The first part carries on.")
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert [(check.name, check.passed, check.attempts) for check in record.checks] == [
        ("references", True, 2),
        ("kinds", True, 2),
        ("coverage", True, 2),
        ("verdict_joins", True, 2),
    ]
    assert document.issues == []


@pytest.mark.parametrize(
    ("answer", "failure", "sent"),
    [
        pytest.param(REFUSAL, "the model refused.", 1, id="refused"),
        pytest.param(
            "Not an answer.", "the model gave no usable answer", 3, id="unusable"
        ),
    ],
)
def test_a_chain_answer_refused_or_unusable_stops_the_run_and_each_request_is_recorded(  # noqa: PLR0913, PLR0917 - fixtures
    blank_pdf: Callable[..., Path],
    continuing: Callable[..., dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    survey_answer: Callable[..., dict[str, object]],
    answer: str,
    failure: str,
    sent: int,
) -> None:
    """A streamed chain answer that is refused or never usable stops the run.

    The run raises an error naming the chain and why. A refusal is not asked again,
    and an answer that does not parse is sent back until the retries run out. Each
    streamed request is recorded once with its usage, and the run ends ``failed``.
    """

    pages = _sentence(page_answer, page_item)
    mock = mock_providers(
        answers=[survey_answer()],
        break_answers={
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": answer},
        page_answers={index: {"extractor": page} for index, page in enumerate(pages)},
    )

    with pytest.raises(AssemblyError) as raised:
        pydelity.run(blank_pdf(2), config={"output_dir": "out", "pause": False})

    message = str(raised.value)
    assert message.startswith("Chain u-p0000-001 across pages 1 to 2, joiner: ")
    assert failure in message
    assert [request.streamed for request in _requests(mock, "joiner")] == [True] * sent
    loaded = pydelity.load("out")
    assert [
        (line.step, line.target, line.input_tokens, line.output_tokens)
        for line in loaded.ledger
        if line.agent == "joiner"
    ] == [
        ("assembly", "u-p0000-001", DEFAULT_INPUT_TOKENS, DEFAULT_OUTPUT_TOKENS)
    ] * sent
    assert loaded.record is not None
    assert loaded.record.status == "failed"


def test_a_chain_answer_that_keeps_using_a_reference_twice_stays_split(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """When the check retries run out, the chain's items stay single-page units.

    Every answer uses the second page's line twice. After three requests the chain
    stays split as the page files give it, one ``chain_split`` issue names it, and
    the run completes through projection.
    """

    mock, document = assemble_pdf(
        _sentence(page_answer, page_item),
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={
            "u-p0000-001": _text_chain("p0000-001", "p0001-001", "p0001-001")
        },
    )

    assert len(_requests(mock, "joiner")) == 3
    assert [(unit.id, unit.joined) for unit in document.units] == [
        ("u-p0000-001", False),
        ("u-p0001-001", False),
    ]
    split = [issue for issue in document.issues if issue.check == "chain_split"]
    assert [(issue.step, issue.page_index) for issue in split] == [("assembly", 0)]
    record = pydelity.load("out").record
    assert record is not None
    assert record.status == "completed"
    assert (record.steps[-1].name, record.steps[-1].status) == (
        "projection",
        "completed",
    )
    assert any(issue.check == "chain_split" for issue in record.review)


def test_a_chain_the_model_cannot_join_stays_split_without_a_retry(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """An answer that says the chain cannot be joined keeps it split and lists why."""

    mock, document = assemble_pdf(
        _sentence(page_answer, page_item),
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain(joined=False)},
    )

    assert len(_requests(mock, "joiner")) == 1
    assert [(unit.id, unit.joined) for unit in document.units] == [
        ("u-p0000-001", False),
        ("u-p0001-001", False),
    ]
    (split,) = [issue for issue in document.issues if issue.check == "chain_split"]
    assert "The second page starts a different sentence." in split.message


def test_a_decision_that_differs_from_a_hint_is_kept_and_never_sent_back(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """The second page starts with the survey's start marker, yet the decision joins.

    The judge and the verifier differ on the text join, so the arbiter decides. Its
    request carries the start marker as a hint, its decision is used as it is with
    no second request, and assembly lists no issue of its own about the hint. The
    hint difference is listed once, by page-break verification.
    """

    pages = [
        page_answer(page_item(text="The first part")),
        page_answer(page_item(text="Part two carries on.")),
    ]
    joined = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="space")
    )
    tighter = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="no_space")
    )

    mock, document = assemble_pdf(
        pages,
        {0: [joined, tighter]},
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        decision_answers={0: joined},
        run={"advanced": {"page_breaks": {"verify": True}}},
        survey={
            "start_markers": [{"description": "Starts a new part.", "text": "Part"}]
        },
    )

    (arbiter,) = _requests(mock, "arbiter")
    assert "Starts a new part." in json.dumps(arbiter.body, ensure_ascii=False)
    assert _feedback(arbiter) == []
    unit = find_unit(document, "u-p0000-001")
    assert unit.text is not None
    assert unit.text.text == "The first part Part two carries on."
    assert [issue.check for issue in document.issues] == []
    record = pydelity.load("out").record
    assert record is not None
    assert [
        (issue.step, issue.check)
        for issue in record.review
        if issue.check == "start_markers"
    ] == [("page_breaks", "start_markers")]


def test_a_decision_the_verifier_corrects_links_the_chain_its_correction_gives(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Assembly's verifier reviews the arbiter's decision before chains are formed.

    The arbiter decides the two lines are separate. The verifier sees that decision
    and both pages, and corrects it to a sentence that carries on. The correction
    passes every check, so it is the recorded decision, and the chain it links is
    sent to the joiner and joined.
    """

    joined = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="space")
    )
    verdict = {
        "corrected": joined,
        "passed": False,
        "problems": [{"description": "The sentence carries on.", "ref": None}],
    }

    mock, document = assemble_pdf(
        _sentence(page_answer, page_item),
        {0: [_SEPARATE, joined]},
        answer_verdicts={"arbiter": verdict},
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        decision_answers={0: _SEPARATE},
        run={
            "advanced": {
                "assembly": {"verify": True},
                "page_breaks": {"verify": True},
            }
        },
    )

    (review,) = [r for r in _requests(mock, "verifier") if r.reviews == "arbiter"]
    sent = json.dumps(review.body, ensure_ascii=False)
    assert "The answer to review:" in sent
    assert "Each page holds its own line." in sent
    assert len(_images(review)) == 2
    (decision,) = document.decisions
    assert decision.verdict.continues
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "decision"
    ]
    assert record.verification is not None
    assert (record.verification.passed, record.verification.correction_applied) == (
        False,
        True,
    )
    assert len(_requests(mock, "joiner")) == 1
    unit = find_unit(document, "u-p0000-001")
    assert unit.text is not None
    assert (unit.joined, unit.text.text) == (True, "The first part carries on.")
    assert [issue for issue in document.issues if issue.check == "verifier"] == []
    assert document.assembly.verified


def test_a_document_with_no_headings_gets_an_empty_outline_without_a_request(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """No heading units means no outline request and an empty outline."""

    mock, document = assemble_pdf(_sentence(page_answer, page_item))

    assert _requests(mock, "outliner") == []
    assert (document.outline.nodes, document.outline.left_out) == ([], [])
    assert all(unit.section_path == [] for unit in document.units)


def test_a_max_cost_question_comes_before_the_first_assembly_request(  # noqa: PLR0913, PLR0917 - fixtures
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A run whose first request would be assembly's shows its estimate and asks.

    Three runs survey, extract and verify the break. The fourth has a ``max_cost``
    that assembly could go over, so it shows assembly's estimate and asks, and
    answering no stops the run before any assembly request.
    """

    pages = _sentence(page_answer, page_item)
    mock = mock_providers(
        answers=[survey_answer()],
        break_answers={
            0: {
                "caption_links": [],
                "containers": [],
                "continues": False,
                "mismatched_boxes": [],
                "pieces": [],
                "reason": "Two lines.",
            }
        },
        page_answers={index: {"extractor": page} for index, page in enumerate(pages)},
    )
    pdf = str(blank_pdf(2))
    for _ in range(3):
        assert run_cli([pdf, "-d", "out", "-y"]).exit_code == ExitCode.COMPLETED
    spent = pydelity.load("out").record
    assert spent is not None
    sent = len(mock.requests)

    result = run_cli(
        [
            pdf,
            "-d",
            "out",
            "-mc",
            f"{spent.cost.output_folder_usd + Decimal('0.0001')}",
        ],
        input="n\n",
        terminal=True,
    )

    assert result.exit_code == ExitCode.STOPPED, result.output
    assert "Assembly cost estimate: about $" in result.stderr
    assert "could go over max_cost" in result.stderr
    assert len(mock.requests) == sent
    record = pydelity.load("out").record
    assert record is not None
    assert record.status == "stopped"


def test_a_one_page_pdf_is_assembled_without_page_breaks(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A PDF of one page has no break to verify and is still assembled.

    No page-break, decision or chain request is made, page-break verification is
    skipped, and ``document.json`` holds the page's items as units in reading order.
    """

    mock, document = assemble_pdf(
        [page_answer(page_item(text="A short note."), page_item(text="Signed below."))]
    )

    assert [r for r in mock.requests if r.break_index is not None] == []
    assert _requests(mock, "arbiter") + _requests(mock, "joiner") == []
    assert (document.page_count, document.decisions) == (1, [])
    assert [
        (unit.id, unit.pages, None if unit.text is None else unit.text.text)
        for unit in document.units
    ] == [
        ("u-p0000-001", [0], "A short note."),
        ("u-p0000-002", [0], "Signed below."),
    ]
    loaded = pydelity.load("out")
    assert loaded.breaks == []
    assert loaded.record is not None
    assert loaded.record.status == "completed"
    statuses = {step.name: step.status for step in loaded.record.steps}
    assert (statuses["page_breaks"], statuses["assembly"]) == ("skipped", "completed")


def test_a_plain_version_answer_for_an_unknown_text_is_listed_without_a_page(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A plain version for an ID that was not sent is listed on its batch.

    Every answer gives the one text its plain version and adds one for ``t9``, which
    is not in the batch. The last answer is kept. The issue names ``t9`` and the
    answer file, and no page or item, since the document holds no such text.
    """

    answer = {
        "texts": [
            {"id": "t1", "plain": "Read f aloud.", "styles": []},
            {"id": "t9", "plain": "Say it twice.", "styles": []},
        ]
    }

    _, document = assemble_pdf(
        [page_answer(page_item(text="Read /f/ aloud."))], plain_answers=[answer]
    )

    (unit,) = document.units
    assert unit.text is not None
    assert unit.text.plain == "Read f aloud."
    (unknown,) = [issue for issue in document.issues if issue.check == "plain_versions"]
    (path,) = Path("out/assembly").glob("plain-*.json")
    assert (unknown.item_id, unknown.page_index, unknown.step) == (
        None,
        None,
        "assembly",
    )
    assert (unknown.details["file"], unknown.details["id"]) == (
        f"assembly/{path.name}",
        "t9",
    )


def test_a_plain_version_answer_missing_a_text_is_sent_back_then_listed(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A text the answer gives no plain version is asked for again, then listed.

    Every answer leaves out one text, so the batch is sent three times, the last
    answer is kept, the text has no plain version and one ``plain_versions`` issue
    names it. The other text gets its plain version, and the run completes.
    """

    pages = [
        page_answer(page_item(text="Read /f/ aloud.")),
        page_answer(page_item(text="Say it twice.")),
    ]

    mock, document = assemble_pdf(
        pages,
        plain_texts={"Read /f/ aloud.": "Read f aloud.", "Say it twice.": MISSING},
    )

    first, *retries = _requests(mock, "simplifier")
    assert len(retries) == 2
    assert _feedback(first) == []
    assert all(
        "hint" not in message.lower() for r in retries for message in _feedback(r)
    )
    texts = {unit.id: unit.text for unit in document.units}
    assert texts["u-p0000-001"] is not None
    assert texts["u-p0000-001"].plain == "Read f aloud."
    assert texts["u-p0001-001"] is not None
    assert texts["u-p0001-001"].plain is None
    (missed,) = [issue for issue in document.issues if issue.check == "plain_versions"]
    assert missed.step == "assembly"
    record = pydelity.load("out").record
    assert record is not None
    assert record.status == "completed"


def test_a_right_to_left_document_follows_its_page_files_reading_order(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Units of a right-to-left document come in the order page extraction read them.

    Each page's right column reads first and its box lies right of the left
    column's, and no unit is moved by where its box sits. The sentence carried over
    to the next page is joined in reading order, and the chain request says the
    pages are written right to left.
    """

    right, left = [520, 100, 900, 300], [100, 100, 480, 300]
    pages = [
        page_answer(
            page_item(box=right, language="he", text="פרק ראשון"),
            page_item(box=left, language="he", text="המשפט מתחיל"),
        ),
        page_answer(
            page_item(box=right, language="he", text="וממשיך כאן."),
            page_item(box=left, language="he", text="סוף הפרק."),
        ),
    ]

    mock, document = assemble_pdf(
        pages,
        {
            0: continuing(
                piece("continue_text", "p0000-002", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-002": _text_chain("p0000-002", "p0001-001")},
        survey={
            "languages": ["he"],
            "writing_direction": {"default": "rtl", "ranges": []},
        },
    )

    assert [unit.id for unit in document.units] == [
        "u-p0000-001",
        "u-p0000-002",
        "u-p0001-002",
    ]
    unit = find_unit(document, "u-p0000-002")
    assert unit.text is not None
    assert (unit.text.text, unit.text.language) == ("המשפט מתחיל וממשיך כאן.", "he")
    assert [piece.item for piece in unit.pieces] == ["p0000-002", "p0001-001"]
    (joiner,) = _requests(mock, "joiner")
    assert "The survey found the page written right to left." in json.dumps(
        joiner.body, ensure_ascii=False
    )


def test_a_verifier_correction_failing_a_check_is_not_used_and_is_listed(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A correction that names content outside the chain keeps the joiner's answer.

    The verifier is asked again within the check retries, and its last correction
    still fails, so the joiner's answer is used, the record says the correction was
    not applied, and the verifier's problem is a review issue.
    """

    wrong = {
        "corrected": _text_chain("p0000-001", "p0009-001"),
        "passed": False,
        "problems": [{"description": "The join drops a word.", "ref": "p0001-001"}],
    }

    mock, document = assemble_pdf(
        _sentence(page_answer, page_item),
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        answer_verdicts={"joiner": wrong},
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        run={"advanced": {"assembly": {"verify": True}}},
    )

    reviews = [r for r in _requests(mock, "verifier") if r.reviews == "joiner"]
    assert len(reviews) == 3
    unit = find_unit(document, "u-p0000-001")
    assert unit.text is not None
    assert unit.text.text == "The first part carries on."
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert record.verification is not None
    assert (record.verification.passed, record.verification.correction_applied) == (
        False,
        False,
    )
    assert record.verification.correction_failures
    problems = [issue for issue in document.issues if issue.check == "verifier"]
    assert ["The join drops a word." in issue.message for issue in problems] == [True]


def test_a_verifier_correction_that_passes_every_check_is_used(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """The verifier's correction replaces the joiner's answer and fixes its problem.

    The joiner counts a header row that the verifier says is a body row. The
    corrected table has none, the record says the correction was applied, and the
    fixed problem is not a review issue.
    """

    pages = [
        page_answer(page_item("table", table=table([["Ana", "9"], ["Ben", "7"]]))),
        page_answer(page_item("table", table=table([["Cy", "8"]], header_rows=0))),
    ]

    def chain(header_rows: int) -> dict[str, object]:
        """Write the table's chain answer with this many header rows."""

        rows = ["p0000-001/r0", "p0000-001/r1", "p0001-001/r0"]
        return {
            "joined": True,
            "reason": "The table carries on.",
            "units": [
                {
                    "entries": None,
                    "item": None,
                    "kind": "table",
                    "table": {
                        "header_rows": header_rows,
                        "readings": [],
                        "rows": [{"cells": None, "source": row} for row in rows],
                    },
                    "text": None,
                }
            ],
        }

    verdict = {
        "corrected": chain(0),
        "passed": False,
        "problems": [{"description": "Ana's row is not a header.", "ref": None}],
    }

    _, document = assemble_pdf(
        pages,
        {0: continuing(piece("append_rows", "p0000-001", "p0001-001"))},
        answer_verdicts={"joiner": verdict},
        chain_answers={"u-p0000-001": chain(1)},
        run={"advanced": {"assembly": {"verify": True}}},
    )

    unit = find_unit(document, "u-p0000-001")
    assert unit.table is not None
    assert (unit.table.header_rows, len(unit.table.rows)) == (0, 3)
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert record.verification is not None
    assert (record.verification.passed, record.verification.correction_applied) == (
        False,
        True,
    )
    assert [issue for issue in document.issues if issue.check == "verifier"] == []


def test_a_verifier_problem_without_a_correction_is_listed_and_the_answer_kept(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A problem the verifier finds in a plain version, with no correction, is listed.

    The simplifier's answer is kept, the record says the verifier did not pass it,
    and the problem is a review issue on the item and page of the text it names.
    """

    pages = [
        page_answer(page_item(text="Read /f/ aloud.")),
        page_answer(page_item(text="Say it twice.")),
    ]
    verdict = {
        "corrected": None,
        "passed": False,
        "problems": [{"description": "The plain version drops a sound.", "ref": "t1"}],
    }

    mock, document = assemble_pdf(
        pages,
        answer_verdicts={"simplifier": verdict},
        plain_texts={"Read /f/ aloud.": "Read aloud."},
        run={"advanced": {"assembly": {"verify": True}}},
    )

    (simplifier,) = _requests(mock, "simplifier")
    assert _texts_sent(simplifier)[0] == ("t1", "Read /f/ aloud.")
    reviews = [r for r in _requests(mock, "verifier") if r.reviews == "simplifier"]
    assert len(reviews) == 1
    text = find_unit(document, "u-p0000-001").text
    assert text is not None
    assert text.plain == "Read aloud."
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "plain"
    ]
    assert record.verification is not None
    assert (record.verification.passed, record.verification.correction_applied) == (
        False,
        False,
    )
    (issue,) = [issue for issue in document.issues if issue.check == "verifier"]
    assert (issue.step, issue.page_index, issue.item_id) == ("assembly", 0, "p0000-001")
    assert "The plain version drops a sound." in issue.message
    assert document.assembly.verified


def test_an_outline_answer_cut_off_by_its_output_limit_stops_the_run_and_is_recorded(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """An outline answer that uses all 128,000 output tokens stops the run.

    The run raises an error that gives the limit and the settings to change, the
    streamed outline request is recorded once with its usage, and the run ends
    ``failed``. Requests go one at a time, so no other request is open when it stops.
    """

    mock = mock_providers(
        answers=[survey_answer()],
        outline_answers=[OUTPUT_LIMIT],
        page_answers={
            0: {
                "extractor": page_answer(
                    page_item(label="Heading", role="heading", text="Start"),
                    page_item(text="Text."),
                )
            }
        },
    )

    with pytest.raises(AssemblyError) as raised:
        pydelity.run(
            blank_pdf(1),
            config={
                "advanced": {"assembly": {"concurrent_requests": 1}},
                "output_dir": "out",
                "pause": False,
            },
        )

    assert str(raised.value) == (
        "Outline, outliner: the model used all 128,000 output tokens before "
        "finishing its answer. Raise advanced.assembly.max_output_tokens, or lower "
        "advanced.assembly.effort."
    )
    assert [request.streamed for request in _requests(mock, "outliner")] == [True]
    loaded = pydelity.load("out")
    assert [
        (line.step, line.input_tokens, line.output_tokens)
        for line in loaded.ledger
        if line.agent == "outliner"
    ] == [("assembly", DEFAULT_INPUT_TOKENS, DEFAULT_OUTPUT_TOKENS)]
    assert loaded.record is not None
    assert loaded.record.status == "failed"


def test_an_outline_lists_unmatched_contents_entries_and_left_out_headings(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """The outline answer's unmatched entries and left-out headings are kept and listed.

    The contents page lists a section no heading matches, and a heading is the year
    beside a title. Both stay in the outline as the answer gives them, and each is a
    review issue naming its page.
    """

    contents = page_item(
        "list",
        entries=[
            {"level": 1, "marker": None, "text": "Start ..... 1"},
            {"level": 1, "marker": None, "text": "Appendix ..... 9"},
        ],
        label="Contents",
        role="navigation",
    )
    pages = [
        page_answer(contents),
        page_answer(
            page_item(label="Heading", role="heading", text="Start"),
            page_item(label="Heading", role="heading", text="1965"),
            page_item(text="Some text."),
        ),
    ]
    outline = {
        "left_out": [{"reason": "A year beside the title.", "unit": "u-p0001-002"}],
        "nodes": [{"parent": None, "unit": "u-p0001-001"}],
        "unmatched": [{"reason": "No heading says Appendix.", "ref": "u-p0000-001.2"}],
    }

    mock, document = assemble_pdf(pages, outline_answers=[outline])

    assert len(_requests(mock, "outliner")) == 1
    assert [(node.unit, node.parent) for node in document.outline.nodes] == [
        ("u-p0001-001", None)
    ]
    assert [entry.ref for entry in document.outline.unmatched] == ["u-p0000-001.2"]
    assert [entry.unit for entry in document.outline.left_out] == ["u-p0001-002"]
    listed = {
        issue.check: issue
        for issue in document.issues
        if issue.check in {"contents_unmatched", "heading_left_out"}
    }
    assert listed["contents_unmatched"].page_index == 0
    assert "No heading says Appendix." in listed["contents_unmatched"].message
    assert listed["heading_left_out"].page_index == 1
    assert "A year beside the title." in listed["heading_left_out"].message


def test_an_outline_that_is_not_a_tree_is_sent_back_then_kept_and_listed(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """Two headings that are each other's parent fail the tree check every time.

    The outline is asked for three times, each retry carrying the failure, and the
    last answer is kept with its failure listed while the run completes.
    """

    pages = [
        page_answer(page_item(label="Heading", role="heading", text="One")),
        page_answer(page_item(label="Heading", role="heading", text="Two")),
    ]
    loop = {
        "left_out": [],
        "nodes": [
            {"parent": "u-p0001-001", "unit": "u-p0000-001"},
            {"parent": "u-p0000-001", "unit": "u-p0001-001"},
        ],
        "unmatched": [],
    }

    mock, document = assemble_pdf(pages, outline_answers=[loop])

    first, *retries = _requests(mock, "outliner")
    assert (len(retries), _feedback(first)) == (2, [])
    assert all(_feedback(request) for request in retries)
    assert len(document.outline.nodes) == 2
    assert any(issue.check == "tree" for issue in document.issues)
    record = pydelity.load("out").record
    assert record is not None
    assert record.status == "completed"


def test_assembly_instructions_reach_only_assembly_requests(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Assembly's instructions go to its joiner, simplifier and verifier, nowhere else.

    Page-break verification's instructions reach no assembly request.
    """

    mock, _ = assemble_pdf(
        _sentence(page_answer, page_item),
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        run={
            "advanced": {
                "assembly": {"instructions": "Keep each step whole.", "verify": True},
                "page_breaks": {"instructions": "Footnotes carry on."},
            }
        },
    )

    assembly_agents = {"joiner", "simplifier"}
    seen = set()
    for request in mock.requests:
        if request.route != "model":
            continue
        sent = json.dumps(request.body, ensure_ascii=False)
        if request.agent in assembly_agents or request.reviews in assembly_agents:
            assert "Keep each step whole." in sent
            assert "Footnotes carry on." not in sent
            seen.add(request.reviews or request.agent)
        else:
            assert "Keep each step whole." not in sent
    assert seen == assembly_agents


@pytest.mark.parametrize(
    ("openai_step", "assembly_provider"),
    [
        pytest.param("translation", "anthropic", id="assembly on Anthropic"),
        pytest.param("assembly", "openai", id="assembly on OpenAI"),
    ],
)
def test_every_request_but_page_breaks_streams_with_room_for_the_longest_answer(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    openai_step: str,
    assembly_provider: str,
) -> None:
    """Every request but page-break verification's streams with 128,000 output tokens.

    With every verifier on and a translation, each request of the survey, page
    extraction, assembly and its verifier, and translation streams, with 128,000
    output tokens and a one-hour read timeout, on either provider, and so do the
    domain schema's proposal and projection's request on Anthropic. Page-break
    verification sends whole requests with 32,000 output tokens and a 600-second
    timeout, and every request is recorded once.
    """

    joined = continuing(
        piece("continue_text", "p0000-002", "p0001-001", text_join="space"),
        reason="The verifier reads one sentence.",
    )
    openai = {"model": "openai:gpt-6.2-astra"}
    mock, document = assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text="Start"),
                page_item(text="The first part"),
            ),
            page_answer(page_item(text="carries on.")),
        ],
        {0: [_SEPARATE, joined]},
        chain_answers={"u-p0000-002": _text_chain("p0000-002", "p0001-001")},
        decision_answers={0: joined | {"reason": "One sentence."}},
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": "u-p0000-001"}],
                "unmatched": [],
            }
        ],
        run={
            "advanced": {
                "assembly": {"verify": True}
                | (openai if openai_step == "assembly" else {}),
                "page_breaks": {"verify": True},
                "translation": openai if openai_step == "translation" else {},
            },
            "translate_to": "fr",
        },
    )

    sent = [request for request in mock.requests if request.route == "model"]
    projection = [request for request in sent if request.agent == "projector"]
    sent = [request for request in sent if request.agent != "projector"]
    earlier = [request for request in sent if request.target is None]
    breaks = [request for request in earlier if request.agent is None]
    earlier = [request for request in earlier if request.agent is not None]
    schema = [request for request in sent if request.target == "proposal"]
    assembly = [
        request
        for request in sent
        if request.target not in (None, "proposal")
        and request.provider == assembly_provider
    ]
    translation = [
        request
        for request in sent
        if request.target not in (None, "proposal")
        and request.provider != assembly_provider
    ]
    assert (
        len(breaks),
        len(earlier),
        len(assembly),
        len(translation),
        len(schema),
        len(projection),
    ) == (2, 3, 8, 2, 1, 1)
    assert {str(request.agent) for request in earlier} == {"extractor", "surveyor"}
    assert {request.provider for request in projection} == {"anthropic"}
    assert _limits(earlier) == {(True, 128_000, 3_600.0)}
    assert _limits(assembly) == {(True, 128_000, 3_600.0)}
    assert _limits(translation) == {(True, 128_000, 3_600.0)}
    assert _limits(schema) == {(True, 128_000, 3_600.0)}
    assert _limits(projection) == {(True, 128_000, 3_600.0)}
    assert _limits(breaks) == {(False, 32_000, 600.0)}
    ledger = pydelity.load("out").ledger
    assert Counter(line.step for line in ledger) == {
        "assembly": 8,
        "extraction": 2,
        "page_breaks": 2,
        "projection": 1,
        "schema": 1,
        "survey": 1,
        "translation": 2,
    }
    assert {(line.input_tokens, line.output_tokens) for line in ledger} == {
        (DEFAULT_INPUT_TOKENS, DEFAULT_OUTPUT_TOKENS)
    }
    assert len(document.decisions) == 1
    assert [node.unit for node in document.outline.nodes] == ["u-p0000-001"]
    (text,) = [unit.text for unit in document.units if unit.id == "u-p0000-002"]
    assert text is not None
    assert (text.text, text.translation) == (
        "The first part carries on.",
        "[fr] The first part carries on.",
    )


def test_caption_links_and_level_changes_run_end_to_end_on_a_gemini_model(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A caption link and a level change go through every step on a Gemini model.

    The first page ends with a caption that page extraction flags as naming a figure
    on the next page, which opens with two charts. The second page ends with a list
    entry leading in to a sub-list, which opens the third page at level 0. With
    page-break verification checked, the two judgments of each break differ, so
    each break gets a decision: the first links the caption to the first chart, and
    the second gives a level change of 1. Every request goes to Gemini. The page
    file keeps the flag, the decisions keep the link and the level change, the
    caption's unit names the chart's unit, and the sub-list sits one level in.
    """

    def figure(description: str) -> dict[str, object]:
        """Write a chart of the second page."""

        return page_item(
            "figure",
            figure={
                "cell": None,
                "description": description,
                "description_language": "en",
                "text": None,
            },
            label="Figure",
            language=None,
            text=None,
        )

    def link(chart: str) -> dict[str, object]:
        """Write a verdict that links the caption to one chart."""

        return _SEPARATE | {
            "caption_links": [{"caption": "p0000-003", "items": [chart]}],
            "reason": "The caption names a chart on the next page.",
        }

    def entry(level_change: int) -> dict[str, object]:
        """Write a verdict that the list goes on with a new entry."""

        return continuing(
            piece("new_entry", "p0001-003", "p0002-001", level_change=level_change)
        )

    pages = [
        page_answer(
            page_item(label="Heading", role="heading", text="Outlook"),
            page_item(text="Growth picks up next year."),
            page_item(
                caption_of_page="after",
                label="other",
                role="caption",
                text="Figure 2: Growth projections",
            ),
        ),
        page_answer(
            figure("A line chart of growth by country."),
            figure("A bar chart of revenue by year."),
            page_item(
                "list",
                entries=[
                    {"level": 0, "marker": "9.", "text": "Raise revenue."},
                    {"level": 0, "marker": "10.", "text": "The paper aims to:"},
                ],
            ),
        ),
        page_answer(
            page_item(
                "list",
                entries=[
                    {"level": 0, "marker": "i.", "text": "cut waste;"},
                    {"level": 0, "marker": "ii.", "text": "pay arrears."},
                ],
            )
        ),
    ]
    chain = {
        "joined": True,
        "reason": "The list carries on.",
        "units": [
            {
                "entries": [
                    {"separator": None, "sources": [source]}
                    for source in (
                        "p0001-003.1",
                        "p0001-003.2",
                        "p0002-001.1",
                        "p0002-001.2",
                    )
                ],
                "item": None,
                "kind": "list",
                "table": None,
                "text": None,
            }
        ],
    }

    mock, document = assemble_pdf(
        pages,
        {0: [link("p0001-001"), link("p0001-002")], 1: [entry(0), entry(1)]},
        chain_answers={"u-p0001-003": chain},
        decision_answers={0: link("p0001-001"), 1: entry(1)},
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": "u-p0000-001"}],
                "unmatched": [],
            }
        ],
        run={
            "advanced": {"page_breaks": {"verify": True}},
            "model": "google:gemini-4-neon",
        },
    )

    assert {
        request.provider for request in mock.requests if request.route == "model"
    } == {"google"}
    page = json.loads(Path("out/pages/0000.json").read_text("utf-8"))
    assert [item.get("caption_of_page") for item in page["items"]] == [
        None,
        None,
        "after",
    ]
    assert [
        (
            decision.earlier_page_index,
            [link.model_dump() for link in decision.verdict.caption_links],
            [piece.level_change for piece in decision.verdict.pieces],
        )
        for decision in document.decisions
    ] == [
        (0, [{"caption": "p0000-003", "items": ["p0001-001"]}], []),
        (1, [], [1]),
    ]
    assert find_unit(document, "u-p0000-003").caption_of == ["u-p0001-001"]
    assert find_unit(document, "u-p0001-002").caption_of is None
    unit = find_unit(document, "u-p0001-003")
    assert unit.entries is not None
    assert [(entry.level, entry.marker, entry.text.text) for entry in unit.entries] == [
        (0, "9.", "Raise revenue."),
        (0, "10.", "The paper aims to:"),
        (1, "i.", "cut waste;"),
        (1, "ii.", "pay arrears."),
    ]
    (joiner,) = _requests(mock, "joiner")
    contents = joiner.body["contents"]
    assert isinstance(contents, list)
    assert any(
        '"level_change": 1' in part.get("text", "")
        for content in contents
        for part in content["parts"]
    )
    assert document.issues == []


def test_every_text_gets_one_plain_version_and_a_null_answer_gives_a_copy(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """Joined text, table cells and page furniture each get a plain version.

    The sentence joined across the break is sent once, as one text, and its plain
    version sits beside the joined text, which is unchanged. A cell and the running
    header get theirs, and each text the answer gives ``null`` gets a plain version
    equal to it.
    """

    pages = [
        page_answer(
            page_item(label="Page furniture", role="artifact", text="Sounds /a/, /f/"),
            page_item("table", table=table([["Sound", "Word"], ["/a/", "cat"]])),
            page_item(text="Say /f/ for"),
        ),
        page_answer(page_item(text="fun.")),
    ]

    mock, document = assemble_pdf(
        pages,
        {
            0: continuing(
                piece("continue_text", "p0000-003", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-003": _text_chain("p0000-003", "p0001-001")},
        plain_texts={
            "/a/": "a",
            "Say /f/ for fun.": "Say f for fun.",
            "Sounds /a/, /f/": "Sounds a, f",
        },
    )

    # Every text goes once, in reading order: the header, the cells, the sentence.
    assert [
        text
        for request in _requests(mock, "simplifier")
        for _, text in _texts_sent(request)
    ] == ["Sounds /a/, /f/", "Sound", "Word", "/a/", "cat", "Say /f/ for fun."]
    joined = find_unit(document, "u-p0000-003").text
    assert joined is not None
    assert (joined.text, joined.plain) == ("Say /f/ for fun.", "Say f for fun.")
    grid = find_unit(document, "u-p0000-002").table
    assert grid is not None
    assert [
        [
            None if cell.text is None else (cell.text.text, cell.text.plain)
            for cell in row
        ]
        for row in grid.rows
    ] == [[("Sound", "Sound"), ("Word", "Word")], [("/a/", "a"), ("cat", "cat")]]
    (header,) = document.furniture
    assert header.text is not None
    assert (header.text.text, header.text.plain) == ("Sounds /a/, /f/", "Sounds a, f")


def test_keep_page_furniture_places_page_furniture_in_the_reading_flow(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """With ``keep_page_furniture`` on, furniture sits where page extraction put it.

    Each header and page number is its own unit in the reading flow, placed by its
    page and its place in the page's reading order, around the sentence joined
    across the break, and nothing is left outside the flow.
    """

    _, document = assemble_pdf(
        _furnished(page_answer, page_item),
        {
            0: continuing(
                piece("continue_text", "p0000-002", "p0001-002", text_join="space")
            )
        },
        chain_answers={"u-p0000-002": _text_chain("p0000-002", "p0001-002")},
        run={"advanced": {"assembly": {"keep_page_furniture": True}}},
    )

    assert [(unit.id, unit.role) for unit in document.units] == [
        ("u-p0000-001", "artifact"),
        ("u-p0000-002", "body"),
        ("u-p0000-003", "artifact"),
        ("u-p0001-001", "artifact"),
        ("u-p0001-003", "artifact"),
    ]
    assert document.furniture == []
    joined = find_unit(document, "u-p0000-002")
    assert joined.text is not None
    assert (joined.joined, joined.text.text) == (True, "The story goes on.")


def test_max_cost_sets_aside_the_full_output_limit_of_each_assembly_request(  # noqa: PLR0913, PLR0917 - fixtures
    blank_pdf: Callable[..., Path],
    continuing: Callable[..., dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """An assembly request is not sent when 128,000 output tokens could pass max_cost.

    Three runs survey, extract and verify the break. The fourth allows $1 more than
    the folder has spent, which covers assembly's expected cost but not a request
    that uses all 128,000 output tokens on ``anthropic:claude-opus-5-5``. It warns,
    stops before sending anything and records the request's check.
    """

    pages = _sentence(page_answer, page_item)
    mock = mock_providers(
        answers=[survey_answer()],
        break_answers={
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        page_answers={index: {"extractor": page} for index, page in enumerate(pages)},
    )
    pdf = blank_pdf(2)
    for _ in range(3):
        pydelity.run(pdf, config={"output_dir": "out"})
    paused = pydelity.load("out").record
    assert paused is not None
    spent = paused.cost.output_folder_usd
    sent = len(mock.requests)

    with (
        pytest.warns(PydelityWarning, match="could go over max_cost"),
        pytest.raises(BudgetExceededError),
    ):
        pydelity.run(pdf, config={"max_cost": spent + 1, "output_dir": "out"})

    assert len(mock.requests) == sent
    record = pydelity.load("out").record
    assert record is not None
    (warning,) = [each for each in record.warnings if each.code == "max_cost_exceeded"]
    assert warning.details["check"] == "request"
    set_aside = Decimal(str(warning.details["projected_usd"])) - Decimal(
        str(warning.details["spent_usd"])
    )
    longest = price_usage(
        input_tokens=0,
        model="anthropic:claude-opus-5-5",
        output_tokens=128_000,
        overrides={},
    )
    assert longest is not None
    assert set_aside >= longest


def test_page_furniture_stays_outside_the_reading_flow_by_default(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Running headers and page numbers go to ``furniture`` with their page and box.

    The sentence joined across the break is the only unit in the flow, its chain
    request sends no furniture, and every item of every page file is in exactly one
    unit, in the flow or outside it.
    """

    mock, document = assemble_pdf(
        _furnished(page_answer, page_item),
        {
            0: continuing(
                piece("continue_text", "p0000-002", "p0001-002", text_join="space")
            )
        },
        chain_answers={"u-p0000-002": _text_chain("p0000-002", "p0001-002")},
    )

    assert [unit.id for unit in document.units] == ["u-p0000-002"]
    joined = find_unit(document, "u-p0000-002")
    assert joined.text is not None
    assert joined.text.text == "The story goes on."
    assert [
        (unit.id, unit.pages, None if unit.text is None else unit.text.text)
        for unit in document.furniture
    ] == [
        ("u-p0000-001", [0], "Chapter one"),
        ("u-p0000-003", [0], "1"),
        ("u-p0001-001", [1], "Chapter one"),
        ("u-p0001-003", [1], "2"),
    ]
    (joiner,) = _requests(mock, "joiner")
    assert "Chapter one" not in json.dumps(joiner.body, ensure_ascii=False)
    boxes = {
        (page.page_index, item.id): item.bbox
        for page in pydelity.load("out").pages
        for item in page.items
    }
    placed = [
        (each.page_index, each.item)
        for unit in [*document.units, *document.furniture]
        for each in unit.pieces
    ]
    assert sorted(placed) == sorted(boxes)
    assert document.left_out == []
    assert all(
        each.bbox == boxes[each.page_index, each.item]
        for unit in document.furniture
        for each in unit.pieces
    )


def test_rotated_pages_are_shown_upright_to_the_joiner_and_the_arbiter(  # noqa: PLR0913, PLR0917 - fixtures
    blank_pdf: Callable[..., Path],
    continuing: Callable[..., dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """Pages turned by their rotation attribute or by the survey are sent upright.

    The first page's rotation attribute is 90, and the second page's content lies
    sideways on a page whose attribute is 0. The chain and decision requests show
    each page as page-break verification showed it, the second one turned 90
    degrees clockwise, and say so.
    """

    pdf = blank_pdf(2, rotations=[90])
    # A dark box in one corner makes each turn of a page give a different image.
    with pymupdf.open(pdf) as opened:
        for page in opened:
            page.draw_rect(pymupdf.Rect(36, 36, 216, 108), fill=(0, 0, 0))
        opened.saveIncr()
    joined = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="space")
    )
    mock = mock_providers(
        answers=[
            survey_answer(
                rotation=[{"degrees": 90, "first_page_index": 1, "last_page_index": 1}]
            )
        ],
        break_answers={0: [_SEPARATE, joined]},
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        decision_answers={0: joined},
        page_answers={
            index: {"extractor": page}
            for index, page in enumerate(_sentence(page_answer, page_item))
        },
    )

    pydelity.run(
        pdf,
        config={
            "advanced": {"page_breaks": {"verify": True}},
            "output_dir": "out",
            "pause": False,
        },
    )

    upright = _renders(pdf, rotations=[0, 90])
    assert upright[1] != _renders(pdf, rotations=[0, 0])[1]
    judge = next(request for request in mock.requests if request.break_index == 0)
    (joiner,) = _requests(mock, "joiner")
    (arbiter,) = _requests(mock, "arbiter")
    turned = "The image was turned 90 degrees clockwise to show the page upright."
    for request in (judge, joiner, arbiter):
        assert _images(request) == upright
        assert turned in json.dumps(request.body, ensure_ascii=False)


def test_the_assembly_model_and_effort_settings_choose_its_model(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """``advanced.assembly.model`` sends assembly's requests alone to that model.

    Every other step keeps the default model, and assembly's requests carry the
    effort its setting gives.
    """

    model = "openai:gpt-6.2-astra"

    mock, document = assemble_pdf(
        _sentence(page_answer, page_item),
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        run={"advanced": {"assembly": {"effort": "low", "model": model}}},
    )

    ledger = pydelity.load("out").ledger
    assert {
        (line.provider, line.model) for line in ledger if line.step == "assembly"
    } == {("openai", "gpt-6.2-astra")}
    assert {
        (line.provider, line.model) for line in ledger if line.step != "assembly"
    } == {("anthropic", "claude-opus-5-5")}
    joiner = _requests(mock, "joiner")
    assert [request.provider for request in joiner] == ["openai"]
    assert '"effort": "low"' in json.dumps(joiner[0].body)
    assert document.assembly.inputs.model == model


def test_the_estimate_leaves_out_assembly_until_a_verdict_beside_an_empty_page_exists(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """With the pause on, a verdict written without a request still ends the run.

    The second page has no content items, so page-break verification writes the
    break's verdict with no request. Before it does, the estimate stops at
    page-break verification and leaves out assembly and translation, since the next
    run pauses after writing that verdict, which it does with no request. Once the
    verdict exists, the estimate covers assembly and translation and leaves out the
    domain schema, since the run pauses after translation's new translations.
    """

    mock = mock_providers(
        answers=[survey_answer()],
        page_answers={
            0: {"extractor": page_answer(page_item(text="The only line."))},
            1: {"extractor": page_answer()},
        },
    )
    pdf = blank_pdf(2)
    for _ in range(2):
        pydelity.run(pdf, output_dir="out", translate_to="fr")
    sent = len(mock.requests)

    before = pydelity.estimate(pdf, output_dir="out", translate_to="fr")
    paused = pydelity.run(pdf, output_dir="out", translate_to="fr")
    after = pydelity.estimate(pdf, output_dir="out", translate_to="fr")

    assert [step.name for step in before.steps] == [
        "survey",
        "extraction",
        "page_breaks",
    ]
    assert paused.record is not None
    assert paused.record.status == "paused"
    assert [
        (step.name, step.status, step.requests) for step in paused.record.steps[2:]
    ] == [
        ("page_breaks", "completed", 0),
        ("assembly", "skipped", 0),
        ("translation", "skipped", 0),
        ("schema", "skipped", 0),
        ("projection", "skipped", 0),
    ]
    assert len(mock.requests) == sent
    assert [step.name for step in after.steps] == [
        "survey",
        "extraction",
        "page_breaks",
        "assembly",
        "translation",
    ]


def test_the_outline_request_carries_the_pdf_headings_contents_and_bookmarks(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """The outliner sees the whole PDF, the heading units, contents pages and bookmarks.

    The PDF goes as the survey sends it, and the request's text lists each heading
    unit and contents-page unit by ID and the PDF's bookmark.
    """

    pdf = blank_pdf(2)
    with pymupdf.open(pdf) as document:
        document.set_toc([[1, "Bookmarked start", 2]])
        document.saveIncr()
    labels = [
        {
            "description": "Text.",
            "kinds": ["list", "text"],
            "name": "Body",
            "role": "body",
        },
        {
            "description": "Titles.",
            "kinds": ["text"],
            "name": "Heading",
            "role": "heading",
        },
        {
            "description": "Contents.",
            "kinds": ["list"],
            "name": "Contents",
            "role": "navigation",
        },
    ]
    contents = page_item(
        "list",
        entries=[{"level": 1, "marker": None, "text": "Getting started ..... 2"}],
        label="Contents",
        role="navigation",
    )
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0001-001"}],
        "unmatched": [],
    }
    mock = mock_providers(
        answers=[survey_answer(labels=labels)],
        break_answers={
            0: {
                "caption_links": [],
                "containers": [],
                "continues": False,
                "mismatched_boxes": [],
                "pieces": [],
                "reason": "Two pages.",
            }
        },
        outline_answers=[outline],
        page_answers={
            0: {"extractor": page_answer(contents)},
            1: {
                "extractor": page_answer(
                    page_item(label="Heading", role="heading", text="Getting started")
                )
            },
        },
    )

    pydelity.run(pdf, output_dir="out", pause=False)

    (outliner,) = _requests(mock, "outliner")
    (surveyor,) = _requests(mock, "surveyor")
    sent = json.dumps(outliner.body, ensure_ascii=False)
    messages = surveyor.body["messages"]
    assert isinstance(messages, list)
    attachment = [
        part for part in messages[0]["content"] if part.get("type") == "document"
    ]
    assert attachment
    assert json.dumps(attachment[0]["source"]) in sent
    assert "u-p0001-001" in sent
    assert "u-p0000-001" in sent
    assert "Getting started" in sent
    assert "Bookmarked start" in sent


def test_both_outline_forms_keep_a_section_title_that_names_its_table() -> None:
    """Both forms of the outline request keep a section's title in the outline.

    The PDF form and the text form each say that a heading unit titling a section
    goes in nodes, even when its section holds only the table or figure it names,
    and that only the title of a table or figure inside a section is left out.
    """

    for as_text in (False, True):
        instructions = outliner_instructions(None, as_text=as_text)
        left_out = instructions[instructions.index("Left out.") :]
        left_out = left_out[: left_out.index("\n\n")]
        assert left_out == (
            "Left out. List in left_out, with a reason, each heading unit that heads "
            "no section of the document, such as the title of a box, or the title of "
            "a table or figure inside a section. A heading unit that titles a section "
            "of the document goes in nodes, even when all its section holds is the "
            "one table or figure it names. Every heading unit goes in nodes or in "
            "left_out, once."
        ), as_text


def test_styles_and_fills_stay_on_their_characters_through_joins_and_plain_versions(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """With ``styles`` on, ``document.json`` keeps each source's runs and fills.

    A text joined across the break with a space keeps the bold red word from the
    first page and the italic word from the second, each on the same characters. A
    table cell and the box around the table keep their fills. The plain-version
    request shows each styled text's stretches, and each plain version carries the
    runs its answer gives, inside its own text, or the text's runs when the answer
    leaves the text unchanged (``t2`` to ``t5``: the four cells).
    """

    grid: dict[str, Any] = table([["Sign", "Action"], ["Fast breathing", "Give ORS"]])
    grid["rows"][1][0]["fill"] = "#F4B6C2"
    grid["rows"][1][1]["styles"] = [style_piece("Give "), style_piece("ORS", bold=True)]
    first: dict[str, Any] = page_answer(
        page_item(
            styles=[
                style_piece("Refer "),
                style_piece("URGENTLY", bold=True, color="#C00000"),
                style_piece(" to"),
            ],
            text="Refer URGENTLY to",
        ),
        page_item("table", container="c1", table=grid),
        containers=[("c1", "Body")],
    )
    first["containers"][0]["fill"] = "#FFFF00"
    second = page_answer(
        page_item(
            styles=[style_piece("hospital "), style_piece("now", italic=True)],
            text="hospital now",
        )
    )
    plain = {
        "texts": [
            {
                "id": "t1",
                "plain": "Go to hospital NOW",
                "plain_styles": [
                    style_piece("Go to hospital "),
                    style_piece("NOW", bold=True),
                ],
            },
            *(
                {"id": f"t{number}", "plain": None, "plain_styles": None}
                for number in range(2, 6)
            ),
        ]
    }

    mock, document = assemble_pdf(
        [first, second],
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        plain_answers=[plain],
        run={"styles": True},
    )

    (request,) = _requests(mock, "simplifier")
    messages = request.body["messages"]
    assert isinstance(messages, list)
    sent = "".join(
        part["text"] for part in messages[0]["content"] if part["type"] == "text"
    )
    assert '"styles": [{"text": "URGENTLY", "bold": true, "color": "#c00000"}' in sent
    joined = find_unit(document, "u-p0000-001").text
    assert joined is not None
    assert joined.text == "Refer URGENTLY to hospital now"
    assert [
        (joined.text[run.start : run.end], run.bold, run.italic, run.color)
        for run in joined.styles
    ] == [("URGENTLY", True, False, "#c00000"), ("now", False, True, None)]
    assert joined.plain == "Go to hospital NOW"
    assert [
        (joined.plain[run.start : run.end], run.bold) for run in joined.plain_styles
    ] == [("NOW", True)]
    unit = find_unit(document, "u-p0000-002")
    assert unit.table is not None
    breathing, ors = unit.table.rows[1]
    assert (breathing.fill, unit.table.rows[0][0].fill) == ("#f4b6c2", None)
    assert ors.text is not None
    assert [
        (ors.text.text[run.start : run.end], run.bold) for run in ors.text.styles
    ] == [("ORS", True)]
    assert ors.text.plain_styles == ors.text.styles
    (box,) = document.containers
    assert (box.id, box.fill) == (unit.container, "#ffff00")


def test_turning_plain_text_off_and_on_asks_only_for_texts_without_one(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Plain versions are asked for only while ``plain_text`` is on, and only once.

    The first run, with it off, asks for none. Turning it on asks for the joined
    sentence's plain version alone and reuses the chain's answer. Turning it off
    again keeps that plain version with no request, and turning it on once more
    reuses it.
    """

    pages = [
        page_answer(page_item(text="Read /f/")),
        page_answer(page_item(text="aloud.")),
    ]
    mock, document = assemble_pdf(
        pages,
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        plain_texts={"Read /f/ aloud.": "Read f aloud."},
        run={"plain_text": False},
    )

    def rerun(*, plain_text: bool) -> tuple[list[str | None], str | None]:
        """Run again with ``plain_text`` set.

        Returns the agents of the run's model requests and the sentence's plain
        version.
        """

        sent = len(mock.requests)
        result = pydelity.run(
            Path("blank.pdf"),
            config={"output_dir": "out", "pause": False, "plain_text": plain_text},
        )
        assert result.document is not None
        text = find_unit(result.document, "u-p0000-001").text
        assert text is not None
        assert text.text == "Read /f/ aloud."
        agents: list[str | None] = [
            r.agent for r in mock.requests[sent:] if r.route == "model"
        ]
        return agents, text.plain

    assert _requests(mock, "simplifier") == []
    first = find_unit(document, "u-p0000-001").text
    assert first is not None
    assert first.plain is None
    assert rerun(plain_text=True) == (["simplifier"], "Read f aloud.")
    assert rerun(plain_text=False) == ([], "Read f aloud.")
    assert rerun(plain_text=True) == ([], "Read f aloud.")
