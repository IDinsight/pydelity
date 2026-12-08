"""Projection's checks on a window's answer, and the form quotes are compared in.

Code walks an answer with the domain schema in use, following ``$ref``. At an
``anyOf`` it takes the first choice the value fits. An answer holds the domain's root
object. Its target is each value that sits at the schema node the window's path
names, and a value is at or below the target when it, or a value that holds it, is
such a value.

Every answer and every verifier correction gets four checks, in this order:

- ``shape``: every value fits the answer form (types, ``enum``, ``properties`` with
  ``additionalProperties: false``, ``items``, ``anyOf``, ``$ref``, and the copy and
  quote forms). ``required`` holds at or below the target. Above it, only the key
  fields of each item of an array keyed by fields are required.
- ``places``: every place the answer names, in a citation, a copy or a quote's
  ``from``, is in ``document.json`` and in the window or its context.
- ``citations``: every object at or below the target, and every item of an array
  keyed by position, cites at least one place.
- ``verbatim``: a copy names a place with exactly one printed text. A quote is not
  empty in the comparison form, and in that form it is part of the text of the places
  it comes from, joined by line breaks in reading order.

Each check returns every failure it finds, so one retry message can name them all. A
failure's message starts with its check's name. Its ``details`` give the ``window``'s
ID, the JSON Pointer of the value in the answer as ``pointer``, and the ``places`` it
is about when there are any.

The merge reads each answer with the same walk (`walk_answer`). `validate_value`
checks the merged value of ``domain.json`` against the schema itself: every
``required`` holds, no citation property is accepted, and each verbatim string is a
string, its ``enum`` checked.
"""

# Standard Library
import re
import unicodedata

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Literal

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.schemas import DocumentFile, ProjectionCheckResult
from pydelity.projecting.places import Place, Window
from pydelity.projecting.prompts import citation_property
from pydelity.proposing.validators import (
    POSITION_KEY,
    escape,
    node_types,
    ref_pointer,
    ref_target,
)
from pydelity.review import CheckFailure, ProjectionCheckName
from pydelity.verifying.prompts import json_line

# A schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

# The two forms of a string copied word for word, for messages.
_FORMS = '{"copy": "<place>"} or {"quote": "<text>", "from": ["<place>", ...]}'

# The Unicode categories of a one-character list marker: dashes, other punctuation,
# math symbols and other symbols, such as "-", "*", "•", "+" and "■".
_MARKER_CATEGORIES = frozenset({"Pd", "Po", "Sm", "So"})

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

# Each run of whitespace, which the comparison form leaves out.
_WHITESPACE = re.compile(r"\s+")


@dataclass
class _Walk:
    """What walking a value with the schema has found so far.

    Attributes
    ----------
    cite
        The citation property's name in an answer, or ``None`` for the value of
        ``domain.json``, which holds no citations and gives each verbatim string as
        its text.
    path
        The JSON Pointer of the schema node the window fills, ``""`` for the value of
        ``domain.json``.
    schema
        The domain schema in use.
    arrays
        What each array asks of its items, by the array's JSON Pointer.
    cited
        Each value that names places, by its JSON Pointer, in the order reached.
    problems
        For each value that does not fit, by its JSON Pointer and what is wrong, the
        JSON Pointer of the schema node that found it, in the order found.
    """

    cite: str | None
    path: str
    schema: _Node
    arrays: "dict[str, ArrayItems]" = field(default_factory=dict)
    cited: "dict[str, Cited]" = field(default_factory=dict)
    problems: dict[tuple[str, str], str] = field(default_factory=dict)

    def absorb(self, other: "_Walk") -> None:
        """Take what a walk of one ``anyOf`` choice found, once it fits.

        Parameters
        ----------
        other
            The walk of the choice.
        """

        self.arrays.update(other.arrays)
        for cited in other.cited.values():
            self.add(cited)

    def add(self, cited: "Cited") -> None:
        """Record a value that names places, once for each JSON Pointer.

        Parameters
        ----------
        cited
            The value. Reached again by another schema node, it is at or below the
            target, or an item of an array keyed by position, when either visit
            says so, and its schema node is the last one reached.
        """

        found = self.cited.get(cited.pointer)
        if found is not None:
            cited = replace(
                found,
                positional=found.positional or cited.positional,
                schema_path=cited.schema_path or found.schema_path,
                target=found.target or cited.target,
            )
        self.cited[cited.pointer] = cited

    def fail(self, pointer: str, text: str, *, schema: str) -> None:
        """Record a value that does not fit, once for each location and problem.

        Parameters
        ----------
        pointer
            The value's JSON Pointer.
        text
            What is wrong, without the value's location.
        schema
            The JSON Pointer of the schema node that found it.
        """

        self.problems.setdefault((pointer, text), schema)

    def result(self) -> "AnswerWalk":
        """Give what the walk found.

        Returns
        -------
        AnswerWalk
            The arrays, cited values and problems found.
        """

        return AnswerWalk(
            arrays=dict(self.arrays),
            cited=dict(self.cited),
            problems=[
                Problem(pointer=pointer, schema_path=schema, text=text)
                for (pointer, text), schema in self.problems.items()
            ],
        )

    def trial(self) -> "_Walk":
        """Start a walk that finds nothing yet, to try one choice of an ``anyOf``.

        Returns
        -------
        _Walk
            A walk with the same citation property, path and schema.
        """

        return _Walk(cite=self.cite, path=self.path, schema=self.schema)


