"""Merging the kept window answers into ``domain.json``'s content, and coverage.

Code merges the answers in window order and decides no content:

- Each value is read as the walk of the answer with the schema finds it
  (`walk_answer`). Each record becomes an object, its citation property removed and
  kept as its own citations. Each copy resolves to its place's printed text and each
  quote to its ``quote``. A copy of a place that is not in ``document.json``, and an
  object given for a verbatim string that is neither a copy nor a quote, resolve to
  ``null``. Places that are not in ``document.json`` are dropped from citations.
  Each record remembers the windows whose answers gave it.
- Each verbatim string keeps the styles of the characters it copies, as runs. A copy's
  runs are its place's texts' runs, moved to where each text starts in the copy, and
  each line break between two texts takes their style when both have the same one. A
  quote's characters other than whitespace are matched with the printed lines of its
  places, in reading order, as the ``verbatim`` check compares them without whitespace,
  and each takes the style of the character it matches (`pydelity.styles.quote_runs`).
  Whitespace in the quote takes the style of the characters on both sides of it when the
  two have the same style. A quote that matches nothing there, such as one kept after
  failing the check, has no runs. A string's fill is the fill of the innermost table
  cell or box that holds every place it cites, or ``None`` when that holder has none or
  no box holds them all. A string that copies a whole text also gets the runs of that
  text's plain version, translation and translation's plain version. When
  ``document.json`` was made with the ``styles`` setting off, every string has no runs
  and no fill.
- Objects at the same location merge property by property.
- Two arrays at one location merge item by item when either holds a record,
  whatever schema node describes the items. An item that is not a record stays an
  item of its own. Two arrays that hold no record are combined: the kept array's
  items, then each of the other's items that equals no kept item not yet matched,
  as JSON and, for a verbatim string, by the places it cites. Each kept item
  matches at most one of the other's items, and the other's items never match each
  other, so ``[]`` and ``[a, null, null]`` combine to ``[a, null, null]``. Arrays
  never conflict.
- The arrays merged at one location are told apart by key fields only when each one
  that holds a record is told apart by the same key fields in its answer's walk.
  Otherwise all their items, the kept ones included, are told apart by places from
  then on. An array that holds no record does not change this.
- Items that one answer gives are never one item, whatever tells them apart, since
  the model gave them apart. So the items of an answer's array join nothing until
  another answer gives the same array.
- The records of an array told apart by key fields are one item when their key
  fields are equal and they come from different answers. Going through the items in
  order, the kept ones first, a record joins the first group whose key fields equal
  its own and that holds no item from a window it came from, else it starts a group.
  So two records one answer gives with equal key fields stay two, and a later
  answer's record with those key fields joins the first of them. A string key
  compares in key form: NFC, each run of whitespace as one space, and no whitespace
  at the ends. Other values compare as JSON.
- The records of any other array, and the records of an array told apart by key
  fields that lack a key field, are told apart by places. An item's own places are
  its citations and its verbatim strings'. The places that can identify it are those
  in its window's units and in the heading units of its window's context. A place of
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
  Its ordering unit is the earliest unit, in reading order, that holds one of them,
  or with none, the earliest unit that holds one of its citations. An item's sort
  key is its ordering unit's position. An item with no ordering unit, such as
  ``null``, a plain value or a record that cites nothing, takes the key of the
  nearest item before it in merge order that has one, or with none before it, of
  the first item after it that has one. Each array is sorted, stably from its merge
  order, by its items' sort keys, so an item with no ordering unit stays beside its
  neighbors, and an array in which no item has an ordering unit keeps its merge
  order. So items that start in one unit, such as the entries of a table of
  contents printed in two columns or the cells of one table row, keep the order the
  model gave, and an item never moves for a heading it copies from the context or
  for a page tab its window does not hold.

Each object's ID is its key path as JSON with sorted keys and no spaces: each
property name from the root, and for an array item, its key fields in key form,
``{"$place": <its earliest identifying place>}`` for an item told apart by places,
or ``{"$place": <its earliest own place>}`` when it has no identifying place, or
``{"$index": <n>}`` for one with no place. Items of one array with the same key
object each get ``"$n"``, their position among them from 1. The filled value is
then validated against the domain schema, and each problem is a ``domain_invalid``
issue. Each object's schema node comes from that validation, where ``required``
holds. The merge never raises on an answer that fails its checks.

The coverage report lists each place of the reading flow that nothing in
``domain.json`` cites, or cites only in part, by section. A place is covered when a
verbatim string cites it or a place that holds it, or when an object cites it or a
place that holds it and it is not a table, a table row or a table cell. So a table's
rows and cells count only through a copy or a quote. A covered place is cited in
part when one of its words (`comparison_words`) is in none of the texts that cite
it, a place inside it or a place holding it. Those texts are the strings and numbers
of ``domain.json``'s ``value``: a verbatim string cites its own citations, and any
other string or number its holding object's own citations. Words keep only their
letters, marks and numbers, so punctuation never makes a word missing. The texts'
words are joined in pre-order before a word is looked for, so two quotes that split
one unspaced run cover it. A place cited in part is listed, and its parts are not.
"""

