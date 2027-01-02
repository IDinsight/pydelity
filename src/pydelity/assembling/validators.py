"""Assembly's checks on a chain's answer, on the outline and on plain versions.

Pydantic checks only an answer's shape. The checks on a chain's answer test it
against the chain: every reference names the chain's content in a place its kind
allows and nothing the verdicts leave out (``references``), each unit fills the field
its kind uses (``kinds``), every piece of the chain's content that is not left out is
in exactly one unit (``coverage``), and the units keep what each piece of the verdicts
says (``verdict_joins``). An answer that still fails one when the retries run out is
not used, and the chain stays split. The answer about one window of a chain's pages
is checked with the earlier windows' units against the chain's content up to the
window's last page.

The checks on the outline test it against the heading and contents-page units: each
parent is a node and no parents loop (``tree``), each parent comes before its
children in reading order (``order``), every heading unit is a node or left out, once
(``headings``), and each unmatched ref names a contents-page unit, entry or row, or a
bookmark (``navigation``). An outline that still fails one is used, and its failures
are listed.

The ``plain_versions`` check tests the IDs, blanks and style pieces of a batch.
It does not judge the wording or which words carry styles. When retries run out,
a missing version or a blank that loses words is listed and left out. A version
whose pieces do not join to it keeps no styles.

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
from itertools import groupby, pairwise
from typing import Literal

# Package Library
from pydelity.assembling.chains import (
    ChainContext,
    LinkedGroups,
    OutlineContext,
    Reference,
    WindowContext,
    broken_figures,
    broken_readings,
    placed_in,
)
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
    TableAnswer,
)
from pydelity.extracting.readings import grid_problems, place_cells
from pydelity.extracting.schemas import Item, TableCell
from pydelity.extracting.validators import extra_content
from pydelity.review import AssemblyCheckName, CheckFailure, Reason, with_condition
from pydelity.surveying.schemas import ItemKind, ItemRole
from pydelity.utils.check_retries import failure_groups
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
class _Continuing:
    """A continuing cell that applies, with the cells it names.

    Attributes
    ----------
    anchor
        The cell that makes the answer cell holding it a spanning cell. It is the
        cell it stands on, or, when it stands on none, its later cell when it names
        one and the verdicts keep it. ``None`` when it has neither, so it is not
        checked.
    earlier
        Its earlier cell.
    first_row
        The position of the later table's first row after the repeated header rows,
        from 0.
    later
        Its later cell, or ``None`` when it names none.
    piece
        Its piece.
    standing
        The cell it stands on, from `ChainContext.stands_on`, or ``None`` when it
        stands on none.
    """

    anchor: Reference | None
    earlier: Reference
    first_row: int
    later: Reference | None
    piece: ContinuingPiece
    standing: Reference | None


@dataclass(frozen=True)
class _RowSpan:
    """The rows a cell occupies before and after a join.

    Attributes
    ----------
    source
        A source that identifies the cell in feedback.
    page
        The rows known to belong to the cell in one source table.
    joined
        Its rows in the proposed table.
    open_end
        Whether the label continues without a named cell on this page.
        It may then cover more rows than the page identifies.
    """

    source: Reference
    page: range
    joined: range
    open_end: bool = False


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
    is_cell
        Whether the slot belongs to a table cell.
    """

    path: str
    separator: Separator | None
    sources: list[str]
    is_cell: bool = False


@dataclass(frozen=True)
class _Spanning:
    """A spanning cell, an answer cell that holds a continuing cell's anchor.

    Attributes
    ----------
    carried
        The continuing cells it carries, those whose anchor it holds, in break
        order.
    cell
        The answer cell.
    number
        Its row's position in its unit's rows, from 0.
    unit
        Its unit's position in ``units``, from 0.
    """

    carried: list[_Continuing]
    cell: CellAnswer
    number: int
    unit: int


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
    cell_pages
        Possible pages of the cell naming a figure, when known.
    """

    path: str
    place: _Place
    reference: str
    unit: int
    cell_pages: frozenset[int] = frozenset()


def _appended_rows_match(
    rows: Sequence[RowAnswer],
    *,
    context: ChainContext,
    merged: Mapping[tuple[str, int], tuple[str, int]],
    spanning: Collection[Reference],
    tables: Collection[str],
) -> bool:
    """Check source rows in order, treating a split row as one group.

    Parameters
    ----------
    rows
        The rows proposed for the joined table.
    context
        The chain and its page evidence.
    merged
        The first source row of each split row by fragment.
    spanning
        Anchors of labels that continue across breaks.
    tables
        The page tables connected by table joins.

    Returns
    -------
    bool
        Whether the proposed rows keep the source groups in page order.
    """

    # A continuing label can collect cells from several rows. Its own checks
    # establish which rows it covers. The cells beside it must stay together.
    carried = {
        atom
        for row in rows
        for cell in row.cells or []
        if _is_spanning(cell=cell, context=context, spanning=spanning)
        for atom in _source_atoms(context=context, sources=cell.sources)
    }
    expected: dict[tuple[str, int], set[Reference]] = {}
    for atom in context.member_atoms:
        if atom.item not in tables or atom.row is None:
            continue
        if atom not in context.left_out_atoms and atom not in carried:
            source = (atom.item, atom.row)
            expected.setdefault(merged.get(source, source), set()).add(atom)

    actual = []
    for row in rows:
        atoms = _row_atoms(context=context, row=row, spanning=spanning)
        held = {atom for atom in atoms if atom.item in tables}
        if held:
            actual.append(held)
    return actual == list(expected.values())


def _blank_row_pages(
    table: TableAnswer, *, context: ChainContext | None
) -> list[frozenset[int]]:
    """Find possible pages for pictures in cells with no sources.

    A continuing label can reach a different page from the cell beside it.
    If a row holds only labels and blanks, use the surrounding rows of
    the same ordered table to bound its pages. A box alone gives no such
    order across items.
    """

    if context is None or not any(
        cell.figures and not cell.sources
        for row in table.rows
        for cell in row.cells or []
    ):
        return []

    spanning = {c.anchor for c in _continuing(context) if c.anchor is not None}
    pages = []
    for row in table.rows:
        references = _row_references(context=context, row=row, spanning=spanning)
        sources = [s for ref in references if (s := context.parse(ref)) is not None]
        pages.append(_source_pages(context=context, sources=sources))
    if all(pages):
        return pages

    available = _ordered_table_pages(context=context, table=table)
    if not available:
        return pages

    known = [i for i, row_pages in enumerate(pages) if row_pages]
    for before, after in pairwise([-1, *known, len(pages)]):
        if after == before + 1:
            continue
        # A blank after a split row can start on its last page. A blank
        # before a split row can reach only as far as its first page.
        first = max(pages[before]) if before >= 0 else min(available)
        last = min(pages[after]) if after < len(pages) else max(available)
        possible = frozenset(page for page in available if first <= page <= last)
        for i in range(before + 1, after):
            pages[i] = possible
    return pages


def _box_order(answer: ChainAnswer, *, context: ChainContext) -> ChainAnswer:
    """Order units by their earliest item, as they will appear in the document.

    A table or list linked through a box can supply content to several
    units. Their order in the answer can differ from the reading order.
    """

    members = _unit_items(context=context, uses=_uses(answer))
    order = sorted(
        members, key=lambda index: min(context.places[item] for item in members[index])
    )
    return answer.model_copy(update={"units": [answer.units[i] for i in order]})


def _boxed_entries(
    answer: ChainAnswer, *, context: ChainContext
) -> dict[str, list[str]]:
    """List entries occupying distinct slots in a box, in reading order.

    Flat entries without markers can occupy table cells. Combining two
    entries into one slot would lose their boundary.
    """

    entries: dict[str, list[str]] = {}
    for slot in _slots(_box_order(answer=answer, context=context)):
        named = [ref for ref in slot.sources if ref in context.entries]
        if len(named) == 1:
            entry = named[0]
            entries.setdefault(context.entries[entry], []).append(entry)
    return entries


def _boxed_rows(
    *, answer: ChainAnswer, context: ChainContext
) -> dict[str, list[set[Reference]]]:
    """Collect each table's source cells by output row or list entry."""

    rows: dict[str, list[set[Reference]]] = {}
    for unit in _box_order(answer=answer, context=context).units:
        sources = [
            _source_atoms(context=context, sources=entry.sources)
            for entry in unit.entries or []
        ]
        if unit.table is not None:
            sources.extend(
                _row_atoms(context=context, row=row, spanning=())
                for row in unit.table.rows
            )
        for atoms in sources:
            for item, group in _by_item(atoms).items():
                rows.setdefault(item, []).append(set(group))
    return rows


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


def _cell_source_failure(
    *, path: str, sources: Sequence[Reference | None]
) -> CheckFailure | None:
    """Keep distinct cells from one physical row out of the same slot.

    A split row can join fragments from different pages. A continuing
    label can span several rows. A slot still needs a separate source
    row for each cell, even when a box becomes a list.
    """

    first: dict[tuple[str, int], Reference] = {}
    for source in sources:
        if source is None or source.row is None or source.cell is None:
            continue
        other = first.setdefault((source.item, source.row), source)
        if other != source:
            return _failure(
                check="verdict_joins",
                details={"field": path, "item": source.item, "row": source.row},
                message=(
                    f"{path} combines {other} and {source} from the same row. "
                    "Keep them in separate table cells."
                ),
                page_index=source.page_index,
            )
    return None


def _continuing(context: ChainContext) -> list[_Continuing]:
    """List the chain's continuing cells that apply, in break order.

    Parameters
    ----------
    context
        The chain's context.

    Returns
    -------
    list[_Continuing]
        Each continuing cell of each piece, as `ChainContext.continuing_cells`
        gives them, with the cell it stands on and its anchor.
    """

    found = []
    for _, _, piece in context.pieces:
        earlier_page = context.items[piece.earlier_item][0]
        later_page = context.items[piece.later_item][0]
        count = piece.repeated_header_rows or 0
        for cell in context.continuing_cells(piece):
            earlier = Reference(
                earlier_page,
                piece.earlier_item,
                None,
                cell.earlier_row,
                cell.earlier_cell,
            )
            later = (
                None
                if cell.later_cell is None
                else Reference(
                    later_page, piece.later_item, None, count, cell.later_cell
                )
            )
            standing = context.stands_on(earlier)
            anchor = standing
            left_out = context.left_out_atoms
            if anchor is None and later is not None and later not in left_out:
                anchor = later
            found.append(
                _Continuing(
                    anchor=anchor,
                    earlier=earlier,
                    first_row=count,
                    later=later,
                    piece=piece,
                    standing=standing,
                )
            )
    return found


