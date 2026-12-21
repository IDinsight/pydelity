"""Projection's checks on a window's answer, and the form quotes are compared in.

The checks, the merge and the validation of ``domain.json`` walk a value with the
domain schema in use in one way:

- A value's nodes are the node it sits at, each node its ``$ref`` leads to, and the
  chosen choices of each ``anyOf`` among them, each with its own ``$ref`` chain and
  ``anyOf`` in turn. The value is checked against the keywords of each of its nodes.
  A property of an object is walked with every node that the object's nodes name it
  with in ``properties``, and an item of an array with its nodes' ``items``. A value
  that no node describes fits any value.
- An ``anyOf`` choice fits when walking the value with that choice alone finds
  nothing wrong, and every choice that fits is chosen. When none fits, the closest
  choice is chosen. Among the choices whose ``type`` along their ``$ref`` chain
  admits the value's JSON type, it is the one whose walk finds the fewest problems,
  the earliest when tied. When no choice admits it, one problem says that the value
  fits none of the choices.
- Where one of a value's nodes is a string copied word for word, a JSON object is a
  copy or a quote. Every other JSON object is a record. A record's citation property
  holds its own citations and is never checked against ``properties``, ``required``
  or ``additionalProperties``. Its schema node is the innermost object node of the
  earliest chosen choice that has one, else the last object node along its
  ``$ref`` chain, else none.
- An array node is a node whose ``type`` includes ``array``, or a node with no
  ``type`` that has ``items``. An array's items are told apart by key fields when all
  of its array nodes give the same valid list of key fields. Otherwise they are
  told apart by places. So when a record fits several ``anyOf`` choices that key
  one of its arrays differently, or only one of which keys it, the array's items are
  told apart by places.
- An answer holds the domain's root object, filled from one window. Keyword values
  outside the accepted subset, such as an unknown type name, are ignored, so walking
  never raises.

Every answer and every verifier correction gets four checks, in this order:

- ``shape``: every value fits its nodes in the answer form (types, ``enum``,
  ``properties`` with ``additionalProperties: false``, ``items``, ``anyOf``,
  ``$ref``, and the copy and quote forms). ``required`` does not hold in an answer,
  since a window gives only what it holds and the merge completes each record, with
  two exceptions. Every record that is an item of an array told apart by key fields
  gives those fields. An item of an array told apart by places that cites places,
  all in the window's own units and none in a heading that another window holds in
  its context, gives each property its nodes require that has no empty value (see
  `empty_values`), since no other window's item can join it. A property missing
  under either exception gives a failure that is not strict. The others are strict.
- ``places``: every place the answer names, in a citation, a copy or a quote's
  ``from``, is in ``document.json`` and in the window or its context.
- ``citations``: every record other than the root cites at least one place.
- ``verbatim``: a copy names a place with exactly one printed text. A quote is not
  empty in the whitespace-free form, and it is part of the printed lines of the
  places it comes from, joined by line breaks in reading order, in that form or in
  the comparison form. So a quote may keep a list entry's marker, leave it out or be
  the marker alone, and may be a leading number such as ``3.1`` of ``3.1 GRADE R``.

Each check returns every failure it finds, so one retry message can name them all. A
failure's message starts with its check's name. Its ``details`` give the ``window``'s
ID, the JSON Pointer of the value in the answer as ``pointer``, and the ``places`` it
is about when there are any.

The merge reads each answer with the same walk (`walk_answer`). `empty_values` finds
the empty value of each property the merged value's records need and no answer gave:
the first of ``null``, ``[]`` and an object made by the same rule from its own
required properties that validates there. The rule stops at a ``$ref`` already
followed on the way down. `validate_value` checks the filled value of
``domain.json`` against the schema itself: every ``required`` holds, no citation
property is accepted, and each verbatim string is a string, its ``enum`` checked.
Its walk also gives each object of ``domain.json`` its schema node, since only a
walk where ``required`` holds tells apart ``anyOf`` choices that differ by their
required properties.
"""

# Standard Library
import re
import unicodedata

from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from itertools import chain
from typing import Literal

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.schemas import DocumentFile, ProjectionCheckResult, UnitReading
from pydelity.projecting.places import Place, Window, local_places, whitespace_free_form
from pydelity.projecting.prompts import citation_property, object_node, support_property
from pydelity.projecting.support import contributions, without_marker
from pydelity.proposing.validators import (
    escape,
    key_fields,
    node_types,
    ref_pointer,
    ref_target,
)
from pydelity.review import CheckFailure, ProjectionCheckName
from pydelity.utils.check_retries import failure_groups
from pydelity.verifying.prompts import json_line

# A schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

_FORMS = (
    '{"copy": "<place>"}, {"quote": "<text>", "from": ["<place>", ...]} '
    'or a complete quote with "reading": {"table": "<unit>", "ordinal": 0}'
)

# How each JSON type is named in a message.
_TYPE_NAMES = {
    "array": "an array",
    "boolean": "true or false",
    "integer": "a whole number",
    "null": "null",
    "number": "a number",
    "object": "an object",
    "string": "a string",
}

# Each run of whitespace, which the whitespace-free and comparison forms leave out.
_WHITESPACE = re.compile(r"\s+")

# The Unicode category groups of the characters coverage compares: letters, marks
# and numbers.
_WORD_CATEGORIES = frozenset("LMN")


@dataclass(frozen=True)
class _Nodes:
    """The schema nodes a value takes from one node it sits at.

    Attributes
    ----------
    choices
        What it takes from each chosen ``anyOf`` choice along ``links``, in order.
    links
        The node and each node its ``$ref`` leads to, with their JSON Pointers.
    """

    choices: tuple["_Nodes", ...]
    links: tuple[tuple[str, _Node], ...]

    def every(self) -> list[tuple[str, _Node]]:
        """List every node, ``links`` first, then each chosen choice's in turn.

        Returns
        -------
        list[tuple[str, _Node]]
            Each node with its JSON Pointer.
        """

        return [
            *self.links,
            *(found for choice in self.choices for found in choice.every()),
        ]

    def object_path(self) -> str | None:
        """Give the JSON Pointer of the innermost object node.

        Returns
        -------
        str | None
            The innermost object node of the earliest chosen choice that has one,
            else the last object node along ``links``, else ``None``.
        """

        for choice in self.choices:
            found = choice.object_path()
            if found is not None:
                return found
        return next(
            (pointer for pointer, node in reversed(self.links) if object_node(node)),
            None,
        )


