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
  nothing wrong. In an answer each choice inherits the copy or quote form from
  the value's enclosing nodes and their references. Every fitting choice is
  chosen. When none fits, the closest choice is chosen. Among the choices whose
  ``type`` along their ``$ref`` chain admits the value's JSON type, it is the one
  whose walk finds the fewest problems, the earliest when tied. When no choice
  admits it, one problem says that the value fits none of the choices.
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
  gives those fields. A record told apart by places that cites a window unit
  or a heading needs each required property with no empty value (see
  `empty_values`), unless a shared heading identifies it across windows.
  Failures for either missing field are non-strict. The others are strict.
- ``places``: every place the answer names, in a citation, a copy or a quote's
  ``from``, is in ``document.json`` and in the window or its context.
- ``citations``: every record other than the root cites at least one place.
- ``verbatim``: a copy names a place with one printed text. A quote matches a
  nonempty substring of the cited texts in reading order after NFC normalization
  and whitespace removal. It may include or omit each cited entry's own marker,
  quote a marker alone or quote a leading number such as ``3.1`` of ``3.1 GRADE R``.

Each check returns every failure it finds, so one retry message can name them all. A
failure's message starts with its check's name. Its ``details`` give the ``window``'s
ID, the JSON Pointer of the value in the answer as ``pointer``, and the ``places`` it
is about when there are any.

