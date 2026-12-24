"""Assembly's code that follows the page-break verdicts and copies page content.

Nothing here asks a model. From each break's effective verdict, code keeps the values
it can apply and lists each other one as a ``verdict_not_applied`` review issue. It
merges the page containers a verdict links into document containers, groups the items
the verdicts link into chains, copies items into units, records the continuation
markers and the content the verdicts leave out as repeats, and checks that every atom
of page content is in one place in the document. Once the outline is made, it gives
each unit its section path.

An atom is the smallest piece of page content assembly accounts for: a list entry of
a list item, a cell of a table item, and every other item whole. A list with no
entries and a table with no cells count as one atom each.

A chain's answer names page content by reference, and code builds the chain's units
from it: it copies each referenced text from the page files and joins neighboring
texts by the verdicts' joins, or by the slot's separator where no verdict joins them.
Where two texts meet, the earlier text loses its trailing whitespace and the later
text its leading whitespace. A ``newline`` join removes only the later text's blank
lines before its first line with content, so code keeps that line's indentation. No
other character of a copied text changes. Each style run stays on its characters, and
a space or line break that a join adds takes the style of the characters on both sides
when the two have the same style. A table cell keeps the fill of its first source cell,
and a document container the fill of its first page container.

A chain whose request with every page is too long for the model is joined in windows
of pages, each starting on the page where the one before it ends. A window's answer
gives again the units of the earlier windows that hold an item on its first page,
and is checked with the other earlier units against the chain's content up to its
last page.
"""

# Standard Library
import re

from collections import Counter
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cached_property
from typing import Literal, NamedTuple

# Package Library
from pydelity.assembling.schemas import (
    CellAnswer,
    ChainAnswer,
    ChainUnit,
    ContainerPiece,
    DocumentContainer,
    LeftOut,
    LeftOutReason,
    MarkerRecord,
    Outline,
    Separator,
    Slot,
    Source,
    TableAnswer,
    Text,
    Unit,
    UnitCell,
    UnitEntry,
    UnitField,
    UnitFigure,
    UnitPiece,
    UnitReading,
    UnitReadingPiece,
    UnitTable,
    UnresolvedFigure,
)
from pydelity.errors import AssemblyError
from pydelity.extracting.readings import _place_cells
from pydelity.extracting.schemas import (
    Container,
    ContainerStatus,
    Entry,
    Item,
    PageFile,
    ReadingPiece,
    Table,
    TableCell,
)
from pydelity.extracting.text_layer import comparison_form
from pydelity.extracting.validators import _figure_cell_problem
from pydelity.review import ReviewIssue
from pydelity.styles import StyledText, StyleRun
from pydelity.surveying.schemas import Bookmark, ItemKind, ItemRole, Profile
from pydelity.verifying.schemas import (
    BreakVerdict,
    CaptionLink,
    ContinuationMarker,
    ContinuingCell,
    ContinuingPiece,
    MismatchedBox,
    TextJoin,
    _repeats_after_start,
)
from pydelity.verifying.validators import (
    _JOIN_END_KINDS,
    _JOIN_START_KINDS,
    _earlier_cell_problem,
    _entry_end_message,
    _repeat_matches,
)

# The most atoms the atom check's error lists in each group (missing, not on any
# page, in more than one place). It counts the rest, as in "and 45 more".
_ATOMS_NAMED = 20

# The hyphens a ``dehyphenate`` join removes from the end of the earlier text:
# hyphen-minus, hyphen and soft hyphen.
_HYPHENS = ("-", "\u2010", "\u00ad")

# A reference to a table row or cell: ``<item>/r<row>`` or ``<item>/r<row>/c<cell>``.
_ROW_FORM = re.compile(r"(?P<item>[^/]+)/r(?P<row>\d+)(?:/c(?P<cell>\d+))?")

# What goes between two joined texts for each separator.
_SEPARATORS = {"newline": "\n", "no_space": "", "space": " "}

# What an ID in ``mismatched_boxes`` names on its page: a table item, a container,
# or a table item that is page furniture.
type _BoxForm = Literal["table", "container", "furniture"]


class _Ancestry:
    """Resolve links by page and local ID, including after document reload."""

    def __init__(self, containers: Sequence[DocumentContainer]) -> None:
        """Withhold ambiguous targets even if one of them looks plausible."""

        self._pieces: dict[tuple[int, str], tuple[str, ContainerPiece] | None] = {}
        for box in containers:
            for piece in box.pieces:
                key = piece.page_index, piece.container
                self._pieces[key] = None if key in self._pieces else (box.id, piece)

    def parent(self, pieces: Sequence[ContainerPiece | UnitPiece]) -> str | None:
        """Summarize only direct links supported by every piece."""

        parents = set()
        for piece in pieces:
            path = self.walk(piece)
            if not path.boxes:
                return None
            if isinstance(piece, ContainerPiece) and (
                path.boxes[-1][1].parent == piece.container
            ):
                return None
            parents.add(path.boxes[0][0])
        return next(iter(parents)) if len(parents) == 1 else None

    def walk(self, piece: ContainerPiece | UnitPiece) -> "_BoxPath":
        """Stop before a missing, ambiguous or repeated box on this page."""

        seen: set[str] = set()
        if isinstance(piece, ContainerPiece):
            own = self._pieces.get((piece.page_index, piece.container))
            if own is None:
                return _BoxPath(boxes=(), piece=piece, status="broken")
            seen.add(own[0])
            target = piece.parent
        else:
            target = piece.container
        status = piece.status
        boxes: list[tuple[str, ContainerPiece]] = []
        while status == "linked" and target is not None:
            found = self._pieces.get((piece.page_index, target))
            # Read the next edge from the local piece. Two local boxes
            # in one continuation group cannot be nested in themselves.
            if found is None or found[0] in seen:
                break
            seen.add(found[0])
            boxes.append(found)
            _, box = found
            target, status = box.parent, box.status
        if status != "root" or target is not None:
            status = "broken"
        elif boxes:
            status = "linked"
        return _BoxPath(boxes=tuple(boxes), piece=piece, status=status)


class _BoxPath(NamedTuple):
    """One local walk, with each proven box paired with its document ID."""

    piece: ContainerPiece | UnitPiece
    boxes: tuple[tuple[str, ContainerPiece], ...]
    status: ContainerStatus

    @property
    def ids(self) -> tuple[str, ...]:
        """List the enclosing boxes from innermost to outermost."""

        return tuple(key for key, _ in self.boxes)


@dataclass(frozen=True)
class _BreakPages:
    """A break's two page files, for checking which verdict values apply.

    Attributes
    ----------
    decided
        Whether the verdict is a decision, rather than the break's kept verdict.
    earlier
        The page file of the page before the break.
    earlier_items
        The earlier page's items by ID.
    later
        The page file of the page after the break.
    later_items
        The later page's items by ID.
    """

    decided: bool
    earlier: PageFile
    earlier_items: dict[str, Item]
    later: PageFile
    later_items: dict[str, Item]

    def skip(
        self, message: str, *, details: dict[str, object], item: str | None = None
    ) -> ReviewIssue:
        """Make the ``verdict_not_applied`` issue for a value assembly skips.

        Parameters
        ----------
        message
            What the value names and why it cannot apply, such as ``pieces[1] ends in
            p0003-099, which is not an item on page 4, so assembly skips the piece``.
        details
            The value's place in the verdict as ``field``, and the IDs it names.
        item
            The item the issue is about, when a page of the break has it.

        Returns
        -------
        ReviewIssue
            The issue, on the page before the break.
        """

        index = self.earlier.page_index
        source = "decision" if self.decided else "kept verdict"
        return ReviewIssue(
            check="verdict_not_applied",
            details={
                "pages": [index, index + 1],
                "verdict": "decision" if self.decided else "kept",
                **details,
            },
            item_id=item,
            left_because=None,
            message=f"pages {index + 1} and {index + 2}: verdict_not_applied: in the "
            f"{source}, {message}",
            page_index=index,
            step="assembly",
        )


class _Extent(NamedTuple):
    """Map original offsets by shift, clipped to the retained destination interval."""

    shift: int
    start: int
    end: int


class _Groups:
    """Groups of IDs that links join, kept as a union-find structure."""

    def __init__(self) -> None:
        """Start with no IDs."""

        self._parent: dict[str, str] = {}

    def _root(self, key: str) -> str:
        """Find the ID that stands for a key's group, adding the key if it is new.

        Parameters
        ----------
        key
            The ID.

        Returns
        -------
        str
            The group's root ID.
        """

        self._parent.setdefault(key, key)
        root = key
        while self._parent[root] != root:
            root = self._parent[root]
        # Point every ID on the way straight at the root, so later look-ups are short.
        while self._parent[key] != root:
            self._parent[key], key = root, self._parent[key]
        return root

    def add(self, key: str) -> None:
        """Add an ID as a group of its own, unless it is in a group already.

        Parameters
        ----------
        key
            The ID.
        """

        self._root(key)

    def groups(self) -> list[list[str]]:
        """List the groups.

        Returns
        -------
        list[list[str]]
            Each group's IDs in the order they were first added, the groups in the
            order of their first ID.
        """

        found: dict[str, list[str]] = {}
        for key in list(self._parent):
            found.setdefault(self._root(key), []).append(key)
        return list(found.values())

    def join(self, first: str, second: str) -> None:
        """Put two IDs, and the groups they are in, into one group.

        Parameters
        ----------
        first
            One ID.
        second
            The other ID.
        """

        self._parent[self._root(second)] = self._root(first)


class _Join(NamedTuple):
    """A verdict's text operation and whether it requires one output cell."""

    how: TextJoin | None
    required_in_cell: bool


def _aligned_cells(
    *, earlier: Item, later: Item, rows: tuple[int, int]
) -> dict[int, int]:
    """Match listed cells that occupy the same columns across a page break.

    Parameters
    ----------
    earlier
        The table before the break.
    later
        The table after the break.
    rows
        The two source row indices, earlier first.

    Returns
    -------
    dict[int, int]
        Earlier cell index by later cell index. Different grid widths, invalid
        spans and intervals split into several cells give no match.
    """

    last, merged = rows
    widths, problems, above = _place_cells(
        boundaries=(last,), joined=False, rows=_rows(earlier)
    )
    other_widths, other_problems, below = _place_cells(
        boundaries=(merged,), joined=False, rows=_rows(later)
    )
    if problems or other_problems or len(set(widths + other_widths)) != 1:
        return {}
    positions = {span: index for index, span in enumerate(above[last])}
    return {
        index: positions[span]
        for index, span in enumerate(below[merged])
        if span in positions
    }


def _answer_entry(slot: Slot, *, context: "ChainContext", entry_id: str) -> UnitEntry:
    """Build one entry of a list unit from a slot of a chain's answer.

    Parameters
    ----------
    slot
        The entry's slot.
    context
        The chain's context.
    entry_id
        The entry's ID, such as ``u-p0003-007.2``.

    Returns
    -------
    UnitEntry
        The entry, with the marker of its first source and its level plus the shift
        of its item when that source is a list entry, and ``None`` and 0 otherwise.
    """

    references = [context.reference(source) for source in slot.sources]
    first = references[0]
    level, marker = 0, None
    if first.entry is not None:
        entry = context.entry(first)
        level = entry.level + context.shifts.get(first.item, 0)
        marker = entry.marker
    text = _joined_text(slot.sources, context=context, separator=slot.separator)
    return UnitEntry(
        id=entry_id,
        level=level,
        marker=marker,
        sources=[_source(reference) for reference in references],
        text=_text("", language=context.items[first.item][1].language, styles=())
        if text is None
        else text,
    )


def _answer_table(table: TableAnswer, *, context: "ChainContext") -> UnitTable:
    """Build a table unit's rows from a table of a chain's answer.

    Parameters
    ----------
    table
        The answer's table.
    context
        The chain's context.

    Returns
    -------
    UnitTable
        The table, with the answer's header rows and spans. A copied row keeps its
        cells and spans as extracted. Each cell lists its figures in source order
        and keeps the fill of its first source cell.
    """

    copies: dict[str, UnitTable | None] = {}
    ranges: dict[Reference, _Extent] = {}
    rows = []
    for row in table.rows:
        if row.source is not None:
            reference = context.reference(row.source)
            page_index, item = context.items[reference.item]
            if item.id not in copies:
                copies[item.id] = _table(
                    item.table,
                    item=item,
                    page_index=page_index,
                    placed=context.figure_cells,
                )
            copied = copies[item.id]
            rows.append([] if copied is None else copied.rows[reference.row or 0])
            continue
        rows.append(
            [
                UnitCell(
                    col_span=cell.col_span,
                    figures=_cell_figures(cell, context=context),
                    fill=context.fill(context.reference(cell.sources[0]))
                    if cell.sources
                    else None,
                    row_span=cell.row_span,
                    sources=[
                        _source(context.reference(source)) for source in cell.sources
                    ],
                    text=_joined_text(
                        cell.sources,
                        context=context,
                        ranges=ranges,
                        separator=cell.separator,
                    ),
                )
                for cell in row.cells or []
            ]
        )
    return UnitTable(
        header_rows=table.header_rows,
        readings=_readings(items=context.items, ranges=ranges, rows=rows),
        rows=rows,
    )


def _answer_unit(
    unit: ChainUnit, *, containers: _Ancestry, context: "ChainContext"
) -> Unit:
    """Build a unit from one unit of a chain's answer that passed every check.

    Parameters
    ----------
    unit
        The answer's unit.
    containers
        The page boxes indexed by page and local ID.
    context
        The chain's context.

    Returns
    -------
    Unit
        The unit, its text copied from the page files and joined, with no section
        path and its caption not yet linked. Its first piece gives its ID.
        Its role and label come from the first piece of the unit's kind,
        or from the first piece when none has that kind.
    """

    if unit.item is not None:
        page_index, item = context.items[unit.item]
        return _item_unit(
            item,
            containers=containers,
            page_index=page_index,
            placed=context.figure_cells,
        )

    references = [context.reference(source) for source in _unit_references(unit)]
    pieces = _unit_pieces(references, context=context)
    items = [context.items[piece.item][1] for piece in pieces]
    first = items[0]

    # A table whose first piece is a heading item stays a table with the table's
    # role, so the outline does not take it for a heading.
    own_kind = next((item for item in items if item.kind == unit.kind), first)
    unit_id = f"u-{first.id}"
    return Unit(
        caption_of=None,
        container=containers.parent(pieces),
        entries=None
        if unit.entries is None
        else [
            _answer_entry(slot, context=context, entry_id=f"{unit_id}.{position}")
            for position, slot in enumerate(unit.entries, start=1)
        ],
        field=None,
        figure=None,
        id=unit_id,
        joined=len({piece.page_index for piece in pieces}) > 1,
        kind=unit.kind,
        label=own_kind.label,
        latex=None,
        pages=sorted({piece.page_index for piece in pieces}),
        pieces=pieces,
        role=own_kind.role,
        section_path=[],
        section_path_text=[],
        table=None
        if unit.table is None
        else _answer_table(unit.table, context=context),
        text=None
        if unit.text is None
        else _joined_text(
            unit.text.sources, context=context, separator=unit.text.separator
        ),
    )