@dataclass
class _Walk:
    """What walking a value with the schema has found so far.

    Attributes
    ----------
    cite
        The citation property's name in an answer, or ``None`` for the value of
        ``domain.json``, which holds no citations and gives each verbatim string as
        its text.
    schema
        The domain schema in use.
    active
        Each ``anyOf`` choice being applied, by the value's JSON Pointer and the
        choice's. A choice that leads back to itself at one value adds nothing.
        Shared with the walks of single choices.
    arrays
        What each array asks of its items, by the array's JSON Pointer.
    bad_forms
        The JSON Pointer of each object given for a verbatim string that is neither a
        copy nor a quote.
    cited
        Each value that names places, by its JSON Pointer, in the order reached.
    item_nodes
        The JSON Pointer of the ``items`` node of each of an array's schema nodes
        that has one, by the array's JSON Pointer.
    missing
        For each property a record needs and does not have, by the record's JSON
        Pointer and the property's name, the property's schema nodes with their JSON
        Pointers, in the order found.
    own_places
        In an answer, the places that only the window's answers cite. An item of an
        array told apart by places that cites only these gives each property it
        requires that has no empty value. ``None`` for a walk that applies no such
        rule, such as the merge's.
    problems
        For each value that does not fit, by its JSON Pointer and what is wrong, the
        JSON Pointer of the schema node that found it and whether the failure for it
        is strict, in the order found.
    trials
        What walking a value with one ``anyOf`` choice alone found wrong, by the
        value's JSON Pointer, the choice's, and what its array asks of it. Shared
        with the walks of single choices, so each is walked once.
    """

    cite: str | None
    schema: _Node
    support: str | None = None
    records: dict[str, Mapping[str, JsonValue]] = field(default_factory=dict)
    active: set[tuple[str, str]] = field(default_factory=set)
    arrays: "dict[str, ArrayItems]" = field(default_factory=dict)
    bad_forms: set[str] = field(default_factory=set)
    cited: "dict[str, Cited]" = field(default_factory=dict)
    item_nodes: dict[str, tuple[str, ...]] = field(default_factory=dict)
    missing: dict[tuple[str, str], list[tuple[str, _Node]]] = field(
        default_factory=dict
    )
    own_places: frozenset[str] | None = None
    problems: dict[tuple[str, str], tuple[str, bool]] = field(default_factory=dict)
    trials: "dict[tuple[str, str, ArrayItems], tuple[tuple[str, str], ...]]" = field(
        default_factory=dict
    )

    def fail(
        self, pointer: str, text: str, *, schema: str, strict: bool = True
    ) -> None:
        """Record a value that does not fit, once for each location and problem.

        Parameters
        ----------
        pointer
            The value's JSON Pointer.
        text
            What is wrong, without the value's location.
        schema
            The JSON Pointer of the schema node that found it.
        strict
            Whether a ``shape`` failure for it is strict, as `CheckFailure.strict`
            defines it.
        """

        self.problems.setdefault((pointer, text), (schema, strict))

    def result(self) -> "AnswerWalk":
        """Give what the walk found.

        Returns
        -------
        AnswerWalk
            The arrays and their ``items`` nodes, malformed copies and quotes, cited
            values and problems found.
        """

        return AnswerWalk(
            arrays=dict(self.arrays),
            bad_forms=frozenset(self.bad_forms),
            cited=dict(self.cited),
            item_nodes=dict(self.item_nodes),
            problems=[
                Problem(pointer=pointer, schema_path=schema, strict=strict, text=text)
                for (pointer, text), (schema, strict) in self.problems.items()
            ],
            records=self.records,
        )

    def trial(self) -> "_Walk":
        """Start a walk that finds nothing yet, to try one choice of an ``anyOf``.

        Returns
        -------
        _Walk
            A walk with the same citation property, own places and schema, which
            shares the choices being applied and the walks of single choices.
        """

        return _Walk(
            active=self.active,
            cite=self.cite,
            own_places=self.own_places,
            schema=self.schema,
            support=self.support,
            trials=self.trials,
        )


@dataclass(frozen=True)
class AnswerWalk:
    """What walking a value with the domain schema found.

    Attributes
    ----------
    arrays
        What each array asks of its items, by the array's JSON Pointer in the value.
    bad_forms
        The JSON Pointer of each object given for a verbatim string that is neither a
        copy nor a quote.
    cited
        Each record, copy and quote, by its JSON Pointer in the value, in the order
        reached.
    item_nodes
        The JSON Pointer of the ``items`` node of each of an array's schema nodes
        that has one, by the array's JSON Pointer in the value.
    problems
        Each value that does not fit, in the order found.
    """

    arrays: "dict[str, ArrayItems]"
    records: Mapping[str, Mapping[str, JsonValue]]
    bad_forms: frozenset[str]
    cited: "dict[str, Cited]"
    item_nodes: dict[str, tuple[str, ...]]
    problems: "list[Problem]"


@dataclass(frozen=True)
class ArrayItems:
    """What an array asks of each of its items.

    Attributes
    ----------
    by_places
        Whether the items are told apart by places.
    keys
        The fields that tell the items apart, for an array told apart by key fields;
        empty for any other array.
    """

    by_places: bool = False
    keys: tuple[str, ...] = ()


@dataclass(frozen=True)
class Cited:
    """A value that names places: a record, a copy or a quote.

    Attributes
    ----------
    by_places
        Whether it is an item of an array told apart by places.
    kind
        What the value is. A record is an ``object``.
    places
        The places it names: a record's citations, a copy's place or a quote's
        ``from``.
    pointer
        Its JSON Pointer.
    quote
        A quote's text, else ``None``.
    reading
        Table ID and local ordinal for a crossing quote, otherwise None.
    schema_path
        For a record, the JSON Pointer of its schema node, after following ``$ref``.
        ``None`` for a copy, a quote, or a record that no object node describes.
    """

    by_places: bool
    kind: Literal["copy", "object", "quote"]
    places: tuple[str, ...]
    pointer: str
    quote: str | None
    reading: tuple[str, int] | None
    schema_path: str | None


@dataclass(frozen=True)
class EmptyValue:
    """The empty value of a property that a record needs and no answer gave.

    Attributes
    ----------
    holder
        The JSON Pointer of the record, or ``None`` when the value is the root's.
    name
        The property's name, or ``None`` for the root.
    value
        The empty value.
    """

    holder: str | None
    name: str | None
    value: JsonValue


@dataclass(frozen=True)
class Problem:
    """A value that does not fit the schema, or the answer form.

    Attributes
    ----------
    pointer
        The value's JSON Pointer.
    schema_path
        The JSON Pointer of the schema node that found the problem.
    strict
        Whether a ``shape`` failure for it is strict, as `CheckFailure.strict`
        defines it.
    text
        What is wrong, without the value's location.
    """

    pointer: str
    schema_path: str
    strict: bool
    text: str


def _admits(walk: _Walk, value: JsonValue, *, node: _Node, pointer: str) -> bool:
    """Tell whether an ``anyOf`` choice's types admit a value's JSON type.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    node
        The choice.
    pointer
        The choice's JSON Pointer in the schema.

    Returns
    -------
    bool
        Whether every node along the choice's ``$ref`` chain that has a ``type``
        names one the value is of. In an answer, a string copied word for word
        admits an object, as a copy or a quote.
    """

    for _, linked in _chain(pointer, node=node, schema=walk.schema):
        types = _types(linked)
        copies = walk.cite is not None and _verbatim_node(linked)
        if not types or (copies and isinstance(value, dict)):
            continue
        if not any(_fits(value, name=name) for name in types):
            return False
    return True


