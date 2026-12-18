"""The domain schema's prompts, and the evidence pack they carry.

The evidence pack is one text made by code from ``document.json``. It lists the
document's outline, one section per line, then its boxes, then every unit of the
reading flow in reading order, then the page furniture outside the reading flow. Each
line is one JSON object. A box's line gives its ID, the box it sits in, its label,
pages and fill. A unit's line gives its ID, kind, role, label, pages, the box it sits
in, the outline section it sits under and its content, with the styled stretches of
each printed text and the fill of each table cell. Every text is the text as printed:
the pack holds no plain versions, translations, places on the page, sources, answers
or checks. When ``document.json`` was made with the ``styles`` setting off, the lines
give no stretches or fills, and no instructions mention styles or fills.

The pack also lists every printed text it holds, which the ``enums`` check compares
enum values with, and its SHA-256, which identifies the part of ``document.json`` the
domain schema depends on.

The proposal request carries the whole PDF, then one text: ``Domain schema
proposal.``, then the evidence pack. Its instructions say what the evidence is, how the
schema is made and what the answer holds, then give the user's instructions for the
domain schema. The answer is a JSON Schema for the document's content and three kinds
of entry that say where the content goes in it: each section of the outline, the text
before the first heading, and each unit or box whose content fills a different place
from its section. An entry gives the JSON Pointer of the schema node it fills, or, for
a section or the text before the first heading, a reason to leave it out. The
instructions ask for keys whose values the document prints, or for the position form,
and for an entry that reaches every record type. They ask for a field per language for
content printed in more than one language, and for a field outside a list's or table's
items for the heading printed above it. No prompt names a language as the
document's, a document type or a writing direction. Property names and descriptions
are in English unless the user's instructions ask for another language.

The mapping request, for a schema the user gave or edited, carries the PDF, then
``Domain schema mapping.``, the evidence pack and the schema as one line of JSON. Its
answer gives the same three kinds of entry for that schema, and never changes the
schema.

A verifier request carries the PDF and the text of the answer's request, then the
answer and the checks it still fails. Its instructions are the proposer's or the
mapper's, without the user's, then how to review, then the user's instructions.

Each request has a text form, sent with no PDF when the request with the PDF is too
long for the model's context window. Its text is the same, and its instructions say
that the document comes only as the evidence pack's lines in place of the sentences
about the PDF.
"""

# Standard Library
import hashlib

from collections.abc import Mapping
from dataclasses import dataclass

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.chains import unit_texts
from pydelity.assembling.prompts import unit_line
from pydelity.assembling.schemas import DocumentContainer, DocumentFile, Outline, Unit
from pydelity.proposing.validators import ACCEPTED_KEYWORDS, OTHER_TEXT_SCHEMA
from pydelity.utils.prompts import PromptPair
from pydelity.utils.visibility import VISIBLE_PAGE
from pydelity.verifying.prompts import json_line, with_user_instructions

# What each line of the evidence pack holds.
_PACK_FIELDS = """\
A section of the outline comes with the ID of its heading unit, its parent's ID or \
null at the top level, and its printed heading. A box (a bordered or shaded area of \
a page, which can run across pages) comes with its ID, the ID of the box it sits in \
when it has one, its label and its page indexes (from 0). A unit comes with its ID, \
kind, role, label and page indexes, the ID of the box it sits in and of the section \
it sits under when it has them, and its content as printed: its text, a list's \
entries, a table's rows of cells, a figure's description and printed text, or a form \
field's prompt, value and options."""

# What the evidence pack's lines hold about styles and fills, while they give them.
_PACK_STYLES = """\
A text printed with styles also has its styled stretches, under styles, or \
prompt_styles, value_styles or option_styles for a form field (one entry per option, \
null for an option with none): each stretch's characters as text and only the styles \
it has, from bold, italic, underline, strikethrough, and color as #rrggbb. A box or \
table cell printed on a colored background also has that color as fill, as \
#rrggbb."""

# What the evidence pack lists, after the PDF.
_PACK_LINES = f"""\
{VISIBLE_PAGE}

The PDF comes first. The text after it lists, one per line as JSON, the document's \
outline, then its boxes, then its units in reading order, then the page furniture \
outside the reading flow, such as running headers and page numbers."""

