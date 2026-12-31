"""Places in ``document.json``, where each unit goes, and the windows sent to fill.

A place is a unit of the reading flow or of the page furniture, or a list entry,
table row or table cell within one. A unit is named by its ID (``u-p0003-007``), a
list entry by its ID (``u-p0003-007.2``), a table row as ``<unit id>/r<row>`` and a
table cell as ``<unit id>/r<row>/c<cell>``. Rows count from 0 in the table's rows,
and a cell is its position in its row's list of cells, from 0. A place's printed
lines are its printed texts with each list entry's starting with its marker and a
space, when ``document.json`` records one. Quotes are checked against them. A place's
holders follow its own sources, from a cell out through the enclosing boxes on
each page, each with its local fill. A unit of page furniture sorts just before the
first unit of the reading flow printed on its first page or a later one, so a page's
header sorts at the start of that page's content.

Each unit of the reading flow goes where the most specific entry of
``schema_notes.json`` puts it (`place_units`). A unit of page furniture is sent only
when its own entry or the entry of a box holding it puts it at a schema node.
Repeated printed headers fill each node once. Pictures and marked or unmarked
controls keep their own places (`place_furniture`). The section where the page
broke does not place its furniture.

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

from collections import Counter
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cached_property
from typing import Any

# Package Library
from pydelity.assembling.chains import _Ancestry, _BoxPath
from pydelity.assembling.evidence import Evidence
from pydelity.assembling.schemas import (
    DocumentFile,
    Source,
    Text,
    Unit,
    UnitField,
    UnitReading,
    UnitTable,
)
from pydelity.projecting.schemas import Component, PlacementOutcome, _Destination
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.proposing.validators import (
    _exclusion_reason,
    _section_exclusions,
    schema_nodes,
)

# The ID of the entry, and of the window, for the text before the first heading.
_BEFORE_FIRST_HEADING = "before_first_heading"

# The second number of a unit's position: page furniture sorts before the unit of
# the reading flow it is placed by.
_FLOW_RANK = 1
_FURNITURE_RANK = 0

# Each run of whitespace, which the whitespace-free form drops.
_WHITESPACE = re.compile(r"\s+")

type _Holders = tuple[tuple[str, str | None], ...]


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
class _Printed:
    """One printed text, its source place and the marker before it, if any."""

    leaf: str
    text: Text
    component: Component = "text"
    prefix: str = ""

    @property
    def line(self) -> str:
        """Give the printed text with its entry marker, if any."""

        return self.prefix + self.text.text


class _Routing:
    """Resolve the same mapping independently along every page path."""

    def __init__(self, document: DocumentFile, *, notes: SchemaNotesFile) -> None:
        """Index physical links separately from outline membership."""

        self._entries = _entries(notes)
        self._headings = {node.unit for node in document.outline.nodes}
        self._index = _Ancestry(document.containers)
        self._nodes = {pointer for pointer, _ in schema_nodes(notes.domain_schema)}

    def _destination(
        self, path: _BoxPath, *, furniture: bool, unit: Unit
    ) -> _Destination:
        """Explain a missing route or an invalid exclusion on this page."""

        entry = self._entry(path, furniture=furniture, unit=unit)
        status = _outcome(entry, nodes=self._nodes)
        if entry is None:
            reason = (
                "No mapping before the broken box link."
                if path.status == "broken"
                else "No applicable mapping."
            )
        elif status == "not_placed":
            reason = "A single exclusion with a nonblank reason is required."
        else:
            reason = entry.reason
        return _Destination(
            page_index=path.piece.page_index,
            path=entry.path if entry else None,
            reason=reason,
            status=status,
        )

    def _entry(self, path: _BoxPath, *, furniture: bool, unit: Unit) -> _Entry | None:
        """Keep a section heading's own entry and otherwise prefer explicit parts."""

        if not furniture and unit.id in self._headings:
            return self._entries.get(f"section:{unit.id}")
        for key in (unit.id, *path.ids):
            if entry := self._entries.get(f"part:{key}"):
                return entry
        if furniture or path.status == "broken":
            return None
        if unit.section_path:
            section = unit.section_path[-1]
            if section not in self._headings:
                return None
            return self._entries.get(f"section:{section}")
        return self._entries.get(_BEFORE_FIRST_HEADING)

    def placement(self, unit: Unit, *, furniture: bool) -> "Placement":
        """Place the intact unit only when all pieces give the same result."""

        routes = tuple(
            self._destination(self._index.walk(piece), furniture=furniture, unit=unit)
            for piece in unit.pieces
        )
        choices = {
            (
                route.status,
                route.path,
                route.reason if route.status == "left_out" else None,
            )
            for route in routes
        }
        if len(choices) == 1:
            outcome, path, reason = choices.pop()
        else:
            outcome, path, reason = "not_placed", None, None
        return Placement(
            destinations=routes if outcome in ("not_placed", "unknown_path") else (),
            outcome=outcome,
            path=path,
            reason=reason,
            section=_section(unit, headings=set() if furniture else self._headings),
            unit=unit.id,
        )