def _applicable_pieces(
    verdict: BreakVerdict, *, pages: _BreakPages
) -> tuple[list[tuple[int, ContinuingPiece]], list[ReviewIssue]]:
    """Keep usable pieces at their original positions and reject competing joins."""

    # The two judgments can agree that nothing continues without comparing
    # their pieces. Those pieces cannot authorize joins or omissions.
    if not verdict.continues:
        return [], [
            pages.skip(
                f"continues is false, so assembly skips pieces[{position}] "
                f"from {piece.earlier_item} to {piece.later_item}",
                details={"field": f"pieces[{position}]", "item": piece.later_item},
                item=piece.later_item
                if piece.later_item in pages.later_items
                else None,
            )
            for position, piece in enumerate(verdict.pieces)
        ]

    pieces: list[tuple[int, ContinuingPiece]] = []
    issues: list[ReviewIssue] = []
    by_item: dict[str, ContinuingPiece] = {}
    conflicts: set[str] = set()
    for position, piece in enumerate(verdict.pieces):
        problem = _piece_problem(pages=pages, piece=piece, position=position)
        if problem is not None:
            issues.append(problem)
            continue
        applied = piece
        if piece.join in ("append_rows", "merge_split_row"):
            applied, skipped = _table_piece(pages=pages, piece=piece, position=position)
            issues.extend(skipped)
            if applied is None:
                continue

        # Neither list depth nor text joins can depend on the order of
        # competing instructions. Check both ends before applying any drops.
        for item in (applied.earlier_item, applied.later_item):
            if by_item.setdefault(item, applied) != applied:
                conflicts.add(item)
        pieces.append((position, applied))

    kept = []
    for position, piece in pieces:
        item = (
            piece.earlier_item if piece.earlier_item in conflicts else piece.later_item
        )
        if item not in conflicts:
            kept.append((position, piece))
            continue
        name = f"pieces[{position}]"
        issues.append(
            pages.skip(
                f"{name} conflicts with another continuation of item {item}, "
                "so assembly skips the piece",
                details={"field": name, "item": item},
                item=item,
            )
        )
    return kept, issues


def _atom_key(atom: "Reference") -> tuple[int, str, str, int, int]:
    """Sort atoms by page, item, entry, row and cell.

    Parameters
    ----------
    atom
        The atom.

    Returns
    -------
    tuple[int, str, str, int, int]
        The sort key, with -1 or an empty string for the parts the atom lacks.
    """

    return (
        atom.page_index,
        atom.item,
        atom.entry or "",
        -1 if atom.row is None else atom.row,
        -1 if atom.cell is None else atom.cell,
    )


def _atoms_text(label: str, atoms: Iterable["Reference"]) -> str | None:
    """Name some atoms for the atom check's error.

    Parameters
    ----------
    label
        What is wrong with them, such as ``missing``.
    atoms
        The atoms.

    Returns
    -------
    str | None
        Such as ``missing p0003-007, p0003-008.2``, with a count of the rest past
        the first 20; ``None`` when there are none.
    """

    ordered = sorted(atoms, key=_atom_key)
    if not ordered:
        return None
    named = ", ".join(str(atom) for atom in ordered[:_ATOMS_NAMED])
    rest = len(ordered) - _ATOMS_NAMED
    return f"{label} {named}" + (f" and {rest} more" if rest > 0 else "")


def _box_form(
    box_id: str, *, page: PageFile, items: Mapping[str, Item]
) -> _BoxForm | None:
    """Tell what an ID in ``mismatched_boxes`` names on its page.

    Parameters
    ----------
    box_id
        The ID.
    page
        The page file it is named for.
    items
        The page's items by ID.

    Returns
    -------
    _BoxForm | None
        ``table``, ``container`` or ``furniture`` for a table item that is page
        furniture, and ``None`` for an item of another kind or an ID the page does not
        have.
    """

    item = items.get(box_id)
    if item is not None:
        if item.kind != ItemKind.TABLE:
            return None
        return "furniture" if item.role == ItemRole.ARTIFACT else "table"
    if any(container.id == box_id for container in page.containers):
        return "container"
    return None


def _box_links(
    verdict: BreakVerdict, *, pages: _BreakPages
) -> tuple[list[tuple[str, str]], list[tuple[str, str]], list[ReviewIssue]]:
    """Sort the verdict's boxes in two forms into the links assembly applies.

    Parameters
    ----------
    verdict
        The effective verdict.
    pages
        The break's pages.

    Returns
    -------
    tuple[list[tuple[str, str]], list[tuple[str, str]], list[ReviewIssue]]
        Each box as its table item's ID and its container's ID; each entry that
        names a container on both pages, as a pair of containers to merge; and an
        issue for each entry assembly skips.
    """

    boxes, containers, issues = [], [], []
    for position, box in enumerate(verdict.mismatched_boxes):
        sides = (
            (box.earlier, pages.earlier, pages.earlier_items),
            (box.later, pages.later, pages.later_items),
        )
        forms = [
            _box_form(box_id, items=items, page=page) for box_id, page, items in sides
        ]
        problem = _box_problem(box, forms=forms, pages=pages, position=position)
        if problem is not None:
            issues.append(problem)
        elif forms == ["container", "container"]:
            containers.append((box.earlier, box.later))
        elif forms[0] == "table":
            boxes.append((box.earlier, box.later))
        else:
            boxes.append((box.later, box.earlier))
    return boxes, containers, issues


def _box_problem(
    box: MismatchedBox,
    *,
    forms: Sequence[_BoxForm | None],
    pages: _BreakPages,
    position: int,
) -> ReviewIssue | None:
    """Find why assembly cannot apply an entry of ``mismatched_boxes``, if it cannot.

    Parameters
    ----------
    box
        The entry.
    forms
        What its earlier and later IDs name on their pages.
    pages
        The break's pages.
    position
        Its position in ``mismatched_boxes``, from 0.

    Returns
    -------
    ReviewIssue | None
        The issue, or ``None`` when the entry applies.
    """

    name = f"mismatched_boxes[{position}]"
    for box_id, form, page, side in (
        (box.earlier, forms[0], pages.earlier, "earlier"),
        (box.later, forms[1], pages.later, "later"),
    ):
        number = page.page_index + 1
        if form is None:
            return pages.skip(
                f"{name} names {box_id}, which is not a table item or a container on "
                f"page {number}, so assembly skips it",
                details={"field": f"{name}.{side}", "item": box_id},
            )
        if form == "furniture":
            return pages.skip(
                f"{name} names {box_id}, which is page furniture, so assembly skips it",
                details={"field": f"{name}.{side}", "item": box_id},
                item=box_id,
            )
    if forms[0] == forms[1] == "table":
        return pages.skip(
            f"{name} pairs {box.earlier} and {box.later}, which are both tables, so "
            "assembly skips it",
            details={"field": name, "item": box.earlier},
            item=box.earlier,
        )
    return None


def _caption_link_item_problem(
    item_id: str, *, item: Item | None, number: int, times: int
) -> str | None:
    """Find why a caption link cannot name an item, if it cannot.

    Parameters
    ----------
    item_id
        The item's ID.
    item
        The item, or ``None`` when the page across the break from the caption does
        not have it.
    number
        That page's number, from 1.
    times
        How many times the link names the item.

    Returns
    -------
    str | None
        What the link names and why it cannot, such as ``names p0004-002, which is
        page furniture``, or ``None`` when the link can name the item.
    """

    if times > 1:
        return f"names {item_id} {times} times"
    if item is None:
        return f"names {item_id}, which is not an item on page {number}"
    if item.kind not in (ItemKind.FIGURE, ItemKind.TABLE):
        return (
            f"names {item_id}, a {item.kind.value} item, but a caption link names "
            "only tables and figures"
        )
    if item.role == ItemRole.ARTIFACT:
        return f"names {item_id}, which is page furniture"
    return None


def _caption_link_problem(
    link: CaptionLink, *, kept: Mapping[str, int], pages: _BreakPages, position: int
) -> ReviewIssue | None:
    """Find why assembly cannot apply a caption link, if it cannot.

    A link applies when its caption is an item with role caption on one page of the
    break, no link before it that applies has the same caption, and it names at
    least one item, each once, each a table or figure on the other page that is not
    page furniture.

    Parameters
    ----------
    link
        The caption link.
    kept
        The position in ``caption_links`` of each link before it that applies, by
        its caption.
    pages
        The break's pages.
    position
        Its position in ``caption_links``, from 0.

    Returns
    -------
    ReviewIssue | None
        The issue for the first problem found, or ``None`` when the link applies.
    """

    name = f"caption_links[{position}]"
    details: dict[str, object] = {"field": name, "item": link.caption}
    numbers = (pages.earlier.page_index + 1, pages.later.page_index + 1)
    sides = (
        (pages.earlier_items, pages.later_items, numbers[1]),
        (pages.later_items, pages.earlier_items, numbers[0]),
    )
    found = next(
        (
            (own[link.caption], other, number)
            for own, other, number in sides
            if link.caption in own
        ),
        None,
    )
    if found is None:
        return pages.skip(
            f"{name} names {link.caption} as its caption, which is not an item on "
            f"page {numbers[0]} or {numbers[1]}, so assembly skips it",
            details=details,
        )
    caption, other, number = found
    problem = None
    if caption.role != ItemRole.CAPTION:
        problem = (
            f"names {link.caption} as its caption, but its role is {caption.role.value}"
        )
    elif link.caption in kept:
        problem = (
            f"names {link.caption}, the caption of caption_links[{kept[link.caption]}]"
        )
    elif not link.items:
        problem = "names no item"
    if problem is not None:
        return pages.skip(
            f"{name} {problem}, so assembly skips it",
            details=details,
            item=link.caption,
        )
    for item_id, times in Counter(link.items).items():
        item = other.get(item_id)
        problem = _caption_link_item_problem(
            item_id, item=item, number=number, times=times
        )
        if problem is not None:
            return pages.skip(
                f"{name} {problem}, so assembly skips it",
                details={"field": name, "item": item_id},
                item=item_id if item is not None else link.caption,
            )
    return None


def _caption_links(
    verdict: BreakVerdict, *, pages: _BreakPages
) -> tuple[list[CaptionLink], list[ReviewIssue]]:
    """Keep the caption links that assembly can apply.

    Parameters
    ----------
    verdict
        The effective verdict.
    pages
        The break's pages.

    Returns
    -------
    tuple[list[CaptionLink], list[ReviewIssue]]
        The links that apply, in order, and an issue for each other one.
    """

    links: list[CaptionLink] = []
    issues: list[ReviewIssue] = []
    kept: dict[str, int] = {}
    for position, link in enumerate(verdict.caption_links):
        problem = _caption_link_problem(link, kept=kept, pages=pages, position=position)
        if problem is None:
            kept[link.caption] = position
            links.append(link)
        else:
            issues.append(problem)
    return links, issues


def _container_links(
    verdict: BreakVerdict, *, pages: _BreakPages
) -> tuple[list[tuple[str, str]], list[ReviewIssue]]:
    """Keep the continuing containers that are on their pages.

    Parameters
    ----------
    verdict
        The effective verdict.
    pages
        The break's pages.

    Returns
    -------
    tuple[list[tuple[str, str]], list[ReviewIssue]]
        Each continuing container as its earlier and later ID, and an issue for each
        entry that names a container its page does not have.
    """

    links, issues = [], []
    for position, pair in enumerate(verdict.containers):
        problem = None
        for container, page, side in (
            (pair.earlier, pages.earlier, "earlier"),
            (pair.later, pages.later, "later"),
        ):
            if problem is None and all(
                known.id != container for known in page.containers
            ):
                problem = pages.skip(
                    f"containers[{position}] names {container}, which is not a "
                    f"container on page {page.page_index + 1}, so assembly skips it",
                    details={
                        "container": container,
                        "field": f"containers[{position}].{side}",
                    },
                )
        if problem is None:
            links.append((pair.earlier, pair.later))
        else:
            issues.append(problem)
    return links, issues


def _cell_figures(cell: CellAnswer, *, context: "ChainContext") -> list[str]:
    """Keep each offered or placed picture once, in page reading order."""

    figures = set(cell.figures).union(_placed_in(cell.sources, context=context))
    return [f"u-{key}" for key in sorted(figures, key=context.figure_order.__getitem__)]


def _continuing_cells(
    piece: ContinuingPiece, *, pages: _BreakPages, position: int
) -> tuple[list[ContinuingCell] | None, list[ReviewIssue]]:
    """Select the continuing cells with real, unambiguous endpoints.

    Skip a missing endpoint or an identical duplicate individually. If two
    different continuations claim the same cell, neither order can resolve
    the conflict. Return ``None`` to skip that table piece.
    """

    earlier = pages.earlier_items[piece.earlier_item]
    later = pages.later_items[piece.later_item]
    earlier_rows, later_rows = _rows(earlier), _rows(later)
    count = piece.repeated_header_rows or 0
    later_row = later_rows[count] if count < len(later_rows) else []
    cells = piece.continuing_cells or []
    applied: list[ContinuingCell] = []
    issues: list[ReviewIssue] = []
    named_earlier: dict[tuple[int, int], int] = {}
    named_later: dict[int, int] = {}
    name = f"pieces[{position}].continuing_cells"
    for index, cell in enumerate(cells):
        row, place, below = cell.earlier_row, cell.earlier_cell, cell.later_cell
        item = earlier.id
        problem = _earlier_cell_problem(cell=cell, item=item, rows=earlier_rows)
        if problem is None and below is not None and not 0 <= below < len(later_row):
            item, row, place = later.id, count, below
            problem = (
                f"names cell {place} of row {row} of {item} as its later cell, but "
                "that row, the first after the repeated header rows, does not have it"
            )
        conflict = False
        if problem is None:
            other = named_earlier.get((row, place))
            if other is None and below is not None and below in named_later:
                item, row, place = later.id, count, below
                other = named_later[below]
            if other is None:
                applied.append(cell)
                named_earlier[row, place] = index
                if below is not None:
                    named_later[below] = index
                continue
            conflict = cells[other] != cell
            problem = (
                f"names cell {place} of row {row} of {item}, which "
                f"continuing_cells[{other}] names"
            )
        action = (
            "the piece because the joins conflict"
            if conflict
            else "the continuing cell"
        )
        issues.append(
            pages.skip(
                f"{name}[{index}] {problem}, so assembly skips {action}",
                details={"cell": place, "field": name, "item": item, "row": row},
                item=item,
            )
        )
        if conflict:
            return None, issues
    return applied, issues


def _count(number: int, noun: str) -> str:
    """Write a count with its noun, adding ``s`` for any number but 1.

    Parameters
    ----------
    number
        The count.
    noun
        The noun for one.

    Returns
    -------
    str
        Such as ``1 row`` or ``3 rows``.
    """

    return f"{number} {noun}" + ("" if number == 1 else "s")


def _entries(item: Item, *, page_index: int, unit_id: str) -> list[UnitEntry] | None:
    """Copy a list item's entries into a unit's entries.

    Parameters
    ----------
    item
        The item.
    page_index
        Its page (0-based).
    unit_id
        The ID of the unit that holds it.

    Returns
    -------
    list[UnitEntry] | None
        The entries, numbered from 1 after the unit's ID, or ``None`` when the item
        has none.
    """

    if item.entries is None:
        return None
    return [
        UnitEntry(
            id=f"{unit_id}.{position}",
            level=entry.level,
            marker=entry.marker,
            sources=[
                Source(
                    cell=None,
                    entry=entry.id,
                    item=item.id,
                    page_index=page_index,
                    row=None,
                )
            ],
            text=_text(entry.text, language=item.language, styles=entry.styles),
        )
        for position, entry in enumerate(item.entries, start=1)
    ]


def _field(item: Item) -> UnitField | None:
    """Copy a field item's content into a unit's field.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    UnitField | None
        The field, or ``None`` when the item has none.
    """

    field = item.field
    if field is None:
        return None
    return UnitField(
        checked=field.checked,
        field_type=field.field_type,
        fillable_name=field.fillable_name,
        options=[
            _text(option, language=item.language, styles=styles)
            for option, styles in zip(field.options, field.option_styles, strict=True)
        ],
        prompt=_optional_text(
            field.prompt, language=item.language, styles=field.prompt_styles
        ),
        value=_optional_text(
            field.value, language=item.language, styles=field.value_styles
        ),
    )


