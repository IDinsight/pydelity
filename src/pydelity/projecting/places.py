"""Places in ``document.json``, where each unit goes, and the windows sent to fill.

A place is a unit of the reading flow, or a list entry, table row or table cell
within one. A unit is named by its ID (``u-p0003-007``), a list entry by its ID
(``u-p0003-007.2``), a table row as ``<unit id>/r<row>`` and a table cell as
``<unit id>/r<row>/c<cell>``. Rows count from 0 in the table's rows, and a cell is
its position in its row's list of cells, from 0. A place's printed lines are its
printed texts with each list entry's starting with its marker and a space, when
``document.json`` records one. Quotes are checked against them.

Each unit of the reading flow goes where the most specific entry of
``schema_notes.json`` puts it (`place_units`). One request fills each window
(`make_windows`). A unit's window is that of its window entry: among the entries that
place units of its section, the one with the shortest path that holds the path of the
unit's own entry. So a part entry inside a record that its section's entry places
joins that entry's window, and one window holds the whole record, its key included.
Each unit whose own entry gives another path than its window's is sent with that
path, its node. A window too long for one request is cut into chunks at unit
boundaries.

A window's context is the headings above its units that it does not hold, and, when
its node sits inside the items of an array and none of its units sits in a section
placed at those items, the headings of the nearest such sections before and after
it. Its request gives them too, so that an answer can cite where the key of a record
holding the window's content is printed. Page furniture outside the reading flow is
never sent.

A path holds another when it equals it or is a prefix of it that ends where a pointer
segment ends, as written: ``/properties/a`` holds ``/properties/a/items``, not
``/properties/ab``. A path inside a ``$defs`` entry is held only by paths inside the
same entry.
"""

# Standard Library
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Literal

# Package Library
from pydelity.assembling.schemas import (
    DocumentContainer,
    DocumentFile,
    Source,
    Text,
    Unit,
    UnitEntry,
    UnitField,
    UnitTable,
)
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.proposing.validators import schema_nodes

# The ID of the entry, and of the window, for the text before the first heading.
_BEFORE_FIRST_HEADING = "before_first_heading"

# The start of the JSON Pointer of every ``$defs`` entry.
_DEFS = "/$defs/"

# The end of the JSON Pointer of an array's ``items`` node.
_ITEMS = "/items"

# What happened to a unit of the reading flow: its entry places it at a schema node,
# its entry leaves it out, no entry places it, or its entry names a path that is no
# node of the domain schema. Only placed units are sent to be filled.
type PlacementOutcome = Literal["placed", "left_out", "not_placed", "unknown_path"]

# The most printed characters a window holds before it is cut into chunks. A unit
# longer than this is a chunk by itself.
WINDOW_CHARS = 60_000


@dataclass(frozen=True)
class _Entry:
    """An entry of the notes that places units.

    Attributes
    ----------
    heading_path
        The printed headings of the entry's section, from the top level of the
        outline down; empty before the first heading or when the notes give none.
    id
        ``section:<heading unit id>``, ``part:<unit or box id>`` or
        ``before_first_heading``.
    path
        The JSON Pointer of the schema node the entry fills, or ``None`` when it
        leaves its content out.
    reason
        Why the entry leaves its content out, or ``None``.
    """

    heading_path: tuple[str, ...]
    id: str
    path: str | None
    reason: str | None


@dataclass(frozen=True)
class Place:
    """A place in ``document.json``: a unit, or a list entry, table row or cell in one.

    Attributes
    ----------
    id
        The place's reference, such as ``u-p0003-007``, ``u-p0003-007.2``,
        ``u-p0003-007/r2`` or ``u-p0003-007/r2/c1``.
    lines
        Its printed lines: the text of each of ``texts``, in order, a list entry's
        starting with its marker and a space when ``document.json`` records one.
    pages
        The pages the place is printed on (0-based), in order. A list entry or cell
        gives its sources' pages, and a row its cells', each falling back to its
        unit's pages when it has no source.
    position
        Its place in reading order: the unit's index in ``document.units``, then the
        entry's or row's index, then the cell's. A unit sorts before its parts.
    texts
        Its printed texts, in order: a text, code or formula unit's text, a list's
        entry texts, a table's cell texts row by row, a row's cell texts, a cell's or
        entry's text, the text inside a figure (never its description), or a form
        field's prompt, value and options. Empty texts are left out.
    within
        The places that hold it, outermost first: its unit, and for a cell, its row
        too; empty for a unit.
    """

    id: str
    lines: tuple[str, ...]
    pages: tuple[int, ...]
    position: tuple[int, ...]
    texts: tuple[Text, ...]
    within: tuple[str, ...]

    @property
    def chars(self) -> int:
        """How many printed characters the place holds, its line breaks left out."""

        return sum(len(text.text) for text in self.texts)

    @property
    def text(self) -> str:
        """The place's printed texts as printed, joined by line breaks."""

        return "\n".join(text.text for text in self.texts)


