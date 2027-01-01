"""Assembly's prompts: the requests that decide a break, join a chain and outline.

A decision request is made at a break whose verifier ran and whose two judgments
differ. Its instructions are page-break verification's rules for a verdict, then a
paragraph that says two judgments of the break differ and both are evidence, then the
user's assembly instructions. Its content is each page's text, as page-break
verification sends it, followed by its image, then both judgments as JSON and the
survey's hints. The answer is the break's verdict in the same format.

A chain request joins one chain of items across pages.

The instructions (the system message) are the same for every chain of a run, so
providers can cache them: the task, the rules a chain's answer follows and, last, the
user's assembly instructions. The text sent before each page image says which page it
is and lists the chain's items on it, the containers that hold them and the figures
offered to the chain, as page-break verification lists items: JSON lines with boxes
on the upright image's grid and numbered table rows and cells. After the pages, one
text gives each break's verdict as it concerns the chain: its pieces, its boxes in
two forms, the content it leaves out as repeats and its continuation markers. The
request carries no other item, no text layer and no other step's instructions.

A chain whose request is too long for the model's context window is joined in windows
of pages, one request each. A window's request is the chain request for the window's
pages and the breaks between them, with the chain's line naming the window's pages
and what to give. A window after the first also gets, after its pages, the units of
the earlier windows that hold an item on its first page, one per line as JSON without
their styles and fills, to give again whole.

The outline request carries the whole PDF and one text, which lists the document's
heading units with their pages, boxes and text, its contents-page units with their
entries, rows and text, the PDF's bookmarks and the survey's profile, under a heading
that calls them hints. The answer puts the heading units in a tree by their IDs. Its
text form, sent with no PDF when the request with the PDF is too long for the model's
context window, adds every unit of the document after the hints, one per line as the
domain schema's evidence pack gives units but without styles or fills, and its
instructions say that the document comes only as these lines in place of the sentences
about the PDF.

A plain-version request carries only text: a batch of the document's texts, one per
line as JSON with a local ID, the language, the text and, for a text printed with
styles, its styled stretches. Its instructions state the aim in general terms, the
text as plain words without the marks and notation that annotate them, and name no
particular mark and no example. The answer gives each ID its plain version, or null
when the text needs no change, and the plain version's styles as pieces. The model
decides which words of the plain version carry the styles. With the ``styles``
setting off, the request carries no stretches and its instructions and answer format
say nothing of styles. Translation asks for the plain versions of translations with
the same request, under the user's translation instructions.

A verifier request is the request of the answer it reviews, with one more text part:
"The answer to review:", the answer as JSON and the checks it still fails. Its
instructions are the instructions the answer was given, then how to review it, then
the user's instructions for the step. The verdict passes the answer or lists its
problems, with the whole answer again with them fixed when it can.

No prompt names a language, a document type or a writing direction as a default.
"""

# Standard Library
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

# Third Party Library
from pydantic import BaseModel

# Package Library
from pydelity.assembling.chains import ChainContext, OutlineContext, WindowContext
from pydelity.assembling.schemas import PlainSent, Text, Unit, UnitCell, UnitField
from pydelity.costs.schemas import _BatchTarget
from pydelity.extracting.rendering import GRID, points_box_to_grid
from pydelity.extracting.schemas import PageFile
from pydelity.review import CheckFailure
from pydelity.styles import stretches, without_styles
from pydelity.surveying.schemas import ItemKind
from pydelity.utils.fingerprints import prompt_hash
from pydelity.utils.prompts import PromptPair
from pydelity.utils.visibility import VISIBLE_PAGE
from pydelity.verifying.prompts import (
    VERDICT_RULES,
    break_page_text,
    container_line,
    item_line,
    json_line,
    page_about,
    survey_hints,
    with_user_instructions,
)
from pydelity.verifying.schemas import BreakFile

if TYPE_CHECKING:
    # Package Library
    from pydelity.assembling.schemas import (
        ChainAnswerFile,
        DecisionAnswerFile,
        OutlineAnswerFile,
        PlainAnswerFile,
    )
    from pydelity.proposing.schemas import MappingAnswerFile, ProposalAnswerFile
    from pydelity.translating.schemas import TranslationAnswerFile

type _SavedAnswer = (
    ChainAnswerFile
    | DecisionAnswerFile
    | OutlineAnswerFile
    | PlainAnswerFile
    | TranslationAnswerFile
    | MappingAnswerFile
    | ProposalAnswerFile
)

# What a decision request's instructions say after page-break verification's rules.
_DECISION_PARAGRAPH = """\
Two judgments of this break differ. Each came from a model that judged the break from \
the same two pages without seeing the other judgment. Both are evidence, and either \
can be wrong, in part or in whole. Decide from the pages what carries on across the \
break and how, and answer with the break's verdict in the format the judgments use. \
Your verdict can follow either judgment, take parts of both, or differ from both."""

# What the outline's request gets, with the PDF.
_OUTLINE_EVIDENCE = f"""\
{VISIBLE_PAGE}

What you get. The PDF comes first. The text after it lists the document's heading \
units, its contents-page units and the PDF's bookmarks, one per line as JSON, and the \
survey's profile of the PDF. A heading unit comes with its ID, page index, page \
number, box and text. A contents-page unit comes with its ID, kind, page index, page \
number and its text, list entries or table rows. Boxes are [x0, y0, x1, y1] on a grid \
of {GRID} units across and {GRID} down the upright page, from its top-left corner. \
Page indexes start at 0. All of the text is hints: it comes from other steps and can \
be wrong, and the PDF overrides it.

Nodes. List in nodes each heading unit that heads a section of the document, in \
reading order, with the ID of the heading it sits under as its parent, or null for a \
heading at the top level. A parent is a heading in nodes that comes before its \
children in reading order. Decide the levels from the PDF: how the headings look, how \
they are numbered, and what the contents pages and the bookmarks show."""

