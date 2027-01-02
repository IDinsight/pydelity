"""Page extraction's checks and hints on a model's answer for one page.

Pydantic checks only the answer's shape. The checks test the answer against itself
and the page's profile. Labels fit the profile, each item holds the content its kind
needs and has a language when it holds text, each text's style pieces join to the
text, colors and fills are ``#rrggbb``, a figure shown in a table cell names a cell of
a table item on the page, boxes are well formed and on the page, no two items share a
box, and containers and captions point at real items. While retries remain,
an answer that fails a check is sent back to the model, unless the retry rule in
`pydelity.utils.check_retries` keeps it.

The hints compare the answer with what code measured or the survey found about the
page. They compare the reading order with the writing direction the survey found,
the page furniture the survey found with items of role artifact, and the page's
fillable form fields with its field items. On a page with a readable text layer, two
more hints compare the items' text with it, as runs of three characters, to find
text the answer dropped or added in any script. A third finds text items whose box
holds little of the stored text that matches them, since each stored line has a box
on the page. A piece of the answer's text with a
part in parentheses, such as a word followed by its ruby reading, is compared either
whole or with each part in parentheses on its own, whichever matches the text layer
better, since a PDF can store a reading as a line of its own. Another hint lists the
images the PDF places inside a table that no figure item covers. On a page whose text
is compared, while the run extracts styles and fills, the last two compare them. One
compares the bold, italic,
underline, strikethrough and color of the stored text with the answer's styles on
the matching text. The other compares the fills drawn behind stored lines with the
answer's cell fills, and those drawn behind boxes with its box fills. These
measurements can be wrong, and the model's reading of the page image decides. A hint
difference never sends an answer back. The page file records it, and the review list
shows it unless a verifier passed the page or its correction was kept.

The checks and hints use positions, names, Unicode forms and values only, never word
lists, and assume no writing direction other than the page's own. Each returns every
failure or difference it finds, so one retry message can name every failure and the
page file can record them all. One about a single item names the item's ref in its
message and in ``details["item_ref"]``.
"""

# Standard Library
import json
import math
import re

from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence
from difflib import SequenceMatcher
from itertools import pairwise
from typing import NamedTuple

# Package Library
from pydelity.config.schemas import is_language_tag
from pydelity.extracting.readings import grid_problems, resolved_readings
from pydelity.extracting.schemas import (
    MARKED_FIELD_TYPES,
    AnswerContainer,
    AnswerField,
    AnswerItem,
    AnswerTable,
    ColumnOrder,
    ExtractionCheckResult,
    ExtractionHintResult,
    Item,
    PageAnswer,
    PageContext,
    TextComparison,
    caption_page,
    field_values,
)
from pydelity.extracting.text_layer import (
    DrawnFill,
    PageText,
    StoredLine,
    StyledLine,
    comparison_form,
    trigrams,
)
from pydelity.review import (
    CheckFailure,
    ExtractionCheckName,
    ExtractionHintName,
    Reason,
    ReviewIssue,
    with_condition,
)
from pydelity.styles import (
    StylePiece,
    StyleRun,
    colors_alike,
    parse_color,
    parse_fill,
    runs_from_pieces,
)
from pydelity.surveying.schemas import Direction, FormField, ItemKind, ItemRole, Label
from pydelity.utils.check_retries import failure_groups
from pydelity.utils.fingerprints import fingerprint
from pydelity.utils.text import starts_with_bullet

# How far outside the 0-1000 grid a box may reach, in grid units, before it counts as
# off the page.
_BOX_TOLERANCE = 5

# How far, in grid units, an item must move across (or down, on a page written top to
# bottom) for a jump back against the reading flow to count as a new column or band.
_COLUMN_MOVE = 200

# How far, in grid units, an item or container may reach outside its container's box,
# and a page furniture line's center outside the artifact item that covers it.
_CONTAINER_TOLERANCE = 20

# The content fields an item may fill; its kind decides which (see `_KIND_FIELDS`).
_CONTENT_FIELDS = ("entries", "field", "figure", "latex", "table", "text")

# How many stretches or cells a style or fill difference names before counting the
# rest.
_DIFFERENCES_SHOWN = 5

# How the reading order hint's differences name the page's writing direction.
_DIRECTION_NAMES: dict[Direction, str] = {
    "ltr": "left to right",
    "rtl": "right to left",
    "ttb": "top to bottom",
}

# The share of a box's area a filled shape must cover to count as the box's fill.
_FILL_COVER = 0.5

# The roles whose items make up the page's reading flow, which the reading order hint
# follows. Asides, captions, footnotes and page furniture may sit anywhere.
_FLOW_ROLES = frozenset({ItemRole.BODY, ItemRole.HEADING, ItemRole.NAVIGATION})

# The share of a line's three-character runs that must be found for the line to count
# as present; a line with fewer found is a text difference.
_FOUND_SHARE = 0.5

# How many places a page furniture line's difference names before counting the rest.
_FURNITURE_PLACES_SHOWN = 3

# How far, in grid units, the next item in the flow may jump back against the reading
# direction without starting a new column or band.
_JUMP_BACK = 150

# The content fields each kind of item fills; every other content field is null.
_KIND_FIELDS: dict[ItemKind, frozenset[str]] = {
    ItemKind.CODE: frozenset({"text"}),
    ItemKind.FIELD: frozenset({"field"}),
    ItemKind.FIGURE: frozenset({"figure"}),
    ItemKind.FORMULA: frozenset({"latex", "text"}),
    ItemKind.LIST: frozenset({"entries"}),
    ItemKind.TABLE: frozenset({"table"}),
    ItemKind.TEXT: frozenset({"text"}),
}

# How much of a line a text difference quotes, in characters.
_LINE_SHOWN_CHARS = 100

# The fewest characters in a row a stored line and an answer text must share, in
# comparison form, for the style hint to compare their styles there.
_MIN_SHARED_CHARS = 3

# The fewest three-character runs a line must have for a text hint to judge it. A line
# of five letters or digits has three.
_MIN_TRIGRAMS = 3

# A numbered list marker at the start of a line: up to three digits or one letter,
# then "." or ")", optionally opened by "(", then whitespace, such as "1.", "12)" and
# "(b)".
_NUMBERED_MARKER = re.compile(r"\(?(?:\d{1,3}|[^\W\d_])[.)]\s")

# The profile's catch-all label, which every profile has.
_OTHER_LABEL = "other"

# A part of a line in parentheses, ASCII or full-width, with no parentheses inside it.
_PARENTHESIZED = re.compile(r"\(([^()]*)\)|\uff08([^\uff08\uff09]*)\uff09")

# The hints that compare the answer's styles and fills, which run only while the run
# extracts them.
_STYLE_HINTS: frozenset[ExtractionHintName] = frozenset(
    {"fills_differ", "styles_differ"}
)

# The styles the style hint compares besides color, each with how its message says a
# stretch has it.
_STYLE_NAMES = {
    "bold": "bold",
    "italic": "italic",
    "underline": "underlined",
    "strikethrough": "struck through",
}

# Checks an answer, or compares it with a hint, using the page's context and its text
# layer, and returns every failure or difference found.
type Check = Callable[[PageAnswer, PageContext, PageText], list[CheckFailure]]


# An answer text that a stored line may match: its item, where it sits in the item
# (from `_compared_texts`), the text, and the text in comparison form with the
# position in the text and the run of each of that form's characters (from
# `_styled_form`).
type _AnswerText = tuple[
    AnswerItem, str | None, str, str, list[int], list[StyleRun | None]
]


# How one character's style differs between the text layer and the answer: the style's
# name, then its value in the text layer and in the answer.
type _Difference = tuple[str, bool | str | None, bool | str | None]


class _Problem(NamedTuple):
    """Something wrong with part of an answer, for a check failure.

    Attributes
    ----------
    message
        What is wrong.
    condition
        Which constraint failed and where within the item.
    strict
        Whether its failure is strict, as `CheckFailure.strict` defines it.
    """

    message: str
    condition: str | None = None
    strict: bool = True


def _aligned_differences(
    line_form: str,
    line_styles: Sequence[StyleRun | None],
    *,
    form: str,
    styles: Sequence[StyleRun | None],
) -> dict[int, list[_Difference]]:
    """Compare the styles of a stored line and an answer text where their text agrees.

    The two are aligned as `difflib.SequenceMatcher` matches them, and only stretches
    of at least `_MIN_SHARED_CHARS` matching characters are compared, so a few
    letters that match by chance are not.

    Parameters
    ----------
    line_form
        The stored line in comparison form, read the way that matches the text.
    line_styles
        The run that covers each character of ``line_form``.
    form
        The answer text in comparison form.
    styles
        The run that covers each character of ``form``.

    Returns
    -------
    dict[int, list[_Difference]]
        For each position in ``form`` whose style differs, the differences, from
        `_style_differences`.
    """

    matcher = SequenceMatcher(None, line_form, form, autojunk=False)
    found = {}
    for block in matcher.get_matching_blocks():
        if block.size < _MIN_SHARED_CHARS:
            continue
        for offset in range(block.size):
            differences = _style_differences(
                line_styles[block.a + offset], styles[block.b + offset]
            )
            if differences:
                found[block.b + offset] = differences
    return found


def _answer_lines(answer: PageAnswer) -> list[tuple[str, str]]:
    """List the answer's lines of text that the text layer should hold.

    Split item text, list entries, table cells, field prompts and printed options
    at line breaks. Figure text, field values and formula text can come from images
    or form data, so they are left out.

    Parameters
    ----------
    answer
        The model's answer.

    Returns
    -------
    list[tuple[str, str]]
        Each line with its item's ref, in reading order.
    """

    lines = []
    for item in answer.items:
        pieces = [item.text] if item.kind != ItemKind.FORMULA else []
        pieces += [entry.text for entry in item.entries or []]
        if item.table is not None:
            pieces += [cell.text for row in item.table.rows for cell in row]
        if item.field is not None:
            pieces += _printed_field_texts(item.field)
        lines += [
            (item.ref, line) for piece in pieces if piece for line in piece.splitlines()
        ]
    return lines


def _answer_texts(answer: PageAnswer) -> list[_AnswerText]:
    """List every answer text that a stored line may match, in the answer's order.

    Parameters
    ----------
    answer
        The model's answer.

    Returns
    -------
    list[_AnswerText]
        Each item's texts from `_compared_texts`, each with its item and in
        comparison form.
    """

    return [
        (item, where, text, *_styled_form(text, runs))
        for item in answer.items
        for where, text, runs in _compared_texts(item)
    ]


def _answer_trigrams(answer: PageAnswer, stored: Counter[str]) -> Counter[str]:
    """Count the three-character runs of all of the answer's text.

    Parameters
    ----------
    answer
        The model's answer.
    stored
        The runs of the page's text layer, from `_stored_trigrams`, which decide how
        each piece with a part in parentheses is read.

    Returns
    -------
    Counter[str]
        The runs of every item's text, entries, cells, field prompts, options and
        values, figure text and formula text. Each piece is compared separately.
    """

    total: Counter[str] = Counter()
    for item in answer.items:
        for piece in _item_text(item).split("\n"):
            total += _piece_trigrams(piece, stored=stored)
    return total


def _area(box: Sequence[int]) -> int:
    """Measure a box's area on the grid.

    Parameters
    ----------
    box
        The box, as ``[x0, y0, x1, y1]``.

    Returns
    -------
    int
        Its area; 0 for a box without four values or with no width or height.

    Examples
    --------
    >>> _area([100, 40, 300, 60]), _area([5, 5, 5])
    (4000, 0)
    """

    if len(box) != 4:  # noqa: PLR2004 - a box has four values
        return 0
    return max(box[2] - box[0], 0) * max(box[3] - box[1], 0)


