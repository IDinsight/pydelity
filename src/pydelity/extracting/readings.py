"""Resolve crossing handwriting against the physical table before saving a page."""

# Package Library
from pydelity.extracting.schemas import (
    AnswerReadingPiece,
    AnswerTable,
    Reading,
    ReadingPiece,
)
from pydelity.styles import StyledText, runs_from_pieces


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
