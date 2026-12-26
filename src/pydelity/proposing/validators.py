"""The domain schema's checks, and reading a schema file.

A domain schema uses a small part of JSON Schema that every provider accepts, so code
checks every keyword's value itself. Its schema nodes are the JSON objects at the
root, at each value of ``properties`` and of the root's ``$defs``, at ``items``, and
at each member of ``anyOf``. Each node is named by its JSON Pointer (RFC 6901), such
as ``/properties/grades/items``. Property names are not keywords, so a property named
``x-…`` is a property. Annotations whose names start with ``x-`` are kept as they are,
and only ``x-key`` and ``x-verbatim`` are checked.

A proposal gets every check, in this order: ``keywords``, ``keys``,
``printed_keys``, ``verbatim``, ``enums``, ``other_text``, ``sections``, ``parts``,
``paths`` and ``reach``. A mapping of the document to a given schema gets
``sections``, ``parts`` and ``paths``. A schema the user gave or edited is read
strictly and gets ``keywords``, ``keys`` and ``verbatim``, with no model request. Each
check returns every failure it finds, so one retry message can name them all. A
failure's message starts with its check's name. Its ``details`` give, where they
apply, the ``section`` (a section's heading unit ID), the ``part`` (a unit or box ID),
``before_first_heading`` (``true`` for the entry for the text before the first
heading) and the ``path`` (a JSON Pointer) it is about.
"""

# Standard Library
import json
import math
import os
import re
import unicodedata

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from functools import partial
from pathlib import Path
from stat import S_ISREG
from typing import Any

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.schemas import DocumentFile, SchemaCheckResult
from pydelity.proposing.schemas import (
    MappingAnswer,
    ProposalAnswer,
    SectionAnswer,
    SectionNote,
)
from pydelity.review import CheckFailure, SchemaCheckName, _Reason
from pydelity.utils.check_retries import failure_groups
from pydelity.utils.fingerprints import comparison_value, fingerprint, json_decimal

# A model answer whose entries say where the document's content goes in a schema.
type _Answer = MappingAnswer | ProposalAnswer

# A schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

# Keep validation independent of the prompt renderer and its output session.
_JSON_LINE = partial(json.dumps, ensure_ascii=False)

# What an "x-key" can be, for the messages about a missing or malformed one.
_KEY_FORMS = (
    "Give it the item fields that identify an object in the array, each in the items' "
    '"required", or "position" when the items are told apart by where they sit in the '
    "document"
)

# What a key field must be in a proposed schema, for the messages about one that is
# not.
_PRINTED_KEY = (
    'Key by fields whose values the document prints, each with a "type" that does '
    'not include "null" and with "x-verbatim": true or an "enum", or use "x-key": '
    '"position" when no printed field tells the items apart'
)

# The JSON types a node's "type" can name.
_TYPES = ("array", "boolean", "integer", "null", "number", "object", "string")

# Each run of whitespace, which counts as one space when enum values are compared
# with printed text.
_WHITESPACE = re.compile(r"\s+")

# The JSON Schema keywords a domain schema may use, besides annotations whose names
# start with "x-".
ACCEPTED_KEYWORDS = (
    "$defs",
    "$ref",
    "additionalProperties",
    "anyOf",
    "description",
    "enum",
    "items",
    "properties",
    "required",
    "type",
)

# The schema of every property named "other_text" in a proposed schema, leaving out
# descriptions and annotations other than "x-key" and "x-verbatim". It holds text that
# fits none of the schema's record types.
OTHER_TEXT_SCHEMA: dict[str, JsonValue] = {
    "type": "array",
    "x-key": ["text"],
    "items": {
        "type": "object",
        "properties": {
            "text": {"type": "string", "x-verbatim": True},
            "kind": {"type": "string"},
        },
        "required": ["text", "kind"],
        "additionalProperties": False,
    },
}

# The "x-key" of an array whose items are told apart by where they sit in the
# document, such as the lines of a list or the rows of a table whose columns repeat.
POSITION_KEY = "position"


def _additional_properties_problems(value: JsonValue) -> list[_Reason]:
    """Check an ``additionalProperties`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[_Reason]
        A problem unless the value is ``false``.
    """

    return (
        []
        if value is False
        else [
            _Reason(
                condition="additional_properties",
                message='"additionalProperties" must be false',
            )
        ]
    )


def _any_of_problems(value: JsonValue) -> list[_Reason]:
    """Check an ``anyOf`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[_Reason]
        A problem unless the value is a non-empty list of objects.
    """

    if isinstance(value, list) and value and all(isinstance(v, dict) for v in value):
        return []
    return [
        _Reason(
            condition="any_of",
            message='"anyOf" must be a non-empty list of schema objects',
        )
    ]


def _array_item(node: _Node, *, schema: _Node) -> _Node | None:
    """Give the item node of an array of objects.

    Parameters
    ----------
    node
        A schema node.
    schema
        The whole schema, for following ``$ref``.

    Returns
    -------
    _Node | None
        The node that ``items`` leads to after following each ``$ref``, when the
        node's ``type`` is or includes ``array`` and that node's ``type`` is or
        includes ``object``; ``None`` otherwise. Following stops at a ``$ref`` seen
        before or one that names no node.
    """

    item = node.get("items")
    if "array" not in node_types(node) or not isinstance(item, Mapping):
        return None
    _, item = _follow_refs("", node=item, schema=schema)
    return item if "object" in node_types(item) else None


def _before_first_heading(document: DocumentFile) -> list[str]:
    """List the units of the text before the document's first heading.

    Parameters
    ----------
    document
        The contents of ``document.json``.

    Returns
    -------
    list[str]
        The ID of each unit of the reading flow whose ``section_path`` is empty and
        that is no section's heading unit, in reading order. When the outline has no
        sections, every unit of the reading flow.
    """

    headings = {node.unit for node in document.outline.nodes}
    return [
        unit.id
        for unit in document.units
        if not unit.section_path and unit.id not in headings
    ]


def _before_first_heading_failures(
    answer: _Answer, *, document: DocumentFile
) -> list[CheckFailure]:
    """Check the entry for the text before the first heading.

    Parameters
    ----------
    answer
        The proposal or mapping.
    document
        The contents of ``document.json``.

    Returns
    -------
    list[CheckFailure]
        A ``sections`` failure when the entry is null but the document has such
        text, when it is given but the document has none, or when it has a problem
        with its path and reason; otherwise nothing.
    """

    units = _before_first_heading(document)
    entry = answer.before_first_heading
    if entry is None and units:
        condition = "missing_entry"
        message = (
            "before_first_heading is null, but the document has text before its "
            f"first heading, such as {units[0]}. Give the JSON Pointer of the schema "
            "node that text fills, or a reason to leave it out"
        )
    elif entry is not None and not units:
        condition = "unexpected_entry"
        message = (
            "before_first_heading is given, but the document has no text before its "
            "first heading. Set it to null"
        )
    else:
        problem = (
            None
            if entry is None
            else _entry_problem(path=entry.path, reason=entry.reason)
        )
        if problem is None:
            return []
        condition = problem.condition
        message = f"before_first_heading {problem}"
    return [
        _failure(
            before_first_heading=True,
            check="sections",
            condition=condition,
            message=message,
        )
    ]


