"""Merging the kept window answers into ``domain.json``'s content, and coverage.

Code merges the answers in window order and decides no content:

- Each value is read as the walk of the answer with the schema finds it
  (`walk_answer`). Each record becomes an object, its citation property removed and
  kept as its own citations. A copy requires one printed text. A quote must match
  the cited positions in the window. Unresolved forms yield ``null`` without
  citations or credit.
  Each record remembers the windows whose answers gave it.
- Each verbatim string keeps the styles of the characters it copies, as runs. A
  quote's characters other than whitespace are matched with the printed lines of its
  places, in reading order, as the ``verbatim`` check compares them without whitespace,
  and each takes the style of the character it matches (`pydelity.styles.quote_runs`).
  Whitespace in the quote takes the style of the characters on both sides of it when the
  two have the same style. A string's fill is the fill of the innermost table
  cell or box that holds every place it cites, or ``None`` when that holder has none or
  no box holds them all. A string that copies a whole text also gets the runs of that
  text's plain version, translation and translation's plain version. When
  ``document.json`` was made with the ``styles`` setting off, every string has no runs
  and no fill.
- Objects at the same location merge property by property.
- Collect all original arrays at a location before combining their items. If
  any array contains a record at any depth, only direct records can join.
  Keep other items separate, including nested arrays and all their contents.
  The direct records use key fields when every array containing direct records
  gives the same valid key in its answer's walk. Otherwise use places.
- When no array at that location contains a record, match items one to one
  against the items kept from earlier answers. Equal items must also cite the
  same places for every verbatim string, including those in nested arrays.
  Append each unmatched item. For example, ``[]`` and ``[a, null, null]`` combine
  to ``[a, null, null]``. Arrays never conflict.
- Items that one answer gives are never one item, whatever tells them apart, since
  the model gave them apart. So the items of an answer's array join nothing until
  another answer gives the same array.
- The records of an array told apart by key fields are one item when their key
  fields are equal and they come from different answers. Going through the items in
  order, the kept ones first, a record joins the first group whose key fields equal
  its own and that holds no item from a window it came from, else it starts a group.
  So two records one answer gives with equal key fields stay two, and a later
  answer's record with those key fields joins the first of them. Strings inside
  a key use NFC with whitespace collapsed and trimmed. Numbers compare by
  value, booleans keep their type and array order matters.
- Every key field must be supplied, resolved and valid before merging.
  An explicit null counts when permitted. Other records can join only by
  place with records that also lack a usable key. An item's own places are
  its citations and resolved strings through arrays up to the next record.
  The window's units and its context headings can identify the item. A place of
  page furniture never identifies an item. Its identifying places are those of its
  own places that can identify it and that no other item of the array in its answer
  has among its own. So a record continued in a later window joins the earlier
  window's record through the heading both cite, a unit of the earlier window and
  context of the later one. Going through the items in order, the kept ones first,
  an item joins the first group whose identifying places overlap its own and that
  holds no item from a window it came from, else it starts a group. An item with no
  identifying place merges with nothing.
- ``null`` and another value at one location are one value. The other value is
  kept, and no conflict is listed.
- Any other two values at one location are one value when they are equal as JSON.
  Otherwise the earliest window's value is kept, and a ``values_differ`` issue names
  the object, the property and each value with its window and citations.
- After the merge, each property a record needs and no answer gave gets the empty
  value its schema allows (`empty_values`), which cites nothing. When no answer
  fills anything, the value is the root's empty value, or ``null``.
- An array's merge order is the order its items first appear: answers in window
  order, each answer's items in the order it gives them, and an item merged into an
  earlier one at that one's place. An item's ordering places are, for each answer
  that gave it or an item merged into it, its own places there that lie in that
  window's units, page furniture included, for records and verbatim strings alike.
  Its ordering unit is the earliest of those units in reading order. A key
  field's arrays are ordered from the inside out before matching the record.
  Later matches add support at those positions and leave the order intact.
  An item with no ordering unit, such as
  ``null``, a plain value or a record that cites nothing, takes the key of the
  nearest item before it in merge order that has one, or with none before it, of
  the first item after it that has one. Each array is sorted, stably from its merge
  order, by its items' sort keys, so an item with no ordering unit stays beside its
  neighbors, and an array in which no item has an ordering unit keeps its merge
  order. So items that start in one unit, such as the entries of a table of
  contents printed in two columns or the cells of one table row, keep the order the
  model gave, and an item never moves for a heading it copies from the context or
  for a page tab its window does not hold.

Each object's ID is its key path as compact Unicode JSON with sorted keys.
The path contains literal property names and one segment per array item.
Before filling missing fields, take the key used for grouping, else the earliest
identifying or own place (``$place``), then the final zero-based index
(``$index``). Number all occurrences of a repeated base from one in final
order. Use ``$n`` when every numbered object is distinct from all sibling
bases. If ``$n`` already belongs to the key or a numbered object would
collide, use ``[base, ordinal]`` throughout that group. The filled value is
then validated against the domain schema, and each problem is a ``domain_invalid``
issue. Each object's schema node comes from that validation, where ``required``
holds. The merge never raises on an answer that fails its checks.

Coverage compares surviving scalar contributions with each source component.
Object citations inherited from children do not establish support.
"""

# Standard Library
import re
import unicodedata

from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.evidence import unresolved_links
from pydelity.assembling.schemas import DocumentFile, Text, UnitReading
from pydelity.projecting.places import (
    Place,
    Placement,
    Window,
    local_places,
    ordering_position,
    whitespace_free_form,
)
from pydelity.projecting.positions import _Partial, _Portions
from pydelity.projecting.prompts import citation_property, support_property
from pydelity.projecting.schemas import (
    Citation,
    ConflictValue,
    CoverageComponent,
    CoveragePlace,
    CoverageSection,
    CoverageSupport,
    DomainObject,
    DomainString,
    MergeConflict,
    VerbatimRetry,
    WindowAnswerFile,
    _Destination,
    _ItemSegment,
)
from pydelity.projecting.support import (
    _Origin,
    contributions,
    final_support,
    reading_support,
    split_support,
    unsupported,
    verbatim_support,
)
from pydelity.projecting.validators import (
    AnswerWalk,
    ArrayItems,
    Cited,
    empty_values,
    validate_value,
    walk_answer,
)
from pydelity.proposing.prompts import heading_paths
from pydelity.proposing.validators import escape
from pydelity.review import ReviewIssue
from pydelity.styles import StyledText, StyleRun
from pydelity.utils.fingerprints import canonical_json, comparison_value, same_json

# A JSON Schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

# A value of an answer, or of the merge.
type _Value = _Array | _Object | _Plain | _String

# The window of an empty value the fill adds, which no answer gave.
_NO_WINDOW = ""

# Each run of whitespace, which counts as one space in a key's key form.
_WHITESPACE = re.compile(r"\s+")


@dataclass
class _Array:
    """An array of an answer, or of the merge.

    Attributes
    ----------
    items
        Its items.
    rule
        What the array asks of its items.
    window
        The window whose answer gave it.
    pending
        Later arrays at this location, in window order, until grouping.
    record
        The enclosing record's citations in the original answer.
    segments
        One path segment per item after sorting and before filling.
    """

    items: list[_Value]
    rule: ArrayItems
    window: str
    pending: list["_Array"] = field(default_factory=list)
    record: tuple[str, ...] = ()
    segments: list[_ItemSegment] = field(default_factory=list)