# What the outline's request gets in its text form, with no PDF.
_OUTLINE_TEXT_EVIDENCE = f"""\
What you get. There is no PDF. The text lists the document's heading units, its \
contents-page units and the PDF's bookmarks, one per line as JSON, the survey's \
profile of the PDF, and then every unit of the document in reading order, one per \
line as JSON. A heading unit comes with its ID, page index, page number, box and \
text. A contents-page unit comes with its ID, kind, page index, page number and its \
text, list entries or table rows. A unit of the document comes with its ID, kind, \
role, label and page indexes, the ID of the box it sits in when it has one, and its \
content as printed: its text, a list's entries, a table's rows of cells, a figure's \
description and printed text, or a form field's type, prompt, value, options \
and checked state. Boxes are \
[x0, y0, x1, y1] on a grid of {GRID} units across and {GRID} down the upright page, \
from its top-left corner. Page indexes start at 0. All of the text is hints: it comes \
from other steps and can be wrong, and the document comes only as these lines.

Nodes. List in nodes each heading unit that heads a section of the document, in \
reading order, with the ID of the heading it sits under as its parent, or null for a \
heading at the top level. A parent is a heading in nodes that comes before its \
children in reading order. Decide the levels from the lines: how the headings are \
numbered and worded, the units around them, and what the contents pages and the \
bookmarks show."""

# The rules the outline's answer follows, after what the request gets.
_OUTLINE_RULES = """\
Left out. List in left_out, with a reason, each heading unit that heads no section of \
the document, such as the title of a box, or the title of a table or figure inside a \
section. A heading unit that titles a section of the document goes in nodes, even when \
all its section holds is the one table or figure it names. Every heading unit goes in \
nodes or in left_out, once.

Unmatched. List in unmatched, with a reason, each entry of the contents pages and \
each bookmark that matches no heading in nodes. Name a contents-page unit by its ID, \
a list entry by its ID, a table row as <unit id>/r<row>, and a bookmark as \
bookmark-<n>, as the text lists them. Leave out what matches a heading in nodes, and \
contents-page text that is no entry, such as the page's title."""

# How a verifier reviews an answer, after the instructions the answer was given.
_REVIEW = """\
How to review. Check the answer to review against what the request shows and the \
instructions above. When it follows them and nothing material is wrong, set passed \
to true, with no problems and corrected null. Otherwise set passed to false and list \
each problem: in ref, the item, list entry, row, cell, unit or text ID it is about, \
as the request names it, or null when it is about none in particular; and a \
description that says what is wrong and where, so that a person can find it. Then \
set corrected to the whole answer again with every problem fixed, in the answer's \
format and following the same instructions. Start from the answer, fix what is wrong \
and keep what is right. List only problems that change what the answer says, not \
matters of taste. Set corrected to null only when you cannot correct the answer.

The checks the answer still fails come after it. Code runs them to test the answer's \
form and consistency, and a correction must pass them. Your correction is checked by \
code too, and you will be told what the checks found if one fails."""