# Standard Library
import json
import re
import unicodedata

from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field, replace

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.schemas import DocumentFile, Text, UnitReading
from pydelity.projecting.places import Place, Placement, Window, local_places
from pydelity.projecting.prompts import citation_property
from pydelity.projecting.schemas import (
    Citation,
    ConflictValue,
    CoveragePlace,
    CoverageSection,
    DomainObject,
    DomainString,
    MergeConflict,
    VerbatimRetry,
    WindowAnswerFile,
)
from pydelity.projecting.validators import (
    AnswerWalk,
    ArrayItems,
    Cited,
    checked_reading,
    comparison_form,
    comparison_words,
    empty_values,
    validate_value,
    walk_answer,
)
from pydelity.proposing.prompts import heading_paths
from pydelity.proposing.validators import escape
from pydelity.review import ReviewIssue
from pydelity.styles import StyledText, StyleRun, quote_runs
from pydelity.utils.fingerprints import canonical_json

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
    """

    items: list[_Value]
    rule: ArrayItems
    window: str


@dataclass(frozen=True)
class _Context:
    """What reading one answer needs.

    Attributes
    ----------
    cite
        The citation property's name.
    identifying
        The units whose places can identify an item: the window's units and the
        heading units of its context, page furniture left out.
    markers
        The list markers ``document.json`` records, longest first.
    places
        Every place of ``document.json``, by reference.
    units
        The window's units, page furniture included.
    walk
        What walking the answer with the schema found.
    window
        The window's ID.
    """

    cite: str
    identifying: frozenset[str]
    markers: Sequence[str]
    places: Mapping[str, Place]
    units: frozenset[str]
    walk: AnswerWalk
    window: str


@dataclass(frozen=True)
class _Coverage:
    """What finding the uncited places needs.

    Attributes
    ----------
    children
        The parts directly inside each place: a list's entries, a table's rows and a
        row's cells, in reading order.
    citing
        The positions in ``forms`` of the texts that cite each place, in pre-order.
    covering
        Each place that counts toward coverage, from `MergedAnswers.covering`.
    forms
        The words of each string and number of ``domain.json``'s ``value``, from
        `comparison_words`, joined, in pre-order.
    markers
        The list markers ``document.json`` records, longest first.
    touched
        Each covering place and each place that holds one.
    """

    children: Mapping[str, Sequence[Place]]
    citing: Mapping[str, Sequence[int]]
    covering: Collection[str]
    forms: Sequence[str]
    markers: Sequence[str]
    touched: Collection[str]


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
    strings
        Each verbatim string of the value, in pre-order.
    texts
        Each string and number of the value as text, in pre-order, with the places
        that cite it: a verbatim string's own citations, any other value's holding
        object's own citations.
    """

    places: Mapping[str, Place]
    styles: bool
    citations: dict[int, list[str]] = field(default_factory=dict)
    holders: "list[tuple[_Object, str, str]]" = field(default_factory=list)
    objects: "list[tuple[_Object, str, list[str | dict[str, JsonValue]]]]" = field(
        default_factory=list
    )
    strings: list[DomainString] = field(default_factory=list)
    texts: list[tuple[str, tuple[str, ...]]] = field(default_factory=list)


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
    identifying
        For an item of an array, its identifying places: those of its own places
        that can identify it and that no other item of the array in its answer has
        among its own, in the order first given. Those of the items merged into it
        are added.
    ordering
        For an item of an array, its ordering places, in the order first given.
        Those of the items merged into it are added.
    properties
        Its properties, the citation property left out.
    window
        The window whose answer gave it first.
    windows
        The windows whose answers gave it.
    """

    citations: dict[str, None]
    conflicts: dict[str, list[_Value]]
    identifying: dict[str, None]
    ordering: dict[str, None]
    properties: dict[str, _Value]
    window: str
    windows: set[str]


@dataclass(frozen=True)
class _Plain:
    """A value of an answer that is neither an object, an array nor a verbatim string.

    Attributes
    ----------
    citations
        The own citations of the object that holds it in its answer.
    value
        The value as the answer gives it.
    window
        The window whose answer gave it.
    """

    citations: tuple[str, ...]
    value: JsonValue
    window: str


@dataclass(frozen=True)
class _String:
    """A verbatim string of an answer, resolved to its text.

    Attributes
    ----------
    citations
        The places it copies or quotes that are in ``document.json``.
    ordering
        For an item of an array, its ordering places, in the order first given.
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
    ordering: tuple[str, ...]
    reading: tuple[str, UnitReading] | None
    runs: tuple[StyleRun, ...]
    text: str | None
    whole: Text | None
    window: str