@dataclass(frozen=True)
class Placement:
    """Where one unit of the reading flow goes.

    Attributes
    ----------
    entry
        The ID of the entry that applies to the unit: ``section:<heading unit id>``,
        ``part:<unit or box id>`` or ``before_first_heading``; ``None`` when none
        does.
    outcome
        What happened to the unit.
    path
        The JSON Pointer the entry gives, for a unit placed or one whose entry names
        no schema node; else ``None``.
    reason
        Why the entry leaves the unit out, for a unit left out; else ``None``.
    section
        The heading unit of the section the unit belongs to: its own ID for a
        heading unit, else the last ID of its ``section_path``; ``None`` before the
        first heading.
    unit
        The unit's ID.
    """

    entry: str | None
    outcome: PlacementOutcome
    path: str | None
    reason: str | None
    section: str | None
    unit: str


@dataclass(frozen=True)
class Window:
    """The units one entry places, or one chunk of them, which one request fills.

    Attributes
    ----------
    chars
        How many printed characters the window's units hold.
    chunk
        Which chunk of its entry's units the window is, from 1.
    chunks
        How many chunks its entry's units are cut into: 1 when they are not cut.
    context
        The heading units the window's request gives besides its units, in reading
        order, so that the model can cite the places their keys come from: those
        above the window's units that are not in it, and those of the records
        around it in an array whose items hold its node.
    entry
        The ID of the window entry, which gathers the window's units.
    heading_path
        The printed headings of the window entry's section, from the top level of
        the outline down; empty before the first heading.
    id
        The window's ID: the window entry's ID, followed by ``#<chunk>`` when the
        units are cut into chunks, such as ``section:u-p0004-001#2``.
    nodes
        The JSON Pointer of the schema node each unit's own entry gives, for each
        unit of the window whose node differs from ``path``, by unit ID.
    path
        The JSON Pointer of the schema node the window fills, ``""`` for the root.
    units
        The window's units, in reading order.
    """

    chars: int
    chunk: int
    chunks: int
    context: tuple[str, ...]
    entry: str
    heading_path: tuple[str, ...]
    id: str
    nodes: dict[str, str]
    path: str
    units: tuple[str, ...]


def _box_entry(
    unit: Unit, *, boxes: dict[str, DocumentContainer], entries: dict[str, _Entry]
) -> _Entry | None:
    """Find the entry of the innermost box holding a unit that has one.

    Parameters
    ----------
    unit
        The unit.
    boxes
        The document's boxes, by ID.
    entries
        The notes' entries, by ID.

    Returns
    -------
    _Entry | None
        The entry of the first box with an entry in ``parts``, walking from the
        unit's box to the box holding it and so on, or ``None``. The walk stops at a
        box seen before.
    """

    seen: set[str] = set()
    box_id = unit.container
    while box_id is not None and box_id not in seen:
        seen.add(box_id)
        entry = entries.get(f"part:{box_id}")
        if entry is not None:
            return entry
        box = boxes.get(box_id)
        box_id = None if box is None else box.container
    return None


def _chunks(unit_ids: Sequence[str], *, sizes: dict[str, int]) -> list[list[str]]:
    """Cut a window's units into chunks of at most `WINDOW_CHARS` printed characters.

    Parameters
    ----------
    unit_ids
        The window's units, in reading order.
    sizes
        The printed characters of each unit, by ID.

    Returns
    -------
    list[list[str]]
        Consecutive chunks of units. A unit longer than `WINDOW_CHARS` is a chunk by
        itself, and no unit is split. A window within the limit is one chunk.

    Examples
    --------
    >>> _chunks(["a", "b", "c"], sizes={"a": 40_000, "b": 30_000, "c": 10_000})
    [['a'], ['b', 'c']]
    """

    chunks: list[list[str]] = []
    size = 0
    for unit_id in unit_ids:
        unit_size = sizes[unit_id]
        if chunks and size + unit_size <= WINDOW_CHARS:
            chunks[-1].append(unit_id)
            size += unit_size
        else:
            chunks.append([unit_id])
            size = unit_size
    return chunks