# The rules a chain's answer follows.
_RULES = f"""\
What you get. Each page of the chain comes as an upright image, after a text that \
lists the chain's items on that page in reading order, each with its ID, the \
containers that hold them, and any figures offered to the chain. Boxes are [x0, y0, \
x1, y1] on a grid of {GRID} units across and {GRID} down the page image, from its \
top-left corner. Table rows and the cells in each row are numbered from 0. After the \
pages, a text gives what each page-break verdict says about the chain: its pieces, \
its boxes in two forms, the content it leaves out as repeats, and its continuation \
markers. The items help you name the content, and the images show how it reads.

References. Your answer names page content only by reference and holds none of its \
text:
- an item's ID, such as p0003-007;
- a list entry's ID, such as p0003-007.2;
- a table row, as <item>/r<row>, such as p0003-007/r2;
- a table cell, as <item>/r<row>/c<cell>, such as p0003-007/r2/c1.
Name only the chain's items and the figures offered to it, and never name content \
that a verdict leaves out.

Units. List the units the chain's items join into, in reading order. Each unit has a \
kind, fills the one field its kind uses, and sets the others to null:
- {ItemKind.TEXT.value} and {ItemKind.CODE.value}: text, one slot.
- {ItemKind.LIST.value}: entries, one slot per entry, in order.
- {ItemKind.TABLE.value}: table, with header_rows and rows. Each row either copies a \
page row whole in source, as <item>/r<row>, with its cells and spans as extracted, or \
lists its cells, each with its sources, separator, col_span, row_span and figures. \
Set the other of the two to null.
- {ItemKind.FIGURE.value}, {ItemKind.FIELD.value} and {ItemKind.FORMULA.value}: item, \
the ID of the item, which is kept whole.
Every piece of the chain's content that is not left out goes in exactly one unit: \
each text and code item, each list entry, each table cell (a copied row counts its \
cells), and each figure, field and formula item. No two units start with the same \
item.

Slots. A slot lists in sources the references whose text it joins, in reading order. \
A unit's text takes text and code items and list entries. A list entry and a table \
cell also take table cells. A list entry's first source gives its marker, and the \
program sets its nesting level from that source's level and the pieces' \
level_change, so a list keeps its depth across the breaks. A cell with no sources is \
an empty cell.

Joins. A program copies the text of each source and joins neighboring sources. It \
joins two neighbors as the verdicts say when a piece joins them: the two ends of a \
continue_text or continue_entry piece by its text_join, a continuing cell's earlier \
cell and later cell by the continuing cell's text_join, and any cell of the earlier \
table's last row with any cell of the later table's merged row by that later cell's \
value in cell_joins, unless a continuing cell of the same piece names either cell. \
So a label's two cells in a split row join by cell_joins even when a continuing cell \
at the break before or after carries the label on. It joins any other neighbors with \
the slot's separator: space, no_space (nothing) or newline (a line break). The two \
ends of a piece whose text_join is null are such neighbors too. Give a separator \
whenever a slot has such neighbors, and null otherwise.

The verdicts' pieces. A piece's end on each page is the list entry named with it; \
or else, when its item is a list, the list's last entry on the earlier page and its \
first entry on the later page; or else its item. Keep what each piece says:
- continue_text and continue_entry: the piece's earlier end and later end are \
neighbors in one slot, in that order.
- new_entry: the earlier end is the last source of one entry of a list unit, and the \
later end is the first source of the next entry.
- append_rows: one table unit holds the earlier table's rows and then the later \
table's rows, and no row holds cells of both.
- merge_split_row: one table unit holds both tables' rows, and exactly one row holds \
cells of both: the merged row, which joins the earlier table's last row with the \
later table's merged row, its first row after the repeated header rows. The merged \
row, with any spanning cell whose rows include it, holds every cell of those two \
rows that is not left out and that no continuing cell of the piece names, and its \
other cells hold no other cell of either table. In each of its cells with sources \
from both tables, the earlier table's sources come first, and the later table's \
first source comes right after the earlier table's last. Every other row of the \
earlier table comes before the merged row, and every other row of the later table \
comes after it. When every cell of the later table's merged row is left out or is \
the later cell of one of the piece's continuing cells, keep the rows as for \
append_rows.
- continuing_cells, with append_rows and merge_split_row: each names a cell of the \
earlier table that goes on past the break, such as a label that spans the rows beside \
it, by earlier_row and earlier_cell, and the cell under it in the later table's first \
row after the repeated header rows, by later_cell, or null when there is none. Such a \
label is one cell, the spanning cell, in the table unit that holds both tables. Its \
sources take the label's cells page by page, each page's from top to bottom: on the \
page before a break, any cells above the earlier cell that the page gives for the \
same label, such as its text over an empty earlier cell, then the earlier cell; on \
the page after it, the later cell when one is named and not left out, then any cells \
under it that its span covers, such as empty cells. A label that goes on past \
several breaks is one spanning cell over all its pages, whether a middle page gives \
its column as one cell or as one cell per row, and a label inside another label \
keeps a spanning cell of its own. The spanning cell's row_span covers its rows on \
every page, and every other cell stays in its own row. A label that also sits in a \
row split at a break (merge_split_row), before or after the break where it goes on, \
is still one spanning cell. It holds the label's cells in the earlier table's last \
row and the later table's merged row together with its cells on the other pages, \
its rows include the merged row, and the merged row's other cells hold the rest of \
the split row. When the verdicts leave out a continuing cell's earlier cell, such \
as a split row's repeat cell, the spanning cell holds its later cell.
Table readings relate fragments across cells. Preserve each sequence in one \
table, with the same grid and marks. Never name a reading as a source.

Line up the columns of tables whose rows have different numbers of cells with \
col_span and row_span.

Boxes in two forms. A box that is a table on one page and a container on the other \
carries on across the break: join the content inside the container into the table, \
as rows or cells, so that the box reads as one table.

Offered figures. A figure that directly follows one of the chain's tables on its page \
is offered to the chain. When the image shows it inside a cell of the table, such as \
a picture in a row, give its ID in that cell's figures. An offered figure stays a \
unit of its own, so name it nowhere else. A cell can also show one of the chain's own \
figure items, which are units of their own too. A figure item whose figure gives a \
cell is already shown in that table cell: the program lists it in the cell that \
holds that one, so name it in no cell's figures.

When the chain cannot be joined. If the pages show that the verdicts link content \
that does not read as one, set joined to false, give no units, and say why in reason. \
Otherwise set joined to true, and say in reason how you joined the items, in a \
sentence or two."""

# The most characters of text one plain-version request carries. A longer text goes
# in a request by itself.
PLAIN_BATCH_CHARS = 12_000

# The most texts one plain-version request carries.
PLAIN_BATCH_TEXTS = 200

# The version of the prompts. Increase it whenever the text of the instructions or of
# the content sent changes, so a saved answer made with the older prompts is asked for
# again.
PROMPT_VERSION = 1

# What a plain-version or translation request's instructions say about the texts'
# styled stretches, while the ``styles`` setting is on.
TEXT_STYLES = (
    "A text printed with styles also has styles: each styled stretch, with its "
    "characters as text and only the styles it has, from bold, italic, underline, "
    "strikethrough, and color as #rrggbb."
)


