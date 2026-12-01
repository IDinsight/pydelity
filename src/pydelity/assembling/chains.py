"""Assembly's code that follows the page-break verdicts and copies page content.

Nothing here asks a model. From each break's effective verdict, code keeps the values
it can apply and lists each other one as a ``verdict_not_applied`` review issue. It
merges the page containers a verdict links into document containers, groups the items
the verdicts link into chains, copies items into units, records the continuation
markers, and checks that every atom of page content is in one place in the document.

An atom is the smallest piece of page content assembly accounts for: a list entry of
a list item, a cell of a table item, and every other item whole. A list with no
entries and a table with no cells count as one atom each.
"""

# Standard Library
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, NamedTuple

# Package Library
from pydelity.assembling.schemas import (
    ContainerPiece,
    DocumentContainer,
    LeftOut,
    MarkerRecord,
    Source,
    Text,
    Unit,
    UnitCell,
    UnitEntry,
    UnitField,
    UnitFigure,
    UnitPiece,
    UnitTable,
)
from pydelity.errors import AssemblyError
from pydelity.extracting.schemas import Container, Item, PageFile, Table
from pydelity.review import ReviewIssue
from pydelity.surveying.schemas import ItemKind, ItemRole
from pydelity.verifying.schemas import (
    BreakVerdict,
    ContinuationMarker,
    ContinuingPiece,
    MismatchedBox,
)

# The most atoms the atom check's error lists in each group (missing, not on any
# page, in more than one place). It counts the rest, as in "and 45 more".
_ATOMS_NAMED = 20

# What an ID in ``mismatched_boxes`` names on its page: a table item, a container,
# or a table item that is page furniture.
type _BoxForm = Literal["table", "container", "furniture"]


class _Atom(NamedTuple):
    """The smallest piece of page content assembly accounts for.

    Attributes
    ----------
    page_index
        The page (0-based).
    item
        The item's ID.
    entry
        For a list entry, its ID; ``None`` otherwise.
    row
        For a table cell, its row's position in the table, from 0; ``None``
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
        """Name the atom as ``p0003-007``, ``p0003-007.2`` or ``p0003-007/r2/c1``."""

        if self.entry is not None:
            return self.entry
        if self.row is not None:
            return f"{self.item}/r{self.row}/c{self.cell}"
        return self.item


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
            message=f"pages {index + 1} and {index + 2}: verdict_not_applied: in the "
            f"{source}, {message}",
            page_index=index,
            step="assembly",
        )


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


def _ancestors(container: str | None, *, parents: Mapping[str, str | None]) -> set[str]:
    """Collect a page container and every container it sits inside.

    Parameters
    ----------
    container
        The page container's ID, or ``None``.
    parents
        Each page container's parent ID on its page, by ID.

    Returns
    -------
    set[str]
        The container and its ancestors; empty when ``container`` is ``None``. A
        parent that loops back stops the walk.
    """

    found: set[str] = set()
    while container is not None and container not in found:
        found.add(container)
        container = parents.get(container)
    return found


def _atom_key(atom: _Atom) -> tuple[int, str, str, int, int]:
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


def _atoms_text(label: str, atoms: Iterable[_Atom]) -> str | None:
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
            text=_text(entry.text, language=item.language),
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
        options=[_text(option, language=item.language) for option in field.options],
        prompt=_optional_text(field.prompt, language=item.language),
        value=_optional_text(field.value, language=item.language),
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
        The figure, or ``None`` when the item has none.
    """

    figure = item.figure
    if figure is None:
        return None
    return UnitFigure(
        crop=figure.crop,
        description=_text(figure.description, language=item.language),
        text=_optional_text(figure.text, language=item.language),
    )


def _item_atoms(item: Item, *, page_index: int) -> list[_Atom]:
    """List an item's atoms.

    Parameters
    ----------
    item
        The item.
    page_index
        Its page (0-based).

    Returns
    -------
    list[_Atom]
        One per list entry, or one per table cell, or else one for the whole item.
    """

    if item.entries:
        return [
            _Atom(page_index, item.id, entry.id, None, None) for entry in item.entries
        ]
    rows = item.table.rows if item.table is not None else []
    cells = [
        _Atom(page_index, item.id, None, row, cell)
        for row, row_cells in enumerate(rows)
        for cell in range(len(row_cells))
    ]
    return cells or [_Atom(page_index, item.id, None, None, None)]


