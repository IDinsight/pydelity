"""Page extraction's prompts: one for the extraction model, one for the verifier.

Each prompt's instructions (the system message) take one of two forms in a run, one
for the pages that send a spelling guide and one for the pages that send none, so
providers can cache them: the task, the item vocabulary, the PDF's labels, the rules
an extraction follows and, last, the user's page extraction instructions.
The text sent with each page image says which page it is and gives, as hints that
the image overrides, what the survey and the PDF's own data say about it: its
writing direction, its repeated lines with the text the PDF stores for them and what
the survey found each one to be, and its fillable form fields with their values. The
models read the page's text from the image. The verifier's request also lists the
extraction's differences from these hints, quoting the stored lines a text difference
is about. No message asks a model to change its answer to match a hint.

With ``advanced.extraction.spelling_guide`` on, a page whose stored text is readable
also sends its stored lines as a spelling guide, and its instructions add the guide's
rules. The image decides what text the page holds, and the guide helps with the
characters of that text. Pages the guide does not apply to get no other stored text,
and the same instructions as with the setting off.

With the ``styles`` setting on, the rules also ask for the styles printed in the text
and the colors printed behind table cells and containers, and the verifier's review
list asks about them. With it off, no prompt mentions them.

Each request also shows up to ``advanced.extraction.neighbor_pages`` pages before the
page and as many after it, where the PDF has them, for context only. A short label
before each of their images says which page it is.

No prompt names a document type, a language or a writing direction as a default.
"""

# Standard Library
import json

from collections.abc import Iterable, Mapping, Sequence

# Package Library
from pydelity.extracting.rendering import GRID, points_box_to_grid
from pydelity.extracting.schemas import Neighbor, PageAnswer, PageContext
from pydelity.review import CheckFailure, ExtractionCheckName, ExtractionHintName
from pydelity.surveying.schemas import Angle, FormField, ItemKind, ItemRole, Label
from pydelity.utils.fingerprints import (
    PageMessage,
    PromptText,
    fingerprint,
    prompt_hash,
)
from pydelity.utils.prompts import PromptPair

# How the writing direction the survey found is given to the models.
_DIRECTIONS = {
    "ltr": "The survey found the page written left to right.",
    "rtl": "The survey found the page written right to left.",
    "ttb": "The survey found the page written top to bottom, in vertical columns.",
}

# The paragraph on hints, for a request that sends no spelling guide.
_HINTS = """\
Hints. What comes with the page image is taken from the PDF's stored data and from \
the survey: the page's writing direction, its repeated lines and its fillable form \
fields. It can be wrong, so the image decides. Where a hint and the image disagree, \
give what the image shows."""

# The paragraph on hints, for a request that sends a spelling guide.
_HINTS_WITH_GUIDE = """\
Hints. What comes with the page image is taken from the PDF's stored data and from \
the survey: the page's writing direction, its repeated lines, its fillable form \
fields and a spelling guide. It can be wrong, so the image decides. Where a hint and \
the image disagree, give what the image shows."""

# How the images line names the pages after the page to extract, by their number, when
# no page before it is shown.
_IMAGES_AFTER = {
    1: "The last image shows the page after it",
    2: "The last two images show the two pages after it",
}

# How the images line names the pages after the page to extract, by their number,
# following the pages before it.
_IMAGES_AFTER_JOINED = {
    1: "and the last image the page after it",
    2: "and the last two images the two pages after it",
}

# How the images line names the pages before the page to extract, by their number.
_IMAGES_BEFORE = {
    1: "The image before this text shows the page before it",
    2: "The two images before this text show the two pages before it",
}

# The heading of the labels list, shared by both prompts.
_LABELS_HEADING = """\
Labels. Give each item a label from this PDF's labels, below. Use a label whose role \
is the item's role and whose kinds include the item's kind; use "other" only when no \
other label fits. Give each container the label that fits it best. An item's kind \
follows the rules above, never a label's description."""

# Which pages the images around the page to extract show, by how many pages before and
# after the page each request shows. It starts the paragraph on neighboring pages.
_NEIGHBORS_SHOWN = {
    1: "The image of the page to extract comes between images of the page before it "
    "and the page after it, where the PDF has them.",
    2: "The image of the page to extract comes between images of up to two pages "
    "before it and up to two pages after it, where the PDF has them, in page order.",
}

