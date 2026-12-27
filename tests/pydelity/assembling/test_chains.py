"""Tests for joining what crosses pages: chains, the verdicts' joins and repeats.

Each test runs every step on a small PDF of blank pages against the stand-in, with
page answers and verdicts written for it, and a chain answer for each chain the
verdicts link. The chain answer names page content only by reference, so the text in
``document.json`` is what code copied from the page files and joined as the verdicts
say.
"""

# Standard Library
import json

from collections.abc import Callable, Sequence
from functools import partial
from pathlib import Path
from typing import Any

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.assembling.schemas import DocumentFile, Unit
from tests.fixtures.mock_providers import MockProviders, RecordedRequest

# A plan's earlier table: a header row, then ``Week 1`` spanning the rows of
# ``Counting`` and ``Number bonds``, the table's last row.
_EARLIER_WEEKS: list[list[str | tuple[str | None, int] | None]] = [
    ["Week", "Topic"],
    [("Week 1", 2), "Counting"],
    ["Number bonds"],
]


def _break_checks(earlier_page_index: int) -> list[tuple[str, bool, int]]:
    """Give each check of a break's verdict file with whether it passed and when.

    Parameters
    ----------
    earlier_page_index
        The page before the break.

    Returns
    -------
    list[tuple[str, bool, int]]
        Each check's name, whether the kept verdict passed it, and the attempts.
    """

    path = Path(
        f"out/page_breaks/{earlier_page_index:04d}-{earlier_page_index + 1:04d}.json"
    )
    stored = json.loads(path.read_text(encoding="utf-8"))
    return [
        (check["name"], check["passed"], check["attempts"])
        for check in stored["checks"]
    ]


def _cell(
    *sources: str,
    col_span: int = 1,
    figures: Sequence[str] = (),
    row_span: int = 1,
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
    row_span
        How many rows the cell spans.
    separator
        What goes between neighboring sources that no verdict joins.

    Returns
    -------
    dict[str, object]
        The cell.
    """

    return {
        "col_span": col_span,
        "figures": list(figures),
        "row_span": row_span,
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


def _entries(*entries: tuple[str, int, str]) -> list[dict[str, object]]:
    """Write the entries of a list item of a page answer.

    Parameters
    ----------
    *entries
        Each entry's marker, its level on its page and its text.

    Returns
    -------
    list[dict[str, object]]
        The entries.
    """

    return [
        {"level": level, "marker": marker, "text": text}
        for marker, level, text in entries
    ]


def _figure(description: str, **fields: object) -> dict[str, object]:
    """Write the fields of a figure item of a page answer.

    Parameters
    ----------
    description
        What the figure shows.
    **fields
        Other fields to set, such as its role.

    Returns
    -------
    dict[str, object]
        The fields, for `page_item` with kind ``figure``.
    """

    return {
        "figure": {
            "cell": None,
            "description": description,
            "description_language": "en",
            "text": None,
        },
        "label": "Figure",
        "language": None,
    } | fields


def _label_pages(
    later_label: str | None,
    *,
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> list[dict[str, object]]:
    """Write two pages of a plan whose week label spans the rows beside it.

    Parameters
    ----------
    later_label
        The text of the later page's first cell, under the label, which spans the
        later table's two rows; ``None`` for an empty cell.
    page_answer
        The `page_answer` fixture.
    page_item
        The `page_item` fixture.

    Returns
    -------
    list[dict[str, object]]
        The page answers. The earlier table has a header row, then ``Week 1``
        spanning its last two rows beside ``Counting`` and ``Number bonds``. The
        later table has no header row: ``Shapes`` and ``Patterns`` beside the
        spanning first cell.
    """

    return [
        page_answer(
            page_item(
                "table",
                table=_spanning_table(
                    [["Week", "Topic"], [("Week 1", 2), "Counting"], ["Number bonds"]]
                ),
            )
        ),
        page_answer(
            page_item(
                "table",
                table=_spanning_table(
                    [[(later_label, 2), "Shapes"], ["Patterns"]], header_rows=0
                ),
            )
        ),
    ]


def _list_unit(*sources: str) -> dict[str, object]:
    """Write a list unit of a chain answer with one entry per source.

    Parameters
    ----------
    *sources
        Each entry's one source, in reading order.

    Returns
    -------
    dict[str, object]
        The unit.
    """

    return {
        "entries": [{"separator": None, "sources": [source]} for source in sources],
        "item": None,
        "kind": "list",
        "table": None,
        "text": None,
    }


def _on_then_split_chain(row_span: int) -> dict[str, object]:
    """Write the chain answer for the label that goes on into a split row.

    Parameters
    ----------
    row_span
        How many rows the label's spanning cell spans.

    Returns
    -------
    dict[str, object]
        The answer for `_on_then_split_plan`'s pages. One table unit holds the
        first page's header row, then the label's cell, which holds its cell on
        each page, beside ``Phonics``, then ``Read aloud``, the merged row
        ``Retell a story`` and the third page's last row, copied whole.
    """

    return _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell(
                            "p0000-001/r1/c0",
                            "p0001-001/r0/c0",
                            "p0002-001/r0/c0",
                            row_span=row_span,
                            separator="space",
                        ),
                        _cell("p0000-001/r1/c1"),
                    ]
                },
                {"cells": [_cell("p0000-001/r2/c0")]},
                {"cells": [_cell("p0001-001/r0/c1", "p0002-001/r0/c1")]},
                {"source": "p0002-001/r1"},
            ]
        )
    )


def _on_then_split_plan(
    *,
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> tuple[list[dict[str, object]], dict[int, object]]:
    """Write three pages of a plan whose label goes on into a row the next break splits.

    Parameters
    ----------
    continuing
        The `continuing` fixture.
    page_answer
        The `page_answer` fixture.
    page_item
        The `page_item` fixture.
    piece
        The `piece` fixture.

    Returns
    -------
    tuple[list[dict[str, object]], dict[int, object]]
        The page answers and each break's verdict. The first page's table has a
        header row, then ``Reading`` spanning its last two rows beside ``Phonics``
        and ``Read aloud``. The label goes on past the first break, which appends
        rows, into the empty first cell of the second page's one row, beside
        ``Retell a``. The second break splits that row, which carries on as
        ``and viewing`` and ``story`` before ``Writing`` and ``Write a list``.
    """

    pages = [
        page_answer(page_item("table", table=_spanning_table(rows, header_rows=header)))
        for rows, header in [
            ([["Strand", "Skills"], [("Reading", 2), "Phonics"], ["Read aloud"]], 1),
            ([[None, "Retell a"]], 0),
            ([["and viewing", "story"], ["Writing", "Write a list"]], 0),
        ]
    ]
    verdicts: dict[int, object] = {
        0: continuing(
            piece(
                "append_rows",
                "p0000-001",
                "p0001-001",
                continuing_cells=[
                    {
                        "earlier_cell": 0,
                        "earlier_row": 1,
                        "later_cell": 0,
                        "text_join": None,
                    }
                ],
                repeated_header_rows=0,
            )
        ),
        1: continuing(
            piece(
                "merge_split_row",
                "p0001-001",
                "p0002-001",
                cell_joins=["space", "space"],
                repeated_header_rows=0,
            )
        ),
    }
    return pages, verdicts


def _pictures_pages(
    *,
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> list[dict[str, object]]:
    """Write two pages of a table whose second column shows a picture in each row.

    Parameters
    ----------
    page_answer
        The `page_answer` fixture.
    page_item
        The `page_item` fixture.

    Returns
    -------
    list[dict[str, object]]
        The page answers. Each page has a table with the header row ``Animal``,
        ``Picture`` and one row with an empty picture cell, followed by the figure
        page extraction placed in that cell.
    """

    def page(animal: str) -> dict[str, object]:
        """Write one page of the table."""

        return page_answer(
            page_item(
                "table",
                box=[100, 100, 900, 240],
                table=_spanning_table([["Animal", "Picture"], [animal, None]]),
            ),
            page_item(
                "figure",
                box=[500, 180, 900, 240],
                figure={
                    "cell": {"cell": 1, "row": 1, "table": "t1"},
                    "description": f"A drawing of a {animal.lower()}.",
                    "description_language": "en",
                    "text": None,
                },
                label="Figure",
            ),
        )

    return [page("Cat"), page("Dog")]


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


def _spanning_table(
    rows: Sequence[Sequence[str | tuple[str | None, int] | None]],
    *,
    header_rows: int = 1,
) -> dict[str, object]:
    """Write a page answer's table whose cells can span rows.

    Parameters
    ----------
    rows
        Each row's cells, as the cell's text, ``None`` for an empty cell, or
        ``(text, row_span)`` for a cell that spans rows. A row leaves out the cells
        a span from above covers.
    header_rows
        How many rows at the top are header rows.

    Returns
    -------
    dict[str, object]
        The table, each cell spanning one column.
    """

    def cell(value: str | tuple[str | None, int] | None) -> dict[str, object]:
        """Write one cell."""

        text, span = value if isinstance(value, tuple) else (value, 1)
        return {"col_span": 1, "row_span": span, "text": text}

    return {
        "header_rows": header_rows,
        "readings": [],
        "rows": [[cell(value) for value in row] for row in rows],
    }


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


def _split_then_on_chain(*label: str, separator: str | None) -> dict[str, object]:
    """Write the chain answer for the label in a split row that goes on.

    Parameters
    ----------
    *label
        The references the label's spanning cell holds, in order.
    separator
        What goes between the label's neighboring sources that no verdict joins.

    Returns
    -------
    dict[str, object]
        The answer for `_split_then_on_plan`'s pages. One table unit holds the
        first page's first two rows, copied whole, then the merged row, which has
        the label's cell over three rows beside ``Read a short story``, then
        ``Read a poem`` and ``Write a list``.
    """

    return _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {"source": "p0000-001/r1"},
                {
                    "cells": [
                        _cell(*label, row_span=3, separator=separator),
                        _cell("p0000-001/r2/c1", "p0001-001/r0/c1"),
                    ]
                },
                {"cells": [_cell("p0001-001/r1/c0")]},
                {"cells": [_cell("p0002-001/r0/c1")]},
            ]
        )
    )


def _split_then_on_plan(  # noqa: PLR0913 - the middle cell and fixtures
    *,
    cell_join: str | None,
    continuing: Callable[..., dict[str, object]],
    middle: str | None,
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> tuple[list[dict[str, object]], dict[int, object]]:
    """Write three pages of a plan whose split row's label goes on past the next break.

    Parameters
    ----------
    cell_join
        How the first break's verdict joins the second page's first cell to
        ``Reading``.
    continuing
        The `continuing` fixture.
    middle
        The text of the second page's first cell, or ``None`` for an empty cell.
    page_answer
        The `page_answer` fixture.
    page_item
        The `page_item` fixture.
    piece
        The `piece` fixture.

    Returns
    -------
    tuple[list[dict[str, object]], dict[int, object]]
        The page answers and each break's verdict. The first page's table has a
        header row, then ``Listening`` and ``Retell a story``, then ``Reading`` and
        ``Read a``, the row the first break splits. On the second page that row
        carries on as ``middle``, which spans its two rows, and ``short story``,
        then ``Read a poem``. The second break appends rows, and its verdict says
        the second page's first cell goes on into the third page's ``(contd)``,
        beside ``Write a list``.
    """

    pages = [
        page_answer(page_item("table", table=_spanning_table(rows, header_rows=header)))
        for rows, header in [
            (
                [
                    ["Strand", "Skills"],
                    ["Listening", "Retell a story"],
                    ["Reading", "Read a"],
                ],
                1,
            ),
            ([[(middle, 2), "short story"], ["Read a poem"]], 0),
            ([["(contd)", "Write a list"]], 0),
        ]
    ]
    verdicts: dict[int, object] = {
        0: continuing(
            piece(
                "merge_split_row",
                "p0000-001",
                "p0001-001",
                cell_joins=[cell_join, "space"],
                repeated_header_rows=0,
            )
        ),
        1: continuing(
            piece(
                "append_rows",
                "p0001-001",
                "p0002-001",
                continuing_cells=[
                    {
                        "earlier_cell": 0,
                        "earlier_row": 0,
                        "later_cell": 0,
                        "text_join": "space",
                    }
                ],
                repeated_header_rows=0,
            )
        ),
    }
    return pages, verdicts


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
            "readings": [],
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


def _week_chain(*label: str, row_span: int = 4) -> dict[str, object]:
    """Write the chain answer that joins the plan's two tables with the label kept.

    Parameters
    ----------
    *label
        The references the label's spanning cell holds, in order.
    row_span
        How many rows the label's spanning cell spans.

    Returns
    -------
    dict[str, object]
        The answer. The earlier table's header row and last row are copied whole,
        the label sits in row 1 beside ``Counting``, and the later table's rows
        follow, its first row given cell by cell without the label's column.
    """

    return _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell(*label, row_span=row_span),
                        _cell("p0000-001/r1/c1"),
                    ]
                },
                {"source": "p0000-001/r2"},
                {"cells": [_cell("p0001-001/r0/c1")]},
                {"source": "p0001-001/r1"},
            ]
        )
    )


def _week_pages(
    *later_tables: Sequence[Sequence[str | tuple[str | None, int] | None]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> list[dict[str, object]]:
    """Write the pages of a plan that starts with the earlier weeks' table.

    Parameters
    ----------
    *later_tables
        The rows of each later page's table, which has no header row, as
        `_spanning_table` takes them.
    page_answer
        The `page_answer` fixture.
    page_item
        The `page_item` fixture.

    Returns
    -------
    list[dict[str, object]]
        The page answers, each page holding one table: first `_EARLIER_WEEKS`, then
        the later tables in order.
    """

    tables = [
        _spanning_table(_EARLIER_WEEKS),
        *[_spanning_table(rows, header_rows=0) for rows in later_tables],
    ]
    return [page_answer(page_item("table", table=one)) for one in tables]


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
        "caption_links": [],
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


def test_a_cell_naming_a_placed_picture_is_sent_back_and_the_program_lists_it(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """An answer naming a picture page extraction placed in a cell is sent back.

    The later page's picture sits in its table's second cell. The first answer
    also names it in that cell's figures, so ``references`` fails and the retry
    says the program lists it. The second answer names no figure and is kept, and
    the cell still lists the picture.
    """

    pages = _pictures_pages(page_answer=page_answer, page_item=page_item)
    verdict = continuing(
        piece("append_rows", "p0000-001", "p0001-001", repeated_header_rows=1)
    )

    def answer(figures: Sequence[str]) -> dict[str, object]:
        """Write the chain answer, naming these figures in the last cell."""

        return _chain(
            _table_unit(
                [
                    {"source": "p0000-001/r0"},
                    {"source": "p0000-001/r1"},
                    {
                        "cells": [
                            _cell("p0001-001/r1/c0"),
                            _cell("p0001-001/r1/c1", figures=figures),
                        ]
                    },
                ]
            )
        )

    mock, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={"u-p0000-001": [answer(["p0001-002"]), answer([])]},
    )

    first, second = [request for request in mock.requests if request.agent == "joiner"]
    sent_back = [text for text in _request_texts(second) if "references:" in text]
    assert not [text for text in _request_texts(first) if "references:" in text]
    assert len(sent_back) == 1
    assert "p0001-002" in sent_back[0]
    assert "placed in row 1, cell 1 of p0001-001" in sent_back[0]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert joined.table.rows[2][1].figures == ["u-p0001-002"]
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert ("references", True, 2) in [
        (check.name, check.passed, check.attempts) for check in record.checks
    ]
    assert [issue.check for issue in document.issues] == []


def test_a_cell_that_goes_on_beside_a_split_row_spans_the_empty_cell_under_it(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A label going on past a split row spans the empty cell under it.

    The break splits the earlier table's last row, ``Number``, which carries on as
    ``bonds to ten`` beside an empty cell under the week label. The verdict merges
    the split row and says the label goes on with no text of its own on the later
    page. The joined table keeps the label once, spanning its rows on both pages and
    holding the empty cell, and merges the split row's other cells.
    """

    pages = [
        page_answer(
            page_item(
                "table",
                table=_spanning_table(
                    [["Week", "Topic"], [("Week 1", 2), "Counting"], ["Number"]]
                ),
            )
        ),
        page_answer(
            page_item(
                "table",
                table=_spanning_table(
                    [[(None, 2), "bonds to ten"], ["Patterns"]], header_rows=0
                ),
            )
        ),
    ]
    verdict = continuing(
        piece(
            "merge_split_row",
            "p0000-001",
            "p0001-001",
            cell_joins=[None, "space"],
            continuing_cells=[
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": None,
                }
            ],
            repeated_header_rows=0,
        )
    )
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell(
                            "p0000-001/r1/c0",
                            "p0001-001/r0/c0",
                            row_span=3,
                            separator="space",
                        ),
                        _cell("p0000-001/r1/c1"),
                    ]
                },
                {"cells": [_cell("p0000-001/r2/c0", "p0001-001/r0/c1")]},
                {"source": "p0001-001/r1"},
            ]
        )
    )

    _, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    assert all(passed and attempts == 1 for _, passed, attempts in _break_checks(0))
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert _rows(document, "u-p0000-001") == [
        ["Week", "Topic"],
        ["Week 1", "Counting"],
        ["Number bonds to ten"],
        ["Patterns"],
    ]
    label = joined.table.rows[1][0]
    assert label.row_span == 3
    assert [(one.page_index, one.row, one.cell) for one in label.sources] == [
        (0, 1, 0),
        (1, 0, 0),
    ]
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert all(check.passed and check.attempts == 1 for check in record.checks)
    assert document.left_out == []
    assert [issue.check for issue in document.issues] == []


