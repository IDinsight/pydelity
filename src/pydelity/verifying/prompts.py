"""Page-break verification's prompt, which the judge and the verifier both send.

The instructions (the system message) are the same for every break of a run, so
providers can cache them: the task, the rules a verdict follows, the survey's
continuation notes and start markers as hints the pages override and, last, the
user's page-break verification instructions. The text sent before each page image
says which page it is and lists the page's containers and items, as page extraction
recorded them, as JSON, one per line, with boxes on the upright image's grid and
numbered table rows and cells. The verifier sends the judge's request again, so it
judges the break without seeing the judge's verdict. No message asks a model to
change its verdict to match a hint.

No prompt names a language, a document type or a writing direction as a default.
"""

# Standard Library
import json

from collections.abc import Sequence
from dataclasses import dataclass

# Package Library
from pydelity.extracting.rendering import GRID, points_box_to_grid
from pydelity.extracting.schemas import Container, Entry, Item, PageFile, Table
from pydelity.styles import without_styles
from pydelity.surveying.schemas import ItemKind, ItemRole
from pydelity.verifying.schemas import BreakContext

# How a page's column order, set on pages written in vertical columns, is given.
_COLUMN_ORDERS = {
    "left_to_right": "Page extraction read its vertical columns from left to right.",
    "right_to_left": "Page extraction read its vertical columns from right to left.",
}

# The content fields each kind of item fills. The page text always lists these for
# an item, and lists any other content field only when it is set.
_CONTENT_FIELDS: dict[ItemKind, tuple[str, ...]] = {
    ItemKind.CODE: ("text",),
    ItemKind.FIELD: ("field",),
    ItemKind.FIGURE: ("figure",),
    ItemKind.FORMULA: ("text", "latex"),
    ItemKind.LIST: ("entries",),
    ItemKind.TABLE: ("table",),
    ItemKind.TEXT: ("text",),
}

# How the writing direction the survey found is given to the models.
_DIRECTIONS = {
    "ltr": "The survey found the page written left to right.",
    "rtl": "The survey found the page written right to left.",
    "ttb": "The survey found the page written top to bottom, in vertical columns.",
}

# The version of the prompt. Increase it whenever the text of the instructions or of
# the page text changes, so a saved verdict file made with the older prompt is made
# again.
PROMPT_VERSION = 1

