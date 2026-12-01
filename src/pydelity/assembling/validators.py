"""Assembly's checks on a chain's answer.

Pydantic checks only the answer's shape. The checks test it against the chain: every
reference names the chain's content in a place its kind allows and nothing the
verdicts leave out (``references``), each unit fills the field its kind uses
(``kinds``), every piece of the chain's content that is not left out is in exactly
one unit (``coverage``), and the units keep what each piece of the verdicts says
(``verdict_joins``). While retries remain, an answer that fails a check is sent back
to the model. An answer that still fails one is not used, and the chain stays split.

Nothing is compared with the survey, the contents pages or the bookmarks. Each check
returns every failure it finds, so one retry message can name them all. A failure
gives the reference or unit it is about in ``details``, and the page it is on in
``page_index`` when one applies.
"""

# Standard Library
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise
from typing import Literal

# Package Library
from pydelity.assembling.chains import ChainContext, Reference
from pydelity.assembling.schemas import (
    AssemblyCheckResult,
    ChainAnswer,
    ChainUnit,
    RowAnswer,
    Separator,
)
from pydelity.extracting.schemas import Item, TableCell
from pydelity.review import AssemblyCheckName, CheckFailure
from pydelity.surveying.schemas import ItemKind
from pydelity.verifying.schemas import ContinuingPiece

# The field each kind of unit fills.
_FIELDS = {
    ItemKind.CODE: "text",
    ItemKind.FIELD: "item",
    ItemKind.FIGURE: "item",
    ItemKind.FORMULA: "item",
    ItemKind.LIST: "entries",
    ItemKind.TABLE: "table",
    ItemKind.TEXT: "text",
}

# The most atoms one coverage failure names before counting the rest.
_ATOMS_NAMED = 10

# The kinds of item a slot takes whole.
_TEXT_KINDS = frozenset({ItemKind.CODE, ItemKind.TEXT})

# Where a reference sits in an answer: a unit's text, a list entry, a table cell, a
# copied table row, a unit's item, or a figure a cell shows.
type _Place = Literal["text", "entry", "cell", "row", "item", "figure"]

# A check on a chain's answer.
type Check = Callable[[ChainAnswer, ChainContext], list[CheckFailure]]


@dataclass(frozen=True)
class _Slot:
    """A slot of an answer: a unit's text, a list entry or a table cell.

    Attributes
    ----------
    path
        Where it is in the answer, such as ``units[1].entries[0]``.
    separator
        Its separator.
    sources
        Its references, in order.
    """

    path: str
    separator: Separator | None
    sources: list[str]


@dataclass(frozen=True)
class _Use:
    """One reference in an answer, with where it is.

    Attributes
    ----------
    path
        Where it is, such as ``units[1].table.rows[0].cells[2].sources[0]``.
    place
        What kind of place it is in.
    reference
        The reference as the answer gives it.
    unit
        The position of its unit in ``units``, from 0.
    """

    path: str
    place: _Place
    reference: str
    unit: int


def _by_item(atoms: Sequence[Reference]) -> dict[str, list[Reference]]:
    """Group atoms by their item, in order.

    Parameters
    ----------
    atoms
        The atoms.

    Returns
    -------
    dict[str, list[Reference]]
        Each item's atoms, the items in the order of their first atom.
    """

    groups: dict[str, list[Reference]] = {}
    for atom in atoms:
        groups.setdefault(atom.item, []).append(atom)
    return groups


def _failure(
    check: AssemblyCheckName,
    message: str,
    *,
    details: dict[str, object],
    page_index: int | None,
) -> CheckFailure:
    """Make a failure whose message starts with the check's name.

    Parameters
    ----------
    check
        The check that failed.
    message
        What is wrong.
    details
        The reference, unit or piece the problem is about.
    page_index
        The page the problem is on, or ``None`` when no single page applies.

    Returns
    -------
    CheckFailure
        The failure.
    """

    return CheckFailure(
        details=details, message=f"{check}: {message}", page_index=page_index
    )


