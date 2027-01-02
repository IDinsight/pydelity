"""Projection's prompts, and the answer form the model fills.

A projector request asks the model to fill the domain schema from its root with one
window of the document. Its instructions end with the answer form and the name of its
citation property, so they are the same for every window of a run. Its text starts
``Projection window <window id>.``, says which window of its section it is when the
section is cut into several, and gives its context (the headings above its first unit
that it does not hold, then the page furniture printed on its pages) and its units in
reading order. Each heading and unit is one line of JSON, as in the domain schema's
evidence pack, with ``place`` on each list entry, table row and cell, its printed text
with its styled stretches, each cell's fill, the physical paths of the pieces
and a figure's description. A formula's LaTeX is left out. A unit of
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
  or ``additionalProperties``, ``anyOf`` choices and ``$defs`` entries included.
  When a record and a copied string are both possible, only the record
  needs its properties and citations. The citation property is ``$cites``,
  or the first of ``$cites2``, ``$cites3`` and so on the schema does not name.
- Each string copied word for word (a node with ``"x-verbatim": true``) becomes a
  choice of ``{"copy": "<place>"}``, whose value is that place's printed text, or
  ``{"quote": "<text>", "from": ["<place>", ...]}`` for part of the places' text. The
  node's other types, such as ``null``, stay. An ``enum`` on such a node applies to
  the text the copy or quote gives, so its values are written in the node's
  ``description``. Choices and references constraining that text are described
  there too. When overlapping declarations constrain the same child, a copy
  or quote can satisfy its string constraints. Ordinary uses of a shared
  definition retain their plain form.
- Each array with ``x-key`` gets a sentence in its ``description`` that names the
  fields its items are told apart by, or says that they are told apart by the places
  they cite.
- Every annotation whose name starts with ``x-`` is removed. Other references,
  definitions and choices stay in the form, including recursive references.
"""

# Standard Library
import copy

from collections.abc import Mapping
from itertools import product

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.evidence import CONTEXT_RULES, Evidence
from pydelity.projecting.places import Window
from pydelity.proposing.validators import (
    POSITION_KEY,
    escape,
    node_types,
    ref_pointer,
    schema_nodes,
)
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
Citations. List the places supplying each object's own values in the form's citation \
property. Each non-root object cites at least one. For array items matched by \
citation across answers, also cite the whole record's place, such as its heading, \
table row, list entry or unit.

For ambiguous pairings or multiple states, use the form's optional attribution \
array on the object holding the value. Set pointer to the JSON Pointer \
from that object to its own non-null scalar or indexed scalar array element, never \
inside another object, copy or quote. Give the specific visible place, never a whole \
row or table. For a mark or fragment, give just its exact text and zero-based \
occurrence among matches of that text in that place. Use checked only for structured \
field states, including false. For a picture give its figure place and linked cell \
when the association is unclear. Cite only visible endpoints. Omit qualifiers when \
the place suffices.

For a printed mark, give its boolean an entry only if the whole mark is one \
symbol in the place's own text, including any combining marks. Do this for each \
such mark mixed with words, even for false or when quoting the words. A direct \
citation suffices for one unambiguous standalone mark. Keep the boolean and \
citation but omit the entry for letters, digits, multi-symbol marks, separate \
list markers, punctuation joined to words or digits, and signs, separators or \
units beside numbers, even across spaces."""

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
cell or box on a colored background gives that color as fill in #rrggbb. Use \
the fill of the innermost holder on the cited pages only when those fills agree. \
Never use an outer box's color for an unfilled holder."""

# How the answer fills the form, after the sentence that says where values come from.
_FILLING = """\
When the window does not give a field's value, leave the field out, even when the \
answer form marks it required. Code completes each record from the other windows' \
answers. The exception is an item of an array whose items are told apart by the \
places they cite, when every place it cites is in the window's units and none is in \
its context. No other window's answer completes such an item, so give it every field \
the answer form marks required, such as the heading it falls under, copied or quoted \
as printed. Always give the key fields of each item of an array whose items are told \
apart by their key fields. Never guess a value. Follow each node's description and \
enum. Give each detail once in the most specific field the schema offers. Keep \
printed measurement units with their prompts, even in running text or beside a \
blank, unless the schema gives units a separate field."""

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