def _array_items(nodes: Sequence[tuple[str, _Node]], *, schema: _Node) -> ArrayItems:
    """Choose how to identify the items of an array.

    Parameters
    ----------
    nodes
        The array's schema nodes, with their JSON Pointers.
    schema
        The whole schema, for following references to the item type.

    Returns
    -------
    ArrayItems
        The key fields when every array node gives the same valid list in the
        same order. Otherwise, identify records by their places.

    Examples
    --------
    >>> item = {
    ...     "type": "object",
    ...     "properties": {"name": {"type": "string"}},
    ...     "required": ["name"],
    ... }
    >>> node = {"type": "array", "items": item, "x-key": ["name"]}
    >>> _array_items(nodes=[("", node)], schema=node)
    ArrayItems(by_places=False, keys=('name',))
    >>> repeated = node | {"x-key": ["name", "name"]}
    >>> _array_items(nodes=[("", repeated)], schema=repeated)
    ArrayItems(by_places=True, keys=())
    >>> other = node | {"x-key": "position"}
    >>> _array_items(nodes=[("/a", node), ("/b", other)], schema={})
    ArrayItems(by_places=True, keys=())
    """

    rules = [
        key_fields(node=node, schema=schema) for _, node in nodes if _array_node(node)
    ]
    if rules and rules[0] and all(rule == rules[0] for rule in rules):
        return ArrayItems(keys=rules[0])
    return ArrayItems(by_places=True)


def _array_node(node: _Node) -> bool:
    """Tell whether a schema node describes an array.

    Parameters
    ----------
    node
        The node.

    Returns
    -------
    bool
        Whether its ``type`` includes ``array``, or it has no ``type`` and has
        ``items``.

    Examples
    --------
    >>> _array_node({"type": ["array", "null"]})
    True
    >>> _array_node({"items": {"type": "string"}})
    True
    >>> _array_node({"$ref": "#/$defs/steps"})
    False
    """

    if "type" in node:
        return "array" in node_types(node)
    return "items" in node


def _chain(pointer: str, *, node: _Node, schema: _Node) -> list[tuple[str, _Node]]:
    """List a node and each node its ``$ref`` leads to, in turn.

    Parameters
    ----------
    pointer
        The node's JSON Pointer in the schema.
    node
        The node.
    schema
        The whole schema.

    Returns
    -------
    list[tuple[str, _Node]]
        The node and the nodes its references name, with their JSON Pointers. The
        list stops at a ``$ref`` seen before or one that names no node.
    """

    chain = [(pointer, node)]
    seen: set[str] = set()
    while isinstance(ref := node.get("$ref"), str) and ref not in seen:
        seen.add(ref)
        target = ref_target(ref, schema=schema)
        if target is None:
            break
        node = target
        chain.append((ref_pointer(ref), node))
    return chain


def _check_node(  # noqa: PLR0913 - each fact a value is checked with
    walk: _Walk, value: JsonValue, *, at: str, node: _Node, pointer: str, copies: bool
) -> None:
    """Check a value against one schema node's ``type`` and ``enum``.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    at
        Its JSON Pointer.
    node
        The schema node.
    pointer
        The node's JSON Pointer in the schema.
    copies
        Whether the value is a string copied word for word in an answer, given as a
        copy or a quote. Its ``string`` type then takes either form, and ``enum``,
        which applies to the text the copy or quote gives, is left to the
        validation of ``domain.json``.
    """

    types = _types(node)
    names = (
        ["copy" if name == "string" else name for name in types] if copies else types
    )
    problem = _types_problem(value, names=names) if names else None
    if problem is not None:
        walk.fail(at, problem, schema=pointer)
    enum = node.get("enum")
    if copies or not isinstance(enum, list):
        return
    if not any(_equal(value, other) for other in enum):
        values = ", ".join(json_line(other) for other in enum)
        walk.fail(at, f"{json_line(value)} is not one of {values}", schema=pointer)


def _choose(  # noqa: PLR0913 - each fact a value is walked with
    walk: _Walk,
    value: JsonValue,
    *,
    at: str,
    item: ArrayItems,
    node: _Node,
    pointer: str,
) -> list[tuple[str, _Node]]:
    """Choose the choices of a node's ``anyOf`` that a value takes.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    at
        Its JSON Pointer.
    item
        What its array asks of it, when it is an item of an array.
    node
        The schema node, which may hold an ``anyOf``.
    pointer
        The node's JSON Pointer in the schema.

    Returns
    -------
    list[tuple[str, _Node]]
        Each choice the value fits, with its JSON Pointer. When it fits none, the
        closest choice that admits its JSON type. When none admits it, nothing, and
        a problem names each choice's first problem. Nothing for a node with no
        ``anyOf`` of schema nodes.
    """

    choices = node.get("anyOf")
    if not isinstance(choices, list):
        return []
    options: list[tuple[str, _Node]] = [
        (f"{pointer}/anyOf/{index}", choice)
        for index, choice in enumerate(choices)
        if isinstance(choice, Mapping)
    ]
    tried = [
        (
            link,
            choice,
            _trial(walk, value, at=at, item=item, node=choice, pointer=link),
        )
        for link, choice in options
    ]
    fitting = [(link, choice) for link, choice, problems in tried if not problems]
    if fitting or not tried:
        return fitting
    admitted = [
        (len(problems), order, link, choice)
        for order, (link, choice, problems) in enumerate(tried)
        if _admits(walk, value, node=choice, pointer=link)
    ]
    if admitted:
        _, _, link, choice = min(admitted, key=lambda found: found[:2])
        return [(link, choice)]
    notes = [
        f"Choice {order + 1}, at {_where(problems[0][0])}: {problems[0][1]}."
        for order, (_, _, problems) in enumerate(tried)
    ]
    walk.fail(
        at,
        " ".join(['the value fits none of the "anyOf" choices.', *notes]),
        schema=pointer,
    )
    return []


def _closed_problems(
    walk: _Walk,
    value: Mapping[str, JsonValue],
    *,
    at: str,
    nodes: Sequence[tuple[str, _Node]],
) -> None:
    """Check a record's properties against each node's ``additionalProperties``.

    Parameters
    ----------
    walk
        The walk.
    value
        The record.
    at
        Its JSON Pointer.
    nodes
        Its schema nodes, with their JSON Pointers.
    """

    names = [name for name in value if name not in (walk.cite, walk.support)]
    for pointer, node in nodes:
        if node.get("additionalProperties") is not False:
            continue
        properties = node.get("properties")
        named = properties if isinstance(properties, Mapping) else {}
        for name in names:
            if name not in named:
                walk.fail(
                    at,
                    f"{json_line(name)} is not a property of this object",
                    schema=pointer,
                )


def _copy_or_quote(
    walk: _Walk, value: Mapping[str, JsonValue], *, at: str, pointer: str
) -> None:
    """Check a copy or a quote, and record the places it names.

    Parameters
    ----------
    walk
        The walk.
    value
        The object given for a string copied word for word.
    at
        Its JSON Pointer in the answer.
    pointer
        The JSON Pointer of its schema node.
    """

    reading = _reading_ref(value.get("reading"))
    place = value.get("copy")
    quote = value.get("quote")
    sources = value.get("from")
    if set(value) == {"copy"} and isinstance(place, str):
        walk.cited[at] = Cited(
            by_places=False,
            kind="copy",
            places=(place,),
            pointer=at,
            quote=None,
            reading=None,
            schema_path=None,
        )
    elif (
        (
            set(value) == {"from", "quote"}
            or (reading is not None and set(value) == {"from", "quote", "reading"})
        )
        and isinstance(quote, str)
        and isinstance(sources, list)
        and sources
        and all(isinstance(source, str) for source in sources)
    ):
        walk.cited[at] = Cited(
            by_places=False,
            kind="quote",
            places=tuple(source for source in sources if isinstance(source, str)),
            pointer=at,
            reading=reading,
            quote=quote,
            schema_path=None,
        )
    else:
        walk.bad_forms.add(at)
        walk.fail(
            at,
            f"expected {_FORMS} with nothing else and at least one place in "
            f'"from", got {json_line(value)}',
            schema=pointer,
        )