def _figure_problem(found: Reference, *, item: Item) -> str | None:
    """Tell why a cell's figure does not name a figure item, if it does not.

    Parameters
    ----------
    found
        The reference.
    item
        The item it names.

    Returns
    -------
    str | None
        The reason, or ``None`` when it names a figure item.
    """

    if found.entry is not None or found.row is not None:
        return "which is not an item's ID"
    if item.kind != ItemKind.FIGURE:
        return f"which is a {item.kind.value} item, not a figure"
    return None


def _first_item(
    unit: int, *, context: ChainContext, uses: Sequence[_Use]
) -> str | None:
    """Find the earliest of the chain's items a unit names.

    Parameters
    ----------
    unit
        The unit's position in ``units``, from 0.
    context
        The chain's context.
    uses
        Every reference of the answer, from `_uses`.

    Returns
    -------
    str | None
        The item's ID, or ``None`` when the unit names none of the chain's items.
    """

    items = [
        found.item
        for use in uses
        if use.unit == unit and use.place != "figure"
        if (found := context.parse(use.reference)) is not None
        and found.item in context.chain.items
    ]
    return min(items, key=context.places.__getitem__, default=None)


def _left_out_text(found: Reference, *, context: ChainContext) -> str | None:
    """Say why a reference names content the verdicts leave out, if it does.

    Parameters
    ----------
    found
        The reference.
    context
        The chain's context.

    Returns
    -------
    str | None
        Such as ``which the verdict for the break after page index 3 leaves out as
        a repeated_header_row``, or ``None`` when nothing it names is left out.
    """

    left = [atom for atom in context.atoms(found) if atom in context.left_out_atoms]
    if not left:
        return None
    atom = left[0]
    record = next(
        record
        for record in context.left_out
        if record.item == atom.item
        and record.row in (None, atom.row)
        and record.cell in (None, atom.cell)
    )
    return (
        "which the verdict for the break after page index "
        f"{record.earlier_page_index} leaves out as a {record.reason}"
    )


def _neighbors(sources: Sequence[str], earlier: str, later: str) -> bool:
    """Tell whether two references are neighbors in a slot, in order.

    Parameters
    ----------
    sources
        The slot's references.
    earlier
        The reference that comes first.
    later
        The reference that comes next.

    Returns
    -------
    bool
        Whether ``later`` directly follows ``earlier``.
    """

    return any(pair == (earlier, later) for pair in pairwise(sources))


def _new_entry_kept(answer: ChainAnswer, *, earlier: str, later: str) -> bool:
    """Tell whether two ends are in neighboring entries of one list unit.

    Parameters
    ----------
    answer
        The answer.
    earlier
        The piece's earlier end.
    later
        The piece's later end.

    Returns
    -------
    bool
        Whether an entry ends with ``earlier`` and the next entry starts with
        ``later``.
    """

    return any(
        first.sources[-1:] == [earlier] and second.sources[:1] == [later]
        for unit in answer.units
        for first, second in pairwise(unit.entries or [])
    )


def _piece_join_problem(
    piece: ContinuingPiece,
    *,
    answer: ChainAnswer,
    context: ChainContext,
    slots: Sequence[_Slot],
) -> str | None:
    """Tell how the units break what one piece of the verdicts says, if they do.

    Parameters
    ----------
    piece
        One of the chain's pieces.
    answer
        The answer.
    context
        The chain's context.
    slots
        The answer's slots, from `_slots`.

    Returns
    -------
    str | None
        What is wrong, as a clause after the piece's name, or ``None`` when the
        units keep the piece.
    """

    earlier, later = context.ends(piece)
    if piece.join in ("continue_text", "continue_entry"):
        if any(_neighbors(slot.sources, earlier, later) for slot in slots):
            return None
        return (
            f"joins {earlier} to {later} with {piece.join}, so they must be neighbors "
            f"in one slot, {earlier} first"
        )
    if piece.join == "new_entry":
        if _new_entry_kept(answer, earlier=earlier, later=later):
            return None
        return (
            f"starts a new entry at {later} after {earlier}, so one entry of a list "
            f"unit must end with {earlier} and the next start with {later}"
        )
    problem = _table_join_problem(answer, context=context, piece=piece)
    if problem is None:
        return None
    return (
        f"joins {piece.later_item} to {piece.earlier_item} with {piece.join}, but "
        f"{problem}"
    )