# The only quote allowed to follow a sequence outside ordinary place order.
_READING: dict[str, JsonValue] = {
    "type": "object",
    "properties": {
        "reading": {
            "type": "object",
            "properties": {
                "table": {"type": "string"},
                "ordinal": {"type": "integer", "minimum": 0},
            },
            "required": ["table", "ordinal"],
            "additionalProperties": False,
        },
        "quote": {
            "type": "string",
            "description": "The complete reading with its separators.",
        },
        "from": {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 1,
            "description": "Its contributing cells once each in first-use order.",
        },
    },
    "required": ["reading", "quote", "from"],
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
answer says or which sources it links to each value. Set corrected to null only \
when you cannot correct the answer.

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

_SUPPORTS: dict[str, JsonValue] = {
    "type": "array",
    "description": "Optional attribution of individual values in this object.",
    "items": {
        "type": "object",
        "properties": {
            "pointer": {"type": "string"},
            "place": {"type": "string"},
            "text": {"type": "string", "minLength": 1},
            "occurrence": {"type": "integer", "minimum": 0},
            "checked": {"type": "boolean"},
            "cell": {"type": "string"},
        },
        "required": ["pointer", "place"],
        "additionalProperties": False,
        "dependentRequired": {"text": ["occurrence"], "occurrence": ["text"]},
    },
}


# How a table's rows are given, cell by cell.
_TABLE_ROWS = """\
Table rows. Where the answer form gives a table row as a list of cells, give one \
cell for every column of the table, left to right, so that each value sits under its \
own column headers. An empty cell is null, never left out. A cell whose col_span or \
row_span is more than 1 is given once on the window's line, in its first row and \
column. Repeat its text in each covered position, including headers. Cite each \
picture itself and its single source cell on the picture or enclosing cell record. \
Keep the picture once, even if its node is elsewhere. A row whose only cell \
spans the whole table, such as a group label, stays one cell."""

# How strings copied word for word are given.
_VERBATIM = """\
Text copied word for word. Where the answer form offers a copy or a quote, the value \
is the document's text, word for word. Give {"copy": "<place>"} when the value is \
the whole printed text of a place that prints one text, such as a list entry, a cell \
or a unit with one text. Otherwise give {"quote": "<text>", "from": ["<place>", \
...]}, with the text exactly as the places print it. A quote may run across places in \
reading order. Citing a row and one of its cells still gives that cell's text \
only once. Spaces and line breaks may differ. For a cited list entry, you may \
quote its marker alone, keep it with the text or leave it out. Only the separate \
marker of that entry is optional. Never add a sign, check mark or number. When \
filling an array of strings from a list or bulleted lines in a table cell, give \
each entry or line as its own quote. Keep symbols printed in the text. Never fix \
spelling, case or punctuation, and never shorten or summarize. A figure's \
description says what the figure shows and is not printed text. It may fill a field \
that describes the figure, but it is never copied or quoted.

For a crossing reading only, give {"reading": {"table": "<unit ID>", "ordinal": 0}, \
"quote": "<complete reading>", "from": ["<cell place>", ...]}. Use its listed \
zero-based ordinal and exact text including separators. Give every contributing \
cell once in first-use order, even when the writing returns to a cell. Never join \
other fragments this way or include the surrounding options in the answer."""

# The version of projection's prompts, which answers' fingerprints cover.
PROMPT_VERSION = 1


def _cite(node: dict[str, JsonValue], *, name: str, support: str) -> None:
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
        support: copy.deepcopy(_SUPPORTS),
        **(properties if isinstance(properties, dict) else {}),
    }
    node["required"] = [name, *(required if isinstance(required, list) else [])]


