"""Places in ``document.json``, where each unit goes, and the windows sent to fill.

A place is a unit of the reading flow or of the page furniture, or a list entry,
table row or table cell within one. A unit is named by its ID (``u-p0003-007``), a
list entry by its ID (``u-p0003-007.2``), a table row as ``<unit id>/r<row>`` and a
table cell as ``<unit id>/r<row>/c<cell>``. Rows count from 0 in the table's rows,
and a cell is its position in its row's list of cells, from 0. A place's printed
lines are its printed texts with each list entry's starting with its marker and a
space, when ``document.json`` records one. Quotes are checked against them. A place's
holders are the table cell it is, when it is one, then the boxes that hold its unit,
innermost first, each with its fill. A unit of page furniture sorts just before the
first unit of the reading flow printed on its first page or a later one, so a page's
header sorts at the start of that page's content.

Each unit of the reading flow goes where the most specific entry of
``schema_notes.json`` puts it (`place_units`). A unit of page furniture is sent only
when its own entry or the entry of a box holding it puts it at a schema node, and
only once for each printed text at each node (`place_furniture`). Its section is
where its page broke, not what it labels, so its section's entry does not place it.

One request fills each window (`make_windows`). A window holds the units sent of one
top-level section of the outline, wherever the reading order puts them, or the units
sent before the first heading. When they hold more printed characters than the size
limit, half of ``advanced.projection.max_output_tokens``, they are cut before a
section's heading, and a section over the limit on its own is cut between units. A
unit is never cut. Every window's answer fills the domain schema from its root, and
each unit goes at the schema node its own entry gives.

Windows are sent, and their answers merged, in the reading order of their first unit
of the reading flow. A window that holds only page furniture goes by its first unit.
Page furniture sorts at the start of its page, so a window that holds a page's
footer would otherwise go before the windows whose text that page prints first.

A window's context is what its request gives besides its units:

- The headings above its first unit of the reading flow that it does not hold, so
  that a window that continues a record has the record's heading.
- The page furniture printed on its units' pages, which a value may come from.
"""

# Standard Library
import bisect
import re
import unicodedata

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Literal

# Package Library
from pydelity.assembling.evidence import Evidence
from pydelity.assembling.schemas import (
    DocumentContainer,
    DocumentFile,
    Source,
    Text,
    Unit,
    UnitEntry,
    UnitField,
    UnitReading,
    UnitTable,
)
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.proposing.validators import schema_nodes

# The ID of the entry, and of the window, for the text before the first heading.
_BEFORE_FIRST_HEADING = "before_first_heading"

# The second number of a unit's position: page furniture sorts before the unit of
# the reading flow it is placed by.
_FLOW_RANK = 1
_FURNITURE_RANK = 0

# Each run of whitespace, which the whitespace-free form drops.
_WHITESPACE = re.compile(r"\s+")

# What happened to a unit of the reading flow: its entry places it at a schema node,
# its entry leaves it out, no entry places it, or its entry names a path that is no
# node of the domain schema. Only placed units are sent to be filled.
type PlacementOutcome = Literal["placed", "left_out", "not_placed", "unknown_path"]


@dataclass(frozen=True)
class _Entry:
    """An entry of the notes that places units.

    Attributes
    ----------
    path
        The JSON Pointer of the schema node the entry fills, or ``None`` when it
        leaves its content out.
    reason
        Why the entry leaves its content out, or ``None``.
    """

    path: str | None
    reason: str | None


@dataclass(frozen=True)
class _Layout:
    """What finding a window's context needs about the whole document.

    Attributes
    ----------
    flow
        The units of the reading flow, by ID.
    headings
        The outline nodes eligible for heading context.
    furniture
        The units of page furniture, in ``document.furniture`` order.
    positions
        Each unit's place in reading order, by ID, from `unit_positions`.
    units
        Every unit, page furniture included, by ID.
    """

    flow: Mapping[str, Unit]
    headings: set[str]
    furniture: Sequence[Unit]
    positions: Mapping[str, tuple[int, ...]]
    units: Mapping[str, Unit]