def _place_problem(place: _Place, *, found: Reference, item: Item) -> str | None:
    """Tell why a reference to the chain's content does not fit its place, if not.

    Parameters
    ----------
    place
        Where the reference is, other than a cell's figures.
    found
        The reference.
    item
        The item it names.

    Returns
    -------
    str | None
        The reason, or ``None`` when it fits.
    """

    is_row = found.row is not None and found.cell is None
    if place == "row":
        return None if is_row else "which is not a table row, as <item>/r<row>"
    if place == "item":
        whole = found.entry is None and found.row is None
        return None if whole else "which is not an item's ID"
    if is_row:
        return "which is a table row; a slot takes items, list entries and cells"
    if found.cell is not None and place == "text":
        return (
            "which is a table cell; a unit's text takes text and code items and list "
            "entries"
        )
    if found.entry is None and found.cell is None and item.kind not in _TEXT_KINDS:
        return (
            f"which is a {item.kind.value} item; a slot takes text and code items, "
            "list entries and table cells"
        )
    return None


def _reference_problem(use: _Use, *, context: ChainContext) -> str | None:
    """Tell why a reference cannot be where it is, if it cannot.

    Parameters
    ----------
    use
        The reference and where it is.
    context
        The chain's context.

    Returns
    -------
    str | None
        The reason, as a clause after the reference, or ``None`` when it is
        allowed there.
    """

    found = context.parse(use.reference)
    if found is None:
        return "which names nothing in the chain"
    item = context.items[found.item][1]
    if use.place == "figure":
        return _figure_problem(found, item=item)
    if found.item in context.offered:
        return (
            "which is a figure offered to the chain, so it can be named only in a "
            "cell's figures"
        )
    rows = _rows(item)
    if found.row is not None and (
        found.row >= len(rows)
        or (found.cell is not None and found.cell >= len(rows[found.row]))
    ):
        return f"which {found.item} does not have"
    problem = _place_problem(use.place, found=found, item=item)
    if problem is not None:
        return problem
    return _left_out_text(found, context=context)


def _row_items(row: RowAnswer, *, context: ChainContext) -> set[str]:
    """List the items a row of a joined table holds content of.

    Parameters
    ----------
    row
        The row.
    context
        The chain's context.

    Returns
    -------
    set[str]
        The items its copied row or its cells' sources name.
    """

    references = [] if row.source is None else [row.source]
    for cell in row.cells or []:
        references += cell.sources
    return {
        found.item
        for reference in references
        if (found := context.parse(reference)) is not None
    }


def _row_uses(row: RowAnswer, *, index: int, path: str) -> list[_Use]:
    """List the references of one row of a joined table with where they are.

    Parameters
    ----------
    row
        The row.
    index
        Its unit's position in ``units``, from 0.
    path
        Where the row is, such as ``units[1].table.rows[0]``.

    Returns
    -------
    list[_Use]
        Its copied row, then each cell's sources and figures.
    """

    uses = (
        [] if row.source is None else [_Use(f"{path}.source", "row", row.source, index)]
    )
    for cell_number, cell in enumerate(row.cells or []):
        cell_path = f"{path}.cells[{cell_number}]"
        uses += [
            _Use(f"{cell_path}.sources[{number}]", "cell", reference, index)
            for number, reference in enumerate(cell.sources)
        ]
        uses += [
            _Use(f"{cell_path}.figures[{number}]", "figure", reference, index)
            for number, reference in enumerate(cell.figures)
        ]
    return uses


def _rows(item: Item) -> list[list[TableCell]]:
    """List a table item's rows.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    list[list[TableCell]]
        Its rows of cells, or none when it has no table.
    """

    return item.table.rows if item.table is not None else []