def _backward_jump(
    previous: AnswerItem,
    item: AnswerItem,
    *,
    column_order: ColumnOrder | None,
    direction: Direction,
) -> str | None:
    """Tell whether the next item jumps back against the flow without a new column.

    Parameters
    ----------
    previous
        The item before, in the reading flow.
    item
        The next item in the flow.
    column_order
        The order the page's columns of vertical text are read in, for ``ttb``.
    direction
        The page's writing direction.

    Returns
    -------
    str | None
        How the next item moves against the flow, or ``None`` when the step from one
        item to the next fits the direction.
    """

    (px0, py0, px1, _), (x0, y0, x1, _) = previous.box, item.box
    if direction in {"ltr", "rtl"}:
        up = py0 - y0
        # A new column starts to the right of the last one on ltr pages, to its left
        # on rtl pages; right-to-left columns line up on their right edges.
        across = x0 - px0 if direction == "ltr" else px1 - x1
        side = "right" if direction == "ltr" else "left"
        if up > _JUMP_BACK and across < _COLUMN_MOVE:
            return (
                f"starts {up} units above item {previous.ref!r}, which comes before "
                f"it, without a move of {_COLUMN_MOVE} units to the {side} to a new "
                "column"
            )
        return None

    if column_order is None:
        return None
    # Vertical columns run right to left or left to right; a new band starts lower.
    against = x1 - px1 if column_order == "right_to_left" else px0 - x0
    side = "right" if column_order == "right_to_left" else "left"
    down = y0 - py0
    if against > _JUMP_BACK and down < _COLUMN_MOVE:
        return (
            f"lies {against} units to the {side} of item {previous.ref!r}, which "
            f"comes before it, without a move of {_COLUMN_MOVE} units down to a new "
            "band"
        )
    return None


def _best_text(
    line_form: str,
    *,
    box: Sequence[int],
    boxes: Sequence[Sequence[int]],
    held: Sequence[Counter[str]],
) -> tuple[int | None, bool]:
    """Pick the answer text a stored line matches, and which way the line reads.

    The line matches the text that holds the largest share of its three-character
    runs, read forward or reversed as the text hints read lines. Among the texts with
    that share, the one whose item's box is nearest the line's center matches. When
    two or more texts have both the same share and the same distance, the line
    matches none of them, since its text cannot tell which it belongs to. The cells of
    one table share the table's box, so a line printed in several of its cells
    matches none. A line with fewer than `_MIN_TRIGRAMS` runs, or whose largest share
    is below `_FOUND_SHARE`, matches no text.

    Parameters
    ----------
    line_form
        The stored line in comparison form.
    box
        The stored line's box on the grid.
    boxes
        The box of each answer text's item.
    held
        Each answer text's runs.

    Returns
    -------
    tuple[int | None, bool]
        The position of the matching text, or ``None``, and whether the line reads
        reversed.

    Examples
    --------
    Two cells of one table that both hold all of a line match none of it, and a cell
    that holds more of a line than the other does matches it:

    >>> table = [100, 100, 900, 500]
    >>> held = [trigrams("somedehydration"), trigrams("nodehydration")]
    >>> _best_text("dehydration", box=[500, 300, 600, 320], boxes=[table, table],
    ...     held=held)
    (None, False)
    >>> _best_text("somedehydration", box=[500, 300, 600, 320],
    ...     boxes=[table, table], held=held)
    (0, False)
    """

    forward, backward = trigrams(line_form), trigrams(line_form[::-1])
    if forward.total() < _MIN_TRIGRAMS:
        return None, False
    center = _center(box)
    scores = []
    for index, runs in enumerate(held):
        ahead, behind = _found_share(forward, runs), _found_share(backward, runs)
        scores.append(
            (
                max(ahead, behind),
                -_distance(boxes[index], center),
                index,
                behind > ahead,
            )
        )
    best = max(scores, default=None, key=lambda score: score[:2])
    if best is None or best[0] < _FOUND_SHARE:
        return None, False
    if sum(score[:2] == best[:2] for score in scores) > 1:
        return None, False
    return best[2], best[3]


def _box_problem(box: Sequence[int]) -> Reason | None:
    """Tell what is wrong with a box on the 0-1000 grid, if anything.

    Parameters
    ----------
    box
        The box as answered.

    Returns
    -------
    Reason | None
        What is wrong, or ``None`` for four values with ``x0 < x1`` and ``y0 < y1``
        inside the grid, within `_BOX_TOLERANCE`.
    """

    if len(box) != 4:  # noqa: PLR2004 - a box has four values
        return Reason(
            condition="box_length", message=f"has {len(box)} values instead of 4"
        )
    x0, y0, x1, y1 = box
    if not (x0 < x1 and y0 < y1):
        return Reason(condition="box_order", message="needs x0 < x1 and y0 < y1")
    low, high = -_BOX_TOLERANCE, 1000 + _BOX_TOLERANCE
    if any(not low <= value <= high for value in box):
        return Reason(
            condition="outside_page",
            message="reaches outside the page; values run from 0 to 1000",
        )
    if max(0, x0) >= min(1000, x1) or max(0, y0) >= min(1000, y1):
        return Reason(condition="collapsed", message="collapses at the page edge")
    return None


def _caption_problems(
    item: AnswerItem, *, roles: Mapping[str, ItemRole]
) -> list[Reason]:
    """List what is wrong with the items a caption names.

    Parameters
    ----------
    item
        The caption.
    roles
        Each item's role by ref, for the items on the page.

    Returns
    -------
    list[Reason]
        What is wrong: no item named on this page or the next or previous one, a
        ref named more than once, or refs that are not items on the page, are
        captions or are the caption itself.

    Examples
    --------
    >>> roles = {"c1": ItemRole.CAPTION, "t1": ItemRole.BODY, "t2": ItemRole.BODY}
    >>> caption = AnswerItem.model_construct(caption_of=["t1", "t2"], ref="c1")
    >>> _caption_problems(caption, roles=roles)
    []
    >>> caption = AnswerItem.model_construct(caption_of=["t1", "t1", "c1"], ref="c1")
    >>> len(_caption_problems(caption, roles=roles))
    2
    >>> caption = AnswerItem.model_construct(
    ...     caption_of=None, caption_of_page="after", ref="c1"
    ... )
    >>> _caption_problems(caption, roles=roles)
    []
    """

    if not item.caption_of:
        if item.caption_of_page is not None:
            return []
        return [
            Reason(
                condition="no_target",
                message=f"has caption_of {item.caption_of!r} and caption_of_page null, "
                "but it needs caption_of to list the refs of the items on this page "
                "it captions, or caption_of_page to say that the table or figure it "
                "names is on the page before or after",
            )
        ]
    problems = []
    counts = Counter(item.caption_of)
    repeated = [ref for ref, count in counts.items() if count > 1]
    if repeated:
        problems.append(
            Reason(
                condition="duplicate_target",
                message=f"names {', '.join(map(repr, repeated))} more than once in "
                "caption_of. Name each item once",
            )
        )
    wrong = [
        ref
        for ref in counts
        if ref == item.ref or roles.get(ref) in {None, ItemRole.CAPTION}
    ]
    if wrong:
        problems.append(
            Reason(
                condition="invalid_target",
                message=f"names {', '.join(map(repr, wrong))} in caption_of, but "
                "caption_of may name only items on this page that are not captions, "
                "and not the caption itself",
            )
        )
    return problems


def _cell_fill_phrases(
    item: AnswerItem,
    *,
    cell_lines: Mapping[str, Sequence[StyledLine]],
    fills: Sequence[DrawnFill],
) -> list[str]:
    """Describe each cell of a table item whose fill differs from the drawn fill.

    A cell is compared only when `_cell_fills` measures it. Its drawn fill is the one
    under most of its matched lines, and under the first of them on a tie.

    Parameters
    ----------
    item
        The table item.
    cell_lines
        The styled lines matched with each cell, by where the cell sits, such as
        ``row 2, cell 1``, from `_line_matches`.
    fills
        The page's filled shapes.

    Returns
    -------
    list[str]
        One phrase per cell whose fill differs, from `_fill_phrase`, in reading
        order.
    """

    phrases = []
    rows = [] if item.table is None else item.table.rows
    for row_number, row in enumerate(rows, start=1):
        for cell_number, cell in enumerate(row, start=1):
            place = f"row {row_number}, cell {cell_number}"
            measured = _cell_fills(cell_lines.get(place, []), box=item.box, fills=fills)
            if not measured:
                continue
            drawn = Counter(measured).most_common(1)[0][0]
            given = parse_fill(cell.fill)
            if _colors_differ(drawn, given):
                phrases.append(_fill_phrase(place, drawn=drawn, given=given))
    return phrases


def _cell_fills(
    lines: Sequence[StyledLine], *, box: Sequence[int], fills: Sequence[DrawnFill]
) -> list[str | None]:
    """Measure the drawn fill under each stored line matched with a table cell.

    Only lines whose center lies in the table's box, within `_CONTAINER_TOLERANCE`,
    are measured. A line's fill is that of the smallest filled shape that holds its
    center, ``None`` for a shape that is no fill. A fill that holds the whole table's
    box lies behind the table rather than the cell, so then the cell is not measured.

    Parameters
    ----------
    lines
        The styled lines matched with the cell, from `_line_matches`.
    box
        The table item's box on the grid.
    fills
        The page's filled shapes.

    Returns
    -------
    list[str | None]
        The fill under each measured line, ``None`` for a line with none; empty when
        no line is measured or the cell is not measured.
    """

    measured = []
    for line in lines:
        if not _covers(box, _center(line.box)):
            continue
        fill = _holding_fill(line.box, fills)
        if fill is not None and fill.color is not None and _inside(box, fill.box):
            return []
        measured.append(None if fill is None else fill.color)
    return measured


def _center(box: Sequence[int]) -> tuple[float, float]:
    """Find the middle of a box.

    Parameters
    ----------
    box
        The box, as ``[x0, y0, x1, y1]``.

    Returns
    -------
    tuple[float, float]
        Its center.

    Examples
    --------
    >>> _center([100, 40, 300, 60])
    (200.0, 50.0)
    """

    return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)


def _collapse(text: str | None) -> str:
    """Collapse whitespace, so values that differ only in spacing compare equal.

    Parameters
    ----------
    text
        The text, or ``None``.

    Returns
    -------
    str
        The words joined by single spaces; empty for ``None``.
    """

    return " ".join((text or "").split())


def _colors_differ(first: str | None, second: str | None) -> bool:
    """Tell whether two colors, either of which may be missing, differ.

    Parameters
    ----------
    first
        One color as ``#rrggbb``, or ``None``.
    second
        The other.

    Returns
    -------
    bool
        Whether one is ``None`` and the other is not, or the two are not alike as
        `pydelity.styles.colors_alike` decides.

    Examples
    --------
    >>> _colors_differ("#f4b6c2", "#f0bcc4"), _colors_differ(None, "#fff2cc")
    (False, True)
    """

    if first is None or second is None:
        return first != second
    return not colors_alike(first, second)


def _compared_texts(item: AnswerItem) -> list[tuple[str | None, str, list[StyleRun]]]:
    """List an item's texts that a stored line may match, each with its runs.

    These are the item's text, its list entries, its table cells, the text printed in
    its figure, and its field's prompt, value and options. The options are left out
    when ``option_styles`` does not have one entry per option. A text whose pieces do
    not join to it is left out too, since the content check fails it.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    list[tuple[str | None, str, list[StyleRun]]]
        Where each text sits, for a message, which is ``None`` for the item's own
        text, then the text and its runs.
    """

    texts = [(None, item.text, item.styles)]
    texts += [
        (f"entry {number}", entry.text, entry.styles)
        for number, entry in enumerate(item.entries or [], start=1)
    ]
    rows = [] if item.table is None else item.table.rows
    texts += [
        (f"row {row_number}, cell {cell_number}", cell.text, cell.styles)
        for row_number, row in enumerate(rows, start=1)
        for cell_number, cell in enumerate(row, start=1)
    ]
    if item.figure is not None:
        texts.append(("the figure", item.figure.text, item.figure.styles))
    field = item.field
    if field is not None:
        texts += [
            ("the prompt", field.prompt, field.prompt_styles),
            ("the value", field.value, field.value_styles),
        ]
        _, options = field_values(field)
        if len(field.option_styles) == len(options):
            texts += [
                (f"option {number}", option, pieces)
                for number, (option, pieces) in enumerate(
                    zip(options, field.option_styles, strict=True), start=1
                )
            ]
    return [
        (where, text, runs_from_pieces(pieces, text=text))
        for where, text, pieces in texts
        if text and (not pieces or "".join(piece.text for piece in pieces) == text)
    ]