def _break_text(context: ChainContext, *, earlier_page_index: int) -> str:
    """Write what one break's verdict says about the chain.

    Parameters
    ----------
    context
        The chain's context.
    earlier_page_index
        The page before the break (0-based).

    Returns
    -------
    str
        The break's pieces that join the chain's items, its boxes in two forms whose
        table is one of them, the chain's content it leaves out as repeats and its
        markers on the chain's items, one per line, each list being ``none`` when it
        has nothing.
    """

    link = next(
        link for link in context.links if link.earlier_page_index == earlier_page_index
    )
    pieces = [
        json_line(
            {
                "join": piece.join,
                "earlier_item": piece.earlier_item,
                "earlier_entry": piece.earlier_entry,
                "later_item": piece.later_item,
                "later_entry": piece.later_entry,
                "text_join": context.text_join(piece),
                "cell_joins": piece.cell_joins,
                "continuing_cells": [
                    cell.model_dump() for cell in context.continuing_cells(piece)
                ]
                if piece.continuing_cells is not None
                else None,
                "repeated_header_rows": piece.repeated_header_rows,
                "level_change": piece.level_change,
            }
        )
        for index, _, piece in context.pieces
        if index == earlier_page_index
    ]
    boxes = [
        json_line({"table": table, "container": container})
        for table, container in link.boxes
        if table in context.chain.items
    ]
    later = earlier_page_index + 1
    left_out = [
        json_line(
            {
                "item": record.item,
                "row": record.row,
                "cell": record.cell,
                "reason": record.reason,
            }
        )
        for record in context.left_out
        if record.page_index == later
    ]
    markers = [
        json_line(
            {
                "item": marker.item,
                "row": marker.row,
                "cell": marker.cell,
                "text": marker.text,
            }
        )
        for marker in context.markers
        if marker.page_index == later
    ]
    return (
        f"The break after page index {earlier_page_index}.\n"
        "Pieces that join the chain's items, one per line:\n"
        + ("\n".join(pieces) or "none")
        + "\nBoxes in two forms, each a table on one page and a container on the "
        "other, one per line:\n"
        + ("\n".join(boxes) or "none")
        + "\nContent left out as repeats, one per line:\n"
        + ("\n".join(left_out) or "none")
        + "\nContinuation markers, one per line:\n"
        + ("\n".join(markers) or "none")
    )


def _cell(cell: UnitCell, *, styles: bool) -> dict[str, object]:
    """Give a table cell's content for its unit's line.

    Parameters
    ----------
    cell
        The cell.
    styles
        Whether to give the cell's styled stretches and fill.

    Returns
    -------
    dict[str, object]
        The cell's printed text, or ``None`` when it is empty, its styled stretches
        when asked for and it has any, its spans, the IDs of the figures shown in it,
        and its fill when asked for and it has one.
    """

    content: dict[str, object] = {
        "text": None if cell.text is None else cell.text.text,
        **_stretches(cell.text, key="styles", styles=styles),
        "col_span": cell.col_span,
        "row_span": cell.row_span,
        "figures": cell.figures,
    }
    if styles and cell.fill is not None:
        content["fill"] = cell.fill
    return content