def _empty_objects(
    nodes: Sequence[tuple[str, _Node]],
    *,
    at: str,
    schema: _Node,
    seen: frozenset[str],
) -> Iterator[dict[str, JsonValue]]:
    """Build the empty objects a value's schema nodes may take, by the fill's rule.

    Parameters
    ----------
    nodes
        The value's schema nodes, with their JSON Pointers.
    at
        The value's JSON Pointer in the value of ``domain.json``.
    schema
        The domain schema in use.
    seen
        The JSON Pointers of the ``$ref`` targets followed on the way down.

    Yields
    ------
    dict[str, JsonValue]
        The object that gives each property the object nodes along the nodes'
        ``$ref`` chains require its empty value, when each has one. Then the objects
        each ``anyOf`` choice along the chains builds, in order. Nothing when a
        chain follows a ``$ref`` in ``seen``.
    """

    links: list[tuple[str, _Node]] = []
    followed: set[str] = set()
    for pointer, node in nodes:
        found = _chain(pointer, node=node, schema=schema)
        links.extend(found)
        followed.update(link for link, _ in found[1:])
    if not followed.isdisjoint(seen):
        return
    seen = seen | followed
    owners = [(link, node) for link, node in links if object_node(node)]
    built = (
        _required_object(owners, at=at, schema=schema, seen=seen) if owners else None
    )
    if built is not None:
        yield built
    for link, node in links:
        choices = node.get("anyOf")
        for index, choice in enumerate(choices if isinstance(choices, list) else []):
            if isinstance(choice, Mapping):
                yield from _empty_objects(
                    [(f"{link}/anyOf/{index}", choice)], at=at, schema=schema, seen=seen
                )


def _empty_value(
    nodes: Sequence[tuple[str, _Node]],
    *,
    at: str,
    schema: _Node,
    seen: frozenset[str],
) -> tuple[JsonValue] | None:
    """Find the empty value a property's schema nodes allow.

    Parameters
    ----------
    nodes
        The property's schema nodes, with their JSON Pointers.
    at
        The property's JSON Pointer in the value of ``domain.json``.
    schema
        The domain schema in use.
    seen
        The JSON Pointers of the ``$ref`` targets followed on the way down.

    Returns
    -------
    tuple[JsonValue] | None
        The first of ``null``, ``[]`` and the objects `_empty_objects` builds that
        validates at ``at``, alone in a tuple, since it may be ``null``. ``None``
        when none validates.
    """

    empty: list[JsonValue] = [None, []]
    for candidate in chain(
        empty, _empty_objects(nodes, at=at, schema=schema, seen=seen)
    ):
        if _validated(candidate, at=at, nodes=nodes, schema=schema):
            return (candidate,)
    return None


def _equal(value: JsonValue, other: JsonValue) -> bool:
    """Tell whether two JSON values are equal as JSON compares them.

    Parameters
    ----------
    value
        A value from the answer.
    other
        An ``enum`` value.

    Returns
    -------
    bool
        Whether they are equal. ``true`` is not ``1``, and ``1`` is ``1.0``.
    """

    if isinstance(value, bool) or isinstance(other, bool):
        return isinstance(value, bool) and isinstance(other, bool) and value == other
    if isinstance(value, int | float) and isinstance(other, int | float):
        return value == other
    return type(value) is type(other) and value == other


def _failure(  # noqa: PLR0913 - each fact a failure records
    check: ProjectionCheckName,
    problem: str,
    *,
    places: Iterable[str] = (),
    pointer: str,
    strict: bool = True,
    window: str,
) -> CheckFailure:
    """Make a check failure about a value of an answer.

    Parameters
    ----------
    check
        The check that failed.
    problem
        What is wrong, without the value's location.
    places
        The places the failure is about, if any.
    pointer
        The value's JSON Pointer in the answer.
    strict
        Whether the failure is strict, as `CheckFailure.strict` defines it.
    window
        The window's ID.

    Returns
    -------
    CheckFailure
        The failure, whose message starts with the check's name and the value's
        location, with no ``left_because``.
    """

    details: dict[str, object] = {"pointer": pointer, "window": window}
    listed = list(places)
    if listed:
        details["places"] = listed
    return CheckFailure(
        details=details,
        left_because=None,
        message=f"{check}: at {_where(pointer)}, {problem}",
        page_index=None,
        strict=strict,
    )


def _fits(value: JsonValue, *, name: str) -> bool:
    """Tell whether a value is of a JSON type.

    Parameters
    ----------
    value
        The value.
    name
        The type's name.

    Returns
    -------
    bool
        Whether the value is of that type. A number with no fraction, such as
        ``2.0``, is an ``integer``, and ``true`` and ``false`` are not numbers.
    """

    if isinstance(value, bool):
        return name == "boolean"
    if isinstance(value, int):
        return name in ("integer", "number")
    if isinstance(value, float):
        return name == "number" or (name == "integer" and value.is_integer())
    kinds = {"array": list, "object": dict, "string": str}
    return value is None if name == "null" else isinstance(value, kinds.get(name, ()))


def _held_in_window(walk: _Walk, value: Mapping[str, JsonValue]) -> bool:
    """Tell whether a record of an answer cites places, all of them the window's own.

    Parameters
    ----------
    walk
        The walk.
    value
        The record.

    Returns
    -------
    bool
        Whether the walk has own places and the record's citation property lists at
        least one place, each of them among the own places.
    """

    if walk.own_places is None or walk.cite is None:
        return False
    listed = value.get(walk.cite)
    return (
        isinstance(listed, list)
        and bool(listed)
        and all(
            isinstance(reference, str) and reference in walk.own_places
            for reference in listed
        )
    )


def _kind(value: JsonValue) -> str:
    """Name a value's JSON type, for a message.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    str
        Such as ``an object``, ``a string`` or ``null``.
    """

    for name in ("boolean", "integer", "number", "null", "array", "object", "string"):
        if _fits(value, name=name):
            return _TYPE_NAMES[name]
    return "a value of no JSON type"


def _listed(names: Sequence[str]) -> str:
    """Join names for a message.

    Parameters
    ----------
    names
        The names.

    Returns
    -------
    str
        The names, the last two joined by ``or``.

    Examples
    --------
    >>> _listed(["a string", "an array", "null"])
    'a string, an array or null'
    """

    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} or {names[-1]}"