@dataclass(frozen=True)
class _Context:
    """What reading one answer needs.

    Attributes
    ----------
    candidates
        Records with all key fields present in the submitted answer.
    cite
        The citation property's name.
    places
        The window's visible places, by reference.
    units
        The window's units, page furniture included.
    walk
        What walking the answer with the schema found.
    window
        The window's ID.
    """

    cite: str
    support: str
    origins: Mapping[str, list[_Origin]]
    places: Mapping[str, Place]
    units: frozenset[str]
    walk: AnswerWalk
    window: str
    candidates: dict[str, "_Object"] = field(default_factory=dict)


@dataclass
class _Emit:
    """What writing the merged value out collects.

    Attributes
    ----------
    places
        Every place of ``document.json``, by reference.
    styles
        Whether the strings keep runs and fills, as ``document.json`` records the
        ``styles`` setting.
    citations
        Each object's citations in ``domain.json``, by the object's ``id()``.
    holders
        Each object that holds conflicting values, with its ID and JSON Pointer,
        in pre-order.
    objects
        Each object of the value, with its JSON Pointer and key path, in pre-order.
    partials
        Pieces of printed characters quoted at the surviving pointers.
    strings
        Each verbatim string of the value, in pre-order.
    support
        Surviving contributions at their final pointers.
    """

    places: Mapping[str, Place]
    styles: bool
    citations: dict[int, list[str]] = field(default_factory=dict)
    holders: "list[tuple[_Object, str, str]]" = field(default_factory=list)
    objects: "list[tuple[_Object, str, list[str | _ItemSegment]]]" = field(
        default_factory=list
    )
    partials: list[tuple[str, _Partial]] = field(default_factory=list)
    support: list[CoverageSupport] = field(default_factory=list)
    strings: list[DomainString] = field(default_factory=list)


@dataclass
class _Group:
    """The items of an array that are one item, as `_groups` gathers them.

    It holds at most one item from each window, since items that one answer gives
    are never one item.

    Attributes
    ----------
    indexes
        The items, by index, in order.
    places
        The identifying places of its items told apart by places.
    windows
        The windows its records came from.
    """

    indexes: list[int]
    places: set[str] = field(default_factory=set)
    windows: set[str] = field(default_factory=set)


@dataclass
class _Object:
    """An object of an answer, or of the merge.

    Attributes
    ----------
    citations
        Its own citations: the places its citation property names that are in
        ``document.json``, in the order first given.
    conflicts
        For each property, the values other answers gave that differ from the kept
        one.
    fallback
        An array record's original places when none can identify it.
        Keep direct copies and quotes even when another spelling is retained.
    identifying
        For an item of an array, its identifying places: those of its own places
        that can identify it and that no other item of the array in its answer has
        among its own, in the order first given. Those of the items merged into it
        are added.
    key
        The ordered key used for grouping and publication, when applicable.
    key_valid
        Whether the original answer supplied and resolved a valid key.
        The other contributors still have to agree on its fields.
    ordering
        The first owned unit position among the record's contributors.
    properties
        Its properties, the citation property left out.
    record
        The first answer's own citations before combining records.
    window
        The window whose answer gave it first.
    windows
        The windows whose answers gave it.
    """

    citations: dict[str, None]
    conflicts: dict[str, list[_Value]]
    identifying: dict[str, None]
    key: dict[str, JsonValue] | None
    ordering: tuple[int, ...] | None
    properties: dict[str, _Value]
    window: str
    windows: set[str]
    fallback: dict[str, None] = field(default_factory=dict)
    key_valid: bool = False
    record: tuple[str, ...] = ()


@dataclass(frozen=True)
class _Plain:
    """A value of an answer that is neither an object, an array nor a verbatim string.

    Attributes
    ----------
    citations
        The own citations of the object that holds it in its answer.
    matched
        Support from equal values in later answers.
    origins
        This window's verified sources for the value.
    portions
        Positions used by matching verbatim answers, by leaf.
    value
        The value as the answer gives it.
    window
        The window whose answer gave it.
    """

    citations: tuple[str, ...]
    value: JsonValue
    window: str
    matched: tuple[_Origin, ...] = ()
    origins: tuple[_Origin, ...] = ()
    portions: _Portions = ()


@dataclass(frozen=True)
class _String:
    """A verbatim string of an answer, resolved to its text.

    Attributes
    ----------
    citations
        The places it copies or quotes that are in ``document.json``.
    matched
        Support from equal values in later answers.
    ordering
        The first owned unit position when the string is an array item.
    origins
        This window's verified sources for the text.
    portions
        Positions used by this string and matching verbatim answers, by leaf.
    reading
        Table and ranges of an accepted crossing quote, in writing order.
    runs
        The runs of ``text``, from the printed characters it copies or quotes.
    text
        The text, or ``None`` for a copy of a place that is not in
        ``document.json`` or an object that is neither a copy nor a quote.
    whole
        The one printed text of the place it copies whole, else ``None``.
    window
        The window whose answer gave it.
    """

    citations: tuple[str, ...]
    ordering: tuple[int, ...] | None
    reading: tuple[str, UnitReading] | None
    runs: tuple[StyleRun, ...]
    text: str | None
    whole: Text | None
    window: str
    matched: tuple[_Origin, ...] = ()
    origins: tuple[_Origin, ...] = ()
    portions: _Portions = ()


def _array_citations(value: _Array, *, emit: _Emit) -> list[str]:
    """Collect child citations when the enclosing object has none.

    Parameters
    ----------
    value
        The array.
    emit
        What writing the value out has collected.

    Returns
    -------
    list[str]
        Each item's citations, each place once, in reading order.
    """

    found: dict[str, None] = {}
    for item in value.items:
        found.update(dict.fromkeys(_value_citations(item, emit=emit)))
    return _in_order(found, places=emit.places)


def _citations(
    references: Sequence[str], *, places: Mapping[str, Place]
) -> list[Citation]:
    """Give places as citations with their pages.

    Parameters
    ----------
    references
        The places, each in ``document.json``.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    list[Citation]
        One citation for each place, in the order given.
    """

    return [
        Citation(pages=list(places[reference].pages), place=reference)
        for reference in references
    ]


def _combine(kept: _Value, given: _Value) -> _Value | None:
    """Merge a value into the one kept at the same location, when they can be one.

    Parameters
    ----------
    kept
        The value kept, changed in place when two objects or two arrays merge.
    given
        The value another answer, or another item, gives.

    Returns
    -------
    _Value | None
        The value to keep when the two are one value: two objects, two arrays,
        ``null`` and any value, or two values equal as JSON. ``None`` when they
        conflict.
    """

    if _null(given):
        return kept
    if _null(kept):
        return given
    if isinstance(kept, _Object) and isinstance(given, _Object):
        _merge_objects(given=given, kept=kept)
        return kept
    if isinstance(kept, _Array) and isinstance(given, _Array):
        # A later answer can change both whether records occur and which
        # fields identify them. Keep every original item until then.
        kept.pending.append(given)
        return kept
    if not same_json(other=_json(given), value=_json(kept)):
        return None
    return _with_support(given=given, kept=kept)


def _combined(kept: Sequence[_Value], given: Sequence[_Value]) -> list[_Value]:
    """Combine the items of two arrays that hold no record.

    Parameters
    ----------
    kept
        The kept array's items.
    given
        The other array's items.

    Returns
    -------
    list[_Value]
        The kept items, then each given item that equals no kept item not yet
        matched, as JSON and, for a verbatim string, by the places it cites. Each
        kept item matches at most one given item, and given items never match each
        other, so ``[]`` and ``[a, null, null]`` combine to ``[a, null, null]``. A
        verbatim string that equals a kept one adds its ordering places to that
        one's.
    """

    combined = list(kept)
    matched: set[int] = set()
    for item in given:
        index = next(
            (
                index
                for index, other in enumerate(kept)
                if index not in matched and _same_item(item=item, other=other)
            ),
            None,
        )
        if index is None:
            combined.append(item)
            continue
        matched.add(index)
        combined[index] = _with_support(given=item, kept=kept[index])
    return combined