def _content(
    unit: Unit,
    *,
    figures: Mapping[str, list[dict[str, object]]] | None,
    places: bool,
    styles: bool,
) -> dict[str, object]:
    """Give a unit's content for its line, leaving out what it does not hold.

    A retained unit can have both its own text and text inside a picture.
    Keep the two on separate lines with their styled stretches in order.

    Parameters
    ----------
    unit
        The unit.
    figures
        Indexed picture links for each listed cell.
    places
        Include explicit references for projection.
    styles
        Whether to give the styled stretches of its printed texts and the fills of
        its cells.

    Returns
    -------
    dict[str, object]
        The text of a text, code or formula unit, a formula's LaTeX, a list's
        entries, a table's rows, a figure's description and printed text, or a
        field's prompt, value, options and check mark, with the styled stretches
        and fills when asked for.
    """

    content: dict[str, object] = {}
    if not places and unit.latex is not None:
        content["latex"] = unit.latex
    if unit.text is not None:
        content |= _printed_lines(unit, styles=styles)
    if unit.entries is not None:
        content["entries"] = [
            {
                ("place" if places else "id"): entry.id,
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
            _row(
                row,
                figures=figures,
                place=f"{unit.id}/r{i}",
                places=places,
                styles=styles,
            )
            for i, row in enumerate(unit.table.rows)
        ]
    if unit.figure is not None:
        content["description"] = unit.figure.description.text
        if unit.text is None and unit.figure.text is not None:
            content |= _printed_lines(unit, styles=styles)
    if unit.field is not None:
        content |= _field_content(unit.field, styles=styles)
    return content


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
        checkbox or radio button is marked, each only when the field has it, and
        the styled stretches of each text when asked for and it has any. The
        options' stretches are one entry per option, ``None`` for an option with no
        style.
    """

    content: dict[str, object] = {"field_type": field.field_type}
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


def _heading_line(unit: Unit, *, page: PageFile) -> str:
    """Write one heading unit as a line of JSON for the outline request.

    Parameters
    ----------
    unit
        The heading unit.
    page
        The page file of its first page.

    Returns
    -------
    str
        Its ID, page index, page number, the box of its first item on the grid of
        the upright page, and its text.
    """

    piece = unit.pieces[0]
    return json_line(
        {
            "unit": unit.id,
            "page_index": page.page_index,
            "page": page.page_number,
            "box": None
            if not piece.bbox_valid
            else points_box_to_grid(
                piece.bbox,
                height_pt=page.height_pt,
                rotation=page.rotation,
                width_pt=page.width_pt,
            ),
            "text": None if unit.text is None else unit.text.text,
        }
    )


def _links_text(context: ChainContext, *, first: int, last: int) -> str:
    """Write what the verdicts of the breaks between two of a chain's pages say.

    Parameters
    ----------
    context
        The chain's context.
    first
        The first page (0-based).
    last
        The last page, inclusive.

    Returns
    -------
    str
        A heading, then `_break_text` for each break from page ``first`` to page
        ``last``.
    """

    return "What the page-break verdicts say about the chain.\n\n" + "\n\n".join(
        _break_text(context, earlier_page_index=index) for index in range(first, last)
    )


def _navigation_line(unit: Unit, *, page: PageFile) -> str:
    """Write one contents-page unit as a line of JSON for the outline request.

    Parameters
    ----------
    unit
        The contents-page unit.
    page
        The page file of its first page.

    Returns
    -------
    str
        Its ID, kind, page index and page number, then its text, its list entries
        with their IDs, or its table rows numbered from 0 with their cells' text.
    """

    line: dict[str, object] = {
        "unit": unit.id,
        "kind": unit.kind.value,
        "page_index": page.page_index,
        "page": page.page_number,
    }
    if unit.entries is not None:
        line["entries"] = [
            {
                "id": entry.id,
                "level": entry.level,
                "marker": entry.marker,
                "text": entry.text.text,
            }
            for entry in unit.entries
        ]
    elif unit.table is not None:
        line["rows"] = [
            {
                "row": number,
                "cells": [
                    None if cell.text is None else cell.text.text for cell in row
                ],
            }
            for number, row in enumerate(unit.table.rows)
        ]
    else:
        line["text"] = None if unit.text is None else unit.text.text
    return json_line(line)


def _page_text(context: ChainContext, *, page: PageFile) -> str:
    """Write what is sent about one page of the chain before its image.

    Parameters
    ----------
    context
        The chain's context.
    page
        One of the chain's pages.

    Returns
    -------
    str
        The page's index and number, the turn applied to its image, the writing
        direction the survey found, its column order when set, the containers that
        hold the chain's items on it, those items and the figures offered there, one
        per line.
    """

    holding: set[str] = set()
    items = [item for item in page.items if item.id in context.chain.items]
    limits = []
    for item in items:
        path = context.chain._paths.get(item.id)
        if path is None:
            continue
        boxes = [box.container for _, box in path.boxes]
        holding.update(boxes)
        # A local parent can be valid for another item on this page.
        if path.status == "broken" and boxes and path.boxes[-1][1].status == "linked":
            limits.append(json_line({"item": item.id, "boxes": boxes}))
    containers = [
        container_line(container, page)
        for container in page.containers
        if container.id in holding
    ]
    offered = [
        item_line(item, page) for item in page.items if item.id in context.offered
    ]
    return (
        f"The chain on page index {page.page_index}, page {page.page_number}. Its "
        "image follows this text.\n"
        + page_about(page)
        + "\nContainers that hold the chain's items, one per line:\n"
        + ("\n".join(containers) or "none")
        + (
            "\nFor these items, use only the boxes listed here, innermost first. "
            "The next parent link is broken.\n" + "\n".join(limits)
            if limits
            else ""
        )
        + "\nThe chain's items on this page in reading order, one per line:\n"
        + ("\n".join(item_line(item, page) for item in items) or "none")
        + "\nFigures offered to the chain on this page, one per line:\n"
        + ("\n".join(offered) or "none")
    )


def _printed_lines(unit: Unit, *, styles: bool) -> dict[str, object]:
    """Keep all printed lines that share a unit's text field.

    Parameters
    ----------
    unit
        A unit with its own text, printed picture text or both.
    styles
        Whether to include styled stretches.

    Returns
    -------
    dict[str, object]
        The text and any requested stretches in the same order.
    """

    lines = [] if unit.text is None else [unit.text]
    if unit.figure is not None and unit.figure.text is not None:
        lines.append(unit.figure.text)
    content: dict[str, object] = {"text": "\n".join(line.text for line in lines)}
    if styles and any(line.styles for line in lines):
        content["styles"] = [
            part for line in lines for part in stretches(line.text, runs=line.styles)
        ]
    return content


def _row(
    row: list[UnitCell],
    *,
    figures: Mapping[str, list[dict[str, object]]] | None,
    place: str,
    places: bool,
    styles: bool,
) -> object:
    """Attach the listed cell's own links, without expanding spans."""

    cells = [_cell(cell, styles=styles) for cell in row]
    for index, cell in enumerate(cells):
        key = f"{place}/c{index}"
        if figures is not None:
            cell["figures"] = figures.get(key, [])
        if places:
            cell["place"] = key
    return {"place": place, "cells": cells} if places else cells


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


@dataclass(frozen=True)
class ChainPrompts:
    """The instructions and text parts of one chain's request.

    Attributes
    ----------
    continued_text
        The text sent after the last page's image and before ``links_text`` in a
        window's request after the first: the units of the earlier windows that hold
        an item on the window's first page. ``None`` for every other request.
    links_text
        The text sent after the last page's image: what each break's verdict says
        about the chain.
    page_texts
        The text sent before each page's image, in page order. The first one's first
        line names the chain.
    system_message
        The instructions, the same for every chain of a run.
    """

    continued_text: str | None
    links_text: str
    page_texts: list[str]
    system_message: str


@dataclass(frozen=True)
class DecisionPrompts:
    """The instructions and text parts of one decision's request.

    Attributes
    ----------
    earlier_text
        The text sent before the earlier page's image. Its first line names the
        break.
    judgments_text
        The text sent after the later page's image: both judgments and the survey's
        hints.
    later_text
        The text sent before the later page's image.
    system_message
        The instructions, the same for every decision of a run.
    """

    earlier_text: str
    judgments_text: str
    later_text: str
    system_message: str


@dataclass(frozen=True)
class PlainBatch:
    """The texts one plain-version or translation request carries.

    Attributes
    ----------
    number
        The batch's number, from 1.
    styles
        Whether the request sends the texts' styled stretches and asks for the
        answer's styles, from the ``styles`` setting.
    texts
        The texts, in reading order, each with its ID in the batch.
    total
        How many batches the request's run sends.
    """

    number: int
    styles: bool
    texts: list[PlainSent]
    total: int

    @property
    def _target(self) -> _BatchTarget:
        """Bind dispatch and completion to this ordered set of text keys."""

        return _BatchTarget(
            number=self.number, texts_sha256=prompt_hash(self.texts), total=self.total
        )


def arbiter_instructions(instructions: str | None) -> str:
    """Write the decision requests' instructions, the same for every break of a run.

    Parameters
    ----------
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    str
        The task, page-break verification's rules for a verdict, the paragraph about
        the two judgments, and the user's instructions when set.
    """

    system_message = (
        "You decide one page break, the break between two consecutive pages of a PDF. "
        "Say whether any content carries on from the page before the break to the "
        "page after it, and how each piece joins. A program joins the two pages' "
        "items from your verdict. It knows no language, so your verdict must say "
        "everything it needs.\n\n"
        f"{VERDICT_RULES}\n\n"
        f"{_DECISION_PARAGRAPH}\n\n"
        "Your answer is checked by code for consistency, and you will be told what "
        "to fix if a check fails."
    )
    return with_user_instructions(system_message, instructions, subject="assembly")


def decide_break(
    break_file: BreakFile,
    *,
    earlier: PageFile,
    instructions: str | None,
    later: PageFile,
) -> DecisionPrompts:
    """Write the messages of one decision's request.

    Parameters
    ----------
    break_file
        The break's verdict file, with the kept verdict, the verifier's verdict and
        the survey's hints.
    earlier
        The page file of the page before the break.
    instructions
        The user's assembly instructions, or ``None``.
    later
        The page file of the page after the break.

    Returns
    -------
    DecisionPrompts
        The instructions, the text sent before each page image and the text sent
        after them.

    Raises
    ------
    RuntimeError
        If no verifier judged the break, so there is no second judgment.
    """

    verification = break_file.verification
    if verification is None:
        raise RuntimeError("a decision needs the verifier's judgment of the break")
    first = (
        f"Break to decide between page indexes {earlier.page_index} and "
        f"{later.page_index}.\n\n"
    )
    return DecisionPrompts(
        earlier_text=first + break_page_text(earlier, side="before"),
        judgments_text=(
            "The two judgments of this break, each as one line of JSON.\n"
            f"First judgment: {json_line(break_file.verdict.model_dump(mode='json'))}\n"
            "Second judgment: "
            f"{json_line(verification.verdict.model_dump(mode='json'))}\n\n"
            + survey_hints(break_file.inputs.context)
        ),
        later_text=break_page_text(later, side="after"),
        system_message=arbiter_instructions(instructions),
    )


def join_chain(context: ChainContext, *, instructions: str | None) -> ChainPrompts:
    """Write the messages of one chain's request.

    Parameters
    ----------
    context
        The chain's context.
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    ChainPrompts
        The instructions, the same for every chain of a run, the text sent before
        each page image and the text sent after them.
    """

    chain = context.chain
    first = (
        f"Chain {chain.unit_id} across page indexes {chain.pages[0]} to "
        f"{chain.pages[-1]}.\n\n"
    )
    page_texts = [_page_text(context, page=page) for page in context.pages]
    page_texts[0] = first + page_texts[0]
    return ChainPrompts(
        continued_text=None,
        links_text=_links_text(context, first=chain.pages[0], last=chain.pages[-1]),
        page_texts=page_texts,
        system_message=joiner_instructions(instructions),
    )


def join_window(window: WindowContext, *, instructions: str | None) -> ChainPrompts:
    """Write the messages of the request about one window of a chain's pages.

    Parameters
    ----------
    window
        The window.
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    ChainPrompts
        The chain's instructions, the text sent before each of the window's page
        images, the earlier units it continues for a window after the first, and the
        text about the breaks between its pages.
    """

    chain = window.context.chain
    first = window.first_page_index
    last = window.last_page_index
    about = [
        "The chain is too long for one request, so it is joined in windows of pages, "
        "each starting on the page where the window before it ends. This request is "
        f"the window of page indexes {first} to {last}."
    ]
    if first == chain.pages[0]:
        about.append("Give the units that hold the chain's items on these pages.")
        continued_text = None
    else:
        about.append(
            "After the pages come the units that earlier windows gave and that hold "
            f"items on page index {first}. Give each of them again whole, its earlier "
            "references kept, continued on these pages, then the other units of "
            "these pages."
        )
        continued_text = (
            f"Units that earlier windows gave and that hold items on page index "
            f"{first}, one per line, to give again whole:\n"
            + (
                "\n".join(
                    json_line(without_styles(unit.model_dump(mode="json")))
                    for unit in window.continued
                )
                or "none"
            )
        )
    if last != chain.pages[-1]:
        about.append(
            f"Give a unit that carries on past page index {last} as far as page index "
            f"{last}, and the next window continues it."
        )
    page_texts = [_page_text(window.context, page=page) for page in window.pages]
    page_texts[0] = (
        f"Chain {chain.unit_id} across page indexes {chain.pages[0]} to "
        f"{chain.pages[-1]}.\n" + " ".join(about) + "\n\n" + page_texts[0]
    )
    return ChainPrompts(
        continued_text=continued_text,
        links_text=_links_text(window.context, first=first, last=last),
        page_texts=page_texts,
        system_message=joiner_instructions(instructions),
    )


def joiner_instructions(instructions: str | None) -> str:
    """Write the chain requests' instructions, the same for every chain of a run.

    Parameters
    ----------
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    str
        The task, the rules, and the user's instructions when set.
    """

    system_message = (
        "You join one chain of content that runs across consecutive pages of a PDF. "
        "Another model extracted each page by itself as items, and a verdict on each "
        "page break says which items carry on across it. The chain is a group of "
        "items those verdicts link. Say how its items join into units. A program "
        "builds the document from your answer and copies every text from the pages' "
        "items itself. It knows no language, so your answer must say everything it "
        "needs.\n\n"
        f"{_RULES}\n\n"
        "Your answer is checked by code for consistency, and you will be told what "
        "to fix if a check fails."
    )
    return with_user_instructions(system_message, instructions, subject="assembly")


def outline_request(
    context: OutlineContext, *, as_text: bool = False, instructions: str | None
) -> PromptPair:
    """Write the messages of the outline's request.

    Parameters
    ----------
    context
        The outline's context.
    as_text
        Whether to write the text form, sent with no PDF, which adds every unit of
        the document after the hints.
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    PromptPair
        The instructions and the text sent after the PDF, or alone in the text form.
        The text's first line names the request.
    """

    pages = context.pages
    headings = [
        _heading_line(unit, page=pages[unit.pages[0]]) for unit in context.headings
    ]
    navigation = [
        _navigation_line(unit, page=pages[unit.pages[0]]) for unit in context.navigation
    ]
    if context.bookmarks is None:
        bookmarks = "they could not be read"
    else:
        bookmarks = "\n".join(
            json_line(
                {
                    "bookmark": f"bookmark-{number}",
                    "level": bookmark.level,
                    "page_index": bookmark.page_index,
                    "title": bookmark.title,
                }
            )
            for number, bookmark in enumerate(context.bookmarks)
        )
    source = (
        "The document comes only as these lines, with no PDF."
        if as_text
        else "The PDF overrides them."
    )
    text = (
        "Outline of the document's headings.\n\n"
        f"Hints from other steps, which can be wrong. {source}\n"
        "Heading units in reading order, one per line:\n"
        + ("\n".join(headings) or "none")
        + "\nContents-page units in reading order, one per line:\n"
        + ("\n".join(navigation) or "none")
        + "\nThe PDF's bookmarks, one per line:\n"
        + (bookmarks or "none")
        + "\nThe survey's profile of the PDF, as one line of JSON:\n"
        + json_line(context.profile.model_dump(mode="json"))
    )
    if as_text:
        text += "\nThe document's units in reading order, one per line:\n" + (
            "\n".join(
                json_line(unit_details(unit, places=False, styles=False))
                for unit in context.units
            )
            or "none"
        )
    return PromptPair(
        system_message=outliner_instructions(instructions, as_text=as_text),
        user_message=text,
    )


def outliner_instructions(instructions: str | None, *, as_text: bool = False) -> str:
    """Write the outline request's instructions.

    Parameters
    ----------
    instructions
        The user's assembly instructions, or ``None``.
    as_text
        Whether the request is the text form, sent with no PDF.

    Returns
    -------
    str
        The task, what the request gets, the rules, and the user's instructions when
        set.
    """

    system_message = (
        "You make the outline of a PDF: its headings as a tree. Another model "
        "extracted each page by itself as items, and a program joined them into the "
        "document's units. Say which heading units head sections of the document and "
        "which heading each sits under. A program builds the outline from your "
        "answer by the units' IDs. It knows no language, so your answer must say "
        "everything it needs.\n\n"
        f"{_OUTLINE_TEXT_EVIDENCE if as_text else _OUTLINE_EVIDENCE}\n\n"
        f"{_OUTLINE_RULES}\n\n"
        "Your answer is checked by code for consistency, and you will be told what "
        "to fix if a check fails."
    )
    return with_user_instructions(system_message, instructions, subject="assembly")


def plain_batches(
    texts: Sequence[tuple[str, Text]], *, styles: bool
) -> list[PlainBatch]:
    """Split texts into batches for plain-version or translation requests, in order.

    A batch holds at most `PLAIN_BATCH_TEXTS` texts and `PLAIN_BATCH_CHARS`
    characters of text, except that a longer text goes in a batch by itself. Each
    text's ID in its batch is ``t`` and its place in the batch, from 1.

    Parameters
    ----------
    texts
        Each text with its key, in reading order, each text and language once.
    styles
        Whether the requests send the texts' styled stretches and ask for the
        answers' styles, from the ``styles`` setting.

    Returns
    -------
    list[PlainBatch]
        The batches, numbered from 1.
    """

    groups: list[list[tuple[str, Text]]] = []
    chars = 0
    for key, text in texts:
        size = len(text.text)
        if (
            groups
            and len(groups[-1]) < PLAIN_BATCH_TEXTS
            and chars + size <= PLAIN_BATCH_CHARS
        ):
            groups[-1].append((key, text))
            chars += size
        else:
            groups.append([(key, text)])
            chars = size
    return [
        PlainBatch(
            number=number,
            styles=styles,
            texts=[
                PlainSent(
                    id=f"t{place}",
                    key=key,
                    language=text._batch_language,
                    styles=text.styles,
                    text=text.text,
                )
                for place, (key, text) in enumerate(group, start=1)
            ],
            total=len(groups),
        )
        for number, group in enumerate(groups, start=1)
    ]


def plain_request(
    batch: PlainBatch, *, instructions: str | None, subject: str
) -> PromptPair:
    """Write the messages of a plain-version request.

    Parameters
    ----------
    batch
        The texts to send.
    instructions
        The user's instructions for the step, or ``None``.
    subject
        The step that asks, ``assembly`` or ``translation``, for the heading of the
        user's instructions.

    Returns
    -------
    PromptPair
        The instructions and the request's only content, whose first line names the
        request and which lists each text as one line of JSON that starts with its ID,
        from `text_line`.
    """

    lines = "\n".join(text_line(sent, styles=batch.styles) for sent in batch.texts)
    return PromptPair(
        system_message=simplifier_instructions(
            instructions, styles=batch.styles, subject=subject
        ),
        user_message=f"Plain versions, batch {batch.number} of {batch.total}.\n\n"
        f"The texts, one per line:\n{lines}",
    )


def review_chars(
    saved: _SavedAnswer | None,
    *,
    text_only: type[BaseModel] | None = None,
) -> int | None:
    """Count the review text for a saved answer.

    Parameters
    ----------
    saved
        The original answer file, if available.
    text_only
        The request's answer type when a batch omits styles.

    Returns
    -------
    int | None
        The length of the answer and outstanding failures as shown to the
        verifier, or None for an answer that has yet to be requested.
    """

    if saved is None:
        return None
    answer = saved.answer
    shown = (
        answer if text_only is None else text_only.model_validate(answer.model_dump())
    )
    return len(
        review_text(
            shown, failures={check.name: check.failures for check in saved.checks}
        )
    )


def review_text[NameT: str](
    answer: BaseModel, *, failures: Mapping[NameT, Sequence[CheckFailure]]
) -> str:
    """Write the text a verifier request adds after the request of the answer.

    Parameters
    ----------
    answer
        The answer to review.
    failures
        Each check's failures on the answer.

    Returns
    -------
    str
        ``The answer to review:``, the answer as one line of JSON, and each check
        failure on a line of its own, or ``none``.
    """

    listed = "\n".join(
        f"- {failure.message}" for found in failures.values() for failure in found
    )
    return (
        f"The answer to review:\n{json_line(answer.model_dump(mode='json'))}\n\n"
        "Checks the answer still fails, which a correction must pass:\n"
        + (listed or "none")
    )


def simplifier_instructions(
    instructions: str | None, *, styles: bool, subject: str
) -> str:
    """Write the plain-version requests' instructions, the same for every batch.

    Parameters
    ----------
    instructions
        The user's instructions for the step, or ``None``.
    styles
        Whether the texts come with their styled stretches and the answer gives the
        plain versions' styles, from the ``styles`` setting.
    subject
        The step that asks, ``assembly`` or ``translation``, for the heading of the
        user's instructions.

    Returns
    -------
    str
        The task, the format of the texts and the answer, and the user's
        instructions when set.
    """

    given = (
        "What you get. The texts come one per line as JSON, each with its ID, its "
        "language as a BCP-47 tag or null, and the text."
    )
    answer = (
        "Your answer. Give every ID once, with the text's plain version, or with "
        "null when the text needs no change. Add no other ID."
    )
    if styles:
        given += f" {TEXT_STYLES}"
        answer += (
            " In plain_styles, give the plain version's words the styles their words "
            "have in the text: list the plain version's pieces in order, split "
            "wherever the style changes, each with its characters and its whole "
            "style, so that the pieces' texts joined give the plain version character "
            "for character. Give plain_styles null when no word of the plain version "
            "is styled, and when plain is null, since the text then keeps its own "
            "styles. Never write a style as a mark in the plain version."
        )
    system_message = (
        "You write plain versions of texts copied from a PDF as printed. A text's "
        "plain version is the same text written as plain words, without the marks "
        "and notation that annotate them. Change nothing else, and keep the words, "
        "their order and the text's language.\n\n"
        f"{given}\n\n{answer}\n\n"
        "Your answer is checked by code for consistency, and you will be told what "
        "to fix if a check fails."
    )
    return with_user_instructions(system_message, instructions, subject=subject)


def text_line(sent: PlainSent, *, styles: bool) -> str:
    """Write one text's line in a plain-version or translation request.

    Parameters
    ----------
    sent
        The text.
    styles
        Whether to give its styled stretches, from the ``styles`` setting.

    Returns
    -------
    str
        The text's ID, language and text as one line of JSON, then its styled
        stretches, from `stretches`, when asked for and it has any.
    """

    line: dict[str, object] = {
        "id": sent.id,
        "language": sent.language,
        "text": sent.text,
    }
    if styles and sent.styles:
        line["styles"] = stretches(sent.text, runs=sent.styles)
    return json_line(line)


def unit_details(
    unit: Unit,
    *,
    figures: Mapping[str, list[dict[str, object]]] | None = None,
    places: bool,
    styles: bool,
) -> dict[str, object]:
    """Give the unit and its content, with part references for projection."""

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
    return line | _content(unit, figures=figures, places=places, styles=styles)


def verifier_instructions(rules: str, *, instructions: str | None, subject: str) -> str:
    """Write a verifier request's instructions.

    Parameters
    ----------
    rules
        The instructions the answer to review was given, without the user's
        instructions, such as ``joiner_instructions(None)``.
    instructions
        The user's instructions for the step, or ``None``.
    subject
        The step whose answer is reviewed, ``assembly`` or ``translation``, for the
        heading of the user's instructions.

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
    return with_user_instructions(system_message, instructions, subject=subject)