def _slots(answer: ChainAnswer) -> list[_Slot]:
    """List every slot of an answer.

    Parameters
    ----------
    answer
        The answer.

    Returns
    -------
    list[_Slot]
        Each unit's text, list entries and table cells, in order.
    """

    slots = []
    for index, unit in enumerate(answer.units):
        path = f"units[{index}]"
        if unit.text is not None:
            slots.append(_Slot(f"{path}.text", unit.text.separator, unit.text.sources))
        for number, entry in enumerate(unit.entries or []):
            slots.append(
                _Slot(f"{path}.entries[{number}]", entry.separator, entry.sources)
            )
        for row_number, row in enumerate([] if unit.table is None else unit.table.rows):
            for cell_number, cell in enumerate(row.cells or []):
                slots.append(
                    _Slot(
                        f"{path}.table.rows[{row_number}].cells[{cell_number}]",
                        cell.separator,
                        cell.sources,
                    )
                )
    return slots


def _table_join_problem(
    answer: ChainAnswer, *, context: ChainContext, piece: ContinuingPiece
) -> str | None:
    """Tell how the units break an ``append_rows`` or ``merge_split_row`` piece.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.
    piece
        The piece.

    Returns
    -------
    str | None
        What the table unit holding both tables gets wrong, or that no table unit
        holds both; ``None`` when one keeps the piece.
    """

    earlier, later = piece.earlier_item, piece.later_item
    for unit in answer.units:
        rows = [] if unit.table is None else unit.table.rows
        sides = [_row_items(row, context=context) for row in rows]
        with_earlier = [row for row, items in enumerate(sides) if earlier in items]
        with_later = [row for row, items in enumerate(sides) if later in items]
        if not with_earlier or not with_later:
            continue
        both = [row for row in with_earlier if row in with_later]
        if piece.join == "merge_split_row":
            if len(both) == 1:
                return None
            return (
                f"the table unit that holds both has {len(both)} rows with cells of "
                "both, and exactly one row joins the split row"
            )
        if not both and max(with_earlier) < min(with_later):
            return None
        return (
            f"in the table unit that holds both, {earlier}'s rows come first and no "
            "row holds cells of both"
        )
    return f"no table unit holds the rows of both {earlier} and {later}"


def _unit_problems(index: int, unit: ChainUnit, *, context: ChainContext) -> list[str]:
    """Find how one unit fails to fill the field its kind uses.

    Parameters
    ----------
    index
        The unit's position in ``units``, from 0.
    unit
        The unit.
    context
        The chain's context.

    Returns
    -------
    list[str]
        What is wrong, each a sentence without the check's name.
    """

    path = f"units[{index}]"
    values = {
        "entries": unit.entries,
        "item": unit.item,
        "table": unit.table,
        "text": unit.text,
    }
    used = _FIELDS[unit.kind]
    filled = sorted(name for name, value in values.items() if value is not None)
    problems = []
    if filled != [used]:
        others = ", ".join(name for name in values if name != used)
        problems.append(
            f"{path} is a {unit.kind.value} unit, so it fills {used} and sets {others} "
            f"to null, but it fills {', '.join(filled) or 'none of them'}"
        )
    found = None if unit.item is None else context.parse(unit.item)
    if found is not None and found.item in context.chain.items:
        kind = context.items[found.item][1].kind
        if kind != unit.kind:
            problems.append(
                f"{path}.item is {unit.item}, a {kind.value} item, not a "
                f"{unit.kind.value} item"
            )
    if unit.text is not None and not unit.text.sources:
        problems.append(f"{path}.text has no sources")
    problems += [
        f"{path}.entries[{number}] has no sources"
        for number, entry in enumerate(unit.entries or [])
        if not entry.sources
    ]
    for number, row in enumerate([] if unit.table is None else unit.table.rows):
        if (row.source is None) == (row.cells is None):
            given = "neither" if row.source is None else "both"
            problems.append(
                f"{path}.table.rows[{number}] gives {given} of source and cells; give "
                "one and set the other to null"
            )
    return problems