def _conflict_citations(
    value: _Value, *, places: Mapping[str, Place]
) -> list[Citation]:
    """Locate the contents of one alternative in reading order."""

    pages: dict[str, set[int]] = {}
    for key, indices in _conflict_sources(value, places=places):
        pages.setdefault(key, set()).update(indices)
    if not pages:
        record = (
            value.record if isinstance(value, _Array | _Object) else value.citations
        )
        return _citations(_in_order(record, places=places), places=places)
    return [
        Citation(pages=sorted(pages[key]), place=key)
        for key in _in_order(pages, places=places)
    ]


def _conflict_issue(conflict: MergeConflict) -> ReviewIssue:
    """Put a merge conflict on the review list.

    Parameters
    ----------
    conflict
        The conflict.

    Returns
    -------
    ReviewIssue
        A ``values_differ`` issue that names the object, the property and each value
        with its window and citations.
    """

    windows = ", ".join(value.window for value in conflict.values)
    where = conflict.pointer or "the root"
    kept = conflict.values[0]
    if isinstance(kept.value, list | dict):
        kind = "array" if isinstance(kept.value, list) else "record"
        selection = f"The kept {kind} starts in {kept.window}"
    else:
        selection = f"The value from {kept.window} is kept"
    return ReviewIssue(
        check="values_differ",
        details={
            "object": conflict.object,
            "pointer": conflict.pointer,
            "property": conflict.property,
            "values": [value.model_dump(mode="json") for value in conflict.values],
        },
        item_id=None,
        left_because=None,
        message=(
            f"values_differ: at {where}, the answers of {windows} give different "
            f"values. {selection}"
        ),
        page_index=None,
        step="projection",
    )


def _conflict_sources(
    value: _Value, *, places: Mapping[str, Place]
) -> Iterator[tuple[str, Sequence[int]]]:
    """Find the original sources of the leaves shown in one alternative.

    The first window selects an array or record. Other windows can supply
    its items or fields. Follow those children, using each scalar's own
    origins without the extra support from later equal answers.
    """

    if isinstance(value, _Array | _Object):
        children = (
            value.items if isinstance(value, _Array) else value.properties.values()
        )
        for child in children:
            yield from _conflict_sources(child, places=places)
        return

    if isinstance(value, _String) and not value.origins:
        # A quote can identify a cell even when repeated text leaves
        # no character position certain enough for coverage.
        for citation in _string_citations(value, places=places):
            yield citation.place, citation.pages
        return

    for origin in value.origins:
        if isinstance(origin, CoverageSupport):
            # A reading can use just one page of a continued cell.
            yield origin.place, origin.pages
            if origin.cell is not None:
                yield origin.cell, places[origin.cell].pages
        else:
            yield origin.place, places[origin.place].pages


def _conflict_value(value: _Value, *, emit: _Emit) -> ConflictValue:
    """Describe one of the values answers gave for a field.

    Parameters
    ----------
    value
        The value.
    emit
        What writing the value out has collected.

    Returns
    -------
    ConflictValue
        The value as JSON, its window and its citations.
    """

    return ConflictValue(
        citations=_conflict_citations(value, places=emit.places),
        value=_json(value),
        window=value.window,
    )


def _conflicts(
    emit: _Emit, *, root: _Value | None, root_values: Sequence[_Value]
) -> list[MergeConflict]:
    """List each field that answers gave different values.

    Parameters
    ----------
    emit
        What writing the value out has collected.
    root
        The root kept.
    root_values
        The roots other answers gave that differ from it.

    Returns
    -------
    list[MergeConflict]
        The root's conflict first, then each field's in pre-order, the kept value
        first among each conflict's values.
    """

    found = []
    fields: list[tuple[_Value, Sequence[_Value], str, str, str | None]] = []
    if root is not None:
        fields.append((root, root_values, canonical_json([]), "", None))
    for holder, object_id, pointer in emit.holders:
        fields.extend(
            (
                holder.properties[name],
                values,
                object_id,
                f"{pointer}/{escape(name)}",
                name,
            )
            for name, values in holder.conflicts.items()
        )
    for kept, values, object_id, pointer, name in fields:
        others = [
            value
            for value in values
            if not same_json(other=_json(value), value=_json(kept))
        ]
        if others:
            found.append(
                MergeConflict(
                    object=object_id,
                    pointer=pointer,
                    property=name,
                    values=[
                        _conflict_value(value, emit=emit) for value in [kept, *others]
                    ],
                )
            )
    return found


def _coverage_place(
    gap: CoverageComponent,
    *,
    partly: bool,
    placement: Placement,
    text: str,
    window: str | None,
) -> CoveragePlace:
    """Keep placement decisions even when a heading also supplied context."""

    outcome = placement.outcome
    reason = "uncited" if outcome == "placed" else outcome
    return CoveragePlace(
        **gap.model_dump(),
        destinations=list(placement.destinations),
        entry_reason=placement.reason if outcome == "left_out" else None,
        path=placement.path if outcome in ("placed", "unknown_path") else None,
        reason="partly_cited" if partly and outcome == "placed" else reason,
        text=text,
        window=window if outcome == "placed" else None,
    )


def _domain_objects(emit: _Emit, *, walk: AnswerWalk) -> list[DomainObject]:
    """Describe each object of the merged value for ``domain.json``.

    Parameters
    ----------
    emit
        What writing the value out has collected.
    walk
        The validation of the value, from `validate_value`, which gives each object
        its schema node.

    Returns
    -------
    list[DomainObject]
        Each object with its ID, key path, JSON Pointer, schema node and citations,
        in pre-order.
    """

    found = []
    for value, pointer, key_path in emit.objects:
        record = walk.cited.get(pointer)
        found.append(
            DomainObject(
                citations=_citations(
                    _object_citations(value, emit=emit), places=emit.places
                ),
                id=canonical_json(key_path),
                key_path=key_path,
                pointer=pointer,
                schema_path=record.schema_path if record is not None else None,
            )
        )
    return found


def _earliest(positions: Iterable[tuple[int, ...] | None]) -> tuple[int, ...] | None:
    """Find the earliest owned position, ignoring items without one."""

    return min(
        (position for position in positions if position is not None), default=None
    )


def _emit(
    emit: _Emit, value: _Value, *, at: str, key_path: list[str | _ItemSegment]
) -> JsonValue:
    """Write a merged value out as JSON, and record its objects and strings.

    Parameters
    ----------
    emit
        What writing the value out collects.
    value
        The value.
    at
        Its JSON Pointer in ``domain.json``'s ``value``.
    key_path
        Its key path, for an object.

    Returns
    -------
    JsonValue
        The value as JSON, each array sorted.
    """

    if isinstance(value, _Object):
        emit.objects.append((value, at, key_path))
        if value.conflicts:
            emit.holders.append((value, canonical_json(key_path), at))
        return {
            name: _emit(
                emit, child, at=f"{at}/{escape(name)}", key_path=[*key_path, name]
            )
            for name, child in value.properties.items()
        }
    if isinstance(value, _Array):
        return [
            _emit(emit, item, at=f"{at}/{index}", key_path=[*key_path, segment])
            for index, (item, segment) in enumerate(
                zip(value.items, value.segments, strict=True)
            )
        ]
    scalar = value.text if isinstance(value, _String) else value.value
    origins = value.origins + value.matched
    for part in final_support(
        origins, places=emit.places, portions=value.portions, value=scalar
    ):
        if isinstance(part, _Partial):
            emit.partials.append((at, part))
        else:
            emit.support.append(part.model_copy(update={"pointer": at}))
    if isinstance(value, _String) and value.text is not None:
        emit.strings.append(
            _string_record(value, at=at, places=emit.places, styles=emit.styles)
        )
    return scalar