def _place_failures(
    cited: Cited,
    *,
    allowed: Mapping[str, Place],
    places: Mapping[str, Place],
    window: Window,
) -> list[CheckFailure]:
    """Check that each place a value names is in the document and in the window.

    Parameters
    ----------
    cited
        The value.
    allowed
        The places on complete lines in this request.
    places
        Every place of ``document.json``, by reference.
    window
        The window the answer fills.

    Returns
    -------
    list[CheckFailure]
        One failure for each place, named once, that is not in the document or not
        in the window or its context.
    """

    failures = []
    references = (
        cited.places if cited.reading is None else (cited.reading[0], *cited.places)
    )
    for reference in dict.fromkeys(references):
        if reference not in places:
            problem = f"{json_line(reference)} is no place in the document"
        elif reference not in allowed:
            problem = (
                f"{json_line(reference)} is not in this window. Cite only the places "
                "of the window's lines and its context lines"
            )
        else:
            continue
        failures.append(
            _failure(
                "places",
                problem,
                places=[reference],
                pointer=cited.pointer,
                window=window.id,
            )
        )
    return failures


def _quote_problem(
    cited: Cited, *, markers: Sequence[str], places: Mapping[str, Place]
) -> str | None:
    """Check that a quote is part of the printed lines of the places it comes from.

    Parameters
    ----------
    cited
        The quote.
    markers
        The list markers ``document.json`` records, longest first.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    str | None
        What is wrong, or ``None`` when the quote fits or names a place that is not
        in the document, which the ``places`` check reports. The quote fits when its
        whitespace-free form is in that of the places' printed lines, joined by line
        breaks in reading order, or its comparison form is not empty and is in that
        of those lines.
    """

    quote = cited.quote or ""
    if not whitespace_free_form(quote):
        return f"the quote {json_line(quote)} holds no text once whitespace is left out"
    if any(reference not in places for reference in cited.places):
        return None
    sources = sorted(
        {reference: places[reference] for reference in cited.places}.values(),
        key=lambda place: place.position,
    )
    lines = [line for place in sources for line in place.lines]
    text = "\n".join(lines)
    if whitespace_free_form(quote) in whitespace_free_form(text):
        return None
    compared = comparison_form(quote, markers=markers)
    if compared and compared in comparison_form(text, markers=markers):
        return None
    return (
        f"the quote {json_line(quote)} is not word for word in the printed lines of "
        f"its places, {json_line(lines)}. Quote the text as printed, or cite the "
        "places it comes from"
    )


def _reading_ref(value: JsonValue) -> tuple[str, int] | None:
    """Accept only an explicit table and nonnegative integer ordinal."""

    if not isinstance(value, dict) or set(value) != {"table", "ordinal"}:
        return None
    table, ordinal = value["table"], value["ordinal"]
    if isinstance(table, str) and type(ordinal) is int and ordinal >= 0:
        return table, ordinal
    return None


def _required_names(nodes: Sequence[tuple[str, _Node]]) -> Iterator[tuple[str, str]]:
    """List the properties a record's schema nodes require.

    Parameters
    ----------
    nodes
        The record's schema nodes, with their JSON Pointers.

    Yields
    ------
    tuple[str, str]
        The JSON Pointer of each node and each property name its ``required``
        gives, in order.
    """

    for pointer, node in nodes:
        required = node.get("required")
        for name in required if isinstance(required, list) else []:
            if isinstance(name, str):
                yield pointer, name


def _required_object(
    owners: Sequence[tuple[str, _Node]],
    *,
    at: str,
    schema: _Node,
    seen: frozenset[str],
) -> dict[str, JsonValue] | None:
    """Build an object from the empty values of its object nodes' required properties.

    Parameters
    ----------
    owners
        The object nodes, with their JSON Pointers.
    at
        The object's JSON Pointer in the value of ``domain.json``.
    schema
        The domain schema in use.
    seen
        The JSON Pointers of the ``$ref`` targets followed on the way down.

    Returns
    -------
    dict[str, JsonValue] | None
        Each property the nodes' ``required`` names, in order, with its empty value,
        or ``None`` when one of them has none.
    """

    names: dict[str, None] = {}
    for _, node in owners:
        required = node.get("required")
        for name in required if isinstance(required, list) else []:
            if isinstance(name, str):
                names[name] = None
    built: dict[str, JsonValue] = {}
    for name in names:
        children = [
            (f"{link}/properties/{escape(name)}", child)
            for link, node in owners
            if isinstance(properties := node.get("properties"), Mapping)
            and isinstance(child := properties.get(name), Mapping)
        ]
        found = _empty_value(
            children, at=f"{at}/{escape(name)}", schema=schema, seen=seen
        )
        if found is None:
            return None
        built[name] = found[0]
    return built


def _required_problems(  # noqa: PLR0913 - each fact a record is checked with
    walk: _Walk,
    value: Mapping[str, JsonValue],
    *,
    at: str,
    home: str,
    item: ArrayItems,
    named: Mapping[str, list[tuple[str, _Node]]],
    nodes: Sequence[tuple[str, _Node]],
) -> None:
    """Check that a record has the properties it needs.

    In an answer, a record needs the key fields of its array. An item of an array
    told apart by places that cites places, all of them the window's own, also needs
    each property its nodes' ``required`` names that has no empty value, since the
    fill cannot complete it.

    In the value of ``domain.json``, it needs every property its nodes' ``required``
    names, and each one it lacks is recorded with its schema nodes, for the fill.

    Parameters
    ----------
    walk
        The walk.
    value
        The record.
    at
        Its JSON Pointer.
    home
        The JSON Pointer of the schema node that asks for the key fields.
    item
        What its array asks of it, when it is an item of an array.
    named
        The schema nodes of each property its nodes name, with their JSON Pointers.
    nodes
        Its schema nodes, with their JSON Pointers.
    """

    if walk.cite is None:
        for pointer, name in _required_names(nodes):
            if name not in value:
                walk.fail(at, f"the object has no {json_line(name)}", schema=pointer)
                walk.missing.setdefault((at, name), named.get(name, []))
        return
    # A missing key field and a missing property under the window's own rule are not
    # strict, since the window's text may not print the value.
    for name in item.keys:
        if name not in value:
            walk.fail(
                at, f"the object has no {json_line(name)}", schema=home, strict=False
            )
    if not item.by_places or not _held_in_window(walk, value):
        return
    for pointer, name in _required_names(nodes):
        if name in value:
            continue
        empty = _empty_value(
            named.get(name, []),
            at=f"{at}/{escape(name)}",
            schema=walk.schema,
            seen=frozenset(),
        )
        if empty is None:
            walk.fail(
                at,
                f"the object has no {json_line(name)}, which the answer form "
                "requires. Every place it cites is in the window's units, so no other "
                "window's answer completes it. Give its value as the window or its "
                "context prints it",
                schema=pointer,
                strict=False,
            )


