"""Places in ``document.json``, where each unit goes, and the windows sent to fill.

A place is a unit of the reading flow or of the page furniture, or a list entry,
table row or table cell within one. A unit is named by its ID (``u-p0003-007``), a
list entry by its ID (``u-p0003-007.2``), a table row as ``<unit id>/r<row>`` and a
table cell as ``<unit id>/r<row>/c<cell>``. Rows count from 0 in the table's rows,
and a cell is its position in its row's list of cells, from 0. A place's printed
lines are its printed texts with each list entry's starting with its marker and a
space, when ``document.json`` records one. Quotes are checked against them. A unit of
page furniture sorts just before the first unit of the reading flow printed on its
first page or a later one, so a page's header sorts at the start of that page's
content.

Each unit of the reading flow goes where the most specific entry of
``schema_notes.json`` puts it (`place_units`). A unit of page furniture is sent only
when its own entry or the entry of a box holding it puts it at a schema node, and
only once for each printed text at each node (`place_furniture`). Its section is
where its page broke, not what it labels, so its section's entry does not place it.
One request fills each window (`make_windows`). A unit's window is that of its window
entry: among the entries that place units of its section, the one with the shortest
path that holds the path of the unit's own entry. So a part entry inside a record
that its section's entry places joins that entry's window, and one window holds the
whole record, its key included. Each unit whose own entry gives another path than its
window's is sent with that path, its node. A window too long for one request is cut
into chunks at unit boundaries.

A window's context is what its request gives besides its units, so that an answer can
cite where a value or the key of a record holding the window's content is printed:

- the headings above its units that it does not hold;
- the headings of the nearest records before and after it in each array whose items
  hold its node, when none of its units belongs to a record section of that array,
  and always for an array whose items are told apart by key fields;
- the page furniture printed on its units' pages.

A node inside a ``$defs`` entry is inside the items of each array whose items lead to
that entry through ``$ref``. An array's record sections are the sections placed at its
``items`` node or at a node that node leads to through ``$ref``, or through an
``anyOf`` choice and its own ``$ref`` chain. Their heading units are the array's
record headings. A window's record headings, for each array whose items hold its
node, are those of the array that are in the window's context. A record above the
window's node cites one of them, so that it joins the record it belongs to.

A path holds another when it equals it or is a prefix of it that ends where a pointer
segment ends, as written: ``/properties/a`` holds ``/properties/a/items``, not
``/properties/ab``. A path inside a ``$defs`` entry is held only by paths inside the
same entry.
"""

# Standard Library
import bisect
import re
import unicodedata

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

# Third Party Library
from pydantic import JsonValue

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
from pydelity.proposing.validators import ref_pointer, ref_target, schema_nodes
from pydelity.surveying.schemas import ItemRole

# A schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

# The ID of the entry, and of the window, for the text before the first heading.
_BEFORE_FIRST_HEADING = "before_first_heading"

# The start of the JSON Pointer of every ``$defs`` entry.
_DEFS = "/$defs/"

# The second number of a unit's position: page furniture sorts before the unit of
# the reading flow it is placed by.
_FLOW_RANK = 1
_FURNITURE_RANK = 0

# The end of the JSON Pointer of an array's ``items`` node.
_ITEMS = "/items"

# Each run of whitespace, which the whitespace-free form drops.
_WHITESPACE = re.compile(r"\s+")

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
class _Layout:
    """What finding a window's context needs about the whole document.

    Attributes
    ----------
    flow
        The units of the reading flow, by ID.
    furniture
        The units of page furniture, in ``document.furniture`` order.
    keyed
        The ``items`` nodes of the arrays whose items are told apart by key fields:
        each array node whose ``x-key`` names fields.
    placements
        Where each unit sent goes, by unit ID.
    positions
        Each unit's place in reading order, by ID, from `unit_positions`.
    records
        Each array's record headings, the heading units of its record sections, in
        reading order, by the JSON Pointer of the array's ``items`` node, from
        `_record_headings`.
    units
        Every unit, page furniture included, by ID.
    """

    flow: Mapping[str, Unit]
    furniture: Sequence[Unit]
    keyed: frozenset[str]
    placements: Mapping[str, "Placement"]
    positions: Mapping[str, tuple[int, ...]]
    records: Mapping[str, Sequence[str]]
    units: Mapping[str, Unit]