def _fill(
    root: _Value | None, *, holders: Mapping[str, _Object], schema: _Node
) -> _Value | None:
    """Give each property a record needs and no answer gave its empty value.

    Parameters
    ----------
    root
        The merged root, changed in place, or ``None`` when no answer fills
        anything.
    holders
        The merged records by final pointer.
    schema
        The domain schema in use.

    Returns
    -------
    _Value | None
        The filled root: the root's empty value when no answer fills anything and
        it has one other than ``null``, else ``root``.
    """

    for empty in empty_values(None if root is None else _json(root), schema=schema):
        if empty.holder is None or empty.name is None:
            root = _from_json(empty.value)
            continue
        holders[empty.holder].properties[empty.name] = _from_json(empty.value)
    return root


def _from_json(value: JsonValue) -> _Value:
    """Make a value of the merge from an empty value the fill gives.

    Parameters
    ----------
    value
        The empty value.

    Returns
    -------
    _Value
        An object, an array or a plain value that cites nothing and that no window
        gave.
    """

    if isinstance(value, dict):
        return _Object(
            citations={},
            conflicts={},
            identifying={},
            key=None,
            ordering=None,
            properties={name: _from_json(child) for name, child in value.items()},
            window=_NO_WINDOW,
            windows=set(),
        )
    if isinstance(value, list):
        return _Array(
            items=[_from_json(child) for child in value],
            rule=ArrayItems(),
            window=_NO_WINDOW,
        )
    return _Plain(citations=(), value=value, window=_NO_WINDOW)


def _groups(items: Sequence[_Value]) -> list[list[int]]:
    """Group the records of an array that are one item.

    Parameters
    ----------
    items
        The items, the kept ones first.

    Returns
    -------
    list[list[int]]
        Each group's items by index, in order, the groups in the order of their first
        items. Items that one answer gives are never in one group. A record with key
        fields joins the first group whose key fields equal its own and that holds
        no item from a window it came from. A record told apart by places joins the
        first group whose identifying places overlap its own and that holds no item
        from a window it came from. An item that is not a record is a group by
        itself.

    Examples
    --------
    Two cards one answer gives with one title stay two, and another answer's card
    with that title joins the first:

    >>> def card(window: str) -> _Object:
    ...     title = _Plain(citations=(), value="Week 4 overview", window=window)
    ...     return _Object(
    ...         citations={},
    ...         conflicts={},
    ...         identifying={},
    ...         key={"title": "Week 4 overview"},
    ...         ordering=None,
    ...         properties={"title": title},
    ...         window=window,
    ...         windows={window},
    ...     )
    >>> _groups([card("section:a"), card("section:a"), card("section:b")])
    [[0, 2], [1]]
    """

    groups: list[_Group] = []
    keyed: dict[str, list[_Group]] = {}
    for index, item in enumerate(items):
        key = (
            canonical_json(item.key)
            if isinstance(item, _Object) and item.key is not None
            else None
        )
        if isinstance(item, _Object) and key is not None:
            group = next(
                (
                    group
                    for group in keyed.get(key, [])
                    if group.windows.isdisjoint(item.windows)
                ),
                None,
            )
        else:
            group = _place_group(item, groups=groups)
        if group is None:
            group = _Group(indexes=[])
            groups.append(group)
            if key is not None:
                keyed.setdefault(key, []).append(group)
        group.indexes.append(index)
        if isinstance(item, _Object):
            group.windows.update(item.windows)
            if key is None:
                group.places.update(item.identifying)
    return [group.indexes for group in groups]


def _holder_fill(
    references: Sequence[str], *, places: Mapping[str, Place]
) -> str | None:
    """Give the fill of the innermost table cell or box that holds every given place.

    Parameters
    ----------
    references
        The places, each in ``places``.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    str | None
        The innermost common holder's fill, or ``None`` when it has none, when no
        cell or box holds every place, or when no place is given.
    """

    paths = [path for ref in references for path in places[ref].holders]
    if not paths or not all(paths):
        return None
    # A cell has one assembled fill, copied from its first source.
    first, fill = paths[0][0]
    if all(ref == first for ref in references):
        return fill

    common = set.intersection(*({key for key, _ in path} for path in paths))
    if not common:
        return None
    # A shared ID is insufficient when two pieces reverse the nesting order.
    orders = {tuple(key for key, _ in path if key in common) for path in paths}
    if len(orders) != 1:
        return None
    order = orders.pop()
    if len(order) != len(common):
        return None
    colors = {color for path in paths for key, color in path if key == order[0]}
    return colors.pop() if len(colors) == 1 else None


def _holds_records(value: _Array) -> bool:
    """Tell whether an array contains a record at any depth."""

    return any(
        isinstance(item, _Object) or (isinstance(item, _Array) and _holds_records(item))
        for item in value.items
    )


def _identify(items: list[_Value], *, at: str, context: _Context) -> None:
    """Collect candidate keys and keep identification separate from ordering.

    A place of an item can identify it when it is in one of the window's units or a
    heading unit of the window's context, and is not page furniture. Its ordering
    places are those of its places in the window's units, page furniture included.

    Parameters
    ----------
    items
        The array's items. Each record is changed in place, and each verbatim string
        is replaced by one with its ordering position.
    at
        The array's JSON Pointer in the answer.
    context
        What reading the answer needs.
    """

    for index, item in enumerate(items):
        references = _item_places(item)
        ordering = ordering_position(
            places=context.places, references=references, units=context.units
        )
        if isinstance(item, _Object):
            pointer = f"{at}/{index}"
            item.identifying = dict.fromkeys(context.walk.identifying.get(pointer, ()))
            if not item.identifying:
                item.fallback = references
            if pointer in context.walk.key_fields:
                context.candidates[pointer] = item
            item.ordering = ordering
        elif isinstance(item, _String):
            items[index] = replace(item, ordering=ordering)


def _in_order(references: Collection[str], *, places: Mapping[str, Place]) -> list[str]:
    """Sort places in reading order.

    Parameters
    ----------
    references
        The places, each in ``document.json``.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    list[str]
        The places in reading order.
    """

    return sorted(references, key=lambda reference: places[reference].position)


def _index_records(
    value: _Value, *, at: str, places: Mapping[str, Place]
) -> dict[str, _Object]:
    """Index the sorted records and fix each array's segments before filling.

    Parameters
    ----------
    value
        The merged value.
    at
        Its JSON Pointer.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    dict[str, _Object]
        The records that can receive missing properties, by final pointer.
    """

    found: dict[str, _Object] = {}
    if isinstance(value, _Object):
        found[at] = value
        for name, child in value.properties.items():
            found.update(
                _index_records(child, at=f"{at}/{escape(name)}", places=places)
            )
    elif isinstance(value, _Array):
        value.segments = _numbered(
            [
                _segment(item, index=index, places=places)
                for index, item in enumerate(value.items)
            ]
        )
        for index, item in enumerate(value.items):
            found.update(_index_records(item, at=f"{at}/{index}", places=places))
    return found


def _item_places(item: _Value) -> dict[str, None]:
    """Give an array item's own places.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    dict[str, None]
        A record's citations and its verbatim strings', a verbatim string's
        citations, or nothing for any other item.
    """

    if isinstance(item, _Object):
        return _own_places(item)
    if isinstance(item, _String):
        return dict.fromkeys(item.citations)
    return {}