def _copy_form(
    node: dict[str, JsonValue], *, copies: Mapping[str, bool], name: str, path: str
) -> None:
    """Keep the rules for a record separate from the forms for copied text.

    A copy or quote is an object only in the answer. The referenced or
    alternative form checks its structure. A cited record can itself have
    fields called ``copy`` or ``quote`` and still needs its own properties.
    """

    if "type" in node and "string" not in node_types(node):
        return

    fields = ("properties", "required", "additionalProperties")
    record = object_node(node)
    properties = {key: node.pop(key) for key in fields if key in node}
    if verbatim_node(node):
        _verbatim(node)
        return

    # Keep the declaration offering a copy in force for the wrapper.
    # Apply the other constraints to the resolved text and retain them
    # in the form for any ordinary record at the same location.
    ref = node.get("$ref")
    other = "anyOf" if isinstance(ref, str) and ref_pointer(ref) in copies else "$ref"
    keys = ("enum", other) if record else ("type", "enum", other)
    ordinary = properties if record else {}
    if copies[path]:
        ordinary.update({key: node[key] for key in keys if key in node})
    _text_constraints(keys=keys, node=node)

    if ordinary:
        node["if"] = {
            "type": "object",
            "not": {"required": [name]},
            "anyOf": [{"required": ["copy"]}, {"required": ["quote", "from"]}],
        }
        node["else"] = ordinary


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


def _fields(node: _Node, *, path: str) -> dict[str | None, str]:
    """Index the direct children of a container, using None for array items."""

    children: dict[str | None, str] = {}
    props = node.get("properties")
    if isinstance(props, dict):
        for name, child in props.items():
            if isinstance(child, dict):
                children[name] = f"{path}/properties/{escape(name)}"
    if isinstance(node.get("items"), dict):
        children[None] = f"{path}/items"
    return children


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


def _linked(path: str, *, nodes: Mapping[str, _Node]) -> set[str]:
    """Follow references and choices without descending into a child value."""

    found: set[str] = set()
    pending = [path]
    while pending:
        current = pending.pop()
        if current in found or current not in nodes:
            continue
        found.add(current)
        node = nodes[current]
        ref = node.get("$ref")
        if isinstance(ref, str):
            pending.append(ref_pointer(ref))
        choices = node.get("anyOf")
        if isinstance(choices, list):
            pending.extend(f"{current}/anyOf/{i}" for i in range(len(choices)))
    return found


def _property_name(schema: _Node, *, base: str) -> str:
    """Choose a metadata name absent from every object in the schema."""

    names = set()
    for _, node in schema_nodes(schema):
        properties = node.get("properties")
        if isinstance(properties, Mapping):
            names.update(properties)
    name, number = base, 1
    while name in names:
        number += 1
        name = f"{base}{number}"
    return name


def _shared_form(node: dict[str, JsonValue]) -> None:
    """Keep this field's ordinary form when the other declaration is absent."""

    if "type" in node and "string" not in node_types(node):
        return
    ordinary = node.copy()
    node.clear()
    node["anyOf"] = [
        ordinary,
        {
            "description": "Only when another applicable declaration requires a copy "
            "or quote, give it here. Its text must satisfy the first choice.",
            "type": "object",
            "anyOf": [{"required": ["copy"]}, {"required": ["quote", "from"]}],
        },
    ]


def _text_constraints(node: dict[str, JsonValue], *, keys: tuple[str, ...]) -> None:
    """Keep constraints on the resolved value off the copy and quote objects."""

    constraints = {key: copy.deepcopy(node.pop(key)) for key in keys if key in node}
    if not constraints:
        return
    for _, part in schema_nodes(constraints):
        if isinstance(part, dict):
            for key in [key for key in part if key.startswith("x-")]:
                del part[key]
    _describe(
        node=node, sentence=f"The resolved value must satisfy {json_line(constraints)}."
    )