@dataclass(frozen=True)
class Place:
    """A place in ``document.json``: a unit, or a list entry, table row or cell in one.

    Attributes
    ----------
    furniture
        Whether it is a unit of page furniture or inside one.
    holders
        The holders of each contributing piece, innermost first. A cell
        precedes the boxes on that page. Each holder has its ID and fill.
    id
        The place's reference, such as ``u-p0003-007``, ``u-p0003-007.2``,
        ``u-p0003-007/r2`` or ``u-p0003-007/r2/c1``.
    parts
        Printed texts in order. Each names the unit, entry or cell that owns it.
        A row shares its cells' parts and a unit shares all its children's parts.
    pages
        The pages the place is printed on (0-based), in order. A list entry or cell
        gives its sources' pages, and a row its cells', each falling back to its
        unit's pages when it has no source.
    position
        Its place in reading order: its unit's position from `unit_positions`, then
        the entry or row position, then the cell index. Entries precede rows.
    readings
        The crossing sequences available on this table unit.
    sources
        The original page cells contributing to this cell.
    unit
        The unit itself, including its field state and picture. Entries, rows and
        cells have no unit of their own.
    within
        The places that hold it, outermost first: its unit, and for a cell, its row
        too; empty for a unit.
    """

    furniture: bool
    holders: tuple[_Holders, ...]
    id: str
    pages: tuple[int, ...]
    parts: tuple[_Printed, ...]
    position: tuple[int, ...]
    within: tuple[str, ...]
    cell: str | None = None
    unit: Unit | None = None
    readings: tuple[UnitReading, ...] = ()
    sources: tuple[Source, ...] = ()

    @cached_property
    def _found(self) -> dict[Callable[["Place"], Any], Any]:
        """Keep what `once` found, for as long as the place itself is used."""

        return {}

    @property
    def chars(self) -> int:
        """How many printed characters the place holds, its line breaks left out."""

        return sum(len(part.text.text) for part in self.parts)

    @property
    def leaves(self) -> tuple[str, ...]:
        """Give the source of each text when the place includes child texts."""

        if all(part.leaf == self.id for part in self.parts):
            return ()
        return tuple(part.leaf for part in self.parts)

    def offsets(self) -> Iterator[tuple[_Printed, int]]:
        """Give each text's start in its source place, excluding list markers."""

        offset = 0
        for part in self.parts:
            # A child has its own origin, but still occupies space in the parent.
            yield part, offset if part.leaf == self.id else 0
            offset += len(part.text.text) + 1

    def once[Found](self, find: Callable[["Place"], Found]) -> Found:
        """Give what a function finds in this place, calling it only the first time.

        Many values are compared with the same place. The places are made again for
        each projection, so nothing found here reaches a later one.

        Parameters
        ----------
        find
            A function defined at module level. No caller may change its result.

        Returns
        -------
        Found
            Its result for this place.
        """

        if find not in self._found:
            self._found[find] = find(self)
        return self._found[find]

    @property
    def text(self) -> str:
        """The place's printed texts as printed, joined by line breaks."""

        return "\n".join(part.text.text for part in self.parts)

    @property
    def texts(self) -> tuple[Text, ...]:
        """Give the printed texts without list markers or generated descriptions."""

        return tuple(part.text for part in self.parts)

    @property
    def unit_id(self) -> str:
        """Give the owning unit of this place, including a row, cell or entry."""

        return self.within[0] if self.within else self.id