# What the evidence pack lists in a request's text form, with no PDF.
_PACK_TEXT_LINES = """\
There is no PDF. The text lists, one per line as JSON, the document's outline, then \
its boxes, then its units in reading order, then the page furniture outside the \
reading flow, such as running headers and page numbers."""

# How the answer's checks are described to the model.
_CHECKED = (
    "Your answer is checked by code for consistency, and you will be told what the "
    "checks found if one fails."
)

# What the proposer's instructions say about styles and fills, while the pack gives
# them.
_STYLES = (
    "Styles and fills. The styles and fills the lines give are printed too. When one "
    "carries a meaning that the text does not state, such as a category, a level or "
    "emphasis, a field may hold it: a boolean, a string with the color as #rrggbb, or "
    "a value the document prints for it, such as the label a legend gives a color. "
    "Say in the field's description which style or fill it comes from. An enum still "
    "lists only values the document prints as text.\n\n"
)

# How an answer says where the document's content goes in the schema.
_ENTRIES = """\
Where the content goes. Give three kinds of entry, each with the JSON Pointer of the \
schema node that the content fills. A JSON Pointer names a schema node by the \
keywords and names that lead to it from the root: "" for the root, then \
"/properties/<name>", "/items", "/anyOf/<n>" or "/$defs/<name>" for each step, with \
"~" written "~0" and "/" written "~1" in a name, such as "/properties/grades/items".

Sections. In sections, give each section of the outline once, by the ID of its \
heading unit as the outline lists it. Set path to the node that the section's content \
fills, and reason to null, or set reason to why the section is left out of the \
schema, and path to null. Leave a section out only when it prints nothing worth \
keeping beyond its heading, such as a blank page for notes, or when the instructions \
ask to leave it out. Text that helps a reader find their way, such as a table of \
contents, is worth keeping.

The text before the first heading. The units in reading order that have no section \
and are not a section's heading are the text before the first heading, such as a \
cover, or all the document's text when the outline has no sections. Page furniture is \
never part of it. When there are any such units, set before_first_heading to a path \
and a null reason, or to a reason and a null path, as for a section. When there are \
none, set before_first_heading to null, even when some page furniture has no section.

Units and boxes. In parts, give each unit or box whose content fills a different \
place from its section, or from the text before the first heading, such as a table \
or a box without a heading of its own. Name it by its ID from the lines, give each ID \
once, and set path to the node it fills. A section's heading unit goes with its \
section and is never in parts.

Each unit goes where the most specific entry puts it: its own entry in parts; \
otherwise the entry of the innermost box that holds it and has an entry (a box holds \
the units in it and in every box inside it); otherwise its section's entry; or, for \
the text before the first heading, before_first_heading. A unit whose section is left \
out goes nowhere unless it or a box holding it has an entry. Page furniture follows \
the same rule, and furniture with no section goes where before_first_heading puts it, \
or nowhere when before_first_heading is null. Give an entry in parts only for a unit \
or box that would otherwise go to a different place."""

# How the verifier reviews an answer, after the instructions the answer was given.
_REVIEW = """\
How to review. Check the answer to review against what the request shows and the \
instructions above. When it follows them and nothing material is wrong, set passed \
to true, with no problems and corrected null. Otherwise set passed to false and list \
each problem: in ref, the ID of the section's heading unit, the ID of the unit or \
box, before_first_heading, or the JSON Pointer of the schema node it is about, as the \
request and the answer name them, or null when it is about none in particular; and a \
description that says what is wrong and where, so that a person can find it. Then set \
corrected to the whole answer again with every problem fixed, in the answer's format \
and following the same instructions. Start from the answer, fix what is wrong and \
keep what is right. List only problems that change what the answer says, not matters \
of taste. Set corrected to null only when you cannot correct the answer.

The checks the answer still fails come after it. Code runs them to test the answer's \
form and consistency, and a correction must pass them. Your correction is checked by \
code too, and you will be told what the checks found if one fails."""

# The version of the domain schema's prompts, which answers' fingerprints cover.
PROMPT_VERSION = 1


