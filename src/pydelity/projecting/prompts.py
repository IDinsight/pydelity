"""Projection's prompts, and the answer form the model fills.

A projector request asks the model to fill one window of the document. Its
instructions end with the answer form and the name of its citation property, so they
are the same for every window of a run. Its text starts ``Projection window <window
id>.`` and gives the schema node the window fills, its section's heading path, which
part of its entry's units it is when they are cut into parts, its context (the
headings above its units that it does not hold, those of the records around it, and
the page furniture printed on its pages), and its units in reading order. Each unit
is one line of JSON, as in the domain schema's evidence pack, with ``place`` on each
list entry, table row and cell, its printed text, and a figure's description. A
formula's LaTeX is left out. A unit of page furniture is a line like any other, with
the role ``artifact``. A window's unit whose content goes at another schema node than
the window's gives that node as ``node``. A verifier request's instructions hold the
projector's, answer form included, and its text is the window's text, then the answer
to review with the checks it still fails.

The answer form is the domain schema in use, rewritten for the model. Code makes it
from a deep copy of the schema, so the schema itself never changes:

- Each object node gains the citation property, a list of the places its values come
  from, in ``properties`` and in ``required``. An object node is one whose ``type``
  includes ``object``, or one with no ``type`` that has ``properties``, ``required``
  or ``additionalProperties``, ``anyOf`` choices and ``$defs`` entries included. The
  property's name is ``$cites``, or when the schema names a property ``$cites``, the
  first of ``$cites2``, ``$cites3`` and so on that it does not name.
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
from pydelity.assembling.schemas import Unit, UnitCell, UnitField
from pydelity.projecting.places import Window
from pydelity.proposing.validators import POSITION_KEY, node_types, schema_nodes
from pydelity.utils.prompts import PromptPair
from pydelity.verifying.prompts import json_line, with_user_instructions

# A schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

# What an answer holds, and how it fits with the other windows' answers.
_ANSWER = """\
The answer. Set value to the root object of the answer form, with the window's content \
at the schema node the window fills or inside it, and nothing from outside the window \
and its context. Above that node, give only the way down to it: in each object, the \
property that leads down and the object's citations, and in an item of an array whose \
items are told apart by their key fields, those fields as well. When the form gives \
the object that holds the node a field for a heading of the window, such as the \
heading printed above the list or table the window fills, copy or quote that heading \
there and in no item of the list. Make no item only to hold it. The window's other \
content still fills the item it belongs to, with that item's key fields from a heading \
in the context when they are printed there. When the node is inside the items of an \
array, give the items that the window's content belongs to. The context may hold the \
headings of the records printed around the window, and you may use their key fields \
and places for the record the window's content belongs to. Above the node, each object \
cites the context heading of its own record, not the window's units. For an item of an \
array whose items are told apart by the places they cite, that heading is one of the \
headings of that array's records in the context, the one of the record the window's \
content belongs to. The context may also hold the page furniture printed on the \
window's pages, such as running headers, footers, page tabs and page numbers. A field \
of the window's content may take its value from it and cite it. Set value to null when \
nothing in the window fills the node. Other requests fill the document's other \
windows, and code merges the answers, matching items by their key fields or by the \
places they cite. So give key fields exactly as the document prints them."""

# How the answer's checks are described to the model.
_CHECKED = (
    "Code checks your answer against the answer form and the document's text, and "
    "you will be told what to fix if a check fails."
)

# The name of the citation property, unless the schema names a property so.
_CITATION_PROPERTY = "$cites"

# The citation property's node in the answer form.
_CITATIONS: dict[str, JsonValue] = {
    "type": "array",
    "items": {"type": "string"},
    "description": "The places this object's values come from.",
}

# How the answer says where its values come from.
_CITING = """\
Citations. Every object has the citation property that the answer form names, \
listing the places its own values come from. Every object at the node the window \
fills or inside it cites at least one place, and so does every item of an array \
whose items are told apart by the places they cite. Code matches such an item with \
the same item in other answers by those places, so cite the place that holds the \
whole record, such as its table row, list entry or unit, along with any others."""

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

# What the window's request holds.
_EVIDENCE = """\
What you get. The answer form, the JSON Schema your answer fills, comes at the end of \
these instructions as one line of JSON, with the name of its citation property. The \
request gives one window. Its first line names it. Then come the JSON Pointer of the \
schema node it fills, its section's heading path (the printed headings from the top \
level of the outline down, [] before the first heading), which part of the node's \
units it is when they are cut into parts, its context, and its units in reading \
order. The context is the headings above its units that it does not hold; when the \
node is inside the items of an array, the headings of the records of that array \
printed just before and just after the window; and the page furniture printed on the \
window's pages. Each heading and unit is one line of JSON, with its ID, kind, role, \
label and page indexes (from 0), the ID of the box it sits in and of the heading of \
the section it sits under when it has them, and its content: its printed text, a \
list's entries, a table's rows of cells, a figure's description and the text printed \
in it, or a form field's prompt, value and options. A line whose role is "artifact" \
is page furniture, such as a running header, footer, page tab or page number, which \
may be among the window's units or in its context. A unit whose content goes at \
another schema node than the window's gives that node's JSON Pointer as "node", and \
its content goes there. Other steps read these lines from the PDF, and they are all \
you have of it."""

# How the answer fills the form.
_FILLING = """\
Filling. Take every value from the window's printed text, and fill every field the \
window gives a value for. When the window does not give a field's value, leave the \
field out, even when the answer form marks it required. Code completes each record \
from the other windows' answers. Always give the key fields of each item of an array \
whose items are told apart by their key fields. Also give every required field that \
cannot be null or empty in each item at or below the window's node of an array whose \
items are told apart by the places they cite, and in every object inside such an item, \
for the kind the item is when the form gives several kinds. No other window gives \
those items. Never guess or make up a value. Follow each node's description and enum. \
Give each piece of the window's content once, in the most specific place the schema \
has for it."""

# What a place is, and which places an answer may name.
_PLACES = """\
Places. A place is a unit, or a list entry, table row or table cell within one. A \
unit's place is its ID, and each list entry, row and cell gives its place as \
"place", such as "u-p0003-007.2" for an entry, "u-p0003-007/r2" for a row and \
"u-p0003-007/r2/c1" for a cell. Name only places in the window's units or in its \
context."""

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

# How the verifier reviews an answer, after the instructions the answer was given.
_REVIEW = """\
How to review. Check the answer to review against what the request shows and the \
instructions above. When it follows them and nothing material is wrong, set passed \
to true, with no problems and corrected null. Otherwise set passed to false and list \
each problem: in ref, the JSON Pointer into the answer's value of what it is about, \
such as "/grades/0/name", or the place it is about, or null when it is about nothing \
in particular; and a description that says what is wrong and where, so that a person \
can find it. Then set corrected to the whole answer again with every problem fixed, \
in the answer's format and following the same instructions. Start from the answer, \
fix what is wrong and keep what is right. List only problems that change what the \
answer says, not matters of taste. Set corrected to null only when you cannot correct \
the answer.

