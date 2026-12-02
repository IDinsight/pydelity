"""Tests for joining what crosses pages: chains, the verdicts' joins and repeats.

Each test runs every step on a small PDF of blank pages against the stand-in, with
page answers and verdicts written for it, and a chain answer for each chain the
verdicts link. The chain answer names page content only by reference, so the text in
``document.json`` is what code copied from the page files and joined as the verdicts
say.
"""

# Standard Library
from collections.abc import Callable, Sequence

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.assembling.schemas import DocumentFile, Unit
from tests.fixtures.mock_providers import MockProviders, RecordedRequest


def _cell(
    *sources: str,
    col_span: int = 1,
    figures: Sequence[str] = (),
    separator: str | None = None,
) -> dict[str, object]:
    """Write one cell of a table row in a chain answer.

    Parameters
    ----------
    *sources
        The references whose text the cell joins, in order.
    col_span
        How many columns the cell spans.
    figures
        The figure items the cell shows.
    separator
        What goes between neighboring sources that no verdict joins.

    Returns
    -------
    dict[str, object]
        The cell, spanning one row.
    """

    return {
        "col_span": col_span,
        "figures": list(figures),
        "row_span": 1,
        "separator": separator,
        "sources": list(sources),
    }


def _chain(*units: dict[str, object]) -> dict[str, object]:
    """Write a chain answer that joins the chain into these units.

    Parameters
    ----------
    *units
        The joined units in reading order, each from `_table_unit` or `_text_unit`.

    Returns
    -------
    dict[str, object]
        The answer.
    """

    return {
        "joined": True,
        "reason": "The content carries on across the break.",
        "units": list(units),
    }


def _request_texts(request: RecordedRequest) -> list[str]:
    """List every string a model request's body holds, in order.

    Parameters
    ----------
    request
        The request.

    Returns
    -------
    list[str]
        The strings, its text parts among them.
    """

    found: list[str] = []
    waiting: list[object] = [request.body]
    while waiting:
        value = waiting.pop(0)
        if isinstance(value, str):
            found.append(value)
        elif isinstance(value, dict):
            waiting[:0] = list(value.values())
        elif isinstance(value, list):
            waiting[:0] = value
    return found


def _rows(document: DocumentFile, unit_id: str) -> list[list[str | None]]:
    """Give the text of each cell of a table unit, row by row.

    Parameters
    ----------
    document
        The document.
    unit_id
        The table unit's ID.

    Returns
    -------
    list[list[str | None]]
        Each row's cell texts, ``None`` for a cell without text.
    """

    (unit,) = [each for each in document.units if each.id == unit_id]
    assert unit.table is not None
    return [
        [None if one.text is None else one.text.text for one in row]
        for row in unit.table.rows
    ]