def _children(pointer: str, *, node: _Node, root: bool) -> list[tuple[str, _Node]]:
    """List the schema nodes directly inside a node, in the node's key order.

    Parameters
    ----------
    pointer
        The node's JSON Pointer.
    node
        The node.
    root
        Whether the node is the root, whose ``$defs`` hold nodes.

    Returns
    -------
    list[tuple[str, _Node]]
        Each node in ``properties``, ``items``, ``anyOf`` and the root's ``$defs``,
        with its JSON Pointer. Values that are not objects are left out.
    """

    children: list[tuple[str, _Node]] = []
    for key, value in node.items():
        if key == "properties" or (key == "$defs" and root):
            if isinstance(value, dict):
                children.extend(
                    (f"{pointer}/{key}/{escape(name)}", child)
                    for name, child in value.items()
                    if isinstance(child, dict)
                )
        elif key == "items" and isinstance(value, dict):
            children.append((f"{pointer}/items", value))
        elif key == "anyOf" and isinstance(value, list):
            children.extend(
                (f"{pointer}/anyOf/{index}", child)
                for index, child in enumerate(value)
                if isinstance(child, dict)
            )
    return children


def _comparable(text: str) -> str:
    r"""Give a text in the form enum values and printed text are compared in.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    str
        The text after Unicode NFKC normalization and case folding, with each run of
        whitespace made one space and the ends trimmed.

    Examples
    --------
    >>> _comparable("  Grade\u00a0 ONE\n")
    'grade one'
    """

    folded = unicodedata.normalize("NFKC", text).casefold()
    return _WHITESPACE.sub(" ", folded).strip()


def _constant_index(text: str) -> int:
    """Find the first ``NaN``, ``Infinity`` or ``-Infinity`` outside a string.

    Python's JSON parser accepts these, but JSON does not. In text that parsed, an
    ``N`` or ``I`` outside a string can only start one of them.

    Parameters
    ----------
    text
        JSON text that Python's parser read.

    Returns
    -------
    int
        The index of the first one's first character, or -1 when there is none.

    Examples
    --------
    >>> _constant_index('{"NaN": [1, -Infinity]}')
    12
    """

    in_string = False
    escaped = False
    for index, char in enumerate(text):
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "NI":
            return index - 1 if text[index - 1 : index] == "-" else index
    return -1


def _convert(value: Any, *, pointer: str, problems: list[str]) -> JsonValue:  # noqa: ANN401 - any parsed JSON value is accepted
    """Turn parsed JSON, with each object as a tuple of pairs, into JSON values.

    Each name repeated in an object is noted once, with the object's JSON Pointer.
    The last value given for a name is kept.

    Parameters
    ----------
    value
        A value from ``json.loads`` with ``object_pairs_hook=tuple``. JSON arrays
        are lists, so a tuple is always an object.
    pointer
        The value's JSON Pointer.
    problems
        Where each repeated name is noted.

    Returns
    -------
    JsonValue
        The value, with dicts for objects.
    """

    if isinstance(value, tuple):
        converted: dict[str, JsonValue] = {}
        repeated: list[str] = []
        for name, child in value:
            if name in converted and name not in repeated:
                repeated.append(name)
            converted[name] = _convert(
                child, pointer=f"{pointer}/{escape(name)}", problems=problems
            )
        where = "the top-level object" if not pointer else f"the object at {pointer}"
        problems.extend(
            f'the name "{name}" appears more than once in {where}' for name in repeated
        )
        return converted
    if isinstance(value, list):
        return [
            _convert(child, pointer=f"{pointer}/{index}", problems=problems)
            for index, child in enumerate(value)
        ]
    return value


def _description_problems(value: JsonValue) -> list[_Reason]:
    """Check a ``description`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[_Reason]
        A problem unless the value is a string.
    """

    return (
        []
        if isinstance(value, str)
        else [
            _Reason(condition="description", message='"description" must be a string')
        ]
    )


def _entry_problem(*, path: str | None, reason: str | None) -> _Reason | None:
    """Check that an entry has a schema path or a reason, but not both.

    Parameters
    ----------
    path
        The entry's JSON Pointer, or ``None``.
    reason
        The entry's reason to leave its content out, or ``None``.

    Returns
    -------
    _Reason | None
        The problem, or ``None`` when there is none.
    """

    if path is None and reason is None:
        return _Reason(
            condition="empty_entry",
            message="has neither a path nor a reason. Give the JSON Pointer of the "
            "schema node it fills, or a reason to leave it out",
        )
    if path is not None and reason is not None:
        return _Reason(
            condition="path_and_reason",
            message="has both a path and a reason. Give the JSON Pointer of the schema "
            "node "
            "it fills, or a reason to leave it out, and set the other to null",
        )
    if reason is not None and not reason.strip():
        return _Reason(
            condition="blank_reason",
            message="has a blank reason. Say why it is left out",
        )
    return None


def _enum_key(value: JsonValue) -> tuple[str, JsonValue]:
    """Give an enum value with its JSON type, so values compare as JSON values do.

    Parameters
    ----------
    value
        A string, number, boolean or ``None``.

    Returns
    -------
    tuple[str, JsonValue]
        The type and the value. ``1`` and ``1.0`` are the same number, and ``true``
        is not ``1``.
    """

    if isinstance(value, bool):
        return "boolean", value
    if isinstance(value, int | float):
        return "number", comparison_value(value)
    if isinstance(value, str):
        return "string", value
    return "null", value


def _enum_problems(value: JsonValue) -> list[_Reason]:
    """Check an ``enum`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[_Reason]
        A problem unless the value is a non-empty list, one for each value that is
        not a string, a finite number, a boolean or null, and one when a value is
        listed twice.
    """

    if not isinstance(value, list) or not value:
        return [
            _Reason(condition="empty_enum", message='"enum" must be a non-empty list')
        ]
    problems = [
        _Reason(
            condition="enum_type",
            message=f'"enum" holds {_JSON_LINE(item)}, which is not a string, number, '
            "boolean or null",
        )
        for item in value
        if not _enum_value(item)
    ]
    keys = [_enum_key(item) for item in value if _enum_value(item)]
    if len(set(keys)) < len(keys):
        problems.append(
            _Reason(
                condition="duplicate_enum",
                message='"enum" lists a value more than once',
            )
        )
    return problems


def _enum_value(value: JsonValue) -> bool:
    """Tell whether a value can be an enum value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    bool
        Whether it is a string, a finite number, a boolean or ``None``.
    """

    if isinstance(value, float):
        return math.isfinite(value)
    return value is None or isinstance(value, str | int)


def _exclusion_reason(*, path: str | None, reason: str | None) -> str | None:
    """Return the original reason only for a deliberate exclusion."""

    if path is None and _entry_problem(path=path, reason=reason) is None:
        return reason
    return None


def _failure(  # noqa: PLR0913 - each detail a failure can name
    check: SchemaCheckName,
    message: str,
    *,
    before_first_heading: bool = False,
    condition: str | None = None,
    part: str | None = None,
    path: str | None = None,
    section: str | None = None,
    strict: bool = True,
) -> CheckFailure:
    """Make a failure whose message starts with the check's name.

    Parameters
    ----------
    check
        The check that failed.
    message
        What is wrong.
    before_first_heading
        Whether the problem is about the entry for the text before the first
        heading.
    condition
        The cause when the same check can fail in several ways at this location.
    part
        The ID of the unit or box whose entry the problem is about, if any.
    path
        The JSON Pointer of the part of the schema the problem is about, if any.
    section
        The heading unit ID of the section the problem is about, if any.
    strict
        Whether the failure is strict, as `CheckFailure.strict` defines it.

    Returns
    -------
    CheckFailure
        The failure, on no single page, with no ``left_because``.
    """

    details: dict[str, object] = {}
    if before_first_heading:
        details["before_first_heading"] = True
    if part is not None:
        details["part"] = part
    if path is not None:
        details["path"] = path
    if section is not None:
        details["section"] = section
    return CheckFailure(
        details=details,
        left_because=None,
        message=f"{check}: {message}",
        page_index=None,
        strict=strict,
    )._with_condition(condition)