def _container_cycles(containers: Sequence[AnswerContainer]) -> list[str]:
    """Find the containers that sit, directly or not, inside themselves.

    Parameters
    ----------
    containers
        The answer's containers.

    Returns
    -------
    list[str]
        The refs of the containers on a cycle, in answer order.
    """

    parents = {container.ref: container.container for container in containers}
    looped = []
    for container in containers:
        seen = {container.ref}
        parent = container.container
        while parent is not None and parent in parents and parent not in seen:
            seen.add(parent)
            parent = parents[parent]
        if parent == container.ref:
            looped.append(container.ref)
    return looped


def _covering_fill(box: Sequence[int], fills: Sequence[DrawnFill]) -> DrawnFill | None:
    """Find the filled shape behind a box.

    Parameters
    ----------
    box
        The box on the grid.
    fills
        The page's filled shapes.

    Returns
    -------
    DrawnFill | None
        The smallest shape that covers at least `_FILL_COVER` of the box's area, or
        ``None`` when none does. The shape has no color when it is white or the
        color of the page's background.
    """

    area = _area(box)
    covering = [
        fill for fill in fills if area and _overlap(fill.box, box) >= _FILL_COVER * area
    ]
    return min(covering, key=lambda fill: _area(fill.box), default=None)


def _covers(box: Sequence[int], point: tuple[float, float]) -> bool:
    """Tell whether a point lies inside a box, or past its edges by the tolerance.

    Parameters
    ----------
    box
        The box, as ``[x0, y0, x1, y1]`` on the grid.
    point
        The point on the grid.

    Returns
    -------
    bool
        Whether the point is inside the box widened by `_CONTAINER_TOLERANCE` on
        every side.
    """

    reach = _CONTAINER_TOLERANCE
    return (
        box[0] - reach <= point[0] <= box[2] + reach
        and box[1] - reach <= point[1] <= box[3] + reach
    )


def _distance(box: Sequence[int], point: tuple[float, float]) -> float:
    """Measure how far a point lies outside a box.

    Parameters
    ----------
    box
        The box, as ``[x0, y0, x1, y1]`` on the grid.
    point
        The point on the grid.

    Returns
    -------
    float
        0 when the point is inside the box or on its edge, else the distance to the
        nearest point of the box; infinite for a box without four values.

    Examples
    --------
    >>> box = [100, 100, 300, 200]
    >>> _distance(box, (200, 150)), _distance(box, (0, 100))
    (0.0, 100.0)
    """

    if _box_problem(box) is not None:
        return math.inf
    x0, y0, x1, y1 = box
    across = max(x0 - point[0], 0.0, point[0] - x1)
    down = max(y0 - point[1], 0.0, point[1] - y1)
    return math.hypot(across, down)


def _failure(  # noqa: PLR0913 - each fact a failure records
    check: ExtractionCheckName | ExtractionHintName,
    message: str,
    *,
    condition: str | None = None,
    context: PageContext,
    item_ref: str | None = None,
    strict: bool = True,
) -> CheckFailure:
    """Make a failure or difference whose message starts with the check's name.

    Parameters
    ----------
    check
        The check that failed, or the hint the answer differs from.
    message
        What is wrong, or what differs.
    condition
        The cause when the same check can fail in several ways at this location.
    context
        The page's context, for its index.
    item_ref
        The ref of the item or container the problem is about, if one.
    strict
        Whether the failure is strict, as `CheckFailure.strict` defines it. False
        for a hint difference.

    Returns
    -------
    CheckFailure
        The failure, with the ref in ``details["item_ref"]`` and no ``left_because``.
    """

    return with_condition(
        CheckFailure(
            details={"item_ref": item_ref},
            left_because=None,
            message=f"{check}: {message}",
            page_index=context.page_index,
            strict=strict,
        ),
        condition,
    )


def _field_mismatch(
    name: str, fields: Sequence[FormField], items: Sequence[AnswerItem]
) -> str | None:
    """Compare a form field's widgets on the page with the field items naming it.

    Parameters
    ----------
    name
        The form field's name.
    fields
        Its widgets on the page, such as each button of a radio group.
    items
        The field items whose ``fillable_name`` is the field's name.

    Returns
    -------
    str | None
        What differs, or ``None`` when there are as many items as widgets with the
        same checked states, or the same values with whitespace collapsed.
    """

    if len(items) != len(fields):
        return (
            f"the form field {name!r} is on the page {len(fields)} time(s), but "
            f"{len(items)} field item(s) name it in fillable_name"
        )
    answered = [item.field for item in items if item.field is not None]
    if fields[0].type in {"checkbox", "radio"}:
        if any(field.checked is None for field in fields):
            return None
        expected = sorted(bool(field.checked) for field in fields)
        got = sorted(bool(field.checked) for field in answered)
        what = "the checked states"
    else:
        if any(field.value is None for field in fields):
            return None
        expected = sorted(_collapse(field.value) for field in fields)
        got = sorted(_collapse(field.value) for field in answered)
        what = "the values"
    if expected == got:
        return None
    return (
        f"the PDF stores {what} {expected} for the form field {name!r}, but its field "
        f"items say {got}"
    )


def _field_problems(field: AnswerField) -> list[_Problem]:
    """Check the declared field type independently of any PDF widget hints."""

    checked, options = field_values(field)
    kind = field.field_type
    problems = []
    if kind in MARKED_FIELD_TYPES and field.checked is None:
        problems.append(
            _Problem(
                condition="missing_checked",
                message=f"is a {kind} field without checked",
            )
        )
    if field.checked is not checked:
        problems.append(
            _Problem(
                condition="unexpected_checked",
                message=f"is a {kind} field, so checked must be null",
            )
        )
    if field.options != options:
        problems.append(
            _Problem(
                condition="unexpected_options",
                message=f"is a {kind} field, so options must be empty",
            )
        )
    return problems


def _figure_boxes_disjoint(
    figure: AnswerItem | Item, *, table: AnswerItem | Item
) -> bool:
    """Check whether a gap separates the figure and its proposed table.

    Parameters
    ----------
    figure
        The figure in the answer or saved page.
    table
        The table it names in the same coordinate system.

    Returns
    -------
    bool
        Whether two valid boxes are separated along either axis. A malformed
        box or its full-page replacement gives no evidence about the link.
    """

    def box(item: AnswerItem | Item) -> Sequence[float] | None:
        """Use the submitted grid or its valid conversion to page points."""

        if isinstance(item, AnswerItem):
            return item.box if _box_problem(item.box) is None else None
        if not item.bbox_valid:
            return None
        match item.bbox:
            case [x0, y0, x1, y1] if (
                0 <= x0 < x1 < math.inf and 0 <= y0 < y1 < math.inf
            ):
                return item.bbox
        return None

    picture = box(figure)
    grid = box(table)
    if picture is None or grid is None:
        return False
    return any(
        picture[axis + 2] < grid[axis] or grid[axis + 2] < picture[axis]
        for axis in (0, 1)
    )


def _fill_phrase(place: str, *, drawn: str | None, given: str | None) -> str:
    """Describe a cell or box whose fill differs from the drawn fill.

    Parameters
    ----------
    place
        The cell or box, such as ``row 2, cell 1``.
    drawn
        The drawn fill, or ``None``.
    given
        The answer's fill, or ``None``.

    Returns
    -------
    str
        The phrase.

    Examples
    --------
    >>> _fill_phrase("row 2, cell 1", drawn="#f4b6c2", given=None)
    'row 2, cell 1 has no fill in the answer but a drawn fill of #f4b6c2'
    """

    answer = "no fill" if given is None else f"the fill {given}"
    measured = "no drawn fill" if drawn is None else f"a drawn fill of {drawn}"
    return f"{place} has {answer} in the answer but {measured}"


def _found_share(runs: Counter[str], available: Counter[str]) -> float:
    """Measure the share of some runs that are available.

    Parameters
    ----------
    runs
        The runs to look for.
    available
        The runs on the other side.

    Returns
    -------
    float
        The share of the runs found, from 0 to 1; 0 when there are no runs.
    """

    total = runs.total()
    return (runs & available).total() / total if total else 0.0


def _has_text(item: AnswerItem) -> bool:
    """Tell whether an item holds any text, and so needs a language.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    bool
        Whether any of its text, entries, cells, figure text or field text is not
        blank.
    """

    return bool(_item_text(item).strip())


def _heading_and_list(text: str) -> bool:
    r"""Tell whether a table cell's text holds a heading line followed by list lines.

    Blank lines are skipped.

    Parameters
    ----------
    text
        The cell's text.

    Returns
    -------
    bool
        Whether a line that does not start with a list marker is followed directly
        by at least two lines that do.

    Examples
    --------
    >>> _heading_and_list("Safety\n- Wear gloves\n\n- Wash hands")
    True
    >>> _heading_and_list("Steps\n1. Mix\n(b) Pour"), _heading_and_list("- Mix\n- Pour")
    (True, False)
    """

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    marked = [_starts_with_marker(line) for line in lines]
    return any(
        not first and second and third
        for first, second, third in zip(marked, marked[1:], marked[2:], strict=False)
    )


def _holding_fill(box: Sequence[int], fills: Sequence[DrawnFill]) -> DrawnFill | None:
    """Find the filled shape behind a stored line.

    Parameters
    ----------
    box
        The line's box on the grid.
    fills
        The page's filled shapes.

    Returns
    -------
    DrawnFill | None
        The smallest shape that holds the center of the box, edges included, or
        ``None`` when none does. The shape has no color when it is white or the
        color of the page's background.
    """

    center = _center(box)
    holding = [fill for fill in fills if _distance(fill.box, center) == 0]
    return min(holding, key=lambda fill: _area(fill.box), default=None)


def _inside(inner: Sequence[int], outer: Sequence[int]) -> bool:
    """Tell whether a box lies inside another, within `_CONTAINER_TOLERANCE`.

    Parameters
    ----------
    inner
        The box that should be inside.
    outer
        The container's box.

    Returns
    -------
    bool
        Whether every edge of ``inner`` is inside ``outer`` or past it by at most the
        tolerance.
    """

    reach = _CONTAINER_TOLERANCE
    return (
        inner[0] >= outer[0] - reach
        and inner[1] >= outer[1] - reach
        and inner[2] <= outer[2] + reach
        and inner[3] <= outer[3] + reach
    )


def _item_content_problems(item: AnswerItem) -> list[_Problem]:
    """List what is wrong with an item's content for its kind.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    list[_Problem]
        What is wrong, such as a field its kind does not use being set, then what is
        wrong with its styles and fills (see `_style_problems`). Each is strict
        except two of a table's problems (see `_table_problems`).
    """

    used = _KIND_FIELDS[item.kind]
    problems = [
        _Problem(
            condition=f"unexpected:{name}",
            message=f"sets {name}, which a {item.kind} item does not use",
        )
        for name in extra_content(item)
    ]
    problems += [
        _Problem(
            condition=f"missing:{name}",
            message=f"has no {name}, which a {item.kind} item needs",
        )
        for name in sorted(used)
        if getattr(item, name) is None
    ]
    if "text" in used and item.text is not None and not item.text.strip():
        problems.append(_Problem(condition="blank_text", message="has blank text"))
    if item.latex is not None and not item.latex.strip():
        problems.append(_Problem(condition="blank_latex", message="has blank latex"))
    if item.entries is not None:
        if not item.entries:
            problems.append(
                _Problem(condition="empty_list", message="is a list with no entries")
            )
        invalid = [
            (index, not entry.text.strip(), entry.level < 0)
            for index, entry in enumerate(item.entries)
            if not entry.text.strip() or entry.level < 0
        ]
        if invalid:
            problems.append(
                _Problem(
                    condition=fingerprint(["invalid_entries", invalid]),
                    message="has a list entry with blank text or a level below 0",
                )
            )
    if item.table is not None:
        problems += [
            _Problem(
                condition=problem.condition,
                message=f"has a table that {problem.message}",
                strict=problem.strict,
            )
            for problem in _table_problems(item.table)
        ]
    if item.figure is not None and not item.figure.description.strip():
        problems.append(
            _Problem(
                condition="blank_description",
                message="is a figure with a blank description",
            )
        )
    if item.field is not None:
        problems += _field_problems(item.field)
    return problems + _style_problems(item)


def _item_text(item: AnswerItem) -> str:
    """Join all of an item's text: text, entries, cells, figure and field text.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    str
        Each piece of text on its own line.
    """

    parts = [item.text, item.latex]
    parts += [entry.text for entry in item.entries or []]
    if item.table is not None:
        parts += [cell.text for row in item.table.rows for cell in row]
    if item.figure is not None:
        parts.append(item.figure.text)
    if item.field is not None:
        parts += _printed_field_texts(item.field)
        parts.append(item.field.value)
    return "\n".join(part for part in parts if part)