@pytest.mark.parametrize(
    ("later_label", "text_join", "label_text", "label_sources", "left_out"),
    [
        pytest.param(
            "and patterns",
            "space",
            "Week 1 and patterns",
            [(0, 1, 0), (1, 0, 0)],
            [],
            id="more text on the later page",
        ),
        pytest.param(
            "Week 1",
            "repeat",
            "Week 1",
            [(0, 1, 0)],
            [(1, "p0001-001", 0, 0, "repeat_cell")],
            id="the label printed again",
        ),
    ],
)
def test_a_cell_that_goes_on_past_a_break_spans_its_rows_on_both_pages(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    label_sources: list[tuple[int, int, int]],
    label_text: str,
    later_label: str,
    left_out: list[tuple[int, str, int, int, str]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    text_join: str,
) -> None:
    """A week label that spans the rows beside it goes on past the break.

    The later page starts a new row, ``Shapes``, beside the label's continuation.
    The verdict appends the later rows and says the label goes on. The joiner
    request lists the continuing cell with the piece. The joined table holds the
    label in one cell spanning its rows on both pages, joined as the verdict says,
    and every other cell stays in its row.
    """

    pages = _label_pages(later_label, page_answer=page_answer, page_item=page_item)
    verdict = continuing(
        piece(
            "append_rows",
            "p0000-001",
            "p0001-001",
            continuing_cells=[
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": text_join,
                }
            ],
            repeated_header_rows=0,
        )
    )
    label_refs = ["p0000-001/r1/c0", "p0001-001/r0/c0"][: len(label_sources)]
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell(*label_refs, row_span=4),
                        _cell("p0000-001/r1/c1"),
                    ]
                },
                {"source": "p0000-001/r2"},
                {"cells": [_cell("p0001-001/r0/c1")]},
                {"source": "p0001-001/r1"},
            ]
        )
    )

    mock, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    assert all(passed and attempts == 1 for _, passed, attempts in _break_checks(0))
    (request,) = [one for one in mock.requests if one.agent == "joiner"]
    listed = (
        '"continuing_cells": [{"earlier_cell": 0, "earlier_row": 1, '
        f'"later_cell": 0, "text_join": "{text_join}"}}]'
    )
    assert any(listed in text for text in _request_texts(request))
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert _rows(document, "u-p0000-001") == [
        ["Week", "Topic"],
        [label_text, "Counting"],
        ["Number bonds"],
        ["Shapes"],
        ["Patterns"],
    ]
    label = joined.table.rows[1][0]
    assert label.row_span == 4
    assert [
        (one.page_index, one.row, one.cell) for one in label.sources
    ] == label_sources
    assert [
        (record.page_index, record.item, record.row, record.cell, record.reason)
        for record in document.left_out
    ] == left_out
    assert [issue.check for issue in document.issues] == []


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
                    "cell": None,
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


@pytest.mark.parametrize(
    ("middle", "cell_join", "label", "separator", "label_text", "left_out"),
    [
        pytest.param(
            None,
            None,
            ["p0000-001/r2/c0", "p0001-001/r0/c0", "p0002-001/r0/c0"],
            "space",
            "Reading (contd)",
            [],
            id="the middle cell empty",
        ),
        pytest.param(
            "and viewing",
            "space",
            ["p0000-001/r2/c0", "p0001-001/r0/c0", "p0002-001/r0/c0"],
            None,
            "Reading and viewing (contd)",
            [],
            id="more text in the middle cell",
        ),
        pytest.param(
            "Reading",
            "repeat",
            ["p0000-001/r2/c0", "p0002-001/r0/c0"],
            "space",
            "Reading (contd)",
            [(1, "p0001-001", 0, 0, "repeat_cell")],
            id="the label printed again in the split row",
        ),
    ],
)
def test_a_label_in_a_split_row_that_goes_on_past_the_next_break_is_one_spanning_cell(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    cell_join: str | None,
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    label: list[str],
    label_text: str,
    left_out: list[tuple[int, str, int, int, str]],
    middle: str | None,
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    separator: str | None,
) -> None:
    """A label in a row split at one break that goes on past the next is one cell.

    The first break splits the row of the ``Reading`` label. The second page's cell
    under the label is empty, holds more text, or prints the label again, which the
    split row's verdict leaves out. The second break's verdict says that cell goes
    on into the third page. The first answer puts the label in one spanning cell
    over its rows on all three pages, beside the merged row, and it passes every
    check.
    """

    pages, verdicts = _split_then_on_plan(
        cell_join=cell_join,
        continuing=continuing,
        middle=middle,
        page_answer=page_answer,
        page_item=page_item,
        piece=piece,
    )
    chain = _split_then_on_chain(*label, separator=separator)

    mock, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    for index in (0, 1):
        assert all(
            passed and attempts == 1 for _, passed, attempts in _break_checks(index)
        )
    assert len([one for one in mock.requests if one.agent == "joiner"]) == 1
    assert _rows(document, "u-p0000-001") == [
        ["Strand", "Skills"],
        ["Listening", "Retell a story"],
        [label_text, "Read a short story"],
        ["Read a poem"],
        ["Write a list"],
    ]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    cell = joined.table.rows[2][0]
    assert cell.row_span == 3
    assert [
        f"p{one.page_index:04d}-001/r{one.row}/c{one.cell}" for one in cell.sources
    ] == label
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert all(check.passed and check.attempts == 1 for check in record.checks)
    assert [
        (one.page_index, one.item, one.row, one.cell, one.reason)
        for one in document.left_out
    ] == left_out
    assert [issue.check for issue in document.issues] == []


