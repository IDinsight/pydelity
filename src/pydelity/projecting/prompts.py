"""Projection's prompts, and the answer form the model fills.

A projector request asks the model to fill the domain schema from its root with one
window of the document. Its instructions end with the answer form and the name of its
citation property, so they are the same for every window of a run. Its text starts
``Projection window <window id>.``, says which window of its section it is when the
section is cut into several, and gives its context (the headings above its first unit
that it does not hold, then the page furniture printed on its pages) and its units in
reading order. Each heading and unit is one line of JSON, as in the domain schema's
evidence pack, with ``place`` on each list entry, table row and cell, its printed text
with its styled stretches, each cell's fill, the fill of the box it sits in as
``container_fill``, and a figure's description. A formula's LaTeX is left out. A unit of
page furniture is a line like any other, with the role ``artifact``. A unit's line gives
the schema node its content goes at as ``node``, unless that is the root. A verifier
request's instructions hold the projector's, answer form included, and its text is the
window's text, then the answer to review with the checks it still fails. When
``document.json`` was made with the ``styles`` setting off, the lines give no stretches
or fills, and the instructions say nothing of styles or fills.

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
from pydelity.assembling.schemas import Text, Unit, UnitCell, UnitField
from pydelity.projecting.places import Window
from pydelity.proposing.validators import POSITION_KEY, node_types, schema_nodes
from pydelity.styles import stretches
from pydelity.utils.prompts import PromptPair
from pydelity.verifying.prompts import json_line, with_user_instructions

# A schema node: a JSON object of a domain schema.
type _Node = Mapping[str, JsonValue]

# What an answer holds, and how it fits with the other windows' answers.
_ANSWER = """\
The answer. Set value to the root object of the answer form, filled from the window. \
Put each unit's content at the schema node its line gives, or at the root when it \
gives none, inside the records it belongs to, and give each object that holds it. In \
an item of an array whose items are told apart by their key fields, give those fields \
too. Give nothing from outside the window and its context. The context's headings are \
those above the window's first unit. When the window continues a record that an \
earlier window holds, such as a long section cut in two, give that record again with \
its key fields and cite its heading from the context. The page furniture printed on \
the window's pages may give a field of the window's content its value and citation. \
When a heading unit's node lies inside a list or table and the form gives the object \
that holds that list or table a field for the heading, copy or quote the heading in \
that field and in no item of the list. Make no item only to hold it. Set value to \
null when nothing in the window fills the schema. Other requests fill the document's \
other windows, and code merges the answers, matching items by their key fields or by \
the places they cite. So give key fields exactly as the document prints them."""