def _joined(words: Sequence[str]) -> str:
    """Join words or phrases for a message.

    Parameters
    ----------
    words
        The words, at least one.

    Returns
    -------
    str
        The words, the last two joined by ``and``.

    Examples
    --------
    >>> _joined(["bold", "italic", "underlined"])
    'bold, italic and underlined'
    """

    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def _label_fits(item: AnswerItem, label: Label, labels: Sequence[Label]) -> bool:
    """Tell whether a label from the profile fits an item.

    Parameters
    ----------
    item
        The item.
    label
        The item's label, found in the profile.
    labels
        The profile's labels.

    Returns
    -------
    bool
        Whether the label's role is the item's role and its kinds include the item's
        kind, or the label is ``other`` and no other label fits the item.
    """

    if label.role == item.role and item.kind in label.kinds:
        return True
    return label.name.casefold() == _OTHER_LABEL and not _matching_labels(item, labels)


def _language_problems(item: AnswerItem) -> list[Reason]:
    """Find what is wrong with an item's language tags.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    list[Reason]
        One message for an invalid language tag or for text with no language, and
        one for a figure's description language that is not a valid tag; empty
        when the tags are fine.
    """

    problems = []
    if item.language is not None and not is_language_tag(item.language):
        problems.append(
            Reason(
                condition="invalid_language",
                message=f"item {item.ref!r} has the language {item.language!r}, which "
                'is not a valid BCP-47 tag, such as "en" or "ar"',
            )
        )
    elif item.language is None and _has_text(item):
        problems.append(
            Reason(
                condition="missing_language",
                message=f"item {item.ref!r} has text but no language",
            )
        )
    figure = item.figure
    if figure is not None and not is_language_tag(figure.description_language):
        problems.append(
            Reason(
                condition="description_language",
                message=f"item {item.ref!r} has the description language "
                f"{figure.description_language!r}, which is not a valid BCP-47 tag, "
                'such as "en" or "ar"',
            )
        )
    return problems


def _layer_trigrams(
    text_lines: Sequence[StoredLine], answer_trigrams: Counter[str]
) -> list[Counter[str]]:
    """Count each text-layer line's three-character runs, read the way that matches.

    Some PDFs store right-to-left text in visual order, reversed. A line counts in
    reverse when its reversed text shares more runs with the answer than its stored
    text does.

    Parameters
    ----------
    text_lines
        The page's text-layer lines, with their grid boxes.
    answer_trigrams
        The runs of the answer's text, from `_answer_trigrams`.

    Returns
    -------
    list[Counter[str]]
        Each line's runs, in the line's order.
    """

    counted = []
    for line in text_lines:
        form = comparison_form(line.text)
        forward, backward = trigrams(form), trigrams(form[::-1])
        found_forward = sum((forward & answer_trigrams).values())
        found_backward = sum((backward & answer_trigrams).values())
        counted.append(backward if found_backward > found_forward else forward)
    return counted


def _line_matches(
    texts: Sequence[_AnswerText], lines: Sequence[StyledLine]
) -> list[tuple[int, bool] | None]:
    """Match each styled line of the text layer with one answer text at most.

    Both the style hint and the fill hint match lines this way, as `_best_text`
    decides.

    Parameters
    ----------
    texts
        The answer's texts, from `_answer_texts`.
    lines
        The page's styled lines.

    Returns
    -------
    list[tuple[int, bool] | None]
        For each line, in the lines' order, the position in ``texts`` of the text it
        matches and whether it reads reversed, or ``None`` when it matches none.
    """

    boxes = [item.box for item, *_ in texts]
    held = [trigrams(form) for _, _, _, form, _, _ in texts]
    matches = []
    for line in lines:
        line_form = _styled_form(line.text, line.runs)[0]
        index, reverse = _best_text(line_form, box=line.box, boxes=boxes, held=held)
        matches.append(None if index is None else (index, reverse))
    return matches


def _listed_parts(phrases: Sequence[str]) -> str:
    """Join a difference's phrases, naming at most `_DIFFERENCES_SHOWN` of them.

    Parameters
    ----------
    phrases
        The phrases, in order.

    Returns
    -------
    str
        The first phrases joined by semicolons, then how many more there are.

    Examples
    --------
    >>> _listed_parts([f"cell {number}" for number in range(1, 8)])
    'cell 1; cell 2; cell 3; cell 4; cell 5; and 2 more'
    """

    shown = "; ".join(phrases[:_DIFFERENCES_SHOWN])
    rest = len(phrases) - _DIFFERENCES_SHOWN
    return f"{shown}; and {rest} more" if rest > 0 else shown


def _matching_labels(item: AnswerItem, labels: Sequence[Label]) -> list[Label]:
    """List the profile's labels, other than ``other``, that fit an item.

    Parameters
    ----------
    item
        The item.
    labels
        The profile's labels.

    Returns
    -------
    list[Label]
        The labels whose role is the item's role and whose kinds include its kind.
    """

    return [
        label
        for label in labels
        if label.name.casefold() != _OTHER_LABEL
        and label.role == item.role
        and item.kind in label.kinds
    ]


def _overlap(first: Sequence[int], second: Sequence[int]) -> int:
    """Measure the area two boxes share on the grid.

    Parameters
    ----------
    first
        One box, as ``[x0, y0, x1, y1]``.
    second
        The other.

    Returns
    -------
    int
        The area of the part inside both; 0 when they do not overlap.

    Examples
    --------
    >>> _overlap([0, 0, 100, 100], [50, 50, 200, 200])
    2500
    """

    if len(first) != 4 or len(second) != 4:  # noqa: PLR2004 - a box has four values
        return 0
    return _area(
        [
            max(first[0], second[0]),
            max(first[1], second[1]),
            min(first[2], second[2]),
            min(first[3], second[3]),
        ]
    )


def _piece_problems(
    pieces: Sequence[StylePiece] | None, *, text: str | None, where: str
) -> list[Reason]:
    """List what is wrong with the pieces that give a text's styles.

    An empty list of pieces counts as no styles, like null.

    Parameters
    ----------
    pieces
        The pieces, or ``None``.
    text
        The text they style, or ``None``.
    where
        What holds the pieces, for the message, such as ``styles``.

    Returns
    -------
    list[Reason]
        What is wrong, each as a clause after the item's name: pieces given for a
        null text, pieces that do not join to the text, and each color that is not
        ``#rrggbb``.
    """

    if not pieces:
        return []
    if text is None:
        return [
            Reason(
                condition="styles_without_text",
                message=f"has {where} for a null text; give null styles for a null "
                "text",
            )
        ]
    problems = []
    joined = "".join(piece.text for piece in pieces)
    if joined != text:
        problems.append(
            Reason(
                condition="style_text",
                message=f"has {where} whose pieces join to {_quoted(joined)}, not to "
                f"the text {_quoted(text)}; split the text itself into pieces, so that "
                "joined they give the text character for character",
            )
        )
    problems += [
        Reason(
            condition=f"color:{index}",
            message=f"has {where} with the color {piece.color!r}, which is not #rrggbb",
        )
        for index, piece in enumerate(pieces)
        if piece.color is not None and parse_color(piece.color) is None
    ]
    return problems


def _piece_trigrams(piece: str, *, stored: Counter[str]) -> Counter[str]:
    """Count a piece of answer text's runs, read whole or split at its parentheses.

    A piece with a part in parentheses, such as a word followed by its ruby reading,
    has two forms. One is the whole piece. The other is the text outside the
    parentheses, joined, and each part in parentheses on its own, so no run spans a
    parenthesis. The split form is used when a larger share of its runs is in the
    text layer, such as when the PDF stores the reading as a line of its own.
    Otherwise, and for a piece with no parentheses, the whole piece is used, so no run
    is counted twice.

    Parameters
    ----------
    piece
        One line of the answer's text.
    stored
        The runs of the page's text layer, from `_stored_trigrams`.

    Returns
    -------
    Counter[str]
        The runs of the form chosen.

    Examples
    --------
    >>> stored = _stored_trigrams([StoredLine("Reiwa", (0, 0, 9, 9)),
    ...     StoredLine("reading", (0, 9, 9, 18))])
    >>> sorted(_piece_trigrams("Reiwa (reading)", stored=stored))
    ['adi', 'din', 'ead', 'eiw', 'ing', 'iwa', 'rea', 'rei']

    The whole piece would also have ``war`` and ``are``, which span the parenthesis.
    The text layer has neither, so the split form is used.
    """

    whole = trigrams(comparison_form(piece))
    parts = _split_at_parentheses(piece)
    if len(parts) == 1:
        return whole
    split = sum((trigrams(comparison_form(part)) for part in parts), Counter())
    if _found_share(split, stored) > _found_share(whole, stored):
        return split
    return whole


def _printed_field_texts(field: AnswerField) -> list[str | None]:
    """List the printed prompt and choices separately from the entered value."""

    _, options = field_values(field)
    return [field.prompt, *options]


def _quoted(text: str) -> str:
    r"""Quote a text as JSON for a failure message, cut to `_LINE_SHOWN_CHARS`.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    str
        The text as a JSON string, line breaks shown as ``\n``, ending in ``...``
        inside the quotes when it was cut.

    Examples
    --------
    >>> print(_quoted("URGENT\nrefer"))
    "URGENT\nrefer"
    """

    if len(text) > _LINE_SHOWN_CHARS:
        text = text[: _LINE_SHOWN_CHARS - 3] + "..."
    return json.dumps(text, ensure_ascii=False)


def _review_issue(
    failure: CheckFailure,
    *,
    item_ids: Mapping[str, str],
    name: ExtractionCheckName | ExtractionHintName,
) -> ReviewIssue:
    """Turn a check failure or hint difference on the kept answer into a review issue.

    Parameters
    ----------
    failure
        The failure or difference.
    item_ids
        The ID of each item and container, by the ref the answer gave it.
    name
        The check or hint that found it.

    Returns
    -------
    ReviewIssue
        The issue, naming its item's ID where one applies.
    """

    ref = failure.details.get("item_ref")
    item_id = item_ids.get(ref) if isinstance(ref, str) else None
    position = failure.details.get("position")
    if isinstance(position, int) and failure.page_index is not None:
        item_id = proposal_id(
            kind=str(failure.details["kind"]),
            page_index=failure.page_index,
            position=position,
        )
    return ReviewIssue(
        check=name,
        details=failure.details,
        item_id=item_id,
        left_because=failure.left_because,
        message=failure.message,
        page_index=failure.page_index,
        step="extraction",
    )


def _shorten(text: str) -> str:
    """Cut a line to `_LINE_SHOWN_CHARS` characters for a failure message.

    Parameters
    ----------
    text
        The line.

    Returns
    -------
    str
        The line, with spaces collapsed, ending in ``...`` when it was cut.
    """

    line = " ".join(text.split())
    if len(line) <= _LINE_SHOWN_CHARS:
        return line
    return line[: _LINE_SHOWN_CHARS - 3] + "..."


def _split_at_parentheses(piece: str) -> list[str]:
    """Split a line into its text outside parentheses and each part inside them.

    Only parentheses that hold no other parentheses are split at, ASCII ``( )`` or
    full-width (U+FF08 and U+FF09).

    Parameters
    ----------
    piece
        One line of text.

    Returns
    -------
    list[str]
        The text outside the parentheses, joined, then each part in parentheses in
        order; just the piece when it has none.

    Examples
    --------
    >>> _split_at_parentheses("Reiwa\uff08reading\uff09 era")
    ['Reiwa era', 'reading']
    >>> _split_at_parentheses("no parentheses")
    ['no parentheses']
    """

    inside: list[str] = []

    def _keep(match: re.Match[str]) -> str:
        """Save the text in one pair of parentheses and drop the pair from the line.

        Parameters
        ----------
        match
            One pair of parentheses found by ``_PARENTHESIZED``, ASCII or
            full-width.

        Returns
        -------
        str
            An empty string, so the pair and the text in it leave the line.
        """

        inside.append(match.group(1) or match.group(2) or "")
        return ""

    outside = _PARENTHESIZED.sub(_keep, piece)
    return [outside, *inside] if inside else [piece]


