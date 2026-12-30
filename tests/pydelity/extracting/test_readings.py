"""Tests for handwriting that crosses printed cells, read as one ordered answer.

A reading lists pieces of a table's own cells in reading order. Each piece names a
row, a cell, an exact slice of that cell's text, which match of that slice it is,
and what goes before it.
"""

# Standard Library
from collections.abc import Callable

# Third Party Library
import pytest

# Package Library
from pydelity.extracting.readings import resolve_readings
from pydelity.extracting.schemas import AnswerItem, AnswerTable, PageAnswer, PageContext
from pydelity.extracting.text_layer import PageText
from pydelity.extracting.validators import check_content

# A form row with a checked and an unchecked option, and an answer written across
# the printed rule between its two rows.
_ROWS = [["☑ Yes", "go go home"], ["☐ No", "now"]]


def _piece(
    row: int, cell: int, text: str, *, occurrence: int = 0, separator: str = ""
) -> dict[str, object]:
    """Write one piece of a reading.

    Parameters
    ----------
    row
        The piece's row, from 0.
    cell
        The piece's cell in that row, from 0.
    text
        The exact slice of the cell's text.
    occurrence
        Which match of the slice in the cell it is, from 0.
    separator
        What goes before the piece: empty, a space or a newline.

    Returns
    -------
    dict[str, object]
        The piece, as JSON-ready data.
    """

    return {
        "cell": cell,
        "occurrence": occurrence,
        "row": row,
        "separator": separator,
        "text": text,
    }


def _table(
    table: Callable[..., dict[str, object]], *readings: list[dict[str, object]]
) -> dict[str, object]:
    """Write the form table with the given readings.

    Parameters
    ----------
    table
        The fixture that writes a table.
    *readings
        Each reading's pieces.

    Returns
    -------
    dict[str, object]
        The table, with no header row.
    """

    written = table(_ROWS, header_rows=0)
    written["readings"] = [{"pieces": pieces} for pieces in readings]
    return written


def test_a_reading_across_a_rule_finds_each_piece_s_own_match_in_order(
    table: Callable[..., dict[str, object]],
) -> None:
    """A reading that goes down a row and back resolves each piece where it is.

    The answer reads "go now home": the second "go" of the first row's cell, then
    "now" in the cell below, then "home" back in the first cell. Each piece gets
    the offsets of that match in its own cell, in the reading's order, and the
    table's cells and option marks are left as they are.
    """

    answer_table = AnswerTable.model_validate(
        _table(
            table,
            [
                _piece(0, 1, "go", occurrence=1),
                _piece(1, 1, "now", separator=" "),
                _piece(0, 1, "home", separator=" "),
            ],
        )
    )

    readings, problems = resolve_readings(answer_table)

    assert problems == []
    (reading,) = readings
    assert [
        (piece.row, piece.cell, piece.start, piece.end, piece.separator)
        for piece in reading.pieces
    ] == [(0, 1, 3, 5, ""), (1, 1, 0, 3, " "), (0, 1, 6, 10, " ")]
    assert [[cell.text for cell in row] for row in answer_table.rows] == _ROWS


@pytest.mark.parametrize(
    ("pieces", "problem"),
    [
        (
            [_piece(0, 1, "go"), _piece(0, 1, "home", separator=" ")],
            "must cross at least two distinct listed cells",
        ),
        (
            [_piece(0, 1, "go"), _piece(1, 1, "never", separator=" ")],
            "must cite exact nonempty occurrences in listed cells",
        ),
    ],
    ids=["one_cell", "text_not_in_the_cell"],
)
def test_a_reading_in_one_cell_or_with_text_the_cell_lacks_is_sent_back(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    answer_item: Callable[..., AnswerItem],
    no_page_text: PageText,
    page_context: Callable[..., PageContext],
    pieces: list[dict[str, object]],
    problem: str,
    table: Callable[..., dict[str, object]],
) -> None:
    """A reading that crosses no rule, or names text no cell holds, fails strictly.

    The page check sends the answer back with the reading's problem, so no reading
    is kept that joins one cell's text or adds words the page does not show.
    """

    answer = PageAnswer(
        column_order=None,
        containers=[],
        items=[
            answer_item(
                kind="table", ref="form", table=_table(table, pieces), text=None
            )
        ],
    )

    failures = check_content(answer, page_context(), no_page_text)

    assert [(failure.message, failure.strict) for failure in failures] == [
        (f"content: item 'form' has a table that has readings[0] that {problem}", True)
    ]


def test_two_readings_that_share_characters_are_both_dropped(
    table: Callable[..., dict[str, object]],
) -> None:
    """Two readings that both use "now" are both left out, with a problem each.

    A third reading that uses other characters of the same cells is kept, so one
    overlap does not discard every reading of the table.
    """

    answer_table = AnswerTable.model_validate(
        _table(
            table,
            [_piece(0, 1, "go"), _piece(1, 1, "now", separator=" ")],
            [_piece(0, 1, "home"), _piece(1, 1, "now", separator=" ")],
            [_piece(0, 0, "Yes"), _piece(1, 0, "No", separator=" ")],
        )
    )

    readings, problems = resolve_readings(answer_table)

    assert problems == [
        "has readings[0] that reuses a character range",
        "has readings[1] that reuses a character range",
    ]
    assert [[piece.text for piece in reading.pieces] for reading in readings] == [
        ["Yes", "No"]
    ]