# The rules an extraction follows, which both models get, up to the paragraph on hints.
_RULES_FIRST = f"""\
Items. Every piece of content on the page is one item: a paragraph, a heading, a \
list, a table, a figure, a formula, a block of code, a form field, a line of page \
furniture. Give each item a short ref of your own, unique on the page, such as t1 or \
f2, and use refs to point from one item to another.

Kinds. Each item has one kind, which says what content it holds:
- {ItemKind.TEXT.value}: running text
- {ItemKind.LIST.value}: a list of items
- {ItemKind.TABLE.value}: a table
- {ItemKind.FIGURE.value}: an image, chart, diagram or photo
- {ItemKind.FORMULA.value}: a mathematical or chemical formula
- {ItemKind.CODE.value}: code and other preformatted text, whose spacing and line \
breaks must be kept
- {ItemKind.FIELD.value}: a form field: a place for a value, a mark or a signature

Roles. Each item has one role, which says what it does on the page:
- {ItemRole.BODY.value}: the main content
- {ItemRole.HEADING.value}: a heading
- {ItemRole.CAPTION.value}: the caption of a specific item next to it, or of a table \
or figure on the page before or after
- {ItemRole.FOOTNOTE.value}: a footnote or endnote
- {ItemRole.ASIDE.value}: content beside the main flow, such as a sidebar or callout
- {ItemRole.NAVIGATION.value}: a table of contents, index or other navigation aid
- {ItemRole.ARTIFACT.value}: page furniture, such as running headers, footers and \
page numbers

Reading order. List the items in the order a reader reads the page, for the \
direction the page is written in. The direction the survey found is given with the \
page as a hint. Where the image shows the page written another way, follow the \
image. On a page written left to right, read rows left to right and columns from the \
left-hand one; on a page written right to left, read rows right to left and columns \
from the right-hand one; in each column, read from the top down. On a page written in \
vertical columns, read bands from the top down and, in each band, the columns in the \
order the script reads them, and set column_order to that order. On any other page, \
set column_order to null. A heading comes before what it heads. Put asides, \
captions, footnotes and page furniture where a reader meets them."""

# The rules an extraction follows, which both models get, after the rules on text and
# the paragraph on styles, and before the paragraph on text from the image.
_RULES_LAST = f"""\
Captions. A caption labels or titles a specific table, figure or other item next to \
it: set its caption_of to a list holding that item's ref. When one caption labels a \
table or figure printed in parts, such as a table split into two blocks or a figure \
made of several pictures, list the ref of each part, in reading order. When a caption \
names a table or figure on the page before or after this one, such as a title that \
ends this page and names the chart that starts the next, or a source line that \
starts this page and names the table that ends the previous one, set its \
caption_of_page to before or after, the page that item is on. Then list in \
caption_of only the items it also names on this page, or set it to null when it \
names none. Every other item sets caption_of_page to null. Judge a line by its \
purpose regardless of formatting. Give each section title its own item with role \
heading before the figure, table or form it introduces. A line that titles a \
section of the document, one that takes its place in the document's run of sections \
beside or under other headings, is a heading even when all its section holds is one \
table or figure and the line names it. Such a heading sets caption_of to null. A \
line that only names a nearby item inside a section, such as a numbered table or \
figure title or a source line, is a caption.

Page furniture. Running headers and footers, page numbers and other content that \
repeats from page to page to frame the content are items with role \
{ItemRole.ARTIFACT.value}. The page's repeated lines are given with the page as hints, \
with what the survey found each one to be. Decide from the image whether each one is \
page furniture, part of the content, or not on this page at all.

Forms. Give each independent place to write, mark or sign one field item each time \
it appears, even when several share a line or box. Keep marks and answers that \
belong to a table cell or list entry in its text without repeating them as fields. \
Use field_type signature for a space meant for signing, even without a ruled line. \
Never infer a blank field from a completed signature or a printed name and title \
alone. Set fillable_name to the matching field hint's name or null if none.

Containers. A bordered or shaded box that holds items is a container. Give it a ref, \
a box and a label, and set container to its ref on each item inside it. A box inside \
a box names its outer container. A table has cells lined up in two or more columns. A \
bordered or shaded box whose content runs down the page as headings, paragraphs and \
lists is a container, not a table, even when lines or shaded bands divide it into \
sections. When a box or table carries on from or onto a neighboring page, give it the \
same form on every page, decided by how its body runs, not by a heading row at its \
top.

Languages. Give each item that has text the BCP-47 tag of the language its text is \
in, such as en or ar: mul when one item mixes languages, und when you cannot tell, \
zxx for content in no language, such as code or numbers alone. An item without text \
has language null. For a figure, language is the language of the text printed inside \
it. Give the language you wrote its description in, by the same rules, in \
description_language.

Boxes. Give each item's and container's box as [x0, y0, x1, y1] on a grid of {GRID} \
units across and {GRID} down the page image, measured from its top-left corner, \
whatever the image's size: x0 < x1, y0 < y1, close around the visible content. Every \
item has a box of its own. Field boxes given with the page use the same grid.

The whole page. Scan the whole page, every margin included, before you answer. \
Ignore drawn lines and rules, such as the line above footnotes; a separator made of \
characters may be an item with role {ItemRole.ARTIFACT.value}. When the page is a \
single figure, give it one item whose box may cover the page. Keep accompanying \
headings and captions out of figure.text."""