def _starts_with_marker(line: str) -> bool:
    """Tell whether a line starts with a list marker followed by whitespace.

    A list marker is one dash, punctuation mark or symbol
    (`pydelity.utils.text.starts_with_bullet`), or a number or letter that
    `_NUMBERED_MARKER` matches.

    Parameters
    ----------
    line
        The line, its leading whitespace already dropped.

    Returns
    -------
    bool
        Whether the line starts with a list marker.

    Examples
    --------
    >>> [_starts_with_marker(line) for line in ["a) Mix", "(12) Pour", "Mix 2 cups"]]
    [True, True, False]
    """

    return starts_with_bullet(line) or _NUMBERED_MARKER.match(line) is not None


def _stored_trigrams(text_lines: Sequence[StoredLine]) -> Counter[str]:
    """Count the runs of a page's text-layer lines, read forward and reversed.

    Parameters
    ----------
    text_lines
        The page's text-layer lines, with their grid boxes.

    Returns
    -------
    Counter[str]
        For each run, the larger of its counts in the lines read forward and in the
        lines read reversed, since some PDFs store right-to-left text reversed.
    """

    forms = [comparison_form(line.text) for line in text_lines]
    forward = sum((trigrams(form) for form in forms), Counter())
    backward = sum((trigrams(form[::-1]) for form in forms), Counter())
    return forward | backward


def _stretches(
    found: Mapping[int, list[_Difference]],
) -> list[tuple[int, int, _Difference]]:
    """Join neighboring characters whose styles differ the same way into stretches.

    Parameters
    ----------
    found
        The differences at each position of an answer text's comparison form, from
        `_aligned_differences`.

    Returns
    -------
    list[tuple[int, int, _Difference]]
        Each stretch's first and last position and its difference, by first position.

    Examples
    --------
    >>> bold = ("bold", True, False)
    >>> _stretches({0: [bold], 1: [bold], 3: [bold]})
    [(0, 1, ('bold', True, False)), (3, 3, ('bold', True, False))]
    """

    stretches: list[tuple[list[int], _Difference]] = []
    current: dict[_Difference, list[int]] = {}
    for position in sorted(found):
        for difference in found[position]:
            span = current.get(difference)
            if span is not None and span[1] == position - 1:
                span[1] = position
            else:
                current[difference] = [position, position]
                stretches.append((current[difference], difference))
    return [(first, last, difference) for (first, last), difference in stretches]


def _style_differences(
    layer: StyleRun | None, given: StyleRun | None
) -> list[_Difference]:
    """List how a character's style in the text layer and in the answer differ.

    Parameters
    ----------
    layer
        The run that covers the character in the text layer, or ``None``.
    given
        The run that covers it in the answer, or ``None``.

    Returns
    -------
    list[_Difference]
        Each style that differs, in the order of `_STYLE_NAMES` and then color, with
        its value on each side. Two colors differ as `_colors_differ` decides.
    """

    found: list[_Difference] = []
    for name in _STYLE_NAMES:
        ours = layer is not None and getattr(layer, name)
        theirs = given is not None and getattr(given, name)
        if ours != theirs:
            found.append((name, ours, theirs))
    ours_color = None if layer is None else layer.color
    theirs_color = None if given is None else given.color
    if _colors_differ(ours_color, theirs_color):
        found.append(("color", ours_color, theirs_color))
    return found


def _style_phrase(
    stretch: str, *, differences: Sequence[_Difference], where: str | None
) -> str:
    """Describe a stretch of an answer text whose style differs from the text layer.

    Parameters
    ----------
    stretch
        The stretch, as the answer gives it.
    differences
        How it differs, each from `_style_differences`, in that order.
    where
        Where the text sits in its item, such as ``row 2, cell 1``, or ``None`` for
        the item's own text.

    Returns
    -------
    str
        The phrase: the styles only the text layer has, then those only the answer
        has, then the two colors.

    Examples
    --------
    >>> link = [("italic", True, False), ("underline", True, False),
    ...     ("color", "#0056a2", None)]
    >>> print(_style_phrase("IRS.gov", differences=link, where=None))
    ... # doctest: +NORMALIZE_WHITESPACE
    "IRS.gov" is italic and underlined in the text layer but not in the answer and
    #0056a2 in the text layer but the main text color in the answer
    >>> print(_style_phrase("Go", differences=[("bold", False, True)], where="entry 2"))
    "Go" (entry 2) is bold in the answer but not in the text layer
    """

    place = _quoted(stretch) if where is None else f"{_quoted(stretch)} ({where})"
    layer_only = [_STYLE_NAMES[name] for name, ours, _ in differences if ours is True]
    answer_only = [
        _STYLE_NAMES[name] for name, _, theirs in differences if theirs is True
    ]
    parts = []
    if layer_only:
        parts.append(f"{_joined(layer_only)} in the text layer but not in the answer")
    if answer_only:
        parts.append(f"{_joined(answer_only)} in the answer but not in the text layer")
    parts += [
        f"{ours or 'the main text color'} in the text layer but "
        f"{theirs or 'the main text color'} in the answer"
        for name, ours, theirs in differences
        if name == "color"
    ]
    return f"{place} is {_joined(parts)}"


def _style_problems(item: AnswerItem) -> list[_Problem]:
    """List what is wrong with an item's styles and its table's fills.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    list[_Problem]
        What is wrong with each of its texts' pieces (see `_piece_problems`), an
        ``option_styles`` without one entry per option, and each cell fill that is
        not ``#rrggbb``. Each is strict.
    """

    problems = [
        _Problem(condition=f"{path}:{problem.condition}", message=problem.message)
        for path, where, text, pieces in _styled_texts(item)
        for problem in _piece_problems(pieces, text=text, where=where)
    ]
    field = item.field
    if field is not None and len(field.option_styles) != len(field.options):
        problems.append(
            _Problem(
                condition="option_styles_count",
                message=f"has option_styles of length {len(field.option_styles)} for "
                f"{len(field.options)} options; give one entry per option",
            )
        )
    rows = [] if item.table is None else item.table.rows
    problems += [
        _Problem(
            condition=f"cell_fill:{row_number}:{cell_number}",
            message=f"has the fill {cell.fill!r} for row {row_number}, cell "
            f"{cell_number}, which is not #rrggbb",
        )
        for row_number, row in enumerate(rows, start=1)
        for cell_number, cell in enumerate(row, start=1)
        if cell.fill is not None and parse_color(cell.fill) is None
    ]
    return problems


def _styled_form(
    text: str, runs: Sequence[StyleRun]
) -> tuple[str, list[int], list[StyleRun | None]]:
    """Write a text in comparison form, keeping each character's style.

    Each character is written in comparison form on its own, so each character of
    the form comes from one character of the text.

    Parameters
    ----------
    text
        The text.
    runs
        Its runs.

    Returns
    -------
    tuple[str, list[int], list[StyleRun | None]]
        The form, the position in the text each of its characters comes from, and
        the run that covers each, ``None`` where none does.

    Examples
    --------
    >>> run = StyleRun(bold=True, color=None, end=2, italic=False, start=0,
    ...     strikethrough=False, underline=False)
    >>> form, places, styles = _styled_form("A-b c", [run])
    >>> form, places, [style is not None for style in styles]
    ('abc', [0, 2, 4], [True, False, False])
    """

    painted: list[StyleRun | None] = [None] * len(text)
    for run in runs:
        painted[run.start : run.end] = [run] * (run.end - run.start)
    form, places, styles = [], [], []
    for index, char in enumerate(text):
        for folded in comparison_form(char):
            form.append(folded)
            places.append(index)
            styles.append(painted[index])
    return "".join(form), places, styles


def _styled_texts(
    item: AnswerItem,
) -> list[tuple[str, str, str | None, list[StylePiece] | None]]:
    """List an item's texts that carry styles, each with its pieces.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    list[tuple[str, str, str | None, list[StylePiece] | None]]
        Each field's path, display name, text and pieces. The fields include the
        item's text, then each list entry, table cell, the figure's text and the
        field's prompt, value and options. The options are left out when
        ``option_styles`` does not have one entry per option.
    """

    texts = [("styles", "styles", item.text, item.styles)]
    texts += [
        (f"entries/{number}", f"styles for entry {number}", entry.text, entry.styles)
        for number, entry in enumerate(item.entries or [], start=1)
    ]
    rows = [] if item.table is None else item.table.rows
    texts += [
        (
            f"table/{row_number}/{cell_number}",
            f"styles for row {row_number}, cell {cell_number}",
            cell.text,
            cell.styles,
        )
        for row_number, row in enumerate(rows, start=1)
        for cell_number, cell in enumerate(row, start=1)
    ]
    if item.figure is not None:
        texts.append(
            ("figure", "styles for the figure", item.figure.text, item.figure.styles)
        )
    field = item.field
    if field is not None:
        texts += [
            ("field/prompt", "prompt_styles", field.prompt, field.prompt_styles),
            ("field/value", "value_styles", field.value, field.value_styles),
        ]
        if len(field.option_styles) == len(field.options):
            texts += [
                (
                    f"field/options/{number}",
                    f"option_styles for option {number}",
                    option,
                    pieces,
                )
                for number, (option, pieces) in enumerate(
                    zip(field.options, field.option_styles, strict=True), start=1
                )
            ]
    return texts


def _table_problems(table: AnswerTable) -> list[_Problem]:
    """List what is wrong with a table's grid.

    Parameters
    ----------
    table
        The table.

    Returns
    -------
    list[_Problem]
        What is wrong: missing cells, bad spans, rows of different widths, header rows
        out of range, no text in any cell, or, in a table of two or more columns, a
        row that is one cell across every column holding a heading line followed by
        list lines. The last two are not strict, since a page can print such a
        table.
    """

    columns, cell_problems = grid_problems(
        header_rows=table.header_rows, rows=table.rows
    )
    problems = [
        _Problem(condition=problem.condition, message=problem.message)
        for problem in cell_problems
    ]
    problems.extend(
        _Problem(condition=problem.condition, message=problem.message)
        for problem in resolved_readings(table)[1]
    )
    if not any(table.rows):
        return problems
    if not any(cell.text and cell.text.strip() for row in table.rows for cell in row):
        problems.append(_Problem("has no text in any cell", strict=False))
    problems += [
        _Problem(
            f"has row {index + 1} as one cell across every column, holding a heading "
            "line followed by list lines. A box whose content runs down the page as "
            "headings and lists is a container, not a table",
            strict=False,
        )
        for index, row in enumerate(table.rows)
        if columns > 1
        and len(row) == 1
        and row[0].col_span >= columns
        and _heading_and_list(row[0].text or "")
    ]
    return problems


def _unmatched(lines: Sequence[Counter[str]], available: Counter[str]) -> list[int]:
    """Find the lines that fewer than half of their runs are found for.

    The runs the lines hold beyond what is available are missing. They are handed
    out one line at a time, each time to the line that misses the largest share of
    its own runs, so a line that was removed takes its missing runs even when other
    lines share them. Ties go to the later line, so a repeated line counts against
    its last copy.

    Parameters
    ----------
    lines
        Each line's three-character runs.
    available
        The runs the other side holds.

    Returns
    -------
    list[int]
        The positions of the lines with fewer than half of their runs found, in
        order. Lines with fewer than `_MIN_TRIGRAMS` runs are never listed.
    """

    missing = sum(lines, Counter()) - available
    candidates = [
        index for index, line in enumerate(lines) if line.total() >= _MIN_TRIGRAMS
    ]
    flagged = []
    while candidates:
        worst, worst_share = None, 0.0
        for index in candidates:
            share = (lines[index] & missing).total() / lines[index].total()
            if share >= worst_share:
                worst, worst_share = index, share
        if worst is None or worst_share <= 1 - _FOUND_SHARE:
            break
        flagged.append(worst)
        missing -= lines[worst]
        candidates.remove(worst)
    return sorted(flagged)


class Proposal(NamedTuple):
    """Identify a submitted box by its one-based position in either answer list."""

    kind: str
    position: int
    ref: str
    box: list[int]
    problem: Reason | None
    ref_problem: str | None