def _continuing_span_failures(
    answer: ChainAnswer,
    *,
    context: ChainContext,
    ordinary: Mapping[Reference, tuple[int, range]],
) -> list[CheckFailure]:
    """Preserve shared rows even when only a continuing label starts there.

    A payment can span two names, the second of which continues on the
    next page. No ordinary cell starts beside that second name. Compare
    the rows covered by both cells, including when both continue.

    Parameters
    ----------
    answer
        The proposed units.
    context
        The chain and its page evidence.
    ordinary
        The unit and output rows of each cell outside continuing labels.

    Returns
    -------
    list[CheckFailure]
        A failure for each label that gains or loses a neighboring record
        or changes the order of separate records on a source page.
    """

    spans: dict[tuple[int, str], list[_RowSpan]] = {}
    for source, (unit, extent) in ordinary.items():
        original = _page_rows(cell=source, context=context)
        spans.setdefault((unit, source.item), []).append(
            _RowSpan(joined=extent, page=original, source=source)
        )

    failures = []
    for label in _spanning_cells(answer=answer, context=context):
        for item, span in _label_spans(context=context, label=label).items():
            neighbors = spans.setdefault((label.unit, item), [])
            for other in neighbors:
                if _keeps_row_order(first=span, second=other):
                    continue
                failures.append(
                    _failure(
                        check="verdict_joins",
                        details={"cell": str(span.source), "other": str(other.source)},
                        message=(
                            f"Keep the continuing cell for {span.source} and the "
                            f"cell for {other.source} in their original row order "
                            f"in {item}, preserving the rows they share."
                        ),
                        page_index=context.items[item][0],
                    )
                )
                break
            neighbors.append(span)
    return failures


def _copied_problems(
    piece: ContinuingPiece, *, answer: ChainAnswer, context: ChainContext
) -> list[Reason]:
    """Find copied rows that contain either end of a continuing cell.

    A repeat can put the anchor several pages before the later cell.
    Both kept sources belong in the spanning cell. Name each source once,
    at its first break.

    Parameters
    ----------
    piece
        One of the chain's pieces.
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    list[Reason]
        What is wrong, each a clause after the piece's name.
    """

    copied = [
        row.source
        for unit in answer.units
        for row in ([] if unit.table is None else unit.table.rows)
        if row.source is not None
    ]
    firsts: dict[Reference, _Continuing] = {}
    for found in _continuing(context):
        if found.standing is not None:
            firsts.setdefault(found.standing, found)
        if found.later is not None and found.later not in context.left_out_atoms:
            firsts.setdefault(found.later, found)
    problems = []
    for cell, found in firsts.items():
        if found.piece is not piece:
            continue
        problems += [
            Reason(
                condition=f"copied:{cell}",
                message=f"{cell} {_goes_on(cell=cell, found=found)}, so a cell of its "
                f"own must hold it, not the copied row {source}",
            )
            for source in copied
            if cell in _source_atoms([source], context=context)
        ]
    return problems


def _entry_positions(
    answer: ChainAnswer, *, context: ChainContext
) -> dict[str, tuple[int, int]]:
    """Locate sources that start a list entry or explicitly continue it.

    Parameters
    ----------
    answer
        The proposed units.
    context
        The chain's page items and verdicts.

    Returns
    -------
    dict[str, tuple[int, int]]
        The unit and entry indexes for each source connected to the first
        source of its slot. That first source supplies the marker and level.
    """

    continuations = {
        (
            piece.earlier_entry or piece.earlier_item,
            piece.later_entry or piece.later_item,
        )
        for _, _, piece in context.pieces
        if piece.join == "continue_entry"
    }
    # A fragment between two parts of an entry can itself span text items.
    continuations.update(
        (piece.earlier_item, piece.later_item)
        for _, _, piece in context.pieces
        if piece.join == "continue_text"
    )
    positions = {}
    for index, unit in enumerate(answer.units):
        for number, slot in enumerate(unit.entries or []):
            for offset, source in enumerate(slot.sources):
                if offset and (slot.sources[offset - 1], source) not in continuations:
                    break
                positions[source] = (index, number)
    return positions