def _split_row_pages(
    later_first_row: Sequence[str],
    *,
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> list[dict[str, object]]:
    """Write two pages whose table the break splits in its last row.

    Parameters
    ----------
    later_first_row
        The cell texts of the later table's first row, the one the break splits.
    page_answer
        The `page_answer` fixture.
    page_item
        The `page_item` fixture.
    table
        The `table` fixture.

    Returns
    -------
    list[dict[str, object]]
        The page answers. The earlier page's table has a header row and the rows
        ``Pens, Blue`` and ``Paper, A4``. The later page's table has no header row,
        and ``Ink, Black`` follows its first row.
    """

    return [
        page_answer(
            page_item(
                "table",
                table=table([["Item", "Notes"], ["Pens", "Blue"], ["Paper", "A4"]]),
            )
        ),
        page_answer(
            page_item(
                "table",
                table=table([list(later_first_row), ["Ink", "Black"]], header_rows=0),
            )
        ),
    ]


def _table_unit(rows: Sequence[dict[str, object]], *, header_rows: int = 1) -> dict:
    """Write a table unit of a chain answer.

    Parameters
    ----------
    rows
        The rows, each a row reference as ``{"source": ...}`` or cells as
        ``{"cells": [...]}``.
    header_rows
        How many rows at the top are header rows.

    Returns
    -------
    dict
        The unit.
    """

    return {
        "entries": None,
        "item": None,
        "kind": "table",
        "table": {
            "header_rows": header_rows,
            "rows": [{"cells": None, "source": None} | row for row in rows],
        },
        "text": None,
    }


def _text_unit(*sources: str) -> dict[str, object]:
    """Write a text unit of a chain answer that joins these items' text.

    Parameters
    ----------
    *sources
        The items, in order.

    Returns
    -------
    dict[str, object]
        The unit, with no separator of its own.
    """

    return {
        "entries": None,
        "item": None,
        "kind": "text",
        "table": None,
        "text": {"separator": None, "sources": list(sources)},
    }


def test_a_box_given_as_a_table_and_a_container_joins_into_one_table(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A box extracted as a table on one page and a container on the next is one unit.

    The verdict records the box in its two forms and no piece joins its content, so
    the table and the text inside the container form one chain. The answer puts the
    container's text in a new row of the table, and the document holds one table
    unit with every piece.
    """

    pages = [
        page_answer(
            page_item(
                "table", table=table([["Before you start"], ["Bring your ID card."]])
            )
        ),
        page_answer(
            page_item(container="b1", text="Bring a pen as well."),
            containers=[("b1", "Box")],
        ),
    ]
    verdict = {
        "containers": [],
        "continues": False,
        "mismatched_boxes": [{"earlier": "p0000-001", "later": "p0001-c01"}],
        "pieces": [],
        "reason": "The box carries on, drawn as a table and then as a frame.",
    }
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {"source": "p0000-001/r1"},
                {"cells": [_cell("p0001-001")]},
            ]
        )
    )

    mock, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert (joined.kind, joined.joined, joined.pages) == ("table", True, [0, 1])
    assert _rows(document, "u-p0000-001") == [
        ["Before you start"],
        ["Bring your ID card."],
        ["Bring a pen as well."],
    ]
    assert [
        (source.page_index, source.item, source.row, source.cell)
        for source in joined.table.rows[2][0].sources
    ] == [(1, "p0001-001", None, None)]
    assert [(one.page_index, one.item) for one in joined.pieces] == [
        (0, "p0000-001"),
        (1, "p0001-001"),
    ]
    assert [unit.id for unit in document.units] == ["u-p0000-001"]
    assert [
        request.target for request in mock.requests if request.agent == "joiner"
    ] == ["u-p0000-001"]


def test_a_container_across_a_break_becomes_one_container_holding_every_item(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A box that carries on is one container, and each item inside it names it.

    The text inside the box carries on across the break and joins into one unit. The
    later page's box also holds a new paragraph. Both units sit in the one document
    container, which lists the page container of each page.
    """

    pages = [
        page_answer(
            page_item(container="b1", text="Keep this form"),
            containers=[("b1", "Box")],
        ),
        page_answer(
            page_item(container="b1", text="for your records."),
            page_item(container="b1", text="Ask us if anything is unclear."),
            containers=[("b1", "Box")],
        ),
    ]
    verdict = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="space"),
        containers=[{"earlier": "p0000-c01", "later": "p0001-c01"}],
    )
    chain = _chain(_text_unit("p0000-001", "p0001-001"))

    _, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    assert [
        (
            container.id,
            container.label,
            container.container,
            container.pages,
            [(one.page_index, one.container) for one in container.pieces],
        )
        for container in document.containers
    ] == [("c-p0000-c01", "Box", None, [0, 1], [(0, "p0000-c01"), (1, "p0001-c01")])]
    assert [(unit.id, unit.container) for unit in document.units] == [
        ("u-p0000-001", "c-p0000-c01"),
        ("u-p0001-002", "c-p0000-c01"),
    ]
    joined = find_unit(document, "u-p0000-001")
    assert joined.text is not None
    assert joined.text.text == "Keep this form for your records."
    assert [(one.page_index, one.container) for one in joined.pieces] == [
        (0, "p0000-c01"),
        (1, "p0001-c01"),
    ]


