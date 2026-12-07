"""Projection's prompts, and the answer form the model fills.

The answer form is the domain schema in use, rewritten for the model. Code makes it
from a deep copy of the schema, so the schema itself never changes:

- Each object node gains the citation property, a list of the places its values come
  from, in ``properties`` and in ``required``. Its name is ``$cites``, or when the
  schema names a property ``$cites``, the first of ``$cites2``, ``$cites3`` and so on
  that it does not name.
- Each string copied word for word (a node with ``"x-verbatim": true``) becomes a
  choice of ``{"copy": "<place>"}``, whose value is that place's printed text, or
  ``{"quote": "<text>", "from": ["<place>", ...]}`` for part of the places' text. The
  node's other types, such as ``null``, stay. An ``enum`` on such a node applies to
  the text the copy or quote gives, so its values are written in the node's
  ``description``.
- Each array with ``x-key`` gets a sentence in its ``description`` that names the
  fields its items are told apart by, or says that they are told apart by the places
  they cite.
- Every annotation whose name starts with ``x-`` is removed. Every other keyword,
  ``$ref`` and ``$defs`` stays, so recursion and ``anyOf`` reach the model as
  written.
"""

# Standard Library
import copy

from collections.abc import Mapping

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.proposing.validators import POSITION_KEY, node_types, schema_nodes
from pydelity.verifying.prompts import json_line

# A schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

# The name of the citation property, unless the schema names a property so.
_CITATION_PROPERTY = "$cites"

# The citation property's node in the answer form.
_CITATIONS: dict[str, JsonValue] = {
    "type": "array",
    "items": {"type": "string"},
    "description": "The places this object's values come from.",
}

# The answer form's choice for a string that is one place's whole printed text.
_COPY: dict[str, JsonValue] = {
    "type": "object",
    "properties": {
        "copy": {
            "type": "string",
            "description": "The place whose printed text is the value, word for word.",
        },
    },
    "required": ["copy"],
    "additionalProperties": False,
}

# The answer form's choice for a string that is part of some places' printed text.
_QUOTE: dict[str, JsonValue] = {
    "type": "object",
    "properties": {
        "quote": {
            "type": "string",
            "description": 'The value, word for word as the places in "from" print it.',
        },
        "from": {
            "type": "array",
            "items": {"type": "string"},
            "description": "The places the quote comes from, at least one.",
        },
    },
    "required": ["quote", "from"],
    "additionalProperties": False,
}

# The version of projection's prompts, which answers' fingerprints cover.
PROMPT_VERSION = 1


def _cite(node: dict[str, JsonValue], *, name: str) -> None:
    """Add the citation property to an object node, first in its properties.

    Parameters
    ----------
    node
        The object node, changed in place.
    name
        The citation property's name.
    """

    properties = node.get("properties")
    required = node.get("required")
    node["properties"] = {
        name: copy.deepcopy(_CITATIONS),
        **(properties if isinstance(properties, dict) else {}),
    }
    node["required"] = [name, *(required if isinstance(required, list) else [])]


def _describe(node: dict[str, JsonValue], sentence: str) -> None:
    """Add a sentence to the end of a node's ``description``.

    Parameters
    ----------
    node
        The node, changed in place.
    sentence
        The sentence.
    """

    description = node.get("description")
    if isinstance(description, str) and description.strip():
        sentence = f"{description.rstrip()} {sentence}"
    node["description"] = sentence


def _key_sentence(key: JsonValue) -> str | None:
    """Say how the items of an array with ``x-key`` are told apart.

    Parameters
    ----------
    key
        The array's ``x-key``.

    Returns
    -------
    str | None
        The sentence, or ``None`` when the value is neither ``"position"`` nor a list
        of field names.

    Examples
    --------
    >>> _key_sentence(["name", "year"])
    'Items are told apart by their "name" and "year" values.'
    >>> _key_sentence("position")
    'Items are told apart by the places they cite.'
    """

    if key == POSITION_KEY:
        return "Items are told apart by the places they cite."
    if not isinstance(key, list) or not key:
        return None
    names = [json_line(name) for name in key if isinstance(name, str)]
    if len(names) < len(key):
        return None
    listed = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"
    noun = "value" if len(names) == 1 else "values"
    return f"Items are told apart by their {listed} {noun}."


def _verbatim(node: dict[str, JsonValue]) -> None:
    """Turn a string copied word for word into a choice of a copy or a quote.

    Parameters
    ----------
    node
        A node with ``"x-verbatim": true`` whose ``type`` includes ``string``,
        changed in place. Its other types stay as a third choice, and its ``enum`` is
        written in its ``description``.
    """

    others = [name for name in node_types(node) if name != "string"]
    choices: list[JsonValue] = [copy.deepcopy(_COPY), copy.deepcopy(_QUOTE)]
    if others:
        listed: list[JsonValue] = [*others]
        choices.append({"type": others[0] if len(others) == 1 else listed})
    enum = node.pop("enum", None)
    node.pop("type", None)
    node["anyOf"] = choices
    if isinstance(enum, list):
        values = ", ".join(json_line(value) for value in enum)
        _describe(node, f"The text the copy or quote gives is one of {values}.")


def answer_form(schema: _Node) -> dict[str, JsonValue]:
    """Make the answer form the model fills from the domain schema in use.

    Parameters
    ----------
    schema
        The domain schema, which is not changed.

    Returns
    -------
    dict[str, JsonValue]
        The answer form, as the module docstring describes.

    Examples
    --------
    >>> schema = {
    ...     "type": "object",
    ...     "properties": {"name": {"type": ["string", "null"], "x-verbatim": True}},
    ... }
    >>> form = answer_form(schema)
    >>> list(form["properties"])
    ['$cites', 'name']
    >>> [choice.get("required") for choice in form["properties"]["name"]["anyOf"]]
    [['copy'], ['quote', 'from'], None]
    >>> "anyOf" in schema["properties"]["name"]
    False
    """

    form = copy.deepcopy(dict(schema))
    name = citation_property(schema)
    for _, node in schema_nodes(form):
        if not isinstance(node, dict):
            continue
        types = node_types(node)
        if node.get("x-verbatim") is True and "string" in types:
            _verbatim(node)
        elif "object" in types:
            _cite(node, name=name)
        sentence = _key_sentence(node["x-key"]) if "x-key" in node else None
        if sentence is not None:
            _describe(node, sentence)
        for key in [key for key in node if key.startswith("x-")]:
            del node[key]
    return form


def citation_property(schema: _Node) -> str:
    """Name the property that holds an object's citations in the answer form.

    Parameters
    ----------
    schema
        The domain schema in use.

    Returns
    -------
    str
        ``$cites``, or when the schema names a property ``$cites``, the first of
        ``$cites2``, ``$cites3`` and so on that it does not name.

    Examples
    --------
    >>> citation_property({"type": "object", "properties": {"$cites": {}}})
    '$cites2'
    """

    names = set()
    for _, node in schema_nodes(schema):
        properties = node.get("properties")
        if isinstance(properties, Mapping):
            names.update(properties)
    name, number = _CITATION_PROPERTY, 1
    while name in names:
        number += 1
        name = f"{_CITATION_PROPERTY}{number}"
    return name