def _field_texts(field: UnitField, change: Callable[[Text], Text]) -> UnitField:
    """Apply a change to a field's prompt, value and options.

    Parameters
    ----------
    field
        The field's content.
    change
        What to do to each text.

    Returns
    -------
    UnitField
        The field with each text changed, prompt first, then value, then options.
    """

    return field.model_copy(
        update={
            "options": [change(option) for option in field.options],
            "prompt": None if field.prompt is None else change(field.prompt),
            "value": None if field.value is None else change(field.value),
        }
    )


def _figure(item: Item) -> UnitFigure | None:
    """Copy a figure item's content into a unit's figure.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    UnitFigure | None
        The figure, or ``None`` when the item has none. Its description is in the
        figure's ``description_language`` and has no style, and the text inside it is
        in the item's ``language``.
    """

    figure = item.figure
    if figure is None:
        return None
    return UnitFigure(
        crop=figure.crop,
        description=_text(
            figure.description, language=figure.description_language, styles=()
        ),
        text=_optional_text(figure.text, language=item.language, styles=figure.styles),
    )


def _figure_tables(units: Sequence[Unit]) -> dict[str, str]:
    """Index pictures by unit ID with a table that explicitly lists each one."""

    return {
        figure: unit.id
        for unit in units
        if unit.table is not None
        for row in unit.table.rows
        for cell in row
        for figure in cell.figures
    }


def _figure_texts(figure: UnitFigure, change: Callable[[Text], Text]) -> UnitFigure:
    """Apply a change to a figure's description and the text inside it.

    Parameters
    ----------
    figure
        The figure's content.
    change
        What to do to each text.

    Returns
    -------
    UnitFigure
        The figure with each text changed, description first.
    """

    return figure.model_copy(
        update={
            "description": change(figure.description),
            "text": None if figure.text is None else change(figure.text),
        }
    )


def _header_problem(
    piece: ContinuingPiece, *, name: str, pages: _BreakPages
) -> ReviewIssue | None:
    """Check the rows a table piece needs before applying any of its repeats.

    Parameters
    ----------
    piece
        A piece whose items exist on both pages.
    name
        The piece's position in the verdict.
    pages
        The break's pages.

    Returns
    -------
    ReviewIssue | None
        Why the count cannot apply, or ``None`` when the piece fits both tables.
    """

    if piece.join not in ("append_rows", "merge_split_row"):
        return None

    later = pages.later_items[piece.later_item]
    count = piece.repeated_header_rows
    # An append without cell links can keep every row. A join that needs
    # the first body row also needs to know where the headers end.
    if count is None and (
        (piece.join == "append_rows" and not piece.continuing_cells)
        or (later.table is not None and later.table.header_rows == 0)
    ):
        count = 0
    for item in (later, pages.earlier_items[piece.earlier_item]):
        size = len(_rows(item))
        if count is None:
            problem = "the first row after the headers is unknown"
        elif count < 0:
            problem = "the count must be at least 0"
        elif not size:
            problem = f"{item.id} has no table rows"
        elif count > size:
            problem = f"{item.id} has only {_count(noun='row', number=size)}"
        elif item is later and piece.join == "merge_split_row" and count == size:
            problem = f"{item.id} has no row left to merge"
        else:
            continue
        return pages.skip(
            details={"field": f"{name}.repeated_header_rows", "item": item.id},
            item=item.id,
            message=f"{name}.repeated_header_rows is {count}, but {problem}, so "
            "assembly skips the piece",
        )
    return None


def _heading_text(unit: Unit | None) -> str:
    """Give a heading's text as printed, for a section path.

    Parameters
    ----------
    unit
        The heading unit, or ``None`` when a section path names no unit.

    Returns
    -------
    str
        The unit's text, its label when it has no text or only blank text, or an
        empty string when there is no unit.
    """

    if unit is None:
        return ""
    if unit.text is None or not unit.text.text.strip():
        return unit.label
    return unit.text.text


def _item_atoms(item: Item, *, page_index: int) -> list["Reference"]:
    """List an item's atoms.

    Parameters
    ----------
    item
        The item.
    page_index
        Its page (0-based).

    Returns
    -------
    list[Reference]
        One per list entry and table cell, or one for the whole item when it
        has neither.
    """

    # A retained item can have both entries and cells, as its unit does.
    atoms = [
        Reference(
            cell=None, entry=entry.id, item=item.id, page_index=page_index, row=None
        )
        for entry in item.entries or ()
    ]
    if item.table is not None:
        atoms.extend(
            Reference(
                cell=cell, entry=None, item=item.id, page_index=page_index, row=row
            )
            for row, cells in enumerate(item.table.rows)
            for cell in range(len(cells))
        )
    return atoms or [
        Reference(cell=None, entry=None, item=item.id, page_index=page_index, row=None)
    ]


def _item_holders(units: Sequence[Unit]) -> dict[str, list[Unit]]:
    """List each item's units in reading order, including split tables and lists."""

    holders: dict[str, list[Unit]] = {}
    for unit in units:
        for piece in unit.pieces:
            holders.setdefault(piece.item, []).append(unit)
    return holders


def _item_paths(
    *, containers: Sequence[DocumentContainer], pages: Sequence[PageFile]
) -> dict[str, _BoxPath]:
    """Follow each content item's local links before deciding which tables it joins.

    A break outside a chain can merge two nested boxes on one of its pages.
    A walk with only the page IDs would continue past that repeated box.
    """

    index = _Ancestry(containers)
    return {
        item.id: index.walk(_item_piece(item=item, page_index=page.page_index))
        for page in pages
        for item in page.items
        if item.container is not None and item.role != ItemRole.ARTIFACT
    }


def _item_piece(
    item: Item, *, entries: Collection[str | None] | None = None, page_index: int
) -> UnitPiece:
    """Keep the page link and the list entries contributed by this item."""

    return UnitPiece(
        bbox=item.bbox,
        bbox_valid=item.bbox_valid,
        container=item.container,
        entries=None
        if item.entries is None
        else [
            entry.id for entry in item.entries if entries is None or entry.id in entries
        ],
        item=item.id,
        page_index=page_index,
        status=item.container_status,
    )


def _item_targets(
    *, links: Sequence["BreakLinks"], pages: Sequence[PageFile]
) -> dict[str, list[str]]:
    """List explicit caption targets and placed pictures by source item."""

    targets: dict[str, list[str]] = {}
    for page in pages:
        for item in page.items:
            if item.caption_of:
                targets[item.id] = list(item.caption_of)
        # A repeated label may leave a placement without an assembled cell.
        for figure, (table, _, _) in _placed_cells(page).items():
            targets.setdefault(table, []).append(figure)
    for link in links:
        for caption in link.caption_links:
            targets.setdefault(caption.caption, []).extend(caption.items)
    return targets


def _item_unit(
    item: Item,
    *,
    containers: _Ancestry,
    page_index: int,
    placed: Mapping[str, tuple[str, int, int]],
) -> Unit:
    """Copy one item into a unit of its own.

    Parameters
    ----------
    item
        The item.
    containers
        The page boxes indexed by page and local ID.
    page_index
        The item's page (0-based).
    placed
        The figures page extraction placed in a table cell, from `_placed_cells`,
        which a table's cells list.

    Returns
    -------
    Unit
        The unit, with no section path and its caption not yet linked.
    """

    unit_id = f"u-{item.id}"
    piece = _item_piece(item=item, page_index=page_index)
    return Unit(
        caption_of=None,
        container=containers.parent([piece]),
        entries=_entries(item, page_index=page_index, unit_id=unit_id),
        field=_field(item),
        figure=_figure(item),
        id=unit_id,
        joined=False,
        kind=item.kind,
        label=item.label,
        latex=item.latex,
        pages=[page_index],
        pieces=[piece],
        role=item.role,
        section_path=[],
        section_path_text=[],
        table=_table(item.table, item=item, page_index=page_index, placed=placed),
        text=_optional_text(item.text, language=item.language, styles=item.styles),
    )


def _items_inside(
    *,
    containers: Sequence[DocumentContainer],
    paths: Mapping[str, _BoxPath],
) -> dict[str, list[str]]:
    """Let each local box name the proven members of its whole continuation."""

    members: dict[str, list[str]] = {box.id: [] for box in containers}
    for item, path in paths.items():
        for box_id in path.ids:
            members[box_id].append(item)
    return {
        piece.container: members[box.id] for box in containers for piece in box.pieces
    }


def _join(
    earlier: StyledText | None,
    later: StyledText | None,
    *,
    how: TextJoin | None,
    extents: list[_Extent] | None = None,
) -> StyledText | None:
    r"""Join two texts, removing the whitespace where they meet.

    The earlier text loses its trailing whitespace. For ``space``, ``no_space`` and
    ``dehyphenate`` the later text loses its leading whitespace. For ``newline`` it
    loses only its blank lines before its first line with content, so that line
    keeps its indentation. Nothing goes between the two when either is empty after
    that.

    Each run stays on its characters. A run on removed whitespace or a removed hyphen
    loses those characters, and the later text's runs move with it. An added space
    or line break takes the style of the characters on both sides when the two have
    the same style, and no style otherwise.

    Parameters
    ----------
    earlier
        The text that comes first, or ``None`` when it has none.
    later
        The text that comes next, or ``None`` when it has none.
    extents
        Source intervals to trim and extend along with the text.
    how
        ``space``, ``no_space`` or ``newline`` for what goes between them,
        ``dehyphenate`` to remove one hyphen from the end of ``earlier`` and put
        nothing between them, or ``None`` to keep both as they are, for a cell join
        whose one side has no text. A ``repeat`` cell is left out, so it never
        reaches a join.

    Returns
    -------
    StyledText | None
        The joined text; the other text alone when one side has none; ``None`` when
        neither has any.

    Examples
    --------
    >>> _join(
    ...     StyledText("for item in items:\n"),
    ...     StyledText("\n        total += item"),
    ...     how="newline",
    ... ).text
    'for item in items:\n        total += item'
    >>> bold = StyleRun(
    ...     bold=True,
    ...     color=None,
    ...     end=6,
    ...     italic=False,
    ...     start=0,
    ...     strikethrough=False,
    ...     underline=False,
    ... )
    >>> joined = _join(
    ...     StyledText("infor-\n", (bold,)),
    ...     StyledText("  mation", (bold.model_copy(update={"end": 8}),)),
    ...     how="dehyphenate",
    ... )
    >>> joined.text, [(run.start, run.end) for run in joined.runs]
    ('information', [(0, 11)])
    """

    if earlier is None or later is None:
        if extents is not None:
            extents.append(_Extent(0, 0, len(later.text) if later else 0))
        return later if earlier is None else earlier

    head, separator, tail = _join_parts(earlier=earlier, how=how, later=later)
    if extents is not None:
        start = len(head.text) + len(separator)
        extents[:] = [
            part._replace(end=min(part.end, len(head.text))) for part in extents
        ]
        extents.append(
            _Extent(
                start + len(tail.text) - len(later.text), start, start + len(tail.text)
            )
        )
    return StyledText.join([head, tail], separator=separator)


def _join_parts(
    *, earlier: StyledText, how: TextJoin | None, later: StyledText
) -> tuple[StyledText, str, StyledText]:
    """Apply the same boundary edits to the letters, styles and source intervals."""

    if how is None:
        return earlier, "", later
    head = earlier.strip(leading=False)
    tail = (
        _without_blank_lines(later) if how == "newline" else later.strip(trailing=False)
    )
    if how == "dehyphenate":
        if head.text.endswith(_HYPHENS):
            head = head.slice(end=-1)
        return head, "", tail
    return head, _SEPARATORS[how] if head.text and tail.text else "", tail


def _join_problem(
    piece: ContinuingPiece, *, end: Item, start: Item
) -> tuple[str, str] | None:
    """Check the sources a join would use before applying any part of it.

    Parameters
    ----------
    piece
        The continuation in the break verdict.
    end
        Its item on the earlier page.
    start
        Its item on the later page.

    Returns
    -------
    tuple[str, str] | None
        The affected item and the reason the join cannot apply, if any.
    """

    join = piece.join
    if end.kind not in _JOIN_END_KINDS[join]:
        return end.id, f"it cannot end in {end.id}, a {end.kind} item"
    if start.kind not in _JOIN_START_KINDS[join]:
        return start.id, f"it cannot start in {start.id}, a {start.kind} item"
    if join == "continue_text" and end.kind != start.kind:
        return start.id, f"it cannot join {end.kind} to {start.kind}"
    if join == "continue_entry" and ItemKind.LIST not in (end.kind, start.kind):
        return end.id, "neither end is a list entry"

    if join in ("continue_entry", "new_entry"):
        for item, entry, field, last in (
            (end, piece.earlier_entry, "earlier_entry", True),
            (start, piece.later_entry, "later_entry", False),
        ):
            # Only new_entry takes the boundary entries implicitly.
            if join == "new_entry" and entry is None and item.entries:
                continue
            problem = _entry_end_message(entry=entry, field=field, item=item, last=last)
            if problem is not None:
                return item.id, problem.message
    return None


def _joined_text(
    sources: Sequence[str],
    *,
    context: "ChainContext",
    separator: Separator | None,
    ranges: dict["Reference", _Extent] | None = None,
) -> Text | None:
    """Copy the texts a slot names and join each neighboring pair.

    A pair a piece of the verdicts joins uses the piece's text join, a cell join or
    a continuing cell's text join. Any other pair uses the slot's separator. A
    ``null`` cell join keeps the side that has text, and joins with the separator,
    or a space, when both have text.

    Parameters
    ----------
    sources
        The slot's references, in order.
    context
        The chain's context.
    ranges
        Optional output mapping for the retained cell text.
    separator
        The slot's separator.

    Returns
    -------
    Text | None
        The joined text with its runs and the languages of the parts that remain
        after boundary edits, or ``None`` when no source has text.
    """

    references = [context.reference(source) for source in sources]
    texts = [context.text(reference) for reference in references]
    joined = texts[0] if texts else None
    extents = [_Extent(0, 0, len(joined.text) if joined else 0)] if sources else []
    for earlier, later, text in zip(
        references, references[1:], texts[1:], strict=False
    ):
        how: TextJoin | None = separator
        if (join := context.joins.get((earlier, later))) is not None:
            how = join.how
            if how is None and joined and joined.text and text and text.text:
                how = separator or "space"
        joined = _join(earlier=joined, extents=extents, how=how, later=text)
    if ranges is not None:
        ranges.update(zip(references, extents, strict=True))
    if joined is None:
        return None
    return _text(
        joined.text,
        language=context.items[references[0].item][1].language,
        source_languages=[
            context.items[reference.item][1].language
            for reference, extent in zip(references, extents, strict=True)
            if joined.text[extent.start : extent.end].strip()
        ],
        styles=joined.runs,
    )


def _left_out(
    pages: _BreakPages,
    *,
    cell: int | None,
    item: str,
    reason: LeftOutReason,
    row: int | None,
) -> LeftOut:
    """Record a piece of the later page's content that the verdict leaves out.

    Parameters
    ----------
    pages
        The break's pages.
    cell
        For a cell, its position in its row, from 0; ``None`` otherwise.
    item
        The item's ID on the later page.
    reason
        Why it is left out.
    row
        For a row or a cell, the row's position in its table, from 0; ``None``
        otherwise.

    Returns
    -------
    LeftOut
        The record.
    """

    return LeftOut(
        cell=cell,
        decided=pages.decided,
        earlier_page_index=pages.earlier.page_index,
        item=item,
        page_index=pages.later.page_index,
        reason=reason,
        row=row,
    )