def test_a_continuation_marker_stays_as_printed_and_is_recorded_with_its_unit(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A marker on a piece with new content stays in the text and is recorded.

    The later page's text starts with "(contd)" and goes on with new words. The
    joined text keeps the marker as printed, nothing is left out, and the document
    records the marker with its page, item, break and the unit that holds it.
    """

    pages = [
        page_answer(page_item(text="Send the form to the office")),
        page_answer(page_item(text="(contd) before the end of May.")),
    ]
    marker = {"cell": None, "item": "p0001-001", "row": None, "text": "(contd)"}
    verdict = continuing(
        piece(
            "continue_text",
            "p0000-001",
            "p0001-001",
            markers=[marker],
            text_join="space",
        )
    )
    chain = _chain(_text_unit("p0000-001", "p0001-001"))

    _, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    joined = find_unit(document, "u-p0000-001")
    assert joined.text is not None
    assert (
        joined.text.text == "Send the form to the office (contd) before the end of May."
    )
    assert [
        (
            record.page_index,
            record.item,
            record.row,
            record.cell,
            record.text,
            record.earlier_page_index,
            record.unit,
        )
        for record in document.markers
    ] == [(1, "p0001-001", None, None, "(contd)", 0, "u-p0000-001")]
    assert document.left_out == []


def test_a_figure_after_a_table_is_shown_in_a_cell_and_stays_its_own_unit(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A figure right after a table's continuation is offered, and a cell links it.

    The joiner request lists the figure under the figures offered on its page, and
    none on the other page. The answer shows it in the last row's second cell, which
    names the figure's unit, and the figure stays a unit of its own in the flow.
    """

    pages = [
        page_answer(
            page_item("table", table=table([["Part", "Shape"], ["Lid", "Round"]]))
        ),
        page_answer(
            page_item("table", table=table([["Base", "Square"]], header_rows=0)),
            page_item(
                "figure",
                figure={
                    "description": "A square base.",
                    "description_language": "en",
                    "text": None,
                },
                label="Figure",
            ),
        ),
    ]
    verdict = continuing(
        piece("append_rows", "p0000-001", "p0001-001", repeated_header_rows=0)
    )
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {"source": "p0000-001/r1"},
                {
                    "cells": [
                        _cell("p0001-001/r0/c0"),
                        _cell("p0001-001/r0/c1", figures=["p0001-002"]),
                    ]
                },
            ]
        )
    )

    mock, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    (request,) = [one for one in mock.requests if one.agent == "joiner"]
    heading = "Figures offered to the chain on this page, one per line:\n"
    offered = [
        text.split(heading)[1] for text in _request_texts(request) if heading in text
    ]
    assert len(offered) == 2
    assert offered[0] == "none"
    assert "p0001-002" in offered[1]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert _rows(document, "u-p0000-001") == [
        ["Part", "Shape"],
        ["Lid", "Round"],
        ["Base", "Square"],
    ]
    assert [[one.figures for one in row] for row in joined.table.rows] == [
        [[], []],
        [[], []],
        [[], ["u-p0001-002"]],
    ]
    assert [(unit.id, unit.kind) for unit in document.units] == [
        ("u-p0000-001", "table"),
        ("u-p0001-002", "figure"),
    ]