def _json(value: _Value) -> JsonValue:
    """Give a value as JSON, with each verbatim string as its text.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    JsonValue
        The value, its arrays in their current order.
    """

    if isinstance(value, _Object):
        return {name: _json(child) for name, child in value.properties.items()}
    if isinstance(value, _Array):
        return [_json(item) for item in value.items]
    if isinstance(value, _String):
        return value.text
    return value.value


def _key_form(value: str) -> str:
    r"""Normalize a string inside a record key.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    str
        A string after NFC normalization, with each run of whitespace as one space and
        none at the ends.

    Examples
    --------
    >>> _key_form("  Grade\n 3 ")
    'Grade 3'
    """

    return _WHITESPACE.sub(" ", unicodedata.normalize("NFC", value)).strip()


def _link_gap(
    figure: str,
    *,
    owner: Placement | None,
    places: Mapping[str, Place],
    routes: Mapping[str, Placement],
    source: tuple[str, Sequence[int]],
) -> tuple[CoverageComponent, Placement] | None:
    """Keep the source cell and both endpoints' placement failures together."""

    cell, pages = source
    target = places.get(figure)
    picture = target if target and target.unit and target.unit.figure else None
    route = routes.get(figure) if picture else None
    endpoints = [p for p in (owner, route) if p is not None]
    if any(p.outcome == "left_out" for p in endpoints):
        return None

    gap = CoverageComponent(
        cell=cell,
        component="figure_link",
        pages=sorted(set(pages).union(picture.pages if picture else ())),
        place=figure,
    )
    if picture is None:
        # A missing picture has no node or window of its own. The table's
        # mapping cannot place it, even when its ID names a different unit.
        missing = tuple(
            _Destination(
                page_index=page,
                path=None,
                reason="The cell names a missing picture.",
                status="not_placed",
            )
            for page in pages
        )
        route = Placement(
            destinations=missing,
            outcome="not_placed",
            path=None,
            reason=None,
            section=owner.section if owner else None,
            unit=owner.unit if owner else figure,
        )
        endpoints.append(route)
    if not endpoints:
        return None
    failed = [p for p in endpoints if p.outcome != "placed"]
    if not failed:
        return gap, endpoints[-1]
    destinations = tuple(piece for p in failed for piece in p.destinations)
    return gap, replace(failed[0], destinations=destinations)


def _link_gaps(
    place: Place,
    *,
    credited: Mapping[str, list[CoverageSupport]],
    places: Mapping[str, Place],
    routes: Mapping[str, Placement],
) -> list[tuple[CoverageComponent, Placement]]:
    """Require each assembled edge unless either endpoint was deliberately excluded."""

    unit = place.unit
    if not unit or not unit.table:
        return []
    found = []
    for i, row in enumerate(unit.table.rows):
        for j, source in enumerate(row):
            cell = f"{unit.id}/r{i}/c{j}"
            for figure in dict.fromkeys(source.figures):
                link = _link_gap(
                    figure,
                    owner=routes[unit.id],
                    places=places,
                    routes=routes,
                    source=(cell, places[cell].pages),
                )
                if link is None:
                    continue
                _, route = link
                if route.outcome == "placed" and any(
                    part.component == "figure_link" and part.cell == cell
                    for part in credited.get(figure, ())
                ):
                    continue
                found.append(link)
    return found


def _merge_arrays(value: _Value) -> None:
    """Order keys before grouping and other arrays after their parents join.

    Each key field has already reached its final order when its record
    joins a group. Visit only the remaining fields of that record.
    """

    if isinstance(value, _Object):
        for name, child in value.properties.items():
            if value.key is None or name not in value.key:
                _merge_arrays(child)
    elif isinstance(value, _Array):
        if value.pending:
            _merge_contributors(value)
        elif value.rule.keys:
            _prepare_keys(items=value.items, keys=value.rule.keys)
        for item in value.items:
            _merge_arrays(item)
        value.items = _sorted(value.items)


def _merge_contributors(kept: _Array) -> None:
    """Combine the original arrays at one location in window order."""

    arrays = [kept, *kept.pending]
    kept.pending.clear()
    if not any(_holds_records(array) for array in arrays):
        for other in arrays[1:]:
            kept.items = _combined(given=other.items, kept=kept.items)
        return

    # A nested record rules out multiset combination, but only the
    # records directly in this array use its key.
    rule = ArrayItems.common(
        array.rule.keys
        for array in arrays
        if any(isinstance(item, _Object) for item in array.items)
    )
    items = [item for array in arrays for item in array.items]
    if rule.keys:
        _prepare_keys(items=items, keys=rule.keys)
    kept.items = _merge_items(items)


def _merge_items(items: list[_Value]) -> list[_Value]:
    """Merge the records of an array that are one item.

    Parameters
    ----------
    items
        The items, the kept ones first.

    Returns
    -------
    list[_Value]
        One item for each group of `_groups`, the group's first item with the others
        merged into it, in the order of the groups' first items. Items that one
        answer gives are never merged with each other. Items grouped by their key
        fields keep the first spelling of each key and the support from every
        matching key.
    """

    merged = []
    for group in _groups(items):
        base = items[group[0]]
        for index in group[1:]:
            _combine(given=items[index], kept=base)
        merged.append(base)
    return merged


def _merge_objects(kept: _Object, given: _Object) -> None:
    """Merge an object into the one kept at the same location, property by property.

    Parameters
    ----------
    kept
        The object kept, changed in place.
    given
        The object another answer, or another item, gives.
    """

    _merge_sources(given=given, kept=kept)
    for name, value in given.properties.items():
        if name not in kept.properties:
            kept.properties[name] = value
            continue
        if kept.key is not None and name in kept.key:
            kept.properties[name] = _with_support(
                given=value, kept=kept.properties[name]
            )
            continue
        merged = _combine(given=value, kept=kept.properties[name])
        if merged is None:
            kept.conflicts.setdefault(name, []).append(value)
        else:
            kept.properties[name] = merged
    for name, values in given.conflicts.items():
        kept.conflicts.setdefault(name, []).extend(values)


def _merge_sources(*, given: _Object, kept: _Object) -> None:
    """Keep the sources of both records, including matches inside a key.

    A parent key fixes the positions of its nested records. Their own
    identifiers still need the same ordered fields from every contributor.
    Falling back to places here leaves the parent and its order intact.
    """

    kept.citations.update(given.citations)
    kept.identifying.update(given.identifying)
    kept.fallback.update(given.fallback)
    kept.ordering = _earliest((kept.ordering, given.ordering))
    kept.windows.update(given.windows)
    if kept.key is not None and (
        given.key is None or tuple(kept.key) != tuple(given.key)
    ):
        kept.key = None


def _null(value: _Value) -> bool:
    """Tell whether a value is ``null``.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    bool
        Whether it is ``null`` as given, or a verbatim string that resolved to
        ``null``.
    """

    return (isinstance(value, _Plain) and value.value is None) or (
        isinstance(value, _String) and value.text is None
    )