@dataclass(frozen=True)
class Place:
    """A place in ``document.json``: a unit, or a list entry, table row or cell in one.

    Attributes
    ----------
    furniture
        Whether it is a unit of page furniture or inside one.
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
        Its place in reading order: its unit's position from `unit_positions`, then
        the entry's or row's index, then the cell's. A unit sorts before its parts.
    texts
        Its printed texts, in order: a text, code or formula unit's text, a list's
        entry texts, a table's cell texts row by row, a row's cell texts, a cell's or
        entry's text, the text inside a figure (never its description), or a form
        field's prompt, value and options. Empty texts are left out.
    within
        The places that hold it, outermost first: its unit, and for a cell, its row
        too; empty for a unit.
    """

    furniture: bool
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
    """Where one unit of the reading flow or of the page furniture goes.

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
        The units the window's request gives besides its units, so that the model
        can cite the places values and keys come from. First the heading units, in
        reading order: those above the window's units that are not in it, and those
        of the records around it in an array whose items hold its node. Then the
        page furniture printed on the window's units' pages, in
        ``document.furniture`` order.
    entry
        The ID of the window entry, which gathers the window's units.
    entry_units
        Every unit the window entry gathers, in reading order, those of the other
        chunks included.
    heading_path
        The printed headings of the window entry's section, from the top level of
        the outline down; empty before the first heading.
    headings
        The window's units whose role is ``heading``, in reading order. The record
        that holds the window's node may take a copy or a quote of one of them.
    id
        The window's ID: the window entry's ID, followed by ``#<chunk>`` when the
        units are cut into chunks, such as ``section:u-p0004-001#2``.
    nodes
        The JSON Pointer of the schema node each unit's own entry gives, for each
        unit of the window whose node differs from ``path``, by unit ID.
    path
        The JSON Pointer of the schema node the window fills, ``""`` for the root.
    record_headings
        For each array whose items hold the window's node and that has record
        headings in ``context``, those headings in reading order, by the JSON Pointer
        of the array's ``items`` node. A record above the window's node that is an
        item of such an array cites one of them.
    units
        The window's units, in reading order.
    """

    chars: int
    chunk: int
    chunks: int
    context: tuple[str, ...]
    entry: str
    entry_units: tuple[str, ...]
    heading_path: tuple[str, ...]
    headings: tuple[str, ...]
    id: str
    nodes: dict[str, str]
    path: str
    record_headings: dict[str, tuple[str, ...]]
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