def test_a_list_continues_an_entry_and_starts_a_new_one_across_a_break(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """An entry carried on joins into one entry, and the next page's entry follows.

    The first break carries the list's last entry on; the second starts a new entry
    on the third page. The joined entry has one ID that leads to both page entries,
    and every entry keeps its level and marker.
    """

    def entries(*texts: str) -> list[dict[str, object]]:
        """Write list entries at level 1 with bullet markers."""

        return [{"level": 1, "marker": "-", "text": text} for text in texts]

    pages = [
        page_answer(page_item("list", entries=entries("Bring a pen", "Bring the"))),
        page_answer(page_item("list", entries=entries("form signed"))),
        page_answer(page_item("list", entries=entries("Arrive early"))),
    ]
    verdicts = {
        0: continuing(
            piece(
                "continue_entry",
                "p0000-001",
                "p0001-001",
                earlier_entry="p0000-001.2",
                later_entry="p0001-001.1",
                text_join="space",
            )
        ),
        1: continuing(
            piece(
                "new_entry",
                "p0001-001",
                "p0002-001",
                earlier_entry="p0001-001.1",
                later_entry="p0002-001.1",
            )
        ),
    }
    chain = {
        "joined": True,
        "reason": "The list runs on over three pages.",
        "units": [
            {
                "entries": [
                    {"separator": None, "sources": ["p0000-001.1"]},
                    {"separator": None, "sources": ["p0000-001.2", "p0001-001.1"]},
                    {"separator": None, "sources": ["p0002-001.1"]},
                ],
                "item": None,
                "kind": "list",
                "table": None,
                "text": None,
            }
        ],
    }

    _, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    joined = find_unit(document, "u-p0000-001")
    assert (joined.kind, joined.joined, joined.pages) == ("list", True, [0, 1, 2])
    assert joined.entries is not None
    assert [
        (entry.id, entry.level, entry.marker, entry.text.text)
        for entry in joined.entries
    ] == [
        ("u-p0000-001.1", 1, "-", "Bring a pen"),
        ("u-p0000-001.2", 1, "-", "Bring the form signed"),
        ("u-p0000-001.3", 1, "-", "Arrive early"),
    ]
    assert [
        (source.page_index, source.item, source.entry)
        for source in joined.entries[1].sources
    ] == [(0, "p0000-001", "p0000-001.2"), (1, "p0001-001", "p0001-001.1")]
    assert [unit.id for unit in document.units] == ["u-p0000-001"]


@pytest.mark.parametrize(
    ("rows", "problems"),
    [
        pytest.param(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell("p0000-001/r1/c0"),
                        _cell("p0000-001/r1/c1", "p0001-001/r0/c1", separator="space"),
                    ]
                },
                {"source": "p0000-001/r2"},
                {"source": "p0001-001/r1"},
            ],
            [
                "misses p0000-001/r2/c0, p0000-001/r2/c1",
                "holds p0000-001/r1/c0, p0000-001/r1/c1",
                "cells of p0000-001 are in row 2, after row 1",
            ],
            id="the wrong row is merged",
        ),
        pytest.param(
            [
                {"source": "p0000-001/r0"},
                {"source": "p0000-001/r1"},
                {
                    "cells": [
                        _cell("p0000-001/r2/c0"),
                        _cell("p0001-001/r0/c1", "p0000-001/r2/c1", separator="space"),
                    ]
                },
                {"source": "p0001-001/r1"},
            ],
            ["cells[1] lists p0001-001/r0/c1, p0000-001/r2/c1"],
            id="the later cell comes first",
        ),
        pytest.param(
            [
                {"source": "p0000-001/r0"},
                {"source": "p0001-001/r1"},
                {
                    "cells": [
                        _cell("p0000-001/r2/c0"),
                        _cell("p0000-001/r2/c1", "p0001-001/r0/c1"),
                    ]
                },
                {"source": "p0000-001/r1"},
            ],
            [
                "cells of p0000-001 are in row 3, after row 2",
                "cells of p0001-001 are in row 1, before row 2",
            ],
            id="rows are on the wrong side of the merged row",
        ),
    ],
)
def test_a_merged_row_that_breaks_the_split_row_is_sent_back_with_what_it_breaks(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    problems: list[str],
    rows: list[dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A table answer that merges the split row the wrong way is sent back.

    The break splits the earlier table's last row: the later page repeats its first
    cell and carries on its second. The first answer breaks one of the merged row's
    rules, so ``verdict_joins`` fails and the retry names what is wrong. The second
    answer merges the earlier table's last row with the later table's first row, in
    place, and is kept.
    """

    pages = _split_row_pages(
        ["Paper", "and A3"], page_answer=page_answer, page_item=page_item, table=table
    )
    verdict = continuing(
        piece(
            "merge_split_row",
            "p0000-001",
            "p0001-001",
            cell_joins=["repeat", "newline"],
        )
    )
    merged: list[dict[str, object]] = [
        {"source": "p0000-001/r0"},
        {"source": "p0000-001/r1"},
        {
            "cells": [
                _cell("p0000-001/r2/c0"),
                _cell("p0000-001/r2/c1", "p0001-001/r0/c1"),
            ]
        },
        {"source": "p0001-001/r1"},
    ]

    mock, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={
            "u-p0000-001": [_chain(_table_unit(rows)), _chain(_table_unit(merged))]
        },
    )

    first, second = [request for request in mock.requests if request.agent == "joiner"]
    sent_back = [text for text in _request_texts(second) if "verdict_joins:" in text]
    assert not [text for text in _request_texts(first) if "verdict_joins:" in text]
    assert len(sent_back) == 1
    for problem in problems:
        assert problem in sent_back[0]
    assert _rows(document, "u-p0000-001") == [
        ["Item", "Notes"],
        ["Pens", "Blue"],
        ["Paper", "A4\nand A3"],
        ["Ink", "Black"],
    ]
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert [(check.name, check.passed, check.attempts) for check in record.checks][
        -1
    ] == ("verdict_joins", True, 2)
    assert [issue.check for issue in document.issues] == []


def test_a_no_content_break_ends_the_chain_around_an_empty_page(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Text that carries on around a page with no items stays split.

    The second page has no content items, so both of its breaks are judged
    ``no_content`` without a request, and nothing links the first and third pages.
    Each page's text is a unit of its own, and no chain request is made.
    """

    pages = [
        page_answer(page_item(text="The reading carries on")),
        page_answer(),
        page_answer(page_item(text="after a blank page.")),
    ]

    mock, document = assemble_pdf(
        pages,
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
    )

    assert [(unit.id, unit.joined, unit.pages) for unit in document.units] == [
        ("u-p0000-001", False, [0]),
        ("u-p0002-001", False, [2]),
    ]
    assert [unit.text.text for unit in document.units if unit.text is not None] == [
        "The reading carries on",
        "after a blank page.",
    ]
    assert not [request for request in mock.requests if request.agent == "joiner"]
    assert not [request for request in mock.requests if request.break_index == 0]


def test_a_repeat_text_join_on_a_continuing_piece_keeps_both_texts_and_is_listed(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A kept verdict whose sentence join is ``repeat`` loses no text.

    The verdict keeps failing page-break verification's checks, so it is kept as it
    is. Assembly still links the two pieces, but skips the ``repeat`` text join and
    lists it, and the chain request shows the piece's text join as null. The first
    answer gives the slot no separator, so it is sent back. The second gives a
    space, and both sentences' text is kept.
    """

    pages = [
        page_answer(page_item(text="The committee met on")),
        page_answer(page_item(text="Tuesday and approved the budget.")),
    ]
    verdict = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="repeat")
    )
    spaced = _text_unit("p0000-001", "p0001-001") | {
        "text": {"separator": "space", "sources": ["p0000-001", "p0001-001"]}
    }

    mock, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={
            "u-p0000-001": [
                _chain(_text_unit("p0000-001", "p0001-001")),
                _chain(spaced),
            ]
        },
    )

    joined = find_unit(document, "u-p0000-001")
    assert joined.text is not None
    assert (joined.joined, joined.text.text) == (
        True,
        "The committee met on Tuesday and approved the budget.",
    )
    assert document.left_out == []
    assert [
        (issue.step, issue.check, issue.page_index, issue.details)
        for issue in document.issues
    ] == [
        (
            "assembly",
            "verdict_not_applied",
            0,
            {
                "field": "pieces[0].text_join",
                "item": "p0001-001",
                "pages": [0, 1],
                "verdict": "kept",
            },
        )
    ]
    first, second = [request for request in mock.requests if request.agent == "joiner"]
    assert any('"text_join": null' in text for text in _request_texts(first))
    assert not any('"text_join": "repeat"' in text for text in _request_texts(first))
    assert any("verdict_joins:" in text for text in _request_texts(second))


def test_a_sentence_across_a_break_joins_into_one_unit_with_both_pieces(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A word hyphenated at the break loses its hyphen, and nothing else changes.

    One joiner request is made for the chain, and the ledger line names its unit.
    The unit is placed at its first piece, takes its ID from its first item, and
    lists both pieces with their pages and boxes in points on the displayed page.
    The page's other text is a unit of its own with no request.
    """

    pages = [
        page_answer(
            page_item(text="A short note."),
            page_item(text="The sentence starts on one page and car-"),
        ),
        page_answer(page_item(text="  ries on to the next.")),
    ]
    verdict = continuing(
        piece("continue_text", "p0000-002", "p0001-001", text_join="dehyphenate")
    )
    chain = {
        "joined": True,
        "reason": "The sentence carries on.",
        "units": [
            {
                "entries": None,
                "item": None,
                "kind": "text",
                "table": None,
                "text": {"separator": None, "sources": ["p0000-002", "p0001-001"]},
            }
        ],
    }

    mock, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-002": chain}
    )

    joined = find_unit(document, "u-p0000-002")
    assert joined.text is not None
    assert (
        joined.text.text
        == "The sentence starts on one page and carries on to the next."
    )
    assert (joined.joined, joined.pages) == (True, [0, 1])
    assert [
        (one.page_index, one.item, [round(value, 1) for value in one.bbox])
        for one in joined.pieces
    ] == [
        (0, "p0000-002", [61.2, 142.6, 550.8, 190.1]),
        (1, "p0001-001", [61.2, 79.2, 550.8, 126.7]),
    ]
    assert [unit.id for unit in document.units] == ["u-p0000-001", "u-p0000-002"]
    assert [
        request.target for request in mock.requests if request.agent == "joiner"
    ] == ["u-p0000-002"]
    ledger = [
        (line.step, line.agent, line.page_index, line.target)
        for line in pydelity.load("out").ledger
        if line.agent == "joiner"
    ]
    assert ledger == [("assembly", "joiner", 0, "u-p0000-002")]


def test_a_split_row_merges_cell_by_cell_with_repeat_and_newline_joins(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """The break splits a row: one cell repeats, the other carries on on a new line.

    The later page prints the first cell's text again, which the ``repeat`` join
    leaves out and records. The second cell's two texts join on a new line. The
    rows before and after the split are copied whole.
    """

    pages = [
        page_answer(
            page_item(
                "table",
                table=table([["Item", "Notes"], ["Pens", "Blue"], ["Paper", "A4"]]),
            )
        ),
        page_answer(
            page_item(
                "table",
                table=table([["Paper", "and A3"], ["Ink", "Black"]], header_rows=0),
            )
        ),
    ]
    verdict = continuing(
        piece(
            "merge_split_row",
            "p0000-001",
            "p0001-001",
            cell_joins=["repeat", "newline"],
        )
    )

    chain = {
        "joined": True,
        "reason": "The third row carries on.",
        "units": [
            {
                "entries": None,
                "item": None,
                "kind": "table",
                "table": {
                    "header_rows": 1,
                    "rows": [
                        {"cells": None, "source": "p0000-001/r0"},
                        {"cells": None, "source": "p0000-001/r1"},
                        {
                            "cells": [
                                _cell("p0000-001/r2/c0"),
                                _cell("p0000-001/r2/c1", "p0001-001/r0/c1"),
                            ],
                            "source": None,
                        },
                        {"cells": None, "source": "p0001-001/r1"},
                    ],
                },
                "text": None,
            }
        ],
    }

    _, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert [
        [None if one.text is None else one.text.text for one in row]
        for row in joined.table.rows
    ] == [
        ["Item", "Notes"],
        ["Pens", "Blue"],
        ["Paper", "A4\nand A3"],
        ["Ink", "Black"],
    ]
    assert [
        (source.page_index, source.row, source.cell)
        for source in joined.table.rows[2][1].sources
    ] == [(0, 2, 1), (1, 0, 1)]
    assert [
        (record.page_index, record.item, record.row, record.cell, record.reason)
        for record in document.left_out
    ] == [(1, "p0001-001", 0, 0, "repeat_cell")]


def test_a_split_row_whose_later_cells_all_repeat_is_kept_as_appended_rows(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A split row whose later cells are all left out leaves no row to merge.

    The later page prints the earlier table's last row again, and both its cells
    are ``repeat`` joins. The answer appends the later table's other row after the
    earlier table's rows, with no row holding cells of both, and it is kept on the
    first request.
    """

    pages = _split_row_pages(
        ["Paper", "A4"], page_answer=page_answer, page_item=page_item, table=table
    )
    verdict = continuing(
        piece(
            "merge_split_row",
            "p0000-001",
            "p0001-001",
            cell_joins=["repeat", "repeat"],
        )
    )
    appended: list[dict[str, object]] = [
        {"source": "p0000-001/r0"},
        {"source": "p0000-001/r1"},
        {"source": "p0000-001/r2"},
        {"source": "p0001-001/r1"},
    ]

    mock, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={"u-p0000-001": _chain(_table_unit(appended))},
    )

    assert len([request for request in mock.requests if request.agent == "joiner"]) == 1
    assert _rows(document, "u-p0000-001") == [
        ["Item", "Notes"],
        ["Pens", "Blue"],
        ["Paper", "A4"],
        ["Ink", "Black"],
    ]
    assert [
        (record.page_index, record.item, record.row, record.cell, record.reason)
        for record in document.left_out
    ] == [
        (1, "p0001-001", 0, 0, "repeat_cell"),
        (1, "p0001-001", 0, 1, "repeat_cell"),
    ]
    assert document.issues == []


def test_a_table_across_three_pages_leaves_out_repeated_headers_and_titles(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """Each later page's header row and repeated title are left out and recorded.

    The table's rows from all three pages form one table with one header row. The
    repeated titles make no units of their own, and each piece left out is recorded
    with its page and the break whose verdict named it. Only the first title is a
    heading in the outline.
    """

    def page(title: str, row: list[str]) -> dict[str, object]:
        """Write a page with a title and a table with a header row."""

        return page_answer(
            page_item(label="Heading", role="heading", text=title),
            page_item("table", table=table([["Name", "Score"], row])),
        )

    pages = [
        page("Table 1. Scores", ["Ana", "9"]),
        page("Table 1. Scores (continued)", ["Ben", "7"]),
        page("Table 1. Scores (continued)", ["Cy", "8"]),
    ]
    verdicts = {
        index: continuing(
            piece(
                "append_rows",
                f"p{index:04d}-002",
                f"p{index + 1:04d}-002",
                repeated_header_rows=1,
                repeated_items=[f"p{index + 1:04d}-001"],
            )
        )
        for index in (0, 1)
    }
    chain = {
        "joined": True,
        "reason": "One table over three pages.",
        "units": [
            {
                "entries": None,
                "item": None,
                "kind": "table",
                "table": {
                    "header_rows": 1,
                    "rows": [
                        {"cells": None, "source": source}
                        for source in (
                            "p0000-002/r0",
                            "p0000-002/r1",
                            "p0001-002/r1",
                            "p0002-002/r1",
                        )
                    ],
                },
                "text": None,
            }
        ],
    }
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-001"}],
        "unmatched": [],
    }

    _, document = assemble_pdf(
        pages,
        verdicts,
        chain_answers={"u-p0000-002": chain},
        outline_answers=[outline],
    )

    joined = find_unit(document, "u-p0000-002")
    assert joined.table is not None
    assert (joined.table.header_rows, joined.pages) == (1, [0, 1, 2])
    assert [
        [None if one.text is None else one.text.text for one in row]
        for row in joined.table.rows
    ] == [["Name", "Score"], ["Ana", "9"], ["Ben", "7"], ["Cy", "8"]]
    assert [unit.id for unit in document.units] == ["u-p0000-001", "u-p0000-002"]
    assert sorted(
        (
            record.page_index,
            record.item,
            record.row,
            record.reason,
            record.earlier_page_index,
        )
        for record in document.left_out
    ) == [
        (1, "p0001-001", None, "repeated_item", 0),
        (1, "p0001-002", 0, "repeated_header_row", 0),
        (2, "p0002-001", None, "repeated_item", 1),
        (2, "p0002-002", 0, "repeated_header_row", 1),
    ]
    assert [node.unit for node in document.outline.nodes] == ["u-p0000-001"]


def test_a_table_with_fewer_columns_on_a_later_page_lines_up_by_the_answer_s_spans(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A row extracted with two columns under a three-column table keeps its spans.

    The answer gives the later page's second cell a span of two columns, so the
    row lines up with the earlier rows. The table keeps exactly the answer's cells
    and spans, with no cell made up for the columns the span covers.
    """

    pages = [
        page_answer(
            page_item("table", table=table([["Name", "Q1", "Q2"], ["Ana", "9", "8"]]))
        ),
        page_answer(page_item("table", table=table([["Ben", "15"]], header_rows=0))),
    ]
    verdict = continuing(
        piece("append_rows", "p0000-001", "p0001-001", repeated_header_rows=0)
    )
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {"source": "p0000-001/r1"},
                {
                    "cells": [
                        _cell("p0001-001/r0/c0"),
                        _cell("p0001-001/r0/c1", col_span=2),
                    ]
                },
            ]
        )
    )

    _, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert joined.table.header_rows == 1
    assert _rows(document, "u-p0000-001") == [
        ["Name", "Q1", "Q2"],
        ["Ana", "9", "8"],
        ["Ben", "15"],
    ]
    assert [
        [(one.row_span, one.col_span) for one in row] for row in joined.table.rows
    ] == [[(1, 1), (1, 1), (1, 1)], [(1, 1), (1, 1), (1, 1)], [(1, 1), (1, 2)]]
    assert [
        (source.page_index, source.row, source.cell)
        for source in joined.table.rows[2][1].sources
    ] == [(1, 0, 1)]


def test_a_verdict_naming_a_missing_item_is_skipped_and_listed_and_the_run_completes(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A piece that starts in an item the later page lacks is skipped, not applied.

    The verdict keeps failing page-break verification's checks, so it is kept as it
    is. Assembly skips the piece, lists why, and completes with each page's text as
    a unit of its own and no chain request.
    """

    pages = [
        page_answer(page_item(text="The text ends here")),
        page_answer(page_item(text="and this page goes on.")),
    ]
    verdict = continuing(
        piece("continue_text", "p0000-001", "p0001-009", text_join="space")
    )

    mock, document = assemble_pdf(pages, {0: verdict})

    assert [
        (issue.step, issue.check, issue.page_index, issue.item_id, issue.details)
        for issue in document.issues
    ] == [
        (
            "assembly",
            "verdict_not_applied",
            0,
            None,
            {
                "field": "pieces[0].later_item",
                "item": "p0001-009",
                "pages": [0, 1],
                "verdict": "kept",
            },
        )
    ]
    assert document.issues[0].message == (
        "pages 1 and 2: verdict_not_applied: in the kept verdict, pieces[0] starts "
        "in p0001-009, which is not an item on page 2, so assembly skips the piece"
    )
    assert [(unit.id, unit.joined) for unit in document.units] == [
        ("u-p0000-001", False),
        ("u-p0001-001", False),
    ]
    assert not [request for request in mock.requests if request.agent == "joiner"]
    record = pydelity.load("out").record
    assert record is not None
    assert (record.steps[-1].name, record.steps[-1].status) == (
        "assembly",
        "completed",
    )


def test_chinese_text_across_a_break_joins_with_no_space(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A Chinese sentence split by a break joins with nothing between its halves.

    The verdict joins the two pieces with ``no_space``, so the joined text is the
    two halves run together, and it keeps the pieces' language.
    """

    pages = [
        page_answer(page_item(language="zh", text="申请表必须在月底之前")),
        page_answer(page_item(language="zh", text="交到办公室。")),
    ]
    verdict = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="no_space")
    )
    chain = _chain(_text_unit("p0000-001", "p0001-001"))

    _, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={"u-p0000-001": chain},
        survey={"languages": ["zh"]},
    )

    joined = find_unit(document, "u-p0000-001")
    assert joined.text is not None
    assert (joined.text.text, joined.text.language) == (
        "申请表必须在月底之前交到办公室。",
        "zh",
    )
    assert [unit.id for unit in document.units] == ["u-p0000-001"]