def test_a_label_in_two_split_rows_in_a_row_that_goes_on_is_one_spanning_cell(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A label in a row split at two breaks in a row, then going on, is one cell.

    The first two breaks each split the row of the ``Reading`` label, whose cells on
    the second and third pages are empty. The third break's verdict says the third
    page's cell goes on into the fourth page. The first answer puts the label in
    one spanning cell over its rows on all four pages, beside one merged row that
    joins the split row's text from three pages, and it passes every check.
    """

    pages = [
        page_answer(page_item("table", table=_spanning_table(rows, header_rows=header)))
        for rows, header in [
            ([["Strand", "Skills"], ["Reading", "Read a"]], 1),
            ([[None, "short"]], 0),
            ([[(None, 2), "story"], ["Read a poem"]], 0),
            ([["(contd)", "Write a list"]], 0),
        ]
    ]
    verdicts = {
        index: continuing(
            piece(
                "merge_split_row",
                f"p{index:04d}-001",
                f"p{index + 1:04d}-001",
                cell_joins=[None, "space"],
                repeated_header_rows=0,
            )
        )
        for index in (0, 1)
    } | {
        2: continuing(
            piece(
                "append_rows",
                "p0002-001",
                "p0003-001",
                continuing_cells=[
                    {
                        "earlier_cell": 0,
                        "earlier_row": 0,
                        "later_cell": 0,
                        "text_join": "space",
                    }
                ],
                repeated_header_rows=0,
            )
        )
    }
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell(
                            "p0000-001/r1/c0",
                            "p0001-001/r0/c0",
                            "p0002-001/r0/c0",
                            "p0003-001/r0/c0",
                            row_span=3,
                            separator="space",
                        ),
                        _cell("p0000-001/r1/c1", "p0001-001/r0/c1", "p0002-001/r0/c1"),
                    ]
                },
                {"cells": [_cell("p0002-001/r1/c0")]},
                {"cells": [_cell("p0003-001/r0/c1")]},
            ]
        )
    )

    mock, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    for index in (0, 1, 2):
        assert all(
            passed and attempts == 1 for _, passed, attempts in _break_checks(index)
        )
    assert len([one for one in mock.requests if one.agent == "joiner"]) == 1
    assert _rows(document, "u-p0000-001") == [
        ["Strand", "Skills"],
        ["Reading (contd)", "Read a short story"],
        ["Read a poem"],
        ["Write a list"],
    ]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    label = joined.table.rows[1][0]
    assert label.row_span == 3
    assert [(one.page_index, one.row, one.cell) for one in label.sources] == [
        (0, 1, 0),
        (1, 0, 0),
        (2, 0, 0),
        (3, 0, 0),
    ]
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert all(check.passed and check.attempts == 1 for check in record.checks)
    assert document.left_out == []
    assert [issue.check for issue in document.issues] == []


@pytest.mark.parametrize(
    ("middle", "first_join", "second", "label", "separator", "patterns", "left_out"),
    [
        pytest.param(
            [[None, "Shapes"], [None, "Patterns"]],
            None,
            {"earlier_cell": 0, "earlier_row": 1, "later_cell": 0, "text_join": None},
            [
                "p0000-001/r1/c0",
                "p0001-001/r0/c0",
                "p0001-001/r1/c0",
                "p0002-001/r0/c0",
            ],
            "space",
            "p0001-001/r1/c1",
            [],
            id="one empty cell per row",
        ),
        pytest.param(
            [[(None, 2), "Shapes"], ["Patterns"]],
            None,
            {"earlier_cell": 0, "earlier_row": 0, "later_cell": 0, "text_join": None},
            ["p0000-001/r1/c0", "p0001-001/r0/c0", "p0002-001/r0/c0"],
            None,
            "p0001-001/r1/c0",
            [],
            id="one empty cell over its rows",
        ),
        pytest.param(
            [[("Week 1", 2), "Shapes"], ["Patterns"]],
            "repeat",
            {
                "earlier_cell": 0,
                "earlier_row": 0,
                "later_cell": 0,
                "text_join": "space",
            },
            ["p0000-001/r1/c0", "p0002-001/r0/c0"],
            None,
            "p0001-001/r1/c0",
            [(1, "p0001-001", 0, 0, "repeat_cell")],
            id="the label printed again",
        ),
    ],
)
def test_a_label_over_two_breaks_is_one_spanning_cell_however_the_middle_page_gives_it(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    first_join: str | None,
    label: list[str],
    left_out: list[tuple[int, str, int, int, str]],
    middle: list[list[str | tuple[str | None, int] | None]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    patterns: str,
    piece: Callable[..., dict[str, object]],
    second: dict[str, object],
    separator: str | None,
) -> None:
    """A week label that goes on over two breaks is one cell over three pages.

    The middle page gives the label's column as one empty cell per row, as one
    empty cell over its rows, or as the label printed again. Each break's verdict
    appends the later rows and says the label goes on, the second from the middle
    page's cell in its last row. The first answer puts the label in one spanning
    cell over its rows on all three pages, and it passes every check. The label
    reads as the first page's text joined to the last page's.
    """

    pages = _week_pages(
        middle,
        [["and review", "Sorting"]],
        page_answer=page_answer,
        page_item=page_item,
    )
    verdicts = {
        0: continuing(
            piece(
                "append_rows",
                "p0000-001",
                "p0001-001",
                continuing_cells=[
                    {
                        "earlier_cell": 0,
                        "earlier_row": 1,
                        "later_cell": 0,
                        "text_join": first_join,
                    }
                ],
                repeated_header_rows=0,
            )
        ),
        1: continuing(
            piece(
                "append_rows",
                "p0001-001",
                "p0002-001",
                continuing_cells=[second],
                repeated_header_rows=0,
            )
        ),
    }
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell(*label, row_span=5, separator=separator),
                        _cell("p0000-001/r1/c1"),
                    ]
                },
                {"source": "p0000-001/r2"},
                {"cells": [_cell("p0001-001/r0/c1")]},
                {"cells": [_cell(patterns)]},
                {"cells": [_cell("p0002-001/r0/c1")]},
            ]
        )
    )

    mock, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    for index in (0, 1):
        assert all(
            passed and attempts == 1 for _, passed, attempts in _break_checks(index)
        )
    assert len([one for one in mock.requests if one.agent == "joiner"]) == 1
    assert _rows(document, "u-p0000-001") == [
        ["Week", "Topic"],
        ["Week 1 and review", "Counting"],
        ["Number bonds"],
        ["Shapes"],
        ["Patterns"],
        ["Sorting"],
    ]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    cell = joined.table.rows[1][0]
    assert cell.row_span == 5
    assert [
        f"p{one.page_index:04d}-001/r{one.row}/c{one.cell}" for one in cell.sources
    ] == label
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert all(check.passed and check.attempts == 1 for check in record.checks)
    assert [
        (one.page_index, one.item, one.row, one.cell, one.reason)
        for one in document.left_out
    ] == left_out
    assert [issue.check for issue in document.issues] == []


def test_a_label_s_text_over_an_empty_cell_goes_on_from_both_cells(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A label given as its text over an empty cell goes on from the empty cell.

    The earlier page gives the week label's column as ``Week 1`` over an empty cell
    in the table's last row, and the label goes on as ``and more``. The page-break
    judge's rules say to name the cell in the last row, and the verdict does. The
    first answer's spanning cell holds both cells of the earlier page, top to
    bottom, then the later cell, and it passes every check.
    """

    pages = [
        page_answer(
            page_item(
                "table",
                table=_spanning_table(
                    [["Week", "Topic"], ["Week 1", "Counting"], [None, "Number bonds"]]
                ),
            )
        ),
        page_answer(
            page_item(
                "table",
                table=_spanning_table(
                    [[("and more", 2), "Shapes"], ["Patterns"]], header_rows=0
                ),
            )
        ),
    ]
    verdict = continuing(
        piece(
            "append_rows",
            "p0000-001",
            "p0001-001",
            continuing_cells=[
                {
                    "earlier_cell": 0,
                    "earlier_row": 2,
                    "later_cell": 0,
                    "text_join": None,
                }
            ],
            repeated_header_rows=0,
        )
    )
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell(
                            "p0000-001/r1/c0",
                            "p0000-001/r2/c0",
                            "p0001-001/r0/c0",
                            row_span=4,
                            separator="space",
                        ),
                        _cell("p0000-001/r1/c1"),
                    ]
                },
                {"cells": [_cell("p0000-001/r2/c1")]},
                {"cells": [_cell("p0001-001/r0/c1")]},
                {"source": "p0001-001/r1"},
            ]
        )
    )

    mock, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    (judge,) = [one for one in mock.requests if one.break_index == 0]
    assert any(
        "name the cell in the table's last row, even when it is empty" in text
        for text in _request_texts(judge)
    )
    assert all(passed and attempts == 1 for _, passed, attempts in _break_checks(0))
    assert _rows(document, "u-p0000-001") == [
        ["Week", "Topic"],
        ["Week 1 and more", "Counting"],
        ["Number bonds"],
        ["Shapes"],
        ["Patterns"],
    ]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    label = joined.table.rows[1][0]
    assert label.row_span == 4
    assert [(one.page_index, one.row, one.cell) for one in label.sources] == [
        (0, 1, 0),
        (0, 2, 0),
        (1, 0, 0),
    ]
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert all(check.passed and check.attempts == 1 for check in record.checks)
    assert [issue.check for issue in document.issues] == []


