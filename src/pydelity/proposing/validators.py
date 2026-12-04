"""The domain schema's checks, and reading a schema file.

A domain schema uses a small part of JSON Schema that both providers accept, so code
checks every keyword's value itself. Its schema nodes are the JSON objects at the
root, at each value of ``properties`` and of the root's ``$defs``, at ``items``, and
at each member of ``anyOf``. Each node is named by its JSON Pointer (RFC 6901), such
as ``/properties/grades/items``. Property names are not keywords, so a property named
``x-…`` is a property. Annotations whose names start with ``x-`` are kept as they are,
and only ``x-key`` and ``x-verbatim`` are checked.

A proposal gets every check, in this order: ``keywords``, ``keys``, ``verbatim``,
``enums``, ``other_text``, ``sections`` and ``paths``. A mapping of the outline to a
given schema gets ``sections`` and ``paths``. A schema the user gave or edited is
read strictly and gets ``keywords``, ``keys`` and ``verbatim``, with no model
request. Each check returns every failure it finds, so one retry message can name
them all. A failure's message starts with its check's name, and its ``details`` give
the ``section`` (a heading unit's ID) and the ``path`` (a JSON Pointer) it is about.
"""

# Standard Library
import json
import math
import re
import unicodedata

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.schemas import Outline, SchemaCheckResult
from pydelity.proposing.schemas import MappingAnswer, ProposalAnswer, SectionAnswer
from pydelity.review import CheckFailure, SchemaCheckName
from pydelity.utils.fingerprints import fingerprint
from pydelity.verifying.prompts import json_line

# A schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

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


def _additional_properties_problems(value: JsonValue) -> list[str]:
    """Check an ``additionalProperties`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[str]
        A problem unless the value is ``false``.
    """

    return [] if value is False else ['"additionalProperties" must be false']


def _any_of_problems(value: JsonValue) -> list[str]:
    """Check an ``anyOf`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[str]
        A problem unless the value is a non-empty list of objects.
    """

    if isinstance(value, list) and value and all(isinstance(v, dict) for v in value):
        return []
    return ['"anyOf" must be a non-empty list of schema objects']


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

    if "array" not in _types(node):
        return None
    item = node.get("items")
    seen: set[str] = set()
    while isinstance(item, Mapping):
        ref = item.get("$ref")
        if not isinstance(ref, str) or ref in seen:
            break
        seen.add(ref)
        target = _ref_target(ref, schema=schema)
        if target is None:
            break
        item = target
    if isinstance(item, Mapping) and "object" in _types(item):
        return item
    return None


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
                    (f"{pointer}/{key}/{_escape(name)}", child)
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
                child, pointer=f"{pointer}/{_escape(name)}", problems=problems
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


def _description_problems(value: JsonValue) -> list[str]:
    """Check a ``description`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[str]
        A problem unless the value is a string.
    """

    return [] if isinstance(value, str) else ['"description" must be a string']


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
        return "number", value
    if isinstance(value, str):
        return "string", value
    return "null", value


def _enum_problems(value: JsonValue) -> list[str]:
    """Check an ``enum`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[str]
        A problem unless the value is a non-empty list, one for each value that is
        not a string, a finite number, a boolean or null, and one when a value is
        listed twice.
    """

    if not isinstance(value, list) or not value:
        return ['"enum" must be a non-empty list']
    problems = [
        f'"enum" holds {json_line(item)}, which is not a string, number, boolean or '
        "null"
        for item in value
        if not _enum_value(item)
    ]
    keys = [_enum_key(item) for item in value if _enum_value(item)]
    if len(set(keys)) < len(keys):
        problems.append('"enum" lists a value more than once')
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