def test_code_across_a_break_keeps_the_indentation_of_its_next_line(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A ``newline`` join keeps the spaces that indent the later page's first line.

    The earlier page's code ends with spaces and a line break, and the later page's
    starts with a blank line before its indented first line. The join removes the
    earlier text's trailing whitespace and the blank line, and keeps the indented
    line and everything after it as printed, the final line break included.
    """

    pages = [
        page_answer(
            page_item(
                "code",
                text="def total(items):\n    result = 0\n    for item in items:  \n",
            )
        ),
        page_answer(
            page_item("code", text="\n  \n        result += item\n    return result\n")
        ),
    ]
    verdict = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="newline")
    )
    chain = _chain(
        _text_unit("p0000-001", "p0001-001") | {"kind": "code"},
    )

    _, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    joined = find_unit(document, "u-p0000-001")
    assert joined.text is not None
    assert joined.text.text == (
        "def total(items):\n"
        "    result = 0\n"
        "    for item in items:\n"
        "        result += item\n"
        "    return result\n"
    )
    assert [issue.check for issue in document.issues] == []


def test_each_unit_s_section_path_lists_its_headings_with_their_text(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """Each unit sits under its outline headings, outermost first, named by text.

    A heading's path is its ancestors; any other unit's path is the last heading
    before it and that heading's ancestors. The second part's heading is printed
    as a picture with no text, so its place in the paths is named by its label.
    """

    labels = [
        {
            "description": "Running text.",
            "kinds": ["text"],
            "name": "Body",
            "role": "body",
        },
        {
            "description": "Section titles, printed as text or as a picture.",
            "kinds": ["figure", "text"],
            "name": "Heading",
            "role": "heading",
        },
    ]

    def heading(text: str) -> dict[str, object]:
        """Write a heading printed as text."""

        return page_item(label="Heading", role="heading", text=text)

    pages = [
        page_answer(
            heading("Part one"),
            page_item(text="What this part covers."),
            heading("Section A"),
            page_item(text="The details of section A."),
        ),
        page_answer(
            page_item(
                "figure",
                figure={
                    "description": "Large lettering.",
                    "description_language": "en",
                    "text": "Part two",
                },
                label="Heading",
                role="heading",
            ),
            page_item(text="The end."),
        ),
    ]
    outline = {
        "left_out": [],
        "nodes": [
            {"parent": None, "unit": "u-p0000-001"},
            {"parent": "u-p0000-001", "unit": "u-p0000-003"},
            {"parent": None, "unit": "u-p0001-001"},
        ],
        "unmatched": [],
    }

    _, document = assemble_pdf(
        pages, outline_answers=[outline], survey={"labels": labels}
    )

    assert [
        (unit.id, unit.section_path, unit.section_path_text) for unit in document.units
    ] == [
        ("u-p0000-001", [], []),
        ("u-p0000-002", ["u-p0000-001"], ["Part one"]),
        ("u-p0000-003", ["u-p0000-001"], ["Part one"]),
        ("u-p0000-004", ["u-p0000-001", "u-p0000-003"], ["Part one", "Section A"]),
        ("u-p0001-001", [], []),
        ("u-p0001-002", ["u-p0001-001"], ["Heading"]),
    ]