def _array_citations(value: _Array, *, emit: _Emit) -> list[str]:
    """Collect the citations of an array's items, for a conflict.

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


def _as_text(value: JsonValue) -> str | None:
    """Give a string or a number as text, for coverage.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    str | None
        A string as it is, a number as JSON, or ``None`` for any other value.

    Examples
    --------
    >>> _as_text("2 ml"), _as_text(2.5), _as_text(True), _as_text(None)
    ('2 ml', '2.5', None, None)
    """

    if isinstance(value, str):
        return value
    if isinstance(value, int | float) and not isinstance(value, bool):
        return json.dumps(value)
    return None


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
        _merge_objects(kept, given)
        return kept
    if isinstance(kept, _Array) and isinstance(given, _Array):
        if _holds_records(kept) or _holds_records(given):
            kept.rule = _merged_rule(kept, given)
            kept.items = _merge_items([*kept.items, *given.items], rule=kept.rule)
        else:
            kept.items = _combined(kept.items, given.items)
        return kept
    return kept if _same(_json(kept), _json(given)) else None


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
                if index not in matched and _same_item(item, other)
            ),
            None,
        )
        if index is None:
            combined.append(item)
            continue
        matched.add(index)
        other = combined[index]
        if isinstance(item, _String) and isinstance(other, _String):
            ordering = dict.fromkeys([*other.ordering, *item.ordering])
            combined[index] = replace(other, ordering=tuple(ordering))
    return combined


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
            f"values. The value from {conflict.values[0].window} is kept"
        ),
        page_index=None,
        step="projection",
    )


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
        citations=_citations(_value_citations(value, emit=emit), places=emit.places),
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
        others = [value for value in values if not _same(_json(value), _json(kept))]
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
    place: Place, *, partly: bool, placement: Placement, window: str | None
) -> CoveragePlace:
    """Describe an uncited place, or one cited in part, for the coverage report.

    Parameters
    ----------
    place
        The place.
    partly
        Whether values cite it and leave out one of its words.
    placement
        Where its unit goes.
    window
        The window its unit was sent in, if any.

    Returns
    -------
    CoveragePlace
        The place, its pages and text, and why it is listed: ``partly_cited`` when
        it is cited in part, else ``uncited`` for a place sent to be filled, else
        its unit's placement outcome.
    """

    outcome = placement.outcome
    reason = "uncited" if outcome == "placed" else outcome
    return CoveragePlace(
        entry_reason=placement.reason if outcome == "left_out" else None,
        pages=list(place.pages),
        path=placement.path if outcome in ("placed", "unknown_path") else None,
        place=place.id,
        reason="partly_cited" if partly else reason,
        text=place.text,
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


def _emit(
    emit: _Emit, value: _Value, *, at: str, key_path: list[str | dict[str, JsonValue]]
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
        value.items = _sorted(value.items, emit=emit)
        segments = _numbered(
            [
                _segment(item, index=index, rule=value.rule, emit=emit)
                for index, item in enumerate(value.items)
            ]
        )
        return [
            _emit(emit, item, at=f"{at}/{index}", key_path=[*key_path, segment])
            for index, (item, segment) in enumerate(
                zip(value.items, segments, strict=True)
            )
        ]
    if isinstance(value, _String):
        if value.text is not None:
            emit.strings.append(
                _string_record(value, at=at, places=emit.places, styles=emit.styles)
            )
            emit.texts.append((value.text, tuple(_value_citations(value, emit=emit))))
        return value.text
    text = _as_text(value.value)
    if text is not None:
        emit.texts.append((text, tuple(_value_citations(value, emit=emit))))
    return value.value


def _fill(root: _Value | None, *, schema: _Node) -> _Value | None:
    """Give each property a record needs and no answer gave its empty value.

    Parameters
    ----------
    root
        The merged root, changed in place, or ``None`` when no answer fills
        anything.
    schema
        The domain schema in use.

    Returns
    -------
    _Value | None
        The filled root: the root's empty value when no answer fills anything and
        it has one other than ``null``, else ``root``.
    """

    holders = {} if root is None else _records(root, at="")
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
            ordering={},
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


def _groups(items: Sequence[_Value], *, rule: ArrayItems) -> list[list[int]]:
    """Group the records of an array that are one item.

    Parameters
    ----------
    items
        The items, the kept ones first.
    rule
        What the array asks of its items.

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
    ...         ordering={},
    ...         properties={"title": title},
    ...         window=window,
    ...         windows={window},
    ...     )
    >>> _groups(
    ...     [card("section:a"), card("section:a"), card("section:b")],
    ...     rule=ArrayItems(keys=("title",)),
    ... )
    [[0, 2], [1]]
    """

    groups: list[_Group] = []
    keyed: dict[str, list[_Group]] = {}
    for index, item in enumerate(items):
        key = (
            _item_key(item, keys=rule.keys)
            if isinstance(item, _Object) and rule.keys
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

    if not references:
        return None
    others = [
        {holder for holder, _ in places[reference].holders}
        for reference in references[1:]
    ]
    for holder, fill in places[references[0]].holders:
        if all(holder in held for held in others):
            return fill
    return None


def _holds_records(value: _Array) -> bool:
    """Tell whether an array holds a record.

    Parameters
    ----------
    value
        The array.

    Returns
    -------
    bool
        Whether one of its items is an object.
    """

    return any(isinstance(item, _Object) for item in value.items)


def _identify(items: list[_Value], *, at: str, context: _Context) -> None:
    """Find the identifying and ordering places of the items of an array of one answer.

    A place of an item can identify it when it is in one of the window's units or a
    heading unit of the window's context, and is not page furniture. Its ordering
    places are those of its places in the window's units, page furniture included.

    Parameters
    ----------
    items
        The array's items. Each record is changed in place, and each verbatim string
        is replaced by one with its ordering places.
    at
        The array's JSON Pointer in the answer.
    context
        What reading the answer needs.
    """

    owned = [_item_places(item) for item in items]
    counts = Counter(place for places in owned for place in places)
    for index, (item, places) in enumerate(zip(items, owned, strict=True)):
        able = {
            place: None
            for place in places
            if _place_unit(place, places=context.places) in context.identifying
        }
        ordering = {
            place: None
            for place in places
            if _place_unit(place, places=context.places) in context.units
        }
        if isinstance(item, _Object):
            item.identifying = {place: None for place in able if counts[place] == 1}
            item.ordering = ordering
        elif isinstance(item, _String):
            items[index] = replace(item, ordering=tuple(ordering))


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


def _in_tables(places: Mapping[str, Place]) -> frozenset[str]:
    """Give the places that are tables, table rows or table cells.

    Parameters
    ----------
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    frozenset[str]
        Each row and cell, whose reference holds ``/r``, and each unit that holds
        one.
    """

    parts = [place for place in places.values() if "/r" in place.id]
    return frozenset(
        [*(place.id for place in parts), *(place.within[0] for place in parts)]
    )


def _item_key(item: _Object, *, keys: Sequence[str]) -> str | None:
    """Give the values of an item's key fields, for comparing items.

    Parameters
    ----------
    item
        The item.
    keys
        The array's key fields.

    Returns
    -------
    str | None
        The key fields' values in key form, as JSON; ``None`` when the item lacks
        one.
    """

    if any(name not in item.properties for name in keys):
        return None
    return json.dumps(
        [_key_form(_json(item.properties[name])) for name in keys],
        ensure_ascii=False,
        sort_keys=True,
    )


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


def _key_form(value: JsonValue) -> JsonValue:
    r"""Give a key field's value in key form.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    JsonValue
        A string after NFC normalization, with each run of whitespace as one space and
        none at the ends; any other value as it is.

    Examples
    --------
    >>> _key_form("  Grade\n 3 ")
    'Grade 3'
    """

    if not isinstance(value, str):
        return value
    return _WHITESPACE.sub(" ", unicodedata.normalize("NFC", value)).strip()


def _merge_items(items: list[_Value], *, rule: ArrayItems) -> list[_Value]:
    """Merge the records of an array that are one item.

    Parameters
    ----------
    items
        The items, the kept ones first.
    rule
        What the array asks of its items.

    Returns
    -------
    list[_Value]
        One item for each group of `_groups`, the group's first item with the others
        merged into it, in the order of the groups' first items. Items that one
        answer gives are never merged with each other. Items grouped by their key
        fields are equal in key form there, so the first item's key values are kept
        and the others' are not compared.
    """

    merged = []
    for group in _groups(items, rule=rule):
        base = items[group[0]]
        for index in group[1:]:
            other = items[index]
            if (
                isinstance(other, _Object)
                and rule.keys
                and _item_key(other, keys=rule.keys) is not None
            ):
                for name in rule.keys:
                    del other.properties[name]
            _combine(base, other)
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

    kept.citations.update(given.citations)
    kept.identifying.update(given.identifying)
    kept.ordering.update(given.ordering)
    kept.windows.update(given.windows)
    for name, value in given.properties.items():
        if name not in kept.properties:
            kept.properties[name] = value
            continue
        merged = _combine(kept.properties[name], value)
        if merged is None:
            kept.conflicts.setdefault(name, []).append(value)
        else:
            kept.properties[name] = merged
    for name, values in given.conflicts.items():
        kept.conflicts.setdefault(name, []).extend(values)


def _merged_rule(kept: _Array, given: _Array) -> ArrayItems:
    """Tell how the items of two arrays merged at one location are told apart.

    Parameters
    ----------
    kept
        The array kept.
    given
        The array another answer gives.

    Returns
    -------
    ArrayItems
        The rule of the one that holds a record when the other holds none. The kept
        rule when both are told apart by the same key fields. Otherwise the items
        are told apart by places.
    """

    if not _holds_records(given):
        return kept.rule
    if not _holds_records(kept):
        return given.rule
    if kept.rule.keys and kept.rule.keys == given.rule.keys:
        return kept.rule
    return ArrayItems(by_places=True)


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


def _numbered(segments: Sequence[dict[str, JsonValue]]) -> list[dict[str, JsonValue]]:
    """Tell apart the items of one array that have the same key object.

    Parameters
    ----------
    segments
        Each item's part of the key path, in the sorted array's order.

    Returns
    -------
    list[dict[str, JsonValue]]
        The parts, each one that another item shares with ``"$n"`` added: its
        position among the items that share it, from 1.

    Examples
    --------
    >>> _numbered([{"$place": "u1"}, {"$index": 1}, {"$place": "u1"}])
    [{'$place': 'u1', '$n': 1}, {'$index': 1}, {'$place': 'u1', '$n': 2}]
    """

    counts = Counter(canonical_json(segment) for segment in segments)
    seen: Counter[str] = Counter()
    numbered = []
    for segment in segments:
        key = canonical_json(segment)
        if counts[key] > 1:
            seen[key] += 1
        numbered.append(segment | {"$n": seen[key]} if counts[key] > 1 else segment)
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


def _ordering_unit(item: _Value, *, emit: _Emit) -> tuple[int, ...] | None:
    """Give the position of an array item's ordering unit.

    Parameters
    ----------
    item
        The item.
    emit
        What writing the value out has collected.

    Returns
    -------
    tuple[int, ...] | None
        The reading-order position of the earliest unit that holds one of the
        item's ordering places, or with none, one of its citations. ``None`` for an
        item that is neither an object nor a verbatim string, or that cites nothing.
    """

    if not isinstance(item, _Object | _String):
        return None
    references = list(item.ordering) or _value_citations(item, emit=emit)
    if not references:
        return None
    places = emit.places
    return min(
        places[_place_unit(reference, places=places)].position
        for reference in references
    )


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
        strings = child.items if isinstance(child, _Array) else [child]
        for string in strings:
            if isinstance(string, _String):
                found.update(dict.fromkeys(string.citations))
    return found


def _partly_cited(place: Place, *, coverage: _Coverage) -> bool:
    """Tell whether a covering place has a word that no text citing it holds.

    Parameters
    ----------
    place
        The place.
    coverage
        What finding the uncited places needs.

    Returns
    -------
    bool
        Whether one of the place's words (`comparison_words`) is not part of the
        joined words, in pre-order, of the texts that cite the place, a place inside
        it or a place holding it.
    """

    related = [place.id, *place.within]
    pending = list(coverage.children.get(place.id, ()))
    while pending:
        child = pending.pop()
        related.append(child.id)
        pending.extend(coverage.children.get(child.id, ()))
    positions = sorted(
        {position for found in related for position in coverage.citing.get(found, ())}
    )
    joined = "".join(coverage.forms[position] for position in positions)
    words = comparison_words("\n".join(place.lines), markers=coverage.markers)
    return any(word not in joined for word in words)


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


def _place_unit(reference: str, *, places: Mapping[str, Place]) -> str:
    """Give the unit a place is in.

    Parameters
    ----------
    reference
        The place, which is in ``document.json``.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    str
        The unit's ID: the place itself for a unit, else the unit that holds it.
    """

    place = places[reference]
    return place.within[0] if place.within else place.id


def _printed_lines(sources: Sequence[Place]) -> StyledText:
    """Give places' printed lines with their runs, as a quote of them is checked.

    Parameters
    ----------
    sources
        The places.

    Returns
    -------
    StyledText
        Their printed lines, in reading order, joined by line breaks. Each line keeps
        its text's runs after the list marker that starts it, and a line that does
        not end with its text has none.
    """

    lines = []
    for place in sorted(sources, key=lambda place: place.position):
        texts = place.texts if len(place.texts) == len(place.lines) else ()
        for number, line in enumerate(place.lines):
            printed = texts[number] if texts else None
            if printed is None or not line.endswith(printed.text):
                lines.append(StyledText(line))
                continue
            marker = StyledText(line[: len(line) - len(printed.text)])
            lines.append(
                StyledText.join(
                    [marker, StyledText(runs=tuple(printed.styles), text=printed.text)],
                    separator="",
                )
            )
    return StyledText.join(lines, separator="\n")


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
    if at in context.walk.bad_forms:
        return _unresolved(context)
    if isinstance(value, dict):
        own = tuple(
            reference
            for reference in dict.fromkeys(found.places if found is not None else ())
            if reference in context.places
        )
        return _Object(
            citations=dict.fromkeys(own),
            conflicts={},
            identifying={},
            ordering={},
            properties={
                name: _read(
                    child, at=f"{at}/{escape(name)}", context=context, holder=own
                )
                for name, child in value.items()
                if name != context.cite
            },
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
            rule=context.walk.arrays.get(at, ArrayItems()),
            window=context.window,
        )
    return _Plain(citations=holder, value=value, window=context.window)


def _reading_string(cited: Cited, *, context: _Context) -> _String:
    """Use the checked cell slices, including on replay of a saved answer."""

    reading = checked_reading(cited, places=context.places)
    if reading is None or cited.reading is None:
        return _unresolved(context)
    table, _ = cited.reading
    text = StyledText(text="")
    for piece in reading.pieces:
        source = context.places[piece.place(table)].texts[0]
        part = StyledText(text=source.text, runs=tuple(source.styles)).slice(
            end=piece.end, start=piece.start
        )
        text = StyledText.join([text, part], separator=piece.separator)
    return _String(
        citations=cited.places,
        ordering=(),
        reading=(table, reading),
        runs=text.runs,
        text=text.text,
        whole=None,
        window=context.window,
    )


def _records(value: _Value, *, at: str) -> dict[str, _Object]:
    """Map each object inside a value by its JSON Pointer.

    Parameters
    ----------
    value
        The value.
    at
        Its JSON Pointer.

    Returns
    -------
    dict[str, _Object]
        Each object, the value included, by its JSON Pointer in the value's JSON as
        `_json` gives it, in pre-order.
    """

    found: dict[str, _Object] = {}
    if isinstance(value, _Object):
        found[at] = value
        for name, child in value.properties.items():
            found.update(_records(child, at=f"{at}/{escape(name)}"))
    elif isinstance(value, _Array):
        for index, item in enumerate(value.items):
            found.update(_records(item, at=f"{at}/{index}"))
    return found


def _resolve(cited: Cited, *, context: _Context) -> _String:
    """Resolve a copy or a quote to its text.

    Parameters
    ----------
    cited
        The copy or quote.
    context
        What reading the answer needs.

    Returns
    -------
    _String
        A copy's place's printed text, or ``None`` when the place is not in
        ``document.json``, or a quote's text as given, with the places that are and
        the text's runs. It copies a whole text when it is a copy of a place with one
        printed text, or a quote of one such place that equals its text in the
        comparison form.
    """

    if cited.reading is not None:
        return _reading_string(cited, context=context)
    places = context.places
    if any(key not in places for key in cited.places):
        return _unresolved(context)
    references = tuple(dict.fromkeys(cited.places))
    sources = [places[reference] for reference in references]
    single = (
        sources[0].texts[0]
        if len(sources) == 1 and len(sources[0].texts) == 1
        else None
    )
    if cited.kind == "copy":
        copied = (
            StyledText.join(
                [
                    StyledText(runs=tuple(printed.styles), text=printed.text)
                    for printed in sources[0].texts
                ],
                separator="\n",
            )
            if sources
            else None
        )
        text = None if copied is None else copied.text
        runs = () if copied is None else copied.runs
        whole = single
    else:
        text = cited.quote
        runs = (
            tuple(quote_runs(text, source=_printed_lines(sources)))
            if text and sources
            else ()
        )
        whole = (
            single
            if single is not None
            and len(set(cited.places)) == 1
            and comparison_form(text or "", markers=context.markers)
            == comparison_form(single.text, markers=context.markers)
            else None
        )
    return _String(
        citations=references,
        ordering=(),
        reading=None,
        runs=runs,
        text=text,
        whole=whole,
        window=context.window,
    )


def _same(value: JsonValue, other: JsonValue) -> bool:
    """Tell whether two values are equal as JSON.

    Parameters
    ----------
    value
        A value.
    other
        Another value.

    Returns
    -------
    bool
        Whether their JSON, keys sorted, is the same.
    """

    return json.dumps(value, ensure_ascii=False, sort_keys=True) == json.dumps(
        other, ensure_ascii=False, sort_keys=True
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
        Whether they are equal as JSON and, when either is a verbatim string, both
        are verbatim strings that cite the same places.
    """

    places = [
        frozenset(found.citations) if isinstance(found, _String) else None
        for found in (item, other)
    ]
    return places[0] == places[1] and _same(_json(item), _json(other))