The merge reads each answer with the same walk (`walk_answer`). `empty_values` finds
the empty value of each property the merged value's records need and no answer gave:
the first of ``null``, ``[]`` and an object made by the same rule from its own
required properties that validates there. Each choice adds its requirements to
those already in force. Stop when the same set of constraints would need
to construct another object on the current path.
`validate_value` checks the filled value of ``domain.json`` against the schema
itself. Every ``required`` holds, no citation property is accepted, and each
verbatim string is a string, its ``enum`` checked.
Its walk also gives each object of ``domain.json`` its schema node, since only a
walk where ``required`` holds tells apart ``anyOf`` choices that differ by their
required properties.
"""

# Standard Library
from collections.abc import Iterable, Iterator, Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass, field, replace
from itertools import chain
from typing import Literal

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.schemas import ProjectionCheckResult, UnitReading
from pydelity.projecting.places import (
    Place,
    Window,
    identifying_places,
    whitespace_free_form,
)
from pydelity.projecting.positions import Passage, resolve_text
from pydelity.projecting.prompts import (
    citation_property,
    copy_form_paths,
    object_node,
    support_property,
    verbatim_node,
)
from pydelity.projecting.support import Contributions, contributions
from pydelity.proposing.validators import (
    escape,
    key_fields,
    node_types,
    ref_pointer,
    ref_target,
)
from pydelity.review import CheckFailure, ProjectionCheckName, Reason, with_condition
from pydelity.utils.check_retries import failure_groups
from pydelity.utils.fingerprints import fingerprint, same_json
from pydelity.verifying.prompts import json_line

type _Container = dict[str, JsonValue] | list[JsonValue]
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


@dataclass(frozen=True)
class _Location:
    """The constraints a value carries into each choice at its location.

    Attributes
    ----------
    at
        The value's JSON Pointer.
    item
        What its array asks of it, when it is an item.
    verbatim
        The schema pointer requiring a copy or quote here, if any.
    containers
        Outer nodes that can specify how an item or property is given while
        trying one branch. Other constraints stay outside the trial.
    selected
        Branches selected before sharing their child forms across choices.
    partial
        Whether a resolved record can still receive fields from another
        window. Each key and its descendants must already be complete.
    provisional
        Whether another choice can still supply a child form for this trial.
    """

    at: str
    item: "ArrayItems"
    verbatim: str | None = None
    partial: bool = False
    provisional: bool = False

    # Schema mappings support equality but cannot be hashed. Include them
    # in comparisons when the same branch is reached by different paths.
    containers: tuple[tuple[str, _Node], ...] = field(default=(), hash=False)
    selected: tuple["_Nodes", ...] = field(default=(), hash=False)

    def child(
        self,
        *,
        at: str,
        item: "ArrayItems",
        name: str | None,
        value: JsonValue,
        walk: "_Walk",
    ) -> "_Location":
        """Keep only the outer declarations for this property or array item."""

        nodes: list[tuple[str, _Node]] = []
        for pointer, node in self.containers:
            if name is None:
                path = f"{pointer}/items"
                found = node.get("items")
            else:
                path = f"{pointer}/properties/{escape(name)}"
                fields = node.get("properties")
                found = fields.get(name) if isinstance(fields, Mapping) else None
            if isinstance(found, Mapping):
                nodes.append((path, found))

        child = _Location(
            at=at,
            item=item,
            partial=self.partial and name not in self.item.keys,
            provisional=self.provisional,
        )
        if not nodes:
            return child

        # A property or item can have choices of its own. Inherit the form
        # of its selected choices without adding their problems to this trial.
        trees, _ = _select_nodes(
            location=child, nodes=nodes, value=value, walk=walk.trial()
        )
        return child.with_nodes(node for tree in trees for node in tree.every())

    def choice(self, pointer: str) -> "_Location":
        """Share child forms across constraints that apply together.

        A selected branch can narrow other matches of its own choice.
        It cannot make a rejected alternative of that choice start
        accepting copies as plain strings.
        """

        if not self.selected:
            return self
        matched = next(
            (tree for tree in self.selected if tree.links[0][0] == pointer), None
        )
        parent = pointer.rsplit("/", 1)[0]
        here = replace(self, selected=matched.choices if matched else ())
        return here.with_nodes(
            node
            for tree in self.selected
            if tree is not matched
            and (matched is not None or tree.links[0][0].rsplit("/", 1)[0] != parent)
            for node in tree.every()
        )

    def for_answer(
        self,
        *,
        chains: Sequence[Sequence[tuple[str, _Node]]],
        value: JsonValue,
        walk: "_Walk",
    ) -> "_Location":
        """Include possible copy forms only while choosing branches.

        Two choices can each supply a different child's form. Try those
        fields as copies or quotes before either choice is known. A cited
        record is unambiguous even if it has a field named copy or quote.
        """

        location = self.with_nodes(chain.from_iterable(chains))
        if (
            self.provisional
            and location.verbatim is None
            and isinstance(value, dict)
            and walk.cite not in value
            and ("copy" in value or "quote" in value)
        ):
            for links in chains:
                path = links[0][0]
                if path in walk.shared:
                    return replace(location, verbatim=path)
        return location

    def with_nodes(self, nodes: Iterable[tuple[str, _Node]]) -> "_Location":
        """Inherit the form at this value and declarations for its children."""

        if self.verbatim is not None:
            return self
        containers = dict(self.containers)
        for pointer, node in nodes:
            if verbatim_node(node):
                return replace(self, verbatim=pointer)
            if "properties" in node or "items" in node:
                containers[pointer] = node
        if len(containers) == len(self.containers):
            return self
        return replace(self, containers=tuple(containers.items()))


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
        Pointers where the answer fails the required copy or quote form.
    cited
        Each value that names places, by its JSON Pointer, in the order reached.
    allowed
        Schema paths selected in the submitted answer, when rechecking keys.
    choices
        Schema paths applied at each answer location with alternatives.
    copy_paths
        Schema paths that offer a copy or quote at the same value through
        references or choices.
    key_fields
        Each record's key fields when all are present and valid.
    completions
        Branches selected while filling records, by value pointer and ordered
        schema pointers. Only walks of the same unfilled value share them.
        Other walks use ``None``.
    missing
        For each property a record needs and does not have, by the record's JSON
        Pointer and the property's name, the property's schema nodes with their JSON
        Pointers, in the order found.
    local
        Pointers to partial records that no other window can complete.
        These stay fixed while checking the shape of alternative branches.
    partial
        Records that may need missing fields checked once all siblings
        have given their places.
    problems
        For each value that does not fit, by its JSON Pointer and what is wrong, the
        JSON Pointer of the schema node that found it and whether the failure for it
        is strict, in the order found.
    shared
        Child schema paths that another declaration can require as a copy.
    trials
        Problems found at a location in its answer form. A single schema
        pointer identifies one alternative. A tuple identifies a combination
        of alternatives with the inherited constraints on their children.
        All trials in this walk share these results.
    """

    cite: str | None
    schema: _Node
    support: str | None = None
    copy_paths: frozenset[str] = frozenset()
    shared: frozenset[str] = frozenset()
    records: dict[str, Mapping[str, JsonValue]] = field(default_factory=dict)
    active: set[tuple[str, str]] = field(default_factory=set)
    arrays: "dict[str, ArrayItems]" = field(default_factory=dict)
    bad_forms: set[str] = field(default_factory=set)
    cited: "dict[str, Cited]" = field(default_factory=dict)
    allowed: Mapping[str, frozenset[str]] | None = None
    choices: dict[str, frozenset[str]] = field(default_factory=dict)
    key_fields: dict[str, tuple[str, ...]] = field(default_factory=dict)
    completions: dict[tuple[str, tuple[str, ...]], list[_Nodes]] | None = None
    missing: dict[tuple[str, str], list[tuple[str, _Node]]] = field(
        default_factory=dict
    )
    local: frozenset[str] = frozenset()
    partial: set[str] = field(default_factory=set)
    problems: dict[tuple[str, str], tuple[str, str, bool]] = field(default_factory=dict)
    trials: dict[
        tuple[_Location, str | tuple[str, ...]], tuple[tuple[str, str], ...]
    ] = field(default_factory=dict)

    def fail(
        self,
        pointer: str,
        text: str,
        *,
        condition: str,
        schema: str,
        strict: bool = True,
    ) -> None:
        """Record a value that does not fit, once for each location and problem.

        Parameters
        ----------
        pointer
            The value's JSON Pointer.
        text
            What is wrong, without the value's location.
        condition
            Which constraint failed at this location.
        schema
            The JSON Pointer of the schema node that found it.
        strict
            Whether a ``shape`` failure for it is strict, as `CheckFailure.strict`
            defines it.
        """

        self.problems.setdefault((pointer, text), (condition, schema, strict))

    def result(
        self, *, identifying: Mapping[str, tuple[str, ...]] | None = None
    ) -> "AnswerWalk":
        """Give what the walk found.

        Parameters
        ----------
        identifying
            Each array item's identifying places in this window, when known.

        Returns
        -------
        AnswerWalk
            The array rules, choices, malformed copies and quotes, cited
            values and problems found.
        """

        return AnswerWalk(
            arrays=dict(self.arrays),
            bad_forms=frozenset(self.bad_forms),
            choices=self.choices,
            cited=dict(self.cited),
            identifying=identifying or {},
            key_fields=dict(self.key_fields),
            problems=[
                Problem(
                    condition=condition,
                    pointer=pointer,
                    schema_path=schema,
                    strict=strict,
                    text=text,
                )
                for (pointer, text), (
                    condition,
                    schema,
                    strict,
                ) in self.problems.items()
            ],
            records=self.records,
            schema=self.schema,
        )

    def trial(self) -> "_Walk":
        """Start a walk that finds nothing yet, to try one choice of an ``anyOf``.

        Returns
        -------
        _Walk
            A walk with the same citation property and schema, which
            shares the choices being applied and the walks of single choices.
        """

        return _Walk(
            active=self.active,
            allowed=self.allowed,
            cite=self.cite,
            copy_paths=self.copy_paths,
            local=self.local,
            schema=self.schema,
            shared=self.shared,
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
        Pointers where the answer fails the required copy or quote form.
    cited
        Each record, copy and quote, by its JSON Pointer in the value, in the order
        reached.
    identifying
        Each array item's sibling-unique places by JSON Pointer, when the
        walk has the window's visible places.
    choices
        Schema paths applied at each answer location with alternatives.
    key_fields
        Each record's key fields when all are present and valid.
    problems
        Each value that does not fit, in the order found.
    schema
        The whole domain schema for resolving references.
    """

    arrays: "dict[str, ArrayItems]"
    records: Mapping[str, Mapping[str, JsonValue]]
    bad_forms: frozenset[str]
    cited: "dict[str, Cited]"
    identifying: Mapping[str, tuple[str, ...]]
    choices: Mapping[str, frozenset[str]]
    key_fields: dict[str, tuple[str, ...]]
    problems: "list[Problem]"
    schema: _Node

    def resolved_keys(self, value: JsonValue) -> set[str]:
        """Find the records with valid keys before windows are combined.

        Parameters
        ----------
        value
            The whole submitted answer after resolving copies and quotes.

        Returns
        -------
        set[str]
            Pointers where the same key fields passed both checks.
        """

        # A choice on the array or an ancestor may constrain a copied key.
        # Recheck the answer together so one choice applies to all its items.
        resolved = _Walk(allowed=self.choices, cite=None, schema=self.schema)
        _walk(
            location=_Location(at="", item=ArrayItems(), partial=True),
            nodes=[("", self.schema)],
            value=value,
            walk=resolved,
        )
        return {
            at
            for at, keys in self.key_fields.items()
            if resolved.key_fields.get(at) == keys
        }

    def verbatim_places(self) -> dict[str, set[str]]:
        """Group the printed places that copies and quotes use by record.

        Returns
        -------
        dict[str, set[str]]
            The places by the pointer of the record that holds the copy or quote.
        """

        found: dict[str, set[str]] = {}
        for cited in self.cited.values():
            if cited.kind == "object":
                continue
            owner = cited.pointer.rpartition("/")[0]
            while owner and owner not in self.records:
                owner = owner.rpartition("/")[0]
            if cited.sequence is not None:
                found.setdefault(owner, set()).update(cited.places)
            elif cited.passage is not None and cited.passage.offsets is not None:
                # A quote from a row can use only one of its cells.
                used = found.setdefault(owner, set())
                used.update(cited.passage.offsets)
                used.update(part.place for part in cited.passage.partials)
        return found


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

    @classmethod
    def common(cls, rules: Iterable[tuple[str, ...]]) -> "ArrayItems":
        """Choose a key only when all ordered field lists agree.

        Parameters
        ----------
        rules
            Validated keys from applicable nodes or from contributing
            arrays with direct records. An empty tuple requires places.

        Returns
        -------
        ArrayItems
            The shared nonempty key, or place matching if none exists.
        """

        choices = iter(rules)
        first = next(choices, ())
        if first and all(fields == first for fields in choices):
            return cls(keys=first)
        return cls(by_places=True)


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
    passage
        The printed positions checked for an ordinary copy or quote.
    pointer
        Its JSON Pointer.
    quote
        A quote's text, else ``None``.
    reading
        Table ID and local ordinal for a crossing quote, otherwise None.
    schema_path
        For a record, the JSON Pointer of its schema node, after following ``$ref``.
        ``None`` for a copy, a quote, or a record that no object node describes.
    sequence
        The complete checked reading for a crossing quote.
    """

    by_places: bool
    kind: Literal["copy", "object", "quote"]
    places: tuple[str, ...]
    pointer: str
    quote: str | None
    reading: tuple[str, int] | None
    schema_path: str | None
    passage: Passage | None = None
    sequence: UnitReading | None = None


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
    condition
        Which constraint failed at this location.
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

    condition: str
    pointer: str
    schema_path: str
    strict: bool
    text: str


@dataclass(frozen=True)
class ResolvedAnswer:
    """One answer to a window, with the printed text each part of it came from.

    The checks, the ``window_uncited`` issue and the merge all read this. If each found
    the sources again, one could accept a quote that another credits elsewhere.

    Attributes
    ----------
    cite
        The citation property's name.
    given
        The answer's own attributions, checked.
    places
        The places the window shows, by reference.
    support
        The attribution property's name.
    value
        The answer's ``value``.
    walk
        What walking the value with the domain schema found.
    window
        The window.
    """

    cite: str
    given: Contributions
    places: Mapping[str, Place]
    support: str
    value: JsonValue
    walk: AnswerWalk
    window: Window

    def cites_window(self) -> bool:
        """Tell whether it names one of the window's own units or a part of one.

        Returns
        -------
        bool
            Whether a citation, copy, quote or valid attribution names such a place. A
            place the window shows only as context does not count.
        """

        units = set(self.window.units)
        named = chain(
            (key for found in self.walk.cited.values() for key in found.places),
            (part.place for parts in self.given.values.values() for part in parts),
        )
        return any(
            key in self.places and not units.isdisjoint((key, *self.places[key].within))
            for key in named
        )


def _admits(
    walk: _Walk, value: JsonValue, *, location: _Location, node: _Node, pointer: str
) -> bool:
    """Tell whether an ``anyOf`` choice's types admit a value's JSON type.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    location
        The value and any inherited copy or quote form.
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

    links = _chain(node=node, pointer=pointer, schema=walk.schema)
    if walk.cite is not None:
        location = location.with_nodes(links)

    # A bare string can still select the nearest string branch for a
    # diagnostic. Only a copy or quote satisfies the answer form there.
    copies = location.verbatim is not None and isinstance(value, dict)
    return all(
        _types_problem(value, copies=copies, names=_types(linked)) is None
        for _, linked in links
    )


def _alternatives(node: _Node, *, pointer: str) -> list[tuple[str, _Node]]:
    """List the ``anyOf`` alternatives and their schema pointers in order."""

    choices = node.get("anyOf")
    if not isinstance(choices, list):
        return []
    return [
        (f"{pointer}/anyOf/{index}", choice)
        for index, choice in enumerate(choices)
        if isinstance(choice, Mapping)
    ]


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

    return ArrayItems.common(
        key_fields(node=node, schema=schema) for _, node in nodes if _array_node(node)
    )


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


def _branches(
    nodes: Sequence[tuple[str, _Node]],
    *,
    kind: str,
    schema: _Node,
) -> Iterator[list[tuple[str, _Node]]]:
    """Combine the enclosing constraints with one alternative from each choice.

    Parameters
    ----------
    nodes
        The nodes at the value, with their schema pointers.
    kind
        The JSON type of the candidate.
    schema
        The whole schema.

    Yields
    ------
    list[tuple[str, _Node]]
        One set of constraints in declaration order.
    """

    # Follow one path at a time. Reaching the same node on a sibling path
    # reuses its choice. Reaching it on the current path is a cycle.
    todo = [(pointer, node, frozenset[str]()) for pointer, node in nodes]
    linked: dict[str, _Node] = {}
    pending = [(todo, linked)]
    while pending:
        todo, linked = pending.pop()
        if not todo:
            yield list(linked.items())
            continue

        (pointer, node, path), *rest = todo
        if pointer in path:
            continue
        if pointer in linked:
            pending.append((rest, linked))
            continue
        names = _types(node)
        if names and kind not in names:
            continue

        linked = {**linked, pointer: node}
        path = path | {pointer}
        ref = node.get("$ref")
        if (
            isinstance(ref, str)
            and (target := ref_target(ref=ref, schema=schema)) is not None
        ):
            rest.insert(0, (ref_pointer(ref), target, path))

        options = _alternatives(node=node, pointer=pointer)
        if options:
            for key, child in reversed(options):
                pending.append(([*rest, (key, child, path)], linked))
        else:
            pending.append((rest, linked))


def _can_fill_choice(
    walk: _Walk,
    value: _Container,
    *,
    location: _Location,
    nodes: Sequence[tuple[str, _Node]],
    trees: Sequence[_Nodes],
) -> bool:
    """Check for one combination that satisfies the local records together.

    An enclosing choice can require properties on every item of an array.
    Check all items against the same alternative. Only choices that matched
    the answer can supply those constraints.
    """

    selected = {path for path, _ in nodes}
    roots = [tree.links[0] for tree in trees]
    kind = "array" if isinstance(value, list) else "object"
    for owners in _branches(kind=kind, nodes=roots, schema=walk.schema):
        paths = tuple(path for path, _ in owners)
        if not set(paths) < selected:
            continue
        key = location, paths
        if key not in walk.trials:
            trial = walk.trial()
            _walk_container(
                location=location, nodes=owners, trees=(), value=value, walk=trial
            )
            walk.trials[key] = tuple(trial.problems)
        if not walk.trials[key]:
            return True
    return False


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

    problem = _types_problem(value, copies=copies, names=_types(node))
    if problem is not None:
        if copies:
            walk.bad_forms.add(at)
        walk.fail(condition="type", pointer=at, schema=pointer, text=problem)
    enum = node.get("enum")
    if copies or not isinstance(enum, list):
        return
    if not any(same_json(other=other, value=value) for other in enum):
        values = ", ".join(json_line(other) for other in enum)
        walk.fail(
            condition="enum",
            pointer=at,
            schema=pointer,
            text=f"{json_line(value)} is not one of {values}",
        )


def _choose(
    walk: _Walk,
    value: JsonValue,
    *,
    location: _Location,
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
    location
        The value's pointer, array constraints and inherited answer form.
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

    options = _alternatives(node=node, pointer=pointer)
    if walk.allowed is not None and location.at in walk.allowed:
        allowed = walk.allowed[location.at]
        options = [(link, choice) for link, choice in options if link in allowed]
    forms = {link: location.choice(link) for link, _ in options}
    tried = [
        (
            link,
            choice,
            _trial(
                location=forms[link], node=choice, pointer=link, value=value, walk=walk
            ),
        )
        for link, choice in options
    ]
    fitting = [(link, choice) for link, choice, problems in tried if not problems]
    if fitting or not tried:
        return fitting
    admitted = [
        (len(problems), order, link, choice)
        for order, (link, choice, problems) in enumerate(tried)
        if _admits(
            location=forms[link], node=choice, pointer=link, value=value, walk=walk
        )
    ]
    if admitted:
        _, _, link, choice = min(admitted, key=lambda found: found[:2])
        return [(link, choice)]
    # An outer type can reject the value before a nested choice is reached.
    # Use the answer form's copy paths only when no choice admits its type.
    if any(link in walk.copy_paths for link, _ in options):
        walk.bad_forms.add(location.at)
    notes = [
        f"Choice {order + 1}, at {_where(problems[0][0])}: {problems[0][1]}."
        for order, (_, _, problems) in enumerate(tried)
    ]
    walk.fail(
        condition="any_of",
        pointer=location.at,
        schema=pointer,
        text=" ".join(['the value fits none of the "anyOf" choices.', *notes]),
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
                    condition=f"extra:{name}",
                    pointer=at,
                    schema=pointer,
                    text=f"{json_line(name)} is not a property of this object",
                )


def _closed_to(name: str, *, nodes: Sequence[tuple[str, _Node]]) -> bool:
    """Return whether a closed object node forbids adding this property."""

    return any(
        node.get("additionalProperties") is False
        and not (
            isinstance(properties := node.get("properties"), Mapping)
            and name in properties
        )
        for _, node in nodes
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
            condition="verbatim_form",
            pointer=at,
            schema=pointer,
            text=f"expected {_FORMS} with nothing else and at least one place in "
            f'"from", got {json_line(value)}',
        )


def _empty_value(
    nodes: Sequence[tuple[str, _Node]],
    *,
    at: str,
    schema: _Node,
    seen: frozenset[frozenset[str]],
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
        Sets of schema pointers that required objects on this path.

    Returns
    -------
    tuple[JsonValue] | None
        The first valid value in the order ``null``, ``[]``, then objects in
        branch order. A tuple distinguishes a valid ``null`` from no fill.
    """

    empty: list[tuple[str, JsonValue]] = [("null", None), ("array", [])]
    for kind, candidate in empty:
        for constraints in _branches(kind=kind, nodes=nodes, schema=schema):
            if _validated(at=at, nodes=constraints, schema=schema, value=candidate):
                return (candidate,)

    # A parent and child can use the same definition with different
    # requirements. Compare their constraints before selecting a branch.
    # A reference alone adds no requirements of its own.
    declarations = frozenset(
        path
        for pointer, node in nodes
        for path, linked in _chain(node=node, pointer=pointer, schema=schema)
        if linked.keys() & {"properties", "required", "anyOf", "additionalProperties"}
    )
    if declarations in seen:
        return None
    branches = _branches(kind="object", nodes=nodes, schema=schema)
    for constraints, built in _required_objects(
        at=at, branches=branches, schema=schema, seen=seen | {declarations}, value={}
    ):
        if _validated(at=at, nodes=constraints, schema=schema, value=built):
            return (built,)
    return None


def _failure(  # noqa: PLR0913 - each fact a failure records
    check: ProjectionCheckName,
    problem: str,
    *,
    condition: str | None = None,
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
    condition
        The cause when the same check can fail in several ways at this location.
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
    return with_condition(
        CheckFailure(
            details=details,
            left_because=None,
            message=f"{check}: at {_where(pointer)}, {problem}",
            page_index=None,
            strict=strict,
        ),
        condition,
    )


def _fill_trial(
    value: _Container,
    *,
    chains: Sequence[Sequence[tuple[str, _Node]]],
    location: _Location,
    nodes: Sequence[tuple[str, _Node]],
    walk: _Walk,
) -> _Container | None:
    """Complete a record or array without changing any supplied value.

    Fill inherited requirements first to avoid adding fields from a choice
    the value no longer needs. Otherwise try each alternative in order,
    including fills inside supplied children.
    """

    schema = walk.schema
    if _validated(at=location.at, nodes=nodes, schema=schema, value=value):
        return value

    inherited = list(chain.from_iterable(chains))
    kind = "array" if isinstance(value, list) else "object"
    alternatives = _branches(kind=kind, nodes=inherited, schema=schema)
    for constraints in chain([inherited], alternatives):
        candidate = deepcopy(value)
        trial = _Walk(cite=None, completions=walk.completions, schema=schema)
        _walk_container(
            location=location, nodes=constraints, trees=(), value=candidate, walk=trial
        )
        for holder, name, empty in _fills(trial):
            record = trial.records[holder]
            if isinstance(record, dict):
                record[name] = empty
        if _validated(
            at=location.at, nodes=constraints, schema=schema, value=candidate
        ):
            return candidate
    return None


def _fills(walk: _Walk) -> Iterator[tuple[str, str, JsonValue]]:
    """Yield each fillable property's record pointer, name and empty value."""

    for (holder, name), nodes in walk.missing.items():
        found = _empty_value(
            at=f"{holder}/{escape(name)}",
            nodes=nodes,
            schema=walk.schema,
            seen=frozenset(),
        )
        if found is not None:
            yield holder, name, found[0]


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


def _identify(
    walk: _Walk, *, places: Mapping[str, Place], styles: bool
) -> dict[str, tuple[str, ...]]:
    """Resolve the chosen forms and collect each item's own places once.

    A string belongs to each enclosing array item up to and including
    its first record. A record's citations belong only to that record.
    JSON Pointer escapes slashes in names, so removing one segment always
    reaches the parent, including for numeric property names.
    """

    direct: dict[str, dict[str, None]] = {}
    for cited in walk.cited.values():
        at = cited.pointer
        if cited.kind != "object":
            resolved = _resolve(cited=cited, places=places, styles=styles)
            walk.cited[at] = resolved
            if resolved.sequence is None and (
                resolved.passage is None or resolved.passage.offsets is None
            ):
                continue

        while at:
            parent = at.rpartition("/")[0]
            if parent in walk.arrays:
                direct.setdefault(at, {}).update(dict.fromkeys(cited.places))
            if at in walk.records:
                break
            at = parent

    return identifying_places(direct=direct, places=places)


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


def _local_records(
    walk: _Walk,
    *,
    identifying: Mapping[str, tuple[str, ...]],
    places: Mapping[str, Place],
    window: Window,
) -> frozenset[str]:
    """Find partial records that cite a unit or heading and cannot join elsewhere.

    A citation to context furniture alone does not cite a window unit
    or a heading. The final validation still checks that record.
    """

    units = set(window.units)
    shared = {*window.shared_headings, *window.context}
    return frozenset(
        at
        for at in walk.partial
        if any(
            (place := places.get(key)) is not None
            and (place.unit_id in units or not place.furniture)
            for key in walk.cited[at].places
        )
        and not any(places[key].unit_id in shared for key in identifying.get(at, ()))
    )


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
                check="places",
                condition=(
                    "unknown_place" if reference not in places else "outside_window"
                ),
                places=[reference],
                pointer=cited.pointer,
                problem=problem,
                window=window.id,
            )
        )
    return failures


