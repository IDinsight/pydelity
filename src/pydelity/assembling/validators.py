"""Assembly's checks on a chain's answer, on the outline and on plain versions.

Pydantic checks only an answer's shape. The checks on a chain's answer test it
against the chain: every reference names the chain's content in a place its kind
allows and nothing the verdicts leave out (``references``), each unit fills the field
its kind uses (``kinds``), every piece of the chain's content that is not left out is
in exactly one unit (``coverage``), and the units keep what each piece of the verdicts
says (``verdict_joins``). An answer that still fails one when the retries run out is
not used, and the chain stays split.

The checks on the outline test it against the heading and contents-page units: each
parent is a node and no parents loop (``tree``), each parent comes before its
children in reading order (``order``), every heading unit is a node or left out, once
(``headings``), and each unmatched ref names a contents-page unit, entry or row, or a
bookmark (``navigation``). An outline that still fails one is used, and its failures
are listed.

The check on a batch of plain versions tests only that every text sent gets exactly
one plain version and that no plain version names a text not sent
(``plain_versions``). Nothing checks what a plain version says. A batch that still
fails it is used, and a text it gives no plain version keeps none and is listed.

While retries remain, an answer that fails a check is sent back to the model. Nothing
is compared with the survey, and no text is compared with the contents pages or the
bookmarks. Each check returns every failure it finds, so one retry message can name
them all. A failure gives the reference or unit it is about in ``details``, and the
page it is on in ``page_index`` when one applies.
"""

# Standard Library
from collections import Counter
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise
from typing import Literal