# The rules on text, which both models get, after the paragraph on neighboring pages
# and before the paragraph on styles, or before the last rules when the rules have no
# paragraph on styles.
_RULES_TEXT = """\
Text. Transcribe text exactly as printed, in its own script: keep its spelling, \
mistakes, punctuation, numbers and dot leaders. Do not translate, correct, sum up or \
complete text, including text cut off at the edge of the page, and add no text that \
is not on the page. Write every symbol the image shows, with the character the image \
shows, such as a check box, an arrow, a pointer or a star drawn as a graphic.

Notation. Write notation as printed. A raised or lowered digit, sign or letter takes \
its Unicode superscript or subscript form, such as 8², 10⁻², m³, CO₂ and aₙ, also when \
it wraps onto the next line. A symbol keeps its own character, such as \u00d7, \
\u2212, ±, √, ≤, °, π and ½, never a look-alike letter or a word spelled out. A \
formula set apart from the text is a formula item, with its text as printed and its \
LaTeX. Inline notation that has no Unicode form, such as a stacked fraction or a root \
over an expression, is a formula item of its own, with its text as printed and its \
LaTeX, between the text items before and after it. Ruby, a small reading printed \
beside a word, goes in parentheses right after the word it belongs to, such as \
令和\uff08れいわ\uff09, never as a line or an item of its own.

Content. Fill only the fields an item's kind uses, and set the others to null:
- text and code items fill text; code keeps its exact spacing and line breaks.
- formula items fill text, as printed, and latex.
- list items fill entries: one entry per list item, in order, with its bullet or \
number exactly as printed in marker (null when there is none; never invent one), and \
its nesting level, 0 for the top level.
- table items fill table with rows from the top down and each row's cells in \
reading order. Give each distinct record aligned across columns its own row, even \
without horizontal rules. Keep a cell's wrapped text, paragraphs and lists together. \
Give each cell's row_span and col_span as in HTML. Use spans only for visibly merged \
cells. Omit positions covered by another cell's span. Empty cells have null text. \
header_rows counts the header rows at the top. End the table at its grid. A heading \
or paragraph outside it is a separate item.
If one handwritten answer crosses printed rules, keep the grid and transcribe each \
fragment in its physical cell. Give one entry in readings with pieces in writing \
order, returning to a cell if needed. Each piece gives row and listed cell from 0, \
exact nonempty text and its occurrence from 0 among matching starts in that cell, \
including overlapping matches. Give the separator before it as empty, one space \
or one newline, always empty first. Use at least two distinct cells. Never reuse \
characters. Keep options, marks, blanks and separate answers distinct and out of \
the sequence. Give [] for readings when no writing crosses cells.
- figure items use figure.description for what the figure shows. In figure.text, \
transcribe all legible text as printed in every panel, including internal titles, \
legends, inset labels, axis labels and tick values. Never guess. Use null if none \
is legible. A picture in a table cell gets its own figure item after the table. Set \
figure.cell to the table's ref and the zero-based positions of the row and the \
listed cell within that row. Otherwise set figure.cell to null.
- field items fill field with field_type and the printed label or question as \
prompt. Include its symbols and measurement units on either side of the entry space. \
Give checked for a checkbox or radio button, otherwise the visible value (null if \
blank). A choice field lists its options."""