def _follow_refs(pointer: str, *, node: _Node, schema: _Node) -> tuple[str, _Node]:
    """Follow a node's ``$ref`` to the node it names, then that node's, and so on.

    Parameters
    ----------
    pointer
        The node's JSON Pointer.
    node
        The node.
    schema
        The whole schema.

    Returns
    -------
    tuple[str, _Node]
        The JSON Pointer and node of the last node reached: the first one with no
        ``$ref``, one whose ``$ref`` was followed before, or one whose ``$ref`` names
        no node.

    Examples
    --------
    >>> schema = {"$defs": {"a": {"$ref": "#/$defs/b"}, "b": {"type": "string"}}}
    >>> _follow_refs("/items", node={"$ref": "#/$defs/a"}, schema=schema)
    ('/$defs/b', {'type': 'string'})
    """

    seen: set[str] = set()
    while True:
        ref = node.get("$ref")
        if not isinstance(ref, str) or ref in seen:
            return pointer, node
        seen.add(ref)
        target = ref_target(ref, schema=schema)
        if target is None:
            return pointer, node
        pointer, node = ref_pointer(ref), target


def _items_problems(value: JsonValue) -> list[_Reason]:
    """Check an ``items`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[_Reason]
        A problem unless the value is an object.
    """

    return (
        []
        if isinstance(value, dict)
        else [_Reason(condition="items", message='"items" must be a schema object')]
    )


def _json_type(value: JsonValue) -> str:
    """Name a JSON value's type, for a message.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    str
        ``an array``, ``a string``, ``a boolean``, ``a number`` or ``null``.
    """

    if isinstance(value, list):
        return "an array"
    if isinstance(value, str):
        return "a string"
    if isinstance(value, bool):
        return "a boolean"
    if isinstance(value, int | float):
        return "a number"
    return "null"


def _key_problems(node: _Node, *, item: _Node) -> list[_Reason]:
    """Check the ``x-key`` of an array of objects.

    Parameters
    ----------
    node
        The array's node.
    item
        The node its ``items`` leads to.

    Returns
    -------
    list[_Reason]
        No problem for ``"position"``. Otherwise a problem when ``x-key`` is missing
        or is not a non-empty list of strings, one when it names a field twice, and
        one for each field it names that is not a property of the item or not in
        its ``required``.
    """

    if "x-key" not in node:
        return [
            _Reason(
                condition="missing_key",
                message=f'the array of objects has no "x-key". {_KEY_FORMS}',
            )
        ]
    keys = node["x-key"]
    if keys == POSITION_KEY:
        return []
    if (
        not isinstance(keys, list)
        or not keys
        or not all(isinstance(key, str) for key in keys)
    ):
        return [
            _Reason(
                condition="key_form",
                message='"x-key" is neither "position" nor a non-empty list of item '
                f"field names. {_KEY_FORMS}",
            )
        ]
    names = [key for key in keys if isinstance(key, str)]

    problems = []
    if len(set(names)) < len(names):
        problems.append(
            _Reason(
                condition="duplicate_field",
                message='"x-key" lists a field more than once',
            )
        )
    properties = item.get("properties")
    required = item.get("required")
    for name in dict.fromkeys(names):
        if not isinstance(properties, dict) or name not in properties:
            problems.append(
                _Reason(
                    condition=f"unknown_field:{name}",
                    message=f'"x-key" names "{name}", which is not a property of the '
                    "items",
                )
            )
        elif not isinstance(required, list) or name not in required:
            problems.append(
                _Reason(
                    condition=f"optional_field:{name}",
                    message=f'"x-key" names "{name}", which is not in the items\' '
                    '"required"',
                )
            )
    return problems


def _keyword_problems(
    key: str, value: JsonValue, *, node: _Node, schema: _Node
) -> list[_Reason]:
    """Check one keyword of a schema node.

    Parameters
    ----------
    key
        The keyword. Annotations whose names start with ``x-`` are not passed.
    value
        Its value.
    node
        The node that holds it, for ``required`` and ``$defs``.
    schema
        The whole schema, for ``$ref`` and ``$defs``.

    Returns
    -------
    list[_Reason]
        The keyword's problems, or one when it is not an accepted keyword.
    """

    if key == "$defs" and node is not schema:
        return [
            _Reason(
                condition="nested_defs", message='"$defs" is accepted only at the root'
            )
        ]
    if key in ("$defs", "properties"):
        return _named_nodes_problems(value, keyword=key)
    if key == "$ref":
        return _ref_problems(value, schema=schema)
    if key == "required":
        return _required_problems(value, node=node)
    rule = _VALUE_RULES.get(key)
    if rule is None:
        accepted = ", ".join(f'"{keyword}"' for keyword in ACCEPTED_KEYWORDS)
        return [
            _Reason(
                condition="unknown_keyword",
                message=f'"{key}" is not an accepted keyword. Use only {accepted}, and '
                'annotations whose names start with "x-"',
            )
        ]
    return rule(value)


def _line_column(text: str, index: int) -> tuple[int, int]:
    r"""Give the line and column of a character, both counted from 1.

    Parameters
    ----------
    text
        The text.
    index
        The character's index in the text.

    Returns
    -------
    tuple[int, int]
        The line and the column, as Python's JSON parser counts them.

    Examples
    --------
    >>> _line_column("{\n  NaN", 4)
    (2, 3)
    """

    line = text.count("\n", 0, index) + 1
    column = index - text.rfind("\n", 0, index)
    return line, column


def _linked(pointer: str, *, links: Mapping[str, Sequence[str]]) -> set[str]:
    """List the nodes a node leads to through any number of links, itself included.

    Parameters
    ----------
    pointer
        The node's JSON Pointer.
    links
        The pointers of the nodes each node leads to, by the node's pointer.

    Returns
    -------
    set[str]
        The pointer of every node reached.
    """

    found = {pointer}
    stack = [pointer]
    while stack:
        for target in links.get(stack.pop(), ()):
            if target not in found:
                found.add(target)
                stack.append(target)
    return found


def _links(schema: _Node) -> dict[str, list[str]]:
    """Give the nodes each schema node leads to.

    A node leads to the nodes in its ``properties``, ``items`` and ``anyOf``, and to
    the node its ``$ref`` names unless the ``$ref`` is ``#``. The root does not lead
    to the entries of its ``$defs``.

    Parameters
    ----------
    schema
        The whole schema.

    Returns
    -------
    dict[str, list[str]]
        For each node's JSON Pointer, in document order, the pointers of the nodes it
        leads to.
    """

    links: dict[str, list[str]] = {}
    for pointer, node in schema_nodes(schema):
        targets = [child for child, _ in _children(pointer, node=node, root=False)]
        ref = node.get("$ref")
        if (
            isinstance(ref, str)
            and ref != "#"
            and ref_target(ref, schema=schema) is not None
        ):
            targets.append(ref_pointer(ref))
        links[pointer] = targets
    return links


def _named_nodes_problems(value: JsonValue, *, keyword: str) -> list[_Reason]:
    """Check a ``properties`` or ``$defs`` value.

    Parameters
    ----------
    value
        The value.
    keyword
        ``properties`` or ``$defs``.

    Returns
    -------
    list[_Reason]
        A problem unless the value is an object, and one for each of its names
        whose value is not an object.
    """

    if not isinstance(value, dict):
        return [
            _Reason(
                condition="node_map",
                message=f'"{keyword}" must be an object that maps names to schema '
                "objects",
            )
        ]
    return [
        _Reason(
            condition=f"node_type:{name}",
            message=f'"{keyword}" gives "{name}" a value that is not a schema object',
        )
        for name, child in value.items()
        if not isinstance(child, dict)
    ]