@dataclass(frozen=True)
class EvidencePack:
    """The text a domain schema request reads about the document.

    Attributes
    ----------
    printed
        Every printed text the pack holds, in the pack's order: the texts of units,
        list entries, table cells, figures and form fields, page furniture included.
        Figure descriptions and LaTeX are left out, since they are not printed.
    sha256
        ``sha256:`` and the hex digest of ``text`` encoded as UTF-8.
    styles
        Whether the lines give styled stretches and fills, and the instructions
        mention them, as ``document.json`` records the ``styles`` setting.
    text
        The outline, the boxes, the units in reading order and the page furniture
        outside the reading flow, one JSON line each, under a line that says what
        follows.
    """

    printed: tuple[str, ...]
    sha256: str
    styles: bool
    text: str


def _box_line(box: DocumentContainer, *, styles: bool) -> str:
    """Write a box's line of the evidence pack.

    Parameters
    ----------
    box
        The box.
    styles
        Whether to give its fill.

    Returns
    -------
    str
        The box's ID, the box it sits in when it has one, its label, its pages and
        its fill when asked for and it has one.
    """

    line: dict[str, object] = {"box": box.id}
    if box.container is not None:
        line["container"] = box.container
    line |= {"label": box.label, "pages": box.pages}
    if styles and box.fill is not None:
        line["fill"] = box.fill
    return json_line(line)


def _evidence(*, as_text: bool, mapping: bool, styles: bool) -> str:
    """Write what a request gets, for its instructions.

    Parameters
    ----------
    as_text
        Whether the request is the text form, sent with no PDF.
    mapping
        Whether the request is the mapping request, which also gets a schema.
    styles
        Whether the pack's lines give styled stretches and fills.

    Returns
    -------
    str
        The paragraph that says what the request holds and how far to trust it.
    """

    fields = f"{_PACK_FIELDS} {_PACK_STYLES}" if styles else _PACK_FIELDS
    lines = _PACK_TEXT_LINES if as_text else _PACK_LINES
    if mapping:
        trust = (
            "The document comes only as these lines."
            if as_text
            else ("The PDF overrides them.")
        )
        return (
            f"What you get. {lines} The domain schema follows them, as one line of "
            f"JSON. {fields} Other steps made the lines about the document, and they "
            f"can be wrong. {trust}"
        )
    trust = (
        "The document comes only as these lines."
        if as_text
        else (
            "The PDF overrides it, except that enum values and text to copy word for "
            "word are copied from the printed text these lines give."
        )
    )
    return (
        f"What you get. {lines} {fields} Other steps made this text, and it can be "
        f"wrong. {trust}"
    )


def _heading(unit: Unit | None) -> str:
    """Give a heading's printed text, as a unit's ``section_path_text`` gives it.

    Parameters
    ----------
    unit
        The heading unit, or ``None`` when the outline names no unit.

    Returns
    -------
    str
        The unit's text, its label when it has no text or only blank text, or an
        empty string when there is no unit.
    """

    if unit is None:
        return ""
    if unit.text is None or not unit.text.text.strip():
        return unit.label
    return unit.text.text


def _outline_lines(outline: Outline, *, units: dict[str, Unit]) -> list[str]:
    """Write one line per section of the outline, in outline order.

    Parameters
    ----------
    outline
        The document's outline. When it names a unit twice, its first node counts.
    units
        Every unit of the document, page furniture included, by ID.

    Returns
    -------
    list[str]
        Each section's heading unit ID, its parent's and its printed heading.
    """

    parents: dict[str, str | None] = {}
    for node in outline.nodes:
        parents.setdefault(node.unit, node.parent)
    return [
        json_line(
            {
                "section": unit_id,
                "parent": parent,
                "heading": _heading(units.get(unit_id)),
            }
        )
        for unit_id, parent in parents.items()
    ]


def _printed(unit: Unit) -> list[str]:
    """List the printed texts a unit holds.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    list[str]
        The unit's text, list entries, table cells, figure text and field texts as
        printed, without the figure's description.
    """

    # A figure's description is the one text a unit holds that is not printed.
    description = None if unit.figure is None else unit.figure.description
    return [text.text for text in unit_texts(unit) if text is not description]