def _left_out_atoms(record: LeftOut, *, items: Mapping[str, Item]) -> list["Reference"]:
    """List the atoms a ``left_out`` record covers.

    Parameters
    ----------
    record
        The record.
    items
        Every page's items by ID.

    Returns
    -------
    list[Reference]
        The atoms of its item, of its row, or its one cell. A record that names an
        item no page has covers the whole item, which the atom check reports as
        extra.
    """

    item = items.get(record.item)
    if item is None:
        return [Reference(record.page_index, record.item, None, None, None)]
    atoms = _item_atoms(item, page_index=record.page_index)
    if record.row is None:
        return atoms
    return [
        atom
        for atom in atoms
        if atom.row == record.row and record.cell in (None, atom.cell)
    ]


def _linked_repeats(
    *,
    left_out: Sequence[LeftOut],
    links: Sequence["BreakLinks"],
    pages: Sequence[PageFile],
    units: Sequence[Unit],
) -> dict[str, str]:
    """Find whole-item repeats still needed by a caption or a table cell.

    Parameters
    ----------
    left_out
        Omissions from the chains that passed their checks.
    links
        Applied breaks, including captions on either side of a page.
    pages
        All page files in reading order.
    units
        Units built from accepted chain answers.

    Returns
    -------
    dict[str, str]
        Each needed item and a source that requires it.
    """

    repeats = {record.item for record in left_out if record.reason == "repeated_item"}
    if not repeats:
        return {}

    # A different chain can assign a previously unplaced picture.
    shown = _figure_tables(units)
    needed = {item: shown[f"u-{item}"] for item in repeats if f"u-{item}" in shown}
    targets = _item_targets(links=links, pages=pages)

    # A kept caption can in turn restore an illustrated table. A group
    # omitted in full has no incoming link and stays omitted.
    pending = [
        source for source in targets if source not in repeats or source in needed
    ]
    while pending:
        source = pending.pop()
        for target in targets.get(source, ()):
            if target in repeats and target not in needed:
                needed[target] = source
                pending.append(target)
    return needed


def _marker_problem(
    marker: ContinuationMarker, *, item: Item | None, pages: _BreakPages
) -> str | None:
    """Tell why a continuation marker cannot be placed, if it cannot.

    Parameters
    ----------
    marker
        The marker.
    item
        The later page's item it names, or ``None`` when that page has none.
    pages
        The break's pages.

    Returns
    -------
    str | None
        The reason, or ``None`` when the marker can be placed.
    """

    if item is None:
        return f"which is not an item on page {pages.later.page_index + 1}"
    if (marker.row is None) != (marker.cell is None):
        return "which gives a row without a cell or a cell without a row"
    if marker.row is None or marker.cell is None:
        return None
    rows = item.table.rows if item.table is not None else []
    if 0 <= marker.row < len(rows) and 0 <= marker.cell < len(rows[marker.row]):
        return None
    return f"which {item.id} does not have"


def _marker_unit(marker: MarkerRecord, *, holders: Sequence[Unit]) -> str | None:
    """Locate a marker on a split item only when its cell identifies the unit."""

    if len(holders) == 1:
        return holders[0].id
    if marker.row is None or marker.cell is None:
        return None
    source = Reference(
        cell=marker.cell,
        entry=None,
        item=marker.item,
        page_index=marker.page_index,
        row=marker.row,
    )
    return next((unit.id for unit in holders if source in _unit_atoms(unit)), None)


def _markers(
    piece: ContinuingPiece, *, pages: _BreakPages, position: int
) -> tuple[list[MarkerRecord], list[ReviewIssue]]:
    """Record a piece's continuation markers that name content on the later page.

    Parameters
    ----------
    piece
        The piece.
    pages
        The break's pages.
    position
        Its position in ``pieces``, from 0.

    Returns
    -------
    tuple[list[MarkerRecord], list[ReviewIssue]]
        The markers, each with its unit not yet set, and an issue for each marker
        assembly skips.
    """

    records, issues = [], []
    for number, marker in enumerate(piece.markers):
        item = pages.later_items.get(marker.item)
        problem = _marker_problem(marker, item=item, pages=pages)
        if problem is None:
            records.append(
                MarkerRecord(
                    cell=marker.cell,
                    earlier_page_index=pages.earlier.page_index,
                    item=marker.item,
                    page_index=pages.later.page_index,
                    row=marker.row,
                    text=marker.text,
                    unit=None,
                )
            )
            continue
        place = marker.item
        if marker.row is not None or marker.cell is not None:
            place += f" row {marker.row} cell {marker.cell}"
        issues.append(
            pages.skip(
                f"pieces[{position}].markers[{number}] is on {place}, {problem}, so "
                "assembly skips it",
                details={
                    "cell": marker.cell,
                    "field": f"pieces[{position}].markers[{number}]",
                    "item": marker.item,
                    "row": marker.row,
                },
                item=None if item is None else marker.item,
            )
        )
    return records, issues


def _offered_figures(items: Collection[str], *, page: PageFile) -> list[str]:
    """Find the figures that directly follow a chain's tables on one page.

    Parameters
    ----------
    items
        The chain's items.
    page
        One of the chain's pages.

    Returns
    -------
    list[str]
        In reading order, the figure items, other than page furniture and the
        chain's own items, that follow one of the chain's table items, up to the
        first item that is not such a figure. A figure page extraction placed in a
        table cell counts as such a figure but is not offered, since code lists it
        in its cell.
    """

    placed = _placed_cells(page)
    offered = []
    following = False
    for item in page.items:
        if item.id in items and item.kind == ItemKind.TABLE:
            following = True
        elif (
            following
            and item.id not in items
            and item.kind == ItemKind.FIGURE
            and item.role != ItemRole.ARTIFACT
        ):
            if item.id not in placed:
                offered.append(item.id)
        else:
            following = False
    return offered


def _optional_text(
    text: str | None, *, language: str | None, styles: Sequence[StyleRun]
) -> Text | None:
    """Wrap a string of the document's words that may be absent.

    Parameters
    ----------
    text
        The words as printed, or ``None``.
    language
        The BCP-47 tag of their language, or ``None``.
    styles
        The runs of ``text``.

    Returns
    -------
    Text | None
        The text, or ``None`` when ``text`` is ``None``.
    """

    return None if text is None else _text(text, language=language, styles=styles)


def _outline_ancestors(unit_id: str, *, parents: Mapping[str, str | None]) -> list[str]:
    """List the outline nodes a node sits under, outermost first.

    Walking up the parents stops at the top level, at a parent that is not a node,
    or at a node seen before, so an outline whose parents loop still gives a path.

    Parameters
    ----------
    unit_id
        The node's unit ID.
    parents
        Each node's parent, by the node's unit ID.

    Returns
    -------
    list[str]
        The unit IDs of the node's ancestors, outermost first, without the node.

    Examples
    --------
    >>> _outline_ancestors("c", parents={"a": None, "b": "a", "c": "b"})
    ['a', 'b']
    >>> _outline_ancestors("a", parents={"a": "b", "b": "a"})
    ['b']
    """

    ancestors: list[str] = []
    seen = {unit_id}
    parent = parents[unit_id]
    while parent is not None and parent in parents and parent not in seen:
        ancestors.append(parent)
        seen.add(parent)
        parent = parents[parent]
    return ancestors[::-1]


def _piece_problem(
    piece: ContinuingPiece, *, pages: _BreakPages, position: int
) -> ReviewIssue | None:
    """Find why assembly cannot apply a continuing piece, if it cannot.

    Each end must exist on its page and fit the join. The two items must have
    the same role and neither can be page furniture. A table piece also needs
    the rows it names on both pages.

    Parameters
    ----------
    piece
        The piece.
    pages
        The break's pages.
    position
        Its position in ``pieces``, from 0.

    Returns
    -------
    ReviewIssue | None
        The issue for its first problem, or ``None`` when it applies.
    """

    name = f"pieces[{position}]"
    for item_id, entry_id, page, items, side, verb in (
        (
            piece.earlier_item,
            piece.earlier_entry,
            pages.earlier,
            pages.earlier_items,
            "earlier",
            "ends",
        ),
        (
            piece.later_item,
            piece.later_entry,
            pages.later,
            pages.later_items,
            "later",
            "starts",
        ),
    ):
        item = items.get(item_id)
        if item is None:
            return pages.skip(
                f"{name} {verb} in {item_id}, which is not an item on page "
                f"{page.page_index + 1}, so assembly skips the piece",
                details={"field": f"{name}.{side}_item", "item": item_id},
            )
        if entry_id is not None and all(
            entry.id != entry_id for entry in item.entries or []
        ):
            return pages.skip(
                f"{name} {verb} in {entry_id}, which is not an entry of {item_id}, so "
                "assembly skips the piece",
                details={
                    "entry": entry_id,
                    "field": f"{name}.{side}_entry",
                    "item": item_id,
                },
                item=item_id,
            )
        if item.role == ItemRole.ARTIFACT:
            return pages.skip(
                f"{name} {verb} in {item_id}, which is page furniture, so assembly "
                "skips the piece",
                details={"field": f"{name}.{side}_item", "item": item_id},
                item=item_id,
            )

    # A unit takes one role, so joining two roles would give part of it the wrong
    # one, such as a heading that becomes the first entry of a list.
    end = pages.earlier_items[piece.earlier_item]
    start = pages.later_items[piece.later_item]
    if end.role != start.role:
        return pages.skip(
            f"{name} ends in {end.id}, a {end.role} item, and starts in {start.id}, a "
            f"{start.role} item, but a piece joins items of one role, so assembly "
            "skips the piece",
            details={"field": name, "item": end.id},
            item=end.id,
        )
    problem = _join_problem(piece, end=end, start=start)
    if problem is not None:
        item_id, reason = problem
        return pages.skip(
            f"assembly skips {name} because it uses {piece.join} but {reason}",
            details={"field": name, "item": item_id},
            item=item_id,
        )
    return _header_problem(name=name, pages=pages, piece=piece)


def _piece_shift(
    piece: ContinuingPiece, *, end: Item, end_shift: int, start: Item
) -> int:
    """Carry list depth into the next list or text fragment.

    Parameters
    ----------
    piece
        A piece that applies.
    end
        The item it ends in.
    end_shift
        That list's shift or the depth inherited by a text fragment.
    start
        The item it starts in.

    Returns
    -------
    int
        The shift that places the first entry at the continued depth,
        including any explicit level change. A text fragment starts at
        level zero on its page, so its shift is the depth to carry forward.
    """

    if piece.join == "continue_text":
        return end_shift

    depth = end_shift + (end.entries[-1].level if end.entries else 0)
    first = start.entries[0].level if start.entries else 0
    if piece.join == "continue_entry":
        return depth - first
    if piece.join == "new_entry" and piece.level_change is not None and start.entries:
        return depth + piece.level_change - first
    return 0


def _placed_cells(page: PageFile) -> dict[str, tuple[str, int, int]]:
    """Find the figures page extraction placed in a table cell of one page.

    Parameters
    ----------
    page
        The page file.

    Returns
    -------
    dict[str, tuple[str, int, int]]
        In reading order, each figure with a consistent link to a listed cell,
        with the table's ID, row and cell.
    """

    items = {item.id: item for item in page.items}
    placed = {}
    for item in page.items:
        cell = None if item.figure is None else item.figure.cell
        if cell is not None and _figure_cell_problem(item, items=items) is None:
            placed[item.id] = (cell.table, cell.row, cell.cell)
    return placed


def _placed_in(sources: Sequence[str], *, context: "ChainContext") -> list[str]:
    """List the figures placed in the page cells a slot of a chain's answer holds.

    Parameters
    ----------
    sources
        The slot's references.
    context
        The chain's context.

    Returns
    -------
    list[str]
        The IDs of the figures page extraction placed in those cells, in reading
        order.
    """

    held = {
        (atom.item, atom.row, atom.cell)
        for source in sources
        for atom in context.atoms(context.reference(source))
    }
    return [figure for figure, place in context.figure_cells.items() if place in held]


def _repeats(
    piece: ContinuingPiece,
    *,
    late: set[tuple[str, str]],
    pages: _BreakPages,
    position: int,
    starts: Collection[str],
) -> tuple[list[tuple[str, str]], list[ReviewIssue]]:
    """Keep only repeated content that precedes this piece's start.

    Parameters
    ----------
    piece
        The piece.
    late
        Each start paired with a claimed repeat that follows it.
    pages
        The break's pages.
    position
        Its position in ``pieces``, from 0.
    starts
        Every start named in the verdict, including those of skipped pieces.

    Returns
    -------
    tuple[list[tuple[str, str]], list[ReviewIssue]]
        Each repeated item with the item where the piece starts, and an issue for
        each repeated item assembly skips. A repeated item that is also where a
        piece starts is kept as content.
    """

    kept, issues = [], []
    name = f"pieces[{position}]"
    for repeated in piece.repeated_items:
        item = pages.later_items.get(repeated)
        if item is None:
            problem = f"not an item on page {pages.later.page_index + 1}, so"
        elif item.role == ItemRole.ARTIFACT:
            problem = "page furniture, so"
        elif repeated in starts:
            problem = "also where a piece starts, so assembly keeps it and"
        elif (piece.later_item, repeated) in late:
            problem = f"after the continuation starts at {piece.later_item}, so"
        else:
            kept.append((repeated, piece.later_item))
            continue
        issues.append(
            pages.skip(
                f"{name} names {repeated} in repeated_items, which is {problem} "
                "assembly skips the repeat",
                details={"field": f"{name}.repeated_items", "item": repeated},
                item=None if item is None else repeated,
            )
        )
    return kept, issues


def _reading_piece(
    piece: ReadingPiece,
    *,
    destinations: Mapping["Reference", tuple[int, int, UnitCell]],
    item: str,
    page: int,
    ranges: Mapping["Reference", _Extent],
) -> UnitReadingPiece | None:
    """Project a source slice through the join without searching for its words."""

    source = Reference(page, item, None, piece.row, piece.cell)
    found = destinations.get(source)
    if found is None or found[2].text is None:
        return None
    row, cell, _ = found
    text = found[2].text
    extent = ranges.get(source, _Extent(0, 0, len(text.text)))
    start = max(extent.start, piece.start + extent.shift)
    end = min(extent.end, piece.end + extent.shift)
    if start >= end:
        return None
    # A join may trim a piece at either boundary. Check the surviving slice
    # against its original occurrence, even if another cell has the same text.
    offset = piece.start + extent.shift
    expected = piece.text[start - offset : end - offset]
    if not expected.strip() or text.text[start:end] != expected:
        return None
    fragment = StyledText(runs=tuple(text.styles), text=text.text).slice(
        end=end, start=start
    )
    return UnitReadingPiece(
        cell=cell,
        end=end,
        row=row,
        separator=piece.separator,
        source=_source(source),
        start=start,
        styles=list(fragment.runs),
        text=fragment.text,
    )


def _readings(
    *,
    items: Mapping[str, tuple[int, Item]],
    ranges: Mapping["Reference", _Extent],
    rows: list[list[UnitCell]],
) -> list[UnitReading]:
    """Keep a reading only in the table containing every contributing range."""

    destinations = {
        _source_atom(source): (r, c, cell)
        for r, row in enumerate(rows)
        for c, cell in enumerate(row)
        for source in cell.sources
    }
    result: list[UnitReading] = []
    for item in dict.fromkeys(ref.item for ref in destinations):
        page, original = items[item]
        if original.table is None:
            continue
        for reading in original.table.readings:
            pieces = [
                _reading_piece(
                    piece,
                    destinations=destinations,
                    item=item,
                    page=page,
                    ranges=ranges,
                )
                for piece in reading.pieces
            ]
            if all(p is not None for p in pieces):
                result.append(
                    UnitReading(
                        ordinal=len(result),
                        pages=[page],
                        pieces=[p for p in pieces if p is not None],
                    )
                )
    return result