def _tree(
    walk: _Walk,
    value: JsonValue,
    *,
    at: str,
    chain: Sequence[tuple[str, _Node]],
    item: ArrayItems,
) -> _Nodes:
    """Find the schema nodes a value takes from one node it sits at.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    at
        Its JSON Pointer.
    chain
        The node and each node its ``$ref`` leads to, from `_chain`.
    item
        What its array asks of it, when it is an item of an array.

    Returns
    -------
    _Nodes
        The chain and the nodes of each choice chosen at each ``anyOf`` along it.
    """

    choices = []
    for link, linked in chain:
        for pointer, choice in _choose(
            walk, value, at=at, item=item, node=linked, pointer=link
        ):
            if (at, pointer) in walk.active:
                continue
            walk.active.add((at, pointer))
            choices.append(
                _tree(
                    walk,
                    value,
                    at=at,
                    chain=_chain(pointer, node=choice, schema=walk.schema),
                    item=item,
                )
            )
            walk.active.discard((at, pointer))
    return _Nodes(choices=tuple(choices), links=tuple(chain))


def _trial(  # noqa: PLR0913 - each fact a value is walked with
    walk: _Walk,
    value: JsonValue,
    *,
    at: str,
    item: ArrayItems,
    node: _Node,
    pointer: str,
) -> tuple[tuple[str, str], ...]:
    """Walk a value with one ``anyOf`` choice alone, and give what is wrong.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    at
        Its JSON Pointer.
    item
        What its array asks of it, when it is an item of an array.
    node
        The choice.
    pointer
        The choice's JSON Pointer in the schema.

    Returns
    -------
    tuple[tuple[str, str], ...]
        Each problem's JSON Pointer and text, in the order found. Empty when the
        value fits, or when the choice is already being applied to the value, since
        a choice that leads back to itself adds nothing.
    """

    key = (at, pointer, item)
    found = walk.trials.get(key)
    if found is not None:
        return found
    if (at, pointer) in walk.active:
        return ()
    trial = walk.trial()
    walk.active.add((at, pointer))
    _walk(trial, value, at=at, item=item, nodes=[(pointer, node)])
    walk.active.discard((at, pointer))
    found = tuple(trial.problems)
    walk.trials[key] = found
    return found


def _types(node: _Node) -> list[str]:
    """List the JSON types a node's ``type`` names, leaving out unknown names.

    Parameters
    ----------
    node
        The node.

    Returns
    -------
    list[str]
        The JSON types it names, or an empty list when it names none.

    Examples
    --------
    >>> _types({"type": ["date", "string"]})
    ['string']
    """

    return [name for name in node_types(node) if name in _TYPE_NAMES]


def _types_problem(value: JsonValue, *, names: Sequence[str]) -> str | None:
    """Check a value's JSON type against a node's ``type``.

    Parameters
    ----------
    value
        The value.
    names
        The types the node names, with ``copy`` for the copy and quote forms.

    Returns
    -------
    str | None
        What is wrong, or ``None`` when the value is of one of the types.
    """

    for name in names:
        if name == "copy" and isinstance(value, dict):
            return None
        if name != "copy" and _fits(value, name=name):
            return None
    expected = [_FORMS if name == "copy" else _TYPE_NAMES[name] for name in names]
    return f"expected {_listed(expected)}, got {_kind(value)}"


def _validated(
    value: JsonValue, *, at: str, nodes: Sequence[tuple[str, _Node]], schema: _Node
) -> bool:
    """Tell whether a value of ``domain.json`` fits its schema nodes.

    Parameters
    ----------
    value
        The value.
    at
        Its JSON Pointer in the value of ``domain.json``.
    nodes
        Its schema nodes, with their JSON Pointers.
    schema
        The domain schema in use.

    Returns
    -------
    bool
        Whether walking it with its nodes finds nothing wrong.
    """

    walk = _Walk(cite=None, schema=schema)
    _walk(walk, value, at=at, item=ArrayItems(), nodes=nodes)
    return not walk.problems


def _verbatim_node(node: _Node) -> bool:
    """Tell whether a node is a string copied word for word.

    Parameters
    ----------
    node
        The node.

    Returns
    -------
    bool
        Whether it has ``"x-verbatim": true`` and its ``type`` includes ``string``.
    """

    return node.get("x-verbatim") is True and "string" in _types(node)


def _verbatim_problem(
    cited: Cited, *, markers: Sequence[str], places: Mapping[str, Place]
) -> str | None:
    """Check a copy or a quote against the text of its places.

    Parameters
    ----------
    cited
        The copy or quote.
    markers
        The list markers ``document.json`` records, longest first.
    places
        Every place of ``document.json``, by reference.

    Returns
    -------
    str | None
        What is wrong, or ``None`` when it fits or names a place that is not in the
        document.
    """

    if cited.reading is not None:
        if checked_reading(cited, places=places) is None:
            return (
                "the reading must name a visible table and ordinal, quote its "
                "complete text and cite its cells once each in first-use order"
            )
        return None
    if cited.kind == "quote":
        return _quote_problem(cited, markers=markers, places=places)
    place = places.get(cited.places[0])
    if place is None or len(place.texts) == 1:
        return None
    holds = "no printed text" if not place.texts else f"{len(place.texts)} texts"
    return (
        f"the copy names {json_line(place.id)}, which holds {holds}. Copy a place "
        "with one text, such as one of its entries or cells, or quote the text"
    )


def _walk(
    walk: _Walk,
    value: JsonValue,
    *,
    at: str,
    item: ArrayItems,
    nodes: Sequence[tuple[str, _Node]],
) -> None:
    """Walk a value with every schema node that applies to it.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    at
        Its JSON Pointer in the answer.
    item
        What its array asks of it, when it is an item of an array.
    nodes
        The schema nodes it sits at, with their JSON Pointers. The list is empty for
        a value that no node describes.
    """

    trees = [
        _tree(
            walk,
            value,
            at=at,
            chain=_chain(pointer, node=node, schema=walk.schema),
            item=item,
        )
        for pointer, node in nodes
    ]
    # Each node once, in the order first reached.
    every = list(
        {pointer: node for tree in trees for pointer, node in tree.every()}.items()
    )
    verbatim = [pointer for pointer, node in every if _verbatim_node(node)]
    copies = walk.cite is not None and bool(verbatim)
    for pointer, node in every:
        _check_node(walk, value, at=at, copies=copies, node=node, pointer=pointer)

    if isinstance(value, dict) and copies:
        _copy_or_quote(walk, value, at=at, pointer=verbatim[0])
    elif isinstance(value, dict):
        schema_path = next(
            (found for tree in trees if (found := tree.object_path()) is not None),
            None,
        )
        _walk_record(
            walk, value, at=at, item=item, nodes=every, schema_path=schema_path
        )
    elif isinstance(value, list):
        _walk_array(walk, value, at=at, nodes=every)


def _walk_array(
    walk: _Walk,
    value: list[JsonValue],
    *,
    at: str,
    nodes: Sequence[tuple[str, _Node]],
) -> None:
    """Walk each item of an array with its nodes' ``items``, and record what it asks.

    Parameters
    ----------
    walk
        The walk.
    value
        The array.
    at
        Its JSON Pointer in the answer.
    nodes
        Its schema nodes, with their JSON Pointers.
    """

    item = _array_items(nodes=nodes, schema=walk.schema)
    walk.arrays[at] = item
    items = [
        (f"{pointer}/items", found)
        for pointer, node in nodes
        if isinstance(found := node.get("items"), Mapping)
    ]
    walk.item_nodes[at] = tuple(pointer for pointer, _ in items)
    for index, child in enumerate(value):
        _walk(walk, child, at=f"{at}/{index}", item=item, nodes=items)