@dataclass(frozen=True)
class Place:
    """A place in ``document.json``: a unit, or a list entry, table row or cell in one.

    Attributes
    ----------
    furniture
        Whether it is a unit of page furniture or inside one.
    holders
        The table cell it is, when it is one, then the boxes that hold its unit,
        innermost first, each as its reference or ID and its fill as ``#rrggbb`` or
        ``None``.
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
    readings
        The crossing sequences available on this table unit.
    sources
        The original page cells contributing to this cell.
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
    holders: tuple[tuple[str, str | None], ...]
    id: str
    lines: tuple[str, ...]
    pages: tuple[int, ...]
    position: tuple[int, ...]
    texts: tuple[Text, ...]
    within: tuple[str, ...]
    cell: str | None = None
    leaves: tuple[str, ...] = ()
    unit: Unit | None = None
    readings: tuple[UnitReading, ...] = ()
    sources: tuple[Source, ...] = ()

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

    outcome: PlacementOutcome
    path: str | None
    reason: str | None
    section: str | None
    unit: str


@dataclass(frozen=True)
class Window:
    """The units sent of one top-level section, or a cut of them, for one request.

    Attributes
    ----------
    chars
        How many printed characters the window's units hold.
    chunk
        Which window of its top-level section's units it is, from 1.
    chunks
        How many windows its top-level section's units are cut into: 1 when they are
        not cut.
    context
        The units the window's request gives besides its units, so that the model
        can tell which record the window continues and cite the places values come
        from. First the heading units of the reading flow named in the
        ``section_path`` of the window's first unit of the reading flow, in reading
        order. Then the page furniture printed on the window's units' pages, in
        ``document.furniture`` order. Neither holds a unit of the window.
    id
        ``section:<heading unit id>`` of the window's top-level section, or
        ``before_first_heading``, followed by ``#<chunk>`` when the section's units
        are cut, such as ``section:u-p0004-001#2``.
    nodes
        The JSON Pointer of the schema node each unit's own entry gives, by unit ID,
        for each unit of the window whose node is not the root.
    shared_headings
        The window's heading units that another window holds in its context, in
        reading order. A record that cites one may carry on in that window, such as
        a record of a long section cut in two.
    units
        The window's units, in reading order.
    """

    chars: int
    chunk: int
    chunks: int
    context: tuple[str, ...]
    id: str
    nodes: dict[str, str]
    shared_headings: tuple[str, ...]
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


def _box_holders(
    unit: Unit, *, boxes: Mapping[str, DocumentContainer]
) -> tuple[tuple[str, str | None], ...]:
    """List the boxes that hold a unit, innermost first, each with its fill.

    Parameters
    ----------
    unit
        The unit.
    boxes
        The document's boxes, by ID.

    Returns
    -------
    tuple[tuple[str, str | None], ...]
        Each box's ID and fill, walking from the unit's box to the box holding it and
        so on. The walk stops at a box seen before or not in the document.
    """

    holders: list[tuple[str, str | None]] = []
    seen: set[str] = set()
    box_id = unit.container
    while box_id is not None and box_id in boxes and box_id not in seen:
        seen.add(box_id)
        box = boxes[box_id]
        holders.append((box_id, box.fill))
        box_id = box.container
    return tuple(holders)


def _context(unit_ids: Sequence[str], *, layout: _Layout) -> tuple[str, ...]:
    """List the units a window's request gives besides its units.

    Parameters
    ----------
    unit_ids
        The window's units, in reading order.
    layout
        What finding the context needs about the whole document.

    Returns
    -------
    tuple[str, ...]
        With no unit of the window, first the heading units of the reading flow
        named in the ``section_path`` of the window's first unit of the reading flow,
        in reading order, none when the window holds no unit of the reading flow.
        Then each unit of page furniture printed on a page of the window's units, in
        ``document.furniture`` order.
    """

    inside = set(unit_ids)
    units = layout.units
    first = next((unit_id for unit_id in unit_ids if unit_id in layout.flow), None)
    above = () if first is None else units[first].section_path
    headings = sorted(
        {
            heading
            for heading in above
            if heading in layout.headings
            and heading in layout.flow
            and heading not in inside
        },
        key=layout.positions.__getitem__,
    )

    pages = {page for unit_id in unit_ids for page in units[unit_id].pages}
    furniture = (
        unit.id
        for unit in layout.furniture
        if unit.id not in inside and not pages.isdisjoint(unit.pages)
    )
    return (*headings, *furniture)


def _cut(
    unit_ids: Sequence[str],
    *,
    headings: set[str],
    limit: int,
    sizes: Mapping[str, int],
) -> list[list[str]]:
    """Cut a top-level section's units into windows of at most ``limit`` characters.

    Parameters
    ----------
    unit_ids
        The section's units sent, in reading order.
    headings
        The heading units of the outline's sections.
    limit
        The most printed characters a window holds, unless it is one unit.
    sizes
        The printed characters of each unit, by ID.

    Returns
    -------
    list[list[str]]
        The windows' units, in order. The units are cut into runs, each starting at
        the first unit or at a section's heading unit. A run over the limit is cut
        between units into pieces of at most the limit, a unit over the limit being
        a piece by itself. The runs and pieces fill windows in order: each joins the
        current window when the window stays within the limit with it, else it
        starts the next window. So units within the limit are one window, and no
        unit is split.

    Examples
    --------
    >>> _cut(
    ...     ["h1", "a", "h2", "b", "c"],
    ...     headings={"h1", "h2"},
    ...     limit=100,
    ...     sizes={"h1": 10, "a": 50, "h2": 10, "b": 60, "c": 50},
    ... )
    [['h1', 'a'], ['h2', 'b'], ['c']]
    """

    runs: list[list[str]] = []
    for unit_id in unit_ids:
        if not runs or unit_id in headings:
            runs.append([])
        runs[-1].append(unit_id)

    parts: list[list[str]] = []
    for run in runs:
        if sum(sizes[unit_id] for unit_id in run) <= limit:
            parts.append(run)
        else:
            parts.extend(
                _pack([[unit_id] for unit_id in run], limit=limit, sizes=sizes)
            )
    return _pack(parts, limit=limit, sizes=sizes)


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
        entries.setdefault(
            f"section:{section.unit}",
            _Entry(path=section.path, reason=section.reason),
        )
    for part in notes.parts:
        entries.setdefault(f"part:{part.id}", _Entry(path=part.path, reason=None))
    before = notes.before_first_heading
    if before is not None:
        entries[_BEFORE_FIRST_HEADING] = _Entry(path=before.path, reason=before.reason)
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


def _pack(
    parts: Sequence[Sequence[str]], *, limit: int, sizes: Mapping[str, int]
) -> list[list[str]]:
    """Fill windows with consecutive parts of units, in order.

    Parameters
    ----------
    parts
        Consecutive lists of units, in reading order.
    limit
        The most printed characters a window holds, unless it is one part.
    sizes
        The printed characters of each unit, by ID.

    Returns
    -------
    list[list[str]]
        The windows' units. A part joins the current window when the window stays
        within ``limit`` with it, else it starts the next window.

    Examples
    --------
    >>> _pack([["a"], ["b"], ["c"]], limit=50, sizes={"a": 40, "b": 30, "c": 10})
    [['a'], ['b', 'c']]
    """

    windows: list[list[str]] = []
    size = 0
    for part in parts:
        part_size = sum(sizes[unit_id] for unit_id in part)
        if windows and size + part_size <= limit:
            windows[-1].extend(part)
            size += part_size
        else:
            windows.append(list(part))
            size = part_size
    return windows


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


def _table_places(
    table: UnitTable,
    *,
    boxes: tuple[tuple[str, str | None], ...],
    furniture: bool,
    position: tuple[int, ...],
    unit: Unit,
) -> list[Place]:
    """List a table unit's rows and cells as places.

    Parameters
    ----------
    table
        The unit's table.
    boxes
        The boxes that hold the unit, from `_box_holders`.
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
                holders=boxes,
                id=row_id,
                leaves=tuple(
                    f"{row_id}/c{index}"
                    for index, cell in enumerate(row)
                    if cell.text is not None
                ),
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
                holders=((f"{row_id}/c{cell_index}", cell.fill), *boxes),
                id=f"{row_id}/c{cell_index}",
                lines=() if cell.text is None else (cell.text.text,),
                pages=_pages(cell.sources, fallback=unit_pages),
                position=(*position, row_index, cell_index),
                sources=tuple(cell.sources),
                texts=() if cell.text is None else (cell.text,),
                within=(unit.id, row_id),
            )
            for cell_index, cell in enumerate(row)
        )
    return places