def _context(
    unit_ids: Sequence[str], *, holding: Sequence[str], layout: _Layout
) -> tuple[str, ...]:
    """List the units a window's request gives besides its units.

    Parameters
    ----------
    unit_ids
        The window's units, in reading order.
    holding
        The ``items`` nodes of the arrays whose items hold the window's node, from
        `_holding_items`.
    layout
        What finding the context needs about the whole document.

    Returns
    -------
    tuple[str, ...]
        With no unit of the window, first, in reading order, the heading units named
        in the units' ``section_path``s that are in the reading flow, and for each
        array in ``holding``, the heading unit of the nearest of its record sections
        before the window's first unit and of the nearest one after its last unit.
        The array's headings are given when no section a unit of the window belongs
        to is one of its record sections, and always for an array whose items are
        told apart by key fields. Then each unit of page furniture printed on a page
        of the window's units, in ``document.furniture`` order.
    """

    inside = set(unit_ids)
    units = layout.units
    headings = {
        heading
        for unit_id in unit_ids
        for heading in units[unit_id].section_path
        if heading in layout.flow
    }
    belongs = {
        heading
        for unit_id in unit_ids
        for heading in (
            *units[unit_id].section_path,
            layout.placements[unit_id].section,
        )
        if heading is not None
    }
    first, last = layout.positions[unit_ids[0]], layout.positions[unit_ids[-1]]
    for items in holding:
        records = layout.records.get(items, ())
        if items in layout.keyed or belongs.isdisjoint(records):
            headings.update(
                _nearest_records(
                    records, first=first, last=last, positions=layout.positions
                )
            )

    pages = {page for unit_id in unit_ids for page in units[unit_id].pages}
    furniture = (
        unit.id
        for unit in layout.furniture
        if unit.id not in inside and not pages.isdisjoint(unit.pages)
    )
    return (
        *sorted(
            (heading for heading in headings if heading not in inside),
            key=layout.positions.__getitem__,
        ),
        *furniture,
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


def _defs_items(schema: _Node) -> dict[str, list[str]]:
    """Find the ``items`` nodes that lead to each ``$defs`` entry.

    Parameters
    ----------
    schema
        The domain schema in use.

    Returns
    -------
    dict[str, list[str]]
        For each ``$defs`` entry's JSON Pointer, the ``items`` nodes of arrays whose
        ``$ref`` chain, or the chain of an ``anyOf`` choice along it, leads to the
        entry, in document order.

    Examples
    --------
    >>> schema = {
    ...     "type": "object",
    ...     "properties": {
    ...         "lessons": {"type": "array", "items": {"$ref": "#/$defs/lesson"}},
    ...     },
    ...     "$defs": {"lesson": {"type": "object"}},
    ... }
    >>> _defs_items(schema)
    {'/$defs/lesson': ['/properties/lessons/items']}
    """

    nodes = dict(schema_nodes(schema))
    found: dict[str, list[str]] = {}
    for pointer, node in nodes.items():
        if pointer.endswith(_ITEMS) and pointer.removesuffix(_ITEMS) in nodes:
            for entry in _ref_entries(node, schema=schema):
                found.setdefault(entry, []).append(pointer)
    return found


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


def _holding_items(
    path: str,
    *,
    defs_items: Mapping[str, Sequence[str]],
    nodes: set[str],
    seen: frozenset[str],
) -> list[str]:
    """List the ``items`` nodes of the arrays whose items hold a schema node.

    Parameters
    ----------
    path
        The schema node's JSON Pointer.
    defs_items
        The ``items`` nodes that lead to each ``$defs`` entry, from `_defs_items`.
    nodes
        The JSON Pointers of the domain schema's nodes.
    seen
        The ``$defs`` entries already followed.

    Returns
    -------
    list[str]
        Each ``items`` node that is a prefix of ``path``, from `_items_paths`. When
        ``path`` lies inside a ``$defs`` entry not in ``seen``, also each ``items``
        node that leads to that entry and the ``items`` nodes that hold it in turn.
        Each node once.

    Examples
    --------
    >>> nodes = {"", "/properties/lessons", "/properties/lessons/items",
    ...          "/$defs/lesson", "/$defs/lesson/properties/contents"}
    >>> _holding_items(
    ...     "/$defs/lesson/properties/contents",
    ...     defs_items={"/$defs/lesson": ["/properties/lessons/items"]},
    ...     nodes=nodes,
    ...     seen=frozenset(),
    ... )
    ['/properties/lessons/items']
    """

    found = dict.fromkeys(_items_paths(path, nodes=nodes))
    entry = _defs_entry(path)
    if entry is None or entry in seen:
        return list(found)
    for items in defs_items.get(entry, ()):
        found.update(
            dict.fromkeys(
                _holding_items(
                    items, defs_items=defs_items, nodes=nodes, seen=seen | {entry}
                )
            )
        )
    return list(found)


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


def _keyed_items(schema: _Node) -> frozenset[str]:
    """List the ``items`` nodes of the arrays whose items are told apart by key fields.

    Parameters
    ----------
    schema
        The domain schema in use.

    Returns
    -------
    frozenset[str]
        The ``items`` node of each array node whose ``x-key`` names fields.

    Examples
    --------
    >>> schema = {
    ...     "type": "object",
    ...     "properties": {
    ...         "orders": {"type": "array", "x-key": ["number"], "items": {}},
    ...         "notes": {"type": "array", "x-key": "position", "items": {}},
    ...     },
    ... }
    >>> sorted(_keyed_items(schema))
    ['/properties/orders/items']
    """

    nodes = dict(schema_nodes(schema))
    return frozenset(
        f"{pointer}{_ITEMS}"
        for pointer, node in nodes.items()
        if isinstance(key := node.get("x-key"), list)
        and key
        and all(isinstance(name, str) for name in key)
        and f"{pointer}{_ITEMS}" in nodes
    )


def _layout(
    document: DocumentFile,
    *,
    entries: dict[str, _Entry],
    placements: Sequence[Placement],
    positions: Mapping[str, tuple[int, ...]],
    schema: _Node,
) -> _Layout:
    """Gather what finding a window's context needs about the whole document.

    Parameters
    ----------
    document
        The contents of ``document.json``.
    entries
        The notes' entries, by ID.
    placements
        Where each unit sent goes.
    positions
        Each unit's position, from `unit_positions`.
    schema
        The domain schema in use.

    Returns
    -------
    _Layout
        The reading flow, the page furniture, the arrays told apart by key fields,
        the placements, positions and units by ID, and each array's record
        headings.
    """

    flow = {unit.id: unit for unit in document.units}
    # Follows the reading flow, so each array's record headings are in reading order.
    sections = {
        heading: entry.path
        for heading in flow
        if (entry := entries.get(f"section:{heading}")) is not None
        and entry.path is not None
    }
    return _Layout(
        flow=flow,
        furniture=tuple(document.furniture),
        keyed=_keyed_items(schema),
        placements={placement.unit: placement for placement in placements},
        positions=positions,
        records=_record_headings(schema, sections=sections),
        units={unit.id: unit for unit in [*document.units, *document.furniture]},
    )


def _nearest_records(
    records: Sequence[str],
    *,
    first: tuple[int, ...],
    last: tuple[int, ...],
    positions: Mapping[str, tuple[int, ...]],
) -> list[str]:
    """Find the nearest record sections of an array around a window.

    Parameters
    ----------
    records
        The array's record headings, in reading order.
    first
        The position of the window's first unit, from `unit_positions`.
    last
        The position of the window's last unit.
    positions
        Each unit's position, by ID.

    Returns
    -------
    list[str]
        The heading unit of the nearest of ``records`` that comes before the window,
        and of the nearest one that comes after it, when there are such sections.

    Examples
    --------
    >>> _nearest_records(
    ...     ["h1", "h2", "h3", "h4"],
    ...     first=(3, 1),
    ...     last=(4, 1),
    ...     positions={"h1": (0, 1), "h2": (2, 1), "h3": (6, 1), "h4": (9, 1)},
    ... )
    ['h2', 'h3']
    """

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


def _record_headings(
    schema: _Node, *, sections: Mapping[str, str]
) -> dict[str, list[str]]:
    """Find each array's record headings, the heading units of its record sections.

    Parameters
    ----------
    schema
        The domain schema in use.
    sections
        The path each section's entry gives, by the section's heading unit, in
        reading order.

    Returns
    -------
    dict[str, list[str]]
        For each array whose record sections are not empty, the heading units of the
        sections placed at its ``items`` node or at a node that node leads to, from
        `_record_nodes`, in reading order, by the ``items`` node's JSON Pointer.

    Examples
    --------
    >>> schema = {
    ...     "type": "object",
    ...     "properties": {
    ...         "lessons": {"type": "array", "items": {"$ref": "#/$defs/lesson"}},
    ...     },
    ...     "$defs": {"lesson": {"type": "object"}},
    ... }
    >>> _record_headings(
    ...     schema,
    ...     sections={
    ...         "h1": "/$defs/lesson",
    ...         "h2": "",
    ...         "h3": "/properties/lessons/items",
    ...     },
    ... )
    {'/properties/lessons/items': ['h1', 'h3']}
    """

    nodes = dict(schema_nodes(schema))
    found: dict[str, list[str]] = {}
    for pointer, node in nodes.items():
        if not pointer.endswith(_ITEMS) or pointer.removesuffix(_ITEMS) not in nodes:
            continue
        reached = _record_nodes(pointer, node=node, schema=schema)
        headings = [heading for heading, path in sections.items() if path in reached]
        if headings:
            found[pointer] = headings
    return found


def _record_nodes(pointer: str, *, node: _Node, schema: _Node) -> set[str]:
    """List the nodes an array's ``items`` node leads to, where its records are placed.

    Parameters
    ----------
    pointer
        The ``items`` node's JSON Pointer.
    node
        The ``items`` node.
    schema
        The domain schema in use.

    Returns
    -------
    set[str]
        The ``items`` node's JSON Pointer, and that of each node it leads to through
        ``$ref``, or through an ``anyOf`` choice and its own ``$ref`` chain and
        ``anyOf`` in turn. The search stops at a node reached before.

    Examples
    --------
    >>> schema = {
    ...     "type": "object",
    ...     "properties": {
    ...         "blocks": {
    ...             "type": "array",
    ...             "items": {"anyOf": [{"$ref": "#/$defs/a"}, {"type": "null"}]},
    ...         },
    ...     },
    ...     "$defs": {"a": {"$ref": "#/$defs/b"}, "b": {"type": "object"}},
    ... }
    >>> items = schema["properties"]["blocks"]["items"]
    >>> for found in sorted(
    ...     _record_nodes("/properties/blocks/items", node=items, schema=schema)
    ... ):
    ...     print(found)
    /$defs/a
    /$defs/b
    /properties/blocks/items
    /properties/blocks/items/anyOf/0
    /properties/blocks/items/anyOf/1
    """

    reached: set[str] = set()
    stack = [(pointer, node)]
    while stack:
        at, current = stack.pop()
        if at in reached:
            continue
        reached.add(at)
        ref = current.get("$ref")
        target = ref_target(ref, schema=schema) if isinstance(ref, str) else None
        if isinstance(ref, str) and target is not None:
            stack.append((ref_pointer(ref), target))
        choices = current.get("anyOf")
        for index, choice in enumerate(choices if isinstance(choices, list) else []):
            if isinstance(choice, Mapping):
                stack.append((f"{at}/anyOf/{index}", choice))
    return reached


def _ref_entries(node: _Node, *, schema: _Node) -> list[str]:
    """List the ``$defs`` entries a node leads to through ``$ref``.

    Parameters
    ----------
    node
        The node.
    schema
        The domain schema in use.

    Returns
    -------
    list[str]
        The JSON Pointer of each ``$defs`` entry along the node's ``$ref`` chain, and
        along the chain of each ``anyOf`` choice of a node on that chain, each once.
    """

    links = _ref_links(node, schema=schema)
    entries = [pointer for pointer, _ in links]
    for linked in [node, *(found for _, found in links)]:
        choices = linked.get("anyOf")
        for choice in choices if isinstance(choices, list) else []:
            if isinstance(choice, Mapping):
                entries.extend(
                    pointer for pointer, _ in _ref_links(choice, schema=schema)
                )
    return [entry for entry in dict.fromkeys(entries) if entry.startswith(_DEFS)]


def _ref_links(node: _Node, *, schema: _Node) -> list[tuple[str, _Node]]:
    """List the nodes a node's ``$ref`` leads to, in turn.

    Parameters
    ----------
    node
        The node.
    schema
        The domain schema in use.

    Returns
    -------
    list[tuple[str, _Node]]
        Each node its references name, with its JSON Pointer. The list stops at a
        ``$ref`` seen before or one that names no node.
    """

    links: list[tuple[str, _Node]] = []
    seen: set[str] = set()
    while isinstance(ref := node.get("$ref"), str) and ref not in seen:
        seen.add(ref)
        target = ref_target(ref, schema=schema)
        if target is None:
            break
        node = target
        links.append((ref_pointer(ref), node))
    return links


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


def _table_places(
    table: UnitTable, *, furniture: bool, position: tuple[int, ...], unit: Unit
) -> list[Place]:
    """List a table unit's rows and cells as places.

    Parameters
    ----------
    table
        The unit's table.
    furniture
        Whether the unit is page furniture.
    position
        The unit's position, from `unit_positions`.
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
                furniture=furniture,
                id=row_id,
                lines=tuple(text.text for text in texts),
                pages=_pages(
                    (source for cell in row for source in cell.sources),
                    fallback=unit_pages,
                ),
                position=(*position, row_index),
                texts=texts,
                within=(unit.id,),
            )
        )
        places.extend(
            Place(
                furniture=furniture,
                id=f"{row_id}/c{cell_index}",
                lines=() if cell.text is None else (cell.text.text,),
                pages=_pages(cell.sources, fallback=unit_pages),
                position=(*position, row_index, cell_index),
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


def _unit_places(
    unit: Unit, *, furniture: bool, position: tuple[int, ...]
) -> list[Place]:
    """List a unit and its list entries, or its table's rows and cells, as places.

    Parameters
    ----------
    unit
        The unit.
    furniture
        Whether the unit is page furniture.
    position
        The unit's position, from `unit_positions`.

    Returns
    -------
    list[Place]
        The unit, then its list entries, then its table's rows and cells.
    """

    pages = tuple(unit.pages)
    places = [
        Place(
            furniture=furniture,
            id=unit.id,
            lines=_unit_lines(unit),
            pages=pages,
            position=position,
            texts=tuple(printed_texts(unit)),
            within=(),
        ),
        *(
            Place(
                furniture=furniture,
                id=entry.id,
                lines=(_entry_line(entry),),
                pages=_pages(entry.sources, fallback=pages),
                position=(*position, entry_index),
                texts=(entry.text,),
                within=(unit.id,),
            )
            for entry_index, entry in enumerate(unit.entries or ())
        ),
    ]
    if unit.table is not None:
        places.extend(
            _table_places(unit.table, furniture=furniture, position=position, unit=unit)
        )
    return places


def _window_entries(
    placements: Sequence[Placement],
    *,
    entries: dict[str, _Entry],
    nodes: set[str],
    positions: Mapping[str, tuple[int, ...]],
) -> dict[str, str]:
    """Find each placed unit's window entry.

    Parameters
    ----------
    placements
        Where each unit sent goes, in reading order.
    entries
        The notes' entries, by ID.
    nodes
        The JSON Pointers of the domain schema's nodes.
    positions
        Each unit's position, from `unit_positions`.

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

    first_units: dict[str, tuple[int, ...]] = {}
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
                first_units.get(entry_id, ()),
                entry_id,
            )
            for entry_id in candidates[placement.section]
            if _holds(entries[entry_id].path or "", placement.path)
        )
        chosen[placement.unit] = min(ranked)[-1]
    return chosen