def _reading_ranges(
    reading: UnitReading, *, places: Mapping[str, Place], table: str
) -> bool:
    """Check the recorded slices without searching for another equal occurrence."""

    sources = set()
    used: set[tuple[str, int]] = set()
    for piece in reading.pieces:
        place = piece.place(table)
        cell = places.get(place)
        if cell is None or len(cell.texts) != 1 or piece.source not in cell.sources:
            return False
        text = cell.texts[0].text
        if (
            not 0 <= piece.start < piece.end <= len(text)
            or text[piece.start : piece.end] != piece.text
            or not piece.text.strip()
            or piece.separator not in ("", " ", "\n")
            or piece.source.page_index not in reading.pages
        ):
            return False
        source = piece.source
        sources.add((source.page_index, source.item, source.row, source.cell))
        # A return to a cell can take a new range, never an earlier character.
        for index in range(piece.start, piece.end):
            if (place, index) in used:
                return False
            used.add((place, index))
    return len(sources) > 1


def _reading_ref(value: JsonValue) -> tuple[str, int] | None:
    """Accept only an explicit table and nonnegative integer ordinal."""

    if not isinstance(value, dict) or set(value) != {"table", "ordinal"}:
        return None
    table, ordinal = value["table"], value["ordinal"]
    # `isinstance` would accept `true` as reading 1.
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