def _parse(data: bytes) -> tuple[JsonValue, list[str]]:
    """Parse a file's bytes as JSON, noting each name repeated in an object.

    Parameters
    ----------
    data
        The file's bytes.

    Returns
    -------
    tuple[JsonValue, list[str]]
        The value and no problem, ``None`` and one problem with the line and column
        when the bytes are not valid JSON, or the value and one problem for each
        name repeated in an object.
    """

    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        before = data[: error.start].decode("utf-8")
        line, column = _line_column(before, len(before))
        return None, [
            f"not valid JSON at line {line}, column {column}: the byte "
            f"0x{data[error.start]:02x} is not UTF-8"
        ]

    constants: list[str] = []
    problems: list[str] = []
    try:
        # Objects come back as tuples of pairs so that repeated names can be found.
        parsed = json.loads(
            text,
            object_pairs_hook=tuple,
            parse_constant=constants.append,
            parse_float=json_decimal,
        )
        value = _convert(parsed, pointer="", problems=problems)
    except json.JSONDecodeError as error:
        return None, [
            f"not valid JSON at line {error.lineno}, column {error.colno}: {error.msg}"
        ]
    except RecursionError:
        return None, ["the JSON nests too deeply to read"]
    except (ArithmeticError, ValueError):
        return None, ["a JSON number exceeds the supported range or loses precision"]
    if constants:
        line, column = _line_column(text, _constant_index(text))
        return None, [
            f"not valid JSON at line {line}, column {column}: {constants[0]} is not a "
            "JSON value"
        ]
    return value, problems


def _printed_key_problems(field: _Node) -> list[_Reason]:
    """Check that a key field of a proposed schema holds a value the document prints.

    Parameters
    ----------
    field
        The field's node, after following its ``$ref``.

    Returns
    -------
    list[_Reason]
        A problem when the field has no ``type``, or one that includes ``null``,
        one when its ``enum`` holds ``null``, and one when it has neither
        ``x-verbatim: true`` nor an ``enum``.
    """

    types = node_types(field)
    enum = field.get("enum")
    problems = []
    if not types:
        problems.append(_Reason(condition="missing_type", message='has no "type"'))
    elif "null" in types:
        problems.append(
            _Reason(condition="nullable_type", message='can be null by its "type"')
        )
    if isinstance(enum, list) and None in enum:
        problems.append(
            _Reason(condition="nullable_enum", message='can be null by its "enum"')
        )
    if field.get("x-verbatim") is not True and not isinstance(enum, list):
        problems.append(
            _Reason(
                condition="no_printed_value",
                message='has neither "x-verbatim": true nor an "enum"',
            )
        )
    return problems


def _record_types(schema: _Node) -> set[str]:
    """Name the record types of a schema, the objects a record is made of.

    A record type is the item node of each array of objects, other than an
    ``other_text`` array's, and each node of the root's ``properties``, other than
    ``other_text``, whose ``type`` is or includes ``object``. Each is named by the
    JSON Pointer of the node it leads to after following ``$ref``, so arrays whose
    items name the same entry of ``$defs`` share one record type.

    Parameters
    ----------
    schema
        The whole schema.

    Returns
    -------
    set[str]
        The record types' JSON Pointers.

    Examples
    --------
    >>> schema = {
    ...     "type": "object",
    ...     "properties": {
    ...         "cover": {"type": "object"},
    ...         "grades": {"type": "array", "items": {"$ref": "#/$defs/grade"}},
    ...     },
    ...     "$defs": {"grade": {"type": "object"}},
    ... }
    >>> sorted(_record_types(schema))
    ['/$defs/grade', '/properties/cover']
    """

    names: set[str] = set()
    for pointer, node in schema_nodes(schema):
        items = node.get("items")
        if (
            _array_item(node, schema=schema) is not None
            and isinstance(items, Mapping)
            and not pointer.endswith("/properties/other_text")
        ):
            names.add(_follow_refs(f"{pointer}/items", node=items, schema=schema)[0])
    properties = schema.get("properties")
    if isinstance(properties, dict):
        for name, child in properties.items():
            if name == "other_text" or not isinstance(child, dict):
                continue
            pointer, node = _follow_refs(
                f"/properties/{escape(name)}", node=child, schema=schema
            )
            if "object" in node_types(node):
                names.add(pointer)
    return names


def _ref_problems(value: JsonValue, *, schema: _Node) -> list[_Reason]:
    """Check a ``$ref`` value.

    Parameters
    ----------
    value
        The value.
    schema
        The whole schema, whose ``$defs`` the reference can name.

    Returns
    -------
    list[_Reason]
        A problem unless the value is ``#`` or ``#/$defs/<name>`` naming an entry
        of the root's ``$defs``.
    """

    if isinstance(value, str) and ref_target(value, schema=schema) is not None:
        return []
    return [
        _Reason(
            condition="ref",
            message=f'"$ref" {_JSON_LINE(value)} names no schema. Use "#" for the '
            "root, or "
            '"#/$defs/<name>" for an entry of the root\'s "$defs"',
        )
    ]


def _required_problems(value: JsonValue, *, node: _Node) -> list[_Reason]:
    """Check a ``required`` value.

    Parameters
    ----------
    value
        The value.
    node
        The node that holds it, whose ``properties`` it names.

    Returns
    -------
    list[_Reason]
        A problem unless the value is a list of strings, one when it names a
        property twice, and one for each name not in the node's ``properties``.
    """

    if not isinstance(value, list):
        return [
            _Reason(
                condition="required_list",
                message='"required" must be a list of property names',
            )
        ]
    names = [name for name in value if isinstance(name, str)]
    if len(names) < len(value):
        return [
            _Reason(
                condition="required_names",
                message='"required" must be a list of property names',
            )
        ]

    problems = []
    if len(set(names)) < len(names):
        problems.append(
            _Reason(
                condition="duplicate_required",
                message='"required" lists a name more than once',
            )
        )
    properties = node.get("properties")
    problems.extend(
        _Reason(
            condition=f"unknown_required:{name}",
            message=f'"required" names "{name}", which is not in "properties"',
        )
        for name in dict.fromkeys(names)
        if not isinstance(properties, dict) or name not in properties
    )
    return problems


def _schema_bytes(path: Path, *, expected: os.stat_result | None = None) -> bytes:
    """Read the approved target once, without following a new link.

    Parameters
    ----------
    path
        The resolved file chosen for this call.
    expected
        The supplied file at input selection. For the local editable
        proposal, check the current file so an editor can replace it.

    Returns
    -------
    bytes
        The contents of the checked regular file.

    Raises
    ------
    OSError
        If the path, link count or open file changes during the read.
    """

    before = expected if expected is not None else path.lstat()
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    descriptor = os.open(flags=flags, path=path)
    with os.fdopen(fd=descriptor, mode="rb") as handle:
        _schema_file(descriptor=descriptor, expected=before, path=path)
        data = handle.read()
        _schema_file(descriptor=descriptor, expected=before, path=path)
        return data


def _schema_file(*, descriptor: int, expected: os.stat_result, path: Path) -> None:
    """Require the opened schema and its name to still identify the same input."""

    opened = os.fstat(descriptor)
    if (
        not S_ISREG(opened.st_mode)
        or not opened.st_ino
        or opened.st_nlink != 1
        or not os.path.samestat(s1=expected, s2=opened)
        or opened.st_size != expected.st_size
        or opened.st_mtime_ns != expected.st_mtime_ns
        or opened.st_ctime_ns != expected.st_ctime_ns
        or path.resolve(strict=True) != path.absolute()
        or not os.path.samestat(s1=opened, s2=path.lstat())
    ):
        raise OSError("The selected schema changed or is not an independent file.")