def _numbered(segments: Sequence[dict[str, JsonValue]]) -> list[_ItemSegment]:
    """Distinguish repeated bases without overwriting user fields or sibling IDs.

    Parameters
    ----------
    segments
        The base for every item, in final order.

    Returns
    -------
    list[_ItemSegment]
        One segment per item. Use a pair for the entire group if any
        occurrence cannot safely use ``$n``.

    Examples
    --------
    >>> _numbered([{"$place": "u1"}, {"$index": 1}, {"$place": "u1"}])
    [{'$place': 'u1', '$n': 1}, {'$index': 1}, {'$place': 'u1', '$n': 2}]
    >>> _numbered([{"$n": 1}, {"$n": 1}, {"$n": 2}])
    [[{'$n': 1}, 1], [{'$n': 1}, 2], {'$n': 2}]
    """

    groups: dict[str, list[int]] = {}
    for index, base in enumerate(segments):
        groups.setdefault(canonical_json(base), []).append(index)

    numbered: list[_ItemSegment] = list(segments)
    for positions in groups.values():
        if len(positions) == 1:
            continue
        base = segments[positions[0]]
        use_pair = "$n" in base or any(
            canonical_json(base | {"$n": ordinal}) in groups
            for ordinal in range(1, len(positions) + 1)
        )
        for ordinal, index in enumerate(positions, start=1):
            numbered[index] = [base, ordinal] if use_pair else base | {"$n": ordinal}
    return numbered


def _object_citations(value: _Object, *, emit: _Emit) -> list[str]:
    """Give an object's citations in ``domain.json``.

    Parameters
    ----------
    value
        The object.
    emit
        What writing the value out has collected.

    Returns
    -------
    list[str]
        Its own citations and its verbatim strings', in reading order; when there
        are none, those of the objects inside it.
    """

    found = emit.citations.get(id(value))
    if found is not None:
        return found
    own = _own_places(value)
    if not own:
        for child in value.properties.values():
            own.update(dict.fromkeys(_value_citations(child, emit=emit)))
    found = _in_order(own, places=emit.places)
    emit.citations[id(value)] = found
    return found


def _ordering_unit(item: _Value) -> tuple[int, ...] | None:
    """Use only the item's own places in the units its answers held.

    Direct copies and quotes can occur inside arrays. A nested record
    has its own places and cannot supply its parent's position.
    """

    if isinstance(item, _Object | _String):
        return item.ordering
    if isinstance(item, _Array):
        return _earliest(
            _ordering_unit(child)
            for child in item.items
            if not isinstance(child, _Object)
        )
    return None


def _own_places(value: _Object) -> dict[str, None]:
    """Give an object's own places: its citations and its verbatim strings'.

    Parameters
    ----------
    value
        The object.

    Returns
    -------
    dict[str, None]
        The places, each once, in the order first given. The strings are its
        properties' and those in its arrays of strings.
    """

    found = dict(value.citations)
    for child in value.properties.values():
        found.update(dict.fromkeys(_string_places(child)))
    return found


def _place_group(item: _Value, *, groups: Sequence[_Group]) -> _Group | None:
    """Find the group a record told apart by places joins.

    Parameters
    ----------
    item
        The item.
    groups
        The groups so far, in order.

    Returns
    -------
    _Group | None
        The first group whose identifying places overlap the item's and that holds
        no item from a window the item came from, or ``None`` for an item that is
        not a record or joins none.
    """

    if not isinstance(item, _Object) or not item.identifying:
        return None
    return next(
        (
            group
            for group in groups
            if not group.places.isdisjoint(item.identifying)
            and group.windows.isdisjoint(item.windows)
        ),
        None,
    )


def _prepare_keys(*, items: Sequence[_Value], keys: tuple[str, ...]) -> None:
    """Order each valid key's descendants before comparing the records.

    Wait for a common rule so arrays in a rejected candidate retain
    their original merge order. Each accepted key belongs to one answer
    here, even when several records will later contribute support.
    """

    for item in items:
        if not isinstance(item, _Object) or not item.key_valid:
            continue
        for name in keys:
            _merge_arrays(item.properties[name])
        item.key = {
            name: comparison_value(
                strings=_key_form, value=_json(item.properties[name])
            )
            for name in keys
        }


def _read(
    value: JsonValue, *, at: str, context: _Context, holder: tuple[str, ...]
) -> _Value:
    """Read a value of an answer, with what walking it with the schema found.

    Parameters
    ----------
    value
        The value.
    at
        Its JSON Pointer in the answer.
    context
        What reading the answer needs.
    holder
        The own citations of the object that holds it.

    Returns
    -------
    _Value
        An object for a record, a resolved verbatim string for a copy or a quote,
        ``null`` for an object that is neither, an array with its records'
        identifying places found, or any other value as given.
    """

    found = context.walk.cited.get(at)
    if found is not None and found.kind != "object":
        return _resolve(found, context=context)
    if isinstance(value, dict):
        # A malformed wrapper has no resolved value. Keep bare scalars
        # as submitted even when they cannot supply verbatim evidence.
        if found is None and at in context.walk.bad_forms:
            return _unresolved(context)
        own = tuple(
            reference
            for reference in dict.fromkeys(found.places if found is not None else ())
            if reference in context.places
        )
        return _Object(
            citations=dict.fromkeys(own),
            conflicts={},
            identifying={},
            key=None,
            ordering=None,
            properties={
                name: _read(
                    child, at=f"{at}/{escape(name)}", context=context, holder=own
                )
                for name, child in value.items()
                if name not in (context.cite, context.support)
            },
            record=own,
            window=context.window,
            windows={context.window},
        )
    if isinstance(value, list):
        items = [
            _read(child, at=f"{at}/{index}", context=context, holder=holder)
            for index, child in enumerate(value)
        ]
        _identify(items, at=at, context=context)
        return _Array(
            items=items,
            record=holder,
            rule=context.walk.arrays.get(at, ArrayItems()),
            window=context.window,
        )
    return _Plain(
        citations=holder,
        origins=tuple(context.origins.get(at, ())),
        value=value,
        window=context.window,
    )


def _reading_string(cited: Cited, *, context: _Context) -> _String:
    """Use the checked cell slices, including on replay of a saved answer."""

    reading = cited.sequence
    if reading is None or cited.reading is None:
        return _unresolved(context)
    table, _ = cited.reading
    text = StyledText(text="")
    portions = []
    start = 0
    for piece in reading.pieces:
        source = context.places[piece.place(table)].texts[0]
        part = StyledText(text=source.text, runs=tuple(source.styles)).slice(
            end=piece.end, start=piece.start
        )
        text = StyledText.join([text, part], separator=piece.separator)
        end = start + len(whitespace_free_form(piece.text))
        portions.append((piece.place(table), range(start, end)))
        start = end
    # Pieces joined without a space can compose into one character.
    # Keep their source ranges without assigning uncertain scalar offsets.
    if start != len(whitespace_free_form(text.text)):
        portions.clear()
    return _String(
        citations=cited.places,
        ordering=None,
        origins=tuple(
            part
            for piece in reading.pieces
            for part in reading_support(
                context.places[piece.place(table)],
                end=piece.end,
                page=piece.source.page_index,
                start=piece.start,
            )
        ),
        portions=tuple(portions),
        reading=(table, reading),
        runs=text.runs,
        text=text.text,
        whole=None,
        window=context.window,
    )


def _resolve(cited: Cited, *, context: _Context) -> _String:
    """Resolve a copy or quote against the same printed positions as the check.

    Parameters
    ----------
    cited
        The copy or quote.
    context
        The window's visible places.

    Returns
    -------
    _String
        The resolved text and its sources. An invalid reference, copy or quote
        supplies no text, styles, citations or support.
    """

    if cited.reading is not None:
        return _reading_string(cited, context=context)

    source = cited.passage
    if source is None or source.offsets is None:
        return _unresolved(context)

    references = tuple(dict.fromkeys(cited.places))
    if cited.quote is None:
        printed = source.parts[0].text
        text = printed.text
        runs = tuple(printed.styles)
    else:
        text = cited.quote
        runs = source.runs

    return _String(
        citations=references,
        ordering=None,
        origins=(
            *verbatim_support(
                source.offsets, copy=cited.quote is None, places=context.places
            ),
            *source.partials,
        ),
        portions=source.portions,
        reading=None,
        runs=runs,
        text=text,
        whole=source.whole,
        window=context.window,
    )