def _walk_citations(walk: _Walk, value: JsonValue, *, at: str, pointer: str) -> None:
    """Check that an object's citations are a list of places.

    Parameters
    ----------
    walk
        The walk.
    value
        The citation property's value.
    at
        Its JSON Pointer in the answer.
    pointer
        The JSON Pointer of the object's schema node.
    """

    if not isinstance(value, list):
        walk.fail(
            at, f"expected an array of places, got {_kind(value)}", schema=pointer
        )
        return
    for index, reference in enumerate(value):
        if not isinstance(reference, str):
            walk.fail(
                f"{at}/{index}",
                f"expected a place, got {_kind(reference)}",
                schema=pointer,
            )


def _walk_record(  # noqa: PLR0913 - each fact a value is walked with
    walk: _Walk,
    value: dict[str, JsonValue],
    *,
    at: str,
    item: ArrayItems,
    nodes: Sequence[tuple[str, _Node]],
    schema_path: str | None,
) -> None:
    """Walk each property of a record, check the ones it needs and record it.

    Parameters
    ----------
    walk
        The walk.
    value
        The record.
    at
        Its JSON Pointer in the answer.
    item
        What its array asks of it, when it is an item of an array.
    nodes
        Its schema nodes, with their JSON Pointers.
    schema_path
        The JSON Pointer of its schema node, or ``None`` when no object node
        describes it.
    """

    named: dict[str, list[tuple[str, _Node]]] = {}
    for pointer, node in nodes:
        properties = node.get("properties")
        for name, child in (
            properties.items() if isinstance(properties, Mapping) else ()
        ):
            if isinstance(child, Mapping):
                named.setdefault(name, []).append(
                    (f"{pointer}/properties/{escape(name)}", child)
                )
    home = schema_path if schema_path is not None else (nodes[0][0] if nodes else "")
    walk.records[at] = value
    for name, child in value.items():
        if name == walk.support:
            continue
        child_at = f"{at}/{escape(name)}"
        if walk.cite is not None and name == walk.cite:
            _walk_citations(walk, child, at=child_at, pointer=home)
        else:
            _walk(
                walk, child, at=child_at, item=ArrayItems(), nodes=named.get(name, [])
            )

    _closed_problems(walk, value, at=at, nodes=nodes)
    _required_problems(
        walk, value, at=at, home=home, item=item, named=named, nodes=nodes
    )
    listed = value.get(walk.cite) if walk.cite is not None else None
    walk.cited[at] = Cited(
        by_places=item.by_places,
        kind="object",
        places=tuple(
            reference
            for reference in (listed if isinstance(listed, list) else [])
            if isinstance(reference, str)
        ),
        pointer=at,
        quote=None,
        reading=None,
        schema_path=schema_path,
    )


def _where(pointer: str) -> str:
    """Name a value of an answer in a message.

    Parameters
    ----------
    pointer
        The value's JSON Pointer in the answer.

    Returns
    -------
    str
        ``the root`` for the root, else the pointer.
    """

    return pointer or "the root"


def check_results(
    failures: Mapping[ProjectionCheckName, list[CheckFailure]], *, attempts: int
) -> list[ProjectionCheckResult]:
    """Record each check's result on an answer, in the order the checks run.

    Parameters
    ----------
    failures
        Each check's failures on the answer, from `run_projection_checks`.
    attempts
        How many answers the model gave.

    Returns
    -------
    list[ProjectionCheckResult]
        The results for the answer file's ``checks``.
    """

    return [
        ProjectionCheckResult(
            attempts=attempts,
            failures=failures[name],
            name=name,
            passed=not failures[name],
        )
        for name in failures
    ]


def checked_reading(cited: Cited, *, places: Mapping[str, Place]) -> UnitReading | None:
    """Resolve only a complete sequence against visible cell ranges and sources."""

    if cited.reading is None:
        return None
    key, ordinal = cited.reading
    table = places.get(key)
    if table is None or not 0 <= ordinal < len(table.readings):
        return None
    reading = table.readings[ordinal]
    cells = tuple(dict.fromkeys(piece.place(key) for piece in reading.pieces))
    if (
        reading.ordinal != ordinal
        or reading.text != cited.quote
        or not cells
        or cells != cited.places
    ):
        return None
    for piece in reading.pieces:
        cell = places.get(piece.place(key))
        if cell is None or len(cell.texts) != 1 or piece.source not in cell.sources:
            return None
        text = cell.texts[0].text
        if (
            not 0 <= piece.start < piece.end <= len(text)
            or text[piece.start : piece.end] != piece.text
        ):
            return None
    return reading


def comparison_form(text: str, *, markers: Sequence[str]) -> str:
    r"""Give a text in the form a quote and its places' text are compared in.

    Parameters
    ----------
    text
        The text.
    markers
        The list markers ``document.json`` records, longest first, from
        `entry_markers`.

    Returns
    -------
    str
        The text after Unicode NFC normalization, with the leading whitespace of each
        line dropped, then one list marker followed by whitespace at the start of the
        line, then every whitespace character. A marker is one of ``markers`` or one
        character of Unicode category ``Pd``, ``Po``, ``Sm`` or ``So``. Case is kept.

    Examples
    --------
    >>> comparison_form("  - First line\n(b) Second  line", markers=["(b)"])
    'FirstlineSecondline'
    """

    lines = unicodedata.normalize("NFC", text).splitlines()
    return "".join(
        _WHITESPACE.sub("", without_marker(line.lstrip(), markers=markers))
        for line in lines
    )


def comparison_words(text: str, *, markers: Sequence[str]) -> list[str]:
    r"""Split a text into the words coverage compares.

    Parameters
    ----------
    text
        The text.
    markers
        The list markers ``document.json`` records, longest first, from
        `entry_markers`.

    Returns
    -------
    list[str]
        The words of each line in order, split at whitespace after the text's Unicode
        NFC normalization and the drop of the list marker that starts the line. Each
        word keeps only its letters, marks and numbers, and a word with none of them,
        such as ``|`` or a run of dots, is left out. A line's marker is never a word.

    Examples
    --------
    >>> comparison_words("• Wash hands:\n(b) Dry | them...", markers=["(b)"])
    ['Wash', 'hands', 'Dry', 'them']
    """

    words = []
    for line in unicodedata.normalize("NFC", text).splitlines():
        for word in without_marker(line.lstrip(), markers=markers).split():
            # Punctuation and symbols are left out, so "Rhodes," matches "Rhodes".
            kept = "".join(
                character
                for character in word
                if unicodedata.category(character)[0] in _WORD_CATEGORIES
            )
            if kept:
                words.append(kept)
    return words