def _schema_object(data: bytes) -> tuple[dict[str, JsonValue] | None, list[str]]:
    """Decode one unambiguous schema object for validation and comparison."""

    value, problems = _parse(data)
    # Only JSON that is not valid gives a problem with no value, since a name can be
    # repeated only in an object.
    if value is None and problems:
        return None, problems
    if isinstance(value, dict) and not problems:
        # JSON escapes can denote unpaired surrogates.
        try:
            canonical_sha256(value)
        except (RecursionError, ValueError):
            return None, ["the schema cannot be represented as finite UTF-8 JSON"]
        return value, []
    if not isinstance(value, dict):
        problems.append(f"the top level is {_json_type(value)}, not an object")
    return None, problems


def _schema_problems(schema: _Node) -> list[str]:
    """Check the subset supported for user-supplied and edited schemas."""

    failures = [*check_keywords(schema), *check_keys(schema), *check_verbatim(schema)]
    return [failure.message for failure in failures]


def _section_exclusions(
    sections: Sequence[SectionAnswer | SectionNote],
) -> dict[str, str]:
    """Keep a section's reason only when one valid entry leaves it out."""

    counts = Counter(section.unit for section in sections)
    return {
        section.unit: reason
        for section in sections
        if counts[section.unit] == 1
        and (reason := _exclusion_reason(path=section.path, reason=section.reason))
    }


def _shape(value: JsonValue) -> JsonValue:
    """Copy a schema without what the ``other_text`` check ignores.

    Parameters
    ----------
    value
        A schema node, or any other value.

    Returns
    -------
    JsonValue
        The node without ``description`` and without annotations other than
        ``x-key`` and ``x-verbatim``, with ``required`` sorted, and the same for
        the nodes in its ``properties`` and ``items``. Property names are kept.
    """

    if not isinstance(value, dict):
        return value
    shape: dict[str, JsonValue] = {}
    for key, child in value.items():
        if key == "description" or (
            key.startswith("x-") and key not in ("x-key", "x-verbatim")
        ):
            continue
        if key == "properties" and isinstance(child, dict):
            shape[key] = {name: _shape(node) for name, node in child.items()}
        elif key == "items":
            shape[key] = _shape(child)
        elif key == "required" and isinstance(child, list):
            shape[key] = sorted(child, key=_JSON_LINE)
        else:
            shape[key] = child
    return shape


def _string_node(node: _Node) -> bool:
    """Tell whether a node's ``type`` is ``string``, or ``string`` with ``null``.

    Parameters
    ----------
    node
        The node.

    Returns
    -------
    bool
        Whether the node's ``type`` is ``"string"``, or a list that holds
        ``"string"`` and nothing but ``"null"`` besides.
    """

    value = node.get("type")
    if isinstance(value, list):
        return "string" in value and all(item in ("string", "null") for item in value)
    return value == "string"


def _type_problems(value: JsonValue) -> list[_Reason]:
    """Check a ``type`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[_Reason]
        A problem unless the value is a JSON type's name or a non-empty list of
        distinct ones.
    """

    listed = [value] if isinstance(value, str) else value
    if not isinstance(listed, list):
        listed = []
    names = [name for name in listed if isinstance(name, str) and name in _TYPES]
    if not names or len(names) < len(listed):
        types = ", ".join(f'"{name}"' for name in _TYPES)
        return [
            _Reason(
                condition="invalid_type",
                message=f'"type" must be one of {types}, or a non-empty list of them',
            )
        ]
    if len(set(names)) < len(names):
        return [
            _Reason(
                condition="duplicate_type", message='"type" lists a type more than once'
            )
        ]
    return []


def _where(pointer: str) -> str:
    """Name a schema node in a message.

    Parameters
    ----------
    pointer
        The node's JSON Pointer.

    Returns
    -------
    str
        ``the root`` for the root, else the pointer.
    """

    return pointer or "the root"


# How to check the keywords whose value is checked on its own.
_VALUE_RULES: dict[str, Callable[[JsonValue], list[_Reason]]] = {
    "additionalProperties": _additional_properties_problems,
    "anyOf": _any_of_problems,
    "description": _description_problems,
    "enum": _enum_problems,
    "items": _items_problems,
    "type": _type_problems,
}


def canonical_sha256(schema: _Node) -> str:
    """Identify a schema by its JSON values, ignoring spacing and object order.

    Parameters
    ----------
    schema
        The schema.

    Returns
    -------
    str
        The fingerprint of the schema with equal numbers written alike.

    Examples
    --------
    >>> canonical_sha256({"b": 1.0, "a": "é"}) == canonical_sha256({"a": "é", "b": 1})
    True
    """

    return fingerprint(comparison_value(schema))


def check_enums(schema: _Node, *, printed: Sequence[str]) -> list[CheckFailure]:
    """Check that every enum value is printed in the document.

    A string in an ``enum`` passes when it is part of one printed text: a unit's
    text, a list entry, a table cell, the text printed in a figure, or a form
    field's prompt, value or option, page furniture included. A figure's description
    does not count, since it is not printed. Both are compared after Unicode NFKC
    normalization and case folding, with each run of whitespace made one space and
    the ends trimmed. Numbers, booleans and null are not compared.

    Its failures are not strict.

    Parameters
    ----------
    schema
        The proposed schema.
    printed
        Every printed text of the evidence pack.

    Returns
    -------
    list[CheckFailure]
        One failure for each enum string that no printed text holds.
    """

    # Normalized texts hold no line breaks, so a value found in the joined text is
    # part of one printed text.
    haystack = "\n".join(_comparable(text) for text in printed)
    failures = []
    for pointer, node in schema_nodes(schema):
        values = node.get("enum")
        if not isinstance(values, list):
            continue
        failures.extend(
            _failure(
                "enums",
                f"at {_where(pointer)}, the enum value {_JSON_LINE(value)} is not "
                "printed in the document. Copy each enum value word for word from "
                "text printed in the document",
                path=pointer,
                strict=False,
            )
            for value in values
            if isinstance(value, str) and _comparable(value) not in haystack
        )
    return failures


def check_keys(schema: _Node) -> list[CheckFailure]:
    """Check that every array of objects has ``x-key``, and no other node has it.

    An array of objects is a node whose ``type`` is or includes ``array`` and whose
    ``items``, after following each ``$ref``, is a node whose ``type`` is or
    includes ``object``. Its ``x-key`` takes one of two forms. A list names the item
    fields that identify an object in the array: at least one, each once, each a
    property of the items and in their ``required``. The string ``"position"`` says
    that the items are told apart by where they sit in the document, such as the
    lines of a list or the rows of a table whose columns repeat.

    Parameters
    ----------
    schema
        The schema.

    Returns
    -------
    list[CheckFailure]
        One failure for each array of objects without ``x-key``, each problem with an
        ``x-key``, and each other node that has one.
    """

    failures = []
    for pointer, node in schema_nodes(schema):
        item = _array_item(node, schema=schema)
        if item is not None:
            problems = _key_problems(node, item=item)
        elif "x-key" in node:
            problems = [
                _Reason(
                    condition="unexpected_key",
                    message='"x-key" is only for arrays of objects. Remove it',
                )
            ]
        else:
            continue
        failures.extend(
            _failure(
                check="keys",
                condition=problem.condition,
                message=f"at {_where(pointer)}, {problem}",
                path=pointer,
            )
            for problem in problems
        )
    return failures