The checks the answer still fails come after it. Code runs them to test the answer \
against the answer form and the document's text, and a correction must pass them. \
Your correction is checked by code too, and you will be told what to fix if a check \
fails."""

# How strings copied word for word are given.
_VERBATIM = """\
Text copied word for word. Where the answer form offers a copy or a quote, the value \
is the document's text, word for word. Give {"copy": "<place>"} when the value is \
the whole printed text of a place that prints one text, such as a list entry, a cell \
or a unit with one text. Otherwise give {"quote": "<text>", "from": ["<place>", \
...]}, with the text exactly as the places print it. A quote may run across places in \
reading order. Code compares a quote with its places' text leaving out spaces, line \
breaks and the list markers that start lines, and nothing else. A quote of a list \
entry may keep the marker that starts it, leave it out, or be the marker alone. Never \
fix spelling, case or punctuation, and never shorten or summarize. A figure's \
description says what the figure shows and is not printed text. It may fill a field \
that describes the figure, but it is never copied or quoted."""

# The version of projection's prompts, which answers' fingerprints cover.
PROMPT_VERSION = 1


def _cell(cell: UnitCell, *, place: str) -> dict[str, object]:
    """Give a table cell's content for its unit's line.

    Parameters
    ----------
    cell
        The cell.
    place
        The cell's place, ``<unit id>/r<row>/c<cell>``.

    Returns
    -------
    dict[str, object]
        The cell's place, its printed text, or ``None`` when it is empty, and its
        spans.
    """

    return {
        "place": place,
        "text": None if cell.text is None else cell.text.text,
        "col_span": cell.col_span,
        "row_span": cell.row_span,
    }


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