# The rules a verdict follows.
VERDICT_RULES = f"""\
What you get. Each of the two pages comes as an upright image, after a text that \
lists the page's containers and items as another model extracted them, in reading \
order, each with its ID. Boxes are [x0, y0, x1, y1] on a grid of {GRID} units across \
and {GRID} down the page image, from its top-left corner. Table rows and the cells in \
each row are numbered from 0. The items help you name and find content, and they can \
be wrong in places. The images decide what carries on. Name items, list entries and \
containers by the IDs listed.

Where a page ends and starts. The end of the page before the break is where its \
reading order ends, and the start of the page after the break is where its reading \
order starts. Follow each page's writing direction and columns, not its top and \
bottom edges. The last content in reading order can sit anywhere on a page, and so \
can the first.

Page furniture. Items with role {ItemRole.ARTIFACT.value}, such as running headers, \
footers and page numbers, never carry on and are never part of a piece. Page \
furniture between the end of one page and the start of the next does not stop \
content from carrying on.

Pieces. A piece is content that carries on across the break. Give each piece the \
item where it ends on the page before the break in earlier_item, and the item where \
it starts on the page after the break in later_item. Only continue_entry names list \
entries. For it, give the entry's ID in earlier_entry when the piece ends in a list \
entry, and in later_entry when it starts in one. Every other join sets both to null. \
Several pieces can carry on at one break, such as the main text and a \
footnote. An item or entry ends at most one piece and starts at most one.

Joins. Give each piece the join that says how it carries on:
- continue_text: a text item carries on in a text item, or a code item in a code \
item. Set text_join.
- continue_entry: text carries on where at least one end is a list entry, from the \
last entry of a list or a text item to the first entry of a list or a text item. Set \
text_join, and the entry at each end that is a list.
- new_entry: a list carries on with a new entry, which starts in a list on the page \
after the break. It ends in the list on the page before the break, or in a text item \
when that page's part of the list was extracted as text, such as its first entry. \
Set earlier_entry and later_entry to null. Set level_change to how many levels deeper \
the first entry on the page after the break sits than the entry the piece ends in, \
counting a text item the piece ends in as level 0: 1 when it starts a sub-list under \
that entry, 0 when it is the next entry of the same list, and -1 or less when it goes \
back out to a list further out.
- append_rows: a table carries on with new rows. Set repeated_header_rows and \
continuing_cells.
- merge_split_row: a table carries on, and the break cuts its last row on the page \
before the break, which goes on in the first row on the page after the break after \
any repeated header rows. Set repeated_header_rows, cell_joins and \
continuing_cells.
Figures, form fields and formulas never carry on. Set to null every field that a \
piece's join does not use.

Roles. Both ends of a piece are items of the same role, as their item lines give it. \
An item with role {ItemRole.HEADING.value} carries on only into another \
{ItemRole.HEADING.value}, with continue_text, such as a title that the break cuts. A \
heading is never a list entry, even when it is numbered or lettered like one. So when \
content opens the page after the break under an item of another role, such as a list \
under a heading that ends the page before the break, give it no piece. It follows that \
item in reading order. In the same way, a {ItemRole.CAPTION.value} carries on only \
into a {ItemRole.CAPTION.value}, and a {ItemRole.FOOTNOTE.value} only into a \
{ItemRole.FOOTNOTE.value}. Caption links are not pieces, so a caption still links to a \
table or figure.

Text joins. text_join, each value of cell_joins, and the text_join of each \
continuing cell say how two pieces of text join:
- space: the script separates the two pieces with a space.
- no_space: the script writes nothing between them, or the break falls inside a word \
that has no hyphen at the end of the earlier piece.
- dehyphenate: a word broken with a hyphen at the end of the earlier piece carries \
on, and the hyphen is removed.
- newline: the later piece carries on, on a new line. Use it only for code in a \
piece's text_join and for cells.
- repeat: the cell on the page after the break only repeats the text of the cell \
above it, such as a row label printed again, with or without a continuation marker, \
so the text is kept once. Use it for cells only, and never give such a cell a text \
join that would print its text twice.
For merge_split_row, give cell_joins one value per cell of the merged row on the page \
after the break, in the row's cell order: how that cell's text joins the text of the \
cell it continues in the split row, repeat when it only repeats that text, or null \
when either cell has no text. A cell's join is newline, not space, when the cell's \
text on the page before the break ends with a finished line and its text on the page \
after the break starts a new line, such as a new bullet or sub-heading.

When text carries on. Text or a list entry carries on only when the break cuts off a \
sentence, a paragraph or an entry, so that the text itself is unfinished at the end \
of the page before the break. A paragraph that breaks between two sentences, with no \
new paragraph starting on the page after the break, is unfinished. But a sentence that \
ends on a line that stops short, with room left on that line for the next word or \
character, ends its paragraph, so the paragraph does not carry on across the break, \
even when the page after the break shows no other sign of a new paragraph. Judge that \
room against the other lines of the same text on the page before the break, not \
against the page after the break, whose lines may run wider. A printed number or \
bullet starts a new entry, after a lead-in as after another entry, so no text carries \
on into an entry with its own number or bullet. An entry that is complete on the page \
before the break, followed by an entry with its own new number, is a new entry: use \
new_entry, not continue_entry. A lead-in that introduces a list, even one that ends \
with a colon, does not carry on into a first entry with its own number or bullet.

Nested lists. Each page numbers its entries' levels by itself, from 0 for its \
outermost entries, so a list that opens the page after the break can be at level 0 \
there even when its parent entry is on the page before the break. A list that opens \
the page after the break, under an entry that ends the page before the break with a \
lead-in to it, is a sub-list of that entry: use new_entry with level_change 1. \
Entries after the break that carry on a nested list keep the depth of the list they \
carry on, whatever level their own page gives them, and level_change says that \
depth. For continue_entry, the entry on the page after the break is the same entry \
as the one it carries on, so it keeps that entry's depth.

Table readings give the order of writing across cells. Keep their cells together. \
A reading supplies no extra content to join or omit.

Tables. A table on the page after the break is the same table when its columns \
match, nothing outside the grid announces a new table between the start of the page \
and the table, and no header row sets out different columns. A border or a closed \
box around each page's part of the table is no sign of a new table. The first rows \
of the later table that repeat the earlier table's header are repeated header rows. \
Count them in repeated_header_rows, 0 when there are none. A split row is a row whose \
cells the break cuts, and which resumes in the first row after the repeated header \
rows. But a row that ends on the page before the break with blank space after it, so \
that it ends before that page runs out of room for the table, is finished. When the \
table carries on, the first row after the repeated header rows on the page after the \
break is then a new row, so use append_rows, not merge_split_row, even when that row's \
label carries a continuation marker for the section it belongs to. Blank space is room \
left for more rows in the direction the table's rows follow. The page's margin and its \
page furniture are not blank space. This does not change whether the table carries \
on, or its repeated items and markers.

Cells that go on. A cell of the earlier table whose rows reach that table's last row \
can go on past the break and cover rows on the page after the break, while the other \
cells of its rows end at the break, such as a label that spans the rows beside it. \
For append_rows and merge_split_row, list each such cell in continuing_cells, and \
leave the list empty when no cell goes on. Name the cell by earlier_row and \
earlier_cell. When a page gives such a label's column as one cell per row, such as \
its text over empty cells or only empty cells, name the cell in the table's last row, \
even when it is empty, since that is the cell that reaches the last row. In \
later_cell, give the position of the cell under it in the later table's first row \
after the repeated header rows, or null when that row has no cell there. In \
text_join, say how that later cell's text joins the earlier cell's text, repeat when \
it only repeats that text, or null when either cell has no text or there is no later \
cell. The first row after the break is still a new row for append_rows, or the split \
row's continuation for merge_split_row. For merge_split_row, give each later cell \
that a continuing cell names null in cell_joins.

Repeated items. Items on the page after the break, before the content that carries \
on, that repeat what the page before the break printed for that content, such as a \
repeated title, go in the piece's repeated_items.

Continuation markers. Words or symbols on the content that carries on, on the page \
after the break, that say it continues go in the piece's markers: the item that \
carries each one, the row and cell when a table cell carries it (null otherwise), \
and its text as printed.

Containers. Each bordered or shaded box that carries on across the break goes in \
containers, with its container ID on each page, also when the content inside it \
starts something new on the page after the break.

Boxes in two forms. Another model extracted each page by itself, so a box or table \
that carries on across the break can be a table item on one page and a container on \
the other. Give each such box in mismatched_boxes, with the table's item ID on its \
page and the container's ID on the other, and join none of its content: no piece \
links a table to items inside a container. A box that is a container on both pages \
goes in containers.

Captions across the break. A caption that ends the page before the break and names \
a table or figure that starts the page after it, or a table or figure that ends the \
page before the break and whose caption, such as its title or source line, starts \
the page after it, goes in caption_links, with the caption's ID and the IDs of the \
tables and figures it names on the other page, in reading order. Page furniture \
between them does not count. An item's caption_of_page says whether page extraction \
read it as the caption of a table or figure on the page before or after, and it can \
be wrong. A caption that names another item, or no item on the other page, gets no \
link. A link joins no text and is not a piece.

Nothing carrying on is a valid answer. Set continues to true when you list at least \
one piece, and to false with no pieces when nothing carries on. Decide from what the \
pages show, and in reason quote the text that decides it."""