def _same_item(item: _Value, other: _Value) -> bool:
    """Tell whether two items of arrays that hold no record are the same item.

    Parameters
    ----------
    item
        An item.
    other
        Another item.

    Returns
    -------
    bool
        Whether their JSON values match and each verbatim string has
        the same cited places at the corresponding position.
    """

    if isinstance(item, _Array) and isinstance(other, _Array):
        return len(item.items) == len(other.items) and all(
            _same_item(item=left, other=right)
            for left, right in zip(item.items, other.items, strict=True)
        )
    places = [
        frozenset(found.citations) if isinstance(found, _String) else None
        for found in (item, other)
    ]
    return places[0] == places[1] and same_json(other=_json(other), value=_json(item))


def _segment(
    item: _Value, *, index: int, places: Mapping[str, Place]
) -> dict[str, JsonValue]:
    """Give an array item's part of the key path.

    Parameters
    ----------
    item
        The item.
    index
        Its place in the sorted array.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    dict[str, JsonValue]
        The key used to group this item if it had one. Otherwise,
        ``{"$place": <its earliest identifying place>}``, else ``{"$place": <its
        earliest own place>}``. ``{"$index": <n>}`` for an item with no place or
        that is not an object.
    """

    if not isinstance(item, _Object):
        return {"$index": index}
    if item.key is not None:
        return item.key
    found = _in_order(item.identifying or item.fallback, places=places)
    return {"$place": found[0]} if found else {"$index": index}


def _sorted(items: Sequence[_Value]) -> list[_Value]:
    """Sort an array's items by their ordering units in reading order.

    Parameters
    ----------
    items
        The items, in merge order.

    Returns
    -------
    list[_Value]
        The items by their sort keys. An item's sort key is the position of its
        ordering unit. An item with no ordering unit, such as ``null``, takes the
        key of the nearest item before it in merge order that has one, or with none
        before it, of the first item after it that has one. Items with one key keep
        their merge order, so a row ``[a, null, c]`` whose cells share a unit keeps
        its order, and an array in which no item has an ordering unit keeps merge
        order.
    """

    units = [_ordering_unit(item) for item in items]
    key = next((unit for unit in units if unit is not None), ())
    keys: list[tuple[int, ...]] = []
    for unit in units:
        key = key if unit is None else unit
        keys.append(key)
    return [items[index] for index in sorted(range(len(items)), key=keys.__getitem__)]


def _string_citations(value: _String, *, places: Mapping[str, Place]) -> list[Citation]:
    """Limit a reading's citations to the actual pages of its contributing pieces."""

    if value.reading is None:
        return _citations(_in_order(value.citations, places=places), places=places)
    table, reading = value.reading
    pages: dict[str, set[int]] = {}
    for piece in reading.pieces:
        pages.setdefault(piece.place(table), set()).add(piece.source.page_index)
    return [
        Citation(pages=sorted(indices), place=place) for place, indices in pages.items()
    ]


def _string_places(value: _Value) -> Iterator[str]:
    """Give the resolved strings' citations through arrays up to the next record."""

    if isinstance(value, _String):
        yield from value.citations
    elif isinstance(value, _Array):
        for item in value.items:
            yield from _string_places(item)


def _string_record(
    value: _String, *, at: str, places: Mapping[str, Place], styles: bool
) -> DomainString:
    """Describe a verbatim string of the merged value.

    Parameters
    ----------
    value
        The string.
    at
        Its JSON Pointer in ``domain.json``'s ``value``.
    places
        Every place of ``document.json``, by reference.
    styles
        Whether to keep its runs and fill.

    Returns
    -------
    DomainString
        Its citations, runs and fill, and for a string that copies a whole text, that
        text's plain version, translation and translation's plain version with their
        runs. Without ``styles``, every run list is empty and the fill is ``None``.
    """

    whole = value.whole
    record = DomainString(
        citations=_string_citations(value, places=places),
        fill=None,
        plain=whole.plain if whole else None,
        plain_styles=[],
        pointer=at,
        styles=[],
        translation=whole.translation if whole else None,
        translation_plain=whole.translation_plain if whole else None,
        translation_plain_styles=[],
        translation_styles=[],
        whole=whole is not None,
    )
    if not styles:
        return record
    return record.model_copy(
        update={
            "fill": _holder_fill(value.citations, places=places),
            "plain_styles": list(whole.plain_styles) if whole else [],
            "styles": list(value.runs),
            "translation_plain_styles": list(whole.translation_plain_styles)
            if whole
            else [],
            "translation_styles": list(whole.translation_styles) if whole else [],
        }
    )


def _supplied(value: _Value) -> bool:
    """Tell whether a key contains only values supplied before the fill.

    Parameters
    ----------
    value
        A key field or one of its descendants.

    Returns
    -------
    bool
        True for a supplied value, including an explicit null or empty array,
        unless a copy or quote failed or the fill added a value inside it.
    """

    if value.window == _NO_WINDOW:
        return False
    if isinstance(value, _String):
        return value.text is not None
    if isinstance(value, _Object):
        return all(_supplied(child) for child in value.properties.values())
    if isinstance(value, _Array):
        return all(_supplied(child) for child in value.items)
    return True


def _unresolved(context: _Context) -> _String:
    """Keep a failed form from supplying text or citations during merge."""

    return _String(
        citations=(),
        ordering=None,
        reading=None,
        runs=(),
        text=None,
        whole=None,
        window=context.window,
    )


def _unresolved_gaps(
    document: DocumentFile,
    *,
    places: Mapping[str, Place],
    routes: Mapping[str, Placement],
) -> dict[str, list[tuple[CoverageComponent, Placement]]]:
    """Keep an omitted cell's picture link open even if the picture is cited."""

    gaps: dict[str, list[tuple[CoverageComponent, Placement]]] = {}
    for table, cell, link in unresolved_links(document):
        missing = _link_gap(
            link.figure,
            owner=routes.get(table) if table is not None else None,
            places=places,
            routes=routes,
            source=(cell, [link.source.page_index]),
        )
        if missing is not None:
            _, route = missing
            gaps.setdefault(route.unit, []).append(missing)
    return gaps


def _validate_keys(value: _Value, *, context: _Context) -> None:
    """Check the resolved keys of one original answer before merging or filling."""

    if not context.candidates:
        return
    for at in context.walk.resolved_keys(_json(value)):
        item = context.candidates[at]
        item.key_valid = all(
            _supplied(item.properties[name]) for name in context.walk.key_fields[at]
        )


def _value_citations(value: _Value, *, emit: _Emit) -> list[str]:
    """Give the places a value came from, in reading order.

    Parameters
    ----------
    value
        The value.
    emit
        What writing the value out has collected.

    Returns
    -------
    list[str]
        An object's citations in ``domain.json``, a string's own, an array's items',
        or for any other value, the own citations of the object that held it.
    """

    if isinstance(value, _Object):
        return _object_citations(value, emit=emit)
    if isinstance(value, _Array):
        return _array_citations(value, emit=emit)
    return _in_order(value.citations, places=emit.places)