def _content(unit: Unit) -> dict[str, object]:
    """Give a unit's content for its line, leaving out what it does not hold.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    dict[str, object]
        The text of a text, code or formula unit, a list's entries, a table's rows of
        cells, a figure's description and the text printed in it, or a field's
        prompt, value, options and check mark. Each entry, row and cell gives its
        place.
    """

    content: dict[str, object] = {}
    if unit.text is not None:
        content["text"] = unit.text.text
    if unit.entries is not None:
        content["entries"] = [
            {
                "place": entry.id,
                "level": entry.level,
                "marker": entry.marker,
                "text": entry.text.text,
            }
            for entry in unit.entries
        ]
    if unit.table is not None:
        content["header_rows"] = unit.table.header_rows
        content["rows"] = [
            {
                "place": f"{unit.id}/r{row_index}",
                "cells": [
                    _cell(cell, place=f"{unit.id}/r{row_index}/c{cell_index}")
                    for cell_index, cell in enumerate(row)
                ],
            }
            for row_index, row in enumerate(unit.table.rows)
        ]
    if unit.figure is not None:
        # The description is not printed, so it is never a place's text.
        content["description"] = unit.figure.description.text
        if unit.figure.text is not None:
            content["text"] = unit.figure.text.text
    if unit.field is not None:
        content |= _field_content(unit.field)
    return content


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


def _field_content(field: UnitField) -> dict[str, object]:
    """Give a form field's content for its unit's line, leaving out what is empty.

    Parameters
    ----------
    field
        The field.

    Returns
    -------
    dict[str, object]
        The printed prompt, the value, the options of a choice field, and whether a
        checkbox or radio button is marked, each only when the field has it.
    """

    content: dict[str, object] = {}
    if field.prompt is not None:
        content["prompt"] = field.prompt.text
    if field.value is not None:
        content["value"] = field.value.text
    if field.options:
        content["options"] = [option.text for option in field.options]
    if field.checked is not None:
        content["checked"] = field.checked
    return content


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


def _unit_line(unit: Unit, *, node: str | None) -> str:
    """Write a unit's line of a window's request.

    Parameters
    ----------
    unit
        The unit.
    node
        The JSON Pointer of the schema node the unit's content goes at, when it
        differs from the window's, else ``None``.

    Returns
    -------
    str
        The unit's ID, kind, role, label and pages, then the box it sits in, the
        section it sits under, the unit it captions and its node when it has them,
        then its content: its printed text, and a figure's description.
    """

    line: dict[str, object] = {
        "unit": unit.id,
        "kind": unit.kind.value,
        "role": unit.role.value,
        "label": unit.label,
        "pages": unit.pages,
    }
    if unit.container is not None:
        line["container"] = unit.container
    if unit.section_path:
        line["section"] = unit.section_path[-1]
    if unit.caption_of is not None:
        line["caption_of"] = unit.caption_of
    if node is not None:
        line["node"] = node
    return json_line(line | _content(unit))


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
        elif object_node(node):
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


def object_node(node: _Node) -> bool:
    """Tell whether a schema node describes an object.

    Parameters
    ----------
    node
        The node.

    Returns
    -------
    bool
        Whether its ``type`` includes ``object``, or it has no ``type`` and has
        ``properties``, ``required`` or ``additionalProperties``.

    Examples
    --------
    >>> object_node({"type": ["object", "null"]})
    True
    >>> object_node({"properties": {"name": {"type": "string"}}})
    True
    >>> object_node({"type": "string"})
    False
    """

    if "type" in node:
        return "object" in node_types(node)
    return any(
        keyword in node
        for keyword in ("additionalProperties", "properties", "required")
    )