def _row_drops(
    piece: ContinuingPiece, *, pages: _BreakPages, position: int
) -> tuple[list[LeftOut], list[ReviewIssue]]:
    """Leave out a table piece's repeated header rows and the cells it calls repeats.

    Parameters
    ----------
    piece
        A piece that applies.
    pages
        The break's pages.
    position
        Its position in ``pieces``, from 0.

    Returns
    -------
    tuple[list[LeftOut], list[ReviewIssue]]
        For ``append_rows`` and ``merge_split_row``, the later table's repeated
        header rows, each later cell of a continuing cell that applies whose text
        join is ``repeat``, and for ``merge_split_row`` each other cell of the
        merged row whose cell join is ``repeat``. Issues cover a cell join count
        that differs from the merged row's cell count and
        a non-null join for a cell that a continuing cell names.
    """

    if piece.join not in ("append_rows", "merge_split_row"):
        return [], []
    name = f"pieces[{position}]"
    item = pages.later_items[piece.later_item]
    count = piece.repeated_header_rows or 0
    drops = [
        _left_out(pages, cell=None, item=item.id, reason="repeated_header_row", row=row)
        for row in range(count)
    ]
    issues: list[ReviewIssue] = []
    later_cells = {
        cell.later_cell: cell
        for cell in piece.continuing_cells or []
        if cell.later_cell is not None
    }
    drops += [
        _left_out(pages, cell=cell, item=item.id, reason="repeat_cell", row=count)
        for cell, continuing in later_cells.items()
        if continuing.text_join == "repeat"
    ]
    if piece.join == "merge_split_row":
        merged = _rows(item)[count]
        joins = piece.cell_joins or []
        if len(joins) != len(merged):
            issues.append(
                pages.skip(
                    f"{name} gives {_count(len(joins), 'cell join')}, but the merged "
                    f"row, row {count} of {item.id}, has "
                    f"{_count(len(merged), 'cell')}, so assembly applies the joins of "
                    "the cells that exist",
                    details={
                        "field": f"{name}.cell_joins",
                        "item": item.id,
                        "row": count,
                    },
                    item=item.id,
                )
            )
        issues += [
            pages.skip(
                f"{name} gives cell {cell} of row {count} of {item.id} the cell join "
                f"{join}, but a continuing cell names that cell, so assembly joins it "
                "by the continuing cell's text join",
                details={
                    "cell": cell,
                    "field": f"{name}.cell_joins",
                    "item": item.id,
                    "row": count,
                },
                item=item.id,
            )
            for cell, join in enumerate(joins[: len(merged)])
            if join is not None and cell in later_cells
        ]
        drops += [
            _left_out(pages, cell=cell, item=item.id, reason="repeat_cell", row=count)
            for cell, join in enumerate(joins[: len(merged)])
            if join == "repeat" and cell not in later_cells
        ]
    return drops, issues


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


def _shift_problem(
    piece: ContinuingPiece,
    *,
    pages: _BreakPages,
    position: int,
    shift: int,
    start: Item,
) -> ReviewIssue | None:
    """Find why assembly cannot move a list item's levels as a piece says, if it cannot.

    Parameters
    ----------
    piece
        A piece that applies.
    pages
        The break's pages.
    position
        Its position in the verdict's ``pieces``, from 0.
    shift
        How far the piece would move the levels of the item it starts in.
    start
        The item it starts in.

    Returns
    -------
    ReviewIssue | None
        The issue when ``new_entry`` has a ``level_change`` above 1, since an entry
        sits at most one level below the entry before it, or when the shift would
        put an entry below level 0, and otherwise ``None``.
    """

    name = f"pieces[{position}]"
    details: dict[str, object] = {"field": f"{name}.level_change", "item": start.id}
    change = piece.level_change
    if piece.join == "new_entry" and change is not None and change > 1:
        return pages.skip(
            f"{name} has level_change {change}, but an entry sits at most one level "
            f"below the entry before it, so assembly keeps the levels of {start.id} "
            "as its page gives them",
            details=details,
            item=start.id,
        )
    lowest = min((entry.level for entry in start.entries or []), default=0)
    if lowest + shift < 0:
        return pages.skip(
            f"{name} would put entries of {start.id} at level {lowest + shift}, "
            f"below level 0, so assembly keeps the levels of {start.id} as its page "
            "gives them",
            details={"field": name, "item": start.id},
            item=start.id,
        )
    return None


def _source(reference: "Reference") -> Source:
    """Record the page content a list entry's or table cell's text was copied from.

    Parameters
    ----------
    reference
        A reference to a text or code item, a list entry or a table cell.

    Returns
    -------
    Source
        The source.
    """

    return Source(
        cell=reference.cell,
        entry=reference.entry,
        item=reference.item,
        page_index=reference.page_index,
        row=reference.row,
    )


def _source_atom(source: Source) -> "Reference":
    """Name the atom a unit's source covers.

    Parameters
    ----------
    source
        A list entry's or table cell's source.

    Returns
    -------
    Reference
        The entry, the cell, or the whole item when the source names neither.
    """

    return Reference(
        source.page_index, source.item, source.entry, source.row, source.cell
    )


def _table(
    table: Table | None,
    *,
    item: Item,
    page_index: int,
    placed: Mapping[str, tuple[str, int, int]],
) -> UnitTable | None:
    """Copy a table item's rows and cells into a unit's table, spans as extracted.

    Parameters
    ----------
    table
        The item's table, or ``None``.
    item
        The item.
    page_index
        Its page (0-based).
    placed
        The figures page extraction placed in a table cell, each with its table's
        ID, row and cell, in reading order.

    Returns
    -------
    UnitTable | None
        The table, each cell listing the figures placed in it and keeping its text's
        runs and its fill, or ``None`` when the item has none.
    """

    if table is None:
        return None
    shown: dict[tuple[int, int], list[str]] = {}
    for figure, (table_id, row, cell) in placed.items():
        if table_id == item.id:
            shown.setdefault((row, cell), []).append(f"u-{figure}")
    rows = [
        [
            UnitCell(
                col_span=cell.col_span,
                figures=shown.get((row, position), []),
                fill=cell.fill,
                row_span=cell.row_span,
                sources=[
                    Source(
                        cell=position,
                        entry=None,
                        item=item.id,
                        page_index=page_index,
                        row=row,
                    )
                ],
                text=_optional_text(
                    cell.text, language=item.language, styles=cell.styles
                ),
            )
            for position, cell in enumerate(cells)
        ]
        for row, cells in enumerate(table.rows)
    ]
    return UnitTable(
        header_rows=table.header_rows,
        readings=_readings(items={item.id: (page_index, item)}, ranges={}, rows=rows),
        rows=rows,
    )


def _table_piece(
    piece: ContinuingPiece, *, pages: _BreakPages, position: int
) -> tuple[ContinuingPiece | None, list[ReviewIssue]]:
    """Apply the same cell joins to omissions, prompts, checks and picture links.

    A repeat needs comparable text on the later page. With an explicit
    header count the model can reaffirm a mismatch. Without a count the
    break check can miss the comparison, so require a matching earlier
    cell before omitting anything from the first row.
    """

    cells, issues = _continuing_cells(pages=pages, piece=piece, position=position)
    if cells is None:
        return None, issues

    item = pages.later_items[piece.later_item]
    earlier = _rows(pages.earlier_items[piece.earlier_item])
    rows = _rows(item)
    row = piece.repeated_header_rows or 0
    later = rows[row] if row < len(rows) else []

    def _checked(
        join: TextJoin | None,
        *,
        cell: int | None,
        field: str,
        source: ContinuingCell | None = None,
    ) -> TextJoin | None:
        """Ignore a repeat that lacks the required text evidence."""

        if join != "repeat" or cell is None or not 0 <= cell < len(later):
            return join
        form = comparison_form(later[cell].text or "")
        if not form:
            problem = "it has no text to compare"
        elif piece.repeated_header_rows is not None:
            return join
        else:
            candidates = (
                [earlier[source.earlier_row][source.earlier_cell]]
                if source is not None
                else earlier[-1]
            )
            if any(
                _repeat_matches(form=form, printed=printed)
                for candidate in candidates
                if (printed := comparison_form(candidate.text or ""))
            ):
                return join
            problem = "the header count is missing and no earlier text matches"
        name = f"pieces[{position}].{field}"
        issues.append(
            pages.skip(
                f"{name} repeats cell {cell} of row {row} of {item.id}, but "
                f"{problem}, so assembly keeps the cell",
                details={"cell": cell, "field": name, "item": item.id, "row": row},
                item=item.id,
            )
        )
        return None

    applied = piece.model_copy()
    if piece.continuing_cells is not None:
        applied.continuing_cells = [
            cell.model_copy(
                update={
                    "text_join": _checked(
                        cell.text_join,
                        cell=cell.later_cell,
                        field="continuing_cells",
                        source=cell,
                    )
                }
            )
            for cell in cells
        ]
    if piece.join == "merge_split_row" and piece.cell_joins is not None:
        applied.cell_joins = [
            _checked(join, cell=index, field=f"cell_joins[{index}]")
            for index, join in enumerate(piece.cell_joins)
        ]
    return applied, issues


def _table_texts(table: UnitTable, change: Callable[[Text], Text]) -> UnitTable:
    """Apply a change to the text of each cell of a table, row by row.

    Parameters
    ----------
    table
        The table.
    change
        What to do to each text.

    Returns
    -------
    UnitTable
        The table with each cell's text changed.
    """

    rows = [
        [
            cell
            if cell.text is None
            else cell.model_copy(update={"text": change(cell.text)})
            for cell in row
        ]
        for row in table.rows
    ]
    return table.model_copy(update={"rows": rows})


def _text(
    text: str,
    *,
    language: str | None,
    source_languages: list[str | None] | None = None,
    styles: Sequence[StyleRun],
) -> Text:
    """Wrap a string of the document's words, with no plain version or translation.

    Parameters
    ----------
    text
        The words as printed.
    language
        The BCP-47 tag of their language, or ``None``.
    source_languages
        The tags of a join's nonblank parts. A single source uses ``language``.
    styles
        The runs of ``text``.

    Returns
    -------
    Text
        The text.
    """

    if source_languages is None:
        source_languages = [language] if text.strip() else []
    return Text(
        language=language,
        plain=None,
        plain_styles=[],
        source_languages=source_languages,
        styles=list(styles),
        text=text,
        translation=None,
        translation_plain=None,
        translation_plain_styles=[],
        translation_styles=[],
    )


def _text_join_skips(
    piece: ContinuingPiece, *, pages: _BreakPages, position: int
) -> list[ReviewIssue]:
    """List a continuing piece's ``repeat`` text join, which assembly skips.

    A ``repeat`` text join would keep only the earlier text. The piece still links
    its two ends, and the slot's separator joins their texts.

    Parameters
    ----------
    piece
        A piece that applies.
    pages
        The break's pages.
    position
        Its position in ``pieces``, from 0.

    Returns
    -------
    list[ReviewIssue]
        One issue for a ``continue_text`` or ``continue_entry`` piece whose text join
        is ``repeat``, and none otherwise.
    """

    if piece.join not in ("continue_text", "continue_entry"):
        return []
    if piece.text_join != "repeat":
        return []
    name = f"pieces[{position}]"
    return [
        pages.skip(
            f"{name} joins {piece.later_item} to {piece.earlier_item} with the text "
            "join repeat, which would keep only the earlier text, so assembly skips "
            "the text join and keeps both texts, joined by the slot's separator",
            details={"field": f"{name}.text_join", "item": piece.later_item},
            item=piece.later_item,
        )
    ]


def _unit_atoms(unit: Unit) -> list["Reference"]:
    """List the atoms a unit holds.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    list[Reference]
        The atoms its list entries and table cells were copied from, and for each
        piece that no entry or cell names, the entries the piece lists, or else the
        piece's item whole.
    """

    sources = [source for entry in unit.entries or [] for source in entry.sources]
    if unit.table is not None:
        sources += [
            source
            for cells in unit.table.rows
            for cell in cells
            for source in cell.sources
        ]
    atoms = [_source_atom(source) for source in sources]
    named = {(source.page_index, source.item) for source in sources}
    for piece in unit.pieces:
        if (piece.page_index, piece.item) in named:
            continue
        # A list item's piece in a text unit names the entries the unit holds.
        atoms += [
            Reference(piece.page_index, piece.item, entry, None, None)
            for entry in piece.entries or []
        ] or [Reference(piece.page_index, piece.item, None, None, None)]
    return atoms


def _unit_pieces(
    references: Sequence["Reference"], *, context: "ChainContext"
) -> list[UnitPiece]:
    """List the page items a unit built from an answer holds, in reading order.

    Parameters
    ----------
    references
        Every reference the unit holds, outside the figures its cells show.
    context
        The chain's context.

    Returns
    -------
    list[UnitPiece]
        One piece per item, each list item's piece with the entries the unit holds.
    """

    named = {reference.entry for reference in references}
    pieces = []
    for item_id in sorted(
        {reference.item for reference in references}, key=context.places.__getitem__
    ):
        page_index, item = context.items[item_id]
        pieces.append(_item_piece(entries=named, item=item, page_index=page_index))
    return pieces


def _unit_references(unit: ChainUnit) -> list[str]:
    """List every reference a unit of a chain's answer holds, in its order.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    list[str]
        The references of its text, entries, table rows and cells, and its item,
        leaving out the figures its cells show.
    """

    references = [] if unit.text is None else list(unit.text.sources)
    for slot in unit.entries or []:
        references += slot.sources
    for row in [] if unit.table is None else unit.table.rows:
        if row.source is not None:
            references.append(row.source)
        for cell in row.cells or []:
            references += cell.sources
    if unit.item is not None:
        references.append(unit.item)
    return references


def _without_blank_lines(text: StyledText) -> StyledText:
    r"""Remove the blank lines before a text's first line with content.

    Lines are split as `str.splitlines` splits them. The first line with a character
    that is not whitespace keeps all of its own characters, its indentation included.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    StyledText
        The text from its first line with content, its runs moved with it, or an
        empty text when it has no such line.

    Examples
    --------
    >>> _without_blank_lines(StyledText("\n  \n    return total\n")).text
    '    return total\n'
    """

    start = 0
    for line in text.text.splitlines(keepends=True):
        if line.strip():
            return text.slice(start=start)
        start += len(line)
    return text.slice(start=len(text.text))


class Reference(NamedTuple):
    """A reference to page content: an item, a list entry, a table row or a cell.

    An atom, the smallest piece of page content assembly accounts for, is a
    reference to a list entry, a table cell, or an item that has neither.

    Attributes
    ----------
    page_index
        The page (0-based).
    item
        The item's ID.
    entry
        For a list entry, its ID; ``None`` otherwise.
    row
        For a table row or cell, the row's position in the table, from 0; ``None``
        otherwise.
    cell
        For a table cell, its position in its row, from 0; ``None`` otherwise.
    """

    page_index: int
    item: str
    entry: str | None
    row: int | None
    cell: int | None

    def __str__(self) -> str:
        """Write the reference as an answer gives it, such as ``p0003-007/r2/c1``."""

        if self.entry is not None:
            return self.entry
        if self.row is None:
            return self.item
        if self.cell is None:
            return f"{self.item}/r{self.row}"
        return f"{self.item}/r{self.row}/c{self.cell}"