# The paragraph on the spelling guide, which the rules end with when the request
# sends a spelling guide.
_SPELLING_GUIDE = """\
Spelling guide. The page's stored lines come with the page as a spelling guide, in \
the order the PDF stores them, which can differ from reading order. The image decides \
what the page holds: its content, layout and reading order, the order of the letters \
in each word, how many symbols there are, and which text is raised or lowered. For \
text the image shows, the guide decides which letter, digit, punctuation mark or \
symbol each character is, such as an accent, a look-alike letter or a minus sign that \
is hard to make out in the image. A symbol the stored text lacks, such as a check \
box, an arrow or a star drawn as a graphic, is still written, with the character the \
image shows. The notation rule still decides \
the form of raised and lowered text, so a stored 82 for a printed 8² is written 8². \
Never copy stored text that the image does not show."""

# The paragraph on styles and fills, which the rules have while the run extracts
# them.
_STYLES = """\
Styles. Give the styles printed in the text: bold, italics, underline, \
strikethrough, and a text color that differs from the page's ordinary text color. \
They go in styles for the text of an item, a list entry, a table cell or a figure, \
and in prompt_styles, value_styles and option_styles for a field's prompt, value and \
options, with one entry in option_styles per option. A text with no styled stretch, \
and a text that is null, has its styles null. Otherwise list the text's pieces in \
order, split wherever the style changes, each with its characters and its whole \
style, so that the pieces' texts joined give the text character for character, \
spaces and line breaks included. Give a color as #rrggbb, and color null for a \
stretch in the ordinary text color. Give each table cell's and container's fill, the \
color printed behind it, as #rrggbb, and null when it is white or the page's \
background, even for a white cell or container inside a colored one. Never write a \
style as a mark in the text. Asterisks, underscores and \
similar characters are printed text, written only where the page prints them."""

# The paragraph on text from the image, for a request that sends no spelling guide.
_TEXT_FROM_IMAGE = """\
Text from the image. Read all text from the image, exactly as printed. The text a \
PDF stores for a page can differ from what is printed, with letters out of order, \
broken ligatures or wrong characters, so the image alone decides what the text is."""

# The paragraph on text from the image, for a request that sends a spelling guide.
_TEXT_FROM_IMAGE_WITH_GUIDE = """\
Text from the image. Read all text from the image, exactly as printed. The text a \
PDF stores for a page can differ from what is printed, with letters out of order, \
broken ligatures or wrong characters, so the image decides what text the page holds \
and in what order. The spelling guide helps with the characters of that text, by the \
rules of the next paragraph."""

# The verifier's verdict rules.
_VERDICT = """\
Give a verdict. When the extraction is faithful to the page and nothing material is \
wrong, set passed to true, with no problems and corrected null. Otherwise set passed \
to false and list each problem: its category, the ref of the item it is about (null \
when it is about no single item, such as missing content), and a description that \
quotes the text concerned so that a person can find it. Then give corrected: the whole \
page extracted again with every problem fixed, following the same rules. Start from \
the extraction, fix what is wrong and keep what is right, including its refs where the \
items stay the same. List only problems that change what the extraction says about \
the page, not matters of taste. Set corrected to null only when you cannot correct the \
page.

The checks the extraction still fails and its differences from the hints are given \
with the page. The checks come from code that tests the extraction's form and \
consistency, and a correction must pass them. The hint differences come from the \
PDF's stored data and the survey, which can be wrong. A difference is a problem only \
when the image shows that the extraction is wrong, and a correction need not agree \
with the hints."""

# The version of the prompts. Increase it whenever the text of either prompt changes,
# so a saved page file made with the older prompts is made again.
PROMPT_VERSION = 1