def _context(  # noqa: PLR0913 - each fact the context is found from
    unit_ids: Sequence[str],
    *,
    nodes: set[str],
    path: str,
    placements: dict[str, Placement],
    positions: dict[str, int],
    sections: dict[str, str],
    units: dict[str, Unit],
) -> tuple[str, ...]:
    """List the heading units a window's request gives besides its units.

    Parameters
    ----------
    unit_ids
        The window's units, in reading order.
    nodes
        The JSON Pointers of the domain schema's nodes.
    path
        The JSON Pointer of the schema node the window fills.
    placements
        Where each unit of the reading flow goes, by unit ID.
    positions
        Each unit of the reading flow's index in ``document.units``, by ID.
    sections
        The path each section's entry gives, by the section's heading unit, for the
        heading units in the reading flow whose entry gives one.
    units
        The units of the reading flow, by ID.

    Returns
    -------
    tuple[str, ...]
        In reading order and with no unit of the window: the heading units named in
        the units' ``section_path``s that are in the reading flow, and for each array
        whose items hold ``path`` when no section a unit of the window belongs to is
        placed at exactly those items, the heading unit of the nearest section placed
        there before the window's first unit and of the nearest one after its last
        unit.
    """

    headings = {
        heading
        for unit_id in unit_ids
        for heading in units[unit_id].section_path
        if heading in positions
    }
    held = {
        sections[heading]
        for unit_id in unit_ids
        for heading in (*units[unit_id].section_path, placements[unit_id].section)
        if heading in sections
    }
    for items in _items_paths(path, nodes=nodes):
        if items not in held:
            headings.update(
                _nearest_records(
                    items,
                    first=positions[unit_ids[0]],
                    last=positions[unit_ids[-1]],
                    positions=positions,
                    sections=sections,
                )
            )
    inside = set(unit_ids)
    return tuple(
        sorted(
            (heading for heading in headings if heading not in inside),
            key=positions.__getitem__,
        )
    )


def _defs_entry(path: str) -> str | None:
    """Give the ``$defs`` entry a JSON Pointer lies inside.

    Parameters
    ----------
    path
        The JSON Pointer.

    Returns
    -------
    str | None
        The entry's own pointer, such as ``/$defs/Topic``, or ``None`` when the path
        is not inside a ``$defs`` entry.

    Examples
    --------
    >>> _defs_entry("/$defs/Topic/properties/name")
    '/$defs/Topic'
    >>> _defs_entry("/properties/topics") is None
    True
    """

    if not path.startswith(_DEFS):
        return None
    name, _, _ = path.removeprefix(_DEFS).partition("/")
    return f"{_DEFS}{name}"


def _entries(notes: SchemaNotesFile) -> dict[str, _Entry]:
    """Collect the notes' entries by ID, the first one counting when an ID repeats.

    Parameters
    ----------
    notes
        The contents of ``schema_notes.json``.

    Returns
    -------
    dict[str, _Entry]
        Each section's entry as ``section:<heading unit id>``, each unit's or box's
        as ``part:<id>``, and the text before the first heading's as
        ``before_first_heading`` when the notes give one.
    """

    entries: dict[str, _Entry] = {}
    for section in notes.sections:
        entry_id = f"section:{section.unit}"
        entries.setdefault(
            entry_id,
            _Entry(
                heading_path=tuple(section.heading_path),
                id=entry_id,
                path=section.path,
                reason=section.reason,
            ),
        )
    for part in notes.parts:
        entry_id = f"part:{part.id}"
        entries.setdefault(
            entry_id,
            _Entry(
                heading_path=tuple(part.heading_path or ()),
                id=entry_id,
                path=part.path,
                reason=None,
            ),
        )
    before = notes.before_first_heading
    if before is not None:
        entries[_BEFORE_FIRST_HEADING] = _Entry(
            heading_path=(),
            id=_BEFORE_FIRST_HEADING,
            path=before.path,
            reason=before.reason,
        )
    return entries