@dataclass(frozen=True)
class BreakLinks:
    """The values of a break's effective verdict that assembly applies.

    Attributes
    ----------
    boxes
        Each box in two forms, as its table item's ID and its container's ID.
    caption_links
        The caption links that apply, each naming a caption on one page and the
        tables and figures it names on the other.
    containers
        Each pair of page containers, by ID, that continue across the break.
    decided
        Whether the verdict is a decision, rather than the break's kept verdict.
    drops
        The later page's content the verdict leaves out as repeats: the repeated
        items of the pieces that apply, the later tables' repeated header rows, each
        cell of a merged row whose cell join is ``repeat``, and each later cell of a
        continuing cell whose text join is ``repeat``.
    earlier_page_index
        The page before the break (0-based).
    issues
        A ``verdict_not_applied`` review issue for each value assembly skips.
    markers
        The continuation markers, with the unit that holds each not yet set.
    pieces
        Each applied piece with its original position in the verdict.
    repeats
        Each repeated item of a piece that applies, with the item where that piece
        starts on the later page.
    verdict
        The effective verdict.
    """

    boxes: list[tuple[str, str]]
    caption_links: list[CaptionLink]
    containers: list[tuple[str, str]]
    decided: bool
    drops: list[LeftOut]
    earlier_page_index: int
    issues: list[ReviewIssue]
    markers: list[MarkerRecord]
    pieces: list[tuple[int, ContinuingPiece]]
    repeats: list[tuple[str, str]]
    verdict: BreakVerdict


@dataclass(frozen=True)
class Chain:
    """Items the effective verdicts link across pages, in reading order.

    Attributes
    ----------
    _paths
        The local boxes reached from each enclosed item, for the join request.
    items
        The items' IDs, in reading order.
    pages
        The pages they are on (0-based), in order.
    source_groups
        Each item's group of sources connected by continuations or boxes.
        Sharing an omission puts two groups in one request but leaves their
        content separate.
    """

    _paths: dict[str, _BoxPath]
    items: list[str]
    pages: list[int]
    source_groups: dict[str, str]

    @property
    def unit_id(self) -> str:
        """The ID of the unit the chain joins into: ``u-`` and its first item's ID."""

        return f"u-{self.items[0]}"


@dataclass(frozen=True)
class ChainContext:
    """What a chain's request shows and its answer is checked against and built from.

    Attributes
    ----------
    chain
        The chain.
    left_out
        The chain's content that the verdicts leave out as repeats.
    links
        The values that apply of each break from the chain's first page to its last.
    markers
        The continuation markers on the chain's items, each with its unit not yet
        set.
    offered
        The IDs of the figures offered to the chain, in reading order.
    pages
        The page files of the chain's pages, in page order.
    shifts
        List shifts and depths carried through text fragments by item ID,
        from `level_shifts`.
    """

    chain: Chain
    left_out: list[LeftOut]
    links: list[BreakLinks]
    markers: list[MarkerRecord]
    offered: list[str]
    pages: list[PageFile]
    shifts: dict[str, int]

    @cached_property
    def _resolved_joins(
        self,
    ) -> tuple[dict[tuple[Reference, Reference], _Join], dict[Reference, Reference]]:
        """Resolve verdict joins and the kept source of each paired repeat.

        Visit breaks in page order. A named continuation or an aligned split
        can repeat a cell at one break and join more text at the next. Map
        each repeat directly to the source that still holds the text.
        """

        joins: dict[tuple[Reference, Reference], _Join] = {}
        repeats: dict[Reference, Reference] = {}
        for _, _, piece in self.pieces:
            how = self.text_join(piece)
            if how is not None:
                earlier, later = self.ends(piece)
                joins[self.reference(earlier), self.reference(later)] = _Join(
                    how=how, required_in_cell=False
                )
            elif piece.join in ("append_rows", "merge_split_row"):
                pairs = self._cell_joins(piece=piece, repeats=repeats)
                joins.update(pairs)
                for (before, after), join in pairs.items():
                    if join.how == "repeat" and before not in self.left_out_atoms:
                        repeats.setdefault(after, before)
        return joins, repeats

    @cached_property
    def entries(self) -> dict[str, str]:
        """Each list entry of the chain's items by ID, with its item's ID."""

        return {
            entry.id: item.id
            for _, item in self.items.values()
            if item.id in self.chain.items
            for entry in item.entries or []
        }

    @cached_property
    def figure_cells(self) -> dict[str, tuple[str, int, int]]:
        """Follow a picture's repeated labels to the cell that keeps the text.

        A split row can repeat a label before or after a named continuation.
        Follow both kinds of established pair without adding the omitted text
        to the receiving cell's sources.
        """

        cells = self.placed.copy()
        for figure, (item, row, cell) in self.placed.items():
            if item not in self.items:
                continue
            source = Reference(
                cell=cell,
                entry=None,
                item=item,
                page_index=self.items[item][0],
                row=row,
            )
            target = self.stands_on(source)
            if (
                target is not None
                and target.row is not None
                and target.cell is not None
            ):
                cells[figure] = (target.item, target.row, target.cell)
        return cells

    @cached_property
    def figure_order(self) -> dict[str, tuple[int, int]]:
        """Order figure items and pictures placed from mixed items on each page."""

        return {
            item.id: (page.page_index, i)
            for page in self.pages
            for i, item in enumerate(page.items)
            if item.kind == ItemKind.FIGURE or item.id in self.placed
        }

    @cached_property
    def items(self) -> dict[str, tuple[int, Item]]:
        """The chain's items and offered figures by ID, each with its page index."""

        wanted = {*self.chain.items, *self.offered}
        return {
            item.id: (page.page_index, item)
            for page in self.pages
            for item in page.items
            if item.id in wanted
        }

    @property
    def joins(self) -> dict[tuple[Reference, Reference], _Join]:
        """Verdict joins by resolved source pair, earlier first.

        A named or unambiguously aligned pair with an explicit text operation
        must be adjacent in one cell. Where alignment is uncertain, the answer
        chooses the neighbors and the later cell supplies the operation.
        """

        joins, _ = self._resolved_joins
        return joins

    @cached_property
    def left_out_atoms(self) -> Counter[Reference]:
        """How many times the verdicts leave out each atom of the chain.

        A repeated row and a separate repeat of one of its cells overlap.
        """

        items = {item_id: item for item_id, (_, item) in self.items.items()}
        return Counter(
            atom
            for record in self.left_out
            for atom in _left_out_atoms(record, items=items)
        )

    @cached_property
    def member_atoms(self) -> list[Reference]:
        """The atoms of the chain's items, in reading order."""

        return [
            atom
            for item_id in self.chain.items
            for atom in _item_atoms(
                self.items[item_id][1], page_index=self.items[item_id][0]
            )
        ]

    @cached_property
    def pieces(self) -> list[tuple[int, int, ContinuingPiece]]:
        """The pieces that join the chain's items, in break order.

        Each comes with the page before its break (0-based) and its position in its
        verdict's ``pieces``, from 0.
        """

        return [
            (link.earlier_page_index, position, piece)
            for link in self.links
            for position, piece in link.pieces
            if piece.later_item in self.chain.items
        ]

    @cached_property
    def placed(self) -> dict[str, tuple[str, int, int]]:
        """The figures page extraction placed in a table cell on the chain's pages.

        Each figure's ID, in reading order, with its table's ID, row and cell, from
        `_placed_cells`.
        """

        return {
            figure: place
            for page in self.pages
            for figure, place in _placed_cells(page).items()
        }

    @cached_property
    def places(self) -> dict[str, tuple[int, int]]:
        """The place of each of the chain's items and offered figures, by ID.

        A place is the page index and the item's position in its page's reading
        order, which sort in reading order.
        """

        return {
            item.id: (page.page_index, position)
            for page in self.pages
            for position, item in enumerate(page.items)
            if item.id in self.items
        }

    @cached_property
    def split_pages(self) -> dict[tuple[str, int], set[int]]:
        """The pages of each split row, keyed by source table and row index.

        A repeat can leave the entire later row out of the answer. The applied
        break still identifies both parts, even when no text joins them.
        """

        pages: dict[tuple[str, int], set[int]] = {}
        for _, _, piece in self.pieces:
            if piece.join != "merge_split_row":
                continue
            rows = self.merged_rows(piece)
            if rows is None:
                continue
            # The same row can run through an entire intervening page.
            shared = pages.setdefault((piece.earlier_item, rows[0]), set())
            shared.add(self.items[piece.earlier_item][0])
            shared.add(self.items[piece.later_item][0])
            pages[piece.later_item, rows[1]] = shared
        return pages

    def _cell_join(
        self, *, earlier: Reference, how: TextJoin | None, later: Reference
    ) -> _Join:
        """Check whether a known pair has two retained texts to join."""

        required = how not in (None, "repeat") and all(
            ref not in self.left_out_atoms
            and (text := self.text(ref)) is not None
            and text.text.strip()
            for ref in (earlier, later)
        )
        return _Join(how=how, required_in_cell=required)

    def _cell_joins(
        self, *, piece: ContinuingPiece, repeats: Mapping[Reference, Reference]
    ) -> dict[tuple[Reference, Reference], _Join]:
        """Collect the joins for a table piece, giving named cells precedence.

        Parameters
        ----------
        piece
            A piece that appends rows or merges a split row.
        repeats
            The kept source of each paired repeat on earlier pages.

        Returns
        -------
        dict[tuple[Reference, Reference], _Join]
            Each continuing cell that stands on a retained cell and names
            a later cell, plus the remaining split row joins.
        """

        cells = self.continuing_cells(piece)
        earlier_page = self.items[piece.earlier_item][0]
        later_page = self.items[piece.later_item][0]
        count = piece.repeated_header_rows or 0
        joins: dict[tuple[Reference, Reference], _Join] = {}
        for cell in cells:
            earlier = Reference(
                cell=cell.earlier_cell,
                entry=None,
                item=piece.earlier_item,
                page_index=earlier_page,
                row=cell.earlier_row,
            )
            standing = repeats.get(earlier, earlier)
            if standing not in self.left_out_atoms and cell.later_cell is not None:
                later = Reference(
                    cell=cell.later_cell,
                    entry=None,
                    item=piece.later_item,
                    page_index=later_page,
                    row=count,
                )
                joins[standing, later] = self._cell_join(
                    earlier=standing, how=cell.text_join, later=later
                )

        rows = self.merged_rows(piece)
        if piece.join == "merge_split_row" and rows is not None:
            joins |= self._split_joins(
                cells=cells, piece=piece, repeats=repeats, rows=rows
            )
        return joins

    def _split_joins(
        self,
        *,
        cells: Sequence[ContinuingCell],
        piece: ContinuingPiece,
        repeats: Mapping[Reference, Reference],
        rows: tuple[int, int],
    ) -> dict[tuple[Reference, Reference], _Join]:
        """Apply the later cell's join to its counterpart or chosen neighbor.

        Parameters
        ----------
        cells
            Continuing cells already paired by the verdict.
        piece
            The break that splits the row.
        repeats
            The kept source of each paired repeat on earlier pages.
        rows
            The two source row indices in page order.

        Returns
        -------
        dict[tuple[Reference, Reference], _Join]
            The operations between source cells. Only an aligned pair
            can require a join or establish the source of a repeat.
        """

        last, merged = rows
        earlier_page, earlier_item = self.items[piece.earlier_item]
        later_page, later_item = self.items[piece.later_item]
        aligned = _aligned_cells(earlier=earlier_item, later=later_item, rows=rows)
        named_earlier = {(cell.earlier_row, cell.earlier_cell) for cell in cells}
        named_later = {cell.later_cell for cell in cells}
        boundary = {
            index: Reference(
                cell=index,
                entry=None,
                item=earlier_item.id,
                page_index=earlier_page,
                row=last,
            )
            for index in range(len(_rows(earlier_item)[last]))
            if (last, index) not in named_earlier
        }
        # Match columns on the two physical pages before following repeats.
        above = {i: repeats.get(ref, ref) for i, ref in boundary.items()}
        joins: dict[tuple[Reference, Reference], _Join] = {}
        values = (piece.cell_joins or [])[: len(_rows(later_item)[merged])]
        for index, how in enumerate(values):
            if index in named_later:
                continue
            later = Reference(
                cell=index,
                entry=None,
                item=later_item.id,
                page_index=later_page,
                row=merged,
            )
            earlier = above.get(aligned[index]) if index in aligned else None
            if earlier is not None:
                join = self._cell_join(earlier=earlier, how=how, later=later)
                if join.required_in_cell or how == "repeat":
                    joins[earlier, later] = join
                    continue

            # A repeat leaves no later source for the chain answer to pair.
            # A different span or a missing counterpart has no destination.
            if how == "repeat":
                continue

            # The model can expand a span or align a blank with either side.
            optional = _Join(how=how, required_in_cell=False)
            for candidate in above.values():
                joins[candidate, later] = optional
        return joins

    def atoms(self, reference: Reference) -> list[Reference]:
        """List the atoms a reference to the chain's content covers.

        Parameters
        ----------
        reference
            A reference from `parse`.

        Returns
        -------
        list[Reference]
            The atoms of an item or a row, the one atom of an entry or a cell, or
            nothing for a row or cell its table does not have.
        """

        page_index, item = self.items[reference.item]
        atoms = _item_atoms(item, page_index=page_index)
        if reference.entry is not None:
            return [atom for atom in atoms if atom.entry == reference.entry]
        if reference.row is None:
            return atoms
        return [
            atom
            for atom in atoms
            if atom.row == reference.row and reference.cell in (None, atom.cell)
        ]

    def continuing_cells(self, piece: ContinuingPiece) -> list[ContinuingCell]:
        """List the continuing cells of a piece that assembly applies.

        Parameters
        ----------
        piece
            One of `pieces`.

        Returns
        -------
        list[ContinuingCell]
            Its continuing cells that apply, in order, as `apply_verdict` decides
            them; none unless its join is ``append_rows`` or ``merge_split_row``.
        """

        if piece.join in ("append_rows", "merge_split_row"):
            return piece.continuing_cells or []
        return []

    def ends(self, piece: ContinuingPiece) -> tuple[str, str]:
        """Name where a piece ends on the earlier page and starts on the later page.

        Parameters
        ----------
        piece
            One of `pieces`.

        Returns
        -------
        tuple[str, str]
            For each side, the list entry named with the piece; or else, when its
            item is a list with entries, the list's last entry on the earlier page
            and its first entry on the later page; or else the item.
        """

        earlier = self.items[piece.earlier_item][1]
        later = self.items[piece.later_item][1]
        return (
            piece.earlier_entry
            or (earlier.entries[-1].id if earlier.entries else earlier.id),
            piece.later_entry or (later.entries[0].id if later.entries else later.id),
        )

    def entry(self, reference: Reference) -> Entry:
        """Find the list entry a reference names.

        Parameters
        ----------
        reference
            A reference to one of the chain's list entries.

        Returns
        -------
        Entry
            The entry.
        """

        item = self.items[reference.item][1]
        return next(
            entry for entry in item.entries or [] if entry.id == reference.entry
        )

    def fill(self, reference: Reference) -> str | None:
        """Give the color printed behind a table cell.

        Parameters
        ----------
        reference
            The reference.

        Returns
        -------
        str | None
            The cell's fill as the page file gives it, or ``None`` when the cell has
            none or the reference is not to a table cell.
        """

        if reference.row is None or reference.cell is None:
            return None
        return _rows(self.items[reference.item][1])[reference.row][reference.cell].fill

    def merged_rows(self, piece: ContinuingPiece) -> tuple[int, int] | None:
        """Find the two table rows a ``merge_split_row`` piece joins into one.

        Parameters
        ----------
        piece
            One of `pieces`, joining two tables.

        Returns
        -------
        tuple[int, int] | None
            The position of the earlier table's last row, and of the later table's
            merged row, its first row after the repeated header rows. ``None`` when
            the count does not fit both tables or either row is missing.
        """

        earlier_rows = _rows(self.items[piece.earlier_item][1])
        later_rows = _rows(self.items[piece.later_item][1])
        merged = piece.repeated_header_rows or 0
        if (
            not earlier_rows
            or not 0 <= merged <= len(earlier_rows)
            or merged >= len(later_rows)
        ):
            return None
        return len(earlier_rows) - 1, merged

    def parse(self, reference: str) -> Reference | None:
        """Read a reference an answer gives.

        Parameters
        ----------
        reference
            ``<item>``, ``<item>.<k>``, ``<item>/r<row>`` or ``<item>/r<row>/c<cell>``.

        Returns
        -------
        Reference | None
            The reference, or ``None`` when it names no item, list entry, row or cell
            of the chain's items or offered figures. A row or cell may be one its
            table does not have.
        """

        form = _ROW_FORM.fullmatch(reference)
        if form is not None:
            found = self.items.get(form["item"])
            if found is None:
                return None
            cell = form["cell"]
            return Reference(
                found[0],
                form["item"],
                None,
                int(form["row"]),
                None if cell is None else int(cell),
            )
        if reference in self.items:
            return Reference(self.items[reference][0], reference, None, None, None)
        item_id = self.entries.get(reference)
        if item_id is None:
            return None
        return Reference(self.items[item_id][0], item_id, reference, None, None)

    def reference(self, reference: str) -> Reference:
        """Read a reference of an answer that passed every check.

        Parameters
        ----------
        reference
            The reference.

        Returns
        -------
        Reference
            The reference.

        Raises
        ------
        RuntimeError
            If it names nothing, which the checks rule out.
        """

        found = self.parse(reference)
        if found is None:
            raise RuntimeError(f"{reference} names nothing in the chain")
        return found

    def stands_on(self, cell: Reference) -> Reference | None:
        """Follow a repeated label to its retained source.

        Parameters
        ----------
        cell
            A page cell, possibly omitted by an earlier verdict.

        Returns
        -------
        Reference | None
            The cell itself when kept, or the source identified by named
            or aligned repeats. Other omissions have no known source.
        """

        if cell not in self.left_out_atoms:
            return cell
        _, repeats = self._resolved_joins
        return repeats.get(cell)

    def text(self, reference: Reference) -> StyledText | None:
        """Copy the text of a text or code item, a list entry or a table cell.

        Parameters
        ----------
        reference
            The reference.

        Returns
        -------
        StyledText | None
            The text and its runs as the page file gives them, or ``None`` when it
            has no text.
        """

        item = self.items[reference.item][1]
        found: Entry | TableCell | Item = item
        if reference.entry is not None:
            found = self.entry(reference)
        elif reference.row is not None and reference.cell is not None:
            found = _rows(item)[reference.row][reference.cell]
        if found.text is None:
            return None
        return StyledText(runs=tuple(found.styles), text=found.text)

    def text_join(self, piece: ContinuingPiece) -> TextJoin | None:
        """Give the text join assembly applies to a piece's two ends.

        A ``repeat`` text join would keep only the earlier text, so `apply_verdict`
        skips it and lists it, and the piece's ends are joined like any other
        neighbors.

        Parameters
        ----------
        piece
            One of `pieces`.

        Returns
        -------
        TextJoin | None
            The piece's ``text_join`` for a ``continue_text`` or ``continue_entry``
            piece when it is ``space``, ``no_space``, ``dehyphenate`` or
            ``newline``, and ``None`` otherwise, so the slot's separator joins the
            ends.
        """

        if piece.join not in ("continue_text", "continue_entry"):
            return None
        return None if piece.text_join == "repeat" else piece.text_join