def evidence_pack(document: DocumentFile) -> EvidencePack:
    """Make the evidence pack of a document.

    Parameters
    ----------
    document
        The contents of ``document.json``. Its lines give styled stretches and fills
        when the document was made with the ``styles`` setting on.

    Returns
    -------
    EvidencePack
        The pack's text, its printed texts, its SHA-256 and whether it gives styles
        and fills. A list with nothing in it says ``none``.
    """

    styles = document.assembly.inputs.styles
    units = {unit.id: unit for unit in [*document.units, *document.furniture]}
    outline = _outline_lines(document.outline, units=units)
    boxes = [_box_line(box, styles=styles) for box in document.containers]
    flow = [unit_line(unit, styles=styles) for unit in document.units]
    furniture = [unit_line(unit, styles=styles) for unit in document.furniture]
    text = (
        "The document's outline, one section per line:\n"
        + ("\n".join(outline) or "none")
        + "\nThe document's boxes, one per line:\n"
        + ("\n".join(boxes) or "none")
        + "\nThe document's units in reading order, one per line:\n"
        + ("\n".join(flow) or "none")
        + "\nPage furniture outside the reading flow, one per line:\n"
        + ("\n".join(furniture) or "none")
    )
    printed = tuple(
        printed
        for unit in [*document.units, *document.furniture]
        for printed in _printed(unit)
    )
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return EvidencePack(
        printed=printed, sha256=f"sha256:{digest}", styles=styles, text=text
    )


def heading_paths(document: DocumentFile) -> dict[str, list[str]]:
    """Give each section of the outline its printed heading path.

    Walking up the parents stops at the top level, at a parent that is not a
    section, or at a section seen before, so an outline that failed its checks still
    gives every section a path.

    Parameters
    ----------
    document
        The contents of ``document.json``.

    Returns
    -------
    dict[str, list[str]]
        For each section's heading unit ID, in outline order, the printed headings
        from the top level down to the section. A heading with no text gives its
        label, and an ID that names no unit gives an empty string.
    """

    units = {unit.id: unit for unit in [*document.units, *document.furniture]}
    parents: dict[str, str | None] = {}
    for node in document.outline.nodes:
        parents.setdefault(node.unit, node.parent)

    paths: dict[str, list[str]] = {}
    for unit_id, parent in parents.items():
        chain = [unit_id]
        above = parent
        while above is not None and above in parents and above not in chain:
            chain.append(above)
            above = parents[above]
        paths[unit_id] = [_heading(units.get(heading)) for heading in reversed(chain)]
    return paths


def mapper_instructions(
    instructions: str | None, *, as_text: bool = False, styles: bool
) -> str:
    """Write the mapping request's instructions.

    Parameters
    ----------
    instructions
        The user's domain schema instructions, or ``None``.
    as_text
        Whether the request is the text form, sent with no PDF.
    styles
        Whether the evidence pack gives styled stretches and fills.

    Returns
    -------
    str
        The task, what the request holds, the entries that say where the content goes,
        and the user's instructions when set.
    """

    system_message = (
        "You map the content of a document, a PDF, to a JSON Schema for its content. "
        "A later step fills the schema with the document's content and puts it where "
        "you say. The schema is given, and you never change it.\n\n"
        f"{_evidence(as_text=as_text, mapping=True, styles=styles)}\n\n"
        f"{_ENTRIES}\n\n"
        f"{_CHECKED}"
    )
    return with_user_instructions(system_message, instructions, subject="domain schema")


def mapping_request(
    pack: EvidencePack,
    *,
    as_text: bool = False,
    instructions: str | None,
    schema: Mapping[str, JsonValue],
) -> PromptPair:
    """Write the messages of the mapping request.

    Parameters
    ----------
    pack
        The document's evidence pack.
    as_text
        Whether to write the text form, sent with no PDF.
    instructions
        The user's domain schema instructions, or ``None``.
    schema
        The schema the user gave or edited.

    Returns
    -------
    PromptPair
        The instructions, and the text sent after the PDF, or alone in the text
        form: ``Domain schema mapping.``, a blank line, the evidence pack and the
        schema as one line of JSON.
    """

    return PromptPair(
        system_message=mapper_instructions(
            instructions, as_text=as_text, styles=pack.styles
        ),
        user_message=(
            f"Domain schema mapping.\n\n{pack.text}\nThe domain schema, as one line "
            f"of JSON:\n{json_line(schema)}"
        ),
    )