def _required_objects(
    branches: Iterable[list[tuple[str, _Node]]],
    *,
    at: str,
    schema: _Node,
    seen: frozenset[frozenset[str]],
    value: Mapping[str, JsonValue],
) -> Iterator[tuple[list[tuple[str, _Node]], dict[str, JsonValue]]]:
    """Supply the missing properties of each branch that can be filled.

    Parameters
    ----------
    branches
        The applicable object nodes for each combination of choices.
    at
        The object's JSON Pointer in the value of ``domain.json``.
    schema
        The domain schema in use.
    seen
        Sets of schema pointers that required objects on this path.
    value
        Properties already supplied, kept unchanged.

    Yields
    ------
    tuple
        Each branch and its completed object in declaration order.
    """

    # Only branches of this object share the same ancestors for cycle checks.
    # An inherited property can have extra constraints in just one branch.
    results: dict[tuple[str, tuple[str, ...]], tuple[JsonValue] | None] = {}
    for owners in branches:
        built = dict(value)
        for _, name in _required_names(owners):
            if name in built:
                continue
            if _closed_to(name=name, nodes=owners):
                break

            children = [
                (f"{link}/properties/{escape(name)}", child)
                for link, node in owners
                if isinstance(properties := node.get("properties"), Mapping)
                and isinstance(child := properties.get(name), Mapping)
            ]
            key = name, tuple(path for path, _ in children)
            if key not in results:
                results[key] = _empty_value(
                    at=f"{at}/{escape(name)}", nodes=children, schema=schema, seen=seen
                )
            found = results[key]
            if found is None:
                break
            built[name] = found[0]
        else:
            yield owners, built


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

    In an answer, a record needs the key fields of its array. Defer the
    missing fields of a record told apart by places until all siblings
    have supplied their citations, copies and quotes.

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

    missing = [
        (path, name) for path, name in _required_names(nodes) if name not in value
    ]
    if walk.cite is None:
        for pointer, name in missing:
            walk.fail(
                condition=f"required:{name}",
                pointer=at,
                schema=pointer,
                text=f"the object has no {json_line(name)}",
            )
            if not _closed_to(name=name, nodes=nodes):
                walk.missing.setdefault((at, name), named.get(name, []))
        return

    # The window may lack the key's text, so a missing key is not strict.
    for name in item.keys:
        if name not in value:
            walk.fail(
                condition=f"key:{name}",
                pointer=at,
                schema=home,
                strict=False,
                text=f"the object has no {json_line(name)}",
            )
    if missing and item.by_places:
        walk.partial.add(at)
    # Locality was determined from all matching array rules before trying
    # individual alternatives, which can have different keys.
    if at not in walk.local:
        return
    for pointer, name in missing:
        empty = _empty_value(
            at=f"{at}/{escape(name)}",
            nodes=named.get(name, []),
            schema=walk.schema,
            seen=frozenset(),
        )
        if empty is None or _closed_to(name=name, nodes=nodes):
            walk.fail(
                condition=f"required:{name}",
                pointer=at,
                schema=pointer,
                strict=False,
                text=f"the object has no {json_line(name)}, which the answer form "
                "requires. No shared heading identifies this record, so no other "
                "window's answer completes it. Give its value as the window or its "
                "context prints it",
            )


