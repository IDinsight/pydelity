"""Check physical table grids and resolve handwriting across listed cells."""

# Standard Library
from collections import Counter, deque
from collections.abc import Collection, Sequence
from typing import NamedTuple, Protocol

# Package Library
from pydelity.extracting.schemas import (
    AnswerReadingPiece,
    AnswerTable,
    PageFile,
    Reading,
    ReadingPiece,
)
from pydelity.review import Reason
from pydelity.styles import StyledText, runs_from_pieces


class _GridCell(Protocol):
    """Dimensions shared by extracted, copied and rebuilt cells."""

    col_span: int
    row_span: int


class _Span(NamedTuple):
    """Columns [start, stop) occupied by a cell up to, but excluding, row bottom."""

    start: int
    stop: int
    bottom: int


def _check_overlap(
    *,
    index: int,
    pieces: list[ReadingPiece],
    problems: dict[int, Reason],
    used: dict[tuple[int, int, int], int],
) -> None:
    """Reject reused characters within or between readings."""

    for piece in pieces:
        for position in range(piece.start, piece.end):
            key = (piece.row, piece.cell, position)
            if key in used:
                problems[index] = problems[used[key]] = Reason(
                    condition="overlap", message="reuses a character range"
                )
            else:
                used[key] = index


def _next_column(*, above: deque[_Span], column: int) -> int:
    """Skip the contiguous run of occupied columns from earlier rows."""

    while above and above[0].start <= column:
        column = max(column, above.popleft().stop)
    return column


def _piece(piece: AnswerReadingPiece, *, table: AnswerTable) -> ReadingPiece | None:
    """Count exact matches by starting position, including overlapping matches."""

    if not 0 <= piece.row < len(table.rows) or not 0 <= piece.cell < len(
        table.rows[piece.row]
    ):
        return None
    cell = table.rows[piece.row][piece.cell]
    if not cell.text or not piece.text.strip() or piece.occurrence < 0:
        return None
    start = -1
    for _ in range(piece.occurrence + 1):
        start = cell.text.find(piece.text, start + 1)
        if start < 0:
            return None
    end = start + len(piece.text)
    styled = StyledText(
        runs=tuple(runs_from_pieces(cell.styles, text=cell.text)), text=cell.text
    )
    return ReadingPiece(
        **piece.model_dump(),
        end=end,
        start=start,
        styles=list(styled.slice(end=end, start=start).runs),
    )


def _problem(pieces: list[ReadingPiece]) -> Reason | None:
    """Check the sequence independently of the other readings."""

    if len({(p.row, p.cell) for p in pieces}) < 2:  # noqa: PLR2004
        return Reason(
            condition="single_cell",
            message="must cross at least two distinct listed cells",
        )
    if pieces[0].separator or any(p.separator not in ("", " ", "\n") for p in pieces):
        return Reason(
            condition="separator",
            message="requires an empty first separator, then empty, space or newline",
        )
    return None


def grid_problems(
    rows: Sequence[Sequence[_GridCell]], *, header_rows: int, joined: bool = False
) -> tuple[int, list[Reason]]:
    """Find what is wrong with a table's rows and spans.

    Parameters
    ----------
    rows
        The table's rows.
    header_rows
        How many rows are headers.
    joined
        Whether the rows come from several pages, which can use different columns.

    Returns
    -------
    tuple[int, list[Reason]]
        The number of columns and the problems found.
    """

    if not rows:
        return 0, [Reason(condition="no_rows", message="has no rows")]
    if not any(rows):
        return 0, [Reason(condition="no_cells", message="has no cells")]
    widths, problems, _ = place_cells(joined=joined, rows=rows)
    # The parts of a joined table can use different column layouts. Each
    # row must still be occupied all the way through its last span.
    if joined and 0 in widths:
        problems.append(
            Reason(condition="empty_row", message="has a row with no cells or spans")
        )
    if not joined and len(set(widths)) > 1:
        problems.append(
            Reason(
                condition="row_widths",
                message=f"has rows covering different numbers of columns, {widths}",
            )
        )
    if not 0 <= header_rows <= len(rows):
        problems.append(
            Reason(
                condition="header_count",
                message=f"has header_rows {header_rows}, outside 0 to {len(rows)}",
            )
        )
    return max(widths), problems