def _verbatim(node: dict[str, JsonValue]) -> None:
    """Turn a string copied word for word into a choice of a copy or a quote.

    Parameters
    ----------
    node
        A node with ``"x-verbatim": true`` whose ``type`` includes ``string``,
        changed in place. Its other types stay as a separate choice. Its ``enum`` is
        written in its ``description``.
    """

    _text_constraints(keys=("$ref", "anyOf"), node=node)
    others = [name for name in node_types(node) if name != "string"]
    choices: list[JsonValue] = [
        copy.deepcopy(_COPY),
        copy.deepcopy(_QUOTE),
        copy.deepcopy(_READING),
    ]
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
    ['$cites', '$supports', 'name']
    >>> [choice.get("required") for choice in form["properties"]["name"]["anyOf"]]
    [['copy'], ['quote', 'from'], ['reading', 'quote', 'from'], None]
    >>> "anyOf" in schema["properties"]["name"]
    False
    """

    form = copy.deepcopy(dict(schema))
    name = citation_property(schema)
    support = support_property(schema)
    copies, shared = copy_form_paths(schema)
    for pointer, node in schema_nodes(form):
        if not isinstance(node, dict):
            continue
        if object_node(node):
            _cite(node, name=name, support=support)
        if pointer in copies:
            _copy_form(copies=copies, name=name, node=node, path=pointer)
        sentence = _key_sentence(node["x-key"]) if "x-key" in node else None
        if sentence is not None:
            _describe(node, sentence)
        for key in [key for key in node if key.startswith("x-")]:
            del node[key]
        if pointer in shared:
            _shared_form(node)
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

    return _property_name(schema, base=_CITATION_PROPERTY)


def copy_form_paths(schema: _Node) -> tuple[dict[str, bool], set[str]]:
    """Find copy forms and child constraints that can apply alongside one.

    Each copy path maps to whether its declarations include a record.
    The second result holds paths that can share a child's copy form.

    A reference, the local declaration and a selected choice all apply at
    once. Two different alternatives of the same choice need not agree.
    Compare children across declarations that can apply together, following
    matching properties and array items through any further choices.

    Parameters
    ----------
    schema
        The domain schema.

    Returns
    -------
    tuple[dict[str, bool], set[str]]
        Each copy path, with whether its declarations include a record, and the paths
        that can share a child's copy form.
    """

    nodes = dict(schema_nodes(schema))
    copies = {path for path, node in nodes.items() if verbatim_node(node)}
    if not copies:
        return {}, set()
    fields = {path: _fields(node=node, path=path) for path, node in nodes.items()}
    declarations = {path: _linked(nodes=nodes, path=path) for path in nodes}
    copies = {path for path, group in declarations.items() if group & copies}

    pending: list[tuple[str, str]] = []
    for path, group in declarations.items():
        pending.extend((path, other) for other in group if other != path)
        ref = nodes[path].get("$ref")
        if isinstance(ref, str) and "anyOf" in nodes[path]:
            targets = declarations.get(ref_pointer(ref), set())
            pending.extend(product(targets, group - targets - {path}))

    shared: set[str] = set()
    seen: set[tuple[str, str]] = set()
    while pending:
        first, second = pending.pop()
        if (first, second) in seen or first == second:
            continue
        seen.add((first, second))
        for name in fields[first].keys() & fields[second].keys():
            left, right = fields[first][name], fields[second][name]
            if left in copies or right in copies:
                shared.update({left, right} - copies)
            pending.extend(product(declarations[left], declarations[right]))
    records = {path for path, node in nodes.items() if object_node(node)}
    return {path: not declarations[path].isdisjoint(records) for path in copies}, shared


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
        f"{CONTEXT_RULES}\n\n"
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


def support_property(schema: _Node) -> str:
    """Name the optional attribution list without shadowing a user property."""

    return _property_name(schema, base="$supports")


def verbatim_node(node: _Node) -> bool:
    """Tell whether this node explicitly requires a copy or quote for strings.

    Parameters
    ----------
    node
        The schema node.

    Returns
    -------
    bool
        Whether the node has ``x-verbatim`` and allows a string.
    """

    return node.get("x-verbatim") is True and "string" in node_types(node)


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
    evidence: Evidence,
    system_message: str,
) -> PromptPair:
    """Send full unit lines and only their boxes and ancestors."""

    units = evidence.units
    context = [evidence.line(units[key], places=True) for key in window.context]
    lines = [
        evidence.line(units[key], node=window.nodes.get(key), places=True)
        for key in window.units
    ]
    metadata = evidence.metadata((*window.context, *window.units))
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
            f"{part}Boxes and additional picture ancestry, metadata only.\n"
            + ("\n".join(metadata) or "none")
            + "\n"
            "The window's context, the headings above its first unit, then the page "
            "furniture printed on its pages, one per line:\n"
            + ("\n".join(context) or "none")
            + "\nThe window's units in reading order, one per line:\n"
            + ("\n".join(lines) or "none")
        ),
    )