def empty_values(value: JsonValue, *, schema: _Node) -> list[EmptyValue]:
    """Find the empty value of each required property no answer gave.

    Parameters
    ----------
    value
        The merged value of ``domain.json``, or ``None`` when no answer fills
        anything.
    schema
        The domain schema in use.

    Returns
    -------
    list[EmptyValue]
        For ``None``, the root's empty value, unless it is ``null`` or the root has
        none. Otherwise, for each property a record needs and does not have, in the
        order the walk finds them, its empty value when it has one. A property with
        none stays missing, for validation to report.

    Examples
    --------
    >>> schema = {
    ...     "type": "object",
    ...     "properties": {"items": {"type": "array"}, "note": {"type": "string"}},
    ...     "required": ["items", "note"],
    ... }
    >>> [(found.holder, found.name, found.value) for found in empty_values(
    ...     {}, schema=schema)]
    [('', 'items', [])]
    >>> [found.value for found in empty_values(None, schema=schema)]
    []
    """

    if value is None:
        found = _empty_value([("", schema)], at="", schema=schema, seen=frozenset())
        if found is None or found[0] is None:
            return []
        return [EmptyValue(holder=None, name=None, value=found[0])]
    walk = _Walk(cite=None, schema=schema)
    _walk(walk, value, at="", item=ArrayItems(), nodes=[("", schema)])
    filled = []
    for (holder, name), nodes in walk.missing.items():
        found = _empty_value(
            nodes, at=f"{holder}/{escape(name)}", schema=schema, seen=frozenset()
        )
        if found is not None:
            filled.append(EmptyValue(holder=holder, name=name, value=found[0]))
    return filled


def entry_markers(document: DocumentFile) -> tuple[str, ...]:
    """List the list markers ``document.json`` records, for the comparison form.

    Parameters
    ----------
    document
        The contents of ``document.json``.

    Returns
    -------
    tuple[str, ...]
        Each list entry's marker once, NFC-normalized and without whitespace at its
        ends, longest first. Empty markers are left out.
    """

    markers = {
        unicodedata.normalize("NFC", entry.marker).strip()
        for unit in document.units
        for entry in unit.entries or []
        if entry.marker
    }
    return tuple(sorted(markers - {""}, key=lambda marker: (-len(marker), marker)))


def retry_message(failures: Mapping[ProjectionCheckName, list[CheckFailure]]) -> str:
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
        "Code checked your answer against the answer form and the document's text, "
        "and found problems. Answer again with the whole answer.\n"
        + failure_groups(failures, shown="the window's text")
    )


def run_projection_checks(
    value: JsonValue,
    *,
    markers: Sequence[str],
    places: Mapping[str, Place],
    schema: _Node,
    window: Window,
) -> dict[ProjectionCheckName, list[CheckFailure]]:
    """Run every check on a window's answer, in order.

    Parameters
    ----------
    value
        The answer's ``value``: the domain's root object, or ``None`` when nothing
        in the window fills the schema, which passes every check.
    markers
        The list markers ``document.json`` records, from `entry_markers`.
    places
        Every place of ``document.json``, by reference, from `document_places`.
    schema
        The domain schema in use.
    window
        The window the answer fills.

    Returns
    -------
    dict[ProjectionCheckName, list[CheckFailure]]
        Each check's failures, in the order the checks run, with an empty list for a
        check that passed.
    """

    cite = citation_property(schema)
    units = set(window.units) - set(window.shared_headings)
    walk = walk_answer(
        value,
        own_places=[
            reference
            for reference, place in places.items()
            if (place.within[0] if place.within else place.id) in units
        ],
        schema=schema,
    )
    cited = list(walk.cited.values())
    allowed = local_places(window, places=places)
    attributes = contributions(
        walk.records,
        cite=cite,
        infer=False,
        name=support_property(schema),
        places=allowed,
    )
    verbatim = [
        (found, _verbatim_problem(found, markers=markers, places=allowed))
        for found in cited
        if found.kind != "object"
    ]
    return {
        "shape": [
            _failure(
                "shape",
                problem.text,
                pointer=problem.pointer,
                strict=problem.strict,
                window=window.id,
            )
            for problem in walk.problems
        ]
        + [
            _failure(check, problem, pointer=path, window=window.id)
            for check, path, problem in attributes.failures
            if check == "shape"
        ],
        "places": [
            failure
            for found in cited
            for failure in _place_failures(
                found, allowed=allowed, places=places, window=window
            )
        ]
        + [
            _failure(check, problem, pointer=path, window=window.id)
            for check, path, problem in attributes.failures
            if check == "places"
        ],
        "citations": [
            _failure(
                "citations",
                "the object cites no place. List the places its values come from in "
                f"{json_line(cite)}",
                pointer=found.pointer,
                window=window.id,
            )
            for found in cited
            if found.kind == "object" and found.pointer and not found.places
        ],
        "verbatim": [
            _failure(
                "verbatim",
                problem,
                places=found.places,
                pointer=found.pointer,
                window=window.id,
            )
            for found, problem in verbatim
            if problem is not None
        ],
    }


def validate_value(value: JsonValue, *, schema: _Node) -> AnswerWalk:
    """Validate the value of ``domain.json`` against the domain schema in use.

    Every keyword of the accepted subset is checked, ``required`` everywhere, with
    annotations whose names start with ``x-`` ignored. Each verbatim string is a
    string here, so its ``enum`` is checked too.

    ``required`` counts here, unlike in the walk of an answer. So a record under an
    ``anyOf`` takes only the choices whose required properties it has, and its
    schema node is one of them.

    Parameters
    ----------
    value
        The filled value; ``None`` when no answer fills anything. ``None`` is
        checked like any other value, so it fails a root that needs an object.
    schema
        The domain schema in use.

    Returns
    -------
    AnswerWalk
        Each value that does not fit, in the order found, and each object with the
        JSON Pointer of its schema node, by its JSON Pointer in the value.

    Examples
    --------
    >>> schema = {
    ...     "type": "array",
    ...     "items": {
    ...         "anyOf": [
    ...             {"type": "object", "required": ["text", "level"]},
    ...             {"type": "object", "required": ["text"]},
    ...         ]
    ...     },
    ... }
    >>> walk = validate_value([{"text": "Fractions"}], schema=schema)
    >>> walk.cited["/0"].schema_path, walk.problems
    ('/items/anyOf/1', [])
    """

    walk = _Walk(cite=None, schema=schema)
    _walk(walk, value, at="", item=ArrayItems(), nodes=[("", schema)])
    return walk.result()


def walk_answer(
    value: JsonValue, *, own_places: Collection[str] | None = None, schema: _Node
) -> AnswerWalk:
    """Walk a window's answer with the domain schema in use, as the checks see it.

    Parameters
    ----------
    value
        The answer's ``value`` in the answer form; ``None`` when nothing in the
        window fills the schema, which finds nothing.
    own_places
        The places that only the window's answers cite: those in its units, other
        than its headings that another window holds in its context. An item of an
        array told apart by places that cites places, all of them among these, is a
        ``shape`` problem for each property its nodes' ``required`` names that it
        lacks and that has no empty value. ``None``, as for the merge's walks,
        checks no such property.
    schema
        The domain schema in use.

    Returns
    -------
    AnswerWalk
        What each array asks of its items, each object, copy and quote, and each
        value that does not fit the answer form.
    """

    walk = _Walk(
        cite=citation_property(schema),
        own_places=None if own_places is None else frozenset(own_places),
        schema=schema,
        support=support_property(schema),
    )
    if value is not None:
        _walk(walk, value, at="", item=ArrayItems(), nodes=[("", schema)])
    return walk.result()