def _entry_line(entry: UnitEntry) -> str:
    """Write a list entry's printed line.

    Parameters
    ----------
    entry
        The list entry.

    Returns
    -------
    str
        Its text, after its marker and a space when ``document.json`` records one.
    """

    marker = (entry.marker or "").strip()
    return f"{marker} {entry.text.text}" if marker else entry.text.text


def _field_texts(field: UnitField) -> list[Text]:
    """List a form field's printed texts.

    Parameters
    ----------
    field
        The field.

    Returns
    -------
    list[Text]
        Its prompt, its value and its options, in that order, leaving out what it
        does not have.
    """

    texts = [text for text in (field.prompt, field.value) if text is not None]
    return [*texts, *field.options]


def _holds(outer: str, inner: str) -> bool:
    """Tell whether one JSON Pointer holds another, as the module docstring says.

    Parameters
    ----------
    outer
        The pointer that may hold the other.
    inner
        The pointer that may be held.

    Returns
    -------
    bool
        Whether ``inner`` equals ``outer`` or lies inside it, ending a pointer segment
        where ``outer`` ends, and lies inside the same ``$defs`` entry when it lies
        inside one.

    Examples
    --------
    >>> _holds("/properties/a", "/properties/a/items/properties/b")
    True
    >>> _holds("/properties/a", "/properties/ab")
    False
    >>> _holds("", "/$defs/Topic/properties/name")
    False
    """

    if outer == inner:
        return True
    if not inner.startswith(f"{outer}/"):
        return False
    entry = _defs_entry(inner)
    return entry is None or _defs_entry(outer) == entry


def _items_paths(path: str, *, nodes: set[str]) -> list[str]:
    """List the ``items`` nodes of arrays that hold a schema node, outermost first.

    Parameters
    ----------
    path
        The schema node's JSON Pointer.
    nodes
        The JSON Pointers of the domain schema's nodes.

    Returns
    -------
    list[str]
        Each prefix of ``path``, ``path`` included, that ends where a pointer segment
        ends, ends in ``/items``, and is the ``items`` node of an array node, not a
        property named ``items``.

    Examples
    --------
    >>> nodes = {"", "/properties/a", "/properties/a/items",
    ...          "/properties/a/items/properties/b"}
    >>> _items_paths("/properties/a/items/properties/b", nodes=nodes)
    ['/properties/a/items']
    """

    ends = [index for index, character in enumerate(path) if character == "/"]
    prefixes = [path[:index] for index in ends[1:]] + [path]
    return [
        prefix
        for prefix in prefixes
        if prefix.endswith(_ITEMS)
        and prefix in nodes
        and prefix.removesuffix(_ITEMS) in nodes
    ]


def _nearest_records(
    items: str,
    *,
    first: int,
    last: int,
    positions: dict[str, int],
    sections: dict[str, str],
) -> list[str]:
    """Find the nearest sections placed at an array's items around a window.

    Parameters
    ----------
    items
        The JSON Pointer of the array's ``items`` node.
    first
        The index in ``document.units`` of the window's first unit.
    last
        The index in ``document.units`` of the window's last unit.
    positions
        Each unit of the reading flow's index in ``document.units``, by ID.
    sections
        The path each section's entry gives, by the section's heading unit, for the
        heading units in the reading flow.

    Returns
    -------
    list[str]
        The heading unit of the nearest section placed at ``items`` that comes
        before the window, and of the nearest one that comes after it, when there
        are such sections.

    Examples
    --------
    >>> _nearest_records(
    ...     "/items",
    ...     first=3,
    ...     last=4,
    ...     positions={"h1": 0, "h2": 2, "h3": 6, "h4": 9},
    ...     sections={"h1": "/items", "h2": "/items", "h3": "/items", "h4": "/items"},
    ... )
    ['h2', 'h3']
    """

    records = sorted(
        (heading for heading, placed in sections.items() if placed == items),
        key=positions.__getitem__,
    )
    before = [heading for heading in records if positions[heading] < first]
    after = [heading for heading in records if positions[heading] > last]
    return before[-1:] + after[:1]