def _item_unit(item: Item, *, containers: Mapping[str, str], page_index: int) -> Unit:
    """Copy one item into a unit of its own.

    Parameters
    ----------
    item
        The item.
    containers
        The ID of each page container's document container, by page container ID.
    page_index
        The item's page (0-based).

    Returns
    -------
    Unit
        The unit, with no section path and its caption not yet linked.
    """

    unit_id = f"u-{item.id}"
    return Unit(
        caption_of=None,
        container=None if item.container is None else containers.get(item.container),
        entries=_entries(item, page_index=page_index, unit_id=unit_id),
        field=_field(item),
        figure=_figure(item),
        id=unit_id,
        joined=False,
        kind=item.kind,
        label=item.label,
        latex=item.latex,
        pages=[page_index],
        pieces=[
            UnitPiece(
                bbox=item.bbox,
                container=item.container,
                entries=None
                if item.entries is None
                else [entry.id for entry in item.entries],
                item=item.id,
                page_index=page_index,
            )
        ],
        role=item.role,
        section_path=[],
        table=_table(item.table, item=item, page_index=page_index),
        text=_optional_text(item.text, language=item.language),
    )


def _items_inside(
    container: str,
    *,
    containers: Sequence[DocumentContainer],
    pages: Sequence[PageFile],
) -> list[str]:
    """List the content items inside a page container's document container.

    Parameters
    ----------
    container
        The page container's ID.
    containers
        The document containers, from `merge_containers`.
    pages
        Every page's page file, in page order.

    Returns
    -------
    list[str]
        The IDs of the items, other than page furniture, that sit inside one of the
        document container's page containers, directly or in a nested one, on any
        of its pages.
    """

    group = next(
        (
            {piece.container for piece in document.pieces}
            for document in containers
            if any(piece.container == container for piece in document.pieces)
        ),
        {container},
    )
    inside = []
    for page in pages:
        parents = {known.id: known.container for known in page.containers}
        inside += [
            item.id
            for item in page.items
            if item.role != ItemRole.ARTIFACT
            and _ancestors(item.container, parents=parents) & group
        ]
    return inside


def _left_out_atoms(record: LeftOut, *, items: Mapping[str, Item]) -> list[_Atom]:
    """List the atoms a ``left_out`` record covers.

    Parameters
    ----------
    record
        The record.
    items
        Every page's items by ID.

    Returns
    -------
    list[_Atom]
        The atoms of its item, of its row, or its one cell. A record that names an
        item no page has covers the whole item, which the atom check reports as
        extra.
    """

    item = items.get(record.item)
    if item is None:
        return [_Atom(record.page_index, record.item, None, None, None)]
    atoms = _item_atoms(item, page_index=record.page_index)
    if record.row is None:
        return atoms
    return [
        atom
        for atom in atoms
        if atom.row == record.row and record.cell in (None, atom.cell)
    ]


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


def _optional_text(text: str | None, *, language: str | None) -> Text | None:
    """Wrap a string of the document's words that may be absent.

    Parameters
    ----------
    text
        The words as printed, or ``None``.
    language
        The BCP-47 tag of their language, or ``None``.

    Returns
    -------
    Text | None
        The text, or ``None`` when ``text`` is ``None``.
    """

    return None if text is None else _text(text, language=language)


