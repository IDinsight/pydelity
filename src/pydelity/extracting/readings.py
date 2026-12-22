"""Check physical table grids and resolve handwriting across listed cells."""

# Standard Library
from collections import Counter, deque
from typing import NamedTuple

# Package Library
from pydelity.extracting.schemas import (
    AnswerReadingPiece,
    AnswerTable,
    PageFile,
    Reading,
    ReadingPiece,
    Table,
)
from pydelity.styles import StyledText, runs_from_pieces


class _Span(NamedTuple):
    """Columns [start, stop) occupied by a cell up to, but excluding, row bottom."""

    start: int
    stop: int
    bottom: int


def _check_overlap(
    *,
    index: int,
    pieces: list[ReadingPiece],
    problems: dict[int, str],
    used: dict[tuple[int, int, int], int],
) -> None:
    """Reject reused characters within or between readings."""

    for piece in pieces:
        for position in range(piece.start, piece.end):
            key = (piece.row, piece.cell, position)
            if key in used:
                problems[index] = problems[used[key]] = "reuses a character range"
            else:
                used[key] = index


def _grid_problems(table: AnswerTable | Table) -> tuple[int, list[str]]:
    """Measure a proposed or saved table and check that each row is complete."""

    if not table.rows:
        return 0, ["has no rows"]
    if not any(table.rows):
        return 0, ["has no cells"]
    widths, problems = _place_cells(table)
    if len(set(widths)) > 1:
        problems.append(f"has rows covering different numbers of columns, {widths}")
    return max(widths), problems


def _grids_checked(page: PageFile) -> bool:
    """Require each grid failure on a retained original to have been reported."""

    problems = Counter(
        problem
        for item in page.items
        if item.table is not None
        for problem in _grid_problems(item.table)[1]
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


def _place_cells(table: AnswerTable | Table) -> tuple[list[int], list[str]]:
    """Lay a table's cells on a grid, as HTML does, and measure each row.

    Each listed cell starts at the first free column. Track spans as intervals
    so a large span costs no more space than a small one.

    Parameters
    ----------
    table
        The table.

    Returns
    -------
    tuple[list[int], list[str]]
        Each row's width and any gaps, overlaps or invalid spans.
    """

    problems: list[str] = []
    spans: list[_Span] = []
    widths: list[int] = []
    for row_index, row in enumerate(table.rows):
        above = deque(sorted(spans))
        spans = [span for span in spans if span.bottom > row_index + 1]
        column = 0
        for cell in row:
            if cell.row_span < 1 or cell.col_span < 1:
                problems.append(f"has a span below 1 in row {row_index + 1}")
                continue
            bottom = row_index + cell.row_span
            if bottom > len(table.rows):
                problems.append(
                    f"has a cell in row {row_index + 1} that spans past the last row"
                )
            while above and above[0].start <= column:
                column = max(column, above.popleft().stop)
            stop = column + cell.col_span
            if above and above[0].start < stop:
                problems.append(
                    f"has a cell in row {row_index + 1} that overlaps another"
                )
            if cell.row_span > 1:
                spans.append(_Span(bottom=bottom, start=column, stop=stop))
            column = stop

        # Once the listed cells run out, only adjacent spans can finish the row.
        for span in above:
            if span.start > column:
                problems.append(
                    f"leaves column {column + 1} in row {row_index + 1} uncovered. "
                    "Include a cell with null text for a printed blank"
                )
            column = max(column, span.stop)
        widths.append(column)
    return widths, problems


def _problem(pieces: list[ReadingPiece]) -> str | None:
    """Check the sequence independently of the other readings."""

    if len({(p.row, p.cell) for p in pieces}) < 2:  # noqa: PLR2004
        return "must cross at least two distinct listed cells"
    if pieces[0].separator or any(p.separator not in ("", " ", "\n") for p in pieces):
        return "requires an empty first separator, then empty, space or newline"
    return None


def resolve_readings(table: AnswerTable) -> tuple[list[Reading], list[str]]:
    """Keep only complete readings, excluding both sides of any overlap."""

    readings: list[Reading] = []
    problems: dict[int, str] = {}
    used: dict[tuple[int, int, int], int] = {}
    for index, reading in enumerate(table.readings):
        pieces = [p for part in reading.pieces if (p := _piece(part, table=table))]
        readings.append(Reading(pieces=pieces))
        if len(pieces) != len(reading.pieces):
            problems[index] = "must cite exact nonempty occurrences in listed cells"
        elif problem := _problem(pieces):
            problems[index] = problem
        else:
            _check_overlap(index=index, pieces=pieces, problems=problems, used=used)
    return (
        [r for i, r in enumerate(readings) if i not in problems],
        [
            f"has readings[{i}] that {problem}"
            for i, problem in sorted(problems.items())
        ],
    )