@dataclass(frozen=True)
class Placement:
    """Where one unit of the reading flow or of the page furniture goes.

    Attributes
    ----------
    destinations
        The routes to report when the unit could not be placed.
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
    destinations: tuple[_Destination, ...] = ()

    def for_coverage(self) -> "Placement":
        """Require the same deliberate exclusion across every reported piece."""

        if self.outcome != "left_out":
            return self
        reason = _exclusion_reason(path=self.path, reason=self.reason)
        if reason and all(
            piece.status == "left_out" and piece.path is None and piece.reason == reason
            for piece in self.destinations
        ):
            return self
        return replace(self, outcome="not_placed", path=None, reason=None)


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


def _box_holders(
    sources: Iterable[Source], *, boxes: Mapping[tuple[int, str], _Holders]
) -> tuple[_Holders, ...]:
    """Keep one path per contributing item, including any missing support."""

    keys = dict.fromkeys((source.page_index, source.item) for source in sources)
    return tuple(boxes.get(key, ()) for key in keys) or ((),)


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
    exclusions = _section_exclusions(notes.sections)
    for section in notes.sections:
        reason = (
            section.reason if section.path is not None else exclusions.get(section.unit)
        )
        entries.setdefault(
            f"section:{section.unit}",
            _Entry(path=section.path, reason=reason),
        )
    for part in notes.parts:
        entries.setdefault(f"part:{part.id}", _Entry(path=part.path, reason=None))
    before = notes.before_first_heading
    if before is not None:
        entries[_BEFORE_FIRST_HEADING] = _Entry(path=before.path, reason=before.reason)
    return entries


def _field_parts(field: UnitField, *, leaf: str) -> Iterator[_Printed]:
    """Keep the field's prompt, value and choices distinct even when texts match."""

    if field.prompt is not None:
        yield _Printed(component="prompt", leaf=leaf, text=field.prompt)
    if field.value is not None:
        yield _Printed(component="value", leaf=leaf, text=field.value)
    for option in field.options:
        yield _Printed(component="options", leaf=leaf, text=option)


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
        An exclusion needs a reason. Otherwise report the missing entry
        or the validity of the schema path.
    """

    if entry is None:
        return "not_placed"
    if entry.path is None:
        reason = _exclusion_reason(path=entry.path, reason=entry.reason)
        return "left_out" if reason else "not_placed"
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


def _repeat_text(unit: Unit) -> str | None:
    """Return the print that can identify repeated page furniture.

    Equal labels can accompany different marks or pictures. A table can
    also carry a picture through a cell link.
    """

    if unit.figure is not None:
        return None
    if unit.field is not None and unit.field.field_type in {"checkbox", "radio"}:
        return None
    if unit.table and any(cell.figures for row in unit.table.rows for cell in row):
        return None

    printed = "\n".join(text.text for text in printed_texts(unit))
    return whitespace_free_form(printed) or None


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
    boxes: Mapping[tuple[int, str], _Holders],
    children: Mapping[str, _Printed],
    parent: Place,
    start: int,
) -> list[Place]:
    """List a table's rows and cells in reading order.

    Parameters
    ----------
    table
        The unit's table.
    boxes
        Physical holders by page and source item.
    children
        Printed parts by entry or cell ID.
    parent
        The enclosing unit's place.
    start
        Position of the first row after any list entries in the same unit.

    Returns
    -------
    list[Place]
        Each row, followed by its cells, from the top row down.
    """

    places: list[Place] = []
    for row_index, row in enumerate(table.rows):
        row_id = f"{parent.id}/r{row_index}"
        position = (*parent.position, start + row_index)
        cells = []
        for index, cell in enumerate(row):
            key = f"{row_id}/c{index}"
            cells.append(
                Place(
                    furniture=parent.furniture,
                    holders=tuple(
                        ((key, cell.fill), *path)
                        for path in _box_holders(cell.sources, boxes=boxes)
                    ),
                    id=key,
                    pages=_pages(cell.sources, fallback=parent.pages),
                    parts=() if cell.text is None else (children[key],),
                    position=(*position, index),
                    sources=tuple(cell.sources),
                    within=(parent.id, row_id),
                )
            )
        sources = [source for cell in row for source in cell.sources]
        places.append(
            Place(
                furniture=parent.furniture,
                holders=_box_holders(sources, boxes=boxes),
                id=row_id,
                pages=_pages(sources, fallback=parent.pages),
                parts=tuple(part for child in cells for part in child.parts),
                position=position,
                within=(parent.id,),
            )
        )
        places.extend(cells)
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


def _unit_parts(unit: Unit) -> Iterator[_Printed]:
    """Attach each printed text to its source, including extra retained content."""

    if unit.text is not None:
        yield _Printed(leaf=unit.id, text=unit.text)
    for entry in unit.entries or ():
        marker = (entry.marker or "").strip()
        yield _Printed(
            leaf=entry.id, prefix=f"{marker} " if marker else "", text=entry.text
        )
    if unit.table is not None:
        for i, row in enumerate(unit.table.rows):
            for j, cell in enumerate(row):
                if cell.text is not None:
                    yield _Printed(leaf=f"{unit.id}/r{i}/c{j}", text=cell.text)
    if unit.figure is not None and unit.figure.text is not None:
        yield _Printed(leaf=unit.id, text=unit.figure.text)
    if unit.field is not None:
        yield from _field_parts(field=unit.field, leaf=unit.id)


def _unit_places(
    unit: Unit,
    *,
    furniture: bool,
    index: _Ancestry,
    position: tuple[int, ...],
) -> list[Place]:
    """List a unit and its list entries, or its table's rows and cells, as places.

    Parameters
    ----------
    unit
        The unit.
    furniture
        Whether the unit is page furniture.
    index
        The document's physical box index.
    position
        The unit's position, from `unit_positions`.

    Returns
    -------
    list[Place]
        The unit, then its list entries, then its table's rows and cells.
    """

    boxes = {
        (piece.page_index, piece.item): tuple(
            (key, box.fill) for key, box in index.walk(piece).boxes
        )
        for piece in unit.pieces
    }
    parts = tuple(_unit_parts(unit))
    parent = Place(
        furniture=furniture,
        holders=tuple(boxes.values()) or ((),),
        id=unit.id,
        pages=tuple(unit.pages),
        parts=parts,
        position=position,
        readings=tuple(unit.table.readings) if unit.table else (),
        unit=unit,
        within=(),
    )
    children = {part.leaf: part for part in parts if part.leaf != unit.id}
    entries = [
        Place(
            furniture=furniture,
            holders=_box_holders(entry.sources, boxes=boxes),
            id=entry.id,
            pages=_pages(entry.sources, fallback=parent.pages),
            parts=(children[entry.id],),
            position=(*position, number),
            within=(unit.id,),
        )
        for number, entry in enumerate(unit.entries or ())
    ]
    places = [parent, *entries]
    if unit.table is not None:
        places.extend(
            _table_places(
                boxes=boxes,
                children=children,
                parent=parent,
                start=len(entries),
                table=unit.table,
            )
        )
    return places


def _window_groups(
    *, evidence: Evidence, sent: Sequence[Placement]
) -> dict[str, list[str]]:
    """Assign each linked figure to its table only when both are placed."""

    placed = {p.unit for p in sent}
    children: dict[str, list[str]] = {}
    members: dict[str, list[str]] = {}
    for placement in sent:
        owner = evidence.owners.get(placement.unit)
        if owner is not None and owner in placed:
            children.setdefault(owner, []).append(placement.unit)
        else:
            members[placement.unit] = []

    # A retained picture can also hold a table with pictures of its own.
    # Evidence excludes cycles and gives each picture at most one owner.
    for root, group in members.items():
        pending = [root]
        while pending:
            unit = pending.pop()
            group.append(unit)
            pending.extend(children.get(unit, ()))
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

    if evidence is None:
        evidence = Evidence(document)
    positions = unit_positions(document)
    found = [
        place
        for furniture, units in ((False, document.units), (True, document.furniture))
        for unit in units
        for place in _unit_places(
            unit,
            furniture=furniture,
            index=evidence.index,
            position=positions[unit.id],
        )
    ]
    indexed = {
        place.id: place for place in sorted(found, key=lambda place: place.position)
    }
    for figure in evidence.owners:
        cell = str(evidence.cells[figure][0]["place"])
        indexed[figure] = replace(indexed[figure], cell=cell)
    return indexed


def identifying_places(
    direct: Mapping[str, Collection[str]], *, places: Mapping[str, Place]
) -> dict[str, tuple[str, ...]]:
    """Find each item's places that no sibling in this answer uses.

    Parameters
    ----------
    direct
        Each array item's distinct direct references by JSON Pointer.
    places
        The window's visible places. Only headings and page furniture
        appear in its context.

    Returns
    -------
    dict[str, tuple[str, ...]]
        The exact references unique to each item, excluding page furniture.
        Two cells of one row can identify different items.
    """

    counts = Counter(
        (pointer.rpartition("/")[0], key)
        for pointer, keys in direct.items()
        for key in keys
    )
    return {
        pointer: tuple(
            key
            for key in keys
            if key in places
            and not places[key].furniture
            and counts[pointer.rpartition("/")[0], key] == 1
        )
        for pointer, keys in direct.items()
    }


def local_places(window: Window, *, places: Mapping[str, Place]) -> dict[str, Place]:
    """Allow citations only on complete lines and their actual parts."""

    visible = {*window.units, *window.context}
    return {key: place for key, place in places.items() if place.unit_id in visible}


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


def ordering_position(
    references: Iterable[str], *, places: Mapping[str, Place], units: Collection[str]
) -> tuple[int, ...] | None:
    """Find the first unit that both contributes to an item and belongs to its window.

    Parameters
    ----------
    references
        The item's own places in this answer.
    places
        The places visible to the window, including context.
    units
        Units assigned to the window, including placed furniture.

    Returns
    -------
    tuple[int, ...] | None
        The earliest owned unit's position, or ``None`` for an unanchored item.
        Rows, cells and entries in one unit share its position.
    """

    return min(
        (
            places[unit].position
            for reference in references
            if (unit := places[reference].unit_id) in units
        ),
        default=None,
    )


def place_furniture(
    document: DocumentFile, *, notes: SchemaNotesFile
) -> list[Placement]:
    """Find the units of page furniture sent to be filled, and where each goes.

    A unit of page furniture goes where its own entry in ``parts`` puts it, else where
    the entry of the innermost box holding it puts it. Its section's entry and the
    entry for the text before the first heading do not place it, since its section
    is where its page broke. Each node gets one copy of repeated printed furniture
    after whitespace removal. Keep each picture, table with pictures, checkbox,
    radio button and unit without print, even when their labels match.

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

    routing = _Routing(document, notes=notes)
    printed: set[tuple[str, str]] = set()
    placements: list[Placement] = []
    for unit in document.furniture:
        route = routing.placement(unit, furniture=True)
        if route.outcome != "placed" or route.path is None:
            continue
        text = _repeat_text(unit)
        if text is not None:
            key = (route.path, text)
            if key in printed:
                continue
            printed.add(key)
        placements.append(route)
    return placements


def place_units(document: DocumentFile, *, notes: SchemaNotesFile) -> list[Placement]:
    """Find where each unit of the reading flow goes, by the notes' entries.

    Each piece follows its own physical links unless the section heading
    or an explicit unit entry supplies the destination. A broken link blocks
    fallback to the section or preamble. The first path for each ID counts.
    An exclusion needs a single entry with a reason. Disagreement leaves
    the whole unit unplaced.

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

    routing = _Routing(document, notes=notes)
    return [routing.placement(unit, furniture=False) for unit in document.units]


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

    return [part.text for part in _unit_parts(unit)]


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