def _outcome(entry: _Entry | None, *, nodes: set[str]) -> PlacementOutcome:
    """Say what an entry does with a unit.

    Parameters
    ----------
    entry
        The most specific entry for the unit, or ``None`` when none applies.
    nodes
        The JSON Pointers of the domain schema's nodes.

    Returns
    -------
    PlacementOutcome
        ``not_placed`` with no entry, ``left_out`` when the entry gives no path,
        ``placed`` when its path names a schema node, else ``unknown_path``.
    """

    if entry is None:
        return "not_placed"
    if entry.path is None:
        return "left_out"
    if entry.path in nodes:
        return "placed"
    return "unknown_path"


def _own_entry(section: str | None) -> str:
    """Give the ID of a section's own entry.

    Parameters
    ----------
    section
        The section's heading unit, or ``None`` for the text before the first
        heading.

    Returns
    -------
    str
        ``section:<heading unit id>``, or ``before_first_heading``.

    Examples
    --------
    >>> _own_entry("u-p0004-001")
    'section:u-p0004-001'
    >>> _own_entry(None)
    'before_first_heading'
    """

    return _BEFORE_FIRST_HEADING if section is None else f"section:{section}"


def _pages(sources: Iterable[Source], *, fallback: tuple[int, ...]) -> tuple[int, ...]:
    """Give the pages that page content was copied from.

    Parameters
    ----------
    sources
        The page content's sources.
    fallback
        The pages to give when there is no source, those of the enclosing place.

    Returns
    -------
    tuple[int, ...]
        The sources' pages (0-based), in order, each once, or ``fallback``.
    """

    pages = tuple(sorted({source.page_index for source in sources}))
    return pages or fallback


def _section(unit: Unit, *, headings: set[str]) -> str | None:
    """Give the heading unit of the section a unit belongs to.

    Parameters
    ----------
    unit
        The unit.
    headings
        The heading units of the outline's sections.

    Returns
    -------
    str | None
        The unit's own ID for a section's heading unit, else the last ID of its
        ``section_path``, or ``None`` before the first heading.
    """

    if unit.id in headings:
        return unit.id
    return unit.section_path[-1] if unit.section_path else None


def _table_places(table: UnitTable, *, index: int, unit: Unit) -> list[Place]:
    """List a table unit's rows and cells as places.

    Parameters
    ----------
    table
        The unit's table.
    index
        The unit's index in ``document.units``.
    unit
        The unit.

    Returns
    -------
    list[Place]
        Each row, followed by its cells, from the top row down.
    """

    unit_pages = tuple(unit.pages)
    places: list[Place] = []
    for row_index, row in enumerate(table.rows):
        row_id = f"{unit.id}/r{row_index}"
        texts = tuple(cell.text for cell in row if cell.text is not None)
        places.append(
            Place(
                id=row_id,
                lines=tuple(text.text for text in texts),
                pages=_pages(
                    (source for cell in row for source in cell.sources),
                    fallback=unit_pages,
                ),
                position=(index, row_index),
                texts=texts,
                within=(unit.id,),
            )
        )
        places.extend(
            Place(
                id=f"{row_id}/c{cell_index}",
                lines=() if cell.text is None else (cell.text.text,),
                pages=_pages(cell.sources, fallback=unit_pages),
                position=(index, row_index, cell_index),
                texts=() if cell.text is None else (cell.text,),
                within=(unit.id, row_id),
            )
            for cell_index, cell in enumerate(row)
        )
    return places


def _unit_entry(
    unit: Unit,
    *,
    boxes: dict[str, DocumentContainer],
    entries: dict[str, _Entry],
    headings: set[str],
) -> _Entry | None:
    """Find the most specific entry for a unit of the reading flow.

    Parameters
    ----------
    unit
        The unit.
    boxes
        The document's boxes, by ID.
    entries
        The notes' entries, by ID.
    headings
        The heading units of the outline's sections.

    Returns
    -------
    _Entry | None
        For a section's heading unit, its section's entry. Otherwise the unit's own
        entry in ``parts``, else the entry of the innermost box holding it that has
        one, else its section's entry, the last ID of its ``section_path``, else,
        with an empty ``section_path``, the entry for the text before the first
        heading. ``None`` when that entry is missing.
    """

    if unit.id in headings:
        return entries.get(f"section:{unit.id}")
    own = entries.get(f"part:{unit.id}")
    if own is not None:
        return own
    box = _box_entry(unit, boxes=boxes, entries=entries)
    if box is not None:
        return box
    if unit.section_path:
        return entries.get(f"section:{unit.section_path[-1]}")
    return entries.get(_BEFORE_FIRST_HEADING)