@dataclass(frozen=True)
class OutlineContext:
    """What the outline's request shows and its answer is checked against.

    Attributes
    ----------
    bookmarks
        The PDF's bookmarks, from the survey's facts, or ``None`` when they could not
        be read.
    headings
        The heading units of the reading flow, in reading order.
    navigation
        The contents-page units of the reading flow, in reading order.
    pages
        Every page's page file, in page order, for the units' boxes.
    profile
        The survey's profile of the PDF.
    units
        Every unit of the document, in reading order, for the request's text form.
    """

    bookmarks: list[Bookmark] | None
    headings: list[Unit]
    navigation: list[Unit]
    pages: list[PageFile]
    profile: Profile
    units: list[Unit]

    @cached_property
    def ref_pages(self) -> dict[str, int | None]:
        """Each ref an unmatched entry can name, with the page it is on.

        The refs are each contents-page unit's ID, its entries' IDs, its rows as
        ``<unit id>/r<row>``, and each bookmark as ``bookmark-<n>``, numbered from 0.
        A unit is on its first page, an entry and a row on the page of their first
        source, and a bookmark on the page it points to, or ``None``.
        """

        pages: dict[str, int | None] = {}
        for unit in self.navigation:
            first = unit.pages[0]
            pages[unit.id] = first
            for entry in unit.entries or []:
                pages[entry.id] = (
                    entry.sources[0].page_index if entry.sources else first
                )
            rows = [] if unit.table is None else unit.table.rows
            for number, row in enumerate(rows):
                sources = [source for cell in row for source in cell.sources]
                pages[f"{unit.id}/r{number}"] = (
                    sources[0].page_index if sources else first
                )
        for number, bookmark in enumerate(self.bookmarks or []):
            pages[f"bookmark-{number}"] = bookmark.page_index
        return pages


@dataclass(frozen=True)
class WindowContext:
    """What the request about one window of a chain's pages shows and is checked with.

    Attributes
    ----------
    context
        The whole chain's context.
    continued
        The units of the chain so far that hold an item on the window's first page,
        which the window's answer gives again whole; empty for the first window.
    earlier
        The other units of the chain so far, which stay as they are.
    first_page_index
        The window's first page (0-based).
    last_page_index
        The window's last page, inclusive.
    """

    context: ChainContext
    continued: list[ChainUnit]
    earlier: list[ChainUnit]
    first_page_index: int
    last_page_index: int

    @cached_property
    def pages(self) -> list[PageFile]:
        """The page files of the window's pages, in page order."""

        return [
            page
            for page in self.context.pages
            if self.first_page_index <= page.page_index <= self.last_page_index
        ]

    @cached_property
    def through(self) -> ChainContext:
        """The chain's context cut to its pages up to the window's last page.

        It holds the chain's items and offered figures on those pages, the breaks
        between them, and the content those breaks leave out and their markers.
        """

        last = self.last_page_index
        context = self.context
        pages = [page for page in context.pages if page.page_index <= last]
        on_pages = {item.id for page in pages for item in page.items}
        return ChainContext(
            chain=replace(
                context.chain,
                items=[item for item in context.chain.items if item in on_pages],
                pages=[index for index in context.chain.pages if index <= last],
            ),
            left_out=[
                record for record in context.left_out if record.page_index <= last
            ],
            links=[link for link in context.links if link.earlier_page_index < last],
            markers=[marker for marker in context.markers if marker.page_index <= last],
            offered=[figure for figure in context.offered if figure in on_pages],
            pages=pages,
            shifts={
                item: shift
                for item, shift in context.shifts.items()
                if item in on_pages
            },
        )


def answer_units(
    answer: ChainAnswer, *, containers: _Ancestry, context: ChainContext
) -> list[Unit]:
    """Build a chain's units from its answer, copying and joining the page text.

    The answer must pass every check. Each unit's ID is ``u-`` and the ID of its
    earliest item. Its role and label are those of its earliest item of the unit's
    kind, or of its earliest item when none has that kind. A unit's text, each list
    entry and each table cell copy the texts their references name and join each
    neighboring pair by the verdicts' join for it, or else by the slot's separator.
    A copied table row keeps its cells and spans as extracted. A figure, field or
    formula unit is its item, copied whole.

    Parameters
    ----------
    answer
        The chain's answer.
    containers
        The page boxes indexed by page and local ID.
    context
        The chain's context.

    Returns
    -------
    list[Unit]
        The units, in the answer's order, with no section path and their captions
        not yet linked.
    """

    return [
        _answer_unit(unit, containers=containers, context=context)
        for unit in answer.units
    ]


def apply_verdict(
    verdict: BreakVerdict, *, decided: bool, earlier: PageFile, later: PageFile
) -> BreakLinks:
    """Keep the values of a break's effective verdict that assembly can apply.

    When ``continues`` is false, assembly skips all pieces. Caption links,
    continuing containers and boxes in two forms apply independently.

    A value is skipped, and listed as a ``verdict_not_applied`` issue, when it names
    an item, list entry or container its page does not have, or a link to page
    furniture. Assembly also skips a piece when its two ends have different roles,
    their kinds do not fit the join or the join lacks the required boundary
    entries. A skipped ``new_entry`` shifts no list's levels. Assembly skips a
    table piece if either table has no rows, the repeated header count falls
    outside either table, or no row remains for a split-row merge.
    Assembly skips all competing continuations of an item
    or cell and joins that need an unknown first body row. A skipped piece takes
    its repeated items and markers with it. A cell repeat needs comparable
    later text. With a missing header count it must also match the earlier text.
    A repeat cannot remove any piece's start or an item that follows the start of
    the piece claiming it. A box in two forms that names two tables is skipped.
    One that names two containers links them as continuing containers.
    When ``cell_joins`` does not give one value
    per cell of the merged row, the values of the cells that exist apply.
    A continuing cell is skipped when its earlier cell does not end at the
    last row, when it names a cell its table, or its
    later table's first row after the repeated header rows, does not have, or a cell
    a continuing cell before it names. A caption link is skipped when its caption is
    not an item with role caption on one page, or is the caption of a link before it
    that applies, or when it names no item, an item twice, or an item that is not a
    table or figure on the other page or is page furniture. A value in
    ``cell_joins`` that is not null for a later cell a continuing cell names gives
    way to the continuing cell's text join. A ``continue_text`` or
    ``continue_entry`` piece whose text join is ``repeat`` still links its ends, and
    its text join is skipped. Each of these is also listed.

    Parameters
    ----------
    verdict
        The break's effective verdict.
    decided
        Whether it is a decision, rather than the break's kept verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    BreakLinks
        The values that apply and the issues for the others.
    """

    pages = _BreakPages(
        decided=decided,
        earlier=earlier,
        earlier_items={item.id: item for item in earlier.items},
        later=later,
        later_items={item.id: item for item in later.items},
    )
    containers, container_issues = _container_links(verdict, pages=pages)
    boxes, box_containers, box_issues = _box_links(verdict, pages=pages)
    caption_links, caption_issues = _caption_links(verdict, pages=pages)
    pieces, piece_issues = _applicable_pieces(pages=pages, verdict=verdict)
    issues = container_issues + box_issues + caption_issues + piece_issues

    late = _repeats_after_start(later=later, verdict=verdict)
    # Rejecting a join cannot authorize another piece to omit its start.
    # Use the same starts as the duplicate check on the original verdict.
    starts = {piece.later_item for piece in verdict.pieces}
    repeats, markers, drops = [], [], {}
    for position, piece in pieces:
        piece_repeats, repeat_issues = _repeats(
            late=late, pages=pages, piece=piece, position=position, starts=starts
        )
        piece_markers, marker_issues = _markers(piece, pages=pages, position=position)
        row_drops, row_issues = _row_drops(piece, pages=pages, position=position)
        repeats += piece_repeats
        markers += piece_markers
        issues += repeat_issues + marker_issues + row_issues
        issues += _text_join_skips(piece, pages=pages, position=position)
        for record in [
            _left_out(pages, cell=None, item=repeated, reason="repeated_item", row=None)
            for repeated, _ in piece_repeats
        ] + row_drops:
            # Two pieces can name the same repeated item; it is left out once.
            drops.setdefault((record.item, record.row, record.cell), record)
    return BreakLinks(
        boxes=boxes,
        caption_links=caption_links,
        containers=containers + box_containers,
        decided=decided,
        drops=list(drops.values()),
        earlier_page_index=earlier.page_index,
        issues=issues,
        markers=markers,
        pieces=pieces,
        repeats=repeats,
        verdict=verdict,
    )


def chain_context(
    chain: Chain,
    *,
    links: Sequence[BreakLinks],
    pages: Sequence[PageFile],
    shifts: Mapping[str, int],
) -> ChainContext:
    """Collect what a chain's request shows and its answer is checked against.

    Parameters
    ----------
    chain
        The chain, from `find_chains`.
    links
        Each break's values that apply, in break order, from `apply_verdict`.
    pages
        Every page's page file, in page order.
    shifts
        List shifts and inherited depths from `level_shifts`.

    Returns
    -------
    ChainContext
        The chain's pages, the links of the breaks it crosses, its content the
        verdicts leave out, its markers, the figures offered to it and the shifts
        of its items.
    """

    members = set(chain.items)
    by_break = {link.earlier_page_index: link for link in links}
    crossed = [by_break[index] for index in range(chain.pages[0], chain.pages[-1])]
    chain_pages = [pages[index] for index in chain.pages]
    return ChainContext(
        chain=chain,
        left_out=[
            record
            for link in crossed
            for record in link.drops
            if record.item in members
        ],
        links=crossed,
        markers=[
            marker
            for link in crossed
            for marker in link.markers
            if marker.item in members
        ],
        offered=[
            figure
            for page in chain_pages
            for figure in _offered_figures(members, page=page)
        ],
        pages=chain_pages,
        shifts={item: shift for item, shift in shifts.items() if item in members},
    )


def broken_figures(answer: ChainAnswer, *, context: ChainContext) -> bool:
    """Check competing assignments and placed sources lost to a non-cell slot."""

    held: set[str] = set()
    sources: set[Reference] = set()
    for unit in answer.units:
        if unit.table is None:
            continue
        for row in unit.table.rows:
            if row.source is not None:
                sources.update(context.atoms(context.reference(row.source)))
            for cell in row.cells or []:
                if held.intersection(cell.figures):
                    return True
                held.update(cell.figures)
                sources.update(context.reference(source) for source in cell.sources)
    for table, row_index, cell_index in context.placed.values():
        if table in context.chain.items:
            source = Reference(
                context.items[table][0], table, None, row_index, cell_index
            )
            if source not in context.left_out_atoms and source not in sources:
                return True
    return False


def broken_readings(answer: ChainAnswer, *, context: ChainContext) -> bool:
    """Detect a split or lost sequence after ordinary chain checks have passed."""

    expected: Counter[tuple[Reference, ...]] = Counter()
    for item in context.chain.items:
        page, original = context.items[item]
        if original.table is None:
            continue
        for reading in original.table.readings:
            sources = tuple(
                Reference(
                    cell=p.cell, entry=None, item=item, page_index=page, row=p.row
                )
                for p in reading.pieces
            )
            if any(source not in context.left_out_atoms for source in sources):
                expected[sources] += 1
    if not expected:
        return False
    units = answer_units(answer, containers=_Ancestry([]), context=context)
    actual = Counter(
        tuple(_source_atom(piece.source) for piece in reading.pieces)
        for unit in units
        if unit.table is not None
        for reading in unit.table.readings
    )
    return actual != expected