def _piece_problem(
    piece: ContinuingPiece, *, pages: _BreakPages, position: int
) -> ReviewIssue | None:
    """Find why assembly cannot apply a continuing piece, if it cannot.

    A piece applies when each end is an item on its page, each entry it names is an
    entry of its item, and neither end is page furniture.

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
    return None


def _repeats(
    piece: ContinuingPiece, *, pages: _BreakPages, position: int
) -> tuple[list[tuple[str, str]], list[ReviewIssue]]:
    """Keep a piece's repeated items that are content items on the later page.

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
    tuple[list[tuple[str, str]], list[ReviewIssue]]
        Each repeated item with the item where the piece starts, and an issue for
        each repeated item assembly skips.
    """

    kept, issues = [], []
    name = f"pieces[{position}]"
    for repeated in piece.repeated_items:
        item = pages.later_items.get(repeated)
        if item is not None and item.role != ItemRole.ARTIFACT:
            kept.append((repeated, piece.later_item))
            continue
        reason = (
            f"not an item on page {pages.later.page_index + 1}"
            if item is None
            else "page furniture"
        )
        issues.append(
            pages.skip(
                f"{name} names {repeated} in repeated_items, which is {reason}, so "
                "assembly skips it",
                details={"field": f"{name}.repeated_items", "item": repeated},
                item=None if item is None else repeated,
            )
        )
    return kept, issues


def _source_atom(source: Source) -> _Atom:
    """Name the atom a unit's source covers.

    Parameters
    ----------
    source
        A list entry's or table cell's source.

    Returns
    -------
    _Atom
        The entry, the cell, or the whole item when the source names neither.
    """

    return _Atom(source.page_index, source.item, source.entry, source.row, source.cell)


def _table(table: Table | None, *, item: Item, page_index: int) -> UnitTable | None:
    """Copy a table item's rows and cells into a unit's table, spans as extracted.

    Parameters
    ----------
    table
        The item's table, or ``None``.
    item
        The item.
    page_index
        Its page (0-based).

    Returns
    -------
    UnitTable | None
        The table, or ``None`` when the item has none.
    """

    if table is None:
        return None
    return UnitTable(
        header_rows=table.header_rows,
        rows=[
            [
                UnitCell(
                    col_span=cell.col_span,
                    figures=[],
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
                    text=_optional_text(cell.text, language=item.language),
                )
                for position, cell in enumerate(cells)
            ]
            for row, cells in enumerate(table.rows)
        ],
    )


def _text(text: str, *, language: str | None) -> Text:
    """Wrap a string of the document's words, with no plain version or translation.

    Parameters
    ----------
    text
        The words as printed.
    language
        The BCP-47 tag of their language, or ``None``.

    Returns
    -------
    Text
        The text.
    """

    return Text(
        language=language,
        plain=None,
        text=text,
        translation=None,
        translation_plain=None,
    )


def _unit_atoms(unit: Unit) -> list[_Atom]:
    """List the atoms a unit holds.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    list[_Atom]
        The atoms its list entries and table cells were copied from, and each of its
        pieces whole when no entry or cell names it.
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
    atoms += [
        _Atom(piece.page_index, piece.item, None, None, None)
        for piece in unit.pieces
        if (piece.page_index, piece.item) not in named
    ]
    return atoms


@dataclass(frozen=True)
class BreakLinks:
    """The values of a break's effective verdict that assembly applies.

    Attributes
    ----------
    boxes
        Each box in two forms, as its table item's ID and its container's ID.
    containers
        Each pair of page containers, by ID, that continue across the break.
    decided
        Whether the verdict is a decision, rather than the break's kept verdict.
    earlier_page_index
        The page before the break (0-based).
    issues
        A ``verdict_not_applied`` review issue for each value assembly skips.
    markers
        The continuation markers, with the unit that holds each not yet set.
    pieces
        The continuing pieces that apply.
    repeats
        Each repeated item of a piece that applies, with the item where that piece
        starts on the later page.
    verdict
        The effective verdict.
    """

    boxes: list[tuple[str, str]]
    containers: list[tuple[str, str]]
    decided: bool
    earlier_page_index: int
    issues: list[ReviewIssue]
    markers: list[MarkerRecord]
    pieces: list[ContinuingPiece]
    repeats: list[tuple[str, str]]
    verdict: BreakVerdict


@dataclass(frozen=True)
class Chain:
    """Items the effective verdicts link across pages, in reading order.

    Attributes
    ----------
    items
        The items' IDs, in reading order.
    pages
        The pages they are on (0-based), in order.
    """

    items: list[str]
    pages: list[int]

    @property
    def unit_id(self) -> str:
        """The ID of the unit the chain joins into: ``u-`` and its first item's ID."""

        return f"u-{self.items[0]}"