def _box(bbox: Sequence[float], page: PageFile) -> list[int]:
    """Map a box in points on the displayed page to the upright image's grid.

    Parameters
    ----------
    bbox
        ``[x0, y0, x1, y1]`` in points on the displayed page.
    page
        The page file, for the page's size and the turn applied to its image.

    Returns
    -------
    list[int]
        The box on the grid, from `points_box_to_grid`.
    """

    return points_box_to_grid(
        bbox, height_pt=page.height_pt, rotation=page.rotation, width_pt=page.width_pt
    )


def _entry(entry: Entry) -> dict[str, object]:
    """Write one list entry for an item's line.

    Parameters
    ----------
    entry
        The entry.

    Returns
    -------
    dict[str, object]
        Its ID, nesting level, marker and text.
    """

    return {
        "id": entry.id,
        "level": entry.level,
        "marker": entry.marker,
        "text": entry.text,
    }


def _table(table: Table) -> dict[str, object]:
    """Write a table for an item's line, with its rows and cells numbered.

    Parameters
    ----------
    table
        The table.

    Returns
    -------
    dict[str, object]
        Its header row count and its rows, each with its number and its cells, each
        cell with its number, its text and any span other than 1.
    """

    rows = []
    for row_number, cells in enumerate(table.rows):
        listed = []
        for cell_number, cell in enumerate(cells):
            entry: dict[str, object] = {"cell": cell_number, "text": cell.text}
            if cell.col_span != 1:
                entry["col_span"] = cell.col_span
            if cell.row_span != 1:
                entry["row_span"] = cell.row_span
            listed.append(entry)
        rows.append({"row": row_number, "cells": listed})
    return {
        "header_rows": table.header_rows,
        "rows": rows,
        "readings": [
            r.model_dump(exclude={"pieces": {"__all__": {"styles"}}})
            for r in table.readings
        ],
    }