def check_atoms(
    *,
    furniture: Sequence[Unit],
    left_out: Sequence[LeftOut],
    pages: Sequence[PageFile],
    units: Sequence[Unit],
) -> None:
    """Check that every atom of every page is in one place in the document.

    Each atom must be in exactly one unit of the reading flow, one page-furniture
    unit or one ``left_out`` record, and nothing else may be there.

    Parameters
    ----------
    furniture
        The page-furniture units outside the reading flow.
    left_out
        The ``left_out`` records.
    pages
        Every page's page file.
    units
        The units of the reading flow.

    Raises
    ------
    AssemblyError
        Naming the atoms that are missing, that no page has, and that are in more
        than one place.
    """

    items = {item.id: item for page in pages for item in page.items}
    expected = {
        atom
        for page in pages
        for item in page.items
        for atom in _item_atoms(item, page_index=page.page_index)
    }
    found = Counter(atom for unit in [*units, *furniture] for atom in _unit_atoms(unit))
    found.update(
        atom for record in left_out for atom in _left_out_atoms(record, items=items)
    )
    problems = [
        _atoms_text("missing", expected - set(found)),
        _atoms_text("not on any page", set(found) - expected),
        _atoms_text(
            "in more than one place",
            (atom for atom, count in found.items() if count > 1),
        ),
    ]
    named = [problem for problem in problems if problem is not None]
    if named:
        raise AssemblyError(
            "The assembled document does not hold every piece of page content once: "
            + "; ".join(named)
            + ". This is a fault in pydelity, so no document.json was written"
        )._for_display(
            "Assembly could not account for every piece. No document.json was written."
        )


def find_chains(
    *,
    containers: Sequence[DocumentContainer],
    links: Sequence[BreakLinks],
    pages: Sequence[PageFile],
) -> list[Chain]:
    """Group the items the effective verdicts link into chains.

    A piece links its two ends. A repeated item joins the chain of the item where
    its piece starts. A box in two forms links its table to every content item
    inside its document container on any page, nested containers included. Page
    furniture joins no chain.

    Parameters
    ----------
    containers
        The document containers, from `merge_containers`.
    links
        Each break's values that apply, from `apply_verdict`.
    pages
        Every page's page file, in page order.

    Returns
    -------
    list[Chain]
        Each group of two or more linked items, in reading order of its first item.
    """

    places = {
        item.id: (page.page_index, position)
        for page in pages
        for position, item in enumerate(page.items)
    }
    paths = _item_paths(containers=containers, pages=pages)
    inside = _items_inside(containers=containers, paths=paths)
    groups = _Groups()
    for link in links:
        for _, piece in link.pieces:
            groups.join(first=piece.earlier_item, second=piece.later_item)
        for table, container in link.boxes:
            for item in inside.get(container, ()):
                groups.join(first=table, second=item)

    # A shared repeat must be accounted for once. It supplies no evidence
    # that two otherwise independent continuations belong in the same unit.
    sources = {item: group[0] for group in groups.groups() for item in group}
    for link in links:
        for repeated, start in link.repeats:
            groups.join(first=start, second=repeated)

    chains = []
    for members in groups.groups():
        if len(members) < 2:  # noqa: PLR2004 - a chain links at least two items
            continue
        items = sorted(members, key=lambda item: places[item])
        chains.append(
            Chain(
                _paths={item: paths[item] for item in items if item in paths},
                items=items,
                pages=sorted({places[item][0] for item in items}),
                source_groups={item: sources.get(item, item) for item in items},
            )
        )
    return sorted(chains, key=lambda chain: places[chain.items[0]])


def in_reading_order(units: Iterable[Unit], *, pages: Sequence[PageFile]) -> list[Unit]:
    """Order units by where their earliest item is.

    Parameters
    ----------
    units
        The units, each with its pieces in reading order.
    pages
        Every page's page file, in page order.

    Returns
    -------
    list[Unit]
        The units ordered by the page of their first piece and then by its item's
        place in that page's reading order.
    """

    places = {
        item.id: (page.page_index, position)
        for page in pages
        for position, item in enumerate(page.items)
    }
    return sorted(units, key=lambda unit: places[unit.pieces[0].item])


def item_units(*, containers: _Ancestry, pages: Sequence[PageFile]) -> list[Unit]:
    """Copy every item of every page into a unit of its own, in reading order.

    Parameters
    ----------
    containers
        The page boxes indexed by page and local ID.
    pages
        Every page's page file, in page order.

    Returns
    -------
    list[Unit]
        One unit per item, page furniture included, ordered by page and then by the
        item's place in its page's reading order. Captions are not yet linked. A
        table's cells list the figures page extraction placed in them.
    """

    units = []
    for page in pages:
        placed = _placed_cells(page)
        units += [
            _item_unit(
                item, containers=containers, page_index=page.page_index, placed=placed
            )
            for item in page.items
        ]
    return units


def level_shifts(
    links: Sequence[BreakLinks], *, pages: Sequence[PageFile]
) -> tuple[dict[str, int], list[BreakLinks]]:
    """Work out how far each list item's levels move to keep a list's depth.

    Each page numbers its entries' levels by itself, so a list that carries on
    across a break can start again at level 0. A list item's levels move by its
    shift, which is 0 unless a piece that applies starts in it. The breaks are
    taken in order, so the shift of the item a piece ends in is known. A
    ``new_entry`` piece puts its first entry ``level_change`` levels below the
    entry the piece ends in. A ``continue_entry`` piece keeps the entry's level,
    even through intervening text fragments joined by ``continue_text``.
    Identical pieces move an item only once. A
    ``level_change`` above 1, or a shift that would put an entry below level 0,
    does not apply: the item keeps shift 0 and the piece is listed as a
    ``verdict_not_applied`` issue on its break.

    Parameters
    ----------
    links
        Each break's values that apply, in break order, from `apply_verdict`.
    pages
        Every page's page file, in page order.

    Returns
    -------
    tuple[dict[str, int], list[BreakLinks]]
        Nonzero list shifts and depths carried by text fragments, by ID,
        and the links with an issue for each move that cannot apply.
    """

    shifts: dict[str, int] = {}
    started: set[str] = set()
    updated = []
    for link in links:
        index = link.earlier_page_index
        earlier, later = pages[index], pages[index + 1]
        break_pages = _BreakPages(
            decided=link.decided,
            earlier=earlier,
            earlier_items={item.id: item for item in earlier.items},
            later=later,
            later_items={item.id: item for item in later.items},
        )
        issues = []
        for position, piece in link.pieces:
            if piece.later_item in started:
                continue
            started.add(piece.later_item)
            start = break_pages.later_items[piece.later_item]
            shift = _piece_shift(
                piece,
                end=break_pages.earlier_items[piece.earlier_item],
                end_shift=shifts.get(piece.earlier_item, 0),
                start=start,
            )
            problem = _shift_problem(
                piece, pages=break_pages, position=position, shift=shift, start=start
            )
            if problem is not None:
                issues.append(problem)
            elif shift != 0:
                shifts[piece.later_item] = shift
        updated.append(replace(link, issues=[*link.issues, *issues]))
    return shifts, updated


def link_captions(
    units: Sequence[Unit], *, links: Sequence[BreakLinks], pages: Sequence[PageFile]
) -> list[Unit]:
    """Point each caption unit at the units that hold the items it captions.

    Each piece of a caption can name items on its own page and have links to
    tables and figures on adjacent pages. A link moves no unit and joins no text.

    Parameters
    ----------
    units
        Every unit, page furniture included.
    links
        Each break's values that apply, in break order, from `apply_verdict`.
    pages
        Every page's page file.

    Returns
    -------
    list[Unit]
        The units in their original order. Each caption lists local targets in
        piece order, then explicit links across breaks, each target unit once.
        The value is ``None`` when no unit holds any of the targets.
    """

    items = {item.id: item for page in pages for item in page.items}
    holders = _item_holders(units)
    across: dict[str, list[str]] = {}
    for break_links in links:
        for link in break_links.caption_links:
            across.setdefault(link.caption, []).extend(link.items)
    linked = []
    for unit in units:
        captioned = [
            target
            for piece in unit.pieces
            for target in items[piece.item].caption_of or []
        ]
        for piece in unit.pieces:
            captioned.extend(across.get(piece.item, ()))
        # A target can span several units. Several targets can also share one.
        targets = dict.fromkeys(
            holder.id for item in captioned for holder in holders.get(item, ())
        )
        linked.append(unit.model_copy(update={"caption_of": list(targets) or None}))
    return linked


def map_texts(unit: Unit, change: Callable[[Text], Text]) -> Unit:
    """Apply a change to every text a unit holds, in the order the unit holds them.

    The order is the unit's text, its list entries, its table cells row by row, its
    figure's description and text, and its field's prompt, value and options.

    Parameters
    ----------
    unit
        The unit.
    change
        What to do to each text. It is called once per text, in that order.

    Returns
    -------
    Unit
        The unit with each text changed.
    """

    update: dict[str, object] = {}
    if unit.text is not None:
        update["text"] = change(unit.text)
    if unit.entries is not None:
        update["entries"] = [
            entry.model_copy(update={"text": change(entry.text)})
            for entry in unit.entries
        ]
    if unit.table is not None:
        update["table"] = _table_texts(unit.table, change)
    if unit.figure is not None:
        update["figure"] = _figure_texts(unit.figure, change)
    if unit.field is not None:
        update["field"] = _field_texts(unit.field, change)
    return unit.model_copy(update=update)


def merge_containers(
    *, links: Sequence[BreakLinks], pages: Sequence[PageFile]
) -> list[DocumentContainer]:
    """Merge the page containers the effective verdicts link into document containers.

    Every page container belongs to one document container, alone or with the
    containers it continues into. A document container takes its ID, label and fill
    from its first page container. Its pieces keep their individual parent
    links and fills. Only a shared direct parent appears on the merged box.

    Parameters
    ----------
    links
        Each break's values that apply, from `apply_verdict`.
    pages
        Every page's page file, in page order.

    Returns
    -------
    list[DocumentContainer]
        The document containers, ordered by their first page container's page and
        place on it.
    """

    found: dict[str, tuple[int, Container]] = {}
    groups = _Groups()
    for page in pages:
        for container in page.containers:
            found[container.id] = (page.page_index, container)
            groups.add(container.id)
    for link in links:
        for earlier, later in link.containers:
            groups.join(earlier, later)

    # Groups list their IDs in the order they were added, which is page order.
    members = groups.groups()
    ids = {member: f"c-{group[0]}" for group in members for member in group}
    merged = []
    for group in members:
        first = found[group[0]][1]
        merged.append(
            DocumentContainer(
                container=None,
                fill=first.fill,
                id=ids[first.id],
                label=first.label,
                pages=sorted({found[member][0] for member in group}),
                pieces=[
                    ContainerPiece(
                        bbox=found[member][1].bbox,
                        bbox_valid=found[member][1].bbox_valid,
                        container=member,
                        fill=found[member][1].fill,
                        page_index=found[member][0],
                        parent=found[member][1].container,
                        status=found[member][1].container_status,
                    )
                    for member in group
                ],
            )
        )
    ancestry = _Ancestry(merged)
    for box in merged:
        box.container = ancestry.parent(box.pieces)
    return merged


def outline_context(
    units: Iterable[Unit],
    *,
    bookmarks: list[Bookmark] | None,
    pages: Sequence[PageFile],
    profile: Profile,
) -> OutlineContext:
    """Collect what the outline's request shows from the reading flow.

    Parameters
    ----------
    units
        The document's units, in reading order.
    bookmarks
        The PDF's bookmarks, or ``None`` when they could not be read.
    pages
        Every page's page file, in page order.
    profile
        The survey's profile of the PDF.

    Returns
    -------
    OutlineContext
        The context, with the units whose role is ``heading``, those whose role is
        ``navigation``, and every unit.
    """

    flow = list(units)
    return OutlineContext(
        bookmarks=bookmarks,
        headings=[unit for unit in flow if unit.role == ItemRole.HEADING],
        navigation=[unit for unit in flow if unit.role == ItemRole.NAVIGATION],
        pages=list(pages),
        profile=profile,
        units=flow,
    )


def place_markers(
    links: Sequence[BreakLinks], *, units: Sequence[Unit]
) -> list[MarkerRecord]:
    """Name the unit that holds each continuation marker's item.

    Parameters
    ----------
    links
        Each break's values that apply, in break order, from `apply_verdict`.
    units
        Every unit, page furniture included.

    Returns
    -------
    list[MarkerRecord]
        The markers in page order. A missing or ambiguous unit stays ``None``.
    """

    holders = _item_holders(units)
    return [
        marker.model_copy(
            update={
                "unit": _marker_unit(
                    holders=holders.get(marker.item, ()), marker=marker
                )
            }
        )
        for link in links
        for marker in link.markers
    ]


def section_paths(units: Sequence[Unit], *, outline: Outline) -> list[Unit]:
    """Give each unit the outline headings it sits under, as IDs and as text.

    An outline node sits under its ancestors. Any other unit sits under the last
    outline node before it in reading order and that node's ancestors, or under
    nothing when no node comes before it. Walking up the parents stops at the top
    level, at a parent that is not a node, or at a node seen before, so an outline
    that failed its checks still gives every unit a path.

    Parameters
    ----------
    units
        Every unit, page furniture included, in reading order.
    outline
        The outline. When it names a unit twice, its first node counts.

    Returns
    -------
    list[Unit]
        The units, each with ``section_path`` set, outermost heading first, and
        ``section_path_text`` holding each of those headings' text.
    """

    parents: dict[str, str | None] = {}
    for node in outline.nodes:
        parents.setdefault(node.unit, node.parent)
    by_id = {unit.id: unit for unit in units}
    placed = []
    current: list[str] = []
    for unit in units:
        if unit.id in parents:
            path = _outline_ancestors(unit.id, parents=parents)
            current = [*path, unit.id]
        else:
            path = list(current)

        # A kept outline that failed its checks can name a unit that does not
        # exist, which gives an empty string.
        texts = [_heading_text(by_id.get(heading)) for heading in path]
        placed.append(
            unit.model_copy(update={"section_path": path, "section_path_text": texts})
        )
    return placed


def unit_texts(unit: Unit) -> list[Text]:
    """List every text a unit holds, in the order `map_texts` changes them.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    list[Text]
        The unit's text, list entries, table cells, figure texts and field texts.
    """

    found: list[Text] = []

    def collect(text: Text) -> Text:
        """Note a text and leave it as it is."""

        found.append(text)
        return text

    map_texts(unit, collect)
    return found


def unresolved_figures(
    *, left_out: Sequence[LeftOut], pages: Sequence[PageFile], units: Sequence[Unit]
) -> list[UnresolvedFigure]:
    """Account for page placements missing from the final cells of kept units."""

    shown = _figure_tables(units)
    # A whole table and its picture may both be repeats. An omitted
    # row or label alone still needs the independent picture and link.
    omitted = {record.item for record in left_out if record.reason == "repeated_item"}
    return [
        UnresolvedFigure(
            figure=f"u-{figure}",
            source=Source(
                cell=cell, entry=None, item=item, page_index=page.page_index, row=row
            ),
        )
        for page in pages
        for figure, (item, row, cell) in _placed_cells(page).items()
        if f"u-{figure}" not in shown and not (item in omitted and figure in omitted)
    ]


def window_context(
    context: ChainContext,
    *,
    first_page_index: int,
    last_page_index: int,
    so_far: Sequence[ChainUnit],
) -> WindowContext:
    """Collect what the request about one window of a chain's pages shows.

    Parameters
    ----------
    context
        The whole chain's context.
    first_page_index
        The window's first page (0-based).
    last_page_index
        The window's last page, inclusive.
    so_far
        The units of the earlier windows' kept answers, in order; empty for the
        first window.

    Returns
    -------
    WindowContext
        The window, with the units of the chain so far split into those that hold
        an item on its first page and the others.
    """

    continued: list[ChainUnit] = []
    earlier: list[ChainUnit] = []
    for unit in so_far:
        found = [context.parse(reference) for reference in _unit_references(unit)]
        pages = {reference.page_index for reference in found if reference is not None}
        (continued if first_page_index in pages else earlier).append(unit)
    return WindowContext(
        context=context,
        continued=continued,
        earlier=earlier,
        first_page_index=first_page_index,
        last_page_index=last_page_index,
    )