def grids_checked(page: PageFile) -> bool:
    """Tell whether a page file lists every problem its tables have.

    Parameters
    ----------
    page
        The saved page.

    Returns
    -------
    bool
        Whether each problem is among the file's saved failures.
    """

    problems = Counter(
        problem.message
        for item in page.items
        if item.table is not None
        for problem in grid_problems(
            header_rows=item.table.header_rows, rows=item.table.rows
        )[1]
    )
    if not problems:
        return True
    if page.verification is not None and page.verification.correction_applied:
        return False

    # The saved items have IDs in place of the original refs. Count each
    # problem separately, including duplicates on different tables.
    reported = Counter(
        failure.message.removeprefix(
            f"content: item {failure.details.get('item_ref')!r} has a table that "
        )
        for check in page.checks
        if check.name == "content" and not check.passed
        for failure in check.failures
        if failure.strict
    )
    return problems <= reported


def place_cells(
    rows: Sequence[Sequence[_GridCell]],
    *,
    joined: bool,
    boundaries: Collection[int] = (),
) -> tuple[list[int], list[Reason], dict[int, list[tuple[int, int]]]]:
    """Lay a table's cells on a grid, as HTML does, and measure each row.

    Each listed cell starts at the first free column. Track spans as intervals
    so a large span costs no more space than a small one.

    Parameters
    ----------
    rows
        The listed cells of each row in order.
    joined
        Whether the answer names source cells instead of giving their text.
    boundaries
        Rows whose column intervals are needed to check a continuation.

    Returns
    -------
    tuple[list[int], list[Reason], dict[int, list[tuple[int, int]]]]
        Row widths, any grid problems and the half-open column intervals of
        listed cells in each requested row, in source order.
    """

    problems: list[Reason] = []
    columns: dict[int, list[tuple[int, int]]] = {index: [] for index in boundaries}
    spans: list[_Span] = []
    widths: list[int] = []
    for row_index, row in enumerate(rows):
        above = deque(sorted(spans))
        spans = [span for span in spans if span.bottom > row_index + 1]
        column = 0
        for cell_index, cell in enumerate(row):
            if cell.row_span < 1 or cell.col_span < 1:
                problems.append(
                    Reason(
                        condition=f"invalid_span:{row_index}:{cell_index}",
                        message=f"has a span below 1 in row {row_index + 1}",
                    )
                )
                continue
            bottom = row_index + cell.row_span
            if bottom > len(rows):
                problems.append(
                    Reason(
                        condition=f"past_end:{row_index}:{cell_index}",
                        message=f"has a cell in row {row_index + 1} that spans past "
                        "the last row",
                    )
                )
            column = _next_column(above=above, column=column)
            stop = column + cell.col_span
            if above and above[0].start < stop:
                problems.append(
                    Reason(
                        condition=f"overlap:{row_index}:{cell_index}",
                        message=f"has a cell in row {row_index + 1} that overlaps "
                        "another",
                    )
                )
            if cell.row_span > 1:
                spans.append(_Span(bottom=bottom, start=column, stop=stop))
            if row_index in columns:
                columns[row_index].append((column, stop))
            column = stop

        # Once the listed cells run out, only adjacent spans can finish the row.
        for span in above:
            if span.start > column:
                blank = (
                    "Keep the source cell"
                    if joined
                    else "Include a cell with null text"
                )
                problems.append(
                    Reason(
                        condition=f"gap:{row_index}:{column}",
                        message=f"leaves column {column + 1} in row {row_index + 1} "
                        "uncovered. "
                        f"{blank} for a printed blank",
                    )
                )
            column = max(column, span.stop)
        widths.append(column)
    return widths, problems, columns


def resolve_readings(table: AnswerTable) -> tuple[list[Reading], list[str]]:
    """Give complete readings and the explanations for rejected readings."""

    readings, problems = resolved_readings(table)
    return readings, [problem.message for problem in problems]


def resolved_readings(table: AnswerTable) -> tuple[list[Reading], list[Reason]]:
    """Keep only complete readings, excluding both sides of any overlap.

    Parameters
    ----------
    table
        The table, with the readings that cross its cells.

    Returns
    -------
    tuple[list[Reading], list[Reason]]
        The readings to keep, and what is wrong with each of the others.
    """

    readings: list[Reading] = []
    problems: dict[int, Reason] = {}
    used: dict[tuple[int, int, int], int] = {}
    for index, reading in enumerate(table.readings):
        pieces = [p for part in reading.pieces if (p := _piece(part, table=table))]
        readings.append(Reading(pieces=pieces))
        if len(pieces) != len(reading.pieces):
            problems[index] = Reason(
                condition="unmatched_piece",
                message="must cite exact nonempty occurrences in listed cells",
            )
        elif problem := _problem(pieces):
            problems[index] = problem
        else:
            _check_overlap(index=index, pieces=pieces, problems=problems, used=used)
    return (
        [r for i, r in enumerate(readings) if i not in problems],
        [
            Reason(
                condition=f"reading:{i}:{problem.condition}",
                message=f"has readings[{i}] that {problem}",
            )
            for i, problem in sorted(problems.items())
        ],
    )