def _uses(answer: ChainAnswer) -> list[_Use]:
    """List every reference of an answer with where it is.

    Parameters
    ----------
    answer
        The answer.

    Returns
    -------
    list[_Use]
        The references of each unit's text, list entries, table rows and cells, the
        figures its cells show, and its item, in order.
    """

    uses = []
    for index, unit in enumerate(answer.units):
        path = f"units[{index}]"
        sources = [] if unit.text is None else unit.text.sources
        uses += [
            _Use(f"{path}.text.sources[{number}]", "text", reference, index)
            for number, reference in enumerate(sources)
        ]
        for entry_number, entry in enumerate(unit.entries or []):
            uses += [
                _Use(
                    f"{path}.entries[{entry_number}].sources[{number}]",
                    "entry",
                    reference,
                    index,
                )
                for number, reference in enumerate(entry.sources)
            ]
        for row_number, row in enumerate([] if unit.table is None else unit.table.rows):
            uses += _row_uses(row, index=index, path=f"{path}.table.rows[{row_number}]")
        if unit.item is not None:
            uses.append(_Use(f"{path}.item", "item", unit.item, index))
    return uses


def check_coverage(answer: ChainAnswer, context: ChainContext) -> list[CheckFailure]:
    """Check that every piece of the chain's content is in exactly one unit.

    Every atom of the chain's items that the verdicts do not leave out must be named
    once across the units, by its item, entry, row or cell. The figures a cell shows
    do not count. No two units may start with the same item, since a unit's ID comes
    from its earliest item. An answer that cannot join the chain passes.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each item with atoms in no unit, each item with atoms in more
        than one place, and each unit that starts with the same item as an earlier
        one.
    """

    if not answer.joined:
        return []
    uses = _uses(answer)
    used: Counter[Reference] = Counter()
    for use in uses:
        found = None if use.place == "figure" else context.parse(use.reference)
        if found is not None and found.item in context.chain.items:
            used.update(context.atoms(found))
    expected = [
        atom for atom in context.member_atoms if atom not in context.left_out_atoms
    ]
    failures = []
    for label, atoms in (
        ("is in no unit", [atom for atom in expected if not used[atom]]),
        ("is named more than once", [atom for atom in expected if used[atom] > 1]),
    ):
        for item, group in _by_item(atoms).items():
            named = ", ".join(str(atom) for atom in group[:_ATOMS_NAMED])
            rest = len(group) - _ATOMS_NAMED
            failures.append(
                _failure(
                    "coverage",
                    f"{named}"
                    + (f" and {rest} more" if rest > 0 else "")
                    + f" {label}; "
                    "each piece of the chain's content that is not left out goes in "
                    "exactly one unit",
                    details={"atoms": [str(atom) for atom in group], "item": item},
                    page_index=group[0].page_index,
                )
            )
    starts: dict[str, int] = {}
    for index in range(len(answer.units)):
        first = _first_item(index, context=context, uses=uses)
        if first is None:
            continue
        if first in starts:
            failures.append(
                _failure(
                    "coverage",
                    f"units[{starts[first]}] and units[{index}] both start with "
                    f"{first}; no two units start with the same item",
                    details={"item": first, "units": [starts[first], index]},
                    page_index=context.items[first][0],
                )
            )
        else:
            starts[first] = index
    return failures


def check_kinds(answer: ChainAnswer, context: ChainContext) -> list[CheckFailure]:
    """Check that each unit fills the field its kind uses and no other.

    A text or code unit fills text, a list unit entries, a table unit table, and a
    figure, field or formula unit item, which names one of the chain's items of the
    unit's kind. Each text and list entry has a source, each table row gives either
    a copied row or its cells, and each unit names some of the chain's content. An
    answer that cannot join the chain gives no units.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each problem.
    """

    if not answer.joined:
        if not answer.units:
            return []
        return [
            _failure(
                "kinds",
                "joined is false, so units must be empty",
                details={"field": "units"},
                page_index=None,
            )
        ]
    failures = []
    uses = _uses(answer)
    for index, unit in enumerate(answer.units):
        problems = _unit_problems(index, unit, context=context)
        if _first_item(index, context=context, uses=uses) is None:
            problems.append(f"units[{index}] names none of the chain's content")
        failures += [
            _failure("kinds", problem, details={"unit": index}, page_index=None)
            for problem in problems
        ]
    return failures