def _segment(
    item: _Value, *, index: int, rule: ArrayItems, emit: _Emit
) -> dict[str, JsonValue]:
    """Give an array item's part of the key path.

    Parameters
    ----------
    item
        The item.
    index
        Its place in the sorted array.
    rule
        What the array asks of its items.
    emit
        What writing the value out has collected.

    Returns
    -------
    dict[str, JsonValue]
        The item's key fields in key form. For an item told apart by places,
        ``{"$place": <its earliest identifying place>}``, else ``{"$place": <its
        earliest own place>}``. ``{"$index": <n>}`` for an item with no place or
        that is not an object.
    """

    if not isinstance(item, _Object):
        return {"$index": index}
    if rule.keys and all(name in item.properties for name in rule.keys):
        return {name: _key_form(_json(item.properties[name])) for name in rule.keys}
    found = _in_order(item.identifying, places=emit.places) or _in_order(
        _own_places(item), places=emit.places
    )
    return {"$place": found[0]} if found else {"$index": index}


def _sorted(items: Sequence[_Value], *, emit: _Emit) -> list[_Value]:
    """Sort an array's items by their ordering units in reading order.

    Parameters
    ----------
    items
        The items, in merge order.
    emit
        What writing the value out has collected.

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

    units = [_ordering_unit(item, emit=emit) for item in items]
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


def _uncited(place: Place, *, coverage: _Coverage) -> list[tuple[Place, bool]]:
    """List the uncited places of a unit, or of a part of one, and those cited in part.

    Parameters
    ----------
    place
        The unit or part.
    coverage
        What finding the uncited places needs.

    Returns
    -------
    list[tuple[Place, bool]]
        Each place listed, with whether it is cited in part. For a covering place,
        the place when it is cited in part, else nothing. For a place that holds no
        covering place, the place. Else the places listed among its parts, in
        reading order. Places with no printed text are left out.
    """

    if place.id in coverage.covering:
        return [(place, True)] if _partly_cited(place, coverage=coverage) else []
    if place.id not in coverage.touched:
        return [(place, False)] if place.texts else []
    return [
        found
        for child in coverage.children.get(place.id, ())
        for found in _uncited(child, coverage=coverage)
    ]


def _unit_ids(units: Sequence[str], *, places: Mapping[str, Place]) -> frozenset[str]:
    """Give the units of a window that are in ``document.json`` and not page furniture.

    Parameters
    ----------
    units
        The units' IDs.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    frozenset[str]
        The IDs of the units of the reading flow among them.
    """

    return frozenset(
        unit for unit in units if unit in places and not places[unit].furniture
    )


def _unresolved(context: _Context) -> _String:
    """Keep a failed form from supplying text or citations during merge."""

    return _String(
        citations=(),
        ordering=(),
        reading=None,
        runs=(),
        text=None,
        whole=None,
        window=context.window,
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


@dataclass(frozen=True)
class MergedAnswers:
    """The kept window answers merged into ``domain.json``'s content.

    Attributes
    ----------
    conflicts
        Each field that answers gave different values.
    covering
        Each place that counts toward coverage: each place a verbatim string of
        ``value`` cites, and each place an object cites that is not a table, a table
        row or a table cell.
    issues
        A ``values_differ`` issue for each conflict, then a ``domain_invalid`` issue
        for each part of ``value`` that fails validation against the schema.
    objects
        Each object of ``value``, in pre-order.
    strings
        Each verbatim string of ``value``, in pre-order.
    texts
        Each string and number of ``value`` as text, in pre-order, with the places
        that cite it: a verbatim string's own citations, any other value's holding
        object's own citations.
    value
        The domain schema filled with the document's content and the empty values
        of required properties no answer gave; ``None`` when no answer fills
        anything and the root has no empty value other than ``null``.
    """

    conflicts: list[MergeConflict]
    covering: frozenset[str]
    issues: list[ReviewIssue]
    objects: list[DomainObject]
    strings: list[DomainString]
    texts: list[tuple[str, tuple[str, ...]]]
    value: JsonValue


def coverage_sections(  # noqa: PLR0913 - each input coverage is found from
    document: DocumentFile,
    *,
    covering: Collection[str],
    markers: Sequence[str],
    placements: Sequence[Placement],
    places: Mapping[str, Place],
    texts: Sequence[tuple[str, Sequence[str]]],
    windows: Sequence[Window],
) -> list[CoverageSection]:
    """List the places of the reading flow that ``domain.json`` cites not or in part.

    Parameters
    ----------
    document
        The contents of ``document.json``.
    covering
        Each place that counts toward coverage, from `MergedAnswers.covering`.
    markers
        The list markers ``document.json`` records, from `entry_markers`.
    placements
        Where each unit of the reading flow goes, from `place_units`.
    places
        Every place of ``document.json``, by reference, from `document_places`.
    texts
        Each string and number of ``domain.json``'s ``value`` with the places that
        cite it, in pre-order, from `MergedAnswers.texts`.
    windows
        The windows sent, from `make_windows`.

    Returns
    -------
    list[CoverageSection]
        Each section with listed places, by its heading unit's place in reading
        order, then the text before the first heading. A covering unit is listed
        when it is cited in part. For any other unit, the unit is listed when
        nothing in it is covering, else its entries, rows and cells by the same
        rule.
    """

    window_of = {unit: window.id for window in windows for unit in window.units}
    children: dict[str, list[Place]] = {}
    touched = set()
    for place in sorted(places.values(), key=lambda found: found.position):
        if place.within:
            children.setdefault(place.within[-1], []).append(place)
        if place.id in covering:
            touched.update([place.id, *place.within])
    citing: dict[str, list[int]] = {}
    for position, (_, references) in enumerate(texts):
        for reference in references:
            citing.setdefault(reference, []).append(position)
    coverage = _Coverage(
        children=children,
        citing=citing,
        covering=covering,
        forms=["".join(comparison_words(text, markers=markers)) for text, _ in texts],
        markers=markers,
        touched=touched,
    )
    listed: dict[str | None, list[CoveragePlace]] = {}
    for placement in placements:
        unit = places.get(placement.unit)
        if unit is None:
            continue
        found = _uncited(unit, coverage=coverage)
        if found:
            listed.setdefault(placement.section, []).extend(
                _coverage_place(
                    place,
                    partly=partly,
                    placement=placement,
                    window=window_of.get(placement.unit),
                )
                for place, partly in found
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
    markers: Sequence[str],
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
    markers
        The list markers ``document.json`` records, from `entry_markers`.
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
    root: _Value | None = None
    root_values: list[_Value] = []
    for window, value in answers:
        if value is None:
            continue
        context = _Context(
            cite=cite,
            identifying=_unit_ids([*window.units, *window.context], places=places),
            markers=markers,
            places=local_places(window, places=places),
            units=frozenset(window.units),
            walk=walk_answer(value, schema=schema),
            window=window.id,
        )
        given = _read(value, at="", context=context, holder=())
        merged = given if root is None else _combine(root, given)
        if merged is None:
            root_values.append(given)
        else:
            root = merged
    root = _fill(root, schema=schema)
    emit = _Emit(places=places, styles=styles)
    merged = None
    if root is not None:
        merged = _emit(emit, root, at="", key_path=[])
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
    tables = _in_tables(places)
    covering = {
        citation.place for record in emit.strings for citation in record.citations
    } | {
        citation.place
        for record in objects
        for citation in record.citations
        if citation.place not in tables
    }
    return MergedAnswers(
        conflicts=conflicts,
        covering=frozenset(covering),
        issues=[*map(_conflict_issue, conflicts), *invalid],
        objects=objects,
        strings=emit.strings,
        texts=emit.texts,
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