SUPPLEMENT = (
    "Authorized supplementary view of the same target. The preceding clean target "
    "shows the displayed page and controls visible marks, additions and amendments. "
    "Compare both aligned views. Read obscured material only where it is legible. "
    "Do not invent missing strokes, duplicate readings or treat this as a neighbor."
)
VISIBLE_TARGET = "Displayed target page with visible annotations."


type _Section = str | tuple[PromptText, str | None]


def _form_field_line(field: FormField, context: PageContext) -> str:
    """Describe one fillable form field for the models.

    Parameters
    ----------
    field
        The form field, with its box in points on the displayed page.
    context
        The page's context, for its size and rotation.

    Returns
    -------
    str
        The field's name, type, value, checked state, options and box on the grid.
    """

    box = points_box_to_grid(
        field.bbox,
        height_pt=context.height_pt,
        rotation=context.rotation,
        width_pt=context.width_pt,
    )
    parts = [json.dumps(field.name, ensure_ascii=False), field.type]
    if field.value is not None:
        parts.append(f"value {json.dumps(field.value, ensure_ascii=False)}")
    if field.checked is not None:
        parts.append("checked" if field.checked else "not checked")
    if field.options:
        options = ", ".join(
            json.dumps(option, ensure_ascii=False) for option in field.options
        )
        parts.append(f"options {options}")
    parts.append(f"box {box}")
    return "- " + ", ".join(parts)


def _images_line(context: PageContext, *, review: bool) -> str:
    """Say which of the request's images is the page to extract.

    Parameters
    ----------
    context
        The page's context, for its index, the PDF's page count and how many pages
        before and after the page its requests show.
    review
        Whether a legend and any marked copies follow the page images.

    Returns
    -------
    str
        A line naming the image after the text as the page to extract and, where the
        request shows them, the images of the pages before and after it as context.
    """

    line = "The image right after this text is the page to extract."
    before = min(context.neighbor_pages, context.page_index)
    after = min(context.neighbor_pages, context.page_count - 1 - context.page_index)
    if not before and not after:
        return line

    if review:
        return (
            f"{line} Use the labeled neighboring pages for context only. "
            "Any marked copies after the legend show the target."
        )

    parts = []
    if before:
        parts.append(_IMAGES_BEFORE[before])
    if after:
        parts.append(_IMAGES_AFTER_JOINED[after] if before else _IMAGES_AFTER[after])
    if not before or not after:
        parts.append("for context only.")
    elif before == after == 1:
        parts.append("both for context only.")
    else:
        parts.append("all for context only.")
    return f"{line} {', '.join(parts)}"


def _labels(labels: Sequence[Label]) -> str:
    """List the PDF's labels with their roles, kinds and descriptions.

    Parameters
    ----------
    labels
        The profile's labels.

    Returns
    -------
    str
        The labels heading and one line per label.
    """

    lines = [
        f"- {json.dumps(label.name, ensure_ascii=False)} (role {label.role}; kinds "
        f"{', '.join(label.kinds)}): {label.description}"
        for label in labels
    ]
    return _LABELS_HEADING + "\n" + "\n".join(lines)


def _listed(found: Iterable[Sequence[CheckFailure]]) -> str:
    """List check failures or hint differences for a verifier's user message.

    Parameters
    ----------
    found
        Each check's failures, or each hint's differences.

    Returns
    -------
    str
        One line per failure or difference, or ``none``.
    """

    lines = [f"- {failure.message}" for failures in found for failure in failures]
    return "\n".join(lines) if lines else "none"


def _message(sections: list[_Section]) -> PageMessage:
    """Hash each reproducible section and retain only omitted section digests."""

    parts = tuple(item[0] for item in sections if isinstance(item, tuple))
    content = [item if isinstance(item, str) else item[1] for item in sections]
    return PageMessage(
        "\n\n".join(text for text in content if text is not None),
        parts=parts,
        sha256=prompt_hash(
            "\n\n", [item if isinstance(item, str) else item[0] for item in sections]
        ),
    )