def check_keywords(schema: _Node) -> list[CheckFailure]:
    """Check that the schema uses only the accepted keywords, each with a valid value.

    The root is a node whose ``type`` is ``"object"``. A node's keys are the accepted
    keywords or annotations whose names start with ``x-``. ``type`` is ``array``,
    ``boolean``, ``integer``, ``null``, ``number``, ``object`` or ``string``, or a
    non-empty list of distinct ones. ``properties`` maps names to nodes.
    ``required`` lists distinct names of the same node's ``properties``.
    ``additionalProperties`` is ``false``. ``items`` is a node. ``enum`` is a
    non-empty list of distinct strings, numbers, booleans or null. ``anyOf`` is a
    non-empty list of nodes. ``$ref`` is ``#`` or ``#/$defs/<name>`` naming an entry
    of the root's ``$defs``. ``$defs`` is at the root only and maps names to nodes.
    ``description`` is a string.

    Parameters
    ----------
    schema
        The schema.

    Returns
    -------
    list[CheckFailure]
        One failure for a root that is not an object schema, then one for each
        keyword that is not accepted and each problem with a value, node by node.
    """

    failures = []
    if schema.get("type") != "object":
        failures.append(
            _failure(
                check="keywords",
                condition="root_type",
                message='at the root, "type" must be "object"',
                path="",
            )
        )
    for pointer, node in schema_nodes(schema):
        for key, value in node.items():
            if key.startswith("x-"):
                continue
            failures.extend(
                _failure(
                    check="keywords",
                    condition=fingerprint([key, problem.condition]),
                    message=f"at {_where(pointer)}, {problem}",
                    path=pointer,
                )
                for problem in _keyword_problems(key, value, node=node, schema=schema)
            )
    return failures


def check_other_text(schema: _Node) -> list[CheckFailure]:
    """Check that the root has ``other_text`` and every ``other_text`` has its schema.

    ``other_text`` holds text that fits none of the schema's record types. The
    root's ``properties`` must have it, and a record type may have one of its own.
    Every property named ``other_text``, at any depth, is an array of objects with
    ``text`` (the text as printed, with ``x-verbatim``) and ``kind`` (what kind of
    text it is), both required, no other property, and ``x-key`` naming ``text``.
    Descriptions, other annotations, and the order of keys and of ``required`` do
    not matter.

    Parameters
    ----------
    schema
        The proposed schema.

    Returns
    -------
    list[CheckFailure]
        One failure when the root has no ``other_text``, then one for each
        ``other_text`` with another schema.
    """

    expected = json.dumps(_shape(OTHER_TEXT_SCHEMA), sort_keys=True)
    failures = []
    properties = schema.get("properties")
    if not isinstance(properties, dict) or "other_text" not in properties:
        failures.append(
            _failure(
                check="other_text",
                condition="missing_other_text",
                message='the root\'s "properties" have no "other_text". Add it with '
                "this "
                f"schema: {_JSON_LINE(OTHER_TEXT_SCHEMA)}",
                path="",
            )
        )
    for pointer, node in schema_nodes(schema):
        properties = node.get("properties")
        if not isinstance(properties, dict) or "other_text" not in properties:
            continue
        # Dumped JSON tells true from 1, which Python's == does not.
        found = json.dumps(_shape(properties["other_text"]), sort_keys=True)
        if found != expected:
            path = f"{pointer}/properties/other_text"
            failures.append(
                _failure(
                    check="other_text",
                    condition="other_text_schema",
                    message=f'at {path}, the schema is not the one every "other_text" '
                    f"has. Use this schema: {_JSON_LINE(OTHER_TEXT_SCHEMA)}",
                    path=path,
                )
            )
    return failures


def check_parts(answer: _Answer, *, document: DocumentFile) -> list[CheckFailure]:
    """Check that each unit or box given a place of its own is one, given once.

    Each entry in ``parts`` names a unit of the reading flow, a unit of page
    furniture, or a box of ``document.json``, and no section's heading unit, since a
    heading goes with its section. No unit or box is given twice. Each entry has a
    schema path, which the answer's format requires.

    Parameters
    ----------
    answer
        The proposal or mapping.
    document
        The contents of ``document.json``.

    Returns
    -------
    list[CheckFailure]
        One failure for each entry that names a section's heading or nothing in the
        document, in the answer's order, then one for each ID given more than once.
    """

    headings = {node.unit for node in document.outline.nodes}
    known = {unit.id for unit in [*document.units, *document.furniture]}
    known |= {box.id for box in document.containers}
    failures = []
    for index, part in enumerate(answer.parts):
        if part.id in headings:
            message = (
                f"parts[{index}] names {part.id}, the heading unit of a section. A "
                "heading goes with its section, so give the section its place in "
                "sections instead"
            )
        elif part.id not in known:
            message = (
                f"parts[{index}] names {part.id}, which is no unit or box of the "
                "document. Give only IDs of the units and boxes the document's lines "
                "list"
            )
        else:
            continue
        failures.append(
            _failure(
                check="parts",
                condition="heading" if part.id in headings else "unknown_part",
                message=message,
                part=part.id,
            )
        )

    for part_id, count in Counter(part.id for part in answer.parts).items():
        if count > 1:
            failures.append(
                _failure(
                    check="parts",
                    condition="duplicate_part",
                    message=f"{part_id} is given {count} times in parts. Give each "
                    "unit or box once",
                    part=part_id,
                )
            )
    return failures


def check_paths(answer: _Answer, *, schema: _Node) -> list[CheckFailure]:
    """Check that each entry's path is the JSON Pointer of a schema node.

    The entries are the one for the text before the first heading, the sections and
    the units and boxes in ``parts``. The schema is the one they map: the proposed
    schema, or the schema the user gave or edited.

    Parameters
    ----------
    answer
        The proposal or mapping.
    schema
        The schema the entries map.

    Returns
    -------
    list[CheckFailure]
        One failure for each path that names no schema node, in the answer's order:
        the text before the first heading, then the sections, then the parts.
    """

    nodes = {pointer for pointer, _ in schema_nodes(schema)}
    hint = (
        'Give the JSON Pointer of a node, such as "/properties/<name>" or '
        '"/properties/<name>/items"'
    )
    failures = []
    entry = answer.before_first_heading
    if entry is not None and entry.path is not None and entry.path not in nodes:
        failures.append(
            _failure(
                "paths",
                f"before_first_heading has the path {_JSON_LINE(entry.path)}, which is "
                f"not a schema node. {hint}",
                before_first_heading=True,
                path=entry.path,
            )
        )
    failures.extend(
        _failure(
            "paths",
            f"sections[{index}] ({section.unit}) has the path "
            f"{_JSON_LINE(section.path)}, which is not a schema node. {hint}",
            path=section.path,
            section=section.unit,
        )
        for index, section in enumerate(answer.sections)
        if section.path is not None and section.path not in nodes
    )
    failures.extend(
        _failure(
            "paths",
            f"parts[{index}] ({part.id}) has the path {_JSON_LINE(part.path)}, which "
            f"is not a schema node. {hint}",
            part=part.id,
            path=part.path,
        )
        for index, part in enumerate(answer.parts)
        if part.path not in nodes
    )
    return failures