@dataclass(frozen=True)
class AnswerWalk:
    """What walking a value with the domain schema found.

    Attributes
    ----------
    arrays
        What each array asks of its items, by the array's JSON Pointer in the value.
    cited
        Each object, copy and quote, by its JSON Pointer in the value, in the order
        reached.
    problems
        Each value that does not fit, in the order found.
    """

    arrays: "dict[str, ArrayItems]"
    cited: "dict[str, Cited]"
    problems: "list[Problem]"


@dataclass(frozen=True)
class ArrayItems:
    """What an array asks of each of its items.

    Attributes
    ----------
    keys
        The fields that tell the items apart, for an array keyed by fields; empty
        for any other array.
    objects
        Whether the schema's items are objects.
    positional
        Whether the array is keyed by position.
    """

    keys: tuple[str, ...] = ()
    objects: bool = False
    positional: bool = False


@dataclass(frozen=True)
class Cited:
    """A value that names places: an object, a copy or a quote.

    Attributes
    ----------
    kind
        What the value is.
    places
        The places it names: an object's citations, a copy's place or a quote's
        ``from``.
    pointer
        Its JSON Pointer.
    positional
        Whether it is an item of an array keyed by position.
    quote
        A quote's text, else ``None``.
    schema_path
        For an object, the JSON Pointer of the schema node it matches, after
        following ``$ref``; else ``None``.
    target
        Whether it is at or below the target.
    """

    kind: Literal["copy", "object", "quote"]
    places: tuple[str, ...]
    pointer: str
    positional: bool
    quote: str | None
    schema_path: str | None
    target: bool


@dataclass(frozen=True)
class Problem:
    """A value that does not fit the schema, or the answer form.

    Attributes
    ----------
    pointer
        The value's JSON Pointer.
    schema_path
        The JSON Pointer of the schema node that found the problem.
    text
        What is wrong, without the value's location.
    """

    pointer: str
    schema_path: str
    text: str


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