def _unit_lines(unit: Unit) -> tuple[str, ...]:
    """Give a unit's printed lines.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    tuple[str, ...]
        The text of each of `printed_texts`, in order, each list entry's starting
        with its marker and a space when ``document.json`` records one.
    """

    head = () if unit.text is None else (unit.text.text,)
    entries = tuple(_entry_line(entry) for entry in unit.entries or ())
    # `printed_texts` gives the unit's text and its entries' first, then the rest.
    rest = printed_texts(unit)[len(head) + len(entries) :]
    return (*head, *entries, *(text.text for text in rest))


def _window_entries(
    placements: Sequence[Placement],
    *,
    entries: dict[str, _Entry],
    nodes: set[str],
    positions: dict[str, int],
) -> dict[str, str]:
    """Find each placed unit's window entry.

    Parameters
    ----------
    placements
        Where each unit of the reading flow goes, in reading order.
    entries
        The notes' entries, by ID.
    nodes
        The JSON Pointers of the domain schema's nodes.
    positions
        Each unit of the reading flow's index in ``document.units``, by ID.

    Returns
    -------
    dict[str, str]
        The window entry's ID, by unit ID, for each placed unit. The candidates are
        the entries that place units of the unit's section, and the section's own
        entry, or the entry for the text before the first heading, when its path
        names a schema node. The window entry is the candidate with the shortest
        path that holds the path of the unit's own entry. On a tie it is the
        section's own entry, else the entry whose first unit comes first.
    """

    first_units: dict[str, int] = {}
    candidates: dict[str | None, set[str]] = {}
    for placement in placements:
        if placement.outcome == "placed" and placement.entry is not None:
            first_units.setdefault(placement.entry, positions[placement.unit])
            candidates.setdefault(placement.section, set()).add(placement.entry)
    for section, found in candidates.items():
        own = _own_entry(section)
        if own in entries and entries[own].path in nodes:
            found.add(own)

    chosen: dict[str, str] = {}
    for placement in placements:
        if placement.outcome != "placed" or placement.path is None:
            continue
        own = _own_entry(placement.section)
        ranked = (
            (
                len(entries[entry_id].path or ""),
                entry_id != own,
                first_units.get(entry_id, -1),
                entry_id,
            )
            for entry_id in candidates[placement.section]
            if _holds(entries[entry_id].path or "", placement.path)
        )
        chosen[placement.unit] = min(ranked)[-1]
    return chosen


def document_places(document: DocumentFile) -> dict[str, Place]:
    """List every place in ``document.json``'s reading flow.

    Parameters
    ----------
    document
        The contents of ``document.json``.

    Returns
    -------
    dict[str, Place]
        Each unit of the reading flow, then its list entries or its table's rows and
        cells, by reference, in reading order.
    """

    places: dict[str, Place] = {}
    for index, unit in enumerate(document.units):
        found = [
            Place(
                id=unit.id,
                lines=_unit_lines(unit),
                pages=tuple(unit.pages),
                position=(index,),
                texts=tuple(printed_texts(unit)),
                within=(),
            ),
            *(
                Place(
                    id=entry.id,
                    lines=(_entry_line(entry),),
                    pages=_pages(entry.sources, fallback=tuple(unit.pages)),
                    position=(index, entry_index),
                    texts=(entry.text,),
                    within=(unit.id,),
                )
                for entry_index, entry in enumerate(unit.entries or ())
            ),
        ]
        if unit.table is not None:
            found.extend(_table_places(unit.table, index=index, unit=unit))
        places.update((place.id, place) for place in found)
    return places