def _top_section(unit: Unit, *, headings: set[str]) -> str | None:
    """Give the heading unit of the top-level section a unit belongs to.

    Parameters
    ----------
    unit
        The unit, of the reading flow or of the page furniture.
    headings
        The heading units of the outline's sections.

    Returns
    -------
    str | None
        The first ID of its ``section_path``; with an empty ``section_path``, its own
        ID for a section's heading unit, else ``None``, before the first heading.
    """

    if unit.section_path:
        return unit.section_path[0]
    return unit.id if unit.id in headings else None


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
    unit: Unit,
    *,
    boxes: tuple[tuple[str, str | None], ...],
    furniture: bool,
    position: tuple[int, ...],
) -> list[Place]:
    """List a unit and its list entries, or its table's rows and cells, as places.

    Parameters
    ----------
    unit
        The unit.
    boxes
        The boxes that hold the unit, from `_box_holders`.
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
            holders=boxes,
            id=unit.id,
            lines=_unit_lines(unit),
            pages=pages,
            position=position,
            readings=tuple(unit.table.readings) if unit.table else (),
            texts=tuple(printed_texts(unit)),
            unit=unit,
            within=(),
        ),
        *(
            Place(
                furniture=furniture,
                holders=boxes,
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
            _table_places(
                unit.table,
                boxes=boxes,
                furniture=furniture,
                position=position,
                unit=unit,
            )
        )
    # Parent lines keep their leaf IDs even when adjacent texts are identical.
    if unit.entries or unit.table:
        leaves = [unit.id] if unit.text is not None else []
        leaves.extend(entry.id for entry in unit.entries or ())
        leaves.extend(key for part in places[1:] for key in part.leaves)
        places[0] = replace(places[0], leaves=tuple(leaves))
    return places


def _window_groups(
    *, evidence: Evidence, sent: Sequence[Placement]
) -> dict[str, list[str]]:
    """Assign each linked figure to its table only when both are placed."""

    placed = {p.unit for p in sent}
    members = {
        p.unit: [p.unit] for p in sent if evidence.owners.get(p.unit) not in placed
    }
    for placement in sent:
        owner = evidence.owners.get(placement.unit)
        if owner in members:
            members[owner].append(placement.unit)
    return members


def document_places(
    document: DocumentFile, *, evidence: Evidence | None = None
) -> dict[str, Place]:
    """List every place in ``document.json``, page furniture included.

    Parameters
    ----------
    document
        The contents of ``document.json``.
    evidence
        Use the same linked figures as the windows when already available.

    Returns
    -------
    dict[str, Place]
        Each unit of the reading flow and of the page furniture, then its list
        entries or its table's rows and cells, by reference, in reading order.
    """

    boxes = {box.id: box for box in document.containers}
    positions = unit_positions(document)
    found = [
        place
        for furniture, units in ((False, document.units), (True, document.furniture))
        for unit in units
        for place in _unit_places(
            unit,
            boxes=_box_holders(unit, boxes=boxes),
            furniture=furniture,
            position=positions[unit.id],
        )
    ]
    indexed = {
        place.id: place for place in sorted(found, key=lambda place: place.position)
    }
    if evidence is None:
        evidence = Evidence(document)
    for figure in evidence.owners:
        cell = str(evidence.cells[figure][0]["place"])
        indexed[figure] = replace(indexed[figure], cell=cell)
    return indexed


def local_places(window: Window, *, places: Mapping[str, Place]) -> dict[str, Place]:
    """Allow citations only on complete lines and their actual parts."""

    visible = {*window.units, *window.context}
    return {
        key: place
        for key, place in places.items()
        if (place.within[0] if place.within else place.id) in visible
    }


def make_windows(
    document: DocumentFile,
    *,
    evidence: Evidence,
    furniture: Sequence[Placement],
    limit: int,
    placements: Sequence[Placement],
) -> list[Window]:
    """Group the units sent into windows by top-level section, cut by the size limit.

    Parameters
    ----------
    document
        The contents of ``document.json``.
    evidence
        The shared unit and relationship index with placement outcomes.
    furniture
        Where each unit of page furniture sent goes, as `place_furniture` gives it.
    limit
        The most printed characters a window holds, unless it is one unit.
    placements
        Where each unit of the reading flow goes, as `place_units` gives it. Only
        placed units are sent.

    Returns
    -------
    list[Window]
        The windows, ordered by the place in reading order of their first unit of
        the reading flow, or of their first unit when they hold none.
    """

    headings = {node.unit for node in document.outline.nodes}
    positions = unit_positions(document)
    layout = _Layout(
        flow={unit.id: unit for unit in document.units},
        furniture=tuple(document.furniture),
        headings=headings,
        positions=positions,
        units=evidence.units,
    )
    sent = sorted(
        (
            placement
            for placement in [*placements, *furniture]
            if placement.outcome == "placed"
        ),
        key=lambda placement: positions[placement.unit],
    )
    members = _window_groups(evidence=evidence, sent=sent)
    groups: dict[str | None, list[str]] = {}
    for placement in sent:
        if placement.unit in members:
            top = _top_section(layout.units[placement.unit], headings=headings)
            groups.setdefault(top, []).append(placement.unit)
    nodes = {placement.unit: placement.path for placement in sent if placement.path}
    printed = {
        p.unit: sum(len(text.text) for text in printed_texts(layout.units[p.unit]))
        for p in sent
    }
    # The cut budgets output. Window request sizes include the full serialized
    # input, including repeated headings, furniture, links and ancestry.
    sizes = {
        owner: sum(printed[key] for key in group) for owner, group in members.items()
    }
    for owner, group in members.items():
        sizes[owner] += sum(
            len(figure.description.text)
            for key in group
            if key in evidence.cells and (figure := layout.units[key].figure)
        )

    found: list[tuple[str, int, int, list[str], tuple[str, ...]]] = []
    order: dict[str, tuple[int, ...]] = {}
    for top, unit_ids in groups.items():
        name = _BEFORE_FIRST_HEADING if top is None else f"section:{top}"
        cuts = _cut(unit_ids, headings=headings, limit=limit, sizes=sizes)
        for number, cut in enumerate(cuts, start=1):
            window_id = name if len(cuts) == 1 else f"{name}#{number}"
            keys = [key for owner in cut for key in members[owner]]
            first = next((key for key in cut if key in layout.flow), cut[0])
            order[window_id] = positions[first]
            found.append(
                (
                    window_id,
                    number,
                    len(cuts),
                    sorted(keys, key=positions.__getitem__),
                    _context(keys, layout=layout),
                )
            )
    # The heading units that some window holds in its context: all but its furniture.
    held = {unit_id for *_, context in found for unit_id in context} - {
        unit.id for unit in document.furniture
    }
    windows = [
        Window(
            chars=sum(printed[unit_id] for unit_id in cut),
            chunk=number,
            chunks=count,
            context=context,
            id=window_id,
            nodes={unit_id: nodes[unit_id] for unit_id in cut if unit_id in nodes},
            shared_headings=tuple(unit_id for unit_id in cut if unit_id in held),
            units=tuple(cut),
        )
        for window_id, number, count, cut, context in found
    ]
    return sorted(windows, key=lambda window: order[window.id])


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