def _escape(name: str) -> str:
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
    >>> _escape("a/b~c")
    'a~1b~0c'
    """

    return name.replace("~", "~0").replace("/", "~1")


def _failure(
    check: SchemaCheckName,
    message: str,
    *,
    path: str | None = None,
    section: str | None = None,
) -> CheckFailure:
    """Make a failure whose message starts with the check's name.

    Parameters
    ----------
    check
        The check that failed.
    message
        What is wrong.
    path
        The JSON Pointer of the part of the schema the problem is about, if any.
    section
        The heading unit ID of the section the problem is about, if any.

    Returns
    -------
    CheckFailure
        The failure, on no single page.
    """

    details: dict[str, object] = {}
    if path is not None:
        details["path"] = path
    if section is not None:
        details["section"] = section
    return CheckFailure(details=details, message=f"{check}: {message}", page_index=None)


def _items_problems(value: JsonValue) -> list[str]:
    """Check an ``items`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[str]
        A problem unless the value is an object.
    """

    return [] if isinstance(value, dict) else ['"items" must be a schema object']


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


def _key_problems(node: _Node, *, item: _Node) -> list[str]:
    """Check the ``x-key`` of an array of objects.

    Parameters
    ----------
    node
        The array's node.
    item
        The node its ``items`` leads to.

    Returns
    -------
    list[str]
        A problem when ``x-key`` is missing or is not a non-empty list of strings,
        one when it names a field twice, and one for each field it names that is
        not a property of the item or not in its ``required``.
    """

    if "x-key" not in node:
        return [
            'the array of objects has no "x-key". Add "x-key" with the item fields '
            'that identify an object in the array, each in the items\' "required"'
        ]
    keys = node["x-key"]
    if not isinstance(keys, list) or not keys:
        return ['"x-key" must be a non-empty list of item field names']
    names = [key for key in keys if isinstance(key, str)]
    if len(names) < len(keys):
        return ['"x-key" must be a non-empty list of item field names']

    problems = []
    if len(set(names)) < len(names):
        problems.append('"x-key" lists a field more than once')
    properties = item.get("properties")
    required = item.get("required")
    for name in dict.fromkeys(names):
        if not isinstance(properties, dict) or name not in properties:
            problems.append(
                f'"x-key" names "{name}", which is not a property of the items'
            )
        elif not isinstance(required, list) or name not in required:
            problems.append(
                f'"x-key" names "{name}", which is not in the items\' "required"'
            )
    return problems


def _keyword_problems(
    key: str, value: JsonValue, *, node: _Node, schema: _Node
) -> list[str]:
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
    list[str]
        The keyword's problems, or one when it is not an accepted keyword.
    """

    if key == "$defs" and node is not schema:
        return ['"$defs" is accepted only at the root']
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
            f'"{key}" is not an accepted keyword. Use only {accepted}, and '
            'annotations whose names start with "x-"'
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


def _named_nodes_problems(value: JsonValue, *, keyword: str) -> list[str]:
    """Check a ``properties`` or ``$defs`` value.

    Parameters
    ----------
    value
        The value.
    keyword
        ``properties`` or ``$defs``.

    Returns
    -------
    list[str]
        A problem unless the value is an object, and one for each of its names
        whose value is not an object.
    """

    if not isinstance(value, dict):
        return [f'"{keyword}" must be an object that maps names to schema objects']
    return [
        f'"{keyword}" gives "{name}" a value that is not a schema object'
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
            text, object_pairs_hook=tuple, parse_constant=constants.append
        )
        value = _convert(parsed, pointer="", problems=problems)
    except json.JSONDecodeError as error:
        return None, [
            f"not valid JSON at line {error.lineno}, column {error.colno}: {error.msg}"
        ]
    except RecursionError:
        return None, ["the JSON nests too deeply to read"]
    if constants:
        line, column = _line_column(text, _constant_index(text))
        return None, [
            f"not valid JSON at line {line}, column {column}: {constants[0]} is not a "
            "JSON value"
        ]
    return value, problems


def _ref_problems(value: JsonValue, *, schema: _Node) -> list[str]:
    """Check a ``$ref`` value.

    Parameters
    ----------
    value
        The value.
    schema
        The whole schema, whose ``$defs`` the reference can name.

    Returns
    -------
    list[str]
        A problem unless the value is ``#`` or ``#/$defs/<name>`` naming an entry
        of the root's ``$defs``.
    """

    if isinstance(value, str) and _ref_target(value, schema=schema) is not None:
        return []
    return [
        f'"$ref" {json_line(value)} names no schema. Use "#" for the root, or '
        '"#/$defs/<name>" for an entry of the root\'s "$defs"'
    ]


def _ref_target(ref: str, *, schema: _Node) -> _Node | None:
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


def _required_problems(value: JsonValue, *, node: _Node) -> list[str]:
    """Check a ``required`` value.

    Parameters
    ----------
    value
        The value.
    node
        The node that holds it, whose ``properties`` it names.

    Returns
    -------
    list[str]
        A problem unless the value is a list of strings, one when it names a
        property twice, and one for each name not in the node's ``properties``.
    """

    if not isinstance(value, list):
        return ['"required" must be a list of property names']
    names = [name for name in value if isinstance(name, str)]
    if len(names) < len(value):
        return ['"required" must be a list of property names']

    problems = []
    if len(set(names)) < len(names):
        problems.append('"required" lists a name more than once')
    properties = node.get("properties")
    problems.extend(
        f'"required" names "{name}", which is not in "properties"'
        for name in dict.fromkeys(names)
        if not isinstance(properties, dict) or name not in properties
    )
    return problems


def _schema_nodes(schema: _Node) -> list[tuple[str, _Node]]:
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
    >>> [pointer for pointer, _ in _schema_nodes(schema)]
    ['', '/properties/a~1b', '/properties/a~1b/items']
    """

    nodes: list[tuple[str, _Node]] = []
    stack: list[tuple[str, _Node]] = [("", schema)]
    while stack:
        pointer, node = stack.pop()
        nodes.append((pointer, node))
        stack.extend(reversed(_children(pointer, node=node, root=node is schema)))
    return nodes


def _section_problem(section: SectionAnswer) -> str | None:
    """Check that a section has a schema path or a reason, but not both.

    Parameters
    ----------
    section
        The section.

    Returns
    -------
    str | None
        The problem, or ``None`` when there is none.
    """

    if section.path is None and section.reason is None:
        return (
            "has neither a path nor a reason. Give the JSON Pointer of the schema "
            "node it fills, or a reason to leave it out"
        )
    if section.path is not None and section.reason is not None:
        return (
            "has both a path and a reason. Give the JSON Pointer of the schema node "
            "it fills, or a reason to leave it out, and set the other to null"
        )
    if section.reason is not None and not section.reason.strip():
        return "has a blank reason. Say why the section is left out"
    return None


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
            shape[key] = sorted(child, key=json_line)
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


def _type_problems(value: JsonValue) -> list[str]:
    """Check a ``type`` value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    list[str]
        A problem unless the value is a JSON type's name or a non-empty list of
        distinct ones.
    """

    listed = [value] if isinstance(value, str) else value
    if not isinstance(listed, list):
        listed = []
    names = [name for name in listed if isinstance(name, str) and name in _TYPES]
    if not names or len(names) < len(listed):
        types = ", ".join(f'"{name}"' for name in _TYPES)
        return [f'"type" must be one of {types}, or a non-empty list of them']
    if len(set(names)) < len(names):
        return ['"type" lists a type more than once']
    return []


def _types(node: _Node) -> list[str]:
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
_VALUE_RULES: dict[str, Callable[[JsonValue], list[str]]] = {
    "additionalProperties": _additional_properties_problems,
    "anyOf": _any_of_problems,
    "description": _description_problems,
    "enum": _enum_problems,
    "items": _items_problems,
    "type": _type_problems,
}


def canonical_sha256(schema: _Node) -> str:
    """Give the hash that identifies a schema whatever its spacing and key order.

    Parameters
    ----------
    schema
        The schema.

    Returns
    -------
    str
        ``sha256:`` and the hex digest of the schema's JSON with its keys sorted, no
        spaces, and characters outside ASCII kept.

    Examples
    --------
    >>> canonical_sha256({"b": 1, "a": "é"}) == canonical_sha256({"a": "é", "b": 1})
    True
    """

    return fingerprint(schema)


def check_enums(schema: _Node, *, printed: Sequence[str]) -> list[CheckFailure]:
    """Check that every enum value is printed in the document.

    A string in an ``enum`` passes when it is part of one printed text: a unit's
    text, a list entry, a table cell, the text printed in a figure, or a form
    field's prompt, value or option, page furniture included. A figure's description
    does not count, since it is not printed. Both are compared after Unicode NFKC
    normalization and case folding, with each run of whitespace made one space and
    the ends trimmed. Numbers, booleans and null are not compared.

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
    for pointer, node in _schema_nodes(schema):
        values = node.get("enum")
        if not isinstance(values, list):
            continue
        failures.extend(
            _failure(
                "enums",
                f"at {_where(pointer)}, the enum value {json_line(value)} is not "
                "printed in the document. Copy each enum value word for word from "
                "text printed in the document",
                path=pointer,
            )
            for value in values
            if isinstance(value, str) and _comparable(value) not in haystack
        )
    return failures


def check_keys(schema: _Node) -> list[CheckFailure]:
    """Check that every array of objects has ``x-key``, and no other node has it.

    An array of objects is a node whose ``type`` is or includes ``array`` and whose
    ``items``, after following each ``$ref``, is a node whose ``type`` is or
    includes ``object``. Its ``x-key`` lists the item fields that identify an object
    in the array: at least one, each once, each a property of the items and in
    their ``required``.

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
    for pointer, node in _schema_nodes(schema):
        item = _array_item(node, schema=schema)
        if item is not None:
            problems = _key_problems(node, item=item)
        elif "x-key" in node:
            problems = ['"x-key" is only for arrays of objects. Remove it']
        else:
            continue
        failures.extend(
            _failure("keys", f"at {_where(pointer)}, {problem}", path=pointer)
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
            _failure("keywords", 'at the root, "type" must be "object"', path="")
        )
    for pointer, node in _schema_nodes(schema):
        for key, value in node.items():
            if key.startswith("x-"):
                continue
            failures.extend(
                _failure("keywords", f"at {_where(pointer)}, {problem}", path=pointer)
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
                "other_text",
                'the root\'s "properties" have no "other_text". Add it with this '
                f"schema: {json_line(OTHER_TEXT_SCHEMA)}",
                path="",
            )
        )
    for pointer, node in _schema_nodes(schema):
        properties = node.get("properties")
        if not isinstance(properties, dict) or "other_text" not in properties:
            continue
        # Dumped JSON tells true from 1, which Python's == does not.
        found = json.dumps(_shape(properties["other_text"]), sort_keys=True)
        if found != expected:
            path = f"{pointer}/properties/other_text"
            failures.append(
                _failure(
                    "other_text",
                    f'at {path}, the schema is not the one every "other_text" has. '
                    f"Use this schema: {json_line(OTHER_TEXT_SCHEMA)}",
                    path=path,
                )
            )
    return failures


def check_paths(
    sections: Sequence[SectionAnswer], *, schema: _Node
) -> list[CheckFailure]:
    """Check that each section's path is the JSON Pointer of a schema node.

    The schema is the one the sections map: the proposed schema, or the schema the
    user gave or edited.

    Parameters
    ----------
    sections
        The answer's sections.
    schema
        The schema the sections map.

    Returns
    -------
    list[CheckFailure]
        One failure for each path that names no schema node, in the answer's order.
    """

    nodes = {pointer for pointer, _ in _schema_nodes(schema)}
    return [
        _failure(
            "paths",
            f"sections[{index}] ({section.unit}) has the path "
            f"{json_line(section.path)}, which is not a schema node. Give the JSON "
            'Pointer of a node, such as "/properties/<name>" or '
            '"/properties/<name>/items"',
            path=section.path,
            section=section.unit,
        )
        for index, section in enumerate(sections)
        if section.path is not None and section.path not in nodes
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


def check_sections(
    sections: Sequence[SectionAnswer], *, outline: Outline
) -> list[CheckFailure]:
    """Check that each section of the outline is given once, with a path or a reason.

    The sections are the distinct heading units of ``document.json``'s outline.
    Every section given names one of them, and each of them is given once. A section
    has either the JSON Pointer of the schema node its content fills or a reason to
    leave it out, not both, and a reason is not blank.

    Parameters
    ----------
    sections
        The answer's sections.
    outline
        The outline of ``document.json``.

    Returns
    -------
    list[CheckFailure]
        One failure for each section that names no section of the outline or has a
        problem with its path and reason, in the answer's order, then one for each
        section of the outline given more than once or not at all, in outline order.
    """

    expected = list(dict.fromkeys(node.unit for node in outline.nodes))
    known = set(expected)
    failures = []
    for index, section in enumerate(sections):
        if section.unit not in known:
            failures.append(
                _failure(
                    "sections",
                    f"sections[{index}] names {section.unit}, which is not a section "
                    "of the outline. Give only the outline's sections",
                    section=section.unit,
                )
            )
        problem = _section_problem(section)
        if problem is not None:
            failures.append(
                _failure(
                    "sections",
                    f"sections[{index}] ({section.unit}) {problem}",
                    section=section.unit,
                )
            )

    counts = Counter(section.unit for section in sections)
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
        failures.append(_failure("sections", message, section=unit_id))
    return failures


def check_user_schema(path: Path) -> tuple[dict[str, JsonValue] | None, list[str]]:
    """Read a schema the user gave or edited, and check it with no model request.

    The file must read cleanly (`read_schema_file`). Then the schema gets the
    ``keywords``, ``keys`` and ``verbatim`` checks. Its enum values need not be
    printed in the document, and it needs no ``other_text``.

    Parameters
    ----------
    path
        The schema file.

    Returns
    -------
    tuple[dict[str, JsonValue] | None, list[str]]
        The schema, or ``None`` when the file does not read cleanly, and every
        problem found, empty when the schema can be used.
    """

    schema, problems = read_schema_file(path)
    if schema is None:
        return None, problems
    failures = [*check_keywords(schema), *check_keys(schema), *check_verbatim(schema)]
    return schema, [failure.message for failure in failures]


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
    for pointer, node in _schema_nodes(schema):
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
            _failure("verbatim", f"at {_where(pointer)}, {problem}", path=pointer)
        )
    return failures


# The domain schema's checks, in the order they run.
CHECKS: dict[SchemaCheckName, Callable[..., list[CheckFailure]]] = {
    "keywords": check_keywords,
    "keys": check_keys,
    "verbatim": check_verbatim,
    "enums": check_enums,
    "other_text": check_other_text,
    "sections": check_sections,
    "paths": check_paths,
}


def read_schema_file(path: Path) -> tuple[dict[str, JsonValue] | None, list[str]]:
    """Read a schema file strictly, without changing it.

    The file is decoded as UTF-8 and parsed as JSON. ``NaN``, ``Infinity`` and
    ``-Infinity``, which Python's parser accepts, are not JSON. A file that is not
    valid JSON gives one problem with the line and column where the JSON breaks.
    Valid JSON reads cleanly when no name is repeated in an object and the top
    level is an object.

    Parameters
    ----------
    path
        The file.

    Returns
    -------
    tuple[dict[str, JsonValue] | None, list[str]]
        The schema and no problem, or ``None`` and every problem found: one when
        the file cannot be read or is not valid JSON, else one for each name
        repeated in an object, with the object's JSON Pointer, and one when the top
        level is not an object.
    """

    try:
        data = path.read_bytes()
    except OSError as error:
        return None, [f"the file cannot be read: {error.strerror or error}"]
    value, problems = _parse(data)
    # Only JSON that is not valid gives a problem with no value, since a name can be
    # repeated only in an object.
    if value is None and problems:
        return None, problems
    if isinstance(value, dict) and not problems:
        return value, []
    if not isinstance(value, dict):
        problems.append(f"the top level is {_json_type(value)}, not an object")
    return None, problems


def retry_message(failures: Mapping[SchemaCheckName, list[CheckFailure]]) -> str:
    """Write the message that asks the model to fix its answer.

    Parameters
    ----------
    failures
        Each check's failures, from `run_proposal_checks` or `run_mapping_checks`.

    Returns
    -------
    str
        Every check failure, one per line, after a line asking for a corrected
        answer.
    """

    lines = [f"- {failure.message}" for found in failures.values() for failure in found]
    return (
        "Your answer has problems that can be checked without reading the document. "
        "Fix each problem below and answer again with the whole answer:\n"
        + "\n".join(lines)
    )


def run_mapping_checks(
    answer: MappingAnswer, *, outline: Outline, schema: _Node
) -> dict[SchemaCheckName, list[CheckFailure]]:
    """Run the checks on a mapping of the outline to a given schema, in order.

    Parameters
    ----------
    answer
        The mapping.
    outline
        The outline of ``document.json``.
    schema
        The schema the user gave or edited.

    Returns
    -------
    dict[SchemaCheckName, list[CheckFailure]]
        The failures of ``sections`` and ``paths``, with an empty list for a check
        that passed.
    """

    return {
        "sections": check_sections(answer.sections, outline=outline),
        "paths": check_paths(answer.sections, schema=schema),
    }


def run_proposal_checks(
    answer: ProposalAnswer, *, outline: Outline, printed: Sequence[str]
) -> dict[SchemaCheckName, list[CheckFailure]]:
    """Run every check on a proposal, in order.

    Parameters
    ----------
    answer
        The proposal.
    outline
        The outline of ``document.json``.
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
        "verbatim": check_verbatim(schema),
        "enums": check_enums(schema, printed=printed),
        "other_text": check_other_text(schema),
        "sections": check_sections(answer.sections, outline=outline),
        "paths": check_paths(answer.sections, schema=schema),
    }