def _resolve(cited: Cited, *, places: Mapping[str, Place], styles: bool) -> Cited:
    """Keep the checked text for the verbatim check, record identity and merge."""

    if cited.reading is not None:
        return replace(cited, sequence=checked_reading(cited=cited, places=places))
    passage = resolve_text(
        places=places, quote=cited.quote, references=cited.places, styles=styles
    )
    return replace(cited, passage=passage)


def _select_nodes(
    walk: _Walk,
    value: JsonValue,
    *,
    location: _Location,
    nodes: Sequence[tuple[str, _Node]],
) -> tuple[list[_Nodes], str | None]:
    """Choose branches with the answer form shared by this value's nodes."""

    chains = [
        _chain(node=node, pointer=pointer, schema=walk.schema)
        for pointer, node in nodes
    ]

    def trees(current: _Walk, *, here: _Location) -> list[_Nodes]:
        """Apply the choices along all reference chains at this location."""

        return [
            _tree(chain=links, location=here, value=value, walk=current)
            for links in chains
        ]

    choices = any("anyOf" in node for _, node in chain.from_iterable(chains))
    if walk.cite is None:
        if (
            walk.completions is None
            or not choices
            or not isinstance(value, (dict, list))
        ):
            return trees(current=walk, here=location), None

        # Parent trials visit the same unfilled children before applying any
        # defaults. Reuse their choices only under the same constraints.
        key = location.at, tuple(path for path, _ in nodes)
        if key not in walk.completions:
            completed = _fill_trial(
                chains=chains, location=location, nodes=nodes, value=value, walk=walk
            )
            if completed is not None:
                value = completed
            # Keep trials on the completed copy separate from the original.
            walk.completions[key] = trees(
                current=_Walk(cite=None, schema=walk.schema), here=location
            )
        return walk.completions[key], None

    location = location.for_answer(chains=chains, value=value, walk=walk)

    # A choice can introduce the form for a sibling constraint on the same
    # value. Check the selected branches again with only their actual forms.
    if location.verbatim is None and choices:
        trial = walk.trial()
        provisional = (
            replace(location, provisional=True)
            if walk.shared and not location.provisional
            else location
        )
        selected = trees(current=trial, here=provisional)
        inherited = location.with_nodes(
            node for tree in selected for node in tree.every()
        )
        if inherited is location and provisional is location:
            walk.bad_forms.update(trial.bad_forms)
            walk.problems.update(trial.problems)
            return selected, None
        if inherited.verbatim is None:
            branches = tuple(choice for tree in selected for choice in tree.choices)
            location = replace(location, selected=branches)
        else:
            location = inherited
    return trees(current=walk, here=location), location.verbatim