def _window_records(
    context: Sequence[str],
    *,
    holding: Sequence[str],
    records: Mapping[str, Sequence[str]],
) -> dict[str, tuple[str, ...]]:
    """Find a window's record headings in its context.

    Parameters
    ----------
    context
        The window's context, from `_context`.
    holding
        The ``items`` nodes of the arrays whose items hold the window's node, from
        `_holding_items`.
    records
        Each array's record headings, by its ``items`` node, from
        `_record_headings`.

    Returns
    -------
    dict[str, tuple[str, ...]]
        For each array in ``holding`` with record headings in ``context``, those
        headings in the context's order, by the array's ``items`` node.

    Examples
    --------
    >>> _window_records(
    ...     ["h1", "h2", "u-p0003-001"],
    ...     holding=["/properties/lessons/items", "/properties/notes/items"],
    ...     records={"/properties/lessons/items": ["h0", "h2", "h5"]},
    ... )
    {'/properties/lessons/items': ('h2',)}
    """

    found: dict[str, tuple[str, ...]] = {}
    for items in holding:
        headings = set(records.get(items, ()))
        listed = tuple(heading for heading in context if heading in headings)
        if listed:
            found[items] = listed
    return found


def document_places(document: DocumentFile) -> dict[str, Place]:
    """List every place in ``document.json``, page furniture included.

    Parameters
    ----------
    document
        The contents of ``document.json``.

    Returns
    -------
    dict[str, Place]
        Each unit of the reading flow and of the page furniture, then its list
        entries or its table's rows and cells, by reference, in reading order.
    """

    positions = unit_positions(document)
    found = [
        place
        for furniture, units in ((False, document.units), (True, document.furniture))
        for unit in units
        for place in _unit_places(
            unit, furniture=furniture, position=positions[unit.id]
        )
    ]
    return {
        place.id: place for place in sorted(found, key=lambda place: place.position)
    }