def make_windows(
    document: DocumentFile, *, notes: SchemaNotesFile, placements: Sequence[Placement]
) -> list[Window]:
    """Group the placed units into windows by window entry, cut into chunks as needed.

    Parameters
    ----------
    document
        The contents of ``document.json``.
    notes
        The contents of ``schema_notes.json``.
    placements
        Where each unit of the reading flow goes, as `place_units` gives it.

    Returns
    -------
    list[Window]
        The windows, ordered by their first unit's place in reading order.
    """

    entries = _entries(notes)
    nodes = {pointer for pointer, _ in schema_nodes(notes.domain_schema)}
    units = {unit.id: unit for unit in document.units}
    positions = {unit.id: index for index, unit in enumerate(document.units)}
    sizes = {
        unit.id: sum(len(text.text) for text in printed_texts(unit))
        for unit in document.units
    }
    by_unit = {placement.unit: placement for placement in placements}
    sections = {
        heading: entry.path
        for heading in positions
        if (entry := entries.get(f"section:{heading}")) is not None
        and entry.path is not None
    }
    grouped: dict[str, list[str]] = {}
    for unit_id, entry_id in _window_entries(
        placements, entries=entries, nodes=nodes, positions=positions
    ).items():
        grouped.setdefault(entry_id, []).append(unit_id)

    windows: list[Window] = []
    for entry_id, unit_ids in grouped.items():
        entry = entries[entry_id]
        path = entry.path or ""
        chunks = _chunks(unit_ids, sizes=sizes)
        windows.extend(
            Window(
                chars=sum(sizes[unit_id] for unit_id in chunk),
                chunk=number,
                chunks=len(chunks),
                context=_context(
                    chunk,
                    nodes=nodes,
                    path=path,
                    placements=by_unit,
                    positions=positions,
                    sections=sections,
                    units=units,
                ),
                entry=entry_id,
                heading_path=entry.heading_path,
                id=entry_id if len(chunks) == 1 else f"{entry_id}#{number}",
                nodes={
                    unit_id: node
                    for unit_id in chunk
                    if (node := by_unit[unit_id].path or path) != path
                },
                path=path,
                units=tuple(chunk),
            )
            for number, chunk in enumerate(chunks, start=1)
        )
    return sorted(windows, key=lambda window: positions[window.units[0]])


def place_units(document: DocumentFile, *, notes: SchemaNotesFile) -> list[Placement]:
    """Find where each unit of the reading flow goes, by the notes' entries.

    A section's heading unit goes with its section. Any other unit goes where its own
    entry in ``parts`` puts it, else where the entry of the innermost box holding it
    puts it, else where its section's entry puts it, else, before the first heading,
    where the entry for that text puts it. When the notes give a section, unit or
    box twice, the first entry counts. An entry that names no schema node does not
    stop the run.

    Parameters
    ----------
    document
        The contents of ``document.json``.
    notes
        The contents of ``schema_notes.json``.

    Returns
    -------
    list[Placement]
        One placement per unit of the reading flow, in reading order.
    """

    entries = _entries(notes)
    boxes = {box.id: box for box in document.containers}
    headings = {node.unit for node in document.outline.nodes}
    nodes = {pointer for pointer, _ in schema_nodes(notes.domain_schema)}

    placements: list[Placement] = []
    for unit in document.units:
        entry = _unit_entry(unit, boxes=boxes, entries=entries, headings=headings)
        outcome = _outcome(entry, nodes=nodes)
        placements.append(
            Placement(
                entry=None if entry is None else entry.id,
                outcome=outcome,
                path=None if entry is None else entry.path,
                reason=entry.reason if entry and outcome == "left_out" else None,
                section=_section(unit, headings=headings),
                unit=unit.id,
            )
        )
    return placements


def printed_texts(unit: Unit) -> list[Text]:
    """List the printed texts a unit holds, in order.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    list[Text]
        A text, code or formula unit's text, a list's entry texts, a table's cell
        texts row by row, the text inside a figure, or a form field's prompt, value
        and options. A figure's description and a formula's LaTeX are not printed
        and are left out, and so are empty texts and cells.
    """

    texts: list[Text] = []
    if unit.text is not None:
        texts.append(unit.text)
    if unit.entries is not None:
        texts.extend(entry.text for entry in unit.entries)
    if unit.table is not None:
        texts.extend(
            cell.text
            for row in unit.table.rows
            for cell in row
            if cell.text is not None
        )
    if unit.figure is not None and unit.figure.text is not None:
        texts.append(unit.figure.text)
    if unit.field is not None:
        texts.extend(_field_texts(unit.field))
    return texts