def _failure(
    check: AssemblyCheckName,
    message: str,
    *,
    condition: str | None = None,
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
    condition
        The cause when the same check can fail in several ways at this location.
    details
        The reference, unit or piece the problem is about.
    page_index
        The page the problem is on, or ``None`` when no single page applies.

    Returns
    -------
    CheckFailure
        The failure, which is strict, with no ``left_because``.
    """

    return with_condition(
        CheckFailure(
            details=details,
            left_because=None,
            message=f"{check}: {message}",
            page_index=page_index,
            strict=True,
        ),
        condition,
    )


def _figure_order_failures(
    table: TableAnswer, *, context: ChainContext, index: int
) -> list[CheckFailure]:
    """Check pictures together when their cells occupy separate rows.

    Each picture may fit either side of a page break on its own. Once
    a cell ends, pictures in later rows must be on the same page or a
    later one. Overlapping cells can share a split row.
    """

    if not context.placed and not any(
        cell.figures for row in table.rows for cell in row.cells or []
    ):
        return []
    if not _ordered_table_pages(context=context, table=table):
        return []

    failures = []
    ends: dict[int, list[str]] = {}
    order = context.figure_order
    previous = None
    for position, row in enumerate(table.rows):
        for figure in ends.get(position, []):
            if previous is None or order[figure][0] > order[previous][0]:
                previous = figure

        for figure, span in _row_figures(context=context, row=row):
            ends.setdefault(position + span, []).append(figure)
            page = order[figure][0]
            if previous is None or page >= order[previous][0]:
                continue
            failures.append(
                _failure(
                    check="references",
                    details={"earlier": previous, "reference": figure, "unit": index},
                    message=f"Row {position} of units[{index}] shows {figure} from "
                    f"page index {page} below the cell showing {previous} from "
                    f"page index {order[previous][0]}. These cells share no rows, "
                    "so their pictures must follow the source page order.",
                    page_index=page,
                )
            )
    return failures


def _figure_pages(
    cell: CellAnswer, *, context: ChainContext, rows: Sequence[RowAnswer]
) -> frozenset[int]:
    """Find the pages on which a cell with sources can show a picture.

    Parameters
    ----------
    cell
        The proposed cell.
    context
        The chain's context.
    rows
        The rows the cell covers in the joined table.

    Returns
    -------
    frozenset[int]
        The pages of the cell's sources, continuations and covered rows.
        An empty set leaves the location undecided.
    """

    held = {
        source for ref in cell.sources if (source := context.parse(ref)) is not None
    }
    pages: set[int] = set()
    spanning: set[Reference] = set()
    for carried in _continuing(context):
        if carried.anchor is None:
            continue
        spanning.add(carried.anchor)
        if carried.anchor in held:
            # A repeated or absent later label contributes no source text.
            pages.add(carried.earlier.page_index)
            pages.add(context.items[carried.piece.later_item][0])

    if cell.row_span > 1:
        for row in rows:
            for ref in _row_references(context=context, row=row, spanning=spanning):
                if (source := context.parse(ref)) is not None:
                    held.add(source)

    return _source_pages(context=context, sources=held).union(pages)


def _figure_problem(
    use: _Use, *, context: ChainContext, found: Reference | None
) -> Reason | None:
    """Tell why a cell's figure cannot be named there, if it cannot.

    Parameters
    ----------
    use
        The figure reference and the cell naming it.
    context
        The chain's context.
    found
        The reference as `ChainContext.parse` reads it, or ``None`` when it names
        nothing in the chain.

    Returns
    -------
    Reason | None
        The reason, or ``None`` when it names a figure item of the chain or offered
        to it that is unplaced and can appear in this cell.
    """

    if use.reference in context.placed:
        table, row, cell = context.placed[use.reference]
        return Reason(
            condition="placed_figure",
            message=f"which page extraction placed in row {row}, cell {cell} of "
            f"{table}, so the program lists it in the cell that holds that one; name "
            "it in no cell's figures",
        )
    if found is None:
        return Reason(
            condition="unknown_figure", message="which names nothing in the chain"
        )
    item = context.items[found.item][1]
    if found.entry is not None or found.row is not None:
        return Reason(condition="figure_id", message="which is not an item's ID")
    if item.kind != ItemKind.FIGURE:
        return Reason(
            condition="figure_kind",
            message=f"which is a {item.kind.value} item, not a figure",
        )
    if use.cell_pages and found.page_index not in use.cell_pages:
        return Reason(
            condition="figure_page",
            message=f"which is on page index {found.page_index}. This cell covers page "
            f"indices {sorted(use.cell_pages)}. Only list a figure in a cell "
            "that reaches its page",
        )
    return None


def _goes_on(found: _Continuing, *, cell: Reference | None = None) -> str:
    """Describe the page cell that a continuation needs.

    Parameters
    ----------
    found
        A continuing cell with an anchor.
    cell
        Its retained earlier or later cell. Defaults to the anchor.

    Returns
    -------
    str
        How the cell connects to the other side of the break.
    """

    if (cell or found.anchor) == found.standing:
        return "goes on past the break"
    if found.standing == found.earlier:
        return f"goes on from {found.earlier}"
    return f"goes on from the left-out cell {found.earlier}"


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


def _holding_unit(
    piece: ContinuingPiece,
    *,
    answer: ChainAnswer,
    context: ChainContext,
    spanning: Collection[Reference],
) -> int | None:
    """Find the table unit that holds both tables of a table piece.

    It is the first table unit whose rows hold cells of both tables outside
    spanning cells. When spanning cells hold every kept cell of one of the two
    tables, the table unit that holds those spanning cells and the other table's
    rows holds both.

    Parameters
    ----------
    piece
        A piece whose join is ``append_rows`` or ``merge_split_row``.
    answer
        The answer.
    context
        The chain's context.
    spanning
        The anchors of the chain's continuing cells.

    Returns
    -------
    int | None
        Its position in ``units``, from 0, or ``None`` when no table unit holds
        both tables.
    """

    tables = (piece.earlier_item, piece.later_item)
    kept = {
        item: {
            atom
            for atom in context.atoms(
                Reference(context.items[item][0], item, None, None, None)
            )
            if atom not in context.left_out_atoms
        }
        for item in tables
    }
    for index, unit in enumerate(answer.units):
        rows = [] if unit.table is None else unit.table.rows
        held = {
            item
            for row in rows
            for item in _row_items(row, context=context, spanning=spanning)
        }
        in_spanning = {
            atom
            for row in rows
            for cell in row.cells or []
            if _is_spanning(cell, context=context, spanning=spanning)
            for atom in _source_atoms(cell.sources, context=context)
        }
        if all(
            item in held or (kept[item] and kept[item] <= in_spanning)
            for item in tables
        ):
            return index
    return None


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
        The anchors of the chain's continuing cells.

    Returns
    -------
    bool
        Whether the cell holds one of them, which makes it a spanning cell.
    """

    return any(
        atom in spanning for atom in _source_atoms(cell.sources, context=context)
    )


def _keeps_row_order(first: _RowSpan, *, second: _RowSpan) -> bool:
    """Keep separate cells in order and cells that share a row together.

    Checking both directions distinguishes sharing a row from one cell
    lying entirely above the other. Only an unknown end can extend to
    reach another record on the same page.
    """

    for left, right in ((first, second), (second, first)):
        above = left.page.stop <= right.page.start
        if above and left.open_end:
            continue
        if above != (left.joined.stop <= right.joined.start):
            return False
    return True


def _label_spans(label: _Spanning, *, context: ChainContext) -> dict[str, _RowSpan]:
    """Find a continuing label's known rows in each source table.

    The label's consecutive fragments include paired repeats. When the
    break names no later cell, the label still covers the first row
    after the headers and may cover further rows on that page.
    """

    joined = range(label.number, label.number + label.cell.row_span)
    spans = {}
    for item, cells in _page_cells(context=context, found=label).items():
        start = _page_rows(cell=cells[0], context=context).start
        stop = _page_rows(cell=cells[-1], context=context).stop
        spans[item] = _RowSpan(joined=joined, page=range(start, stop), source=cells[0])

    for carried in label.carried:
        item = carried.piece.later_item
        start = carried.first_row
        if carried.later is not None or start >= len(_rows(context.items[item][1])):
            continue
        stop = spans[item].page.stop if item in spans else start + 1
        spans[item] = _RowSpan(
            joined=joined,
            open_end=True,
            page=range(start, stop),
            source=carried.earlier,
        )
    return spans


def _left_out_text(found: Reference, *, context: ChainContext) -> Reason | None:
    """Say why a reference names content the verdicts leave out, if it does.

    Parameters
    ----------
    found
        The reference.
    context
        The chain's context.

    Returns
    -------
    Reason | None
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
    return Reason(
        condition="omitted_text",
        message="which the verdict for the break after page index "
        f"{record.earlier_page_index} leaves out as a {record.reason}",
    )


def _list_entry_failures(
    answer: ChainAnswer, *, context: ChainContext
) -> list[CheckFailure]:
    """Check the order and boundaries of list entries in the chain.

    Parameters
    ----------
    answer
        The proposed units.
    context
        The chain's page items and verdicts.

    Returns
    -------
    list[CheckFailure]
        One failure for each source list that lost its sequence of entries.
    """

    members = {
        item
        for _, _, piece in context.pieces
        if piece.join in ("new_entry", "continue_entry", "continue_text")
        for item in (piece.earlier_item, piece.later_item)
    }
    # A list can enter the chain through its enclosing box alone. Only
    # list entries can carry printed markers or nesting levels.
    omitted = {drop.item for drop in context.left_out if drop.reason == "repeated_item"}
    positions = _entry_positions(answer, context=context)
    boxed = None
    failures = []
    for item_id in context.chain.items:
        page_index, item = context.items[item_id]
        if item_id in omitted or not item.entries or item.kind != ItemKind.LIST:
            continue
        first = positions.get(item.entries[0].id)
        if first is not None and all(
            positions.get(entry.id) == (first[0], first[1] + offset)
            for offset, entry in enumerate(item.entries)
        ):
            continue
        if item_id not in members and not any(
            entry.level or (entry.marker or "").strip() for entry in item.entries
        ):
            if boxed is None:
                boxed = _boxed_entries(answer=answer, context=context)
            if boxed.get(item_id) == [entry.id for entry in item.entries]:
                continue
        failures.append(
            _failure(
                check="verdict_joins",
                condition="entry_order",
                details={"item": item_id},
                message=f"Keep the entries of {item_id} in consecutive entries of "
                "one list unit in page order. Only a continue_entry piece can "
                "carry an entry into another.",
                page_index=page_index,
            )
        )
    return failures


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


def _merged_row(
    piece: ContinuingPiece,
    *,
    answer: ChainAnswer,
    context: ChainContext,
    spanning: Collection[Reference],
) -> tuple[int, int] | None:
    """Find where the merged row of a ``merge_split_row`` piece is in an answer.

    Parameters
    ----------
    piece
        One of the chain's pieces.
    answer
        The answer.
    context
        The chain's context.
    spanning
        The anchors of the chain's continuing cells.

    Returns
    -------
    tuple[int, int] | None
        The position in ``units`` of the table unit that holds both tables, and the
        position in its rows of its one row with cells of both outside spanning
        cells. ``None`` when the piece has no merged row to keep (`_split_cells`),
        no table unit holds both tables, or not exactly one row holds cells of both.
    """

    if _split_cells(piece, context=context) is None:
        return None
    unit = _holding_unit(piece, answer=answer, context=context, spanning=spanning)
    if unit is None:
        return None
    table = answer.units[unit].table
    rows = [] if table is None else table.rows
    both = _rows_with_both(rows, context=context, piece=piece, spanning=spanning)
    return (unit, both[0]) if len(both) == 1 else None


def _merged_row_problems(  # noqa: PLR0913 - the row, its place and what it joins
    row: RowAnswer,
    *,
    context: ChainContext,
    covered: Collection[Reference],
    number: int,
    piece: ContinuingPiece,
    spanning: Collection[Reference],
    split: Sequence[Reference],
) -> list[Reason]:
    """Tell how the merged row of a ``merge_split_row`` piece breaks it, if it does.

    The merged row, with the spanning cells whose rows include it, holds every cell
    in ``split``, and its other cells hold no other cell of either table. In each of
    its cells with sources from both tables, the earlier table's sources come first,
    and the later table's first source directly follows the earlier table's last.
    Spanning cells are not looked at for these two rules.

    Parameters
    ----------
    row
        The merged row, the one row of the table unit with cells of both tables.
    context
        The chain's context.
    covered
        The atoms that the spanning cells whose rows include the merged row hold.
    number
        Its position in the table unit's rows, from 0.
    piece
        The piece.
    spanning
        The anchors of the chain's continuing cells.
    split
        The cells the piece joins into one row, from `_split_cells`.

    Returns
    -------
    list[Reason]
        What is wrong, each a clause after the piece's name.
    """

    earlier, later = piece.earlier_item, piece.later_item
    held = [
        atom
        for atom in _row_atoms(row, context=context, spanning=spanning)
        if atom.item in (earlier, later)
    ]
    missing = [str(cell) for cell in split if cell not in held and cell not in covered]
    other = [str(cell) for cell in held if cell not in split]
    problems = []
    if missing or other:
        found = [f"misses {', '.join(missing)}"] if missing else []
        found += [f"holds {', '.join(other)}"] if other else []
        rows = dict.fromkeys(f"{cell.item}/r{cell.row}" for cell in split)
        problems.append(
            Reason(
                condition=f"split_row_members:{number}",
                message=f"row {number} of the table unit that holds both, its one row "
                f"with cells of both, {' and '.join(found)}, and with the spanning "
                "cells whose rows include it, it must hold each cell of "
                f"{' and '.join(rows)} that is not left out, while its other cells "
                "hold no other cell of the two tables",
            )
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
                Reason(
                    condition=f"split_row_order:{number}:{cell_number}",
                    message=f"in row {number} of the table unit that holds both, cells"
                    f"[{cell_number}] lists {', '.join(cell.sources)}, and {earlier}'s "
                    f"sources must come first there, with {later}'s first source right "
                    "after their last",
                )
            )
    return problems


def _merged_table_problems(  # noqa: PLR0913 - the rows and what they join
    rows: Sequence[RowAnswer],
    *,
    cells: Sequence[_Spanning],
    context: ChainContext,
    piece: ContinuingPiece,
    spanning: Collection[Reference],
    split: Sequence[Reference],
) -> list[Reason]:
    """Tell how a table unit holding both tables breaks a ``merge_split_row`` piece.

    Exactly one row holds cells of both tables outside spanning cells, and it keeps
    `_merged_row_problems`' rules, which count the cells the spanning cells whose
    rows include it hold. Every other row with cells of the earlier table comes
    before it, and every other row with cells of the later table comes after it.
    Spanning cells are not looked at for these order rules.

    Parameters
    ----------
    rows
        The rows of the table unit.
    cells
        The spanning cells of the table unit.
    context
        The chain's context.
    piece
        The piece.
    spanning
        The anchors of the chain's continuing cells.
    split
        The cells the piece joins into one row, from `_split_cells`.

    Returns
    -------
    list[Reason]
        What is wrong, each a clause after the piece's name.
    """

    earlier, later = piece.earlier_item, piece.later_item
    sides = [_row_items(row, context=context, spanning=spanning) for row in rows]
    both = _rows_with_both(rows, context=context, piece=piece, spanning=spanning)
    if len(both) != 1:
        return [
            Reason(
                condition="merged_row_count",
                message=f"the table unit that holds both has {len(both)} rows with "
                "cells of both, and exactly one row joins the split row",
            )
        ]
    merged = both[0]
    covered = {
        atom
        for found in cells
        if found.number <= merged < found.number + found.cell.row_span
        for atom in _source_atoms(found.cell.sources, context=context)
    }
    problems = _merged_row_problems(
        rows[merged],
        context=context,
        covered=covered,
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
                Reason(
                    condition=f"merged_row_position:{item}",
                    message=f"in the table unit that holds both, cells of {item} are "
                    f"in {_row_names(wrong)}, {where} row {merged}, its one row with "
                    f"cells of both, and every other row of {item} must come {needed} "
                    "that row",
                )
            )
    return problems


def _mixed_item_failures(
    answer: ChainAnswer, *, context: ChainContext
) -> list[CheckFailure]:
    """Find mixed items the answer does not copy whole.

    A row reference can account for every cell without copying a field on the
    same item. Only a unit that copies the whole item keeps all its content.

    Parameters
    ----------
    answer
        The proposed join.
    context
        The chain's context.

    Returns
    -------
    list[CheckFailure]
        One failure for each such item.
    """

    whole = {unit.item for unit in answer.units}
    failures = []
    for item_id in context.chain.items:
        if item_id in whole:
            continue
        page_index, item = context.items[item_id]
        extra = extra_content(item)
        if extra:
            failures.append(
                _failure(
                    check="coverage",
                    details={"item": item_id},
                    message=f"{item_id} also has {', '.join(extra)}. Keep the item "
                    "whole or set joined to false.",
                    page_index=page_index,
                )
            )
    return failures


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


def _ordered_table_pages(table: TableAnswer, *, context: ChainContext) -> set[int]:
    """Return the source pages when one set of table joins orders the rows."""

    items = {
        item
        for row in table.rows
        for item in _row_items(context=context, row=row, spanning=())
    }
    for group in _table_groups(context):
        if items and items.issubset(group):
            return {context.items[item][0] for item in group}
    return set()


def _ordinary_spans(
    answer: ChainAnswer, *, context: ChainContext, spanning: Collection[Reference]
) -> dict[Reference, tuple[int, range]]:
    """Locate ordinary cells and their paired repeats in the joined tables.

    A split row can repeat a payment that also covers the next record.
    Its text appears once, but each page supplies its own row span to
    check against the cell holding the payment. Continuing labels use
    the same pairing in `_page_cells`.
    """

    spans = {
        source: (index, extent)
        for index, unit in enumerate(answer.units)
        for source, extent in _row_extents(
            context=context, spanning=spanning, unit=unit
        ).items()
        if source.row is not None
    }
    for repeat in context.left_out_atoms:
        kept = context.stands_on(repeat)
        if kept is not None and kept in spans:
            spans[repeat] = spans[kept]
    return spans


def _page_cell_problems(
    found: _Spanning, *, context: ChainContext, split: Collection[str]
) -> list[Reason]:
    """Tell how a spanning cell breaks the order of its page cells, if it does.

    It holds cells only of the tables of the pieces whose continuing cells it
    carries and of the tables in ``split``. It lists its sources one table after
    another, in page order, and each table's page cells lie one under another: each
    starts on the page row after the last page row of the one before it.
    The cells on each page must share a physical column.

    Parameters
    ----------
    found
        The spanning cell.
    context
        The chain's context.
    split
        The two tables of each ``merge_split_row`` piece whose merged row lies
        within its rows, from `_split_tables`.

    Returns
    -------
    list[Reason]
        What is wrong, each a clause after the piece's name.
    """

    first = found.carried[0]
    tables = sorted(
        {
            item
            for carried in found.carried
            for item in (carried.piece.earlier_item, carried.piece.later_item)
        }
        | set(split),
        key=context.places.__getitem__,
    )
    held = [
        atom
        for atom in _source_atoms(found.cell.sources, context=context)
        if atom.cell is not None
    ]
    problems = []
    others = [str(atom) for atom in held if atom.item not in tables]
    if others:
        problems.append(
            Reason(
                condition=f"other_tables:{first.anchor}",
                message=f"the cell that holds {first.anchor}, which {_goes_on(first)}, "
                f"also holds {', '.join(others)}, and it must hold cells only of "
                f"{', '.join(tables)}",
            )
        )
    runs = [item for item, _ in groupby(atom.item for atom in held)]
    if runs != sorted(set(runs), key=context.places.__getitem__):
        problems.append(
            Reason(
                condition=f"table_order:{first.anchor}",
                message=f"the cell that holds {first.anchor} lists "
                f"{', '.join(found.cell.sources)}, and it must list each table's cells "
                "together, the tables in page order",
            )
        )
    for cells in _page_cells(found, context=context).values():
        if len(cells) > 1 and not _share_column(cells=cells, context=context):
            problems.append(
                Reason(
                    condition=f"column:{first.anchor}:{cells[0].item}",
                    message=f"the cells of {cells[0].item} in the cell that holds "
                    f"{first.anchor} must lie one above another in the same column",
                )
            )
        for before, after in pairwise(cells):
            start = _page_rows(before, context=context).stop
            if after.row != start:
                left = (
                    ", which the verdicts leave out"
                    if before in context.left_out_atoms
                    else ""
                )
                problems.append(
                    Reason(
                        condition=f"row_sequence:{before}:{after}",
                        message=f"in the cell that holds {first.anchor}, {after} comes "
                        f"after {before}{left}, so it must start in row {start} of "
                        f"{after.item}, the row after the last row of {before}",
                    )
                )
    return problems


def _page_cells(
    found: _Spanning, *, context: ChainContext
) -> dict[str, list[Reference]]:
    """List the page cells of a spanning cell, by table.

    A repeated label still occupies its rows even when a split-row join
    omitted its text before the next continuation.

    Parameters
    ----------
    found
        The spanning cell.
    context
        The chain's context.

    Returns
    -------
    dict[str, list[Reference]]
        Each table's page cells by its ID: the left-out later cells first, then the
        cells the spanning cell holds, in the order its sources list them.
    """

    cells: dict[str, list[Reference]] = {}
    sources = _source_atoms(context=context, sources=found.cell.sources)
    held = set(sources)
    for atom in context.left_out_atoms:
        if atom.cell is not None and context.stands_on(atom) in held:
            cells.setdefault(atom.item, []).append(atom)
    for atom in sources:
        if atom.cell is not None:
            cells.setdefault(atom.item, []).append(atom)
    return cells


def _page_rows(cell: Reference, *, context: ChainContext) -> range:
    """Give a cell's page rows: its row and the rows its ``row_span`` covers.

    Parameters
    ----------
    cell
        A cell of one of the chain's tables.
    context
        The chain's context.

    Returns
    -------
    range
        The rows' positions in its page's table, or an empty range for a reference
        that is not a cell.
    """

    if cell.row is None or cell.cell is None:
        return range(0)
    span = _rows(context.items[cell.item][1])[cell.row][cell.cell].row_span
    return range(cell.row, cell.row + span)


def _piece_join_problems(
    piece: ContinuingPiece,
    *,
    answer: ChainAnswer,
    context: ChainContext,
    slots: Sequence[_Slot],
    spanning: Collection[Reference],
) -> list[Reason]:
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
        The anchors of the chain's continuing cells.

    Returns
    -------
    list[Reason]
        What is wrong, each a clause after the piece's name, or nothing when the
        units keep the piece.
    """

    earlier, later = context.ends(piece)
    if piece.join in ("continue_entry", "new_entry"):
        end = context.items[piece.earlier_item][1].entries
        start = context.items[piece.later_item][1].entries
        if (end and earlier != end[-1].id) or (start and later != start[0].id):
            return [
                Reason(
                    condition="list_boundary",
                    message="must join a list at its last entry on the earlier page "
                    "and its first entry on the later page",
                )
            ]
    if piece.join in ("continue_text", "continue_entry"):
        if any(_neighbors(slot.sources, earlier, later) for slot in slots):
            return []
        return [
            Reason(
                condition="neighbors",
                message=f"joins {earlier} to {later} with {piece.join}, so they must "
                f"be neighbors in one slot, {earlier} first",
            )
        ]
    if piece.join == "new_entry":
        if _new_entry_kept(answer, earlier=earlier, later=later):
            return []
        return [
            Reason(
                condition="new_entry",
                message=f"starts a new entry at {later} after {earlier}, so one entry "
                "of a list "
                f"unit must end with {earlier} and the next start with {later}",
            )
        ]
    return [
        Reason(
            condition=problem.condition,
            message=f"joins {piece.later_item} to {piece.earlier_item} with "
            f"{piece.join}, but {problem}",
        )
        for problem in _table_join_problems(
            answer, context=context, piece=piece, spanning=spanning
        )
    ]


def _place_problem(place: _Place, *, found: Reference, item: Item) -> Reason | None:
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
    Reason | None
        The reason, or ``None`` when it fits.
    """

    is_row = found.row is not None and found.cell is None
    if place == "row":
        return (
            None
            if is_row
            else Reason(
                condition="expected_row",
                message="which is not a table row, as <item>/r<row>",
            )
        )
    if place == "item":
        whole = found.entry is None and found.row is None
        return (
            None
            if whole
            else Reason(condition="expected_item", message="which is not an item's ID")
        )
    if is_row:
        return Reason(
            condition="unexpected_row",
            message="which is a table row; a slot takes items, list entries and cells",
        )
    if found.cell is not None and place == "text":
        return Reason(
            condition="unexpected_cell",
            message="which is a table cell; a unit's text takes text and code items "
            "and list entries",
        )
    if found.entry is None and found.cell is None and item.kind not in _TEXT_KINDS:
        return Reason(
            condition="slot_kind",
            message=f"which is a {item.kind.value} item; a slot takes text and code "
            "items, list entries and table cells",
        )
    return None


def _reach_problems(
    found: _Spanning,
    *,
    context: ChainContext,
    rows: Sequence[RowAnswer],
    spanning: Collection[Reference],
) -> list[Reason]:
    """Check the rows beside a continuing cell against its page sources.

    For each of its page cells, and for each continuing cell it carries that names no
    later cell, for the later table's first row after the repeated header rows, every
    row of the table unit that holds a cell outside spanning cells from those page
    rows lies within the spanning cell's rows: its own row and the rows its
    ``row_span`` covers. Other spanning cells never count, so a label inside another
    label is checked against the cells beside it.

    Parameters
    ----------
    found
        The spanning cell.
    context
        The chain's context.
    rows
        The rows of the table unit, the one that holds both tables.
    spanning
        The anchors of the chain's continuing cells.

    Returns
    -------
    list[Reason]
        What is wrong, each a clause after the piece's name.
    """

    first = found.carried[0].anchor
    number = found.number
    last = number + found.cell.row_span - 1
    reach = f"row {number}" if last == number else f"rows {number} to {last}"
    covers = [
        (
            cell.item,
            _page_rows(cell, context=context),
            f"the page rows of {cell}"
            + (
                ", which the verdicts leave out,"
                if cell in context.left_out_atoms
                else ""
            ),
        )
        for cells in _page_cells(found, context=context).values()
        for cell in cells
    ]
    covers += [
        (
            carried.piece.later_item,
            range(carried.first_row, carried.first_row + 1),
            f"{carried.piece.later_item}/r{carried.first_row}, the first row after the "
            f"repeated header rows, where {carried.anchor} names no later cell",
        )
        for carried in found.carried
        if carried.later is None
    ]
    beside = [_row_atoms(context=context, row=row, spanning=spanning) for row in rows]
    expected: set[int] = set()
    problems = []
    for item, covered, name in covers:
        positions = {
            position
            for position, atoms in enumerate(beside)
            if any(atom.item == item and atom.row in covered for atom in atoms)
        }
        expected.update(positions)
        outside = sorted(p for p in positions if not number <= p <= last)
        if outside:
            problems.append(
                Reason(
                    condition=f"short_span:{first}:{item}",
                    message=f"the cell that holds {first} spans {reach} of the table "
                    f"unit that holds both, and cells from {name} are in "
                    f"{_row_names(outside)}, which must lie within its rows",
                )
            )
    # A named label must not extend into an unrelated record. When the
    # later page has no cell for it, its last row there is unknown.
    open_ends = {each.piece.later_item for each in found.carried if each.later is None}
    extra = [
        position
        for position, atoms in enumerate(beside)
        if number <= position <= last
        and position not in expected
        and any(atom.row is not None and atom.item not in open_ends for atom in atoms)
    ]
    if extra:
        problems.append(
            Reason(
                condition=f"long_span:{first}",
                message=f"the cell that holds {first} spans {reach}, but its page "
                f"cells do not cover the sources in {_row_names(extra)}",
            )
        )
    return problems


def _reference_problem(use: _Use, *, context: ChainContext) -> Reason | None:
    """Tell why a reference cannot be where it is, if it cannot.

    Parameters
    ----------
    use
        The reference and where it is.
    context
        The chain's context.

    Returns
    -------
    Reason | None
        The reason, as a clause after the reference, or ``None`` when it is
        allowed there.
    """

    found = context.parse(use.reference)
    if use.place == "figure":
        return _figure_problem(context=context, found=found, use=use)
    if found is None:
        return Reason(
            condition="unknown_ref", message="which names nothing in the chain"
        )
    item = context.items[found.item][1]
    if found.item in context.offered:
        return Reason(
            condition="offered_figure",
            message="which is a figure offered to the chain, so it can be named only "
            "in a cell's figures",
        )
    rows = _rows(item)
    if found.row is not None and (
        found.row >= len(rows)
        or (found.cell is not None and found.cell >= len(rows[found.row]))
    ):
        return Reason(
            condition="missing_source", message=f"which {found.item} does not have"
        )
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
        The anchors of the chain's continuing cells. A cell that holds one is not
        looked at.

    Returns
    -------
    list[Reference]
        The atoms of its copied row and of its other cells' sources that name the
        chain's content.
    """

    return _source_atoms(
        _row_references(row, context=context, spanning=spanning), context=context
    )


def _row_extents(
    unit: ChainUnit, *, context: ChainContext, spanning: Collection[Reference]
) -> dict[Reference, range]:
    """Find the output rows covered by each ordinary source cell.

    A copied row keeps the original spans. A box can also become a list,
    where each entry occupies one row. Continuing labels have their own
    checks because they can collect several cells of the same column.
    """

    extents = {
        source: range(number, number + 1)
        for number, entry in enumerate(unit.entries or [])
        for source in _source_atoms(context=context, sources=entry.sources)
    }
    if unit.table is None:
        return extents

    for number, row in enumerate(unit.table.rows):
        if row.source is not None:
            for source in _source_atoms(context=context, sources=[row.source]):
                original = _page_rows(cell=source, context=context)
                extents[source] = range(number, number + original.stop - original.start)
        for cell in row.cells or []:
            sources = _source_atoms(context=context, sources=cell.sources)
            if any(source in spanning for source in sources):
                continue
            for source in sources:
                extents[source] = range(number, number + cell.row_span)
    return extents


def _row_figures(row: RowAnswer, *, context: ChainContext) -> list[tuple[str, int]]:
    """List pictures and their cell spans after validating the references.

    A copied row keeps its original spans. A placed picture can follow a
    repeated label into a cell that starts on an earlier page.
    """

    if row.source is not None:
        source = context.reference(row.source)
        rows = _rows(context.items[source.item][1])
        return [
            (figure, rows[number][column].row_span)
            for figure, (item, number, column) in context.figure_cells.items()
            if item == source.item and number == source.row
        ]

    pictures = []
    for cell in row.cells or []:
        pictures.extend((figure, cell.row_span) for figure in cell.figures)
        if context.placed:
            placed = placed_in(context=context, sources=cell.sources)
            pictures.extend((figure, cell.row_span) for figure in placed)
    return pictures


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
        The anchors of the chain's continuing cells. A cell that holds one is not
        looked at.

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
        The anchors of the chain's continuing cells.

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


def _row_span_failures(
    answer: ChainAnswer, *, context: ChainContext, spanning: Collection[Reference]
) -> list[CheckFailure]:
    """Keep a cell beside the same records as in its source table.

    Only compare rows identified by surviving cells of that table.
    A row can move after a header omission or split, and a span can
    extend onto another page without changing these relationships.
    """

    spans = _ordinary_spans(answer=answer, context=context, spanning=spanning)
    positions: dict[str, dict[int, tuple[int, int]]] = {}
    for source, (index, extent) in spans.items():
        if source.row is not None:
            positions.setdefault(source.item, {})[source.row] = (index, extent.start)

    failures = _unpaired_span_failures(context)
    if spanning:
        failures += _continuing_span_failures(
            answer=answer, context=context, ordinary=spans
        )
    for source, (unit_index, extent) in spans.items():
        original = _page_rows(cell=source, context=context)
        if original.stop == original.start + 1 and extent.stop == extent.start + 1:
            continue
        for row, (other, number) in positions[source.item].items():
            if (row in original) == (other == unit_index and number in extent):
                continue
            action = "must cover" if row in original else "must not cover"
            failures.append(
                _failure(
                    check="verdict_joins",
                    details={"item": source.item, "row": row, "unit": unit_index},
                    message=f"The cell holding {context.stands_on(source)} "
                    f"{action} the content of "
                    f"{source.item}/r{row}. Preserve the source row span.",
                    page_index=source.page_index,
                )
            )
            break
    return failures


def _row_uses(
    table: TableAnswer,
    *,
    blank_pages: Sequence[frozenset[int]],
    context: ChainContext | None,
    index: int,
    position: int,
) -> list[_Use]:
    """List the references of one row of a joined table with where they are.

    Parameters
    ----------
    table
        The proposed table.
    blank_pages
        The possible pages of each row when checking pictures in blank cells.
    context
        The chain's context when checking references.
    index
        Its unit's position in ``units``, from 0.
    position
        The row's position in the table, from 0.

    Returns
    -------
    list[_Use]
        Its copied row, then each cell's sources and figures.
    """

    row = table.rows[position]
    path = f"units[{index}].table.rows[{position}]"
    uses = (
        [] if row.source is None else [_Use(f"{path}.source", "row", row.source, index)]
    )
    for cell_number, cell in enumerate(row.cells or []):
        cell_path = f"{path}.cells[{cell_number}]"
        uses += [
            _Use(f"{cell_path}.sources[{number}]", "cell", reference, index)
            for number, reference in enumerate(cell.sources)
        ]
        if not cell.figures:
            continue
        end = position + cell.row_span
        pages: frozenset[int] = frozenset()
        if context is not None and cell.sources:
            pages = _figure_pages(
                cell=cell, context=context, rows=table.rows[position:end]
            )
        elif not cell.sources:
            pages = pages.union(*blank_pages[position:end])
        uses += [
            _Use(
                cell_pages=pages,
                path=f"{cell_path}.figures[{number}]",
                place="figure",
                reference=reference,
                unit=index,
            )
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


def _rows_with_both(
    rows: Sequence[RowAnswer],
    *,
    context: ChainContext,
    piece: ContinuingPiece,
    spanning: Collection[Reference],
) -> list[int]:
    """List the rows of a table unit that hold cells of both of a piece's tables.

    Parameters
    ----------
    rows
        The rows of the table unit.
    context
        The chain's context.
    piece
        A piece that joins two tables.
    spanning
        The anchors of the chain's continuing cells. A cell that holds one is not
        looked at.

    Returns
    -------
    list[int]
        The rows' positions, from 0, in order.
    """

    tables = {piece.earlier_item, piece.later_item}
    return [
        number
        for number, row in enumerate(rows)
        if tables <= _row_items(row, context=context, spanning=spanning)
    ]


def _share_column(*, cells: Sequence[Reference], context: ChainContext) -> bool:
    """Check vertical alignment within one page, allowing different cell widths.

    A row span can shift the listed cell index on the next row. Compare
    actual column intervals on this page before combining the sources.
    """

    rows = _rows(context.items[cells[0].item][1])
    boundaries = {cell.row for cell in cells if cell.row is not None}
    _, problems, columns = place_cells(boundaries=boundaries, joined=False, rows=rows)
    if problems:
        return False
    intervals = [
        columns[cell.row][cell.cell]
        for cell in cells
        if cell.row is not None and cell.cell is not None
    ]
    return max(left for left, _ in intervals) < min(right for _, right in intervals)


def _slot_join_failures(
    *, context: ChainContext, slots: Sequence[_Slot]
) -> list[CheckFailure]:
    """Check cell neighbors and separators using the same pairs as copying."""

    failures = []
    required = {
        pair: join.how for pair, join in context.joins.items() if join.required_in_cell
    }
    for slot in slots:
        sources = [context.parse(source) for source in slot.sources]
        if len(sources) > 1:
            failure = _cell_source_failure(path=slot.path, sources=sources)
            if failure is not None:
                failures.append(failure)
        missing = None
        for index, (earlier, later) in enumerate(pairwise(sources)):
            if slot.is_cell and earlier is not None and later is not None:
                required.pop((earlier, later), None)
            if (
                missing is None
                and slot.separator is None
                and (earlier, later) not in context.joins
            ):
                missing = slot.sources[index], slot.sources[index + 1]
        if missing is not None:
            failures.append(
                _failure(
                    check="verdict_joins",
                    details={"field": slot.path},
                    message=(
                        f"{slot.path} has the neighbors {missing[0]} and {missing[1]}, "
                        "which no piece of the verdicts joins, so give it a separator"
                    ),
                    page_index=None,
                )
            )

    for (earlier, later), how in required.items():
        failures.append(
            _failure(
                check="verdict_joins",
                details={"earlier": str(earlier), "later": str(later)},
                message=(
                    f"keep {earlier} immediately before {later} in one table "
                    f"cell for the {how} join"
                ),
                page_index=earlier.page_index,
            )
        )
    return failures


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
                        is_cell=True,
                        path=f"{path}.table.rows[{row_number}].cells[{cell_number}]",
                        separator=cell.separator,
                        sources=cell.sources,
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


def _source_pages(
    sources: Collection[Reference], *, context: ChainContext
) -> frozenset[int]:
    """Include all fragments of a split row even when some text repeats."""

    pages = {source.page_index for source in sources}
    for source in sources:
        if source.row is not None:
            pages.update(context.split_pages.get((source.item, source.row), ()))
    return frozenset(pages)


def _spanning_cells(answer: ChainAnswer, *, context: ChainContext) -> list[_Spanning]:
    """List an answer's spanning cells.

    A spanning cell is an answer cell that holds a continuing cell's anchor. A row
    copied whole is not a cell, so `_copied_problems` checks it.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    list[_Spanning]
        Each spanning cell, in the order of the answer's units, rows and cells.
    """

    continuing = [found for found in _continuing(context) if found.anchor is not None]
    cells = []
    for index, unit in enumerate(answer.units):
        for number, row in enumerate([] if unit.table is None else unit.table.rows):
            for cell in row.cells or []:
                held = set(_source_atoms(cell.sources, context=context))
                carried = [found for found in continuing if found.anchor in held]
                if carried:
                    cells.append(
                        _Spanning(carried=carried, cell=cell, number=number, unit=index)
                    )
    return cells


def _spanning_problems(
    piece: ContinuingPiece,
    *,
    answer: ChainAnswer,
    context: ChainContext,
    spanning: Collection[Reference],
    unit: int,
) -> list[Reason]:
    """Tell how the spanning cells that carry a table piece's continuing cells break it.

    Each spanning cell that carries one of the piece's continuing cells sits in the
    table unit that holds both tables, and holds the later cell of each of them when
    one is named and the verdicts keep it. Each spanning cell is checked once against
    `_page_cell_problems` and `_reach_problems`, with the first piece whose continuing
    cells it carries. No copied row holds either end of a continuing cell
    (`_copied_problems`). A continuing cell with no anchor is not checked, and a cell
    no table unit holds is left to the ``coverage`` check.

    Parameters
    ----------
    piece
        The piece.
    answer
        The answer.
    context
        The chain's context.
    spanning
        The anchors of the chain's continuing cells.
    unit
        The position in ``units`` of the table unit that holds both tables.

    Returns
    -------
    list[Reason]
        What is wrong, each a clause after the piece's name.
    """

    problems = _copied_problems(piece, answer=answer, context=context)
    for found in _spanning_cells(answer, context=context):
        carried = [each for each in found.carried if each.piece is piece]
        if not carried:
            continue
        first = found.carried[0]
        if found.unit != unit:
            problems.append(
                Reason(
                    condition=f"spanning_unit:{first.anchor}",
                    message=f"the cell that holds {first.anchor}, which "
                    f"{_goes_on(first)}, is in units[{found.unit}], and it must be in "
                    f"units[{unit}], the table unit that holds both",
                )
            )
        held = _source_atoms(found.cell.sources, context=context)
        problems += [
            Reason(
                condition=f"separated:{each.standing}:{each.later}",
                message=f"{each.standing} goes on past the break with {each.later}, so "
                f"the cell that holds {each.standing} must hold {each.later} too",
            )
            for each in carried
            if each.later is not None
            and each.later not in held
            and each.later not in context.left_out_atoms
        ]
        table = answer.units[unit].table
        if first.piece is not piece or table is None:
            continue
        split = _split_tables(found, answer=answer, context=context, spanning=spanning)
        problems += _page_cell_problems(found, context=context, split=split)
        if found.unit == unit:
            problems += _reach_problems(
                found, context=context, rows=table.rows, spanning=spanning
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
        for found in _continuing(context)
        if found.piece is piece
        for atom in (found.earlier, found.later)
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


def _split_tables(
    found: _Spanning,
    *,
    answer: ChainAnswer,
    context: ChainContext,
    spanning: Collection[Reference],
) -> set[str]:
    """List the tables of the split rows a spanning cell reaches across.

    Parameters
    ----------
    found
        The spanning cell.
    answer
        The answer.
    context
        The chain's context.
    spanning
        The anchors of the chain's continuing cells.

    Returns
    -------
    set[str]
        The two tables of each ``merge_split_row`` piece whose merged row, from
        `_merged_row`, is in the spanning cell's table unit and lies within its
        rows: its own row and the rows its ``row_span`` covers.
    """

    tables = set()
    for _, _, piece in context.pieces:
        place = _merged_row(piece, answer=answer, context=context, spanning=spanning)
        if place is None:
            continue
        unit, row = place
        if (
            unit == found.unit
            and found.number <= row < found.number + found.cell.row_span
        ):
            tables |= {piece.earlier_item, piece.later_item}
    return tables


def _table_grid_problems(table: TableAnswer, *, context: ChainContext) -> list[Reason]:
    """Check copied and rebuilt rows together when all copied rows exist."""

    rows: list[Sequence[TableCell | CellAnswer]] = []
    for row in table.rows:
        if row.source is None:
            rows.append(row.cells or [])
            continue
        # The references check reports an unknown row. Its spans are unknown too.
        found = context.parse(row.source)
        if found is None or found.row is None:
            return []
        source = _rows(context.items[found.item][1])
        if found.row >= len(source):
            return []
        rows.append(source[found.row])
    return grid_problems(header_rows=table.header_rows, joined=True, rows=rows)[1]


def _table_groups(context: ChainContext) -> list[list[str]]:
    """Group the page tables whose rows must stay in order across breaks."""

    groups = LinkedGroups()
    for _, _, piece in context.pieces:
        if piece.join in ("append_rows", "merge_split_row"):
            groups.join(first=piece.earlier_item, second=piece.later_item)
    return groups.groups()


def _table_join_problems(
    answer: ChainAnswer,
    *,
    context: ChainContext,
    piece: ContinuingPiece,
    spanning: Collection[Reference],
) -> list[Reason]:
    """Tell how the units break an ``append_rows`` or ``merge_split_row`` piece.

    Which table unit holds both tables, from `_holding_unit`, and how its rows hold
    them, is found without looking at spanning cells, which `_spanning_problems`
    checks.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.
    piece
        The piece.
    spanning
        The anchors of the chain's continuing cells.

    Returns
    -------
    list[Reason]
        What the table unit holding both tables gets wrong, then what the spanning
        cells that carry the piece's continuing cells get wrong, or that no table
        unit holds both, or nothing when the units keep the piece.
    """

    earlier, later = piece.earlier_item, piece.later_item
    index = _holding_unit(piece, answer=answer, context=context, spanning=spanning)
    if index is None:
        return [
            Reason(
                condition="separate_tables",
                message=f"no table unit holds the rows of both {earlier} and {later}",
            )
        ]
    table = answer.units[index].table
    rows = [] if table is None else table.rows
    spans = _spanning_problems(
        piece, answer=answer, context=context, spanning=spanning, unit=index
    )
    split = _split_cells(piece, context=context)
    problems: list[Reason] = []
    if split is not None:
        cells = [
            found
            for found in _spanning_cells(answer, context=context)
            if found.unit == index
        ]
        problems += _merged_table_problems(
            cells=cells,
            context=context,
            piece=piece,
            rows=rows,
            spanning=spanning,
            split=split,
        )
    return problems + spans


def _table_row_failures(
    answer: ChainAnswer, *, context: ChainContext, spanning: Collection[Reference]
) -> list[CheckFailure]:
    """Check row membership and order across each continued table.

    A middle page may contribute only to a spanning cell. Comparing each
    break separately then leaves the rows on either side unrelated.

    Parameters
    ----------
    answer
        The proposed join.
    context
        The chain and its page evidence.
    spanning
        Anchors of labels that continue across breaks.

    Returns
    -------
    list[CheckFailure]
        One failure for each group missing its ordered source rows.
    """

    merged: dict[tuple[str, int], tuple[str, int]] = {}
    for _, _, piece in context.pieces:
        if piece.join == "merge_split_row" and (rows := context.merged_rows(piece)):
            # A row can continue through several consecutive breaks.
            earlier = (piece.earlier_item, rows[0])
            merged[piece.later_item, rows[1]] = merged.get(earlier, earlier)

    failures = []
    linked = _table_groups(context)
    for group in linked:
        tables = set(group)
        if any(
            _appended_rows_match(
                context=context,
                merged=merged,
                rows=unit.table.rows,
                spanning=spanning,
                tables=tables,
            )
            for unit in answer.units
            if unit.table is not None
        ):
            continue
        failures.append(
            _failure(
                check="verdict_joins",
                details={"items": group},
                message=f"Keep the cells of each source row together in one table "
                f"in their original row order across {', '.join(group)}. Combine "
                "only the fragments of a split row.",
                page_index=context.items[group[0]][0],
            )
        )
    # A box link has no append or split piece. Its page rows still have
    # known membership and order, even if they end up in separate units.
    joined = {item for group in linked for item in group}
    remaining = [
        atom
        for atom in context.member_atoms
        if atom.row is not None
        and atom.item not in joined
        and context.items[atom.item][1].kind == ItemKind.TABLE
        and atom not in context.left_out_atoms
    ]
    if remaining:
        rows = _boxed_rows(answer=answer, context=context)
        for item, atoms in _by_item(remaining).items():
            expected = [set(row) for _, row in groupby(atoms, key=lambda a: a.row)]
            if rows.get(item) != expected:
                failures.append(
                    _failure(
                        check="verdict_joins",
                        condition="row_order",
                        details={"item": item},
                        message=f"Keep the cells of each row of {item} together "
                        "in their original row order.",
                        page_index=context.items[item][0],
                    )
                )
    return failures


def _unit_items(*, context: ChainContext, uses: Sequence[_Use]) -> dict[int, set[str]]:
    """Collect each unit's source items, excluding the figures its cells show."""

    items: dict[int, set[str]] = {}
    for use in uses:
        if use.place == "figure":
            continue
        found = context.parse(use.reference)
        if found is not None and found.item in context.chain.items:
            items.setdefault(use.unit, set()).add(found.item)
    return items


def _unit_problems(
    index: int, unit: ChainUnit, *, context: ChainContext
) -> list[Reason]:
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
    list[Reason]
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
            Reason(
                condition=f"fields:{used}",
                message=f"{path} is a {unit.kind.value} unit, so it fills {used} and "
                f"sets {others} "
                f"to null, but it fills {', '.join(filled) or 'none of them'}",
            )
        )
    found = None if unit.item is None else context.parse(unit.item)
    if found is not None and found.item in context.chain.items:
        kind = context.items[found.item][1].kind
        if kind != unit.kind:
            problems.append(
                Reason(
                    condition="item_kind",
                    message=f"{path}.item is {unit.item}, a {kind.value} item, not a "
                    f"{unit.kind.value} item",
                )
            )
    if unit.text is not None and not unit.text.sources:
        problems.append(
            Reason(
                condition="text_without_source", message=f"{path}.text has no sources"
            )
        )
    problems += [
        Reason(
            condition=f"entry_without_source:{number}",
            message=f"{path}.entries[{number}] has no sources",
        )
        for number, entry in enumerate(unit.entries or [])
        if not entry.sources
    ]
    for number, row in enumerate([] if unit.table is None else unit.table.rows):
        if (row.source is None) == (row.cells is None):
            given = "neither" if row.source is None else "both"
            problems.append(
                Reason(
                    condition=f"row_fields:{number}",
                    message=f"{path}.table.rows[{number}] gives {given} of source and "
                    "cells; give one and set the other to null",
                )
            )
    return problems


def _unit_source_problems(
    *, context: ChainContext, index: int, items: Collection[str]
) -> list[Reason]:
    """Keep separate continuations and prevent a caption from becoming its target."""

    if not items:
        return [
            Reason(
                condition="no_members",
                message=f"units[{index}] names none of the chain's content",
            )
        ]
    groups = {context.chain.source_groups[item] for item in items}
    if len(groups) > 1:
        return [
            Reason(
                condition="independent_pieces",
                message=f"units[{index}] mixes independent continuations. Keep their "
                "content "
                "in separate units even when they name the same repeated item.",
            )
        ]
    roles = {context.items[item][1].role for item in items}
    if ItemRole.CAPTION in roles and len(roles) > 1:
        return [
            Reason(
                condition="mixed_caption",
                message=f"units[{index}] must keep the caption separate from other "
                "content",
            )
        ]
    return []


def _unpaired_span_failures(context: ChainContext) -> list[CheckFailure]:
    """Keep an omitted cell from disappearing beside a retained record.

    A repeated header or a split cell without a known counterpart can
    span further rows. If one of those rows survives, the join cannot
    preserve the relationship without guessing where the cell belongs.
    """

    unpaired = {
        atom: _page_rows(cell=atom, context=context)
        for atom in context.left_out_atoms
        if atom.cell is not None and context.stands_on(atom) is None
    }
    if not unpaired:
        return []

    retained: dict[str, set[int]] = {}
    for atom in context.member_atoms:
        if atom.row is not None and atom not in unpaired:
            retained.setdefault(atom.item, set()).add(atom.row)

    failures = []
    for source, rows in unpaired.items():
        if rows.stop <= rows.start + 1:
            continue
        if any(rows.start < row < rows.stop for row in retained.get(source.item, ())):
            failures.append(
                _failure(
                    check="verdict_joins",
                    details={"cell": str(source)},
                    message=f"The omitted cell {source} spans a later record "
                    "without a known matching cell. Keep these tables separate.",
                    page_index=source.page_index,
                )
            )
    return failures


def _uses(answer: ChainAnswer, *, context: ChainContext | None = None) -> list[_Use]:
    """List every reference of an answer with where it is.

    Parameters
    ----------
    answer
        The answer.
    context
        Supply the chain's context to check the pages of illustrated cells.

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
        if unit.table is not None:
            blank_pages = _blank_row_pages(context=context, table=unit.table)
            for position in range(len(unit.table.rows)):
                uses += _row_uses(
                    blank_pages=blank_pages,
                    context=context,
                    index=index,
                    position=position,
                    table=unit.table,
                )
        if unit.item is not None:
            uses.append(_Use(f"{path}.item", "item", unit.item, index))
    return uses


def blank_replacement(
    *, plain: bool, previous: str | None = None, source: str, value: str | None
) -> bool:
    """Check whether a blank erases the source or the version being corrected.

    Null copies the source in a plain version. Only the simplifier can remove
    notation, so a source made entirely of marks may have no plain words left.

    Parameters
    ----------
    plain
        Whether the value is a plain version.
    previous
        The version that the value replaces, if any.
    source
        The text that the value rewrites or translates.
    value
        The new text, or ``None`` to keep the source.

    Returns
    -------
    bool
        Whether the value is blank although the source or earlier version has words to
        keep.
    """

    if value is None or value.strip():
        return False
    if plain:
        return any(char.isalnum() for text in (source, previous or "") for char in text)
    return bool(source.strip() or (previous or "").strip())


def check_coverage(answer: ChainAnswer, context: ChainContext) -> list[CheckFailure]:
    """Check that every piece of the chain's content has one place.

    Each atom must occur once across the units and the omissions. The figures
    a cell shows do not count. An item with extra content must be copied whole.
    No two units may start with the same item, since a unit's ID comes from its
    earliest item. An answer that cannot join the chain passes.

    Parameters
    ----------
    answer
        The answer.
    context
        The chain's context.

    Returns
    -------
    list[CheckFailure]
        A failure for each mixed item not copied whole, each item with atoms in
        no place or in more than one place, and each unit that starts with the
        same item as an earlier one.
    """

    if not answer.joined:
        return []
    uses = _uses(answer)
    used = context.left_out_atoms.copy()
    for use in uses:
        found = None if use.place == "figure" else context.parse(use.reference)
        if found is not None and found.item in context.chain.items:
            used.update(context.atoms(found))
    expected = context.member_atoms
    failures = _mixed_item_failures(answer, context=context)
    for condition, label, atoms in (
        (
            "missing_piece",
            "is in no unit",
            [atom for atom in expected if not used[atom]],
        ),
        (
            "duplicate_piece",
            "is named more than once",
            [atom for atom in expected if used[atom] > 1],
        ),
    ):
        for item, group in _by_item(atoms).items():
            named = ", ".join(str(atom) for atom in group[:_ATOMS_NAMED])
            rest = len(group) - _ATOMS_NAMED
            failures.append(
                _failure(
                    check="coverage",
                    condition=condition,
                    details={"atoms": [str(atom) for atom in group], "item": item},
                    message=(
                        f"{named}"
                        + (f" and {rest} more" if rest > 0 else "")
                        + f" {label}. "
                        "Count each piece once across the units and the omissions."
                    ),
                    page_index=group[0].page_index,
                )
            )
    starts: dict[str, int] = {}
    for index, items in _unit_items(context=context, uses=uses).items():
        first = min(items, key=context.places.__getitem__)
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
                    check="headings",
                    condition="duplicate_heading",
                    details={"unit": unit},
                    message=f"{unit} is named {counts[unit]} times in nodes and "
                    "left_out. Name each heading unit once",
                    page_index=page_index,
                )
            )
        elif not counts[unit]:
            failures.append(
                _failure(
                    check="headings",
                    condition="missing_heading",
                    details={"unit": unit},
                    message=f"{unit} is in neither nodes nor left_out. Put each "
                    "heading unit in one of them",
                    page_index=page_index,
                )
            )
    return failures


def check_kinds(answer: ChainAnswer, context: ChainContext) -> list[CheckFailure]:
    """Check that each unit fills the field its kind uses and no other.

    A text or code unit fills text, a list unit entries, a table unit table, and a
    figure, field or formula unit item, which names one of the chain's items of the
    unit's kind. Each text and list entry has a source, each table row gives either
    a copied row or its cells. Each unit holds content from one connected
    group of sources. Captions stay separate from other roles.
    The resulting table must have valid spans and a header within its rows.
    An answer that cannot join the chain gives no units.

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
    items = _unit_items(context=context, uses=_uses(answer))
    for index, unit in enumerate(answer.units):
        problems = _unit_problems(index, unit, context=context)
        if unit.table is not None and not problems:
            problems.extend(
                Reason(
                    condition=problem.condition,
                    message=f"units[{index}].table {problem}",
                )
                for problem in _table_grid_problems(context=context, table=unit.table)
            )
        problems += _unit_source_problems(
            context=context, index=index, items=items.get(index, ())
        )
        failures += [
            _failure(
                check="kinds",
                condition=problem.condition,
                details={"unit": index},
                message=problem.message,
                page_index=None,
            )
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
    answer: PlainAnswer,
    texts: Sequence[PlainSent],
    *,
    original: PlainAnswer | None = None,
) -> list[CheckFailure]:
    """Check that every text sent gets one plain version, and no other text does.

    The style pieces of each plain version must join to it, and a null plain version
    has none, since its text keeps its own styles. An empty list of pieces counts as
    none.

    Parameters
    ----------
    answer
        The batch's answer.
    texts
        The texts sent.
    original
        The answer under review when checking a proposed correction.

    Returns
    -------
    list[CheckFailure]
        One failure per plain version for an ID not sent, then one per ID sent that
        is given more than once or not at all, in the order the texts were sent, then
        failures for blanks that lose words and for mismatched style pieces.
    """

    sent = {text.id: text.text for text in texts}
    previous: dict[str, str | None] = {}
    if original is not None:
        # A duplicate can survive exhaustion. The first version takes priority.
        for text in original.texts:
            previous.setdefault(text.id, text.plain)

    counts = Counter(text.id for text in answer.texts)
    failures = [
        _failure(
            check="plain_versions",
            condition="unknown_id",
            details={"id": text.id},
            message=f"texts[{index}] names {text.id}, which is not a text in this "
            "batch. Give plain versions only for the IDs listed",
            page_index=None,
        )
        for index, text in enumerate(answer.texts)
        if text.id not in sent
    ]
    for text_id in sent:
        count = counts[text_id]
        if count > 1:
            failures.append(
                _failure(
                    check="plain_versions",
                    condition="duplicate_id",
                    details={"id": text_id},
                    message=f"{text_id} is given {count} times in texts. Give each ID "
                    "once",
                    page_index=None,
                )
            )
        elif not count:
            failures.append(
                _failure(
                    check="plain_versions",
                    condition="missing_id",
                    details={"id": text_id},
                    message=f"{text_id} has no plain version. Give every ID listed, "
                    "with null when the text needs no change",
                    page_index=None,
                )
            )
    failures += [
        _failure(
            check="plain_versions",
            condition="blank_plain",
            details={"id": text.id},
            message=f"{text.id} has a blank plain version. Keep the words or give null "
            "to copy the text unchanged",
            page_index=None,
        )
        for text in answer.texts
        if text.id in sent
        and blank_replacement(
            plain=True,
            previous=previous.get(text.id),
            source=sent[text.id],
            value=text.plain,
        )
    ]
    for text in answer.texts:
        pieces = text.plain_styles or []
        if not pieces:
            continue
        if text.plain is None:
            failures.append(
                _failure(
                    check="plain_versions",
                    condition="styles_without_plain",
                    details={"id": text.id},
                    message=f"{text.id} has plain_styles for a null plain version. "
                    "Give null plain_styles when plain is null, since the text keeps "
                    "its own styles",
                    page_index=None,
                )
            )
        elif "".join(piece.text for piece in pieces) != text.plain:
            failures.append(
                _failure(
                    check="plain_versions",
                    condition="plain_styles",
                    details={"id": text.id},
                    message=f"{text.id} has plain_styles whose pieces do not join to "
                    "its plain version. Split the plain version itself into pieces, "
                    "so that joined they give it character for character, spaces and "
                    "line breaks included",
                    page_index=None,
                )
            )
    return failures


def check_references(answer: ChainAnswer, context: ChainContext) -> list[CheckFailure]:
    """Check that every reference names the chain's content where its kind allows.

    A unit's text takes text and code items and list entries, and a list entry or
    table cell also takes table cells. A copied row names a table row, a unit's item
    names an item, and a cell's figures name figure items, of the chain or offered
    to it, that page extraction placed in no table cell. The destination must
    be able to reach the figure's page. Pictures in disjoint row spans
    of a continued table stay in page order. An offered figure is named only there.
    Rows and cells exist in their tables, and nothing named is content the
    verdicts leave out.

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
    for use in _uses(answer=answer, context=context):
        problem = _reference_problem(use, context=context)
        if problem is None:
            continue
        found = context.parse(use.reference)
        failures.append(
            _failure(
                check="references",
                condition=f"{use.path}:{problem.condition}",
                details={"reference": use.reference, "unit": use.unit},
                message=f"{use.path} is {use.reference}, {problem}",
                page_index=None if found is None else found.page_index,
            )
        )
    if not failures:
        for index, unit in enumerate(answer.units):
            if unit.table is not None:
                failures += _figure_order_failures(
                    context=context, index=index, table=unit.table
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
    start the next. Continued lists and marked or nested lists in boxes keep
    their entries in separate, consecutive slots in page order. Only an explicit
    continuation can extend an entry across a break. Table joins and boxes
    in two forms keep the cells of each source row together
    in their original row order. Each cell still spans the same
    surviving rows of its source table. Each slot takes at most one cell
    from each source row. Only the two parts of a split row combine.

    One table unit holds the rows of a ``merge_split_row`` piece's two tables, and
    exactly one of its rows, the merged row, holds cells of both. The merged row,
    with the spanning cells whose rows include it, holds every cell of the earlier
    table's last row and of the later table's merged row, its first row after the
    repeated header rows, that the verdicts do not leave out and that no continuing
    cell of the piece names, and the merged row's other cells hold no other cell of
    either table. In each of its cells with sources from both tables, the earlier
    table's sources come first, and the later table's first source directly follows
    the earlier table's last. Every other row with cells of the earlier table comes
    before the merged row, and every other row with cells of the later table comes
    after it. When the later table has no merged row left, or each cell of it is
    left out by the verdicts or is the later cell of one of the piece's continuing
    cells, the piece is checked as an ``append_rows`` piece is.

    A continuing cell stands on its earlier cell when retained. Named or
    uniquely aligned repeats lead back to the retained cell, including
    across split rows. Other omissions have no known source.
    A spanning cell is an answer cell that holds the cell a continuing cell
    stands on, or, for a continuing cell that stands on none, its later cell when
    one is named and the verdicts keep it, and it carries each such continuing cell.
    Its page cells are the cells it holds and the later cells of the continuing
    cells it carries that the verdicts leave out. A cell's page rows are its row and
    the rows its ``row_span`` covers in its page's table. The rules above, which
    table unit holds both tables, the order of its rows, no row mixing the two for
    ``append_rows``, and the merged row, look only at cells outside spanning cells,
    apart from the merged row's first rule, which also counts the cells of the
    spanning cells whose rows include it. When spanning cells hold every kept cell
    of one of the two tables, the table unit that holds both is the one that holds
    those spanning cells and the other table's rows.

    Each spanning cell is a cell of its own, not part of a copied row, in the table
    unit that holds both tables of each piece whose continuing cells it carries. It
    holds cells only of those tables and of the two tables of each
    ``merge_split_row`` piece whose merged row lies within its rows, so a label in a
    row split at one break can go on past another break in one cell. It holds the
    later cell of each continuing cell it carries, when one is named and not left
    out. It lists its sources one table after another, in page order, and each
    table's page cells, a left-out later cell first, share a column and follow
    each other vertically. A continuing label cannot extend over unrelated rows.
    For each of its page cells, and for each continuing cell it carries
    that names no later cell, for the later table's first row after the repeated
    header rows, every row of the table unit that holds a cell outside spanning
    cells from those page rows lies within the spanning cell's rows, its own row and
    the rows its ``row_span`` covers. The joined cells must also keep the rows
    they shared and the order of separate records in each source table, even
    when every cell on a row continues across a break. A continuing cell
    that stands on no cell and has no later cell the verdicts keep is not checked.

    An explicit join between two nonempty, named or uniquely aligned cells
    requires those sources to be neighbors in one table cell, earlier first.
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
        A failure for each way the units break a piece, each list that loses its
        entry boundaries or order, and each slot that needs a separator.
    """

    if not answer.joined:
        return []
    failures = []
    slots = _slots(answer)
    spanning = frozenset(
        found.anchor for found in _continuing(context) if found.anchor is not None
    )
    for index, position, piece in context.pieces:
        for problem in _piece_join_problems(
            piece, answer=answer, context=context, slots=slots, spanning=spanning
        ):
            failures.append(
                _failure(
                    check="verdict_joins",
                    condition=problem.condition,
                    details={
                        "earlier_page_index": index,
                        "field": f"pieces[{position}]",
                    },
                    message=f"pieces[{position}] of the verdict for the break after "
                    f"page index {index} {problem}",
                    page_index=index,
                )
            )
    failures += _list_entry_failures(answer, context=context)
    failures += _table_row_failures(answer=answer, context=context, spanning=spanning)
    if not failures and any(atom.cell is not None for atom in context.member_atoms):
        failures += _row_span_failures(
            answer=answer, context=context, spanning=spanning
        )
    return failures + _slot_join_failures(context=context, slots=slots)


def retry_message(failures: Mapping[AssemblyCheckName, list[CheckFailure]]) -> str:
    """Write the message that sends an answer back to the model.

    Parameters
    ----------
    failures
        Each check's failures to send back, from the retry rule's
        `pydelity.utils.check_retries.Ruling.send_back`.

    Returns
    -------
    str
        A line asking for the whole answer again, then the failures in groups, one
        per line.
    """

    return (
        "Your answer has problems that can be checked without reading the pages. "
        "Answer again with the whole answer.\n"
        + failure_groups(failures, shown="the pages")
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

    results = {name: check(answer, context) for name, check in CHECKS.items()}
    if (
        answer.joined
        and not any(results.values())
        and broken_figures(answer, context=context)
    ):
        results["coverage"].append(
            _failure(
                check="coverage",
                condition="illustrated_cell",
                details={},
                message="Keep each illustrated source cell in a table and assign each "
                "offered picture to at most one cell.",
                page_index=None,
            )
        )
    if (
        answer.joined
        and not any(results.values())
        and broken_readings(answer, context=context)
    ):
        results["coverage"].append(
            _failure(
                check="coverage",
                condition="crossing_reading",
                details={},
                message="Keep every piece of a crossing reading together in one "
                "table unless the whole reading repeats.",
                page_index=None,
            )
        )
    return results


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
    answer: PlainAnswer,
    texts: Sequence[PlainSent],
    *,
    original: PlainAnswer | None = None,
) -> dict[AssemblyCheckName, list[CheckFailure]]:
    """Run the check on a batch of plain versions.

    Parameters
    ----------
    answer
        The batch's answer.
    texts
        The texts sent.
    original
        The answer under review when checking a proposed correction.

    Returns
    -------
    dict[AssemblyCheckName, list[CheckFailure]]
        The ``plain_versions`` check's failures, empty when it passed.
    """

    return {
        "plain_versions": check_plain_versions(
            answer=answer, original=original, texts=texts
        )
    }


def run_window_checks(
    answer: ChainAnswer, window: WindowContext
) -> dict[AssemblyCheckName, list[CheckFailure]]:
    """Run every check on a window's answer with the units of the earlier windows.

    The answer's units come first and the earlier units it does not give again after
    them, so a failure names a unit of the answer as the answer numbers it. They are
    checked against the chain's content up to the window's last page. An answer that
    cannot join the chain is checked alone.

    Parameters
    ----------
    answer
        The window's answer.
    window
        The window.

    Returns
    -------
    dict[AssemblyCheckName, list[CheckFailure]]
        Each check's failures, in the order the checks run, with an empty list for
        a check that passed.
    """

    if not answer.joined:
        return run_checks(answer, window.through)
    so_far = answer.model_copy(update={"units": [*window.earlier, *answer.units]})
    return run_checks(so_far, window.through)