@dataclass(frozen=True)
class BreakPrompts:
    """The instructions and text parts of one page-break request.

    Attributes
    ----------
    earlier_text
        The text sent before the earlier page's image. Its first line names the
        break.
    later_text
        The text sent before the later page's image.
    system_message
        The instructions, the same for every break of a run.
    """

    earlier_text: str
    later_text: str
    system_message: str


def break_page_text(page: PageFile, *, side: str) -> str:
    """Write what is sent about one page of the break before its image.

    Parameters
    ----------
    page
        The page file.
    side
        ``before`` or ``after``, the page's side of the break.

    Returns
    -------
    str
        The page's index and number, the turn applied to its image, the writing
        direction the survey found, its column order when set, and its containers
        and items, one per line.
    """

    containers = [container_line(container, page) for container in page.containers]
    items = [item_line(item, page) for item in page.items]
    return (
        f"The page {side} the break: page index {page.page_index}, page "
        f"{page.page_number}. Its image follows this text.\n"
        + page_about(page)
        + "\nContainers, one per line:\n"
        + ("\n".join(containers) or "none")
        + "\nItems in reading order, one per line:\n"
        + ("\n".join(items) or "none")
    )


def container_line(container: Container, page: PageFile) -> str:
    """Write one container as a line of JSON.

    Parameters
    ----------
    container
        The container.
    page
        Its page file.

    Returns
    -------
    str
        Its ID, label, outer container and box on the grid.
    """

    return json_line(
        {
            "id": container.id,
            "label": container.label,
            "container": container.container,
            "container_status": container.container_status,
            "box": _box(container.bbox, page) if container.bbox_valid else None,
        }
    )


def item_line(item: Item, page: PageFile) -> str:
    """Write one item as a line of JSON.

    Parameters
    ----------
    item
        The item.
    page
        Its page file.

    Returns
    -------
    str
        Its ID, kind, role, label, container, caption targets, the neighboring
        page a caption names, and box on the grid, then the content fields its kind
        fills, and any other content field that is set, as the page file has them.
        A figure gives its description, its text and the table cell it is shown in.
    """

    line: dict[str, object] = {
        "id": item.id,
        "kind": item.kind.value,
        "role": item.role.value,
        "label": item.label,
        "container": item.container,
        "container_status": item.container_status,
        "caption_of": item.caption_of,
        "caption_of_page": item.caption_of_page,
        "box": _box(item.bbox, page) if item.bbox_valid else None,
    }
    content: dict[str, object] = {
        "text": item.text,
        "latex": item.latex,
        "entries": None
        if item.entries is None
        else [_entry(entry) for entry in item.entries],
        "table": None if item.table is None else _table(item.table),
        "figure": None
        if item.figure is None
        else {
            "description": item.figure.description,
            "text": item.figure.text,
            "cell": None
            if item.figure.cell is None
            else {
                "table": item.figure.cell.table,
                "row": item.figure.cell.row,
                "cell": item.figure.cell.cell,
            },
        },
        "field": None
        if item.field is None
        else without_styles(item.field.model_dump(mode="json")),
    }
    kind_fields = _CONTENT_FIELDS.get(item.kind, ())
    for name, value in content.items():
        if value is not None or name in kind_fields:
            line[name] = value
    return json_line(line)