def test_a_label_that_goes_on_into_a_split_row_is_one_spanning_cell_over_the_merged_row(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A label that goes on into a row the next break splits is one cell.

    The first break's verdict says the ``Reading`` label goes on into the second
    page's one row, which the second break splits. The first answer puts the label
    in one spanning cell over its rows on all three pages, down to the merged row,
    and it passes every check.
    """

    pages, verdicts = _on_then_split_plan(
        continuing=continuing,
        page_answer=page_answer,
        page_item=page_item,
        piece=piece,
    )

    mock, document = assemble_pdf(
        pages, verdicts, chain_answers={"u-p0000-001": _on_then_split_chain(3)}
    )

    for index in (0, 1):
        assert all(
            passed and attempts == 1 for _, passed, attempts in _break_checks(index)
        )
    assert len([one for one in mock.requests if one.agent == "joiner"]) == 1
    assert _rows(document, "u-p0000-001") == [
        ["Strand", "Skills"],
        ["Reading and viewing", "Phonics"],
        ["Read aloud"],
        ["Retell a story"],
        ["Writing", "Write a list"],
    ]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    label = joined.table.rows[1][0]
    assert label.row_span == 3
    assert [(one.page_index, one.row, one.cell) for one in label.sources] == [
        (0, 1, 0),
        (1, 0, 0),
        (2, 0, 0),
    ]
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert all(check.passed and check.attempts == 1 for check in record.checks)
    assert document.left_out == []
    assert [issue.check for issue in document.issues] == []


@pytest.mark.parametrize(
    ("plan", "wrong", "right", "problem", "expected", "left_out"),
    [
        pytest.param(
            partial(_split_then_on_plan, cell_join="space", middle="and viewing"),
            _chain(
                _table_unit(
                    [
                        {"source": "p0000-001/r0"},
                        {"source": "p0000-001/r1"},
                        {"cells": [_cell("p0000-001/r2/c1", "p0001-001/r0/c1")]},
                        {
                            "cells": [
                                _cell(
                                    "p0000-001/r2/c0",
                                    "p0001-001/r0/c0",
                                    "p0002-001/r0/c0",
                                    row_span=2,
                                ),
                                _cell("p0001-001/r1/c0"),
                            ]
                        },
                        {"cells": [_cell("p0002-001/r0/c1")]},
                    ]
                )
            ),
            _split_then_on_chain(
                "p0000-001/r2/c0",
                "p0001-001/r0/c0",
                "p0002-001/r0/c0",
                separator=None,
            ),
            "the cell that holds p0001-001/r0/c0, which goes on past the break, also "
            "holds p0000-001/r2/c0, and it must hold cells only of p0001-001, "
            "p0002-001",
            [
                ["Strand", "Skills"],
                ["Listening", "Retell a story"],
                ["Reading and viewing (contd)", "Read a short story"],
                ["Read a poem"],
                ["Write a list"],
            ],
            [],
            id="the label starts a row below the merged row",
        ),
        pytest.param(
            _on_then_split_plan,
            _on_then_split_chain(2),
            _on_then_split_chain(3),
            "row 3 of the table unit that holds both, its one row with cells of "
            "both, misses p0001-001/r0/c0, p0002-001/r0/c0, and with the spanning "
            "cells whose rows include it, it must hold each cell of p0001-001/r0 and "
            "p0002-001/r0 that is not left out",
            [
                ["Strand", "Skills"],
                ["Reading and viewing", "Phonics"],
                ["Read aloud"],
                ["Retell a story"],
                ["Writing", "Write a list"],
            ],
            [],
            id="the label ends above the merged row",
        ),
        pytest.param(
            partial(_split_then_on_plan, cell_join="repeat", middle="Reading"),
            _chain(
                _table_unit(
                    [
                        {"source": "p0000-001/r0"},
                        {"source": "p0000-001/r1"},
                        {
                            "cells": [
                                _cell("p0000-001/r2/c0", row_span=2),
                                _cell("p0000-001/r2/c1", "p0001-001/r0/c1"),
                            ]
                        },
                        {"cells": [_cell("p0001-001/r1/c0")]},
                        {"source": "p0002-001/r0"},
                    ]
                )
            ),
            _split_then_on_chain(
                "p0000-001/r2/c0", "p0002-001/r0/c0", separator="space"
            ),
            "p0002-001/r0/c0 goes on from the left-out cell p0001-001/r0/c0, so a "
            "cell of its own must hold it, not the copied row p0002-001/r0",
            [
                ["Strand", "Skills"],
                ["Listening", "Retell a story"],
                ["Reading (contd)", "Read a short story"],
                ["Read a poem"],
                ["Write a list"],
            ],
            [(1, "p0001-001", 0, 0, "repeat_cell")],
            id="a copied row holds the label's later cell",
        ),
    ],
)
def test_a_label_through_a_split_row_off_the_merged_row_or_in_a_copied_row_is_sent_back(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    expected: list[list[str]],
    left_out: list[tuple[int, str, int, int, str]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    plan: Callable[..., tuple[list[dict[str, object]], dict[int, object]]],
    problem: str,
    right: dict[str, object],
    wrong: dict[str, object],
) -> None:
    """A label through a split row whose cell misses the merged row is sent back.

    The label sits in a row split at one break and goes on past another. The first
    answer starts the label's cell a row below the merged row, ends it above the
    merged row, or copies whole the row of a later cell that goes on from a cell
    the split row leaves out. ``verdict_joins`` fails it once, saying what is wrong,
    and the second answer is right and kept.
    """

    pages, verdicts = plan(
        continuing=continuing,
        page_answer=page_answer,
        page_item=page_item,
        piece=piece,
    )

    mock, document = assemble_pdf(
        pages, verdicts, chain_answers={"u-p0000-001": [wrong, right]}
    )

    for index in verdicts:
        assert all(
            passed and attempts == 1 for _, passed, attempts in _break_checks(index)
        )
    first, second = [request for request in mock.requests if request.agent == "joiner"]
    sent_back = [text for text in _request_texts(second) if "verdict_joins:" in text]
    assert not [text for text in _request_texts(first) if "verdict_joins:" in text]
    assert len(sent_back) == 1
    assert problem in sent_back[0]
    assert _rows(document, "u-p0000-001") == expected
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert ("verdict_joins", True, 2) in [
        (one.name, one.passed, one.attempts) for one in record.checks
    ]
    assert [
        (one.page_index, one.item, one.row, one.cell, one.reason)
        for one in document.left_out
    ] == left_out
    assert [issue.check for issue in document.issues] == []


def test_a_later_table_kept_only_in_a_spanning_cell_joins_on_the_first_answer(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A later table whose one kept cell goes in the label's spanning cell joins.

    The later page is one row: an empty cell under the week label, which goes on,
    and ``Number bonds`` printed again, a ``repeat`` cell join of the split row.
    The verdicts leave every other cell of the later table out, so the spanning
    cell holds all that is kept of it. The first answer passes every check and the
    table unit holds both tables.
    """

    pages = _week_pages(
        [[None, "Number bonds"]], page_answer=page_answer, page_item=page_item
    )
    verdict = continuing(
        piece(
            "merge_split_row",
            "p0000-001",
            "p0001-001",
            cell_joins=[None, "repeat"],
            continuing_cells=[
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": None,
                }
            ],
            repeated_header_rows=0,
        )
    )
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell("p0000-001/r1/c0", "p0001-001/r0/c0", row_span=2),
                        _cell("p0000-001/r1/c1"),
                    ]
                },
                {"source": "p0000-001/r2"},
            ]
        )
    )

    mock, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": chain}
    )

    assert all(passed and attempts == 1 for _, passed, attempts in _break_checks(0))
    assert len([one for one in mock.requests if one.agent == "joiner"]) == 1
    assert _rows(document, "u-p0000-001") == [
        ["Week", "Topic"],
        ["Week 1", "Counting"],
        ["Number bonds"],
    ]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    label = joined.table.rows[1][0]
    assert label.row_span == 2
    assert [(one.page_index, one.row, one.cell) for one in label.sources] == [
        (0, 1, 0),
        (1, 0, 0),
    ]
    assert [unit.id for unit in document.units] == ["u-p0000-001"]
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert all(check.passed and check.attempts == 1 for check in record.checks)
    assert [
        (one.page_index, one.item, one.row, one.cell, one.reason)
        for one in document.left_out
    ] == [(1, "p0001-001", 0, 1, "repeat_cell")]
    assert [issue.check for issue in document.issues] == []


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