def make_windows(
    document: DocumentFile,
    *,
    furniture: Sequence[Placement],
    notes: SchemaNotesFile,
    placements: Sequence[Placement],
) -> list[Window]:
    """Group the placed units into windows by window entry, cut into chunks as needed.

    Parameters
    ----------
    document
        The contents of ``document.json``.
    furniture
        Where each unit of page furniture sent goes, as `place_furniture` gives it.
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
    schema = notes.domain_schema
    nodes = {pointer for pointer, _ in schema_nodes(schema)}
    positions = unit_positions(document)
    sent = sorted(
        [*placements, *furniture], key=lambda placement: positions[placement.unit]
    )
    layout = _layout(
        document, entries=entries, placements=sent, positions=positions, schema=schema
    )
    defs_items = _defs_items(schema)
    sizes = {
        unit_id: sum(len(text.text) for text in printed_texts(unit))
        for unit_id, unit in layout.units.items()
    }
    grouped: dict[str, list[str]] = {}
    for unit_id, entry_id in _window_entries(
        sent, entries=entries, nodes=nodes, positions=positions
    ).items():
        grouped.setdefault(entry_id, []).append(unit_id)

    windows: list[Window] = []
    for entry_id, unit_ids in grouped.items():
        entry = entries[entry_id]
        path = entry.path or ""
        holding = _holding_items(
            path, defs_items=defs_items, nodes=nodes, seen=frozenset()
        )
        chunks = _chunks(unit_ids, sizes=sizes)
        for number, chunk in enumerate(chunks, start=1):
            context = _context(chunk, holding=holding, layout=layout)
            windows.append(
                Window(
                    chars=sum(sizes[unit_id] for unit_id in chunk),
                    chunk=number,
                    chunks=len(chunks),
                    context=context,
                    entry=entry_id,
                    entry_units=tuple(unit_ids),
                    heading_path=entry.heading_path,
                    headings=tuple(
                        unit_id
                        for unit_id in chunk
                        if layout.units[unit_id].role == ItemRole.HEADING
                    ),
                    id=entry_id if len(chunks) == 1 else f"{entry_id}#{number}",
                    nodes={
                        unit_id: node
                        for unit_id in chunk
                        if (node := layout.placements[unit_id].path or path) != path
                    },
                    path=path,
                    record_headings=_window_records(
                        context, holding=holding, records=layout.records
                    ),
                    units=tuple(chunk),
                )
            )
    return sorted(windows, key=lambda window: positions[window.units[0]])


def place_furniture(
    document: DocumentFile, *, notes: SchemaNotesFile
) -> list[Placement]:
    """Find the units of page furniture sent to be filled, and where each goes.

    A unit of page furniture goes where its own entry in ``parts`` puts it, else where
    the entry of the innermost box holding it puts it. Its section's entry and the
    entry for the text before the first heading do not place it, since its section
    is where its page broke, not what it labels. Of the units placed at one schema
    node, one whose printed text, in whitespace-free form, equals that of an earlier
    one is not sent, so one copy of a repeated header or logo fills the node.

    Parameters
    ----------
    document
        The contents of ``document.json``.
    notes
        The contents of ``schema_notes.json``.

    Returns
    -------
    list[Placement]
        The placement of each unit sent, in ``document.furniture`` order. Its
        section is the last ID of its ``section_path``, or ``None``.
    """

    entries = _entries(notes)
    boxes = {box.id: box for box in document.containers}
    nodes = {pointer for pointer, _ in schema_nodes(notes.domain_schema)}

    printed: set[tuple[str, str]] = set()
    placements: list[Placement] = []
    for unit in document.furniture:
        entry = entries.get(f"part:{unit.id}")
        if entry is None:
            entry = _box_entry(unit, boxes=boxes, entries=entries)
        if (
            entry is None
            or entry.path is None
            or _outcome(entry, nodes=nodes) != "placed"
        ):
            continue
        text = whitespace_free_form(
            "\n".join(text.text for text in printed_texts(unit))
        )
        if (entry.path, text) in printed:
            continue
        printed.add((entry.path, text))
        placements.append(
            Placement(
                entry=entry.id,
                outcome="placed",
                path=entry.path,
                reason=None,
                section=_section(unit, headings=set()),
                unit=unit.id,
            )
        )
    return placements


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


def unit_positions(document: DocumentFile) -> dict[str, tuple[int, ...]]:
    """Give each unit its place in reading order, page furniture included.

    A unit of page furniture sorts just before the first unit of the reading flow
    whose first page is its own first page or a later one, so a page's header sorts
    at the start of that page's content. Units of page furniture that meet at one
    place keep their ``document.furniture`` order.

    Parameters
    ----------
    document
        The contents of ``document.json``.

    Returns
    -------
    dict[str, tuple[int, ...]]
        By unit ID: ``(i, 1)`` for the unit at index ``i`` of ``document.units``, and
        ``(i, 0, k)`` for the unit at index ``k`` of ``document.furniture``, where
        ``i`` is the index of the unit of the reading flow it sorts before, or the
        number of units of the reading flow when there is none or the furniture has
        no page.
    """

    positions: dict[str, tuple[int, ...]] = {
        unit.id: (index, _FLOW_RANK) for index, unit in enumerate(document.units)
    }
    # The highest first page of the reading flow so far, unit by unit, which never
    # goes down, so a search finds the first unit printed on a page or a later one.
    reached: list[int] = []
    highest = -1
    for unit in document.units:
        if unit.pages:
            highest = max(highest, min(unit.pages))
        reached.append(highest)
    for number, unit in enumerate(document.furniture):
        index = (
            bisect.bisect_left(reached, min(unit.pages)) if unit.pages else len(reached)
        )
        positions[unit.id] = (index, _FURNITURE_RANK, number)
    return positions


def whitespace_free_form(text: str) -> str:
    r"""Give a text after Unicode NFC normalization, with every whitespace dropped.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    str
        The text in the whitespace-free form. Case and list markers are kept.

    Examples
    --------
    >>> whitespace_free_form("• First line\n  3.1 GRADE R")
    '•Firstline3.1GRADER'
    """

    return _WHITESPACE.sub("", unicodedata.normalize("NFC", text))