def check_printed_keys(schema: _Node) -> list[CheckFailure]:
    """Check that the key fields of a proposed schema hold values the document prints.

    For each array of objects whose ``x-key`` lists fields as `check_keys` accepts
    them, each field's node, after following ``$ref``, has a ``type`` that does not
    include ``null``, no ``null`` in its ``enum``, and ``x-verbatim: true`` or an
    ``enum``. A key that holds a number or a text the model makes up, such as a
    sequence number or a description, would differ between two models reading the
    same items. An array whose items no printed field tells apart takes
    ``"x-key": "position"`` instead.

    Parameters
    ----------
    schema
        The proposed schema.

    Returns
    -------
    list[CheckFailure]
        One failure for each key field that is not printed, array by array.
    """

    failures = []
    for pointer, node in schema_nodes(schema):
        item = _array_item(node, schema=schema)
        keys = node.get("x-key")
        properties = None if item is None else item.get("properties")
        if (
            item is None
            or not isinstance(keys, list)
            or not isinstance(properties, dict)
            or _key_problems(node, item=item)
        ):
            continue
        for name in keys:
            field = properties.get(name) if isinstance(name, str) else None
            if not isinstance(field, dict):
                continue
            _, field = _follow_refs("", node=field, schema=schema)
            problems = _printed_key_problems(field)
            if problems:
                failures.append(
                    _failure(
                        check="printed_keys",
                        condition=fingerprint(
                            [name, sorted(problem.condition for problem in problems)]
                        ),
                        message=f'at {_where(pointer)}, the key field "{name}" '
                        f"{' and '.join(problem.message for problem in problems)}. "
                        f"{_PRINTED_KEY}",
                        path=pointer,
                    )
                )
    return failures


def check_reach(answer: ProposalAnswer) -> list[CheckFailure]:
    """Check that every record type of a proposed schema is reached by some entry.

    A record type is the item node of each array of objects, other than an
    ``other_text`` array's, and each object node among the root's ``properties``,
    other than ``other_text``, such as a cover. It is named by the node it leads to
    after following ``$ref``. A node leads to the nodes in its ``properties``,
    ``items`` and ``anyOf``, and to the node its ``$ref`` names, unless that is
    ``#``. An entry's path reaches every record type its node leads to, through any
    number of links, and every record type that leads to its node, so an entry at a
    record type, at its array, inside it, or at a record type that holds it reaches
    it. Every kind of entry counts. The root's path, ``""``, reaches none, and a path
    that names no node reaches none.

    Its failures are not strict.

    Parameters
    ----------
    answer
        The proposal.

    Returns
    -------
    list[CheckFailure]
        One failure for each record type no entry reaches, in schema order.
    """

    schema = answer.domain_schema
    links = _links(schema)
    sources: dict[str, list[str]] = {pointer: [] for pointer in links}
    for pointer, targets in links.items():
        for target in targets:
            sources.setdefault(target, []).append(pointer)

    paths = [part.path for part in answer.parts]
    paths += [section.path for section in answer.sections if section.path is not None]
    entry = answer.before_first_heading
    if entry is not None and entry.path is not None:
        paths.append(entry.path)
    reached: set[str] = set()
    for path in paths:
        if path and path in links:
            reached |= _linked(path, links=links) | _linked(path, links=sources)

    record_types = _record_types(schema)
    return [
        _failure(
            "reach",
            f"the record type at {_where(pointer)} is reached by no entry. Map the "
            "section, the text before the first heading, or the unit or box whose "
            "content fills it to it or to a node inside it",
            path=pointer,
            strict=False,
        )
        for pointer, _ in schema_nodes(schema)
        if pointer in record_types and pointer not in reached
    ]


def check_results(
    failures: Mapping[SchemaCheckName, list[CheckFailure]], *, attempts: int
) -> list[SchemaCheckResult]:
    """Record each check's result on an answer, in the order the checks run.

    Parameters
    ----------
    failures
        Each check's failures on the answer, from `run_proposal_checks` or
        `run_mapping_checks`.
    attempts
        How many answers the model gave.

    Returns
    -------
    list[SchemaCheckResult]
        The results for the answer file's ``checks``.
    """

    return [
        SchemaCheckResult(
            attempts=attempts,
            failures=failures[name],
            name=name,
            passed=not failures[name],
        )
        for name in failures
    ]


def check_sections(answer: _Answer, *, document: DocumentFile) -> list[CheckFailure]:
    """Check that each section is given once, and the text before the first heading.

    The sections are the distinct heading units of ``document.json``'s outline.
    Every section given names one of them, and each of them is given once. The text
    before the first heading is every unit of the reading flow whose
    ``section_path`` is empty and that is no section's heading, such as a cover, or
    all the document's text when the outline has no sections. Its entry,
    ``before_first_heading``, is given when the document has such text and null
    otherwise. A section and that entry each have either the JSON Pointer of the
    schema node their content fills or a reason to leave it out, not both, and a
    reason is not blank.

    Parameters
    ----------
    answer
        The proposal or mapping.
    document
        The contents of ``document.json``.

    Returns
    -------
    list[CheckFailure]
        One failure when the entry for the text before the first heading is missing,
        not wanted, or has a problem with its path and reason. Then one for each
        section that names no section of the outline or has such a problem, in the
        answer's order, then one for each section of the outline given more than
        once or not at all, in outline order.
    """

    failures = _before_first_heading_failures(answer, document=document)
    expected = list(dict.fromkeys(node.unit for node in document.outline.nodes))
    known = set(expected)
    counts = Counter(section.unit for section in answer.sections)
    for index, section in enumerate(answer.sections):
        if section.unit not in known:
            failures.append(
                _failure(
                    check="sections",
                    condition="unknown_section",
                    message=f"sections[{index}] names {section.unit}, which is not a "
                    "section of the outline. Give only the outline's sections",
                    section=section.unit,
                )
            )
        problem = _entry_problem(path=section.path, reason=section.reason)
        if problem is not None:
            failures.append(
                _failure(
                    check="sections",
                    condition=problem.condition,
                    message=f"sections[{index}] ({section.unit}) {problem}",
                    section=section.unit,
                )
            )

    for unit_id in expected:
        if counts[unit_id] > 1:
            message = (
                f"{unit_id} is given {counts[unit_id]} times in sections. Give each "
                "section once"
            )
        elif not counts[unit_id]:
            message = (
                f"{unit_id} is not in sections. Give every section of the outline, "
                "with a path or a reason"
            )
        else:
            continue
        failures.append(
            _failure(
                check="sections",
                condition="duplicate_section" if counts[unit_id] else "missing_section",
                message=message,
                section=unit_id,
            )
        )
    return failures


def check_user_schema(
    path: Path, *, expected: os.stat_result | None = None
) -> tuple[dict[str, JsonValue] | None, list[str]]:
    """Read a schema the user gave or edited, and check it with no model request.

    The file must read cleanly (`read_schema_file`). Then the schema gets the
    ``keywords``, ``keys`` and ``verbatim`` checks, with either form of ``x-key``.
    Its enum values and key fields need not be printed in the document, it needs no
    ``other_text``, and its record types need not be reached by an entry.

    Parameters
    ----------
    path
        The resolved schema file.
    expected
        The original file identity for an explicitly supplied schema.

    Returns
    -------
    tuple[dict[str, JsonValue] | None, list[str]]
        The schema, or ``None`` when the file does not read cleanly, and every
        problem found, empty when the schema can be used.
    """

    schema, problems = read_schema_file(expected=expected, path=path)
    if schema is None:
        return None, problems
    return schema, _schema_problems(schema)


def check_verbatim(schema: _Node) -> list[CheckFailure]:
    """Check that ``x-verbatim`` is ``true``, and only on strings.

    ``x-verbatim`` marks a string that is copied word for word from the document.
    It sits only on nodes whose ``type`` is ``"string"``, or a list of ``"string"``
    and ``"null"``.

    Parameters
    ----------
    schema
        The schema.

    Returns
    -------
    list[CheckFailure]
        One failure for each ``x-verbatim`` that is not ``true`` or not on a string.
    """

    failures = []
    for pointer, node in schema_nodes(schema):
        if "x-verbatim" not in node:
            continue
        if node["x-verbatim"] is not True:
            problem = (
                '"x-verbatim" must be true. Leave it out where the text need not be '
                "copied word for word"
            )
        elif not _string_node(node):
            problem = (
                '"x-verbatim" is only for strings: a "type" of "string", or of '
                '"string" and "null"'
            )
        else:
            continue
        failures.append(
            _failure(
                check="verbatim",
                condition="flag" if node["x-verbatim"] is not True else "type",
                message=f"at {_where(pointer)}, {problem}",
                path=pointer,
            )
        )
    return failures