def _with_support(*, given: _Value, kept: _Value) -> _Value:
    """Carry support between values the merge has already matched.

    A matched key or array item can contain nested values. Follow the matched
    structure so each contribution stays with its scalar. For a key,
    both sides are already in their final order. Ordinary arrays still
    need the positions from all matching strings.
    """

    if isinstance(kept, _String) and isinstance(given, _String):
        kept = replace(kept, ordering=_earliest((kept.ordering, given.ordering)))
    if isinstance(kept, _Plain | _String) and isinstance(given, _Plain | _String):
        known = kept.origins + kept.matched
        extra = tuple(
            part for part in given.origins + given.matched if part not in known
        )
        # Two quotes can share a heading and end on different lines.
        # A shared source range appears once in support, but its position
        # in each quote must survive independently of that deduplication.
        portions = tuple(dict.fromkeys(kept.portions + given.portions))
        if extra or portions != kept.portions:
            return replace(kept, matched=kept.matched + extra, portions=portions)
    elif isinstance(kept, _Array) and isinstance(given, _Array):
        kept.items = [
            _with_support(given=right, kept=left)
            for left, right in zip(kept.items, given.items, strict=True)
        ]
    elif isinstance(kept, _Object) and isinstance(given, _Object):
        _merge_sources(given=given, kept=kept)
        for name, child in given.properties.items():
            kept.properties[name] = _with_support(
                given=child, kept=kept.properties[name]
            )
    return kept


@dataclass(frozen=True)
class MergedAnswers:
    """The kept window answers merged into ``domain.json``'s content.

    Attributes
    ----------
    conflicts
        Each field that answers gave different values.
    issues
        A ``values_differ`` issue for each conflict, then a ``domain_invalid`` issue
        for each part of ``value`` that fails validation against the schema.
    objects
        Each object of ``value``, in pre-order.
    strings
        Each verbatim string of ``value``, in pre-order.
    support
        Source components of surviving values at their final pointers.
    value
        The domain schema filled with the document's content and the empty values
        of required properties no answer gave; ``None`` when no answer fills
        anything and the root has no empty value other than ``null``.
    """

    conflicts: list[MergeConflict]
    issues: list[ReviewIssue]
    objects: list[DomainObject]
    strings: list[DomainString]
    support: list[CoverageSupport]
    value: JsonValue


def coverage_sections(
    document: DocumentFile,
    *,
    placements: Sequence[Placement],
    places: Mapping[str, Place],
    support: Sequence[CoverageSupport],
    windows: Sequence[Window],
) -> list[CoverageSection]:
    """List gaps in source order, including every unsupported cell and link."""

    window_of = {unit: window.id for window in windows for unit in window.units}
    routes = {route.unit: route.for_coverage() for route in placements}
    unresolved = _unresolved_gaps(document=document, places=places, routes=routes)
    credited: dict[str, list[CoverageSupport]] = {}
    for item in support:
        credited.setdefault(item.place, []).append(item)

    listed: dict[str | None, list[CoveragePlace]] = {}
    for place in places.values():
        if place.furniture:
            continue
        unit = place.within[0] if place.within else place.id
        placement = routes[unit]
        parts = credited.get(place.id, []) if placement.outcome == "placed" else []
        for gap in unsupported(place, support=parts):
            listed.setdefault(placement.section, []).append(
                _coverage_place(
                    gap,
                    partly=bool(parts),
                    placement=placement,
                    text=place.text,
                    window=window_of.get(unit),
                )
            )
        links = _link_gaps(place, credited=credited, places=places, routes=routes)
        links.extend(unresolved.pop(place.id, ()))
        for gap, route in links:
            listed.setdefault(route.section, []).append(
                _coverage_place(
                    gap,
                    partly=bool(credited.get(gap.place)),
                    placement=route,
                    text="",
                    window=window_of.get(route.unit),
                )
            )
    # A page cell can lose both its table and its picture during assembly.
    for links in unresolved.values():
        for gap, route in links:
            listed.setdefault(route.section, []).append(
                _coverage_place(
                    gap, partly=False, placement=route, text="", window=None
                )
            )
    order = {unit.id: index for index, unit in enumerate(document.units)}
    headings = heading_paths(document)
    sections = sorted(
        listed,
        key=lambda unit: (unit is None, order.get(unit, len(order)) if unit else 0),
    )
    return [
        CoverageSection(
            heading_path=headings.get(unit, []) if unit else [],
            places=listed[unit],
            unit=unit,
        )
        for unit in sections
    ]


def merge_answers(
    answers: Sequence[tuple[Window, JsonValue]],
    *,
    places: Mapping[str, Place],
    schema: _Node,
    styles: bool,
) -> MergedAnswers:
    """Merge the kept window answers into ``domain.json``'s content.

    Parameters
    ----------
    answers
        Each window and the ``value`` of its kept answer, in window order. A ``None``
        value fills nothing.
    places
        Every place of ``document.json``, by reference, from `document_places`.
    schema
        The domain schema in use.
    styles
        Whether the strings keep runs and fills, as ``document.json`` records the
        ``styles`` setting.

    Returns
    -------
    MergedAnswers
        The merged and filled value, its objects, strings and citations, its
        conflicts and the issues they and validation raise.
    """

    cite = citation_property(schema)
    support = support_property(schema)
    root: _Value | None = None
    root_values: list[_Value] = []
    for window, value in answers:
        if value is None:
            continue
        allowed = local_places(window, places=places)
        walk = walk_answer(places=allowed, schema=schema, styles=styles, value=value)
        origins = contributions(
            walk, cite=cite, infer=True, name=support, places=allowed
        )
        context = _Context(
            cite=cite,
            origins=origins.values,
            places=allowed,
            support=support,
            units=frozenset(window.units),
            walk=walk,
            window=window.id,
        )
        given = _read(value, at="", context=context, holder=())
        _validate_keys(context=context, value=given)
        merged = given if root is None else _combine(given=given, kept=root)
        if merged is None:
            root_values.append(given)
        else:
            root = merged
    holders = {}
    if root is not None:
        _merge_arrays(root)
        holders = _index_records(root, at="", places=places)
    root = _fill(holders=holders, root=root, schema=schema)
    emit = _Emit(places=places, styles=styles)
    merged = None
    if root is not None:
        merged = _emit(emit, root, at="", key_path=[])
        emit.support.extend(split_support(emit.partials, places=places))
    conflicts = _conflicts(emit, root=root, root_values=root_values)
    validation = validate_value(merged, schema=schema)
    objects = _domain_objects(emit, walk=validation)
    invalid = [
        ReviewIssue(
            check="domain_invalid",
            details={"pointer": problem.pointer, "schema_path": problem.schema_path},
            item_id=None,
            left_because=None,
            message=(
                f"domain_invalid: at {problem.pointer or 'the root'}, {problem.text}"
            ),
            page_index=None,
            step="projection",
        )
        for problem in validation.problems
    ]
    return MergedAnswers(
        conflicts=conflicts,
        issues=[*map(_conflict_issue, conflicts), *invalid],
        objects=objects,
        strings=emit.strings,
        support=emit.support,
        value=merged,
    )


def verbatim_retries(
    files: Sequence[tuple[str, WindowAnswerFile]],
) -> list[VerbatimRetry]:
    """List each answer sent back because a verbatim string differed from its text.

    Parameters
    ----------
    files
        Each window's ID and answer file, in window order.

    Returns
    -------
    list[VerbatimRetry]
        Each projector answer or verifier correction sent back with ``verbatim``
        failures, in window order, then in the order sent back.
    """

    return [
        VerbatimRetry(
            agent=sent.agent,
            attempt=sent.attempt,
            failures=sent.failures["verbatim"],
            window=window,
        )
        for window, file in files
        for sent in file.sent_back
        if sent.failures.get("verbatim")
    ]