def json_line(value: object) -> str:
    """Write a value as one line of JSON, keeping every script as it is.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    str
        The JSON.
    """

    return json.dumps(value, ensure_ascii=False)


def judge_break(
    context: BreakContext, *, earlier: PageFile, later: PageFile
) -> BreakPrompts:
    """Write the messages of one break's request, which the judge and the verifier send.

    Parameters
    ----------
    context
        The break's context.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    BreakPrompts
        The instructions, the same for every break of a run, and the text sent
        before each page image.
    """

    first, second = earlier.page_index, later.page_index
    return BreakPrompts(
        earlier_text=(
            f"Page break between page indexes {first} and {second} (pages {first + 1} "
            f"and {second + 1} of {context.page_count})\n\n"
            + break_page_text(earlier, side="before")
        ),
        later_text=break_page_text(later, side="after"),
        system_message=judge_instructions(context),
    )


def judge_instructions(context: BreakContext) -> str:
    """Write the request's instructions, the same for every break of a run.

    Parameters
    ----------
    context
        The context every break of the PDF shares.

    Returns
    -------
    str
        The rules, the survey's hints, and the user's instructions when set.
    """

    system_message = (
        "You judge one page break, the break between two consecutive pages of a PDF. "
        "Say whether any content carries on from the page before the break to the "
        "page after it, and how each piece joins. A program joins the two pages' "
        "items from your verdict. It knows no language, so your verdict must say "
        "everything it needs.\n\n"
        f"{VERDICT_RULES}\n\n"
        "Your answer is checked by code for consistency, and you will be told what "
        "the checks found if one fails.\n\n"
        f"{survey_hints(context)}"
    )
    return with_user_instructions(
        system_message, context.instructions, subject="page breaks"
    )


def page_about(page: PageFile) -> str:
    """Say how a page's image was turned and how the page is read.

    Parameters
    ----------
    page
        The page file.

    Returns
    -------
    str
        The turn applied to its image, the writing direction the survey found and its
        column order when set, as sentences.
    """

    rotation = (
        f"The image was turned {page.rotation} degrees clockwise to show the page "
        "upright."
        if page.rotation
        else "The image shows the page as it is displayed."
    )
    about = [rotation, _DIRECTIONS[page.inputs.context.writing_direction]]
    if page.column_order is not None:
        about.append(_COLUMN_ORDERS[page.column_order])
    return " ".join(about)


def survey_hints(context: BreakContext) -> str:
    """Write the survey's hints about how content continues across pages.

    Parameters
    ----------
    context
        The break's context.

    Returns
    -------
    str
        The heading, the continuation notes and the start markers, each list being
        ``none`` when the survey gave none.
    """

    notes = [f"- {note}" for note in context.continuation_notes]
    markers = [
        f"- {json_line(marker.text)}: {marker.description}"
        for marker in context.start_markers
    ]
    return (
        "Hints from the survey, which read the whole PDF. They describe the whole PDF, "
        "can be wrong, and the pages override them. Their page numbers are page "
        "indexes, which start at 0.\n"
        "How content continues from one page to the next:\n"
        + ("\n".join(notes) or "none")
        + "\nStart markers, text that marks where a new unit of content starts:\n"
        + ("\n".join(markers) or "none")
    )


def with_user_instructions(
    system_message: str, instructions: str | None, *, subject: str
) -> str:
    """Add the user's instructions at the end of a system message, when there are any.

    Parameters
    ----------
    system_message
        pydelity's instructions.
    instructions
        The user's instructions for the step, or ``None``.
    subject
        What the step does to the PDF, such as ``page breaks`` or ``assembly``, for
        the heading.

    Returns
    -------
    str
        The system message, ending with the user's instructions under a heading
        that says they add to pydelity's rules.
    """

    if not instructions:
        return system_message
    return (
        system_message
        + f"\n\nThe user's instructions for this PDF's {subject} follow. They add to "
        f"the rules above and do not replace them.\n{instructions}"
    )