def _tree(
    walk: _Walk,
    value: JsonValue,
    *,
    chain: Sequence[tuple[str, _Node]],
    location: _Location,
) -> _Nodes:
    """Find the schema nodes a value takes from one node it sits at.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    chain
        The node and each node its ``$ref`` leads to, from `_chain`.
    location
        The value's pointer, array constraints and inherited answer form.

    Returns
    -------
    _Nodes
        The chain and the nodes of each choice chosen at each ``anyOf`` along it.
    """

    choices = []
    for link, linked in chain:
        for pointer, choice in _choose(
            location=location, node=linked, pointer=link, value=value, walk=walk
        ):
            if (location.at, pointer) in walk.active:
                continue
            walk.active.add((location.at, pointer))
            links = _chain(node=choice, pointer=pointer, schema=walk.schema)
            nested = (
                location.choice(pointer).with_nodes(links)
                if walk.cite is not None
                else location
            )
            choices.append(_tree(chain=links, location=nested, value=value, walk=walk))
            walk.active.discard((location.at, pointer))
    return _Nodes(choices=tuple(choices), links=tuple(chain))


def _trial(
    walk: _Walk,
    value: JsonValue,
    *,
    location: _Location,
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
    location
        The value's pointer, array constraints and inherited answer form.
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

    key = (location, pointer)
    found = walk.trials.get(key)
    if found is not None:
        return found
    if (location.at, pointer) in walk.active:
        return ()
    trial = walk.trial()
    walk.active.add((location.at, pointer))
    _walk(location=location, nodes=[(pointer, node)], value=value, walk=trial)
    walk.active.discard((location.at, pointer))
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


def _types_problem(
    value: JsonValue, *, copies: bool, names: Sequence[str]
) -> str | None:
    """Check a value's JSON type against a node's ``type``.

    Parameters
    ----------
    value
        The value.
    copies
        Whether a string takes the copy or quote form in this answer.
    names
        The types the node names.

    Returns
    -------
    str | None
        What is wrong, or ``None`` when the value is of one of the types.
    """

    if not names:
        return None
    if copies and isinstance(value, dict):
        if "string" in names:
            return None
        actual = "a copy or quote"
    else:
        if not (copies and isinstance(value, str)) and any(
            _fits(value, name=name) for name in names
        ):
            return None
        actual = _kind(value)
    expected = [
        _FORMS if copies and name == "string" else _TYPE_NAMES[name] for name in names
    ]
    return f"expected {_listed(expected)}, got {actual}"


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
    _walk(
        location=_Location(at=at, item=ArrayItems()),
        nodes=nodes,
        value=value,
        walk=walk,
    )
    return not walk.problems


def _verbatim_problem(cited: Cited, *, places: Mapping[str, Place]) -> Reason | None:
    """Check a copy or a quote against the text of its places.

    Parameters
    ----------
    cited
        The copy or quote.
    places
        Places visible to this window.

    Returns
    -------
    Reason | None
        What is wrong, or ``None`` when it fits or names a place that is not in the
        document.
    """

    if cited.reading is not None:
        return (
            None
            if cited.sequence is not None
            else Reason(
                condition="reading",
                message="the reading must name a visible table and ordinal, quote its "
                "complete text and cite its cells once each in first-use order",
            )
        )
    if cited.quote is not None and not whitespace_free_form(cited.quote):
        return Reason(
            condition="empty_quote",
            message=f"the quote {json_line(cited.quote)} holds no text once "
            "whitespace is left out",
        )

    source = cited.passage
    # The places check reports references outside this window.
    if source is None:
        return (
            None
            if any(key not in places for key in cited.places)
            else Reason(
                condition="outside_window",
                message="the cited text includes a source outside this window",
            )
        )
    if source.offsets is not None:
        return None
    if cited.kind == "quote":
        lines = [part.line for part in source.parts]
        return Reason(
            condition="quote_mismatch",
            message=f"the quote {json_line(cited.quote)} is not word for word in the "
            f"printed lines of its places, {json_line(lines)}. Quote the text "
            "as printed, or cite the places it comes from",
        )
    count = len(source.parts)
    holds = f"{count} texts" if count else "no printed text"
    return Reason(
        condition="copy_count",
        message=f"the copy names {json_line(cited.places[0])}, which holds {holds}. "
        "Copy a place with one text, such as one of its entries or cells, "
        "or quote the text",
    )


def _walk(
    walk: _Walk,
    value: JsonValue,
    *,
    location: _Location,
    nodes: Sequence[tuple[str, _Node]],
) -> None:
    """Walk a value with every schema node that applies to it.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    location
        The value's pointer, array constraints and inherited answer form.
    nodes
        The schema nodes it sits at, with their JSON Pointers. The list is empty for
        a value that no node describes.
    """

    at = location.at
    trees, verbatim = _select_nodes(
        location=location, nodes=nodes, value=value, walk=walk
    )
    # Each node once, in the order first reached.
    every = list(
        {pointer: node for tree in trees for pointer, node in tree.every()}.items()
    )
    if walk.cite is not None and any(tree.choices for tree in trees):
        walk.choices[at] = frozenset(path for path, _ in every)
    copies = verbatim is not None
    for pointer, node in every:
        _check_node(
            at=at, copies=copies, node=node, pointer=pointer, value=value, walk=walk
        )

    if isinstance(value, dict):
        if verbatim is not None:
            _copy_or_quote(at=at, pointer=verbatim, value=value, walk=walk)
            return
        # No branch admitted this wrapper. Reading it as a record would
        # let its fields displace a later resolved copy during the merge.
        if at in walk.bad_forms:
            return
    if isinstance(value, (dict, list)):
        _walk_container(
            location=location, nodes=every, trees=trees, value=value, walk=walk
        )


def _walk_array(
    walk: _Walk,
    value: list[JsonValue],
    *,
    location: _Location,
    nodes: Sequence[tuple[str, _Node]],
) -> None:
    """Walk each item of an array with its nodes' ``items``, and record what it asks.

    Parameters
    ----------
    walk
        The walk.
    value
        The array.
    location
        The array pointer and inherited answer form.
    nodes
        Its schema nodes, with their JSON Pointers.
    """

    at = location.at
    item = _array_items(nodes=nodes, schema=walk.schema)
    walk.arrays[at] = item
    items = [
        (f"{pointer}/items", found)
        for pointer, node in nodes
        if isinstance(found := node.get("items"), Mapping)
    ]
    for index, child in enumerate(value):
        _walk(
            location=location.child(
                at=f"{at}/{index}", item=item, name=None, value=child, walk=walk
            ),
            nodes=items,
            value=child,
            walk=walk,
        )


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
            condition="places_array",
            pointer=at,
            schema=pointer,
            text=f"expected an array of places, got {_kind(value)}",
        )
        return
    for index, reference in enumerate(value):
        if not isinstance(reference, str):
            walk.fail(
                condition="place_type",
                pointer=f"{at}/{index}",
                schema=pointer,
                text=f"expected a place, got {_kind(reference)}",
            )