def apply_verdict(
    verdict: BreakVerdict, *, decided: bool, earlier: PageFile, later: PageFile
) -> BreakLinks:
    """Keep the values of a break's effective verdict that assembly can apply.

    A value is skipped, and listed as a ``verdict_not_applied`` issue, when it names
    an item, list entry or container its page does not have, or a link to page
    furniture. A piece that is skipped takes its repeated items and markers with it.
    A box in two forms that names two tables is skipped, and one that names two
    containers links them as continuing containers.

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
    issues = container_issues + box_issues
    pieces, repeats, markers = [], [], []
    for position, piece in enumerate(verdict.pieces):
        problem = _piece_problem(piece, pages=pages, position=position)
        if problem is not None:
            issues.append(problem)
            continue
        pieces.append(piece)
        piece_repeats, repeat_issues = _repeats(piece, pages=pages, position=position)
        piece_markers, marker_issues = _markers(piece, pages=pages, position=position)
        repeats += piece_repeats
        markers += piece_markers
        issues += repeat_issues + marker_issues
    return BreakLinks(
        boxes=boxes,
        containers=containers + box_containers,
        decided=decided,
        earlier_page_index=earlier.page_index,
        issues=issues,
        markers=markers,
        pieces=pieces,
        repeats=repeats,
        verdict=verdict,
    )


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
        )


def container_ids(containers: Sequence[DocumentContainer]) -> dict[str, str]:
    """Map each page container to the document container it belongs to.

    Parameters
    ----------
    containers
        The document containers, from `merge_containers`.

    Returns
    -------
    dict[str, str]
        The document container's ID by page container ID.
    """

    return {
        piece.container: container.id
        for container in containers
        for piece in container.pieces
    }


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
    groups = _Groups()
    for link in links:
        for piece in link.pieces:
            groups.join(piece.earlier_item, piece.later_item)
        for repeated, start in link.repeats:
            groups.join(start, repeated)
        for table, container in link.boxes:
            for item in _items_inside(container, containers=containers, pages=pages):
                groups.join(table, item)

    chains = []
    for members in groups.groups():
        if len(members) < 2:  # noqa: PLR2004 - a chain links at least two items
            continue
        items = sorted(members, key=lambda item: places[item])
        chains.append(
            Chain(items=items, pages=sorted({places[item][0] for item in items}))
        )
    return sorted(chains, key=lambda chain: places[chain.items[0]])


def item_units(
    *, containers: Mapping[str, str], pages: Sequence[PageFile]
) -> list[Unit]:
    """Copy every item of every page into a unit of its own, in reading order.

    Parameters
    ----------
    containers
        The ID of each page container's document container, by page container ID,
        from `container_ids`.
    pages
        Every page's page file, in page order.

    Returns
    -------
    list[Unit]
        One unit per item, page furniture included, ordered by page and then by the
        item's place in its page's reading order. Captions are not yet linked.
    """

    return [
        _item_unit(item, containers=containers, page_index=page.page_index)
        for page in pages
        for item in page.items
    ]


def link_captions(units: Sequence[Unit], *, pages: Sequence[PageFile]) -> list[Unit]:
    """Point each caption unit at the unit that holds the item it captions.

    Parameters
    ----------
    units
        Every unit, page furniture included.
    pages
        Every page's page file.

    Returns
    -------
    list[Unit]
        The units, each with ``caption_of`` set from its first item's
        ``caption_of``, or ``None`` when no unit holds the captioned item.
    """

    items = {item.id: item for page in pages for item in page.items}
    unit_of = {piece.item: unit.id for unit in units for piece in unit.pieces}
    linked = []
    for unit in units:
        captioned = items[unit.pieces[0].item].caption_of
        caption_of = None if captioned is None else unit_of.get(captioned)
        linked.append(unit.model_copy(update={"caption_of": caption_of}))
    return linked


def merge_containers(
    *, links: Sequence[BreakLinks], pages: Sequence[PageFile]
) -> list[DocumentContainer]:
    """Merge the page containers the effective verdicts link into document containers.

    Every page container belongs to one document container, alone or with the
    containers it continues into. A document container takes its ID and label from
    its first page container, and its parent is the document container of that page
    container's parent.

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
        parent = None if first.container is None else ids.get(first.container)
        merged.append(
            DocumentContainer(
                container=None if parent == ids[first.id] else parent,
                id=ids[first.id],
                label=first.label,
                pages=sorted({found[member][0] for member in group}),
                pieces=[
                    ContainerPiece(
                        bbox=found[member][1].bbox,
                        container=member,
                        page_index=found[member][0],
                    )
                    for member in group
                ],
            )
        )
    return merged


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
        The markers in page order, each with ``unit`` set, or ``None`` when no unit
        holds its item.
    """

    unit_of = {piece.item: unit.id for unit in units for piece in unit.pieces}
    return [
        marker.model_copy(update={"unit": unit_of.get(marker.item)})
        for link in links
        for marker in link.markers
    ]