def _page_text(
    context: PageContext, *, guide: Sequence[str] | PromptText
) -> list[_Section]:
    """Write what is sent about a page with its image, in sections.

    Parameters
    ----------
    context
        The page's context.
    guide
        The page's spelling guide, from `pydelity.extracting.text_layer.guide_lines`;
        empty when the guide does not apply to the page.

    Returns
    -------
    list[str]
        The sections, the first starting with the page's index and number.
    """

    index = context.page_index
    sections: list[_Section] = [
        f"Page index {index} (page {index + 1} of {context.page_count})\n"
        f"{_DIRECTIONS[context.writing_direction]} {_turn(context.rotation)}"
    ]
    if context.repeated_lines:
        found = {
            "artifact": "page furniture",
            "content": "content",
            "unclassified": "not decided",
        }
        sections.append(
            "Hints from the PDF's stored text and the survey, which the image "
            "overrides. Repeated lines on this page, with the text the PDF stores and "
            "what the survey found each one to be:\n"
            + "\n".join(
                f"- {line.id}: {json.dumps(line.text, ensure_ascii=False)}, "
                f"{found[line.use]}"
                for line in context.repeated_lines
            )
        )
    fields = [field for field in context.form_fields if field.type != "button"]
    if fields:
        sections.append(
            "Hints from the PDF's stored form data, which the image overrides. "
            "Fillable form fields on this page, with the values the PDF stores:\n"
            + "\n".join(_form_field_line(field, context) for field in fields)
        )
    if isinstance(guide, PromptText):
        sections.append((guide, None))
    elif guide:
        lines = [json.dumps(line, ensure_ascii=False) for line in guide]
        rendered = (
            "Spelling guide from the PDF's stored text, which the image overrides. "
            "The page's stored lines, in the order the PDF stores them, one JSON "
            "string per line:\n" + "\n".join(lines)
        )
        sections.append(
            (PromptText(kind="guide", sha256=fingerprint(rendered)), rendered)
        )
    return sections


def _review(*, styles: bool) -> str:
    """Write the verifier's review list.

    Parameters
    ----------
    styles
        Whether the run extracts styles and fills. With it on, the list also asks
        about styles in text and the fills of table cells and containers.

    Returns
    -------
    str
        The review list, in nine points.
    """

    text = (
        "words or lines missing, added or changed, text translated, corrected or "
        "completed, and styles missing, added or wrong, or written as marks in the text"
        if styles
        else "words or lines missing, added or changed, and text translated, corrected "
        "or completed"
    )
    cell_fills = ", cell fills missing, added or wrong" if styles else ""
    container_fills = ", and container fills missing, added or wrong" if styles else ""
    return f"""\
Review the extraction against the page image for:
1. Missing content: anything on the page that no item holds, especially near the \
edges and in the margins.
2. Extra content: items or text that are not on the page.
3. Text: {text}.
4. Merged or split items: two items run together as one, or one item cut into \
several.
5. Kinds, roles and labels: a table given as a figure, text or a container, a \
container given as a table, a caption given as a heading, a section title given as a \
caption or merged into another item, page furniture given as content, and labels \
that do not fit.
6. Reading order: items out of the order a reader reads the page in, for its writing \
direction and layout.
7. Tables: missing or merged rows or columns, a multiline cell split into rows, a \
grid read as a single column, wrong spans or header rows, blank cells filled \
in{cell_fills}. Check crossing handwriting, its fragments and order against the \
image, keeping marks and options separate.
8. Boxes on the wrong content, or far larger or smaller than it.
9. Missing figure descriptions, omitted or guessed text in any panel, fields with \
the wrong type, value or mark, prompts missing units, and containers or captions \
that point at the wrong items{container_fills}."""


def _review_text(
    *,
    context: PageContext,
    differences: Mapping[ExtractionHintName, list[CheckFailure]] | PromptText,
    extraction: str,
    failures: Mapping[ExtractionCheckName, list[CheckFailure]],
    guide: Sequence[str] | PromptText,
) -> PageMessage:
    """Render the submission and its two comparisons in the displayed order."""

    sections: list[_Section] = [
        *_page_text(context=context, guide=guide),
        "The extraction to review:\n" + extraction,
        "Checks it still fails, which a correction must pass:\n"
        + _listed(failures.values()),
    ]
    if isinstance(differences, PromptText):
        sections.append((differences, None))
    else:
        rendered = (
            "Differences from the hints, which the page image overrides:\n"
            + _listed(differences.values())
        )
        sections.append(
            (PromptText(kind="differences", sha256=fingerprint(rendered)), rendered)
        )
    sections.append(_images_line(context=context, review=True))
    return _message(sections)