def _walk_container(
    walk: _Walk,
    value: _Container,
    *,
    location: _Location,
    nodes: Sequence[tuple[str, _Node]],
    trees: Sequence[_Nodes],
) -> None:
    """Apply one set of constraints to all the children of a record or array."""

    before = len(walk.problems)
    if isinstance(value, dict):
        _walk_record(
            location=location, nodes=nodes, trees=trees, value=value, walk=walk
        )
    else:
        _walk_array(location=location, nodes=nodes, value=value, walk=walk)

    # Without trees, this call tests one combination for `_can_fill_choice`. Testing
    # again here would excuse every missing field.
    if not walk.local or not trees or len(walk.problems) == before:
        return
    if not any("anyOf" in node for _, node in nodes):
        return
    # Different matching branches can impose mutually exclusive requirements.
    # Keep all evidence and shape checks. Only missing fields can be excused.
    missing = [
        key
        for key in list(walk.problems)[before:]
        if walk.problems[key][0].startswith("required:")
    ]
    if missing and _can_fill_choice(
        location=location, nodes=nodes, trees=trees, value=value, walk=walk
    ):
        for key in missing:
            del walk.problems[key]


def _walk_record(
    walk: _Walk,
    value: dict[str, JsonValue],
    *,
    location: _Location,
    nodes: Sequence[tuple[str, _Node]],
    trees: Sequence[_Nodes],
) -> None:
    """Walk each property of a record, check the ones it needs and record it.

    Parameters
    ----------
    walk
        The walk.
    value
        The record.
    location
        The record pointer, array constraints and inherited answer form.
    nodes
        Its schema nodes, with their JSON Pointers.
    trees
        The choices selected for this record.
    """

    at = location.at
    item = location.item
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
    schema_path = next(
        (found for tree in trees if (found := tree.object_path()) is not None),
        None,
    )
    home = schema_path if schema_path is not None else (nodes[0][0] if nodes else "")
    # List a record before its children. A picture inside takes its cell from a record
    # already listed.
    walk.records[at] = value
    needed = set(item.keys)
    for name, child in value.items():
        if name == walk.support:
            continue
        child_at = f"{at}/{escape(name)}"
        if walk.cite is not None and name == walk.cite:
            _walk_citations(walk, child, at=child_at, pointer=home)
        else:
            before = len(walk.problems)
            _walk(
                location=location.child(
                    at=child_at, item=ArrayItems(), name=name, value=child, walk=walk
                ),
                nodes=named.get(name, []),
                value=child,
                walk=walk,
            )

            if (
                name in needed
                and len(walk.problems) == before
                and not _closed_to(name=name, nodes=nodes)
            ):
                needed.remove(name)

    if item.keys and not needed:
        walk.key_fields[at] = item.keys

    _closed_problems(walk, value, at=at, nodes=nodes)
    if not location.partial:
        _required_problems(
            at=at,
            home=home,
            item=item,
            named=named,
            nodes=nodes,
            value=value,
            walk=walk,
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
        or reading.pieces[0].separator
        or not _reading_ranges(reading, places=places, table=key)
    ):
        return None
    return reading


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
    walk = _Walk(cite=None, completions={}, schema=schema)
    _walk(
        location=_Location(at="", item=ArrayItems()),
        nodes=[("", schema)],
        value=value,
        walk=walk,
    )
    return [
        EmptyValue(holder=holder, name=name, value=empty)
        for holder, name, empty in _fills(walk)
    ]