def check_references(answer: ChainAnswer, context: ChainContext) -> list[CheckFailure]:
    """Check that every reference names the chain's content where its kind allows.

    A unit's text takes text and code items and list entries, and a list entry or
    table cell also takes table cells. A copied row names a table row, a unit's item
    names an item, and a cell's figures name figure items, of the chain or offered
    to it. An offered figure is named only there. Rows and cells exist in their
    tables, and nothing named is content the verdicts leave out.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each reference that breaks a rule.
    """

    failures = []
    for use in _uses(answer):
        problem = _reference_problem(use, context=context)
        if problem is None:
            continue
        found = context.parse(use.reference)
        failures.append(
            _failure(
                "references",
                f"{use.path} is {use.reference}, {problem}",
                details={"reference": use.reference, "unit": use.unit},
                page_index=None if found is None else found.page_index,
            )
        )
    return failures


def check_results(
    failures: Mapping[AssemblyCheckName, list[CheckFailure]], *, attempts: int
) -> list[AssemblyCheckResult]:
    """Record each check's result on an answer, in the order the checks run.

    Parameters
    ----------
    failures
        Each check's failures on the answer, from `run_checks`.
    attempts
        How many answers the model gave.

    Returns
    -------
    list[AssemblyCheckResult]
        The results for the answer file's ``checks``.
    """

    return [
        AssemblyCheckResult(
            attempts=attempts,
            failures=failures[name],
            name=name,
            passed=not failures[name],
        )
        for name in failures
    ]


def check_verdict_joins(
    answer: ChainAnswer, context: ChainContext
) -> list[CheckFailure]:
    """Check that the units keep what each piece of the verdicts says.

    The ends of a ``continue_text`` or ``continue_entry`` piece are neighbors in one
    slot, in order. Those of a ``new_entry`` piece end one entry of a list unit and
    start the next. One table unit holds the rows of an ``append_rows`` piece's two
    tables, the earlier table's first, with no row holding cells of both, and one
    holds those of a ``merge_split_row`` piece, with exactly one row holding cells of
    both. A slot with neighbors that no piece joins has a separator. An answer that
    cannot join the chain passes.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each piece the units break and each slot that needs a
        separator.
    """

    if not answer.joined:
        return []
    failures = []
    slots = _slots(answer)
    for index, position, piece in context.pieces:
        problem = _piece_join_problem(
            piece, answer=answer, context=context, slots=slots
        )
        if problem is not None:
            failures.append(
                _failure(
                    "verdict_joins",
                    f"pieces[{position}] of the verdict for the break after page index "
                    f"{index} {problem}",
                    details={
                        "earlier_page_index": index,
                        "field": f"pieces[{position}]",
                    },
                    page_index=index,
                )
            )
    for slot in slots:
        unjoined = next(
            (pair for pair in pairwise(slot.sources) if pair not in context.joins),
            None,
        )
        if slot.separator is None and unjoined is not None:
            failures.append(
                _failure(
                    "verdict_joins",
                    f"{slot.path} has the neighbors {unjoined[0]} and {unjoined[1]}, "
                    "which no piece of the verdicts joins, so give it a separator",
                    details={"field": slot.path},
                    page_index=None,
                )
            )
    return failures


def retry_message(failures: Mapping[AssemblyCheckName, list[CheckFailure]]) -> str:
    """Write the message that asks the model to fix its answer.

    Parameters
    ----------
    failures
        Each check's failures, from `run_checks`.

    Returns
    -------
    str
        Every check failure, one per line, after a line asking for a corrected
        answer.
    """

    lines = [f"- {failure.message}" for found in failures.values() for failure in found]
    return (
        "Your answer has problems that can be checked without reading the pages. "
        "Fix each problem below and answer again with the whole answer:\n"
        + "\n".join(lines)
    )


# Assembly's checks on a chain's answer, in the order they run.
CHECKS: dict[AssemblyCheckName, Check] = {
    "references": check_references,
    "kinds": check_kinds,
    "coverage": check_coverage,
    "verdict_joins": check_verdict_joins,
}


def run_checks(
    answer: ChainAnswer, context: ChainContext
) -> dict[AssemblyCheckName, list[CheckFailure]]:
    """Run every check on a chain's answer, in order.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    dict[AssemblyCheckName, list[CheckFailure]]
        Each check's failures, in the order the checks run, with an empty list for
        a check that passed.
    """

    return {name: check(answer, context) for name, check in CHECKS.items()}