def _rules(context: PageContext, *, guided: bool) -> str:
    """Write the rules an extraction follows, which both models get.

    Parameters
    ----------
    context
        The page's context, for how many pages before and after the page each
        request shows, and whether the run extracts styles and fills. With no
        neighboring pages the rules have no paragraph on them, and with the
        ``styles`` setting off they have no paragraph on styles.
    guided
        Whether the request sends a spelling guide. With one, the paragraphs on hints
        and on text from the image say the guide comes with the page, and the rules
        end with the guide's own paragraph. Without one, the rules are those of a run
        with ``advanced.extraction.spelling_guide`` off and never name the guide.

    Returns
    -------
    str
        The rules, the same for every page of a run that sends a guide, and for
        every page that sends none.
    """

    paragraphs = [_RULES_FIRST, _HINTS_WITH_GUIDE if guided else _HINTS]
    if context.neighbor_pages:
        paragraphs.append(
            f"Neighboring pages. {_NEIGHBORS_SHOWN[context.neighbor_pages]} The text "
            "right before each image says which page it shows, and each image is "
            "turned upright. The neighboring pages are for context only. They show how "
            "a box, table, list or paragraph that runs across the page's edge carries "
            "on. Give only the content of the page to extract, with no item, text, ref "
            "or box from a neighboring page."
        )
    paragraphs.append(_RULES_TEXT)
    if context.styles:
        paragraphs.append(_STYLES)
    paragraphs.append(_RULES_LAST)
    if guided:
        paragraphs.extend([_TEXT_FROM_IMAGE_WITH_GUIDE, _SPELLING_GUIDE])
    else:
        paragraphs.append(_TEXT_FROM_IMAGE)
    return "\n\n".join(paragraphs)


def _turn(rotation: Angle) -> str:
    """Say how a page's image was turned to show the page upright.

    Parameters
    ----------
    rotation
        The clockwise rotation applied to the image.

    Returns
    -------
    str
        One sentence.

    Examples
    --------
    >>> _turn(90)
    'The image was turned 90 degrees clockwise to show the page upright.'
    >>> _turn(0)
    'The image shows the page as it is displayed.'
    """

    if rotation:
        return (
            f"The image was turned {rotation} degrees clockwise to show the page "
            "upright."
        )
    return "The image shows the page as it is displayed."