def resolve_answer(
    value: JsonValue,
    *,
    places: Mapping[str, Place],
    schema: _Node,
    styles: bool,
    window: Window,
) -> ResolvedAnswer:
    """Find the sources of an answer's copies, quotes, citations and attributions.

    Parameters
    ----------
    value
        The answer's ``value``: the domain's root object, or ``None`` when nothing
        in the window fills the schema.
    places
        The places the window shows, by reference, from `local_places`.
    schema
        The domain schema in use.
    styles
        Whether quotes keep the styles of the characters they match.
    window
        The window the answer fills.

    Returns
    -------
    ResolvedAnswer
        The answer with its sources.
    """

    cite, support = citation_property(schema), support_property(schema)
    walk = walk_answer(
        value, places=places, schema=schema, styles=styles, window=window
    )
    return ResolvedAnswer(
        cite=cite,
        given=contributions(
            walk.records,
            bad_forms=walk.bad_forms,
            cite=cite,
            name=support,
            places=places,
        ),
        places=places,
        support=support,
        value=value,
        walk=walk,
        window=window,
    )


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
    answer: ResolvedAnswer, *, places: Mapping[str, Place]
) -> dict[ProjectionCheckName, list[CheckFailure]]:
    """Run every check on a window's answer, in order.

    Parameters
    ----------
    answer
        The answer and its sources, from `resolve_answer`. An answer that fills
        nothing passes every check.
    places
        Every place of ``document.json``, by reference, from `document_places`.

    Returns
    -------
    dict[ProjectionCheckName, list[CheckFailure]]
        Each check's failures, in the order the checks run, with an empty list for a
        check that passed.
    """

    allowed, walk, window = answer.places, answer.walk, answer.window
    attributes = answer.given
    cited = list(walk.cited.values())
    verbatim = [
        (found, _verbatim_problem(found, places=allowed))
        for found in cited
        if found.kind != "object"
    ]
    return {
        "shape": [
            _failure(
                check="shape",
                condition=fingerprint([problem.schema_path, problem.condition]),
                pointer=problem.pointer,
                problem=problem.text,
                strict=problem.strict,
                window=window.id,
            )
            for problem in walk.problems
        ]
        + [
            _failure(
                check=check,
                condition=problem.condition,
                pointer=path,
                problem=problem.message,
                window=window.id,
            )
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
            _failure(
                check=check,
                condition=problem.condition,
                pointer=path,
                problem=problem.message,
                window=window.id,
            )
            for check, path, problem in attributes.failures
            if check == "places"
        ],
        "citations": [
            _failure(
                "citations",
                "the object cites no place. List the places its values come from in "
                f"{json_line(answer.cite)}",
                pointer=found.pointer,
                window=window.id,
            )
            for found in cited
            if found.kind == "object" and found.pointer and not found.places
        ],
        "verbatim": [
            _failure(
                check="verbatim",
                condition=problem.condition,
                places=found.places,
                pointer=found.pointer,
                problem=problem.message,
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
    _walk(
        location=_Location(at="", item=ArrayItems()),
        nodes=[("", schema)],
        value=value,
        walk=walk,
    )
    return walk.result()


def walk_answer(
    value: JsonValue,
    *,
    places: Mapping[str, Place],
    schema: _Node,
    styles: bool,
    window: Window,
) -> AnswerWalk:
    """Walk a window's answer with the domain schema in use, as the checks see it.

    Parameters
    ----------
    value
        The answer's ``value`` in the answer form; ``None`` when nothing in the
        window fills the schema, which finds nothing.
    places
        Only places visible to this window.
    schema
        The domain schema in use.
    styles
        Whether to project styles onto matched quotes during the merge.
    window
        The window for the shape check. Its shared headings and context
        can allow a partial record to join another answer.

    Returns
    -------
    AnswerWalk
        What each array asks of its items, each object, copy and quote, and each
        value that does not fit the answer form.
    """

    copies, shared_paths = copy_form_paths(schema)
    copy_paths = frozenset(copies)
    shared = frozenset(shared_paths)

    def evaluate(local: frozenset[str]) -> _Walk:
        """Check the answer with the same local records in every branch."""

        walk = _Walk(
            cite=citation_property(schema),
            copy_paths=copy_paths,
            local=local,
            schema=schema,
            shared=shared,
            support=support_property(schema),
        )
        if value is not None:
            _walk(
                location=_Location(at="", item=ArrayItems()),
                nodes=[("", schema)],
                value=value,
                walk=walk,
            )
        return walk

    walk = evaluate(frozenset())
    identifying = _identify(places=places, styles=styles, walk=walk)
    if walk.partial:
        local = _local_records(
            identifying=identifying, places=places, walk=walk, window=window
        )
        if local:
            # A missing field can change which choice is closest at this
            # record or an ancestor. Score the choices with that requirement.
            # Keep the resolved sources and sibling counts used by the merge.
            walk.problems = evaluate(local).problems
    return walk.result(identifying=identifying)