# Package Library
from pydelity.assembling.chains import ChainContext, OutlineContext, Reference
from pydelity.assembling.schemas import (
    AssemblyCheckResult,
    CellAnswer,
    ChainAnswer,
    ChainUnit,
    OutlineAnswer,
    PlainAnswer,
    PlainSent,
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

# A check on the outline's answer.
type OutlineCheck = Callable[[OutlineAnswer, OutlineContext], list[CheckFailure]]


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


def _continuing_atoms(
    piece: ContinuingPiece, *, context: ChainContext
) -> list[tuple[Reference, Reference | None]]:
    """List the two cells of each of a piece's continuing cells that apply.

    Parameters
    ----------
    piece
        One of the chain's pieces.
    context
        The chain's context.

    Returns
    -------
    list[tuple[Reference, Reference | None]]
        Each continuing cell's earlier cell, and its later cell, or ``None`` when it
        names none or the verdicts leave it out.
    """

    earlier_page = context.items[piece.earlier_item][0]
    later_page = context.items[piece.later_item][0]
    count = piece.repeated_header_rows or 0
    pairs = []
    for cell in context.continuing_cells(piece):
        first = Reference(
            earlier_page, piece.earlier_item, None, cell.earlier_row, cell.earlier_cell
        )
        second = (
            None
            if cell.later_cell is None
            else Reference(later_page, piece.later_item, None, count, cell.later_cell)
        )
        pairs.append((first, None if second in context.left_out_atoms else second))
    return pairs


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


def _figure_problem(
    reference: str, *, context: ChainContext, found: Reference | None
) -> str | None:
    """Tell why a cell's figure cannot be named there, if it cannot.

    Parameters
    ----------
    reference
        The reference, as the answer gives it.
    context
        The chain's context.
    found
        The reference as `ChainContext.parse` reads it, or ``None`` when it names
        nothing in the chain.

    Returns
    -------
    str | None
        The reason, or ``None`` when it names a figure item of the chain or offered
        to it that page extraction placed in no table cell.
    """

    if reference in context.placed:
        table, row, cell = context.placed[reference]
        return (
            f"which page extraction placed in row {row}, cell {cell} of {table}, so "
            "the program lists it in the cell that holds that one; name it in no "
            "cell's figures"
        )
    if found is None:
        return "which names nothing in the chain"
    item = context.items[found.item][1]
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


def _heading_pages(context: OutlineContext) -> dict[str, int]:
    """Give each heading unit's first page, by its ID.

    Parameters
    ----------
    context
        The outline's context.

    Returns
    -------
    dict[str, int]
        The first page (0-based) of each heading unit.
    """

    return {unit.id: unit.pages[0] for unit in context.headings}


def _is_spanning(
    cell: CellAnswer, *, context: ChainContext, spanning: Collection[Reference]
) -> bool:
    """Tell whether an answer cell is a spanning cell.

    Parameters
    ----------
    cell
        The answer cell.
    context
        The chain's context.
    spanning
        The earlier cells of the chain's continuing cells that apply.

    Returns
    -------
    bool
        Whether the cell holds one of them.
    """

    return any(
        atom in spanning for atom in _source_atoms(cell.sources, context=context)
    )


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


def _loops(parents: Mapping[str, str | None]) -> list[list[str]]:
    """Find the loops in an outline's parents.

    Parameters
    ----------
    parents
        Each node's parent, by the node's unit ID.

    Returns
    -------
    list[list[str]]
        Each loop once, as its unit IDs in the order the parents lead, starting
        where a walk up from a node first came back.

    Examples
    --------
    >>> _loops({"a": None, "b": "c", "c": "b", "d": "d"})
    [['b', 'c'], ['d']]
    """

    loops = []
    found: set[frozenset[str]] = set()
    for start in parents:
        walk: list[str] = []
        unit: str | None = start
        while unit is not None and unit in parents and unit not in walk:
            walk.append(unit)
            unit = parents[unit]
        if unit is None or unit not in walk:
            continue
        loop = walk[walk.index(unit) :]
        if frozenset(loop) not in found:
            found.add(frozenset(loop))
            loops.append(loop)
    return loops


def _merged_row_problems(  # noqa: PLR0913 - the row, its place and what it joins
    row: RowAnswer,
    *,
    context: ChainContext,
    number: int,
    piece: ContinuingPiece,
    spanning: Collection[Reference],
    split: Sequence[Reference],
) -> list[str]:
    """Tell how the merged row of a ``merge_split_row`` piece breaks it, if it does.

    The merged row holds every cell in ``split`` and no other cell of either table.
    In each of its cells with sources from both tables, the earlier table's sources
    come first, and the later table's first source directly follows the earlier
    table's last. Spanning cells are not looked at.

    Parameters
    ----------
    row
        The merged row, the one row of the table unit with cells of both tables.
    context
        The chain's context.
    number
        Its position in the table unit's rows, from 0.
    piece
        The piece.
    spanning
        The earlier cells of the chain's continuing cells that apply.
    split
        The cells the piece joins into one row, from `_split_cells`.

    Returns
    -------
    list[str]
        What is wrong, each a clause after the piece's name.
    """

    earlier, later = piece.earlier_item, piece.later_item
    held = [
        atom
        for atom in _row_atoms(row, context=context, spanning=spanning)
        if atom.item in (earlier, later)
    ]
    missing = [str(cell) for cell in split if cell not in held]
    other = [str(cell) for cell in held if cell not in split]
    problems = []
    if missing or other:
        found = [f"misses {', '.join(missing)}"] if missing else []
        found += [f"holds {', '.join(other)}"] if other else []
        rows = dict.fromkeys(f"{cell.item}/r{cell.row}" for cell in split)
        problems.append(
            f"row {number} of the table unit that holds both, its one row with cells "
            f"of both, {' and '.join(found)}, and it must hold each cell of "
            f"{' and '.join(rows)} that is not left out and no other cell of the two "
            "tables"
        )
    for cell_number, cell in enumerate(row.cells or []):
        if _is_spanning(cell, context=context, spanning=spanning):
            continue
        items = [
            None
            if (found_source := context.parse(source)) is None
            else found_source.item
            for source in cell.sources
        ]
        firsts = [place for place, item in enumerate(items) if item == earlier]
        seconds = [place for place, item in enumerate(items) if item == later]
        if firsts and seconds and max(firsts) + 1 != min(seconds):
            problems.append(
                f"in row {number} of the table unit that holds both, cells"
                f"[{cell_number}] lists {', '.join(cell.sources)}, and {earlier}'s "
                f"sources must come first there, with {later}'s first source right "
                "after their last"
            )
    return problems


def _merged_table_problems(
    rows: Sequence[RowAnswer],
    *,
    context: ChainContext,
    piece: ContinuingPiece,
    spanning: Collection[Reference],
    split: Sequence[Reference],
) -> list[str]:
    """Tell how a table unit holding both tables breaks a ``merge_split_row`` piece.

    Exactly one row holds cells of both tables, and it keeps `_merged_row_problems`'
    rules. Every other row with cells of the earlier table comes before it, and every
    other row with cells of the later table comes after it. Spanning cells are not
    looked at.

    Parameters
    ----------
    rows
        The rows of the table unit.
    context
        The chain's context.
    piece
        The piece.
    spanning
        The earlier cells of the chain's continuing cells that apply.
    split
        The cells the piece joins into one row, from `_split_cells`.

    Returns
    -------
    list[str]
        What is wrong, each a clause after the piece's name.
    """

    earlier, later = piece.earlier_item, piece.later_item
    sides = [_row_items(row, context=context, spanning=spanning) for row in rows]
    both = [number for number, items in enumerate(sides) if {earlier, later} <= items]
    if len(both) != 1:
        return [
            f"the table unit that holds both has {len(both)} rows with cells of both, "
            "and exactly one row joins the split row"
        ]
    merged = both[0]
    problems = _merged_row_problems(
        rows[merged],
        context=context,
        number=merged,
        piece=piece,
        spanning=spanning,
        split=split,
    )
    after = [
        row for row, items in enumerate(sides) if earlier in items and row > merged
    ]
    before = [row for row, items in enumerate(sides) if later in items and row < merged]
    for item, wrong, where, needed in (
        (earlier, after, "after", "before"),
        (later, before, "before", "after"),
    ):
        if wrong:
            problems.append(
                f"in the table unit that holds both, cells of {item} are in "
                f"{_row_names(wrong)}, {where} row {merged}, its one row with cells of "
                f"both, and every other row of {item} must come {needed} that row"
            )
    return problems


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


def _piece_join_problems(
    piece: ContinuingPiece,
    *,
    answer: ChainAnswer,
    context: ChainContext,
    slots: Sequence[_Slot],
    spanning: Collection[Reference],
) -> list[str]:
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
    spanning
        The earlier cells of the chain's continuing cells that apply.

    Returns
    -------
    list[str]
        What is wrong, each a clause after the piece's name, or nothing when the
        units keep the piece.
    """

    earlier, later = context.ends(piece)
    if piece.join in ("continue_text", "continue_entry"):
        if any(_neighbors(slot.sources, earlier, later) for slot in slots):
            return []
        return [
            f"joins {earlier} to {later} with {piece.join}, so they must be neighbors "
            f"in one slot, {earlier} first"
        ]
    if piece.join == "new_entry":
        if _new_entry_kept(answer, earlier=earlier, later=later):
            return []
        return [
            f"starts a new entry at {later} after {earlier}, so one entry of a list "
            f"unit must end with {earlier} and the next start with {later}"
        ]
    return [
        f"joins {piece.later_item} to {piece.earlier_item} with {piece.join}, but "
        f"{problem}"
        for problem in _table_join_problems(
            answer, context=context, piece=piece, spanning=spanning
        )
    ]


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


def _reach_problems(
    cell: CellAnswer,
    *,
    context: ChainContext,
    first: Reference,
    number: int,
    rows: Sequence[RowAnswer],
) -> list[str]:
    """Tell where a spanning cell's ``row_span`` falls short of its later rows.

    For each cell of a later table it holds, every row of the table unit that holds
    another cell from that cell's page rows, its row and the rows its ``row_span``
    covers on its page, lies within the spanning cell's rows.

    Parameters
    ----------
    cell
        The spanning cell.
    context
        The chain's context.
    first
        The earlier cell it is the spanning cell of.
    number
        Its row's position in the table unit's rows, from 0.
    rows
        The rows of the table unit, the one that holds both tables.

    Returns
    -------
    list[str]
        What is wrong, each a clause after the piece's name.
    """

    last = number + cell.row_span - 1
    reach = f"row {number}" if last == number else f"rows {number} to {last}"
    problems = []
    for atom in _source_atoms(cell.sources, context=context):
        if atom.item == first.item or atom.row is None or atom.cell is None:
            continue
        page_cell = _rows(context.items[atom.item][1])[atom.row][atom.cell]
        covered = range(atom.row, atom.row + page_cell.row_span)
        outside = [
            position
            for position, row in enumerate(rows)
            if not number <= position <= last
            and any(
                other.item == atom.item and other.row in covered and other != atom
                for other in _row_atoms(row, context=context, spanning=())
            )
        ]
        if outside:
            problems.append(
                f"the cell that holds {first} spans {reach} of the table unit that "
                f"holds both, and cells from the page rows of {atom}, which it also "
                f"holds, are in {_row_names(outside)}, so its row_span must reach them"
            )
    return problems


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
    if use.place == "figure":
        return _figure_problem(use.reference, context=context, found=found)
    if found is None:
        return "which names nothing in the chain"
    item = context.items[found.item][1]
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


def _row_atoms(
    row: RowAnswer, *, context: ChainContext, spanning: Collection[Reference]
) -> list[Reference]:
    """List the atoms a row of a joined table holds, in order.

    Parameters
    ----------
    row
        The row.
    context
        The chain's context.
    spanning
        The earlier cells of the chain's continuing cells that apply. A cell that
        holds one is not looked at.

    Returns
    -------
    list[Reference]
        The atoms of its copied row and of its other cells' sources that name the
        chain's content.
    """

    return _source_atoms(
        _row_references(row, context=context, spanning=spanning), context=context
    )


def _row_items(
    row: RowAnswer, *, context: ChainContext, spanning: Collection[Reference]
) -> set[str]:
    """List the items a row of a joined table holds content of.

    Parameters
    ----------
    row
        The row.
    context
        The chain's context.
    spanning
        The earlier cells of the chain's continuing cells that apply. A cell that
        holds one is not looked at.

    Returns
    -------
    set[str]
        The items its copied row or its other cells' sources name.
    """

    references = _row_references(row, context=context, spanning=spanning)
    return {
        found.item
        for reference in references
        if (found := context.parse(reference)) is not None
    }


def _row_names(rows: Sequence[int]) -> str:
    """Name rows of a joined table by their positions.

    Parameters
    ----------
    rows
        The rows' positions, from 0, in order.

    Returns
    -------
    str
        Such as ``row 2``, ``rows 2 and 5`` or ``rows 2, 3 and 5``.

    Examples
    --------
    >>> _row_names([2, 3, 5])
    'rows 2, 3 and 5'
    """

    if len(rows) == 1:
        return f"row {rows[0]}"
    return f"rows {', '.join(map(str, rows[:-1]))} and {rows[-1]}"


def _row_references(
    row: RowAnswer, *, context: ChainContext, spanning: Collection[Reference]
) -> list[str]:
    """List the references a row of a joined table holds, leaving out spanning cells.

    Parameters
    ----------
    row
        The row.
    context
        The chain's context.
    spanning
        The earlier cells of the chain's continuing cells that apply.

    Returns
    -------
    list[str]
        Its copied row, then the sources of each cell that holds none of
        ``spanning``.
    """

    references = [] if row.source is None else [row.source]
    for cell in row.cells or []:
        if not _is_spanning(cell, context=context, spanning=spanning):
            references += cell.sources
    return references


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


def _source_atoms(sources: Sequence[str], *, context: ChainContext) -> list[Reference]:
    """List the atoms of the chain's content that references name, in order.

    Parameters
    ----------
    sources
        The references.
    context
        The chain's context.

    Returns
    -------
    list[Reference]
        The atoms of each reference that names the chain's content.
    """

    return [
        atom
        for reference in sources
        if (found := context.parse(reference)) is not None
        for atom in context.atoms(found)
    ]


def _spanning_cell(
    first: Reference, *, answer: ChainAnswer, context: ChainContext
) -> tuple[int, int, RowAnswer, CellAnswer | None] | None:
    """Find the first place a table unit of an answer holds a continuing cell.

    Parameters
    ----------
    first
        The continuing cell's earlier cell.
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    tuple[int, int, RowAnswer, CellAnswer | None] | None
        The position of its unit in ``units`` and of its row in the unit's rows,
        the row, and the answer cell that holds it, or ``None`` for the cell when
        the row copies a page row whole. ``None`` when no table unit holds it.
    """

    for index, unit in enumerate(answer.units):
        for number, row in enumerate([] if unit.table is None else unit.table.rows):
            copied = [] if row.source is None else [row.source]
            if first in _source_atoms(copied, context=context):
                return index, number, row, None
            for cell in row.cells or []:
                if first in _source_atoms(cell.sources, context=context):
                    return index, number, row, cell
    return None


def _spanning_problems(
    piece: ContinuingPiece,
    *,
    answer: ChainAnswer,
    context: ChainContext,
    unit: int,
) -> list[str]:
    """Tell how the spanning cells of a table piece's continuing cells break it.

    The cell that holds a continuing cell's earlier cell, the spanning cell, sits in
    the table unit that holds both tables and holds no other cell of the earlier
    table. It holds the later cell, when one applies and is not left out, right
    after the earlier cell, so a page row copied whole cannot hold the earlier cell
    then. Its ``row_span`` reaches its rows on the later page, as
    `_reach_problems` checks. An earlier cell no table unit holds is left to the
    ``coverage`` check.

    Parameters
    ----------
    piece
        The piece.
    answer
        The answer.
    context
        The chain's context.
    unit
        The position in ``units`` of the table unit that holds both tables.

    Returns
    -------
    list[str]
        What is wrong, each a clause after the piece's name.
    """

    problems = []
    for first, second in _continuing_atoms(piece, context=context):
        found = _spanning_cell(first, answer=answer, context=context)
        if found is None:
            continue
        index, number, row, cell = found
        if cell is None:
            if second is not None:
                problems.append(
                    f"{first} goes on past the break with {second}, so a cell of its "
                    f"own must hold it with {second} right after it, not the copied "
                    f"row {row.source}"
                )
            continue
        if index != unit:
            problems.append(
                f"the cell that holds {first}, which goes on past the break, is in "
                f"units[{index}], and it must be in units[{unit}], the table unit "
                "that holds both"
            )
        others = [
            str(atom)
            for atom in _source_atoms(cell.sources, context=context)
            if atom.item == first.item and atom != first
        ]
        if others:
            problems.append(
                f"the cell that holds {first}, which goes on past the break, also "
                f"holds {', '.join(others)}, and it must hold no other cell of "
                f"{first.item}"
            )
        if second is not None and not _neighbors(cell.sources, str(first), str(second)):
            problems.append(
                f"{first} goes on past the break with {second}, so the cell that "
                f"holds {first} must hold {second} right after it"
            )
        table = answer.units[index].table
        if index == unit and table is not None:
            problems += _reach_problems(
                cell, context=context, first=first, number=number, rows=table.rows
            )
    return problems


def _split_cells(
    piece: ContinuingPiece, *, context: ChainContext
) -> list[Reference] | None:
    """List the cells a ``merge_split_row`` piece joins into one row.

    Parameters
    ----------
    piece
        A piece that joins two tables.
    context
        The chain's context.

    Returns
    -------
    list[Reference] | None
        The cells of the earlier table's last row, then those of the later table's
        merged row, that the verdicts do not leave out and that no continuing cell
        of the piece names. ``None`` for an ``append_rows`` piece, and for a
        ``merge_split_row`` piece whose later table has no merged row or whose
        merged row's cells are all left out or named, which is checked as an
        ``append_rows`` piece is.
    """

    if piece.join != "merge_split_row":
        return None
    rows = context.merged_rows(piece)
    if rows is None:
        return None
    named = {
        atom
        for pair in _continuing_atoms(piece, context=context)
        for atom in pair
        if atom is not None
    }
    cells = [
        atom
        for item, row in zip((piece.earlier_item, piece.later_item), rows, strict=True)
        for atom in context.atoms(
            Reference(context.items[item][0], item, None, row, None)
        )
        if atom not in context.left_out_atoms and atom not in named
    ]
    if all(cell.item != piece.later_item for cell in cells):
        return None
    return cells


def _table_join_problems(
    answer: ChainAnswer,
    *,
    context: ChainContext,
    piece: ContinuingPiece,
    spanning: Collection[Reference],
) -> list[str]:
    """Tell how the units break an ``append_rows`` or ``merge_split_row`` piece.

    Which table unit holds both tables, and how its rows hold them, is found without
    looking at spanning cells, which `_spanning_problems` checks.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.
    piece
        The piece.
    spanning
        The earlier cells of the chain's continuing cells that apply.

    Returns
    -------
    list[str]
        What the first table unit holding both tables gets wrong, then what the
        piece's spanning cells get wrong, or that no table unit holds both, or
        nothing when the units keep the piece.
    """

    earlier, later = piece.earlier_item, piece.later_item
    split = _split_cells(piece, context=context)
    for index, unit in enumerate(answer.units):
        rows = [] if unit.table is None else unit.table.rows
        sides = [_row_items(row, context=context, spanning=spanning) for row in rows]
        with_earlier = [row for row, items in enumerate(sides) if earlier in items]
        with_later = [row for row, items in enumerate(sides) if later in items]
        if not with_earlier or not with_later:
            continue
        spans = _spanning_problems(piece, answer=answer, context=context, unit=index)
        if split is not None:
            return (
                _merged_table_problems(
                    rows, context=context, piece=piece, spanning=spanning, split=split
                )
                + spans
            )
        both = set(with_earlier) & set(with_later)
        if not both and max(with_earlier) < min(with_later):
            return spans
        return [
            f"in the table unit that holds both, {earlier}'s rows come first and no "
            "row holds cells of both",
            *spans,
        ]
    return [f"no table unit holds the rows of both {earlier} and {later}"]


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


def check_headings(
    answer: OutlineAnswer, context: OutlineContext
) -> list[CheckFailure]:
    """Check that every heading unit is a node or left out, once, and nothing else is.

    Parameters
    ----------
    answer
        The outline's answer.
    context
        The outline's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each node or left-out entry that names no heading unit, each
        heading unit named more than once, and each heading unit named nowhere.
    """

    pages = _heading_pages(context)
    named = [(f"nodes[{index}]", node.unit) for index, node in enumerate(answer.nodes)]
    named += [
        (f"left_out[{index}]", entry.unit)
        for index, entry in enumerate(answer.left_out)
    ]
    failures = [
        _failure(
            "headings",
            f"{field} names {unit}, which is not a heading unit. Name only the heading "
            "units listed",
            details={"field": field, "unit": unit},
            page_index=None,
        )
        for field, unit in named
        if unit not in pages
    ]
    counts = Counter(unit for _, unit in named)
    for unit, page_index in pages.items():
        if counts[unit] > 1:
            failures.append(
                _failure(
                    "headings",
                    f"{unit} is named {counts[unit]} times in nodes and left_out. Name "
                    "each heading unit once",
                    details={"unit": unit},
                    page_index=page_index,
                )
            )
        elif not counts[unit]:
            failures.append(
                _failure(
                    "headings",
                    f"{unit} is in neither nodes nor left_out. Put each heading unit "
                    "in one of them",
                    details={"unit": unit},
                    page_index=page_index,
                )
            )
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


def check_navigation(
    answer: OutlineAnswer, context: OutlineContext
) -> list[CheckFailure]:
    """Check that each unmatched ref names contents-page content or a bookmark.

    Contents-page content is a contents-page unit, one of its entries, or one of its
    rows.

    Parameters
    ----------
    answer
        The outline's answer.
    context
        The outline's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each unmatched entry whose ref names none of them.
    """

    return [
        _failure(
            "navigation",
            f"unmatched[{index}] names {entry.ref}, which is not a contents-page unit, "
            "entry or row, or a bookmark. Write each ref as the text lists it",
            details={"field": f"unmatched[{index}]", "ref": entry.ref},
            page_index=None,
        )
        for index, entry in enumerate(answer.unmatched)
        if entry.ref not in context.ref_pages
    ]


def check_order(answer: OutlineAnswer, context: OutlineContext) -> list[CheckFailure]:
    """Check that each node's parent comes before it in reading order.

    Parameters
    ----------
    answer
        The outline's answer.
    context
        The outline's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each node whose parent is a heading unit that comes after it.
        A node that is its own parent fails ``tree`` instead.
    """

    places = {unit.id: place for place, unit in enumerate(context.headings)}
    pages = _heading_pages(context)
    return [
        _failure(
            "order",
            f"nodes[{index}] gives {node.unit} the parent {node.parent}, which comes "
            "after it in reading order. A parent comes before its children",
            details={
                "field": f"nodes[{index}]",
                "parent": node.parent,
                "unit": node.unit,
            },
            page_index=pages[node.unit],
        )
        for index, node in enumerate(answer.nodes)
        if node.parent in places
        and node.unit in places
        and places[node.parent] > places[node.unit]
    ]


def check_plain_versions(
    answer: PlainAnswer, texts: Sequence[PlainSent]
) -> list[CheckFailure]:
    """Check that every text sent gets one plain version, and no other text does.

    Parameters
    ----------
    answer
        The batch's answer.
    texts
        The texts sent.

    Returns
    -------
    list[CheckFailure]
        One failure per plain version for an ID not sent, then one per ID sent that
        is given more than once or not at all, in the order the texts were sent.
    """

    sent = [text.id for text in texts]
    known = set(sent)
    counts = Counter(text.id for text in answer.texts)
    failures = [
        _failure(
            "plain_versions",
            f"texts[{index}] names {text.id}, which is not a text in this batch. "
            "Give plain versions only for the IDs listed",
            details={"id": text.id},
            page_index=None,
        )
        for index, text in enumerate(answer.texts)
        if text.id not in known
    ]
    for text_id in sent:
        count = counts[text_id]
        if count > 1:
            failures.append(
                _failure(
                    "plain_versions",
                    f"{text_id} is given {count} times in texts. Give each ID once",
                    details={"id": text_id},
                    page_index=None,
                )
            )
        elif not count:
            failures.append(
                _failure(
                    "plain_versions",
                    f"{text_id} has no plain version. Give every ID listed, with null "
                    "when the text needs no change",
                    details={"id": text_id},
                    page_index=None,
                )
            )
    return failures


def check_references(answer: ChainAnswer, context: ChainContext) -> list[CheckFailure]:
    """Check that every reference names the chain's content where its kind allows.

    A unit's text takes text and code items and list entries, and a list entry or
    table cell also takes table cells. A copied row names a table row, a unit's item
    names an item, and a cell's figures name figure items, of the chain or offered
    to it, that page extraction placed in no table cell. An offered figure is named
    only there. Rows and cells exist in their tables, and nothing named is content
    the verdicts leave out.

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


def check_tree(answer: OutlineAnswer, context: OutlineContext) -> list[CheckFailure]:
    """Check that each node's parent is a node and that no parents loop.

    Parameters
    ----------
    answer
        The outline's answer.
    context
        The outline's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each node whose parent is not a node, and one for each loop.
        When a unit is a node twice, its first node counts.
    """

    pages = _heading_pages(context)
    parents: dict[str, str | None] = {}
    for node in answer.nodes:
        parents.setdefault(node.unit, node.parent)
    failures = [
        _failure(
            "tree",
            f"nodes[{index}] gives {node.unit} the parent {node.parent}, which is not "
            "in nodes. Give a heading in nodes as the parent, or null at the top level",
            details={
                "field": f"nodes[{index}]",
                "parent": node.parent,
                "unit": node.unit,
            },
            page_index=pages.get(node.unit),
        )
        for index, node in enumerate(answer.nodes)
        if node.parent is not None and node.parent not in parents
    ]
    failures += [
        _failure(
            "tree",
            f"going up the parents from {loop[0]} comes back to it, through "
            f"{', '.join(loop)}. Parents must lead up to the top level",
            details={"units": loop},
            page_index=pages.get(loop[0]),
        )
        for loop in _loops(parents)
    ]
    return failures


def check_verdict_joins(
    answer: ChainAnswer, context: ChainContext
) -> list[CheckFailure]:
    """Check that the units keep what each piece of the verdicts says.

    The ends of a ``continue_text`` or ``continue_entry`` piece are neighbors in one
    slot, in order. Those of a ``new_entry`` piece end one entry of a list unit and
    start the next. One table unit holds the rows of an ``append_rows`` piece's two
    tables, the earlier table's first, with no row holding cells of both.

    One table unit holds the rows of a ``merge_split_row`` piece's two tables, and
    exactly one of its rows, the merged row, holds cells of both. The merged row
    holds every cell of the earlier table's last row and of the later table's merged
    row, its first row after the repeated header rows, that the verdicts do not
    leave out, and no other cell of either table. In each of its cells with sources
    from both tables, the earlier table's sources come first, and the later table's
    first source directly follows the earlier table's last. Every other row with
    cells of the earlier table comes before the merged row, and every other row with
    cells of the later table comes after it. When the later table has no merged row
    left, or the verdicts leave out every cell of it, the piece is checked as an
    ``append_rows`` piece is.

    A spanning cell is an answer cell that holds the earlier cell of a continuing
    cell that applies. The rules above do not look at spanning cells, and the merged
    row's cells leave out each continuing cell's earlier and later cell. Each
    spanning cell sits in the table unit that holds both tables, holds no other cell
    of the earlier table, and holds its later cell, when one applies and is not left
    out, right after the earlier cell. For each cell of the later table it holds,
    every row of the unit that holds another cell from that cell's page rows lies
    within the spanning cell's rows.

    A slot with neighbors that no piece joins has a separator. The ends of a piece
    whose text join is ``repeat`` or ``null`` are such neighbors. An answer that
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
        A failure for each way the units break a piece, and for each slot that
        needs a separator.
    """

    if not answer.joined:
        return []
    failures = []
    slots = _slots(answer)
    spanning = frozenset(
        first
        for _, _, piece in context.pieces
        for first, _ in _continuing_atoms(piece, context=context)
    )
    for index, position, piece in context.pieces:
        for problem in _piece_join_problems(
            piece, answer=answer, context=context, slots=slots, spanning=spanning
        ):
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


# Assembly's checks on the outline's answer, in the order they run.
OUTLINE_CHECKS: dict[AssemblyCheckName, OutlineCheck] = {
    "tree": check_tree,
    "order": check_order,
    "headings": check_headings,
    "navigation": check_navigation,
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


def run_outline_checks(
    answer: OutlineAnswer, context: OutlineContext
) -> dict[AssemblyCheckName, list[CheckFailure]]:
    """Run every check on the outline's answer, in order.

    Parameters
    ----------
    answer
        The outline's answer.
    context
        The outline's context.

    Returns
    -------
    dict[AssemblyCheckName, list[CheckFailure]]
        Each check's failures, in the order the checks run, with an empty list for
        a check that passed.
    """

    return {name: check(answer, context) for name, check in OUTLINE_CHECKS.items()}


def run_plain_checks(
    answer: PlainAnswer, texts: Sequence[PlainSent]
) -> dict[AssemblyCheckName, list[CheckFailure]]:
    """Run the check on a batch of plain versions.

    Parameters
    ----------
    answer
        The batch's answer.
    texts
        The texts sent.

    Returns
    -------
    dict[AssemblyCheckName, list[CheckFailure]]
        The ``plain_versions`` check's failures, empty when it passed.
    """

    return {"plain_versions": check_plain_versions(answer, texts)}