def proposal_request(
    pack: EvidencePack, *, as_text: bool = False, instructions: str | None
) -> PromptPair:
    """Write the messages of the proposal request.

    Parameters
    ----------
    pack
        The document's evidence pack.
    as_text
        Whether to write the text form, sent with no PDF.
    instructions
        The user's domain schema instructions, or ``None``.

    Returns
    -------
    PromptPair
        The instructions, and the text sent after the PDF, or alone in the text
        form: ``Domain schema proposal.``, a blank line and the evidence pack.
    """

    return PromptPair(
        system_message=proposer_instructions(
            instructions, as_text=as_text, styles=pack.styles
        ),
        user_message=f"Domain schema proposal.\n\n{pack.text}",
    )


def proposer_instructions(
    instructions: str | None, *, as_text: bool = False, styles: bool
) -> str:
    """Write the proposal request's instructions.

    Parameters
    ----------
    instructions
        The user's domain schema instructions, or ``None``.
    as_text
        Whether the request is the text form, sent with no PDF.
    styles
        Whether the evidence pack gives styled stretches and fills, which the
        instructions then say a field may hold.

    Returns
    -------
    str
        The task, what the request holds, how to make the schema, the entries that say
        where the content goes, how they reach every record type, and the user's
        instructions when set.
    """

    keywords = ", ".join(f'"{keyword}"' for keyword in ACCEPTED_KEYWORDS)
    system_message = (
        "You design a JSON Schema for the content of a document, a PDF. A later step "
        "fills the schema with the document's content, so every piece of content "
        "needs a place in it. You decide from the document what kinds of record it "
        "holds and their fields. Also say where the document's content goes in the "
        "schema.\n\n"
        f"{_evidence(as_text=as_text, mapping=False, styles=styles)}\n\n"
        "The schema. Give it in domain_schema as a JSON object, not as a string. Its "
        'root is an object schema, with "type": "object". Write property names and '
        "descriptions in English. Use only the keywords "
        f'{keywords}, and annotations whose names start with "x-". '
        '"additionalProperties" is only false. "$ref" is "#" or "#/$defs/<name>", '
        'and "$defs" is only at the root. Copy each "enum" value word for word from '
        "the printed text the lines give, and use an enum only for values the "
        "document prints. Leave out fields for the IDs in the text and for where "
        "content was found, which the later step adds.\n\n"
        'Keys. Give every array of objects "x-key", in one of two forms. The first is '
        "a list of the item fields whose values the document prints and that tell the "
        'items apart, such as ["code"] or ["name", "year"]. Each is a property of the '
        'items and in their "required", its "type" does not include "null", its "enum" '
        'has no null, and it has "x-verbatim": true or an "enum". The second is the '
        'string "position", for when no printed field tells the items apart, such as '
        "the lines of a list or the rows of a table whose columns repeat. The later "
        "step then tells the items apart by where they sit in the document. Never key "
        "by a number or text you give the items yourself, such as a sequence number "
        'or a description. No other node has "x-key".\n\n'
        'Text to copy. Put "x-verbatim": true on each string that the later step must '
        'copy word for word from the document. It goes only on a node whose "type" is '
        '"string", or "string" and "null".\n\n'
        "Text printed more than once. When the document prints the same content in "
        "more than one language, give each language its own field for every text it "
        "prints in that language, such as one field per language named for the "
        "language. This holds for every field, list and record, not only for titles, "
        "so that no field holds the text of two languages. Languages share one "
        "record only when they are printed inside one top-level section. A "
        "language printed in a top-level section of its own, such as a chapter "
        "printed once in each language, gets its own record or object, since the "
        "later step may fill separate sections in separate requests and cannot pair "
        "their records. Where a record gives a text one field per language, such as "
        "a heading, a title, a label, a table cell or a figure's text, also give it a "
        "field for the whole text as printed, for text whose languages cannot each "
        "be copied as one unbroken stretch, such as lines that alternate between "
        "languages. That field alone may hold more than one language, and its "
        "description says to fill it only when the fields per language cannot hold "
        "the text. When the same value is "
        "printed in more than one place, say in the field's description which "
        "printed place fills it and whether a printed label before or around the "
        "value is part of the value. This does not take a field away. A value "
        "printed in more than one place keeps a field in each record type it belongs "
        "to, such as a label printed on each page of a record and again in an "
        "overview table.\n\n"
        "Headings of lists and tables. Give each heading printed above a list or "
        "table a field of its own on the object that holds the list or table, outside "
        "the list's or table's items, so that no item has to hold the heading. Make it "
        'a string with "x-verbatim": true. A heading that already fills a field '
        "outside the items, such as the title of the record that holds the list or "
        "table, gets no second field. A heading whose section prints text of its own "
        "before its list, table or subsections, such as an introduction, titles a "
        "record of its own. It stays that record's title and gets no field on the "
        "object that holds the list or table.\n\n"
        "Table rows. A table row gives one cell per column, left to right, so each "
        "value sits under its column's headers. An empty cell is null and is never "
        'left out, so the "type" of each cell, or of each field that holds a cell, '
        'includes "null". A cell covered by a spanning cell repeats that cell\'s '
        "text. A row whose only cell spans the whole table, such as a group label, "
        "stays one cell. Say each of these rules, the full-width row included, in "
        "the description of the rows or their cells, so the later step fills them "
        "this way.\n\n"
        "Mixed content. When a section mixes paragraphs, lists or tables, keep them "
        "in one array in printed order, each item a block with a string field that "
        "names its kind, such as paragraph, list or table, and fields for its "
        "content. List the kinds in that field's description, not in an enum. "
        "Separate arrays for each kind lose where one kind sits among the others.\n\n"
        "Forms. The printed prompt of a form field, such as a numbered line's label "
        'or "Sign here", is content. Give each fill-in field a field for its printed '
        "prompt next to the field for its value, so a blank form keeps its "
        "prompts.\n\n"
        f"{_STYLES if styles else ''}"
        "Other text. Text that fits none of the record types goes in arrays named "
        '"other_text", each with this schema: '
        f"{json_line(OTHER_TEXT_SCHEMA)}. The root's properties have one, for text "
        "that belongs to no record. A record type may have its own, for text that "
        "belongs to the record but fits none of its fields.\n\n"
        f"{_ENTRIES}\n\n"
        "Reach. The record types are the items of each array of objects and each "
        "object among the root's properties, other than other_text, each taken after "
        'following "$ref". The later step fills a record type only from the entries '
        "that reach it. An entry reaches the record type at its node, the record "
        "types inside its node and the record types that hold its node, through "
        '"$ref". The root\'s path, "", reaches none. So map the section, the text '
        "before the first heading, or the unit or box whose content fills each record "
        "type to that record type or to a node inside it. A cover, or a table or box "
        "without a heading of its own, often needs an entry in before_first_heading or "
        "in parts.\n\n"
        f"{_CHECKED}"
    )
    return with_user_instructions(system_message, instructions, subject="domain schema")


def verifier_instructions(rules: str, *, instructions: str | None) -> str:
    """Write a verifier request's instructions.

    Parameters
    ----------
    rules
        The instructions the answer to review was given, in the review's form,
        without the user's instructions: ``proposer_instructions(None, ...)`` or
        ``mapper_instructions(None, ...)``.
    instructions
        The user's domain schema instructions, or ``None``.

    Returns
    -------
    str
        The task, the answer's instructions, how to review, and the user's
        instructions when set.
    """

    system_message = (
        "You review an answer that another model gave to the request that follows, "
        "and correct it where it is wrong. You check that model's work and do not "
        "answer from scratch.\n\n"
        "The instructions the other model was given, which a correction follows "
        f"too:\n\n{rules}\n\n{_REVIEW}"
    )
    return with_user_instructions(system_message, instructions, subject="domain schema")