# The domain schema's checks, in the order they run.
CHECKS: dict[SchemaCheckName, Callable[..., list[CheckFailure]]] = {
    "keywords": check_keywords,
    "keys": check_keys,
    "printed_keys": check_printed_keys,
    "verbatim": check_verbatim,
    "enums": check_enums,
    "other_text": check_other_text,
    "sections": check_sections,
    "parts": check_parts,
    "paths": check_paths,
    "reach": check_reach,
}


def escape(name: str) -> str:
    """Escape a name for a JSON Pointer.

    Parameters
    ----------
    name
        A property or ``$defs`` name.

    Returns
    -------
    str
        The name with ``~`` written ``~0`` and ``/`` written ``~1``.

    Examples
    --------
    >>> escape("a/b~c")
    'a~1b~0c'
    """

    return name.replace("~", "~0").replace("/", "~1")


def key_fields(node: _Node, *, schema: _Node) -> tuple[str, ...]:
    """Give the fields of an array key that passes the schema's key check.

    Parameters
    ----------
    node
        The array's schema node.
    schema
        The whole schema, for following references to the item type.

    Returns
    -------
    tuple[str, ...]
        Distinct required item properties in the order given. An absent,
        positional or invalid key supplies no fields.
    """

    keys = node.get("x-key")
    if not isinstance(keys, list):
        return ()

    # A proposed schema can reach projection with unresolved key failures.
    item = _array_item(node=node, schema=schema)
    if item is None or _key_problems(item=item, node=node):
        return ()
    return tuple(name for name in keys if isinstance(name, str))


def node_types(node: _Node) -> list[str]:
    """List the JSON types a node's ``type`` names.

    Parameters
    ----------
    node
        The node.

    Returns
    -------
    list[str]
        The type, or the strings of its list; empty when it has none.
    """

    value = node.get("type")
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [name for name in value if isinstance(name, str)]
    return []


def read_schema_file(
    path: Path, *, expected: os.stat_result | None = None
) -> tuple[dict[str, JsonValue] | None, list[str]]:
    """Read a schema file strictly, without changing it.

    The file is decoded as UTF-8 and parsed as JSON. ``NaN``, ``Infinity`` and
    ``-Infinity``, which Python's parser accepts, are not JSON. A file that is not
    valid JSON gives one problem with the line and column where the JSON breaks.
    Valid JSON reads cleanly when no name is repeated in an object and the top
    level is an object.

    Parameters
    ----------
    path
        The resolved schema file.
    expected
        The original file identity for an explicitly supplied schema.

    Returns
    -------
    tuple[dict[str, JsonValue] | None, list[str]]
        The schema and no problem, or ``None`` and every problem found: one when
        the file cannot be read or is not valid JSON, else one for each name
        repeated in an object, with the object's JSON Pointer, and one when the top
        level is not an object.
    """

    try:
        data = _schema_bytes(expected=expected, path=path)
    except OSError as error:
        return None, [f"the file cannot be read: {error.strerror or error}"]
    return _schema_object(data)


def ref_pointer(ref: str) -> str:
    """Give the JSON Pointer of the node a ``$ref`` names.

    Parameters
    ----------
    ref
        A ``$ref`` that names a node: ``#`` or ``#/$defs/<name>``.

    Returns
    -------
    str
        ``""`` for ``#``, else ``/$defs/`` and the entry's name, escaped as in the
        pointers of `schema_nodes`.

    Examples
    --------
    >>> ref_pointer("#/$defs/a~1b")
    '/$defs/a~1b'
    """

    if ref == "#":
        return ""
    name = ref.removeprefix("#/$defs/").replace("~1", "/").replace("~0", "~")
    return f"/$defs/{escape(name)}"


def ref_target(ref: str, *, schema: _Node) -> _Node | None:
    """Find the node a ``$ref`` names.

    Parameters
    ----------
    ref
        The reference.
    schema
        The whole schema.

    Returns
    -------
    _Node | None
        The root for ``#``, the entry of the root's ``$defs`` for
        ``#/$defs/<name>``, or ``None`` when the reference names no node.
    """

    if ref == "#":
        return schema
    name = ref.removeprefix("#/$defs/")
    defs = schema.get("$defs")
    if name == ref or "/" in name or not isinstance(defs, dict):
        return None
    target = defs.get(name.replace("~1", "/").replace("~0", "~"))
    return target if isinstance(target, dict) else None


def retry_message(failures: Mapping[SchemaCheckName, list[CheckFailure]]) -> str:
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
        "Your answer has problems that can be checked without reading the document. "
        "Answer again with the whole answer.\n"
        + failure_groups(failures, shown="the document")
    )


def run_mapping_checks(
    answer: MappingAnswer, *, document: DocumentFile, schema: _Node
) -> dict[SchemaCheckName, list[CheckFailure]]:
    """Run the checks on a mapping of the document to a given schema, in order.

    Parameters
    ----------
    answer
        The mapping.
    document
        The contents of ``document.json``.
    schema
        The schema the user gave or edited.

    Returns
    -------
    dict[SchemaCheckName, list[CheckFailure]]
        The failures of ``sections``, ``parts`` and ``paths``, with an empty list for
        a check that passed.
    """

    return {
        "sections": check_sections(answer, document=document),
        "parts": check_parts(answer, document=document),
        "paths": check_paths(answer, schema=schema),
    }


def run_proposal_checks(
    answer: ProposalAnswer, *, document: DocumentFile, printed: Sequence[str]
) -> dict[SchemaCheckName, list[CheckFailure]]:
    """Run every check on a proposal, in order.

    Parameters
    ----------
    answer
        The proposal.
    document
        The contents of ``document.json``.
    printed
        Every printed text of the evidence pack.

    Returns
    -------
    dict[SchemaCheckName, list[CheckFailure]]
        Each check's failures, in the order the checks run, with an empty list for a
        check that passed.
    """

    schema = answer.domain_schema
    return {
        "keywords": check_keywords(schema),
        "keys": check_keys(schema),
        "printed_keys": check_printed_keys(schema),
        "verbatim": check_verbatim(schema),
        "enums": check_enums(schema, printed=printed),
        "other_text": check_other_text(schema),
        "sections": check_sections(answer, document=document),
        "parts": check_parts(answer, document=document),
        "paths": check_paths(answer, schema=schema),
        "reach": check_reach(answer),
    }


def schema_nodes(schema: _Node) -> list[tuple[str, _Node]]:
    """List every schema node with its JSON Pointer, root first, in document order.

    Parameters
    ----------
    schema
        The whole schema.

    Returns
    -------
    list[tuple[str, _Node]]
        Each node and its JSON Pointer, ``""`` for the root. ``$ref`` is not
        followed, so each node is listed once.

    Examples
    --------
    >>> schema = {
    ...     "type": "object",
    ...     "properties": {"a/b": {"type": "array", "items": {"type": "string"}}},
    ... }
    >>> [pointer for pointer, _ in schema_nodes(schema)]
    ['', '/properties/a~1b', '/properties/a~1b/items']
    """

    nodes: list[tuple[str, _Node]] = []
    stack: list[tuple[str, _Node]] = [("", schema)]
    while stack:
        pointer, node = stack.pop()
        nodes.append((pointer, node))
        stack.extend(reversed(_children(pointer, node=node, root=node is schema)))
    return nodes