def test_a_caption_opening_a_page_links_to_the_figure_ending_the_page_before(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A verdict's caption link points the caption's unit at the figure's unit.

    The first page ends with a chart, and the second opens with its source line,
    which page extraction flagged as naming a figure on the page before. The
    verdict links them and says nothing continues. The caption's unit names the
    chart's unit in ``caption_of``, and the domain schema's and projection's
    requests show it on the caption's line as they show a caption on its own page.
    No unit is joined, moved out of reading order or put under another section.
    """

    pages = [
        page_answer(
            page_item(label="Heading", role="heading", text="Outlook"),
            page_item(text="Growth picks up next year."),
            page_item("figure", **_figure("A line chart of growth by country.")),
        ),
        page_answer(
            page_item(
                caption_of_page="before",
                label="other",
                role="caption",
                text="Source: National Treasury",
            ),
            page_item(text="The region grows faster than the world."),
        ),
    ]
    verdict = {
        "caption_links": [{"caption": "p0001-001", "items": ["p0000-003"]}],
        "containers": [],
        "continues": False,
        "mismatched_boxes": [],
        "pieces": [],
        "reason": "The source line names the chart on the page before.",
    }
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-001"}],
        "unmatched": [],
    }

    mock, document = assemble_pdf(pages, {0: verdict}, outline_answers=[outline])

    assert find_unit(document, "u-p0001-001").caption_of == ["u-p0000-003"]
    assert [
        (
            unit.id,
            unit.joined,
            [piece.item for piece in unit.pieces],
            unit.section_path,
            unit.caption_of,
        )
        for unit in document.units
    ] == [
        ("u-p0000-001", False, ["p0000-001"], [], None),
        ("u-p0000-002", False, ["p0000-002"], ["u-p0000-001"], None),
        ("u-p0000-003", False, ["p0000-003"], ["u-p0000-001"], None),
        ("u-p0001-001", False, ["p0001-001"], ["u-p0000-001"], ["u-p0000-003"]),
        ("u-p0001-002", False, ["p0001-002"], ["u-p0000-001"], None),
    ]
    assert document.issues == []
    for agent in ("projector", "proposer"):
        lines = [
            line
            for request in mock.requests
            if request.agent == agent
            for text in _request_texts(request)
            for line in text.splitlines()
            if line.startswith('{"unit": "u-p0001-001"')
        ]
        assert lines, agent
        assert all(
            '"section": "u-p0000-001", "caption_of": ["u-p0000-003"]' in line
            for line in lines
        ), lines


def test_a_caption_link_naming_page_furniture_is_skipped_with_an_issue(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """Assembly skips a caption link to page furniture and lists the skipped link.

    The caption at the foot of the first page is linked to a logo drawn as a
    figure at the top of the second page, which page extraction gave as page
    furniture. The verdict is kept with no retry. The caption's unit names no unit,
    and ``document.json`` lists the link as ``verdict_not_applied``.
    """

    pages = [
        page_answer(
            page_item(text="Growth picks up next year."),
            page_item(
                caption_of_page="after",
                label="other",
                role="caption",
                text="Figure 2: Growth projections",
            ),
        ),
        page_answer(
            page_item(
                "figure",
                **_figure(
                    "The county's logo.", label="Page furniture", role="artifact"
                ),
            ),
            page_item(text="The region grows faster than the world."),
        ),
    ]
    verdict = {
        "caption_links": [{"caption": "p0000-002", "items": ["p0001-001"]}],
        "containers": [],
        "continues": False,
        "mismatched_boxes": [],
        "pieces": [],
        "reason": "The caption names the figure on the next page.",
    }

    _, document = assemble_pdf(
        pages, {0: verdict}, run={"advanced": {"page_breaks": {"check_retries": 0}}}
    )

    assert all(unit.caption_of is None for unit in document.units)
    assert [
        (issue.check, issue.page_index, issue.details, issue.message)
        for issue in document.issues
        if issue.step == "assembly"
    ] == [
        (
            "verdict_not_applied",
            0,
            {
                "field": "caption_links[0]",
                "item": "p0001-001",
                "pages": [0, 1],
                "verdict": "kept",
            },
            "pages 1 and 2: verdict_not_applied: in the kept verdict, caption_links[0] "
            "names p0001-001, which is page furniture, so assembly skips it",
        )
    ]


def test_a_sub_list_that_runs_over_two_breaks_keeps_its_depth_on_each_page(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A sub-list that opens one page and goes on over the next stays one level in.

    Entry "10." ends the first page with a lead-in, and its sub-list opens the
    second page at level 0. It goes on over the third page, again from level 0
    there, where its entry "iii." holds a list of its own at level 1. The verdicts
    give a level change of 1, then 0. Every sub-list entry sits at level 1 and the
    list in "iii." at level 2, each with the marker and text of its page.
    """

    pages = [
        page_answer(
            page_item(
                "list",
                entries=_entries(
                    ("9.", 0, "Raise revenue."),
                    ("10.", 0, "The paper aims to:"),
                ),
            )
        ),
        page_answer(
            page_item(
                "list",
                entries=_entries(("i.", 0, "cut waste;"), ("ii.", 0, "pay arrears;")),
            )
        ),
        page_answer(
            page_item(
                "list",
                entries=_entries(
                    ("iii.", 0, "fund projects in"),
                    ("a.", 1, "health;"),
                    ("b.", 1, "roads."),
                ),
            )
        ),
    ]
    verdicts = {
        0: continuing(piece("new_entry", "p0000-001", "p0001-001", level_change=1)),
        1: continuing(piece("new_entry", "p0001-001", "p0002-001", level_change=0)),
    }
    chain = _chain(
        _list_unit(
            "p0000-001.1",
            "p0000-001.2",
            "p0001-001.1",
            "p0001-001.2",
            "p0002-001.1",
            "p0002-001.2",
            "p0002-001.3",
        )
    )

    _, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    unit = find_unit(document, "u-p0000-001")
    assert unit.entries is not None
    assert [(entry.level, entry.marker, entry.text.text) for entry in unit.entries] == [
        (0, "9.", "Raise revenue."),
        (0, "10.", "The paper aims to:"),
        (1, "i.", "cut waste;"),
        (1, "ii.", "pay arrears;"),
        (1, "iii.", "fund projects in"),
        (2, "a.", "health;"),
        (2, "b.", "roads."),
    ]
    assert [unit.id for unit in document.units] == ["u-p0000-001"]
    assert document.issues == []


def test_a_nested_list_carried_on_by_a_new_entry_keeps_its_depth_after_the_break(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Entries that carry on a list two levels in keep that depth and go back out.

    The first page ends in entry "i.", at level 2 under "a." under "1.". The second
    page opens with its next entry "ii." and then "b.", which the page gives levels
    1 and 0. The verdict says "ii." is the next entry of the same list. So "ii."
    sits at level 2 and "b." at level 1, under "1." again.
    """

    pages = [
        page_answer(
            page_item(
                "list",
                entries=_entries(
                    ("1.", 0, "Collect revenue:"),
                    ("a.", 1, "from local taxes:"),
                    ("i.", 2, "land rates;"),
                ),
            )
        ),
        page_answer(
            page_item(
                "list",
                entries=_entries(
                    ("ii.", 1, "business permits;"), ("b.", 0, "from fees.")
                ),
            )
        ),
    ]
    verdicts = {
        0: continuing(piece("new_entry", "p0000-001", "p0001-001", level_change=0))
    }
    chain = _chain(
        _list_unit(
            "p0000-001.1", "p0000-001.2", "p0000-001.3", "p0001-001.1", "p0001-001.2"
        )
    )

    _, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    unit = find_unit(document, "u-p0000-001")
    assert unit.entries is not None
    assert [(entry.level, entry.marker) for entry in unit.entries] == [
        (0, "1."),
        (1, "a."),
        (2, "i."),
        (2, "ii."),
        (1, "b."),
    ]
    assert document.issues == []


def test_a_nested_entry_cut_by_the_break_keeps_its_depth_after_the_break(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """An entry cut by the break keeps its depth, and so do the entries after it.

    The first page ends partway through "a.", at level 1. The second page opens
    with the rest of that entry and then "b.", both at level 0 there. The verdict
    carries the entry on. The joined entry sits at level 1, and "b." with it.
    """

    pages = [
        page_answer(
            page_item(
                "list",
                entries=_entries(
                    ("1.", 0, "Collect revenue:"), ("a.", 1, "from local")
                ),
            )
        ),
        page_answer(
            page_item(
                "list", entries=_entries(("", 0, "taxes;"), ("b.", 0, "from fees."))
            )
        ),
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
        )
    }
    chain = {
        "joined": True,
        "reason": "The entry carries on.",
        "units": [
            {
                "entries": [
                    {"separator": None, "sources": ["p0000-001.1"]},
                    {"separator": None, "sources": ["p0000-001.2", "p0001-001.1"]},
                    {"separator": None, "sources": ["p0001-001.2"]},
                ],
                "item": None,
                "kind": "list",
                "table": None,
                "text": None,
            }
        ],
    }

    _, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    unit = find_unit(document, "u-p0000-001")
    assert unit.entries is not None
    assert [(entry.level, entry.marker, entry.text.text) for entry in unit.entries] == [
        (0, "1.", "Collect revenue:"),
        (1, "a.", "from local taxes;"),
        (1, "b.", "from fees."),
    ]
    assert document.issues == []


def test_a_sub_list_under_a_nested_entry_goes_back_out_to_each_outer_list(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """After a sub-list, entries go back to their parent's list or one further out.

    The first page ends with "a.", at level 1, leading in to a sub-list. The second
    page gives the sub-list "i." and "ii." level 2, then "b." level 1 and "2."
    level 0. The verdict gives a level change of 1. The sub-list sits under "a.",
    "b." in the parent's list and "2." in the outermost list.
    """

    pages = [
        page_answer(
            page_item(
                "list",
                entries=_entries(("1.", 0, "Collect revenue:"), ("a.", 1, "by:")),
            )
        ),
        page_answer(
            page_item(
                "list",
                entries=_entries(
                    ("i.", 2, "billing;"),
                    ("ii.", 2, "audits."),
                    ("b.", 1, "Report."),
                    ("2.", 0, "Spend."),
                ),
            )
        ),
    ]
    verdicts = {
        0: continuing(piece("new_entry", "p0000-001", "p0001-001", level_change=1))
    }
    chain = _chain(
        _list_unit(
            "p0000-001.1",
            "p0000-001.2",
            "p0001-001.1",
            "p0001-001.2",
            "p0001-001.3",
            "p0001-001.4",
        )
    )

    _, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    unit = find_unit(document, "u-p0000-001")
    assert unit.entries is not None
    assert [(entry.level, entry.marker) for entry in unit.entries] == [
        (0, "1."),
        (1, "a."),
        (2, "i."),
        (2, "ii."),
        (1, "b."),
        (0, "2."),
    ]
    assert document.issues == []


def test_a_list_under_a_heading_that_ends_the_page_stays_out_of_the_heading(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A piece from a heading into the list after the break fails and is skipped.

    The first page ends with the lettered heading "i) Industrial Deepening", and
    the second page opens with its bullets at level 0, then the next heading "ii)
    Agro-processing". The kept verdict, with no retry, joins the heading to the
    bullets as a new entry one level deeper. ``joins`` fails strictly, naming both
    roles, and no other check fails. Assembly skips the piece with one
    ``verdict_not_applied`` issue. The heading stays a heading unit and an outline
    node, and the bullets stay a list of their own at their page levels, in the
    heading's section.
    """

    pages = [
        page_answer(
            page_item(label="Heading", role="heading", text="3.1.8 Priorities"),
            page_item(text="The sector has five priorities."),
            page_item(label="Heading", role="heading", text="i) Industrial Deepening"),
        ),
        page_answer(
            page_item(
                "list",
                entries=_entries(
                    ("•", 0, "Build two industrial parks."),
                    ("•", 0, "Open a leather plant."),
                ),
            ),
            page_item(label="Heading", role="heading", text="ii) Agro-processing"),
            page_item(text="Value addition grows."),
        ),
    ]
    verdict = continuing(piece("new_entry", "p0000-003", "p0001-001", level_change=1))
    outline = {
        "left_out": [],
        "nodes": [
            {"parent": None, "unit": "u-p0000-001"},
            {"parent": "u-p0000-001", "unit": "u-p0000-003"},
            {"parent": "u-p0000-001", "unit": "u-p0001-002"},
        ],
        "unmatched": [],
    }

    _, document = assemble_pdf(
        pages,
        {0: verdict},
        outline_answers=[outline],
        run={"advanced": {"page_breaks": {"check_retries": 0}}},
    )

    break_file = json.loads(
        Path("out/page_breaks/0000-0001.json").read_text(encoding="utf-8")
    )
    failed = {
        check["name"]: check["failures"]
        for check in break_file["checks"]
        if not check["passed"]
    }
    assert list(failed) == ["joins"]
    ((failure,),) = failed.values()
    assert failure["strict"] is True
    assert failure["message"].startswith(
        "joins: piece 1 (p0000-003 to p0001-001) ends in p0000-003, a heading item, "
        "and starts in p0001-001, a body item, but a piece joins items of one role"
    )
    assert [
        (issue.check, issue.details, issue.message)
        for issue in document.issues
        if issue.step == "assembly"
    ] == [
        (
            "verdict_not_applied",
            {
                "field": "pieces[0]",
                "item": "p0000-003",
                "pages": [0, 1],
                "verdict": "kept",
            },
            "pages 1 and 2: verdict_not_applied: in the kept verdict, pieces[0] ends "
            "in p0000-003, a heading item, and starts in p0001-001, a body item, but "
            "a piece joins items of one role, so assembly skips the piece",
        )
    ]
    assert [
        (unit.id, unit.role, unit.joined, unit.section_path) for unit in document.units
    ] == [
        ("u-p0000-001", "heading", False, []),
        ("u-p0000-002", "body", False, ["u-p0000-001"]),
        ("u-p0000-003", "heading", False, ["u-p0000-001"]),
        ("u-p0001-001", "body", False, ["u-p0000-001", "u-p0000-003"]),
        ("u-p0001-002", "heading", False, ["u-p0000-001"]),
        ("u-p0001-003", "body", False, ["u-p0000-001", "u-p0001-002"]),
    ]
    bullets = find_unit(document, "u-p0001-001")
    assert bullets.entries is not None
    assert [(entry.level, entry.text.text) for entry in bullets.entries] == [
        (0, "Build two industrial parks."),
        (0, "Open a leather plant."),
    ]


@pytest.mark.parametrize(
    ("earlier", "level_change", "message"),
    [
        pytest.param(
            _entries(("10.", 0, "The paper aims to:")),
            2,
            "pieces[0] has level_change 2, but an entry sits at most one level below "
            "the entry before it, so assembly keeps the levels of p0001-001 as its "
            "page gives them",
            id="two-levels-deeper",
        ),
        pytest.param(
            _entries(("10.", 0, "The paper aims to:")),
            -1,
            "pieces[0] would put entries of p0001-001 at level -1, below level 0, so "
            "assembly keeps the levels of p0001-001 as its page gives them",
            id="below-level-0",
        ),
    ],
)
def test_a_level_change_assembly_cannot_apply_keeps_the_page_levels_with_an_issue(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    earlier: list[dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    level_change: int,
    message: str,
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A level change that would put an entry too deep or below 0 is not applied.

    The first page ends with "10." at level 0, and the second page opens with "i."
    and "ii." at level 0. The kept verdict, with no retry, makes "i." two levels
    deeper than "10.", or one level further out, which would put it below level 0.
    The list is still joined, each entry keeps its page's level, and
    ``document.json`` lists the piece as ``verdict_not_applied``.
    """

    pages = [
        page_answer(page_item("list", entries=earlier)),
        page_answer(
            page_item(
                "list",
                entries=_entries(("i.", 0, "cut waste;"), ("ii.", 0, "pay arrears.")),
            )
        ),
    ]
    verdicts = {
        0: continuing(
            piece("new_entry", "p0000-001", "p0001-001", level_change=level_change)
        )
    }
    chain = _chain(_list_unit("p0000-001.1", "p0001-001.1", "p0001-001.2"))

    _, document = assemble_pdf(
        pages,
        verdicts,
        chain_answers={"u-p0000-001": chain},
        run={"advanced": {"page_breaks": {"check_retries": 0}}},
    )

    unit = find_unit(document, "u-p0000-001")
    assert unit.entries is not None
    assert (unit.joined, [entry.level for entry in unit.entries]) == (True, [0, 0, 0])
    (issue,) = [issue for issue in document.issues if issue.step == "assembly"]
    assert (issue.check, issue.page_index) == ("verdict_not_applied", 0)
    assert issue.message == (
        f"pages 1 and 2: verdict_not_applied: in the kept verdict, {message}"
    )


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


def test_a_picture_placed_in_a_table_cell_is_listed_by_that_cell(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A picture in a one-page table's cell stays a figure that the cell lists.

    The page answer places the picture in row 1, cell 1 of its table by the
    table's ref. The page file names the table by its item ID, the page-break
    request shows that cell with the figure, and the table unit's cell lists the
    figure's unit, which stays in the flow after the table.
    """

    pages = [
        _pictures_pages(page_answer=page_answer, page_item=page_item)[0],
        page_answer(page_item(text="The end.")),
    ]

    mock, document = assemble_pdf(pages)

    stored = json.loads(Path("out/pages/0000.json").read_text(encoding="utf-8"))
    assert stored["items"][1]["figure"]["cell"] == {
        "cell": 1,
        "row": 1,
        "table": "p0000-001",
    }
    (judge,) = [one for one in mock.requests if one.break_index == 0]
    assert any(
        '"cell": {"table": "p0000-001", "row": 1, "cell": 1}' in text
        for text in _request_texts(judge)
    )
    table_unit = find_unit(document, "u-p0000-001")
    assert table_unit.table is not None
    assert [[one.figures for one in row] for row in table_unit.table.rows] == [
        [[], []],
        [[], ["u-p0000-002"]],
    ]
    assert [(unit.id, unit.kind) for unit in document.units] == [
        ("u-p0000-001", "table"),
        ("u-p0000-002", "figure"),
        ("u-p0001-001", "text"),
    ]


def test_a_reading_on_a_later_page_keeps_its_ranges_in_the_joined_table_s_rows(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A crossing answer on the second page follows its rows into the joined table.

    The second page repeats the header row, then writes "go now home" across a
    printed rule: the second "go" of one cell, "now" in the cell below and "home"
    back in the first. After the rows join, the reading names the joined table's
    rows 2 and 3 with the same character ranges, keeps its separators and each
    piece's page source, and reads as written. The cells keep their own text.
    """

    later = table([["Question", "Answer"], ["Why", "go go home"], ["Then", "now"]])
    later["readings"] = [
        {
            "pieces": [
                {"cell": 1, "occurrence": 1, "row": 1, "separator": "", "text": "go"},
                {"cell": 1, "occurrence": 0, "row": 2, "separator": " ", "text": "now"},
                {
                    "cell": 1,
                    "occurrence": 0,
                    "row": 1,
                    "separator": " ",
                    "text": "home",
                },
            ]
        }
    ]
    pages = [
        page_answer(
            page_item("table", table=table([["Question", "Answer"], ["Name", "Ana"]]))
        ),
        page_answer(page_item("table", table=later)),
    ]
    verdicts = {
        0: continuing(
            piece("append_rows", "p0000-001", "p0001-001", repeated_header_rows=1)
        )
    }
    chain = {
        "joined": True,
        "reason": "One table over two pages.",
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
                            "p0000-001/r0",
                            "p0000-001/r1",
                            "p0001-001/r1",
                            "p0001-001/r2",
                        )
                    ],
                },
                "text": None,
            }
        ],
    }

    _, document = assemble_pdf(pages, verdicts, chain_answers={"u-p0000-001": chain})

    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert [
        [None if one.text is None else one.text.text for one in row]
        for row in joined.table.rows
    ] == [
        ["Question", "Answer"],
        ["Name", "Ana"],
        ["Why", "go go home"],
        ["Then", "now"],
    ]
    (reading,) = joined.table.readings
    assert (reading.ordinal, reading.pages, reading.text) == (0, [1], "go now home")
    assert [
        (
            one.row,
            one.cell,
            one.start,
            one.end,
            one.separator,
            (one.source.page_index, one.source.item, one.source.row, one.source.cell),
        )
        for one in reading.pieces
    ] == [
        (2, 1, 3, 5, "", (1, "p0001-001", 1, 1)),
        (3, 1, 0, 3, " ", (1, "p0001-001", 2, 1)),
        (2, 1, 6, 10, " ", (1, "p0001-001", 1, 1)),
    ]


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


@pytest.mark.parametrize(
    ("label_row", "later_row", "check", "problems"),
    [
        pytest.param(
            [
                _cell(
                    "p0000-001/r1/c0",
                    "p0001-001/r0/c0",
                    "p0000-001/r1/c1",
                    row_span=4,
                    separator="space",
                )
            ],
            [_cell("p0001-001/r0/c1")],
            "verdict_joins",
            [
                "it must list each table's cells together, the tables in page order",
                "p0000-001/r1/c1 comes after p0000-001/r1/c0, so it must start in row "
                "3 of p0000-001",
            ],
            id="it holds another earlier cell",
        ),
        pytest.param(
            [_cell("p0000-001/r1/c0", row_span=4), _cell("p0000-001/r1/c1")],
            [_cell("p0001-001/r0/c0"), _cell("p0001-001/r0/c1")],
            "verdict_joins",
            ["so the cell that holds p0000-001/r1/c0 must hold p0001-001/r0/c0 too"],
            id="it sits apart from its later cell",
        ),
        pytest.param(
            [
                _cell("p0000-001/r1/c0", "p0001-001/r0/c0", row_span=2),
                _cell("p0000-001/r1/c1"),
            ],
            [_cell("p0001-001/r0/c1")],
            "verdict_joins",
            [
                "spans rows 1 to 2 of the table unit that holds both, and cells from "
                "the page rows of p0001-001/r0/c0 are in rows 3 and 4"
            ],
            id="it ends above rows of the cells beside it",
        ),
        pytest.param(
            [_cell("p0000-001/r1/c0", row_span=4), _cell("p0000-001/r1/c1")],
            [_cell("p0001-001/r0/c1")],
            "coverage",
            ["p0001-001/r0/c0"],
            id="the later cell is lost",
        ),
    ],
)
def test_a_spanning_cell_that_breaks_its_rules_is_sent_back_with_what_it_breaks(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    check: str,
    continuing: Callable[..., dict[str, object]],
    label_row: list[dict[str, object]],
    later_row: list[dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    problems: list[str],
) -> None:
    """An answer that keeps a continuing cell the wrong way is sent back.

    The week label goes on past the break with more text, beside a new row. The
    first answer's cell for the label breaks one rule of a spanning cell, or loses
    the label's later text, so the named check fails and the retry says what is
    wrong. The second answer is right and kept.
    """

    pages = _label_pages("and patterns", page_answer=page_answer, page_item=page_item)
    verdict = continuing(
        piece(
            "append_rows",
            "p0000-001",
            "p0001-001",
            continuing_cells=[
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": "space",
                }
            ],
            repeated_header_rows=0,
        )
    )

    def answer(
        label: list[dict[str, object]], later: list[dict[str, object]]
    ) -> dict[str, object]:
        """Write the chain answer with these cells in the label's row and the next."""

        return _chain(
            _table_unit(
                [
                    {"source": "p0000-001/r0"},
                    {"cells": label},
                    {"source": "p0000-001/r2"},
                    {"cells": later},
                    {"source": "p0001-001/r1"},
                ]
            )
        )

    right = answer(
        [
            _cell("p0000-001/r1/c0", "p0001-001/r0/c0", row_span=4),
            _cell("p0000-001/r1/c1"),
        ],
        [_cell("p0001-001/r0/c1")],
    )

    mock, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={"u-p0000-001": [answer(label_row, later_row), right]},
    )

    first, second = [request for request in mock.requests if request.agent == "joiner"]
    sent_back = [text for text in _request_texts(second) if f"{check}:" in text]
    assert not [text for text in _request_texts(first) if f"{check}:" in text]
    assert len(sent_back) == 1
    assert all(problem in sent_back[0] for problem in problems)
    assert _rows(document, "u-p0000-001") == [
        ["Week", "Topic"],
        ["Week 1 and patterns", "Counting"],
        ["Number bonds"],
        ["Shapes"],
        ["Patterns"],
    ]
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert (check, True, 2) in [
        (one.name, one.passed, one.attempts) for one in record.checks
    ]
    assert [issue.check for issue in document.issues] == []


@pytest.mark.parametrize(
    ("later_tables", "cells", "wrong", "right", "problem", "expected", "left_out"),
    [
        pytest.param(
            [
                [[("Week 1", 2), "Shapes"], ["Patterns"]],
                [["and review", "Sorting"]],
            ],
            [
                [
                    {
                        "earlier_cell": 0,
                        "earlier_row": 1,
                        "later_cell": 0,
                        "text_join": "repeat",
                    }
                ],
                [
                    {
                        "earlier_cell": 0,
                        "earlier_row": 0,
                        "later_cell": 0,
                        "text_join": "space",
                    }
                ],
            ],
            _chain(
                _table_unit(
                    [
                        {"source": "p0000-001/r0"},
                        {
                            "cells": [
                                _cell("p0000-001/r1/c0", row_span=4),
                                _cell("p0000-001/r1/c1"),
                            ]
                        },
                        {"source": "p0000-001/r2"},
                        {"cells": [_cell("p0001-001/r0/c1")]},
                        {"source": "p0001-001/r1"},
                        {
                            "cells": [
                                _cell("p0002-001/r0/c0"),
                                _cell("p0002-001/r0/c1"),
                            ]
                        },
                    ]
                )
            ),
            _chain(
                _table_unit(
                    [
                        {"source": "p0000-001/r0"},
                        {
                            "cells": [
                                _cell("p0000-001/r1/c0", "p0002-001/r0/c0", row_span=5),
                                _cell("p0000-001/r1/c1"),
                            ]
                        },
                        {"source": "p0000-001/r2"},
                        {"cells": [_cell("p0001-001/r0/c1")]},
                        {"source": "p0001-001/r1"},
                        {"cells": [_cell("p0002-001/r0/c1")]},
                    ]
                )
            ),
            "p0000-001/r1/c0 goes on past the break with p0002-001/r0/c0, so the cell "
            "that holds p0000-001/r1/c0 must hold p0002-001/r0/c0 too",
            [
                ["Week", "Topic"],
                ["Week 1 and review", "Counting"],
                ["Number bonds"],
                ["Shapes"],
                ["Patterns"],
                ["Sorting"],
            ],
            [(1, "p0001-001", 0, 0, "repeat_cell")],
            id="the label is split around the middle page's repeat",
        ),
        pytest.param(
            [[["Shapes"], ["Patterns"]]],
            [
                [
                    {
                        "earlier_cell": 0,
                        "earlier_row": 1,
                        "later_cell": None,
                        "text_join": None,
                    }
                ]
            ],
            _chain(
                _table_unit(
                    [
                        {"source": "p0000-001/r0"},
                        {"source": "p0000-001/r1"},
                        {"source": "p0000-001/r2"},
                        {"source": "p0001-001/r0"},
                        {"source": "p0001-001/r1"},
                    ]
                )
            ),
            _chain(
                _table_unit(
                    [
                        {"source": "p0000-001/r0"},
                        {
                            "cells": [
                                _cell("p0000-001/r1/c0", row_span=4),
                                _cell("p0000-001/r1/c1"),
                            ]
                        },
                        {"source": "p0000-001/r2"},
                        {"source": "p0001-001/r0"},
                        {"source": "p0001-001/r1"},
                    ]
                )
            ),
            "p0000-001/r1/c0 goes on past the break, so a cell of its own must hold "
            "it, not the copied row p0000-001/r1",
            [
                ["Week", "Topic"],
                ["Week 1", "Counting"],
                ["Number bonds"],
                ["Shapes"],
                ["Patterns"],
            ],
            [],
            id="a copied row holds the label",
        ),
        pytest.param(
            [[[("and patterns", 2), "Shapes"], ["Patterns"]]],
            [
                [
                    {
                        "earlier_cell": 0,
                        "earlier_row": 1,
                        "later_cell": 0,
                        "text_join": "space",
                    }
                ]
            ],
            _chain(
                _table_unit(
                    [
                        {"source": "p0000-001/r0"},
                        {"cells": [_cell("p0000-001/r1/c1")]},
                        {
                            "cells": [
                                _cell("p0000-001/r1/c0", "p0001-001/r0/c0", row_span=3),
                                _cell("p0000-001/r2/c0"),
                            ]
                        },
                        {"cells": [_cell("p0001-001/r0/c1")]},
                        {"source": "p0001-001/r1"},
                    ]
                )
            ),
            _week_chain("p0000-001/r1/c0", "p0001-001/r0/c0"),
            "the cell that holds p0000-001/r1/c0 spans rows 2 to 4 of the table unit "
            "that holds both, and cells from the page rows of p0000-001/r1/c0 are in "
            "row 1, which must lie within its rows",
            [
                ["Week", "Topic"],
                ["Week 1 and patterns", "Counting"],
                ["Number bonds"],
                ["Shapes"],
                ["Patterns"],
            ],
            [],
            id="the label starts a row below its earlier rows",
        ),
        pytest.param(
            [[[("Week 1", 2), "Shapes"], ["Patterns"]]],
            [
                [
                    {
                        "earlier_cell": 0,
                        "earlier_row": 1,
                        "later_cell": 0,
                        "text_join": "repeat",
                    }
                ]
            ],
            _week_chain("p0000-001/r1/c0", row_span=2),
            _week_chain("p0000-001/r1/c0"),
            "the cell that holds p0000-001/r1/c0 spans rows 1 to 2 of the table unit "
            "that holds both, and cells from the page rows of p0001-001/r0/c0, which "
            "the verdicts leave out, are in rows 3 and 4, which must lie within its "
            "rows",
            [
                ["Week", "Topic"],
                ["Week 1", "Counting"],
                ["Number bonds"],
                ["Shapes"],
                ["Patterns"],
            ],
            [(1, "p0001-001", 0, 0, "repeat_cell")],
            id="the label ends at the break beside its repeat's rows",
        ),
        pytest.param(
            [[[("and patterns", 2), "Shapes"], ["Patterns"]]],
            [
                [
                    {
                        "earlier_cell": 0,
                        "earlier_row": 1,
                        "later_cell": 0,
                        "text_join": "space",
                    }
                ]
            ],
            _chain(
                _table_unit(
                    [
                        {"source": "p0000-001/r0"},
                        {"cells": [_cell("p0000-001/r1/c1")]},
                        {"source": "p0000-001/r2"},
                        {"cells": [_cell("p0001-001/r0/c1")]},
                        {"source": "p0001-001/r1"},
                    ]
                ),
                _table_unit(
                    [{"cells": [_cell("p0000-001/r1/c0", "p0001-001/r0/c0")]}],
                    header_rows=0,
                ),
            ),
            _week_chain("p0000-001/r1/c0", "p0001-001/r0/c0"),
            "the cell that holds p0000-001/r1/c0, which goes on past the break, is in "
            "units[1], and it must be in units[0], the table unit that holds both",
            [
                ["Week", "Topic"],
                ["Week 1 and patterns", "Counting"],
                ["Number bonds"],
                ["Shapes"],
                ["Patterns"],
            ],
            [],
            id="the label is in a table unit of its own",
        ),
    ],
)
def test_a_spanning_cell_that_misses_its_page_rows_or_place_is_sent_back(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    cells: list[list[dict[str, object]]],
    continuing: Callable[..., dict[str, object]],
    expected: list[list[str]],
    later_tables: list[list[list[str | tuple[str | None, int] | None]]],
    left_out: list[tuple[int, str, int, int, str]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    problem: str,
    right: dict[str, object],
    wrong: dict[str, object],
) -> None:
    """An answer whose label cell breaks a rule checked page by page is sent back.

    The week label goes on past each break. The first answer splits the label
    around a middle page that prints it again, copies the label's row whole, starts
    the label a row below its earlier rows, ends it at the break beside the rows of
    its left-out repeat, or puts it in a table unit of its own. ``verdict_joins``
    fails it once, saying what is wrong, and the second answer is right and kept.
    """

    pages = _week_pages(*later_tables, page_answer=page_answer, page_item=page_item)
    verdicts = {
        index: continuing(
            piece(
                "append_rows",
                f"p{index:04d}-001",
                f"p{index + 1:04d}-001",
                continuing_cells=break_cells,
                repeated_header_rows=0,
            )
        )
        for index, break_cells in enumerate(cells)
    }

    mock, document = assemble_pdf(
        pages, verdicts, chain_answers={"u-p0000-001": [wrong, right]}
    )

    for index in range(len(cells)):
        assert all(
            passed and attempts == 1 for _, passed, attempts in _break_checks(index)
        )
    first, second = [request for request in mock.requests if request.agent == "joiner"]
    sent_back = [text for text in _request_texts(second) if "verdict_joins:" in text]
    assert not [text for text in _request_texts(first) if "verdict_joins:" in text]
    assert len(sent_back) == 1
    assert problem in sent_back[0]
    assert _rows(document, "u-p0000-001") == expected
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert ("verdict_joins", True, 2) in [
        (one.name, one.passed, one.attempts) for one in record.checks
    ]
    assert [
        (one.page_index, one.item, one.row, one.cell, one.reason)
        for one in document.left_out
    ] == left_out
    assert [issue.check for issue in document.issues] == []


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
                    "readings": [],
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


def test_a_styled_cell_that_goes_on_past_a_break_keeps_both_pages_runs_and_its_fill(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
) -> None:
    """With ``styles`` on, a label joined by ``continuing_cells`` keeps every run.

    The pink label cell ``Week 1``, in bold, goes on past the break as ``and
    patterns`` with ``patterns`` in italics, joined with a space. The joined cell
    holds both runs on the same characters and the fill of its first source cell.
    """

    pages: list[dict[str, Any]] = _label_pages(
        "and patterns", page_answer=page_answer, page_item=page_item
    )
    for page in pages:
        for item in page["items"]:
            for row in item["table"]["rows"]:
                for cell in row:
                    cell.update(fill=None, styles=None)
    label = pages[0]["items"][0]["table"]["rows"][1][0]
    label.update(fill="#F4B6C2", styles=[style_piece("Week 1", bold=True)])
    pages[1]["items"][0]["table"]["rows"][0][0]["styles"] = [
        style_piece("and "),
        style_piece("patterns", italic=True),
    ]
    verdict = continuing(
        piece(
            "append_rows",
            "p0000-001",
            "p0001-001",
            continuing_cells=[
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": "space",
                }
            ],
            repeated_header_rows=0,
        )
    )
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell("p0000-001/r1/c0", "p0001-001/r0/c0", row_span=4),
                        _cell("p0000-001/r1/c1"),
                    ]
                },
                {"source": "p0000-001/r2"},
                {"cells": [_cell("p0001-001/r0/c1")]},
                {"source": "p0001-001/r1"},
            ]
        )
    )

    _, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={"u-p0000-001": chain},
        run={"styles": True},
    )

    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    cell = joined.table.rows[1][0]
    assert cell.text is not None
    assert cell.text.text == "Week 1 and patterns"
    assert [
        (cell.text.text[run.start : run.end], run.bold, run.italic)
        for run in cell.text.styles
    ] == [("Week 1", True, False), ("patterns", False, True)]
    assert cell.fill == "#f4b6c2"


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
                    "readings": [],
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


