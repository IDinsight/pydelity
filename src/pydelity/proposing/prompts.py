"""The domain schema's evidence pack: what the model reads of ``document.json``.

The evidence pack is one text made by code from ``document.json``. It lists the
document's outline, one section per line, then every unit of the reading flow in
reading order, then the page furniture outside the reading flow. Each line is one
JSON object. A unit's line gives its ID, kind, role, label, pages, the box it sits in,
the outline section it sits under and its content. Every text is the text as printed:
the pack holds no plain versions, translations, boxes on the page, sources, answers or
checks.

The pack also lists every printed text it holds, which the ``enums`` check compares
enum values with, and its SHA-256, which identifies the part of ``document.json`` the
domain schema depends on.
"""

# Standard Library
import hashlib

from dataclasses import dataclass

# Package Library
from pydelity.assembling.chains import unit_texts
from pydelity.assembling.schemas import DocumentFile, Outline, Unit, UnitCell, UnitField
from pydelity.verifying.prompts import json_line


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
    text
        The outline, the units in reading order and the page furniture outside the
        reading flow, one JSON line each, under a line that says what follows.
    """

    printed: tuple[str, ...]
    sha256: str
    text: str


def _cell(cell: UnitCell) -> dict[str, object]:
    """Give a table cell's content for its unit's line.

    Parameters
    ----------
    cell
        The cell.

    Returns
    -------
    dict[str, object]
        The cell's printed text, or ``None`` when it is empty, its spans and the
        IDs of the figures shown in it.
    """

    return {
        "text": None if cell.text is None else cell.text.text,
        "col_span": cell.col_span,
        "row_span": cell.row_span,
        "figures": cell.figures,
    }


def _content(unit: Unit) -> dict[str, object]:
    """Give a unit's content for its line, leaving out what it does not hold.

    Only the field of the unit's kind is set, so each key comes from the one field
    that holds it.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    dict[str, object]
        The text of a text, code or formula unit, a formula's LaTeX, a list's
        entries, a table's rows, a figure's description and printed text, or a
        field's prompt, value, options and check mark.
    """

    content: dict[str, object] = {}
    if unit.latex is not None:
        content["latex"] = unit.latex
    if unit.text is not None:
        content["text"] = unit.text.text
    if unit.entries is not None:
        content["entries"] = [
            {
                "id": entry.id,
                "level": entry.level,
                "marker": entry.marker,
                "text": entry.text.text,
            }
            for entry in unit.entries
        ]
    if unit.table is not None:
        content["header_rows"] = unit.table.header_rows
        content["rows"] = [[_cell(cell) for cell in row] for row in unit.table.rows]
    if unit.figure is not None:
        content["description"] = unit.figure.description.text
        if unit.figure.text is not None:
            content["text"] = unit.figure.text.text
    if unit.field is not None:
        content |= _field_content(unit.field)
    return content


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


def _unit_line(unit: Unit) -> str:
    """Write a unit's line of the evidence pack.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    str
        The unit's ID, kind, role, label and pages, then the box it sits in, the
        section it sits under and the unit it captions when it has them, then its
        content.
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
    return json_line(line | _content(unit))


def evidence_pack(document: DocumentFile) -> EvidencePack:
    """Make the evidence pack of a document.

    Parameters
    ----------
    document
        The contents of ``document.json``.

    Returns
    -------
    EvidencePack
        The pack's text, its printed texts and its SHA-256. A list with nothing in
        it says ``none``.
    """

    units = {unit.id: unit for unit in [*document.units, *document.furniture]}
    outline = _outline_lines(document.outline, units=units)
    flow = [_unit_line(unit) for unit in document.units]
    furniture = [_unit_line(unit) for unit in document.furniture]
    text = (
        "The document's outline, one section per line:\n"
        + ("\n".join(outline) or "none")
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
    return EvidencePack(printed=printed, sha256=f"sha256:{digest}", text=text)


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