# How the answer's checks are described to the model.
_CHECKED = (
    "Code checks your answer against the answer form and the document's text, and "
    "you will be told what the checks found if one fails."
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
listing the places its own values come from. Every object other than the root cites \
at least one place. Code matches an item of an array whose items are told apart by \
the places they cite with the same item in other answers by those places, so cite \
the place that holds the whole record, such as its heading, table row, list entry or \
unit, along with any others."""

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
request gives one window: the units of one top-level section of the document, or of \
the text before the first heading, or a cut of them when they are too long for one \
request. Its first line names it. Then come which window of its section it is when \
the section is cut, its context, and its units in reading order. The context is the \
headings above the window's first unit that it does not hold, from the top level of \
the outline down, and the page furniture printed on the window's pages. Each heading \
and unit is one line of JSON, with its ID, kind, role, label and page indexes (from \
0), the ID of the box it sits in and of the heading of the section it sits under when \
it has them, and its content: its printed text, a list's entries, a table's rows of \
cells, a figure's description and the text printed in it, or a form field's prompt, \
value and options."""

# What the window's request holds, after what its lines give about styles and fills.
_EVIDENCE_NODES = """\
A unit's line gives the JSON Pointer of the schema node its content goes at as \
"node", unless that is the root. A line whose role is "artifact" is page furniture, \
such as a running header, footer, page tab or page number, which may be among the \
window's units or in its context. Other steps read these lines from the PDF, and they \
are all you have of it."""

# What the window's lines give about styles and fills, while they give them.
_EVIDENCE_STYLES = """\
A text printed with styles also has its styled stretches, under styles, or \
prompt_styles, value_styles or option_styles for a form field (one entry per option, \
null for an option with none): each stretch's characters as text and only the styles \
it has, from bold, italic, underline, strikethrough, and color as #rrggbb. A table \
cell printed on a colored background also has that color as fill, and a unit in a box \
printed on one has the box's color as container_fill, as #rrggbb."""

# How the answer fills the form, after the sentence that says where values come from.
_FILLING = """\
When the window does not give a field's value, leave the field out, even when the \
answer form marks it required. Code completes each record from the other windows' \
answers. The exception is an item of an array whose items are told apart by the \
places they cite, when every place it cites is in the window's units and none is in \
its context. No other window's answer completes such an item, so give it every field \
the answer form marks required, such as the heading it falls under, copied or quoted \
as printed. Always give the key fields of each item of an array whose items are told \
apart by their key fields. Never guess or make up a value. Follow each node's \
description and enum. Give each piece of the window's content once, in the most \
specific place the schema has for it."""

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
Your correction is checked by code too, and you will be told what the checks found \
if one fails."""

# How a style or fill gives a field's value.
_STYLES = """\
Styles and fills. The styles and fills the lines give are printed too. When one \
carries a meaning that the text does not state, such as a category, a level or \
emphasis, it gives the value of a field that holds that meaning, as the field's \
description says: a boolean, a string with the color as #rrggbb, or a value the \
document prints for it, such as the label a legend gives a color. Cite the place \
whose style or fill gives the value. A copy or quote gives only printed text, never \
a style or fill."""

# How a table's rows are given, cell by cell.
_TABLE_ROWS = """\
Table rows. Where the answer form gives a table row as a list of cells, give one \
cell for every column of the table, left to right, so that each value sits under its \
own column headers. An empty cell is null, never left out. A cell whose col_span or \
row_span is more than 1 is given once on the window's line, in its first row and \
column. Repeat it in every column and row it covers, in header rows and body rows \
alike. A row whose only cell spans the whole table, such as a group label, stays one \
cell."""

# How strings copied word for word are given.
_VERBATIM = """\
Text copied word for word. Where the answer form offers a copy or a quote, the value \
is the document's text, word for word. Give {"copy": "<place>"} when the value is \
the whole printed text of a place that prints one text, such as a list entry, a cell \
or a unit with one text. Otherwise give {"quote": "<text>", "from": ["<place>", \
...]}, with the text exactly as the places print it. A quote may run across places in \
reading order. Code compares a quote with its places' text leaving out spaces, line \
breaks and the list markers that start lines, and nothing else. A quote of a list \
entry may keep the marker that starts it, leave it out, or be the marker alone. When \
an array of strings is filled from a place whose lines start with list markers, such \
as a table cell that holds a bulleted list, give each of those lines as its own \
quote, without its marker, and never the whole place as one string. Never fix \
spelling, case or punctuation, and never shorten or summarize. A figure's \
description says what the figure shows and is not printed text. It may fill a field \
that describes the figure, but it is never copied or quoted."""

# The version of projection's prompts, which answers' fingerprints cover.
PROMPT_VERSION = 1


def _cell(cell: UnitCell, *, place: str, styles: bool) -> dict[str, object]:
    """Give a table cell's content for its unit's line.

    Parameters
    ----------
    cell
        The cell.
    place
        The cell's place, ``<unit id>/r<row>/c<cell>``.
    styles
        Whether to give the cell's styled stretches and fill.

    Returns
    -------
    dict[str, object]
        The cell's place, its printed text, or ``None`` when it is empty, its styled
        stretches when asked for and it has any, its spans, and its fill when asked
        for and it has one.
    """

    content: dict[str, object] = {
        "place": place,
        "text": None if cell.text is None else cell.text.text,
        **_stretches(cell.text, key="styles", styles=styles),
        "col_span": cell.col_span,
        "row_span": cell.row_span,
    }
    if styles and cell.fill is not None:
        content["fill"] = cell.fill
    return content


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


def _content(unit: Unit, *, styles: bool) -> dict[str, object]:
    """Give a unit's content for its line, leaving out what it does not hold.

    Parameters
    ----------
    unit
        The unit.
    styles
        Whether to give the styled stretches of its printed texts and the fills of
        its cells.

    Returns
    -------
    dict[str, object]
        The text of a text, code or formula unit, a list's entries, a table's rows of
        cells, a figure's description and the text printed in it, or a field's
        prompt, value, options and check mark. Each entry, row and cell gives its
        place. When asked for, each printed text gives its styled stretches when it
        has any, and each cell its fill when it has one.
    """

    content: dict[str, object] = {}
    if unit.text is not None:
        content["text"] = unit.text.text
        content |= _stretches(unit.text, key="styles", styles=styles)
    if unit.entries is not None:
        content["entries"] = [
            {
                "place": entry.id,
                "level": entry.level,
                "marker": entry.marker,
                "text": entry.text.text,
                **_stretches(entry.text, key="styles", styles=styles),
            }
            for entry in unit.entries
        ]
    if unit.table is not None:
        content["header_rows"] = unit.table.header_rows
        content["rows"] = [
            {
                "place": f"{unit.id}/r{row_index}",
                "cells": [
                    _cell(
                        cell,
                        place=f"{unit.id}/r{row_index}/c{cell_index}",
                        styles=styles,
                    )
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
            content |= _stretches(unit.figure.text, key="styles", styles=styles)
    if unit.field is not None:
        content |= _field_content(unit.field, styles=styles)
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


def _field_content(field: UnitField, *, styles: bool) -> dict[str, object]:
    """Give a form field's content for its unit's line, leaving out what is empty.

    Parameters
    ----------
    field
        The field.
    styles
        Whether to give the styled stretches of its prompt, value and options.

    Returns
    -------
    dict[str, object]
        The printed prompt, the value, the options of a choice field, and whether a
        checkbox or radio button is marked, each only when the field has it, and the
        styled stretches of each text that has any when asked for. The options'
        stretches are one entry per option, ``None`` for an option with no style.
    """

    content: dict[str, object] = {}
    if field.prompt is not None:
        content["prompt"] = field.prompt.text
        content |= _stretches(field.prompt, key="prompt_styles", styles=styles)
    if field.value is not None:
        content["value"] = field.value.text
        content |= _stretches(field.value, key="value_styles", styles=styles)
    if field.options:
        content["options"] = [option.text for option in field.options]
        if styles and any(option.styles for option in field.options):
            content["option_styles"] = [
                stretches(option.text, runs=option.styles) if option.styles else None
                for option in field.options
            ]
    if field.checked is not None:
        content["checked"] = field.checked
    return content


def _filling(*, styles: bool) -> str:
    """Write how the answer fills the form.

    Parameters
    ----------
    styles
        Whether the lines give styles and fills, which values may then come from.

    Returns
    -------
    str
        Where values come from, then the rest of how the answer fills the form.
    """

    source = "the window's printed text"
    if styles:
        source += ", or from the styles and fills printed with it"
    return (
        f"Filling. Take every value from {source}, and fill every field the window "
        f"gives a value for. {_FILLING}"
    )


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


def _unit_line(
    unit: Unit, *, fills: Mapping[str, str], node: str | None, styles: bool
) -> str:
    """Write a unit's line of a window's request.

    Parameters
    ----------
    unit
        The unit.
    fills
        The fill of each box that has one, by the box's ID.
    node
        The JSON Pointer of the schema node the unit's content goes at, or ``None``
        for the root and for a line of the context.
    styles
        Whether to give the styled stretches of its printed texts and the fills of
        its cells and of its box.

    Returns
    -------
    str
        The unit's ID, kind, role, label and pages, then the box it sits in and, when
        asked for, that box's fill, the section it sits under, the units it captions
        and its node when it has them, then its content: its printed text, with its
        styled stretches and fills when asked for, and a figure's description.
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
        if styles and unit.container in fills:
            line["container_fill"] = fills[unit.container]
    if unit.section_path:
        line["section"] = unit.section_path[-1]
    if unit.caption_of is not None:
        line["caption_of"] = unit.caption_of
    if node is not None:
        line["node"] = node
    return json_line(line | _content(unit, styles=styles))


def _stretches(text: Text | None, *, key: str, styles: bool) -> dict[str, object]:
    """Give a printed text's styled stretches under a key, for a unit's line.

    Parameters
    ----------
    text
        The text, or ``None`` when there is none.
    key
        The line's key for the stretches, such as ``styles`` or ``prompt_styles``.
    styles
        Whether styles are asked for.

    Returns
    -------
    dict[str, object]
        The text's stretches from `stretches` under ``key``, or nothing when styles
        are not asked for or the text has none.
    """

    if not styles or text is None or not text.styles:
        return {}
    return {key: stretches(text.text, runs=text.styles)}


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
    instructions: str | None,
    *,
    citation: str,
    form: Mapping[str, JsonValue],
    styles: bool,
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
    styles
        Whether the windows' lines give styles and fills, which the instructions
        then describe and let values come from.

    Returns
    -------
    str
        The task, what the request holds, the places, how the answer fills the form,
        takes values from styles and fills when the lines give them, cites places,
        copies text and gives table rows, then the answer form as one line of JSON,
        and the user's instructions when set.
    """

    evidence = f"{_EVIDENCE} {_EVIDENCE_NODES}"
    styled = ""
    if styles:
        evidence = f"{_EVIDENCE} {_EVIDENCE_STYLES} {_EVIDENCE_NODES}"
        styled = f"{_STYLES}\n\n"
    system_message = (
        "You fill a JSON Schema with the content of one part of a document, a PDF. "
        "The schema describes the document's records and fields. A part, called a "
        "window, is the units of text, lists, tables, figures and form fields of one "
        "section of the document, in reading order. You copy the document's content "
        "into the schema, from its root, and say where each value comes from. You "
        "never change the schema.\n\n"
        f"{evidence}\n\n"
        f"{_PLACES}\n\n"
        f"{_ANSWER}\n\n"
        f"{_filling(styles=styles)}\n\n"
        f"{styled}"
        f"{_CITING}\n\n"
        f"{_VERBATIM}\n\n"
        f"{_TABLE_ROWS}\n\n"
        f"{_CHECKED}\n\n"
        "The answer form, as one line of JSON. Its citation property is "
        f"{json_line(citation)}.\n{json_line(form)}"
    )
    return with_user_instructions(system_message, instructions, subject="projection")


def verifier_instructions(
    instructions: str | None,
    *,
    citation: str,
    form: Mapping[str, JsonValue],
    styles: bool,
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
    styles
        Whether the windows' lines give styles and fills.

    Returns
    -------
    str
        The task, the projector's instructions without the user's, answer form
        included, how to review, and the user's instructions when set.
    """

    rules = projector_instructions(None, citation=citation, form=form, styles=styles)
    system_message = (
        "You review an answer that another model gave to the request that follows, "
        "and correct it where it is wrong. You check that model's work and do not "
        "answer from scratch.\n\n"
        "The instructions the other model was given, which a correction follows "
        f"too:\n\n{rules}\n\n{_REVIEW}"
    )
    return with_user_instructions(system_message, instructions, subject="projection")


def window_request(
    window: Window,
    *,
    fills: Mapping[str, str],
    styles: bool,
    system_message: str,
    units: Mapping[str, Unit],
) -> PromptPair:
    """Write the messages of a window's projector request.

    Parameters
    ----------
    window
        The window.
    fills
        The fill of each box that has one, by the box's ID.
    styles
        Whether the lines give the styled stretches of printed texts and the fills
        of cells and boxes.
    system_message
        The projector's instructions, from `projector_instructions`, the same for
        every window of a run.
    units
        Every unit, page furniture included, by ID.

    Returns
    -------
    PromptPair
        The instructions, and the window's text: ``Projection window <window id>.``,
        which window of its section it is when the section is cut, its context and
        its units, one JSON line each, a unit's line giving its node unless that is
        the root. A list with nothing in it says ``none``.
    """

    context = [
        _unit_line(units[unit_id], fills=fills, node=None, styles=styles)
        for unit_id in window.context
    ]
    lines = [
        _unit_line(
            units[unit_id], fills=fills, node=window.nodes.get(unit_id), styles=styles
        )
        for unit_id in window.units
    ]
    part = ""
    if window.chunks > 1:
        part = (
            f"Its section is cut into {window.chunks} windows in reading order, and "
            f"this is window {window.chunk}. Other requests fill the others.\n"
        )
    return PromptPair(
        system_message=system_message,
        user_message=(
            f"Projection window {window.id}.\n"
            f"{part}"
            "The window's context, the headings above its first unit, then the page "
            "furniture printed on its pages, one per line:\n"
            + ("\n".join(context) or "none")
            + "\nThe window's units in reading order, one per line:\n"
            + ("\n".join(lines) or "none")
        ),
    )