def test_a_table_joined_from_a_heading_item_is_a_table_unit_and_no_outline_node(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A table whose first piece is a heading item takes the table's role and label.

    A box drawn as a frame on the earlier page holds only its title, extracted as
    a heading, and the box goes on as a table on the later page. The answer puts
    the title in the table's first row. The joined unit is a table with the table
    item's role and label, so the outline request lists only the real heading, the
    outline has one node, and no unit sits under the table. The frame is only on
    the earlier page, so the one issue says that the pieces' boxes differ.
    """

    pages = [
        page_answer(
            page_item(label="Heading", role="heading", text="Unit 1"),
            page_item(
                container="b1", label="Heading", role="heading", text="Term plan"
            ),
            containers=[("b1", "Box")],
        ),
        page_answer(
            page_item("table", table=table([["Week", "Topic"], ["1", "Counting"]])),
            page_item(text="Teach each topic in order."),
        ),
    ]
    verdict = {
        "caption_links": [],
        "containers": [],
        "continues": False,
        "mismatched_boxes": [{"earlier": "p0000-c01", "later": "p0001-001"}],
        "pieces": [],
        "reason": "The box carries on, drawn as a frame and then as a table.",
    }
    chain = _chain(
        _table_unit(
            [
                {"cells": [_cell("p0000-002", col_span=2)]},
                {"source": "p0001-001/r0"},
                {"source": "p0001-001/r1"},
            ],
            header_rows=2,
        )
    )
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-001"}],
        "unmatched": [],
    }

    mock, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={"u-p0000-002": chain},
        outline_answers=[outline],
    )

    joined = find_unit(document, "u-p0000-002")
    assert (joined.kind, joined.role, joined.label) == ("table", "body", "Body")
    assert [(one.page_index, one.item) for one in joined.pieces] == [
        (0, "p0000-002"),
        (1, "p0001-001"),
    ]
    (request,) = [one for one in mock.requests if one.agent == "outliner"]
    texts = "\n".join(_request_texts(request))
    assert "u-p0000-001" in texts
    assert "u-p0000-002" not in texts
    assert [node.unit for node in document.outline.nodes] == ["u-p0000-001"]
    assert [(unit.id, unit.section_path) for unit in document.units] == [
        ("u-p0000-001", []),
        ("u-p0000-002", ["u-p0000-001"]),
        ("u-p0001-002", ["u-p0000-001"]),
    ]
    (issue,) = document.issues
    assert (issue.check, issue.details["unit"]) == ("container_ancestry", "u-p0000-002")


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
    assert [(step.name, step.status) for step in record.steps[-3:]] == [
        ("assembly", "completed"),
        ("schema", "completed"),
        ("projection", "completed"),
    ]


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
                    "cell": None,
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


@pytest.mark.parametrize(
    ("earlier", "later", "cells", "rows", "expected", "spanning"),
    [
        pytest.param(
            [
                ["Unit", "Week", "Topic"],
                [("Unit 1", 3), ("Week 1", 2), "Counting"],
                ["Number bonds"],
                ["Week 2", "Shapes"],
            ],
            [[(None, 2), (None, 2), "Patterns"], ["Sorting"]],
            [
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": None,
                },
                {
                    "earlier_cell": 0,
                    "earlier_row": 3,
                    "later_cell": 1,
                    "text_join": None,
                },
            ],
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell("p0000-001/r1/c0", "p0001-001/r0/c0", row_span=5),
                        _cell("p0000-001/r1/c1", row_span=2),
                        _cell("p0000-001/r1/c2"),
                    ]
                },
                {"source": "p0000-001/r2"},
                {
                    "cells": [
                        _cell("p0000-001/r3/c0", "p0001-001/r0/c1", row_span=3),
                        _cell("p0000-001/r3/c1"),
                    ]
                },
                {"cells": [_cell("p0001-001/r0/c2")]},
                {"source": "p0001-001/r1"},
            ],
            [
                ["Unit", "Week", "Topic"],
                ["Unit 1", "Week 1", "Counting"],
                ["Number bonds"],
                ["Week 2", "Shapes"],
                ["Patterns"],
                ["Sorting"],
            ],
            [
                (1, 0, 5, [(0, 1, 0), (1, 0, 0)]),
                (3, 0, 3, [(0, 3, 0), (1, 0, 1)]),
            ],
            id="a label inside another that starts lower",
        ),
        pytest.param(
            [
                ["Unit", "Week", "Topic"],
                [("Unit 1", 2), ("Week 1", 2), "Counting"],
                ["Number bonds"],
            ],
            [[(None, 2), (None, 2), "Shapes"], ["Patterns"]],
            [
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": None,
                },
                {
                    "earlier_cell": 1,
                    "earlier_row": 1,
                    "later_cell": 1,
                    "text_join": None,
                },
            ],
            [
                {"source": "p0000-001/r0"},
                {
                    "cells": [
                        _cell("p0000-001/r1/c0", "p0001-001/r0/c0", row_span=4),
                        _cell("p0000-001/r1/c1", "p0001-001/r0/c1", row_span=4),
                        _cell("p0000-001/r1/c2"),
                    ]
                },
                {"source": "p0000-001/r2"},
                {"cells": [_cell("p0001-001/r0/c2")]},
                {"source": "p0001-001/r1"},
            ],
            [
                ["Unit", "Week", "Topic"],
                ["Unit 1", "Week 1", "Counting"],
                ["Number bonds"],
                ["Shapes"],
                ["Patterns"],
            ],
            [
                (1, 0, 4, [(0, 1, 0), (1, 0, 0)]),
                (1, 1, 4, [(0, 1, 1), (1, 0, 1)]),
            ],
            id="two labels that start in one row",
        ),
    ],
)
def test_labels_side_by_side_or_one_inside_another_each_keep_a_spanning_cell(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    cells: list[dict[str, object]],
    continuing: Callable[..., dict[str, object]],
    earlier: list[list[str | tuple[str | None, int] | None]],
    expected: list[list[str]],
    find_unit: Callable[[DocumentFile, str], Unit],
    later: list[list[str | tuple[str | None, int] | None]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    rows: list[dict[str, object]],
    spanning: list[tuple[int, int, int, list[tuple[int, int, int]]]],
) -> None:
    """Two labels that go on past a break each keep a spanning cell of their own.

    A unit label and a week label go on past the break, the week label starting in
    the unit label's row or in a lower row inside it. The later page gives an empty
    cell under each. The first answer puts each label in its own spanning cell over
    its rows on both pages, and it passes every check.
    """

    pages = [
        page_answer(page_item("table", table=_spanning_table(earlier))),
        page_answer(page_item("table", table=_spanning_table(later, header_rows=0))),
    ]
    verdict = continuing(
        piece(
            "append_rows",
            "p0000-001",
            "p0001-001",
            continuing_cells=cells,
            repeated_header_rows=0,
        )
    )

    mock, document = assemble_pdf(
        pages, {0: verdict}, chain_answers={"u-p0000-001": _chain(_table_unit(rows))}
    )

    assert all(passed and attempts == 1 for _, passed, attempts in _break_checks(0))
    assert len([one for one in mock.requests if one.agent == "joiner"]) == 1
    assert _rows(document, "u-p0000-001") == expected
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert [
        (
            row,
            position,
            joined.table.rows[row][position].row_span,
            [
                (one.page_index, one.row, one.cell)
                for one in joined.table.rows[row][position].sources
            ],
        )
        for row, position, _, _ in spanning
    ] == spanning
    (record,) = [
        answer for answer in document.assembly.answers if answer.kind == "chain"
    ]
    assert all(check.passed and check.attempts == 1 for check in record.checks)
    assert [issue.check for issue in document.issues] == []


def test_pictures_placed_in_a_joined_table_s_cells_are_listed_by_the_cells_holding_them(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Pictures placed in a joined table's cells are listed where their cells go.

    The table goes on with its header row repeated, and each page places a picture
    in its row's second cell. The joiner request offers neither picture. The answer
    copies the earlier page's row whole and lists the later page's row cell by
    cell. Each cell that holds a picture's page cell lists that picture, and both
    pictures stay figure units in the flow.
    """

    pages = _pictures_pages(page_answer=page_answer, page_item=page_item)
    verdict = continuing(
        piece("append_rows", "p0000-001", "p0001-001", repeated_header_rows=1)
    )
    chain = _chain(
        _table_unit(
            [
                {"source": "p0000-001/r0"},
                {"source": "p0000-001/r1"},
                {"cells": [_cell("p0001-001/r1/c0"), _cell("p0001-001/r1/c1")]},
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
    assert offered == ["none", "none"]
    joined = find_unit(document, "u-p0000-001")
    assert joined.table is not None
    assert _rows(document, "u-p0000-001") == [
        ["Animal", "Picture"],
        ["Cat", None],
        ["Dog", None],
    ]
    assert [[one.figures for one in row] for row in joined.table.rows] == [
        [[], []],
        [[], ["u-p0000-002"]],
        [[], ["u-p0001-002"]],
    ]
    assert [(unit.id, unit.kind) for unit in document.units] == [
        ("u-p0000-001", "table"),
        ("u-p0000-002", "figure"),
        ("u-p0001-002", "figure"),
    ]
    assert [issue.check for issue in document.issues] == []


def test_styled_text_joined_over_a_hyphen_keeps_its_runs_on_the_same_letters(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
) -> None:
    """With ``styles`` on, a join that drops a hyphen and spaces moves the runs too.

    ``URGEN-`` in bold red ends the first page, and ``  TLY`` in bold red starts the
    second after two spaces. The joined text loses the hyphen and the spaces, its
    bold red run covers ``URGENTLY`` as one run, and the underlined word after the
    seam keeps its letters.
    """

    red = {"bold": True, "color": "#C00000"}
    pages = [
        page_answer(
            page_item(
                styles=[style_piece("Refer the child "), style_piece("URGEN-", **red)],
                text="Refer the child URGEN-",
            )
        ),
        page_answer(
            page_item(
                styles=[
                    style_piece("  "),
                    style_piece("TLY", **red),
                    style_piece(" to "),
                    style_piece("hospital", underline=True),
                ],
                text="  TLY to hospital",
            )
        ),
    ]
    verdict = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="dehyphenate")
    )

    _, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={"u-p0000-001": _chain(_text_unit("p0000-001", "p0001-001"))},
        run={"styles": True},
    )

    joined = find_unit(document, "u-p0000-001").text
    assert joined is not None
    assert joined.text == "Refer the child URGENTLY to hospital"
    assert [
        (joined.text[run.start : run.end], run.bold, run.underline, run.color)
        for run in joined.styles
    ] == [("URGENTLY", True, False, "#c00000"), ("hospital", False, True, None)]


def test_a_space_joined_between_two_bold_stretches_is_bold_with_them(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    find_unit: Callable[[DocumentFile, str], Unit],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
) -> None:
    """With ``styles`` on, a space added between two bold stretches is bold too.

    ``Give ORS`` ends the first page with ``ORS`` in bold, and ``NOW and refer``
    starts the second with ``NOW`` in bold. The space the join adds sits between two
    bold letters, so the joined text has one bold run over ``ORS NOW``.
    """

    pages = [
        page_answer(
            page_item(
                styles=[style_piece("Give "), style_piece("ORS", bold=True)],
                text="Give ORS",
            )
        ),
        page_answer(
            page_item(
                styles=[style_piece("NOW", bold=True), style_piece(" and refer")],
                text="NOW and refer",
            )
        ),
    ]
    verdict = continuing(
        piece("continue_text", "p0000-001", "p0001-001", text_join="space")
    )

    _, document = assemble_pdf(
        pages,
        {0: verdict},
        chain_answers={"u-p0000-001": _chain(_text_unit("p0000-001", "p0001-001"))},
        run={"styles": True},
    )

    joined = find_unit(document, "u-p0000-001").text
    assert joined is not None
    assert joined.text == "Give ORS NOW and refer"
    assert [(joined.text[run.start : run.end], run.bold) for run in joined.styles] == [
        ("ORS NOW", True)
    ]