def _copy_or_quote(
    walk: _Walk, value: Mapping[str, JsonValue], *, at: str, pointer: str, target: bool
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
    target
        Whether it is at or below the target.
    """

    place = value.get("copy")
    quote = value.get("quote")
    sources = value.get("from")
    if set(value) == {"copy"} and isinstance(place, str):
        walk.add(
            Cited(
                kind="copy",
                places=(place,),
                pointer=at,
                positional=False,
                quote=None,
                schema_path=None,
                target=target,
            )
        )
    elif (
        set(value) == {"from", "quote"}
        and isinstance(quote, str)
        and isinstance(sources, list)
        and sources
        and all(isinstance(source, str) for source in sources)
    ):
        walk.add(
            Cited(
                kind="quote",
                places=tuple(source for source in sources if isinstance(source, str)),
                pointer=at,
                positional=False,
                quote=quote,
                schema_path=None,
                target=target,
            )
        )
    else:
        walk.fail(
            at,
            f"expected {_FORMS} with nothing else and at least one place in "
            f'"from", got {json_line(value)}',
            schema=pointer,
        )


def _drop_marker(line: str, *, markers: Sequence[str]) -> str:
    """Drop the list marker at the start of a line, when one is followed by whitespace.

    Parameters
    ----------
    line
        The line, its leading whitespace already dropped.
    markers
        The list markers ``document.json`` records, longest first.

    Returns
    -------
    str
        The line after the marker, or the line as it is when it starts with no
        marker followed by whitespace.

    Examples
    --------
    >>> _drop_marker("(a) Name", markers=["(a)"])
    ' Name'
    >>> _drop_marker("• Name", markers=[])
    ' Name'
    >>> _drop_marker("-5 degrees", markers=[])
    '-5 degrees'
    """

    for marker in markers:
        if line.startswith(marker) and line[len(marker) : len(marker) + 1].isspace():
            return line[len(marker) :]
    if line[1:2].isspace() and unicodedata.category(line[0]) in _MARKER_CATEGORIES:
        return line[1:]
    return line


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


def _failure(
    check: ProjectionCheckName,
    problem: str,
    *,
    places: Iterable[str] = (),
    pointer: str,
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
    window
        The window's ID.

    Returns
    -------
    CheckFailure
        The failure, whose message starts with the check's name and the value's
        location.
    """

    details: dict[str, object] = {"pointer": pointer, "window": window}
    listed = list(places)
    if listed:
        details["places"] = listed
    return CheckFailure(
        details=details,
        message=f"{check}: at {_where(pointer)}, {problem}",
        page_index=None,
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
    cited: Cited, *, places: Mapping[str, Place], window: Window
) -> list[CheckFailure]:
    """Check that each place a value names is in the document and in the window.

    Parameters
    ----------
    cited
        The value.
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

    units = {*window.units, *window.context}
    failures = []
    for reference in dict.fromkeys(cited.places):
        place = places.get(reference)
        if place is None:
            problem = f"{json_line(reference)} is no place in the document"
        elif (place.within[0] if place.within else place.id) not in units:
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
    """Check that a quote is part of the text of the places it comes from.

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
        in the document, which the ``places`` check reports.
    """

    quote = cited.quote or ""
    if not comparison_form(quote, markers=markers):
        return (
            f"the quote {json_line(quote)} holds no text once whitespace and list "
            "markers are left out"
        )
    if any(reference not in places for reference in cited.places):
        return None
    sources = sorted(
        {reference: places[reference] for reference in cited.places}.values(),
        key=lambda place: place.position,
    )
    text = "\n".join(place.text for place in sources)
    if comparison_form(quote, markers=markers) in comparison_form(
        text, markers=markers
    ):
        return None
    return (
        f"the quote {json_line(quote)} is not word for word in the text of its places, "
        f"{json_line(text)}. Quote the text as printed, or cite the places it comes "
        "from"
    )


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


def _walk(  # noqa: PLR0913 - each fact a value is walked with
    walk: _Walk,
    value: JsonValue,
    *,
    at: str,
    item: ArrayItems,
    node: _Node,
    pointer: str,
    target: bool,
) -> None:
    """Walk a value with a schema node and each node its ``$ref`` leads to.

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
    node
        The schema node it sits at.
    pointer
        The node's JSON Pointer in the schema.
    target
        Whether the value that holds it is at or below the target.
    """

    chain = _chain(pointer, node=node, schema=walk.schema)
    target = target or any(link == walk.path for link, _ in chain)
    for link, linked in chain:
        _walk_node(
            walk, value, at=at, item=item, node=linked, pointer=link, target=target
        )


def _walk_array(  # noqa: PLR0913 - each fact a value is walked with
    walk: _Walk,
    value: list[JsonValue],
    *,
    at: str,
    node: _Node,
    pointer: str,
    target: bool,
) -> None:
    """Walk each item of an array with the node's ``items``, and record what it asks.

    Parameters
    ----------
    walk
        The walk.
    value
        The array.
    at
        Its JSON Pointer in the answer.
    node
        Its schema node.
    pointer
        The node's JSON Pointer in the schema.
    target
        Whether the array is at or below the target.
    """

    items = node.get("items")
    if not isinstance(items, Mapping):
        return
    key = node.get("x-key")
    chain = _chain(f"{pointer}/items", node=items, schema=walk.schema)
    item = ArrayItems(
        keys=tuple(name for name in key if isinstance(name, str))
        if isinstance(key, list)
        else (),
        objects=any("object" in node_types(linked) for _, linked in chain),
        positional=key == POSITION_KEY,
    )
    walk.arrays[at] = item
    for index, child in enumerate(value):
        _walk(
            walk,
            child,
            at=f"{at}/{index}",
            item=item,
            node=items,
            pointer=f"{pointer}/items",
            target=target,
        )


def _walk_choices(  # noqa: PLR0913 - each fact a value is walked with
    walk: _Walk,
    value: JsonValue,
    *,
    at: str,
    choices: list[JsonValue],
    item: ArrayItems,
    pointer: str,
    target: bool,
) -> None:
    """Walk a value with the first choice of an ``anyOf`` it fits.

    Parameters
    ----------
    walk
        The walk.
    value
        The value.
    at
        Its JSON Pointer in the answer.
    choices
        The ``anyOf``.
    item
        What its array asks of it, when it is an item of an array.
    pointer
        The JSON Pointer in the schema of the node that holds the ``anyOf``.
    target
        Whether the value is at or below the target.
    """

    tried = []
    for index, choice in enumerate(choices):
        if not isinstance(choice, Mapping):
            continue
        trial = walk.trial()
        _walk(
            trial,
            value,
            at=at,
            item=item,
            node=choice,
            pointer=f"{pointer}/anyOf/{index}",
            target=target,
        )
        if not trial.problems:
            walk.absorb(trial)
            return
        where, text = next(iter(trial.problems))
        tried.append(f"Choice {index + 1}, at {_where(where)}: {text}.")
    walk.fail(
        at,
        " ".join(['the value fits none of the "anyOf" choices.', *tried]),
        schema=pointer,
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


def _walk_node(  # noqa: PLR0913 - each fact a value is walked with
    walk: _Walk,
    value: JsonValue,
    *,
    at: str,
    item: ArrayItems,
    node: _Node,
    pointer: str,
    target: bool,
) -> None:
    """Walk a value with one schema node's keywords, ``$ref`` aside.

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
    node
        The schema node.
    pointer
        The node's JSON Pointer in the schema.
    target
        Whether the value is at or below the target.
    """

    types = node_types(node)
    verbatim = (
        walk.cite is not None and node.get("x-verbatim") is True and "string" in types
    )
    names = (
        ["copy" if name == "string" else name for name in types] if verbatim else types
    )
    problem = _types_problem(value, names=names) if names else None
    if problem is not None:
        walk.fail(at, problem, schema=pointer)
        return
    if verbatim:
        if isinstance(value, dict):
            _copy_or_quote(walk, value, at=at, pointer=pointer, target=target)
        return
    enum = node.get("enum")
    if isinstance(enum, list) and not any(_equal(value, other) for other in enum):
        values = ", ".join(json_line(other) for other in enum)
        walk.fail(at, f"{json_line(value)} is not one of {values}", schema=pointer)
    if isinstance(value, dict):
        _walk_object(
            walk, value, at=at, item=item, node=node, pointer=pointer, target=target
        )
    elif isinstance(value, list):
        _walk_array(walk, value, at=at, node=node, pointer=pointer, target=target)
    choices = node.get("anyOf")
    if isinstance(choices, list):
        _walk_choices(
            walk,
            value,
            at=at,
            choices=choices,
            item=item,
            pointer=pointer,
            target=target,
        )


def _walk_object(  # noqa: PLR0913 - each fact a value is walked with
    walk: _Walk,
    value: dict[str, JsonValue],
    *,
    at: str,
    item: ArrayItems,
    node: _Node,
    pointer: str,
    target: bool,
) -> None:
    """Walk each property of an object, check the ones it needs and record it.

    Parameters
    ----------
    walk
        The walk.
    value
        The object.
    at
        Its JSON Pointer in the answer.
    item
        What its array asks of it, when it is an item of an array.
    node
        Its schema node.
    pointer
        The node's JSON Pointer in the schema.
    target
        Whether the object is at or below the target.
    """

    properties = node.get("properties")
    properties = properties if isinstance(properties, Mapping) else {}
    is_object = "object" in node_types(node)
    for name, child in value.items():
        child_at = f"{at}/{escape(name)}"
        schema = properties.get(name)
        if is_object and walk.cite is not None and name == walk.cite:
            _walk_citations(walk, child, at=child_at, pointer=pointer)
        elif isinstance(schema, Mapping):
            _walk(
                walk,
                child,
                at=child_at,
                item=ArrayItems(),
                node=schema,
                pointer=f"{pointer}/properties/{escape(name)}",
                target=target,
            )
        elif node.get("additionalProperties") is False:
            walk.fail(
                at,
                f"{json_line(name)} is not a property of this object",
                schema=pointer,
            )
    required = node.get("required") if target else (item.keys if is_object else ())
    for name in required if isinstance(required, list | tuple) else ():
        if isinstance(name, str) and name not in value:
            walk.fail(at, f"the object has no {json_line(name)}", schema=pointer)
    if is_object:
        listed = value.get(walk.cite) if walk.cite is not None else None
        walk.add(
            Cited(
                kind="object",
                places=tuple(
                    reference
                    for reference in (listed if isinstance(listed, list) else [])
                    if isinstance(reference, str)
                ),
                pointer=at,
                positional=item.positional,
                quote=None,
                schema_path=pointer,
                target=target,
            )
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
        _WHITESPACE.sub("", _drop_marker(line.lstrip(), markers=markers))
        for line in lines
    )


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
    """Write the message that asks the model to fix its answer.

    Parameters
    ----------
    failures
        Each check's failures, from `run_projection_checks`.

    Returns
    -------
    str
        Every check failure, one per line, after a line asking for a corrected
        answer.
    """

    lines = [f"- {failure.message}" for found in failures.values() for failure in found]
    return (
        "Code checked your answer against the answer form and the document's text, "
        "and found problems. Fix each problem below and answer again with the whole "
        "answer:\n" + "\n".join(lines)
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
        in the window fills the target, which passes every check.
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
    walk = walk_answer(value, path=window.path, schema=schema)
    cited = list(walk.cited.values())
    uncited = [
        found
        for found in cited
        if found.kind == "object"
        and (found.target or found.positional)
        and not found.places
    ]
    verbatim = [
        (found, _verbatim_problem(found, markers=markers, places=places))
        for found in cited
        if found.kind != "object"
    ]
    return {
        "shape": [
            _failure("shape", problem.text, pointer=problem.pointer, window=window.id)
            for problem in walk.problems
        ],
        "places": [
            failure
            for found in cited
            for failure in _place_failures(found, places=places, window=window)
        ],
        "citations": [
            _failure(
                "citations",
                f"the object cites no place. List the places its values come from in "
                f"{json_line(cite)}",
                pointer=found.pointer,
                window=window.id,
            )
            for found in uncited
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


def validate_value(value: JsonValue, *, schema: _Node) -> list[Problem]:
    """Validate the value of ``domain.json`` against the domain schema in use.

    Every keyword of the accepted subset is checked, ``required`` everywhere, with
    annotations whose names start with ``x-`` ignored. Each verbatim string is a
    string here, so its ``enum`` is checked too.

    Parameters
    ----------
    value
        The merged value; ``None`` when no answer fills anything. ``None`` is
        checked like any other value, so it fails a root that needs an object.
    schema
        The domain schema in use.

    Returns
    -------
    list[Problem]
        Each value that does not fit, in the order found.
    """

    walk = _Walk(cite=None, path="", schema=schema)
    _walk(walk, value, at="", item=ArrayItems(), node=schema, pointer="", target=False)
    return walk.result().problems


def walk_answer(value: JsonValue, *, path: str, schema: _Node) -> AnswerWalk:
    """Walk a window's answer with the domain schema in use, as the checks see it.

    Parameters
    ----------
    value
        The answer's ``value`` in the answer form; ``None`` when nothing in the
        window fills the target, which finds nothing.
    path
        The JSON Pointer of the schema node the window fills.
    schema
        The domain schema in use.

    Returns
    -------
    AnswerWalk
        What each array asks of its items, each object, copy and quote, and each
        value that does not fit the answer form.
    """

    walk = _Walk(cite=citation_property(schema), path=path, schema=schema)
    if value is not None:
        _walk(
            walk, value, at="", item=ArrayItems(), node=schema, pointer="", target=False
        )
    return walk.result()