def _with_user_instructions(system_message: str, instructions: str | None) -> str:
    """Add the user's instructions at the end of a system message, when there are any.

    Parameters
    ----------
    system_message
        pydelity's instructions.
    instructions
        The user's page extraction instructions, or ``None``.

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
        + "\n\nThe user's instructions for this PDF follow. They add to the rules "
        f"above and do not replace them.\n{instructions}"
    )


def extract_page(
    context: PageContext, *, guide: Sequence[str] | PromptText
) -> PromptPair:
    """Write the extraction model's messages for one page.

    Parameters
    ----------
    context
        The page's context.
    guide
        The page's spelling guide, from `pydelity.extracting.text_layer.guide_lines`;
        empty when the guide does not apply to the page. The instructions have the
        guide's rules only when it holds lines.

    Returns
    -------
    PromptPair
        The instructions, the same for every page of a run that sends a guide, and
        for every page that sends none, and the text sent with the page image, which
        ends by saying which image is the page to extract.
    """

    system_message = (
        "You read one page of a PDF from an image of it and give everything on the "
        "page as items in reading order. The image is the source of truth: give "
        "exactly what is on the page.\n\n"
        f"{_rules(context, guided=bool(guide))}\n\n{_labels(context.labels)}\n\n"
        "Your answer is checked by code for form and consistency, and you will be "
        "told what the checks found if one fails."
    )
    return PromptPair(
        system_message=_with_user_instructions(system_message, context.instructions),
        user_message=_message(
            [*_page_text(context, guide=guide), _images_line(context, review=False)]
        ),
    )


def neighbor_label(neighbor: Neighbor, *, context: PageContext) -> str:
    """Write the text sent right before a neighboring page's image.

    Parameters
    ----------
    neighbor
        A page one or two pages before or after the page to extract.
    context
        The context of the page to extract.

    Returns
    -------
    str
        Which side of the page to extract the neighbor is on and how far, its page
        number and index, how its image was turned, and that it is for context only.
    """

    side = "before" if neighbor.page_index < context.page_index else "after"
    gap = abs(neighbor.page_index - context.page_index)
    which = {1: "The page", 2: "Two pages"}[gap]
    return (
        f"{which} {side} the page to extract: page {neighbor.page_index + 1} of "
        f"{context.page_count}, at page index {neighbor.page_index}. "
        f"{_turn(neighbor.rotation)} It is for context only, and nothing from it goes "
        "in the answer."
    )


def review_chars(*, context: PageContext, guide: Sequence[str] | PromptText) -> int:
    """Count the characters a page's verifier reads, apart from the answer itself.

    Parameters
    ----------
    context
        What the page's prompts say about it.
    guide
        The page's words with their spelling, if they are sent.

    Returns
    -------
    int
        The number of characters, for the estimate.
    """

    instructions = _with_user_instructions(
        instructions=context.instructions,
        system_message=review_instructions(context=context, guided=bool(guide)),
    )
    details = _review_text(
        context=context, differences={}, extraction="", failures={}, guide=guide
    )
    return len(instructions) + len(details)


def review_instructions(context: PageContext, *, guided: bool) -> str:
    """Return the rules shared by the review request and its fingerprint."""

    return (
        "You review one page's extraction, made by another model, against an image "
        "of the page. You are not extracting the page from scratch: you are checking "
        "someone else's work and correcting it where it is wrong.\n\n"
        "Use the clean target to check the actual ink. Numbered copies show "
        "the submitted boxes, including on retries. Blue solid I outlines mark "
        "items and orange dashed C outlines mark containers. Use the legend's "
        "kind and position to identify each proposal even if refs repeat or "
        "are blank. Labels and leaders are review aids. Compare all four edges "
        "with the full extent of the intended content. Correct displaced or "
        "cut-off boxes, omitted invalid boxes and ambiguous refs.\n\n"
        f"{_review(styles=context.styles)}\n\n{_VERDICT}\n\n"
        f"The rules the extraction follows, which a correction follows too:\n\n"
        f"{_rules(context, guided=guided)}\n\n{_labels(context.labels)}"
    )


def verify_page(
    context: PageContext,
    *,
    answer: PageAnswer,
    differences: Mapping[ExtractionHintName, list[CheckFailure]] | PromptText,
    failures: Mapping[ExtractionCheckName, list[CheckFailure]],
    guide: Sequence[str] | PromptText,
) -> PromptPair:
    """Write the verifier's messages for one page's extraction.

    Parameters
    ----------
    context
        The page's context.
    answer
        The extraction to review.
    differences
        The extraction's differences from the hints, from
        `pydelity.extracting.validators.compare_with_hints`.
    failures
        The checks the extraction still fails, from
        `pydelity.extracting.validators.run_checks`.
    guide
        The page's spelling guide, from `pydelity.extracting.text_layer.guide_lines`;
        empty when the guide does not apply to the page. The instructions have the
        guide's rules only when it holds lines.

    Returns
    -------
    PromptPair
        The instructions, the same for every page of a run that sends a guide, and
        for every page that sends none, and the text sent with the page image: the
        page's details, the extraction, the checks it still fails, its differences
        from the hints, and which image is the page to extract.
    """

    system_message = review_instructions(context, guided=bool(guide))
    return PromptPair(
        system_message=_with_user_instructions(system_message, context.instructions),
        user_message=_review_text(
            context=context,
            differences=differences,
            extraction=json.dumps(answer.model_dump(mode="json"), ensure_ascii=False),
            failures=failures,
            guide=guide,
        ),
    )