def check_artifacts(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Compare the page furniture the survey found with the items of role artifact.

    This is a hint. Each line the survey classed as page furniture is found on the
    page in the stored text, at every place a line with its normalized form sits. The
    line agrees when the center of at least one of those places lies inside the box
    of an item with role ``artifact``, within 20 grid units. One is enough, since body
    lines can share the furniture's form, such as a table's numbers beside a page
    number. Its text is never compared with the answer's, since the stored text can
    differ from what is printed. A furniture line the page's stored text does not
    hold is skipped, and an artifact item with a malformed box is left out, since
    the ``boxes`` check reports it.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its repeated lines.
    page_text
        The page's text layer, for where each furniture line sits on the grid.

    Returns
    -------
    list[CheckFailure]
        One difference per furniture line that no item with role ``artifact`` covers
        at any of its places, naming the line and where it is on the grid.
    """

    boxes = [
        item.box
        for item in answer.items
        if item.role == ItemRole.ARTIFACT and _box_problem(item.box) is None
    ]
    failures = []
    for line in context.repeated_lines:
        places = page_text.furniture.get(line.id, ())
        if not places or any(
            _covers(box, _center(place)) for place in places for box in boxes
        ):
            continue
        shown = ", ".join(
            str(list(place)) for place in places[:_FURNITURE_PLACES_SHOWN]
        )
        more = len(places) - _FURNITURE_PLACES_SHOWN
        failures.append(
            _failure(
                "artifacts",
                f"the survey found the repeated line {line.id}, {line.text!r}, to be "
                f"page furniture, at {shown}{f' and {more} more' if more > 0 else ''} "
                "on the grid, and no item with role artifact covers it",
                context=context,
                strict=False,
            )
        )
    return failures


def check_boxes(
    answer: PageAnswer, context: PageContext, page_text: PageText | None
) -> list[CheckFailure]:
    """Check that every box is well formed and on the page, and no two items share one.

    The failure for items with the same box is not strict. The others are strict.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its index.
    page_text
        The page's text layer, which this check does not use.

    Returns
    -------
    list[CheckFailure]
        One failure per bad box, then one per group of items with the same box.
    """

    failures = []
    by_box: defaultdict[tuple[int, ...], list[Proposal]] = defaultdict(list)
    for entry in proposals(answer):
        if entry.kind == "item":
            by_box[tuple(entry.box)].append(entry)
        if entry.problem is not None:
            failure = _failure(
                check="boxes",
                condition=entry.problem.condition,
                context=context,
                item_ref=entry.ref,
                message=f"{entry.kind} {entry.position} {entry.ref!r} has the box "
                f"{entry.box}, which {entry.problem}",
            )
            failure.details.update(kind=entry.kind, position=entry.position)
            failures.append(failure)

    for box, group in by_box.items():
        if len(group) == 1:
            continue
        failure = _failure(
            "boxes",
            f"items {', '.join(repr(entry.ref) for entry in group)} have the same box "
            f"{list(box)}. Give each item its own box",
            context=context,
            item_ref=group[1].ref,
            strict=False,
        )
        failure.details.update(kind="item", position=group[1].position)
        failures.append(failure)
    return failures


def check_captions(
    answer: PageAnswer, context: PageContext, page_text: PageText | None
) -> list[CheckFailure]:
    """Check that each caption names the items it captions, and only captions do.

    A caption's ``caption_of`` lists at least one ref and each ref once, and names
    only items on the page that are not captions, so not the caption itself. A table
    or figure printed in parts can have each part named by one caption. A caption
    that names a table or figure on the page before or after sets
    ``caption_of_page`` and lists in ``caption_of`` only what it also names on its
    own page. The neighboring page must exist in the PDF.

    The failure for a caption that names no item on its page and sets no
    ``caption_of_page`` is not strict. The others are strict.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's index and the PDF's page count.
    page_text
        The page's text layer, which this check does not use.

    Returns
    -------
    list[CheckFailure]
        For each caption, one failure when it names no item on its page and sets
        no ``caption_of_page``, one when the named page does not exist, one when
        it repeats a ref, and one when it names a missing item or a caption.
        For each other item, one failure when it sets ``caption_of`` and one when it
        sets ``caption_of_page``.
    """

    unique = unique_refs(answer)
    roles = {item.ref: item.role for item in answer.items if item.ref in unique}
    failures = []
    for position, item in enumerate(answer.items, start=1):
        if item.role != ItemRole.CAPTION:
            failures += [
                _failure(
                    check="captions",
                    condition=f"unexpected:{field}",
                    context=context,
                    item_ref=item.ref,
                    message=f"item {item.ref!r} sets {field} but its role is "
                    f"{item.role}; only captions set it",
                )
                for field, value in (
                    ("caption_of", item.caption_of),
                    ("caption_of_page", item.caption_of_page),
                )
                if value is not None
            ]
            continue
        if item.caption_of_page != caption_page(context=context, item=item):
            failure = _failure(
                check="captions",
                condition="adjacent_page",
                context=context,
                item_ref=item.ref,
                message=(
                    f"caption {item.ref!r} sets caption_of_page to "
                    f"{item.caption_of_page!r} on page {context.page_index + 1} of "
                    f"{context.page_count}. No page exists in that direction"
                ),
            )
            failure.details.update(kind="item", position=position)
            failures.append(failure)
        # A caption that names nothing has only that problem. It is not strict,
        # since what a caption describes may not be an item on either page.
        failures += [
            _failure(
                check="captions",
                condition=problem.condition,
                context=context,
                item_ref=item.ref,
                message=f"caption {item.ref!r} {problem}",
                strict=bool(item.caption_of),
            )
            for problem in _caption_problems(item, roles=roles)
        ]
    return failures


def check_containers(
    answer: PageAnswer, context: PageContext, page_text: PageText | None
) -> list[CheckFailure]:
    """Check that containers exist, do not nest in a loop, and hold what names them.

    A container's fill is ``#rrggbb`` or null. The failure for an item or container
    outside its container's box is not strict. The others are strict.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its index.
    page_text
        The page's text layer, which this check does not use.

    Returns
    -------
    list[CheckFailure]
        One failure per unknown container ref, per container on a nesting loop, per
        item or container that lies outside its container's box, and per container
        fill that is not ``#rrggbb``.
    """

    unique = unique_refs(answer)
    containers = [entry for entry in answer.containers if entry.ref in unique]
    boxes = {container.ref: container.box for container in containers}
    members = [
        *(("item", item.ref, item.box, item.container) for item in answer.items),
        *(
            ("container", container.ref, container.box, container.container)
            for container in answer.containers
        ),
    ]
    failures = []
    for thing, ref, box, parent in members:
        if parent is None:
            continue
        if parent not in boxes:
            message = (
                f"{thing} {ref!r} names the container {parent!r}, which does not exist"
            )
            strict = True
        elif (
            _box_problem(box) is None
            and _box_problem(boxes[parent]) is None
            and not _inside(box, boxes[parent])
        ):
            message = f"{thing} {ref!r} lies outside its container {parent!r}"
            strict = False
        else:
            continue
        failures.append(
            _failure(
                check="containers",
                condition="missing_container",
                context=context,
                item_ref=ref,
                message=message,
                strict=strict,
            )
        )
    failures += [
        _failure(
            check="containers",
            condition="container_cycle",
            context=context,
            item_ref=ref,
            message=f"container {ref!r} sits inside itself through its containers",
        )
        for ref in _container_cycles(containers)
    ]
    failures += [
        _failure(
            check="containers",
            condition="container_fill",
            context=context,
            item_ref=container.ref,
            message=f"container {container.ref!r} has the fill {container.fill!r}, "
            "which is not #rrggbb",
        )
        for container in answer.containers
        if container.fill is not None and parse_color(container.fill) is None
    ]
    return failures


def check_content(
    answer: PageAnswer, context: PageContext, page_text: PageText | None
) -> list[CheckFailure]:
    """Check that refs are unique and each item holds the content its kind needs.

    Only checkboxes and radio buttons have a checked state, and each needs
    one. Only choices can have options. Each text's style pieces join to
    the text, a null text has no pieces, a field has
    one ``option_styles`` entry per option, and every style color and cell fill is
    ``#rrggbb``. A figure shown in a table cell names a table item on the page and a
    listed cell by integer positions. Valid figure and table boxes must not be
    separated. A table's cells fill its grid, with valid spans, rows of one width and
    header rows within its rows. Each of its ``readings`` quotes text exactly as its
    cells hold it, and no two use the same characters. A table of two or more columns
    fails when a row is one cell
    across every column that holds a heading line followed directly by at least two
    lines that start with list markers, since a box whose content runs down the page as
    headings and lists is a container.

    The failures for a table with no text in any cell and for such a row are not
    strict. The others are strict.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its index.
    page_text
        The page's text layer, which this check does not use.

    Returns
    -------
    list[CheckFailure]
        One failure per ref used more than once, then one per problem with an
        item's content, then one per invalid figure link.
    """

    failures = []
    for entry in proposals(answer):
        if entry.ref_problem:
            failure = _failure(
                check="content",
                condition="duplicate_ref" if entry.ref.strip() else "blank_ref",
                context=context,
                item_ref=entry.ref,
                message=f"{entry.kind} {entry.position} ref {entry.ref!r} "
                f"{entry.ref_problem}. "
                "Give each item and container its own nonblank ref.",
            )
            failure.details.update(kind=entry.kind, position=entry.position)
            failures.append(failure)
    failures += [
        _failure(
            check="content",
            condition=problem.condition,
            context=context,
            item_ref=item.ref,
            message=f"item {item.ref!r} {problem.message}",
            strict=problem.strict,
        )
        for item in answer.items
        for problem in _item_content_problems(item)
    ]
    unique = unique_refs(answer)
    items = {item.ref: item for item in answer.items if item.ref in unique}
    for position, item in enumerate(answer.items, start=1):
        problem = figure_cell_problem(item, items=items)
        if problem is not None:
            failure = _failure(
                check="content",
                condition=problem.condition,
                context=context,
                item_ref=item.ref,
                message=f"item {item.ref!r} {problem}",
            )
            failure.details.update(kind="item", position=position)
            failures.append(failure)
    return failures


def check_fills_differ(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Find table cells and boxes whose fill differs from the page's drawn fills.

    This is a hint. It runs only on a page whose styles and fills were measured, which
    leaves out a scan with an OCR text layer, and when `comparison_status` is
    ``compared``. Each stored line is matched with one answer text at most, as
    `styles_differ` matches lines, so a line printed in several cells of one table is
    matched with none of them. A table cell is compared with the fill drawn behind the
    lines matched with it inside the table, the smallest filled shape that holds each
    line's center. A cell whose lines sit on a fill behind the whole table is not
    compared, since that fill belongs to the table or its box. A box is compared with
    the smallest filled shape that covers at least half of it. White, the page's
    background and shapes that cover nearly the whole page are never fills, in the
    answer or on the page. A white shape still hides what is drawn behind it, so a
    white box drawn on a grey box has no fill. A cell or box differs when only one side
    has a fill, or when the two colors are not alike.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its text quality.
    page_text
        The page's text layer, with whether it was measured, its styled lines and its
        drawn fills.

    Returns
    -------
    list[CheckFailure]
        One difference per table item, naming up to five of its cells whose fill
        differs, then one per box whose fill differs, in the answer's order.
    """

    if (
        not page_text.measured
        or comparison_status(answer, context, page_text.lines) != "compared"
    ):
        return []
    texts = _answer_texts(answer)
    matched: defaultdict[int, list[StyledLine]] = defaultdict(list)
    lines = page_text.styled_lines
    for line, match in zip(lines, _line_matches(texts, lines), strict=True):
        if match is not None:
            matched[match[0]].append(line)
    failures = []
    for item in answer.items:
        if item.table is None or _box_problem(item.box) is not None:
            continue
        cell_lines = {
            where: matched[index]
            for index, (text_item, where, *_) in enumerate(texts)
            if text_item is item and where is not None
        }
        phrases = _cell_fill_phrases(item, cell_lines=cell_lines, fills=page_text.fills)
        if phrases:
            failures.append(
                _failure(
                    "fills_differ",
                    f"table {item.ref!r} has cell fills that differ from the page's "
                    f"drawn fills: {_listed_parts(phrases)}",
                    context=context,
                    item_ref=item.ref,
                    strict=False,
                )
            )
    for container in answer.containers:
        if _box_problem(container.box) is not None:
            continue
        fill = _covering_fill(container.box, page_text.fills)
        drawn = None if fill is None else fill.color
        given = parse_fill(container.fill)
        if _colors_differ(drawn, given):
            failures.append(
                _failure(
                    "fills_differ",
                    _fill_phrase(
                        f"container {container.ref!r}", drawn=drawn, given=given
                    ),
                    context=context,
                    item_ref=container.ref,
                    strict=False,
                )
            )
    return failures


def check_form_fields(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Compare the page's fillable form fields with the field items that name them.

    This is a hint. A field the PDF has more than once on the page, such as a group
    of radio buttons, agrees when as many field items name it, with the same checked
    states or values. Values are compared with whitespace collapsed. A stored value or
    state that does not show on the page is not compared.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its fillable form fields.
    page_text
        The page's text layer, which this check does not use.

    Returns
    -------
    list[CheckFailure]
        One difference per form field named by another number of field items or
        with other values, and per field item naming a form field the page lacks.
    """

    widgets = defaultdict(list)
    for field in context.form_fields:
        if field.type != "button":
            widgets[field.name].append(field)
    named = defaultdict(list)
    for item in answer.items:
        if item.field is not None and item.field.fillable_name is not None:
            named[item.field.fillable_name].append(item)

    failures = []
    for name, fields in widgets.items():
        items = named.get(name, [])
        message = _field_mismatch(name, fields, items)
        if message is not None:
            failures.append(
                _failure(
                    "form_fields",
                    message,
                    context=context,
                    item_ref=items[0].ref if items else None,
                    strict=False,
                )
            )
    failures += [
        _failure(
            "form_fields",
            f"item {item.ref!r} names the form field {name!r}, which the PDF does "
            "not have on this page",
            context=context,
            item_ref=item.ref,
            strict=False,
        )
        for name, items in named.items()
        if name not in widgets
        for item in items
    ]
    return failures


def check_images_dropped(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Find images inside a table that no figure item covers.

    This is a hint. An image counts for a table when its center lies inside the
    table's box and its box does not hold the whole table's box, as a scanned page
    or a background does. It is covered when its center lies inside a figure item's
    box. Boxes compare within 20 grid units.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its index.
    page_text
        The page's text layer, for the boxes of its images.

    Returns
    -------
    list[CheckFailure]
        One difference per table and image that counts for it and that no figure
        covers, naming the table and giving the image's box on the grid in
        ``details["box"]``.
    """

    figures = [
        item.box
        for item in answer.items
        if item.kind == ItemKind.FIGURE and _box_problem(item.box) is None
    ]
    failures = []
    for table in answer.items:
        if table.kind != ItemKind.TABLE or _box_problem(table.box) is not None:
            continue
        for image in page_text.images:
            center = _center(image)
            if (
                not _covers(table.box, center)
                or _inside(table.box, image)
                or any(_covers(figure, center) for figure in figures)
            ):
                continue
            failure = _failure(
                "images_dropped",
                f"table {table.ref!r} holds an image at {list(image)} on the grid "
                "that no figure item covers",
                context=context,
                item_ref=table.ref,
                strict=False,
            )
            failure.details["box"] = list(image)
            failures.append(failure)
    return failures


def check_labels(
    answer: PageAnswer, context: PageContext, page_text: PageText | None
) -> list[CheckFailure]:
    """Check that each label is in the profile and fits its item's role and kind.

    The label ``other`` fits any item that no other label in the profile fits;
    `unmatched_labels` records those items for review instead.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for the profile's labels.
    page_text
        The page's text layer, which this check does not use.

    Returns
    -------
    list[CheckFailure]
        One failure per item or container whose label is not in the profile, and per
        item whose label is for another role or other kinds.
    """

    labels = {label.name.casefold(): label for label in context.labels}
    names = ", ".join(repr(label.name) for label in context.labels)
    failures = []
    for item in answer.items:
        label = labels.get(item.label.casefold())
        if label is None:
            message = (
                f"item {item.ref!r} has the label {item.label!r}, which is not in the "
                f"profile; use one of {names}"
            )
        elif _label_fits(item, label, context.labels):
            continue
        else:
            kinds = ", ".join(label.kinds)
            message = (
                f"item {item.ref!r} is a {item.kind} item with role {item.role}, but "
                f"the label {label.name!r} is for role {label.role} and kinds {kinds}"
            )
        failures.append(
            _failure(
                check="labels",
                condition="unknown_item_label" if label is None else "label_mismatch",
                context=context,
                item_ref=item.ref,
                message=message,
            )
        )
    failures += [
        _failure(
            check="labels",
            condition="unknown_container_label",
            context=context,
            item_ref=container.ref,
            message=f"container {container.ref!r} has the label {container.label!r}, "
            f"which is not in the profile; use one of {names}",
        )
        for container in answer.containers
        if container.label.casefold() not in labels
    ]
    return failures


def check_languages(
    answer: PageAnswer, context: PageContext, page_text: PageText | None
) -> list[CheckFailure]:
    """Check that each language tag is valid and every item with text has one.

    A figure's description language is checked too. It can differ from the item's
    language, which is the language of the text printed inside the figure.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its index.
    page_text
        The page's text layer, which this check does not use.

    Returns
    -------
    list[CheckFailure]
        One failure per invalid tag, per item with text but no language, and per
        figure whose description language is not a valid tag.
    """

    failures = []
    for item in answer.items:
        failures += [
            _failure(
                check="languages",
                condition=problem.condition,
                context=context,
                item_ref=item.ref,
                message=problem.message,
            )
            for problem in _language_problems(item)
        ]
    return failures


# The checks on an answer, in the order they run. A failure may send the answer back
# while retries remain.
CHECKS: dict[
    ExtractionCheckName,
    Callable[[PageAnswer, PageContext, PageText | None], list[CheckFailure]],
] = {
    "labels": check_labels,
    "content": check_content,
    "languages": check_languages,
    "boxes": check_boxes,
    "containers": check_containers,
    "captions": check_captions,
}


def check_reading_order(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Compare the reading order with the writing direction the survey found.

    This is a hint. Over consecutive items of the page's flow (headings, body text
    and navigation), a jump back against the direction agrees with it only with a
    move to a new column, or to a new band on a page written top to bottom.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its writing direction.
    page_text
        The page's text layer, which this check does not use.

    Returns
    -------
    list[CheckFailure]
        A difference when ``column_order`` does not fit the direction, then one per
        backward jump without a new column or band.
    """

    direction = context.writing_direction
    failures = []
    if direction == "ttb" and answer.column_order is None:
        failures.append(
            _failure(
                "reading_order",
                "the survey found the page written top to bottom, but column_order "
                "is null",
                context=context,
                strict=False,
            )
        )
    elif direction != "ttb" and answer.column_order is not None:
        failures.append(
            _failure(
                "reading_order",
                f"column_order is {answer.column_order}, but the survey found the "
                f"page written {_DIRECTION_NAMES[direction]}",
                context=context,
                strict=False,
            )
        )

    flow = [
        item
        for item in answer.items
        if item.role in _FLOW_ROLES and _box_problem(item.box) is None
    ]
    for previous, item in pairwise(flow):
        problem = _backward_jump(
            previous, item, column_order=answer.column_order, direction=direction
        )
        if problem is not None:
            failures.append(
                _failure(
                    "reading_order",
                    f"item {item.ref!r} {problem}, for the direction the survey found",
                    context=context,
                    item_ref=item.ref,
                    strict=False,
                )
            )
    return failures


def check_results(
    failures: Mapping[ExtractionCheckName, list[CheckFailure]], *, attempts: int
) -> list[ExtractionCheckResult]:
    """Record each check's result on the kept answer, in the order the checks run.

    Parameters
    ----------
    failures
        Each check's failures on the kept answer, from `run_checks`.
    attempts
        How many answers were checked.

    Returns
    -------
    list[ExtractionCheckResult]
        The results for the page file's ``checks``.
    """

    return [
        ExtractionCheckResult(
            attempts=attempts,
            failures=failures[name],
            name=name,
            passed=not failures[name],
        )
        for name in failures
    ]


def check_styles_differ(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Find stretches of the answer's text styled otherwise than in the text layer.

    This is a hint. It runs only on a page whose styles and fills were measured, which
    leaves out a scan with an OCR text layer, and when `comparison_status` is
    ``compared``. Each stored line is matched with one answer text at most. That text
    holds the largest share of the line's runs of three characters, at least half, and
    of the texts with that share, its item's box lies nearest the line. A line that two
    or more texts hold equally well, with equally near boxes, is not compared.
    Where the line and its text agree, the bold, italic, underline, strikethrough and
    color of each letter, mark and digit are compared. Spaces and punctuation are not
    compared. Two colors differ when only one side has a color or the two are not
    alike. A stored character counts as underlined or struck through only when a
    drawn line under it or through it ends near the ends of the text it runs along,
    and either PyMuPDF marks the character so or nothing else is drawn at the drawn
    line's ends.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its text quality.
    page_text
        The page's text layer, with whether it was measured and its styled lines.

    Returns
    -------
    list[CheckFailure]
        One difference per item, naming up to five of its stretches whose style
        differs and how, in the answer's order.
    """

    if (
        not page_text.measured
        or comparison_status(answer, context, page_text.lines) != "compared"
    ):
        return []
    texts = _answer_texts(answer)
    found: list[dict[int, list[_Difference]]] = [{} for _ in texts]
    lines = page_text.styled_lines
    for line, match in zip(lines, _line_matches(texts, lines), strict=True):
        if match is None:
            continue
        index, reverse = match
        line_form, _, line_styles = _styled_form(line.text, line.runs)
        if reverse:
            line_form, line_styles = line_form[::-1], line_styles[::-1]
        form, styles = texts[index][3], texts[index][5]
        found[index].update(
            _aligned_differences(line_form, line_styles, form=form, styles=styles)
        )
    phrases: defaultdict[str, list[str]] = defaultdict(list)
    for (item, where, text, _, places, _), differences in zip(
        texts, found, strict=True
    ):
        spans: defaultdict[tuple[int, int], list[_Difference]] = defaultdict(list)
        for first, last, difference in _stretches(differences):
            spans[first, last].append(difference)
        phrases[item.ref] += [
            _style_phrase(
                text[places[first] : places[last] + 1],
                differences=differing,
                where=where,
            )
            for (first, last), differing in spans.items()
        ]
    return [
        _failure(
            "styles_differ",
            f"item {ref!r} has styles that differ from the page's text layer: "
            f"{_listed_parts(listed)}",
            context=context,
            item_ref=ref,
            strict=False,
        )
        for ref, listed in phrases.items()
        if listed
    ]


def check_text_added(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Find lines the answer has that the page's text layer does not.

    This is a hint. It runs only when `comparison_status` is ``compared``.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its text quality.
    page_text
        The page's text layer.

    Returns
    -------
    list[CheckFailure]
        One difference per answer line of at least three runs with fewer than half
        of them in the text layer, naming the line's item.
    """

    text_lines = page_text.lines
    if comparison_status(answer, context, text_lines) != "compared":
        return []
    stored = _stored_trigrams(text_lines)
    answer_lines = _answer_lines(answer)
    layer = sum(
        _layer_trigrams(text_lines, _answer_trigrams(answer, stored)), Counter()
    )
    counted = [_piece_trigrams(line, stored=stored) for _, line in answer_lines]
    failures = []
    for index in _unmatched(counted, layer):
        ref, line = answer_lines[index]
        failure = _failure(
            "text_added",
            f"item {ref!r} has the line {_shorten(line)!r}, which is not in the "
            "page's text layer",
            context=context,
            item_ref=ref,
            strict=False,
        )
        failure.details["line"] = line
        failures.append(failure)
    return failures


def check_text_dropped(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Find lines the page's text layer has that the answer does not.

    This is a hint. It runs only when `comparison_status` is ``compared``. A line also
    counts as found when its reversed text is in the answer.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its text quality.
    page_text
        The page's text layer.

    Returns
    -------
    list[CheckFailure]
        One difference per text-layer line of at least three runs with fewer than
        half of them in the answer.
    """

    text_lines = page_text.lines
    if comparison_status(answer, context, text_lines) != "compared":
        return []
    answer_trigrams = _answer_trigrams(answer, _stored_trigrams(text_lines))
    layer = _layer_trigrams(text_lines, answer_trigrams)
    failures = []
    for index in _unmatched(layer, answer_trigrams):
        failure = _failure(
            "text_dropped",
            f"the page's text layer has the line {_shorten(text_lines[index].text)!r}, "
            "which is not in the answer",
            context=context,
            strict=False,
        )
        failure.details["line"] = text_lines[index].text
        failures.append(failure)
    return failures


def check_text_outside_box(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> list[CheckFailure]:
    """Find text items whose box holds little of the stored text that matches them.

    This is a hint. It runs only when `comparison_status` is ``compared``. Each
    text-layer line of at least three runs, read forward or reversed as the text
    hints read it, matches the items of kind text that hold at least half of its
    runs. It belongs to the matching item whose box is nearest the center of the
    line's box, and to the earlier item on a tie. An item's share is the runs of
    its lines whose center lies inside its box, edges included, over the runs of all
    its lines. Items and lines with no match are never listed.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its text quality.
    page_text
        The page's text layer, with each line's box on the grid.

    Returns
    -------
    list[CheckFailure]
        One difference per text item whose share is below half, in the answer's
        order, with the item's ref and its share.
    """

    text_lines = page_text.lines
    if comparison_status(answer, context, text_lines) != "compared":
        return []
    stored = _stored_trigrams(text_lines)
    items = [
        item
        for item in answer.items
        if item.kind == ItemKind.TEXT and item.text and _box_problem(item.box) is None
    ]
    held = [
        sum(
            (
                _piece_trigrams(piece, stored=stored)
                for piece in (item.text or "").split("\n")
            ),
            Counter(),
        )
        for item in items
    ]
    inside: Counter[int] = Counter()
    total: Counter[int] = Counter()
    layer = _layer_trigrams(text_lines, _answer_trigrams(answer, stored))
    for line, runs in zip(text_lines, layer, strict=True):
        matches = [
            index
            for index, item_runs in enumerate(held)
            if _found_share(runs, item_runs) >= _FOUND_SHARE
        ]
        if runs.total() < _MIN_TRIGRAMS or not matches:
            continue
        center = _center(line.box)
        distances = {index: _distance(items[index].box, center) for index in matches}
        owner = min(matches, key=distances.__getitem__)
        total[owner] += runs.total()
        inside[owner] += runs.total() if distances[owner] == 0 else 0
    failures = []
    for index in sorted(total):
        share = inside[index] / total[index]
        if share >= _FOUND_SHARE:
            continue
        ref = items[index].ref
        failure = _failure(
            "text_outside_box",
            f"item {ref!r} has a box that holds {share:.0%} of the stored text "
            "matching its text, so the box may be on other content",
            context=context,
            item_ref=ref,
            strict=False,
        )
        failure.details["share"] = round(share, 2)
        failures.append(failure)
    return failures


# The hints an answer is compared with, in the order they run. A difference never
# sends the answer back.
HINTS: dict[ExtractionHintName, Check] = {
    "reading_order": check_reading_order,
    "artifacts": check_artifacts,
    "form_fields": check_form_fields,
    "text_dropped": check_text_dropped,
    "text_added": check_text_added,
    "text_outside_box": check_text_outside_box,
    "images_dropped": check_images_dropped,
    "styles_differ": check_styles_differ,
    "fills_differ": check_fills_differ,
}


def compare_with_hints(
    answer: PageAnswer, context: PageContext, page_text: PageText
) -> dict[ExtractionHintName, list[CheckFailure]]:
    """Compare an answer with every hint, in order.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context.
    page_text
        The page's text layer, from
        `pydelity.extracting.text_layer.read_page_text`.

    Returns
    -------
    dict[ExtractionHintName, list[CheckFailure]]
        Each hint's differences, in the order the hints run; an empty list when the
        answer agrees with it or, for a text hint, it did not run. With the
        ``styles`` setting off, the hints on styles and fills do not run and are
        left out.
    """

    return {
        name: hint(answer, context, page_text)
        for name, hint in HINTS.items()
        if context.styles or name not in _STYLE_HINTS
    }


def comparison_status(
    answer: PageAnswer, context: PageContext, text_lines: Sequence[StoredLine]
) -> TextComparison:
    """Decide whether the answer's text can be compared with the text layer.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context, for its measured text quality.
    text_lines
        The page's text-layer lines, with their grid boxes.

    Returns
    -------
    TextComparison
        ``no_text_layer`` when the page has no text layer, ``garbled_text_layer``
        when it is garbled, ``text_layer_mismatch`` when fewer than half of the
        answer's three-character runs are in the text layer, so it cannot be relied
        on, and otherwise ``compared``.
    """

    if context.text_quality == "garbled":
        return "garbled_text_layer"
    if context.text_quality == "none" or not any(
        comparison_form(line.text) for line in text_lines
    ):
        return "no_text_layer"
    answer_trigrams = _answer_trigrams(answer, _stored_trigrams(text_lines))
    layer = sum(_layer_trigrams(text_lines, answer_trigrams), Counter())
    found = (answer_trigrams & layer).total()
    if found < _FOUND_SHARE * answer_trigrams.total():
        return "text_layer_mismatch"
    return "compared"


def extra_content(item: AnswerItem | Item) -> list[str]:
    """List the content fields an item fills outside its declared kind.

    Parameters
    ----------
    item
        The proposed or retained page item.

    Returns
    -------
    list[str]
        The extra fields in the order the content check reports them.
    """

    used = _KIND_FIELDS[item.kind]
    return [
        name
        for name in _CONTENT_FIELDS
        if name not in used and getattr(item, name) is not None
    ]


def figure_cell_problem(
    item: AnswerItem | Item, *, items: Mapping[str, AnswerItem | Item]
) -> Reason | None:
    """Check a figure's link before resolving it to a listed cell.

    Parameters
    ----------
    item
        An item of the answer or saved page.
    items
        The answer's items by unambiguous ref or the saved items by ID.

    Returns
    -------
    Reason | None
        The problem, as a clause after the item's name, or ``None`` when the item
        names no cell or the link is consistent with the page.
    """

    cell = None if item.figure is None else item.figure.cell
    if cell is None:
        return None
    if type(cell.row) is not int or type(cell.cell) is not int:
        return Reason(
            condition="cell_position",
            message=f"names a cell of {cell.table!r} with row {cell.row!r} and cell "
            f"{cell.cell!r}. Give both positions as integers counting from 0",
        )
    table = items.get(cell.table)
    if table is None or table.kind != ItemKind.TABLE or table.table is None:
        return Reason(
            condition="unknown_table",
            message=f"is shown in a cell of {cell.table!r}, which is not a table item "
            "on the page",
        )
    rows = table.table.rows
    if not 0 <= cell.row < len(rows) or not 0 <= cell.cell < len(rows[cell.row]):
        return Reason(
            condition="missing_cell",
            message=f"is shown in row {cell.row}, cell {cell.cell} of table "
            f"{cell.table!r}, "
            "which that table does not have; rows and cells count from 0, and a row "
            "lists only the cells it gives, not those another cell's span covers",
        )
    if _figure_boxes_disjoint(item, table=table):
        return Reason(
            condition="disjoint_boxes",
            message=f"names a cell of {cell.table!r}, but its box is entirely outside "
            "that table. Check the table reference and both boxes",
        )
    return None


def hint_issues(
    results: Sequence[ExtractionHintResult], *, item_ids: Mapping[str, str]
) -> list[ReviewIssue]:
    """Turn the kept answer's hint differences into review issues.

    Parameters
    ----------
    results
        The hint results, from `hint_results`.
    item_ids
        The ID of each item and container, by the ref the answer gave it.

    Returns
    -------
    list[ReviewIssue]
        One issue per difference, in the order the hints run, with the hint's name
        in ``check`` and its item's ID where one applies.
    """

    return [
        _review_issue(difference, item_ids=item_ids, name=result.name)
        for result in results
        for difference in result.differences
    ]


def hint_results(
    differences: Mapping[ExtractionHintName, list[CheckFailure]],
) -> list[ExtractionHintResult]:
    """Record each hint's differences on the kept answer, in the order the hints run.

    Parameters
    ----------
    differences
        Each hint's differences on the kept answer, from `compare_with_hints`.

    Returns
    -------
    list[ExtractionHintResult]
        The results for the page file's ``hints``.
    """

    return [
        ExtractionHintResult(differences=found, name=name)
        for name, found in differences.items()
    ]


def proposal_id(*, kind: str, page_index: int, position: int) -> str:
    """Name an item or container by position, even when its ref is ambiguous."""
    suffix = f"c{position:02d}" if kind == "container" else f"{position:03d}"
    return f"p{page_index:04d}-{suffix}"


def proposals(answer: PageAnswer) -> list[Proposal]:
    """Check geometry and the shared reference namespace before assigning IDs."""
    counts = Counter(obj.ref for obj in [*answer.items, *answer.containers])
    found = []
    for kind, entries in (("item", answer.items), ("container", answer.containers)):
        for position, entry in enumerate(entries, start=1):
            ref = entry.ref
            reason = None
            if not ref.strip():
                reason = "is blank"
            elif counts[ref] > 1:
                reason = f"is used {counts[ref]} times"
            found.append(
                Proposal(
                    box=entry.box,
                    kind=kind,
                    position=position,
                    problem=_box_problem(entry.box),
                    ref=ref,
                    ref_problem=reason,
                )
            )
    return found


def retry_message(failures: Mapping[ExtractionCheckName, list[CheckFailure]]) -> str:
    """Write the message that sends an answer back to the model.

    Parameters
    ----------
    failures
        Each check's failures to send back, from the retry rule's
        `pydelity.utils.check_retries.Ruling.send_back`.

    Returns
    -------
    str
        A line asking for the whole page again, then the strict failures and the
        others in two groups, one failure per line. Hint differences are never part
        of it.
    """

    return (
        "Your answer has problems that can be checked without reading the page. "
        "Answer again with the whole page.\n"
        + failure_groups(failures, shown="the page")
    )


def review_issues(
    results: Sequence[ExtractionCheckResult], *, item_ids: Mapping[str, str]
) -> list[ReviewIssue]:
    """Turn the failures still on the kept answer into review issues.

    Parameters
    ----------
    results
        The check results, from `check_results`.
    item_ids
        The ID of each item and container, by the ref the answer gave it.

    Returns
    -------
    list[ReviewIssue]
        One issue per failure, in the order the checks run, naming its item's ID
        where one applies.
    """

    return [
        _review_issue(failure, item_ids=item_ids, name=result.name)
        for result in results
        for failure in result.failures
    ]


def run_checks(
    answer: PageAnswer, context: PageContext, page_text: PageText | None
) -> dict[ExtractionCheckName, list[CheckFailure]]:
    """Run every check on an answer, in order.

    Parameters
    ----------
    answer
        The model's answer.
    context
        The page's context.
    page_text
        The filtered text during extraction. Inspection can repeat every
        consistency check without access to the text layer.

    Returns
    -------
    dict[ExtractionCheckName, list[CheckFailure]]
        Each check's failures, in the order the checks run; an empty list when it
        passed.
    """

    return {name: check(answer, context, page_text) for name, check in CHECKS.items()}


def unique_refs(answer: PageAnswer) -> set[str]:
    """Allow a ref to resolve only if it identifies one proposal on this page."""
    return {entry.ref for entry in proposals(answer) if entry.ref_problem is None}


def unmatched_labels(answer: PageAnswer, context: PageContext) -> list[ReviewIssue]:
    """Record content that no label in the profile fits, once per role and kind.

    An item with the label ``other`` passes `check_labels` when no other label fits
    its role and kind. Sending the answer back cannot fix the profile, so such
    content goes on the review list instead.

    Parameters
    ----------
    answer
        The kept answer.
    context
        The page's context, for the profile's labels.

    Returns
    -------
    list[ReviewIssue]
        One ``no_matching_label`` issue per role and kind, in answer order.
    """

    pairs: dict[tuple[ItemRole, ItemKind], list[str]] = {}
    for item in answer.items:
        if item.label.casefold() == _OTHER_LABEL and not _matching_labels(
            item, context.labels
        ):
            pairs.setdefault((item.role, item.kind), []).append(item.ref)
    return [
        ReviewIssue(
            check="no_matching_label",
            details={"item_refs": refs, "kind": kind, "role": role},
            item_id=None,
            left_because=None,
            message=(
                f"no_matching_label: no label in the profile is for {kind} items with "
                f"role {role}, so {len(refs)} item(s) on the page have the label other"
            ),
            page_index=context.page_index,
            step="extraction",
        )
        for (role, kind), refs in pairs.items()
    ]