def projector_instructions(
    instructions: str | None, *, citation: str, form: Mapping[str, JsonValue]
) -> str:
    """Write the projector's instructions, the same for every window of a run.

    Parameters
    ----------
    instructions
        The user's projection instructions, or ``None``.
    citation
        The name of the citation property, from `citation_property`.
    form
        The answer form, from `answer_form`.

    Returns
    -------
    str
        The task, what the request holds, the places, how the answer fills the form,
        cites places and copies text, then the answer form as one line of JSON, and
        the user's instructions when set.
    """

    system_message = (
        "You fill a JSON Schema with the content of one part of a document, a PDF. "
        "The schema describes the document's records and fields. A part, called a "
        "window, is the units of text, lists, tables, figures and form fields that "
        "fill one node of the schema, in reading order. You copy the document's "
        "content into the schema and say where each value comes from. You never "
        "change the schema.\n\n"
        f"{_EVIDENCE}\n\n"
        f"{_PLACES}\n\n"
        f"{_ANSWER}\n\n"
        f"{_FILLING}\n\n"
        f"{_CITING}\n\n"
        f"{_VERBATIM}\n\n"
        f"{_CHECKED}\n\n"
        "The answer form, as one line of JSON. Its citation property is "
        f"{json_line(citation)}.\n{json_line(form)}"
    )
    return with_user_instructions(system_message, instructions, subject="projection")


def verifier_instructions(
    instructions: str | None, *, citation: str, form: Mapping[str, JsonValue]
) -> str:
    """Write the verifier's instructions, the same for every window of a run.

    Parameters
    ----------
    instructions
        The user's projection instructions, or ``None``.
    citation
        The name of the citation property, from `citation_property`.
    form
        The answer form, from `answer_form`.

    Returns
    -------
    str
        The task, the projector's instructions without the user's, answer form
        included, how to review, and the user's instructions when set.
    """

    rules = projector_instructions(None, citation=citation, form=form)
    system_message = (
        "You review an answer that another model gave to the request that follows, "
        "and correct it where it is wrong. You check that model's work and do not "
        "answer from scratch.\n\n"
        "The instructions the other model was given, which a correction follows "
        f"too:\n\n{rules}\n\n{_REVIEW}"
    )
    return with_user_instructions(system_message, instructions, subject="projection")


def window_request(
    window: Window, *, system_message: str, units: Mapping[str, Unit]
) -> PromptPair:
    """Write the messages of a window's projector request.

    Parameters
    ----------
    window
        The window.
    system_message
        The projector's instructions, from `projector_instructions`, the same for
        every window of a run.
    units
        Every unit, page furniture included, by ID.

    Returns
    -------
    PromptPair
        The instructions, and the window's text: ``Projection window <window id>.``,
        then the schema node the window fills, its heading path, which part it is
        when its entry's units are cut into parts, its context and its units, one
        JSON line each, a unit's line giving its node when it differs from the
        window's. A list with nothing in it says ``none``.
    """

    context = [_unit_line(units[unit_id], node=None) for unit_id in window.context]
    lines = [
        _unit_line(units[unit_id], node=window.nodes.get(unit_id))
        for unit_id in window.units
    ]
    part = ""
    if window.chunks > 1:
        part = (
            f"The units that fill the node are cut into {window.chunks} windows in "
            f"reading order, and this is window {window.chunk}. Other requests fill "
            "the others.\n"
        )
    return PromptPair(
        system_message=system_message,
        user_message=(
            f"Projection window {window.id}.\n"
            f"The schema node to fill: {json_line(window.path)}\n"
            f"The section's heading path: {json_line(list(window.heading_path))}\n"
            f"{part}"
            "The window's context, the headings above its units and those of the "
            "records around it, then the page furniture printed on its pages, one "
            "per line:\n"
            + ("\n".join(context) or "none")
            + "\nThe window's units in reading order, one per line:\n"
            + ("\n".join(lines) or "none")
        ),
    )
