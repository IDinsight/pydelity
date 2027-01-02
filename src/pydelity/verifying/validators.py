"""Page-break verification's checks and hint on a verdict for one break.

Pydantic checks only the verdict's shape. The checks test the verdict against the
page files of the two pages. Every item, entry and container it names is on the page
it names, ``continues`` agrees with the pieces, no item ends or starts two pieces,
each join fits the kinds of the items it joins and sets only the fields it uses, each
piece joins items of one role, no text carries on into a list entry with its own
marker, a new list entry's level change fits the entry before it, no piece or box in
two forms is page furniture, and repeated items precede their continuation and agree
with earlier content. Repeated header rows and markers match printed
text. Each caption link joins a caption on one page to tables or figures on the
other. New and strict failures go back to the model while retries remain.

Assembly reads continuation markers and links between boxes with the same functions as
the checks here. It applies each one that passes, and it skips only the values that
cannot apply when a verdict still fails.

The hint compares the verdict with the survey's start markers, text that marks where
a new unit of content starts. A piece whose start on the later page begins with one
may join content that does not continue, unless it appends table rows or the verdict
names a continuation marker in that start. The survey can be wrong, and the model's
reading of the pages decides. A hint difference never sends a verdict back. The
verdict file records it, and the review list shows it unless the verifier's own
verdict for the break matches the kept verdict.

The comparison of the kept verdict for a break with the verifier's gives one
difference when only one of them says content continues, one for each piece only one
of them gives, and one for each compared field that differs in a piece both give,
counting each cell join and each continuing cell as a field. Each caption link only
one of them gives, or whose items differ, is a difference too, whatever they say
about ``continues``. Repeated items, markers, containers, boxes in two forms and the
reason are not compared.

A box or table that a verdict records as a table item on one page and a container on
the other is checked like every other ID the verdict names. Each one the kept verdict
or the verifier's verdict records is also listed for review, whatever the checks,
hints and comparison found, since no join links its content. The listing never sends
a verdict back.

Text is compared in `comparison_form` and as runs of three characters, so the checks
hold in any script and assume no writing direction. Each check returns every failure
it finds, so one retry message can name every failure and the verdict file can
record them all. A failure names the item, list entry, container or table cell it is
about in ``details``, and the page it is on in ``page_index``.
"""

# Standard Library
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from operator import attrgetter
from typing import Literal

# Package Library
from pydelity.extracting.schemas import Item, PageFile, TableCell
from pydelity.extracting.text_layer import comparison_form, trigrams
from pydelity.review import (
    BreakCheckName,
    BreakComparisonName,
    BreakHintName,
    CheckFailure,
    Reason,
    ReviewIssue,
    with_condition,
)
from pydelity.surveying.schemas import ItemKind, ItemRole
from pydelity.utils.answers import retained_checks
from pydelity.utils.check_retries import failure_groups
from pydelity.utils.fingerprints import ProducerRecord
from pydelity.verifying.schemas import (
    BreakCheckResult,
    BreakContext,
    BreakFile,
    BreakHintResult,
    BreakVerdict,
    BreakVerification,
    CaptionLink,
    ContinuationMarker,
    ContinuingCell,
    ContinuingContainer,
    ContinuingPiece,
    Join,
    MismatchedBox,
    TextJoin,
    repeat_content_problem,
    repeats_after_start,
)

# The kinds of item a caption link can name on the page across the break.
_CAPTIONED_KINDS = frozenset({ItemKind.FIGURE, ItemKind.TABLE})

# The kinds of item each join can end in on the earlier page.
JOIN_END_KINDS: dict[Join, frozenset[ItemKind]] = {
    "append_rows": frozenset({ItemKind.TABLE}),
    "continue_entry": frozenset({ItemKind.LIST, ItemKind.TEXT}),
    "continue_text": frozenset({ItemKind.CODE, ItemKind.TEXT}),
    "merge_split_row": frozenset({ItemKind.TABLE}),
    "new_entry": frozenset({ItemKind.LIST, ItemKind.TEXT}),
}

# Which of `_JOIN_ONLY_FIELDS` each join sets. A join leaves the others null, apart
# from ``continue_entry``, which sets each entry whose end is a list item.
_JOIN_FIELDS: dict[Join, frozenset[str]] = {
    "append_rows": frozenset({"continuing_cells", "repeated_header_rows"}),
    "continue_entry": frozenset({"text_join"}),
    "continue_text": frozenset({"text_join"}),
    "merge_split_row": frozenset(
        {"cell_joins", "continuing_cells", "repeated_header_rows"}
    ),
    "new_entry": frozenset({"level_change"}),
}

# The piece fields that only some joins use.
_JOIN_ONLY_FIELDS = (
    "cell_joins",
    "continuing_cells",
    "earlier_entry",
    "later_entry",
    "level_change",
    "repeated_header_rows",
    "text_join",
)

# The kinds of item each join can start in on the later page.
JOIN_START_KINDS: dict[Join, frozenset[ItemKind]] = {
    "append_rows": frozenset({ItemKind.TABLE}),
    "continue_entry": frozenset({ItemKind.LIST, ItemKind.TEXT}),
    "continue_text": frozenset({ItemKind.CODE, ItemKind.TEXT}),
    "merge_split_row": frozenset({ItemKind.TABLE}),
    "new_entry": frozenset({ItemKind.LIST}),
}

# How alike two texts whose comparison forms differ must be to match, as the Dice
# coefficient of their runs of three characters.
_MATCH_DICE = 0.8

# How many characters each of two different comparison forms needs before they can
# match.
_MIN_MATCH_CHARS = 3

# How text that is not code joins across the break.
_PROSE_JOINS: tuple[TextJoin, ...] = ("space", "no_space", "dehyphenate")

# How messages name each page of the break, and the value of ``caption_of_page``
# on a caption that names an item on the other page.
_SIDES: dict[str, tuple[str, Literal["after", "before"]]] = {
    "earlier": ("the page before the break", "after"),
    "later": ("the page after the break", "before"),
}

# The joins that continue a table.
_TABLE_JOINS: tuple[Join, ...] = ("append_rows", "merge_split_row")

# The fields of a verdict that link a box on one page with a box on the other.
type _BoxField = Literal["containers", "mismatched_boxes"]

# What an ID in `_BoxField` names on its page: a container, a table item that is page
# furniture, or any other table item.
type _BoxForm = Literal["container", "furniture", "table"]

# A check on one piece for one join, after the checks every join gets.
type _JoinRule = Callable[[_Piece], list[CheckFailure]]

# The page of a break that an ID in a verdict is on.
type _Side = Literal["earlier", "later"]

# The fields of two verdicts that a difference between them can be about.
type _VerdictField = Literal[
    "caption_links",
    "cell_joins",
    "continues",
    "continuing_cells",
    "end",
    "join",
    "level_change",
    "piece",
    "repeated_header_rows",
    "start",
    "text_join",
]

# Which verdict records a box in two forms: the kept verdict or the verifier's.
type _VerdictName = Literal["kept", "verifier"]

# A check on a verdict, given what its IDs name on the break's two pages.
type Check = Callable[[_Reading], list[CheckFailure]]

# A hint on a verdict, given the page files and the break's context.
type Hint = Callable[
    [BreakVerdict, PageFile, PageFile, BreakContext], list[CheckFailure]
]


@dataclass(frozen=True, kw_only=True)
class _BoxEnd:
    """One side of a link between two boxes, read from the page it is named for.

    Attributes
    ----------
    form
        What the ID names on the page, or ``None`` when that is not a table item or a
        container.
    id
        The ID.
    key
        The ``details`` key for the ID: ``item`` when it is an item on the page, else
        ``container``.
    page
        The page file of that page.
    partners
        Every ID that ``containers`` and ``mismatched_boxes`` link this one with on the
        other page, once each, in the order the verdict names them. Each name counts,
        also one that the other page does not have.
    side
        Which page of the break it is.
    """

    form: _BoxForm | None
    id: str
    key: Literal["container", "item"]
    page: PageFile
    partners: tuple[str, ...]
    side: _Side


@dataclass(frozen=True, kw_only=True)
class BoxLink:
    """One entry of ``containers`` or ``mismatched_boxes``.

    Attributes
    ----------
    earlier
        The box on the page before the break.
    field
        The field that gives the link.
    later
        The box on the page after the break.
    position
        The entry's position in its field, from 0.
    """

    earlier: _BoxEnd
    field: _BoxField
    later: _BoxEnd
    position: int

    @property
    def applies(self) -> bool:
        """Whether assembly can join the two boxes.

        Two containers can join from either field, and a table with a container only
        from ``mismatched_boxes``. When an ID is linked with several boxes, none of its
        links apply, since nothing but their order could choose between them.
        """

        if any(len(end.partners) > 1 for end in self.ends):
            return False
        forms = {end.form for end in self.ends}
        return forms == {"container"} or (
            self.field == "mismatched_boxes" and forms == {"container", "table"}
        )

    @property
    def ends(self) -> tuple[_BoxEnd, _BoxEnd]:
        """The earlier box, then the later one."""

        return self.earlier, self.later

    @property
    def ids(self) -> tuple[str, str]:
        """The earlier box's ID, then the later one's."""

        return self.earlier.id, self.later.id


@dataclass(frozen=True, kw_only=True)
class _Compared:
    """One compared field of two paired pieces, with each verdict's value.

    Attributes
    ----------
    cell
        The cell's position in the merged row, from 0, for one cell's join, or in
        its row of the earlier table for one continuing cell, else ``None``.
    field
        The field.
    kept
        The kept verdict's value.
    label
        How messages name the field, such as ``the text join``.
    row
        The row's position in the earlier table, from 0, for one continuing cell,
        else ``None``.
    verifier
        The verifier's value.
    """

    cell: int | None = None
    field: _VerdictField
    kept: object
    label: str
    row: int | None = None
    verifier: object


@dataclass(frozen=True)
class _Piece:
    """A continuing piece with the items it joins and the page files they are on.

    Attributes
    ----------
    earlier
        The page file of the page before the break.
    earlier_items
        The earlier page's items by ID.
    end
        The item the piece ends in, or ``None`` when the earlier page has no item
        with its ID.
    later
        The page file of the page after the break.
    later_items
        The later page's items by ID.
    name
        How messages name the piece, such as ``piece 2 (p0003-007 to p0004-001)``.
    piece
        The piece as the verdict gives it.
    start
        The item the piece starts in, or ``None`` when the later page has no item
        with its ID.
    """

    earlier: PageFile
    earlier_items: Mapping[str, Item]
    end: Item | None
    later: PageFile
    later_items: Mapping[str, Item]
    name: str
    piece: ContinuingPiece
    start: Item | None

    @cached_property
    def markers(self) -> list[tuple[ContinuationMarker, Reason | None]]:
        """Each of the piece's markers, with what is wrong with where it is, if any."""

        return [
            (marker, marker_place_problem(marker, self.later_items.get(marker.item)))
            for marker in self.piece.markers
        ]


@dataclass(frozen=True, kw_only=True)
class _Reading:
    """A verdict and its pages, read once for every check.

    Attributes
    ----------
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.
    links
        The verdict's links between boxes, from `box_links`.
    pieces
        The verdict's pieces with the items they join, in order.
    verdict
        The verdict.
    """

    earlier: PageFile
    later: PageFile
    links: Sequence[BoxLink]
    pieces: Sequence[_Piece]
    verdict: BreakVerdict


def _all_of(values: Sequence[str]) -> str:
    """List values for a message, all of them together.

    Parameters
    ----------
    values
        The values, at least one.

    Returns
    -------
    str
        The values separated by commas, with ``and`` before the last.

    Examples
    --------
    >>> _all_of(["piece 1", "piece 2", "piece 3"])
    'piece 1, piece 2 and piece 3'
    """

    if len(values) == 1:
        return values[0]
    return ", ".join(values[:-1]) + " and " + values[-1]


def _alternatives(values: Sequence[str]) -> str:
    """List values as alternatives for a message.

    Parameters
    ----------
    values
        The values, at least one.

    Returns
    -------
    str
        The values separated by commas, with ``or`` before the last.

    Examples
    --------
    >>> _alternatives(["space", "no_space", "dehyphenate"])
    'space, no_space or dehyphenate'
    """

    if len(values) == 1:
        return values[0]
    return ", ".join(values[:-1]) + " or " + values[-1]


def _append_rows_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that ``append_rows`` has rows to join and fits the later table.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure for a missing row or an invalid later row count.
        The header check covers the earlier table for positive counts.
    """

    start = piece.start
    if start is None or start.kind != ItemKind.TABLE:
        return []

    rows = _table_rows(start)
    count = piece.piece.repeated_header_rows
    if not rows:
        return [
            _failure(
                check="joins",
                condition="missing_later_rows",
                details={"item": start.id},
                message=f"{piece.name} appends rows, but {start.id} has no table rows",
                page=piece.later,
            )
        ]
    end = piece.end
    if (
        count == 0
        and end is not None
        and end.kind == ItemKind.TABLE
        and not _table_rows(end)
    ):
        return [
            _failure(
                check="joins",
                condition="missing_earlier_rows",
                details={"item": end.id},
                message=f"{piece.name} appends rows, but {end.id} has no table rows",
                page=piece.earlier,
            )
        ]
    if count is not None and not 0 <= count <= len(rows):
        return [
            _failure(
                check="joins",
                condition="append_header_count",
                details={"item": start.id},
                message=f"{piece.name} has repeated_header_rows {count}, but it must "
                f"be from 0 to {len(rows)}, the number of rows in {start.id}",
                page=piece.later,
            )
        ]
    return []


def _box_duplicates(links: Sequence[BoxLink], *, side: _Side) -> list[CheckFailure]:
    """Find the IDs a box in two forms shares with another box on one page.

    Parameters
    ----------
    links
        The verdict's links between boxes, from `box_links`.
    side
        Which page of the break to check.

    Returns
    -------
    list[CheckFailure]
        A ``duplicates`` failure for each ID that ``mismatched_boxes`` names on the
        page and that ``containers`` and ``mismatched_boxes`` together name more
        than once there, in the order of their first mention.
    """

    named = [(link.field, getattr(link, side)) for link in links]
    times = Counter(end.id for _, end in named)
    boxes = {end.id for field, end in named if field == "mismatched_boxes"}
    return [
        _failure(
            check="duplicates",
            condition="duplicate_box",
            details={end.key: end.id},
            message=f"{end.id} is named more than once on the {side} page across "
            "containers and mismatched_boxes",
            page=end.page,
        )
        for end in {end.id: end for _, end in named}.values()
        if times[end.id] > 1 and end.id in boxes
    ]


def _box_forms(page: PageFile) -> dict[str, _BoxForm | None]:
    """Tell what each ID on a page is, as one side of a link between two boxes.

    Parameters
    ----------
    page
        The page file.

    Returns
    -------
    dict[str, _BoxForm | None]
        The form of each container and item, with ``None`` for an item that is not a
        table.
    """

    forms: dict[str, _BoxForm | None] = {
        container.id: "container" for container in page.containers
    }
    for item in page.items:
        if item.kind != ItemKind.TABLE:
            forms[item.id] = None
        elif item.role == ItemRole.ARTIFACT:
            forms[item.id] = "furniture"
        else:
            forms[item.id] = "table"
    return forms


def _box_issue(link: BoxLink, *, verdict: _VerdictName) -> ReviewIssue:
    """Turn a box in two forms into a review issue.

    Parameters
    ----------
    link
        The box, as a verdict records it.
    verdict
        Which verdict records it.

    Returns
    -------
    ReviewIssue
        The issue, naming the table and the container with their pages, and the
        table as its item when exactly one of the two IDs is a table item.
    """

    tables = [end for end in link.ends if end.form in ("furniture", "table")]
    table = tables[0] if len(tables) == 1 else None
    earlier, later = (
        ("" if table is None else "the table " if end is table else "the container ")
        + f"{end.id} on page {end.page.page_index + 1}"
        for end in link.ends
    )
    page_index = link.earlier.page.page_index
    message = (
        f"{_pages(page_index)}: box_forms_differ: {earlier} and {later} are "
        f"{'recorded as ' if table is None else ''}one box that page extraction gave "
        "a different form on each page, so no join links its content."
    )
    if verdict == "verifier":
        message += " Only the second judgment records it."
    return ReviewIssue(
        check="box_forms_differ",
        details={
            "earlier": link.earlier.id,
            "later": link.later.id,
            "verdict": verdict,
        },
        item_id=None if table is None else table.id,
        left_because=None,
        message=message,
        page_index=page_index,
        step="page_breaks",
    )


def _box_issues(
    *,
    earlier: PageFile,
    later: PageFile,
    verdict: BreakVerdict,
    verification: BreakVerification | None,
) -> list[ReviewIssue]:
    """List the boxes in two forms that the break's verdicts record.

    Parameters
    ----------
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.
    verdict
        The kept verdict.
    verification
        The verifier's second judgment, or ``None`` when no verifier ran.

    Returns
    -------
    list[ReviewIssue]
        One issue for each box the kept verdict records, then one for each box the
        verifier's verdict records with an ``earlier`` and ``later`` pair the kept
        verdict lacks.
    """

    def recorded(source: BreakVerdict) -> list[BoxLink]:
        """List the boxes one verdict gives in two forms."""

        links = box_links(source, earlier=earlier, later=later)
        return [link for link in links if link.field == "mismatched_boxes"]

    boxes = recorded(verdict)
    issues = [_box_issue(box, verdict="kept") for box in boxes]
    if verification is not None:
        kept = {box.ids for box in boxes}
        issues += [
            _box_issue(box, verdict="verifier")
            for box in recorded(verification.verdict)
            if box.ids not in kept
        ]
    return issues


def _caption_link_differences(
    kept: BreakVerdict, verifier: BreakVerdict, *, page_index: int
) -> list[CheckFailure]:
    """Compare the caption links of two verdicts.

    Each kept link is paired with the first unpaired verifier link for the same
    caption.

    Parameters
    ----------
    kept
        The kept verdict.
    verifier
        The verifier's verdict.
    page_index
        The page before the break.

    Returns
    -------
    list[CheckFailure]
        A difference for each pair whose items differ and for each kept link with no
        pair, in the kept verdict's order, then one for each verifier link with no
        pair. Each names the caption in its ``details``.
    """

    pairs: dict[int, int] = {}
    for position, link in enumerate(kept.caption_links):
        match = next(
            (
                other_position
                for other_position, other in enumerate(verifier.caption_links)
                if other_position not in pairs.values()
                and other.caption == link.caption
            ),
            None,
        )
        if match is not None:
            pairs[position] = match
    compared: list[tuple[CaptionLink, list[str] | None, list[str] | None]] = [
        (
            link,
            link.items,
            verifier.caption_links[pairs[position]].items
            if position in pairs
            else None,
        )
        for position, link in enumerate(kept.caption_links)
    ]
    compared += [
        (link, None, link.items)
        for position, link in enumerate(verifier.caption_links)
        if position not in pairs.values()
    ]
    return [
        _difference(
            _Compared(
                field="caption_links",
                kept=kept_items,
                label="the items the caption names",
                verifier=verifier_items,
            ),
            f"caption {link.caption} is linked to {_linked(kept_items)} in the kept "
            f"verdict and to {_linked(verifier_items)} in the verifier's",
            page_index=page_index,
            where=link,
        )
        for link, kept_items, verifier_items in compared
        if kept_items != verifier_items
    ]


def _caption_link_problems(
    link: CaptionLink, *, earlier: PageFile, later: PageFile
) -> list[CheckFailure]:
    """Check one caption link against the page files of the break's two pages.

    Parameters
    ----------
    link
        The caption link.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    list[CheckFailure]
        A strict failure when the link names no item, names an item twice, or names
        a caption that is not an item with role caption on either page, and for each
        item that is not a table or figure on the caption's other page, or that is
        page furniture. A failure that is not strict when the caption's
        ``caption_of_page`` does not point across the break.
    """

    found: dict[str, tuple[_Side, PageFile, Item]] = {
        item.id: (side, page, item)
        for side, page in (("earlier", earlier), ("later", later))
        for item in page.items
    }
    name = f"the caption link of {link.caption}"
    failures = []
    if not link.items:
        failures.append(
            _failure(
                check="caption_links",
                condition="empty_targets",
                details={"item": link.caption},
                message=f"{name} names no item. A link lists the tables and figures "
                "the caption names on the other page of the break",
                page=None,
            )
        )
    failures += [
        _failure(
            check="caption_links",
            condition="duplicate_target",
            details={"item": item_id},
            message=f"{name} names {item_id} {times} times. Name each item once",
            page=None,
        )
        for item_id, times in Counter(link.items).items()
        if times > 1
    ]
    caption = found.get(link.caption)
    if caption is None:
        failures.append(
            _failure(
                check="caption_links",
                condition="unknown_caption",
                details={"item": link.caption},
                message=f"{name} names {link.caption} as its caption, which is not an "
                "item on either page",
                page=None,
            )
        )
    else:
        failures += _linked_caption_problems(link, side=caption[0], page=caption[1])
    for item_id in dict.fromkeys(link.items):
        failures += _linked_item_problems(
            item_id,
            caption_side=None if caption is None else caption[0],
            found=found.get(item_id),
            name=name,
        )
    return failures


def _cell_at(
    rows: Sequence[Sequence[TableCell]] | None, *, cell: int | None, row: int
) -> TableCell | None:
    """Find a table cell by its row and its position in that row.

    Parameters
    ----------
    rows
        The table's rows, or ``None`` when there is no table.
    cell
        The cell's position in its row, from 0, or ``None`` for no cell.
    row
        The row's position in the table, from 0.

    Returns
    -------
    TableCell | None
        The cell, or ``None`` when the table, the row or the cell does not exist.
    """

    if rows is None or cell is None or not 0 <= row < len(rows):
        return None
    cells = rows[row]
    return cells[cell] if 0 <= cell < len(cells) else None


def _cell_join_problems(
    piece: _Piece, *, cells: Sequence[TableCell], row: int
) -> list[CheckFailure]:
    """Check ``cell_joins`` against the merged row of ``merge_split_row``.

    Parameters
    ----------
    piece
        The piece.
    cells
        The merged row's cells.
    row
        The merged row's position among the later table's rows, from 0.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure when ``cell_joins`` does not have one value per cell.
        Every join value can join a cell.
    """

    cell_joins = piece.piece.cell_joins
    if cell_joins is None or len(cell_joins) == len(cells):
        return []

    item = piece.piece.later_item
    return [
        _failure(
            check="joins",
            condition="cell_count",
            details={"item": item, "row": row},
            message=f"{piece.name} gives {len(cell_joins)} cell_joins, but the merged "
            "row, "
            f"row {row} of {item}, has {len(cells)} cells. Give one value per cell",
            page=piece.later,
        )
    ]


def _cell_join_value(piece: ContinuingPiece, *, cell: int | None) -> TextJoin | None:
    """Give a cell's value in a piece's ``cell_joins``.

    Parameters
    ----------
    piece
        The piece.
    cell
        The cell's position in the merged row, from 0, or ``None`` for no cell.

    Returns
    -------
    TextJoin | None
        The value, or ``None`` when the piece has no cell joins, no cell is given or
        the list has no value for it.
    """

    joins = piece.cell_joins
    if joins is None or cell is None or not 0 <= cell < len(joins):
        return None
    return joins[cell]


def _cell_join_values(
    kept: list[TextJoin | None] | None, verifier: list[TextJoin | None] | None
) -> list[_Compared]:
    """Pair the cell joins of two paired pieces for comparison.

    Parameters
    ----------
    kept
        The kept verdict's piece's ``cell_joins``.
    verifier
        The verifier's piece's ``cell_joins``.

    Returns
    -------
    list[_Compared]
        One value per cell when both lists have the same length, else one for the
        whole list.
    """

    if kept is None or verifier is None or len(kept) != len(verifier):
        return [
            _Compared(
                field="cell_joins",
                kept=kept,
                label="the cell_joins list",
                verifier=verifier,
            )
        ]
    return [
        _Compared(
            cell=cell,
            field="cell_joins",
            kept=kept_join,
            label=f"the join of cell {cell}",
            verifier=verifier_join,
        )
        for cell, (kept_join, verifier_join) in enumerate(
            zip(kept, verifier, strict=True)
        )
    ]


def _check_caption_links(reading: _Reading) -> list[CheckFailure]:
    """Check that each caption link joins a caption to tables or figures past the break.

    A link's caption is an item with role caption on one page, and its items are
    tables or figures on the other page, none of them page furniture, each named
    once. No caption is in two links. These failures are strict. The links are also
    tested against the page files' ``caption_of_page`` flags, and those failures are
    not strict, since page extraction can be wrong.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        The failures of each link in the verdict's order, then one for each caption
        in more than one link, then one for each caption whose flag points across
        the break that no link names.
    """

    earlier, later, verdict = reading.earlier, reading.later, reading.verdict
    failures = []
    for link in verdict.caption_links:
        failures += _caption_link_problems(link, earlier=earlier, later=later)
    pages = {item.id: page for page in (earlier, later) for item in page.items}
    failures += [
        _failure(
            check="caption_links",
            condition="duplicate_caption",
            details={"item": caption},
            message=f"{caption} is the caption of {times} caption links. Give each "
            "caption one link that lists every item it names",
            page=pages.get(caption),
        )
        for caption, times in Counter(
            link.caption for link in verdict.caption_links
        ).items()
        if times > 1
    ]
    return failures + _unlinked_caption_problems(verdict, earlier=earlier, later=later)


def _check_continues(reading: _Reading) -> list[CheckFailure]:
    """Check that ``continues`` is true when the verdict names pieces, and only then.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        A failure when ``continues`` and ``pieces`` disagree.
    """

    verdict = reading.verdict
    count = len(verdict.pieces)
    if verdict.continues and count == 0:
        message = (
            "continues is true, but pieces is empty. Name each piece that continues, "
            "or set continues to false"
        )
    elif not verdict.continues and count > 0:
        message = (
            f"continues is false, but pieces lists {count} "
            f"piece{'' if count == 1 else 's'}. Set continues to true, or leave "
            "pieces empty"
        )
    else:
        return []
    return [
        _failure(
            check="continues",
            condition="missing_pieces" if verdict.continues else "unexpected_pieces",
            details={},
            message=message,
            page=None,
        )
    ]


def _check_duplicates(reading: _Reading) -> list[CheckFailure]:
    """Check that no item, entry or container is named twice where once is allowed.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        A failure for each item or entry on the earlier page that ends more than one
        piece, each on the later page that starts more than one, each container
        named more than once on one page, each ID of a box in two forms named more
        than once on one page across ``containers`` and ``mismatched_boxes``, and
        each repeated item that is also where a piece starts.
    """

    earlier, later, verdict = reading.earlier, reading.later, reading.verdict
    pieces = verdict.pieces
    containers = verdict.containers
    return (
        _duplicates(
            (piece.earlier_item for piece in pieces),
            key="item",
            message=(
                "more than one piece ends in {name}. An item ends at most one piece"
            ),
            page=earlier,
        )
        + _duplicates(
            (piece.earlier_entry for piece in pieces),
            key="entry",
            message="more than one piece ends in the entry {name}",
            page=earlier,
        )
        + _duplicates(
            (piece.later_item for piece in pieces),
            key="item",
            message=(
                "more than one piece starts in {name}. An item starts at most one piece"
            ),
            page=later,
        )
        + _duplicates(
            (piece.later_entry for piece in pieces),
            key="entry",
            message="more than one piece starts in the entry {name}",
            page=later,
        )
        + _duplicates(
            (container.earlier for container in containers),
            key="container",
            message="containers names {name} on the earlier page more than once",
            page=earlier,
        )
        + _duplicates(
            (container.later for container in containers),
            key="container",
            message="containers names {name} on the later page more than once",
            page=later,
        )
        + _box_duplicates(reading.links, side="earlier")
        + _box_duplicates(reading.links, side="later")
        + _repeated_start_problems(verdict, later=later)
    )


def _check_furniture(reading: _Reading) -> list[CheckFailure]:
    """Check that no piece or box in two forms carries page furniture on.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        A failure for each end of a piece in an item with role ``artifact``, then one
        for each table with that role that ``mismatched_boxes`` pairs with a
        container.
    """

    failures = [
        _failure(
            "furniture",
            f"{piece.name} {verb} in {item.id}, which is page furniture (role "
            "artifact). Page furniture does not continue across a break",
            details={"item": item.id},
            page=page,
        )
        for piece in reading.pieces
        for item, page, verb in (
            (piece.end, reading.earlier, "ends"),
            (piece.start, reading.later, "starts"),
        )
        if item is not None and item.role == ItemRole.ARTIFACT
    ]
    return failures + [
        _failure(
            check="furniture",
            condition="furniture_box",
            details={"item": end.id},
            message=f"mismatched_boxes names {end.id}, which is page furniture (role "
            "artifact). Page furniture does not continue across a break",
            page=end.page,
        )
        for link in reading.links
        if link.field == "mismatched_boxes"
        and {end.form for end in link.ends} == {"container", "furniture"}
        for end in link.ends
        if end.form == "furniture"
    ]


def _check_header_rows(reading: _Reading) -> list[CheckFailure]:
    """Check that repeated header rows repeat rows of the earlier table.

    For each table piece with ``repeated_header_rows`` n above 0, the later table's
    first n rows must match, in order, n different rows among the earlier table's
    first n + h rows, where h is the earlier table's ``header_rows``. Rows match by
    their cell texts joined in order, and two empty rows match.

    The failure for a later row that matches no earlier row is not strict. The others
    are strict.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        A failure for each table piece whose repeated header rows do not match, or
        whose tables are missing or have too few rows.
    """

    failures = []
    for piece in reading.pieces:
        count = piece.piece.repeated_header_rows
        if piece.piece.join in _TABLE_JOINS and count is not None and count > 0:
            failures += _header_row_problems(piece, count=count)
    return failures


def _check_ids(reading: _Reading) -> list[CheckFailure]:
    """Check that every ID the verdict names exists on the page it is named for.

    Ends and earlier containers are on the earlier page. Starts, later containers,
    repeated items and the items carrying markers are on the later page. Each entry
    belongs to the item named with it. Each marker is on an item, or on a cell of its
    item's table, which takes both a row and a cell. Each box in two forms names a
    table item or a container on each page, one of each.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        A failure for each item, entry, container, row or cell that does not exist
        where the verdict puts it, for each marker with only a row or only a cell, and
        for each box in two forms that does not pair a table item with a container.
    """

    failures = []
    for piece in reading.pieces:
        failures += _end_id_problems(piece)
        failures += _repeated_id_problems(piece)
        failures += _marker_id_problems(piece)
    return (
        failures
        + _container_id_problems(reading.links)
        + _mismatched_box_problems(reading.links)
    )


def _check_joins(reading: _Reading) -> list[CheckFailure]:
    """Check each piece against the rules of its join.

    Each join ends and starts in items of the kinds it joins, sets the fields it
    uses and leaves the others null. Both ends of every piece have the same role, so
    a heading carries on only into a heading and is never a list entry. An end in
    page furniture is left to the ``furniture`` check. ``continue_text`` joins two
    items of one kind, ``continue_entry`` joins the last or first entry of a list
    and never starts in an entry with its own marker, since a printed number or
    bullet starts a new entry. The table joins keep ``repeated_header_rows`` and
    ``cell_joins`` within the later table.
    ``new_entry`` starts in a list, and ends in a list or in a text item, for a list
    whose part on the earlier page was extracted as text. Its ``level_change`` is at
    most 1, and goes back out no further than the entry it ends in sits deep on its
    page, unless that item opens its page. ``repeat`` joins only cells, and
    ``newline`` joins code and cells.

    Each continuing cell of a table join names a cell of the earlier table whose
    rows reach that table's last row, and a later cell, if any, in the later table's
    first row after the repeated header rows. Its text join is null when it has no
    later cell, and no earlier or later cell is named twice. In ``merge_split_row``,
    a named later cell's value in ``cell_joins`` is null.

    The failures for a ``continue_entry`` piece that starts in an entry with its own
    marker, and for a ``level_change`` that goes back out too far, are not strict.
    The others are strict.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        A failure for each rule a piece breaks.
    """

    failures = []
    for piece in reading.pieces:
        failures += _join_field_problems(piece)
        failures += _join_kind_problems(piece)
        failures += _join_role_problems(piece)
        failures += _JOIN_RULES[piece.piece.join](piece)
        if piece.piece.join in _TABLE_JOINS:
            failures += _continuing_cell_problems(piece)
    return failures


def _check_markers(reading: _Reading) -> list[CheckFailure]:
    """Check that each continuation marker is in the text that carries it.

    Its failures are not strict.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        A failure for each marker whose comparison form is not in the comparison
        form of its cell or item. Markers that are not on an item or cell that
        exists are left to the ``ids`` check.
    """

    failures = []
    for piece in reading.pieces:
        for marker, problem in piece.markers:
            if problem is not None:
                continue
            carrier = _marker_carrier(marker, piece.later_items[marker.item])
            if comparison_form(marker.text) not in comparison_form(carrier):
                place = _marker_place(marker)
                failures.append(
                    _failure(
                        "markers",
                        f"{piece.name} has the marker {marker.text!r} on {place}, "
                        f"but the text of {place} does not contain it",
                        details=_marker_details(marker),
                        page=reading.later,
                        strict=False,
                    )
                )
    return failures


def _check_repeats(reading: _Reading) -> list[CheckFailure]:
    """Check repeated items and cells against the earlier page.

    A field, list, table, formula or figure needs comparable content in one
    earlier item of the same kind. Only printed text is compared for figures.
    Checkbox and radio states must match even when both controls lack a prompt.
    Standalone symbols are compared literally.
    A repeated item with text matches when its text matches an item's text, a list
    entry's text, or a table row's cell texts joined in order, or when either
    contains the other in comparison form. A cell of a merged row whose cell join is
    ``repeat`` must have text, and that text must match the text of a cell in the
    split row on the earlier page, the earlier table's last row, in the same way.
    Any cell of that row counts, so cells that span differently on the two pages
    still match. A continuing cell whose text join is ``repeat`` must have a later
    cell with text that matches its earlier cell's text.

    A repeated item must precede its piece's start. A later item is a strict
    failure, as is missing required cell text. The duplicates check handles
    the start itself. The model can reaffirm a content mismatch on retry.

    Parameters
    ----------
    reading
        The verdict and its pages.

    Returns
    -------
    list[CheckFailure]
        A failure for each late repeat, unsupported content or unmatched text,
        for each ``repeat`` cell with no text or no matching cell, and for
        each continuing cell joined by ``repeat`` whose later cell does not repeat
        its earlier cell.
    """

    late = repeats_after_start(later=reading.later, verdict=reading.verdict)
    printed = _printed_forms(reading.earlier)
    failures = []
    for piece in reading.pieces:
        failures += _repeat_problems(late=late, piece=piece, printed=printed)
        failures += _repeat_cell_problems(piece)
        failures += _continuing_repeat_problems(piece)
    return failures


def _container_id_problems(links: Sequence[BoxLink]) -> list[CheckFailure]:
    """Check that each continuing container is on the page it is named for.

    Parameters
    ----------
    links
        The verdict's links between boxes, from `box_links`.

    Returns
    -------
    list[CheckFailure]
        An ``ids`` failure for each ID in ``containers`` that is not a container on
        the page it is named for, the earlier page's first.
    """

    pairs = [link.ends for link in links if link.field == "containers"]
    return [
        _failure(
            "ids",
            f"containers names {end.id}, which is not a container on the {end.side} "
            "page",
            details={"container": end.id},
            page=end.page,
        )
        for ends in zip(*pairs, strict=True)
        for end in ends
        if end.form != "container"
    ]


def _continue_entry_problems(piece: _Piece) -> list[CheckFailure]:
    """Check the text join and entries of ``continue_entry``.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure when the text join is ``newline`` or ``repeat``, when no
        entry is named, when an end in a list item is not its last or first entry,
        when an end in a text item names an entry, and when the piece starts in an
        entry with its own marker.
    """

    failures = []
    text_join = piece.piece.text_join
    if text_join is not None and text_join not in _PROSE_JOINS:
        failures.append(
            _failure(
                check="joins",
                condition="entry_join",
                details={"item": piece.piece.earlier_item},
                message=f"{piece.name} uses continue_entry with text_join {text_join}, "
                "but a list entry joins with "
                f"{_alternatives(_PROSE_JOINS)}{_repeat_note(text_join)}",
                page=None,
            )
        )
    if piece.piece.earlier_entry is None and piece.piece.later_entry is None:
        failures.append(
            _failure(
                check="joins",
                condition="missing_entry",
                details={"item": piece.piece.earlier_item},
                message=f"{piece.name} uses continue_entry but names no list entry. "
                "continue_entry joins text where at least one end is a list entry, "
                "and continue_text joins two text items",
                page=None,
            )
        )
    for failure in (
        _entry_end_problem(piece, last=True),
        _entry_end_problem(piece, last=False),
        _marked_entry_problem(piece),
    ):
        if failure is not None:
            failures.append(failure)
    return failures


def _continue_text_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that ``continue_text`` joins two items of one kind with a fitting join.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure when the two items are of different kinds, and one when
        the text join does not fit the earlier item's kind: ``newline`` for code,
        and ``space``, ``no_space`` or ``dehyphenate`` for text.
    """

    end, start = piece.end, piece.start
    kinds = JOIN_END_KINDS["continue_text"]
    if end is None or end.kind not in kinds:
        return []

    failures = []
    if start is not None and start.kind in kinds and start.kind != end.kind:
        failures.append(
            _failure(
                check="joins",
                condition="text_kind",
                details={"item": start.id},
                message=f"{piece.name} joins {end.id}, a {end.kind} item, to "
                f"{start.id}, a "
                f"{start.kind} item, but continue_text joins two items of one kind",
                page=piece.later,
            )
        )
    fitting = ("newline",) if end.kind == ItemKind.CODE else _PROSE_JOINS
    text_join = piece.piece.text_join
    if text_join is not None and text_join not in fitting:
        failures.append(
            _failure(
                check="joins",
                condition="text_join",
                details={"item": end.id},
                message=f"{piece.name} joins {end.kind} with text_join {text_join}, "
                f"but {end.kind} joins with "
                f"{_alternatives(fitting)}{_repeat_note(text_join)}",
                page=piece.earlier,
            )
        )
    return failures


def _continues_difference(
    kept: BreakVerdict, verifier: BreakVerdict, *, page_index: int
) -> CheckFailure:
    """Describe two verdicts of which only one says content continues.

    Parameters
    ----------
    kept
        The kept verdict.
    verifier
        The verifier's verdict.
    page_index
        The page before the break.

    Returns
    -------
    CheckFailure
        The difference, naming the pieces of the verdict that continues and pointing
        at the first of them.
    """

    if kept.continues:
        continuing, owner, other = kept, "kept verdict", "verifier's"
    else:
        continuing, owner, other = verifier, "verifier's verdict", "kept verdict"
    names = [
        _piece_name(position, piece)
        for position, piece in enumerate(continuing.pieces, start=1)
    ]
    pieces = f", in {_all_of(names)}, and" if names else " but names no piece, and"
    return _difference(
        _Compared(
            field="continues",
            kept=kept.continues,
            label="whether content continues",
            verifier=verifier.continues,
        ),
        f"the {owner} says content continues{pieces} the {other} says nothing "
        "continues",
        page_index=page_index,
        where=continuing.pieces[0] if continuing.pieces else None,
    )


def _continuing_cell_problems(piece: _Piece) -> list[CheckFailure]:
    """Check the continuing cells of a table piece against its two tables.

    Parameters
    ----------
    piece
        A piece whose join is ``append_rows`` or ``merge_split_row``.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure for each problem `_earlier_cell_problems`,
        `_later_cell_problems` and `_named_twice_problems` find. Missing tables are
        left to the other rules of ``joins``, and so are later cells when
        ``repeated_header_rows`` is out of range.
    """

    cells = piece.piece.continuing_cells
    earlier_rows, later_rows = _table_rows(piece.end), _table_rows(piece.start)
    if not cells or not earlier_rows or later_rows is None:
        return []

    count = piece.piece.repeated_header_rows or 0
    later_row = None
    if 0 <= count <= len(later_rows):
        later_row = later_rows[count] if count < len(later_rows) else []
    failures = []
    for position, cell in enumerate(cells):
        name = f"{piece.name} continuing_cells[{position}]"
        failures += _earlier_cell_problems(
            cell, name=name, piece=piece, rows=earlier_rows
        )
        failures += _later_cell_problems(
            cell, count=count, name=name, piece=piece, row=later_row
        )
    return failures + _named_twice_problems(piece, cells=cells, count=count)


def _continuing_cell_values(
    kept: list[ContinuingCell] | None, verifier: list[ContinuingCell] | None
) -> list[_Compared]:
    """Pair the continuing cells of two paired pieces for comparison.

    Parameters
    ----------
    kept
        The kept verdict's piece's ``continuing_cells``.
    verifier
        The verifier's piece's ``continuing_cells``.

    Returns
    -------
    list[_Compared]
        One value per earlier cell that either list names, its later cell and text
        join in each verdict or ``None`` where that verdict does not name it, in the
        kept verdict's order and then the verifier's. One value for the whole list
        when either list is null.
    """

    if kept is None or verifier is None:
        return [
            _Compared(
                field="continuing_cells",
                kept=None if kept is None else [cell.model_dump() for cell in kept],
                label="the continuing_cells list",
                verifier=None
                if verifier is None
                else [cell.model_dump() for cell in verifier],
            )
        ]

    kept_by: dict[tuple[int, int], ContinuingCell] = {}
    verifier_by: dict[tuple[int, int], ContinuingCell] = {}
    for cells, found in ((kept, kept_by), (verifier, verifier_by)):
        for cell in cells:
            found.setdefault((cell.earlier_row, cell.earlier_cell), cell)
    return [
        _Compared(
            cell=cell,
            field="continuing_cells",
            kept=_later_value(kept_by.get((row, cell))),
            label=f"the continuing cell at row {row}, cell {cell}",
            row=row,
            verifier=_later_value(verifier_by.get((row, cell))),
        )
        for row, cell in dict.fromkeys([*kept_by, *verifier_by])
    ]


def _continuing_repeat_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that each continuing cell joined by ``repeat`` repeats its earlier cell.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``repeats`` failure for each continuing cell whose text join is
        ``repeat`` and whose later cell has no text, or text that does not match the
        earlier cell's text. Cells, rows and tables that do not exist are left to
        the ``joins`` check.
    """

    cells = piece.piece.continuing_cells or []
    earlier_rows, later_rows = _table_rows(piece.end), _table_rows(piece.start)
    count = piece.piece.repeated_header_rows or 0
    failures = []
    for position, cell in enumerate(cells):
        earlier = _cell_at(earlier_rows, row=cell.earlier_row, cell=cell.earlier_cell)
        later = _cell_at(later_rows, row=count, cell=cell.later_cell)
        if cell.text_join != "repeat" or earlier is None or later is None:
            continue
        form = comparison_form(later.text or "")
        printed = comparison_form(earlier.text or "")
        if form and printed and repeat_matches(form, printed):
            continue
        problem = (
            f"its text does not match the text of cell {cell.earlier_cell} of row "
            f"{cell.earlier_row} of {piece.piece.earlier_item}"
            if form
            else "that cell has no text"
        )
        item = piece.piece.later_item
        failures.append(
            _failure(
                check="repeats",
                condition="continuing_repeat",
                details={"cell": cell.later_cell, "item": item, "row": count},
                message=f"{piece.name} continuing_cells[{position}] gives cell "
                f"{cell.later_cell} of row {count} of {item} the text join repeat, but "
                f"{problem}",
                page=piece.later,
                # Text that does not match the earlier cell is not strict. A cell
                # with no text is.
                strict=not form,
            )
        )
    return failures


def _dice(first: str, second: str) -> float:
    """Measure how alike two texts are by their runs of three characters.

    Parameters
    ----------
    first
        One text, in comparison form.
    second
        The other text, in comparison form.

    Returns
    -------
    float
        Twice the number of runs the two share, divided by the number of runs in
        both, from 0 to 1. It is 0 when neither has a run.
    """

    first_runs = trigrams(first)
    second_runs = trigrams(second)
    total = first_runs.total() + second_runs.total()
    if total == 0:
        return 0.0
    return 2 * (first_runs & second_runs).total() / total


def _difference(
    value: _Compared,
    message: str,
    *,
    page_index: int,
    where: CaptionLink | ContinuingPiece | None,
) -> CheckFailure:
    """Make a difference between two verdicts, with a message naming the comparison.

    Parameters
    ----------
    value
        The field that differs, with each verdict's value.
    message
        What differs.
    page_index
        The page before the break.
    where
        The piece whose end on the earlier page the difference points at, the
        caption link whose caption it points at, or ``None`` when it points at
        neither.

    Returns
    -------
    CheckFailure
        The difference, which is not strict, since it never goes back to a model.
    """

    if isinstance(where, ContinuingPiece):
        entry, item = where.earlier_entry, where.earlier_item
    elif isinstance(where, CaptionLink):
        entry, item = None, where.caption
    else:
        entry, item = None, None
    details: dict[str, object] = {} if value.cell is None else {"cell": value.cell}
    details |= {} if value.row is None else {"row": value.row}
    details |= {
        "entry": entry,
        "field": value.field,
        "item": item,
        "kept": value.kept,
        "verifier": value.verifier,
    }
    return CheckFailure(
        details=details,
        left_because=None,
        message=f"verdicts_differ: {message}",
        page_index=page_index,
        strict=False,
    )


def _duplicates(
    names: Iterable[str | None], *, key: str, message: str, page: PageFile
) -> list[CheckFailure]:
    """Find the IDs named more than once.

    Parameters
    ----------
    names
        The IDs, with ``None`` for a field left null.
    key
        The ``details`` key for the ID.
    message
        The failure's message, with ``{name}`` where the ID goes.
    page
        The page the IDs are on.

    Returns
    -------
    list[CheckFailure]
        A ``duplicates`` failure for each ID named more than once, in the order of
        their first mention.
    """

    counts = Counter(name for name in names if name is not None)
    return [
        _failure(
            check="duplicates",
            condition="duplicate_id",
            details={key: name},
            message=message.format(name=name),
            page=page,
        )
        for name, count in counts.items()
        if count > 1
    ]


def _earlier_cell_problems(
    cell: ContinuingCell,
    *,
    name: str,
    piece: _Piece,
    rows: Sequence[Sequence[TableCell]],
) -> list[CheckFailure]:
    """Check that a continuing cell's earlier cell reaches the earlier table's end.

    Parameters
    ----------
    cell
        The continuing cell.
    name
        How messages name it, such as ``piece 1 (p0003-007 to p0004-001)
        continuing_cells[0]``.
    piece
        Its piece.
    rows
        The earlier table's rows.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure when the earlier table has no such cell, or when the
        rows the cell spans do not end at the table's last row.
    """

    item = piece.piece.earlier_item
    row, position = cell.earlier_row, cell.earlier_cell
    problem = earlier_cell_problem(cell=cell, item=item, rows=rows)
    if problem is None:
        return []
    return [
        _failure(
            check="joins",
            condition=problem.condition,
            details={"cell": position, "item": item, "row": row},
            message=f"{name} {problem}",
            page=piece.earlier,
        )
    ]


def _end_id_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that a piece's ends are items and entries on the pages they are named for.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        An ``ids`` failure for an end that is not an item on its page, and for an
        entry that is not one of its item's entries.
    """

    failures = []
    for item, item_id, entry, page, side, verb in (
        (
            piece.end,
            piece.piece.earlier_item,
            piece.piece.earlier_entry,
            piece.earlier,
            "earlier",
            "ends",
        ),
        (
            piece.start,
            piece.piece.later_item,
            piece.piece.later_entry,
            piece.later,
            "later",
            "starts",
        ),
    ):
        if item is None:
            failures.append(
                _failure(
                    check="ids",
                    condition="unknown_item",
                    details={"item": item_id},
                    message=f"{piece.name} {verb} in {item_id}, which is not an item "
                    f"on the {side} page",
                    page=page,
                )
            )
        elif entry is not None and entry not in _entry_ids(item):
            failures.append(
                _failure(
                    check="ids",
                    condition="unknown_entry",
                    details={"entry": entry, "item": item_id},
                    message=f"{piece.name} {verb} in the entry {entry}, which is not "
                    f"an entry of {item_id}",
                    page=page,
                )
            )
    return failures


def _entry_end_problem(piece: _Piece, *, last: bool) -> CheckFailure | None:
    """Check one end of ``continue_entry`` against the kind of its item.

    Parameters
    ----------
    piece
        The piece.
    last
        Whether to check the end on the earlier page, rather than the start on the
        later page.

    Returns
    -------
    CheckFailure | None
        A ``joins`` failure for the problem `entry_end_message` finds, if any.
    """

    if last:
        entry, field, item, page = (
            piece.piece.earlier_entry,
            "earlier_entry",
            piece.end,
            piece.earlier,
        )
    else:
        entry, field, item, page = (
            piece.piece.later_entry,
            "later_entry",
            piece.start,
            piece.later,
        )
    if item is None:
        return None

    message = entry_end_message(entry=entry, field=field, item=item, last=last)
    if message is None:
        return None
    return _failure(
        check="joins",
        condition=message.condition,
        details={"entry": entry, "item": item.id},
        message=f"{piece.name} uses continue_entry, but {message}",
        page=page,
    )


def _entry_ids(item: Item) -> list[str]:
    """List the IDs of a list item's entries.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    list[str]
        The entries' IDs in order; empty when the item has no entries.
    """

    return [entry.id for entry in item.entries or []]


def _entry_text(item: Item, entry_id: str) -> str | None:
    """Find the text of one of a list item's entries.

    Parameters
    ----------
    item
        The list item.
    entry_id
        The entry's ID.

    Returns
    -------
    str | None
        The entry's text, or ``None`` when the item has no entry with that ID.
    """

    return next(
        (entry.text for entry in item.entries or [] if entry.id == entry_id), None
    )


def _failure(  # noqa: PLR0913 - each fact a failure records
    check: BreakCheckName | BreakHintName,
    message: str,
    *,
    condition: str | None = None,
    details: dict[str, object],
    page: PageFile | None,
    strict: bool = True,
) -> CheckFailure:
    """Make a failure or difference whose message starts with the check's name.

    Parameters
    ----------
    check
        The check that failed, or the hint the verdict differs from.
    message
        What is wrong, or what differs.
    condition
        The cause when the same check can fail in several ways at this location.
    details
        The IDs of the item, entry, container or cell the problem is about.
    page
        The page the problem is on, or ``None`` when it is about the verdict as a
        whole or a piece across both pages.
    strict
        Whether the failure is strict, as `CheckFailure.strict` defines it. False
        for a hint difference.

    Returns
    -------
    CheckFailure
        The failure, with no ``left_because``.
    """

    return with_condition(
        CheckFailure(
            details=details,
            left_because=None,
            message=f"{check}: {message}",
            page_index=None if page is None else page.page_index,
            strict=strict,
        ),
        condition,
    )


def _first_unmatched_row(*, earlier: Sequence[str], later: Sequence[str]) -> int | None:
    """Match rows of the later table, in order, to distinct rows of the earlier one.

    Parameters
    ----------
    earlier
        The earlier table's rows that may be repeated, as comparison forms.
    later
        The later table's repeated header rows, as comparison forms.

    Returns
    -------
    int | None
        The position of the first later row that has no match among the earlier
        rows after the one the row before it matched, or ``None`` when every row
        matches.

    Examples
    --------
    >>> _first_unmatched_row(earlier=["title", "nameage"], later=["nameage"])
    >>> _first_unmatched_row(earlier=["nameage", "title"], later=["title", "nameage"])
    1
    """

    position = 0
    for index, row in enumerate(later):
        while position < len(earlier) and not _forms_match(row, earlier[position]):
            position += 1
        if position == len(earlier):
            return index
        position += 1
    return None


def _forms_match(first: str, second: str) -> bool:
    """Decide whether two texts in comparison form match.

    Parameters
    ----------
    first
        One text, in comparison form.
    second
        The other text, in comparison form.

    Returns
    -------
    bool
        Whether they are equal, or both have at least `_MIN_MATCH_CHARS` characters
        and a `_dice` coefficient of at least `_MATCH_DICE`. Two empty texts match.

    Examples
    --------
    >>> _forms_match("chapter3generalprovisions", "chapter3generalprovisons")
    True
    >>> _forms_match("ab", "abc")
    False
    """

    if first == second:
        return True
    if min(len(first), len(second)) < _MIN_MATCH_CHARS:
        return False
    return _dice(first, second) >= _MATCH_DICE


def _header_row_problems(piece: _Piece, *, count: int) -> list[CheckFailure]:
    """Check that a piece's repeated header rows repeat rows of the earlier table.

    Parameters
    ----------
    piece
        The piece.
    count
        Its ``repeated_header_rows``, above 0.

    Returns
    -------
    list[CheckFailure]
        A ``header_rows`` failure when either table has fewer than ``count`` rows
        or a later header row matches none of the earlier rows left in order.
    """

    end, start = piece.end, piece.start
    if end is None or start is None:
        return []

    claim = (
        f"{piece.name} says the first {count} rows of {start.id} repeat the header "
        f"of {end.id}"
    )
    later_rows = _table_rows(start)
    if later_rows is None or len(later_rows) < count:
        return [
            _failure(
                check="header_rows",
                condition="later_rows",
                details={"item": start.id},
                message=f"{claim}, but {start.id} has {len(later_rows or [])} table "
                "rows",
                page=piece.later,
            )
        ]
    if end.table is None or len(end.table.rows) < count:
        available = "no table" if end.table is None else f"fewer than {count} rows"
        return [
            _failure(
                check="header_rows",
                condition="earlier_rows",
                details={"item": end.id},
                message=f"{claim}, but {end.id} has {available}",
                page=piece.earlier,
            )
        ]

    # A kept page can hold a negative count, which would drop rows here.
    candidates = end.table.rows[: count + max(end.table.header_rows, 0)]
    unmatched = _first_unmatched_row(
        earlier=[comparison_form(_row_text(row)) for row in candidates],
        later=[comparison_form(_row_text(row)) for row in later_rows[:count]],
    )
    if unmatched is None:
        return []
    return [
        _failure(
            "header_rows",
            f"{claim}, but row {unmatched} of {start.id} matches none of the first "
            f"{len(candidates)} rows of {end.id}, in order",
            details={"item": start.id, "row": unmatched},
            page=piece.later,
            strict=False,
        )
    ]


def _issue(
    failure: CheckFailure,
    *,
    ids: frozenset[str],
    name: BreakCheckName | BreakComparisonName | BreakHintName,
    page_index: int,
) -> ReviewIssue:
    """Turn a check failure, hint difference or verdict difference into a review issue.

    Parameters
    ----------
    failure
        The failure or difference.
    ids
        The IDs of the items and containers on both pages of the break.
    name
        The check, hint or comparison that found it.
    page_index
        The page before the break.

    Returns
    -------
    ReviewIssue
        The issue, naming both pages in its message and its item or container when
        one of the pages has it.
    """

    return ReviewIssue(
        check=name,
        details=failure.details,
        item_id=_issue_item(failure.details, ids=ids),
        left_because=failure.left_because,
        message=f"{_pages(page_index)}: {failure.message}",
        page_index=page_index,
        step="page_breaks",
    )


def _issue_item(details: Mapping[str, object], *, ids: frozenset[str]) -> str | None:
    """Find the item or container a failure names, when the break's pages have it.

    Parameters
    ----------
    details
        The failure's ``details``.
    ids
        The IDs of the items and containers on both pages of the break.

    Returns
    -------
    str | None
        The ``item`` the failure names, or else its ``container``, when one of the
        pages has it, and otherwise ``None``.
    """

    for key in ("item", "container"):
        value = details.get(key)
        if isinstance(value, str) and value in ids:
            return value
    return None


def _items(page: PageFile) -> dict[str, Item]:
    """Index a page's items by ID.

    Parameters
    ----------
    page
        The page file.

    Returns
    -------
    dict[str, Item]
        The items by ID, in reading order.
    """

    return {item.id: item for item in page.items}


def _join_field_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that a piece sets the fields its join uses and leaves the others null.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure for each field that should be set and is null, or
        should be null and is set. The entries of ``continue_entry`` are left to
        `_continue_entry_problems`.
    """

    join = piece.piece.join
    used = _JOIN_FIELDS[join]
    failures = []
    for field in _JOIN_ONLY_FIELDS:
        if join == "continue_entry" and field in ("earlier_entry", "later_entry"):
            continue
        is_set = getattr(piece.piece, field) is not None
        if is_set != (field in used):
            failures.append(
                _failure(
                    check="joins",
                    condition=f"join_field:{join}:{field}",
                    details={"item": piece.piece.earlier_item},
                    message=f"{piece.name} uses {join}, so {field} must be "
                    f"{'set' if field in used else 'null'}",
                    page=None,
                )
            )
    return failures


def _join_kind_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that a piece's ends are of kinds its join joins.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure for each end whose item is of a kind the join does not
        end or start in. Figures, fields and formulas fit no join.
    """

    join = piece.piece.join
    return [
        _failure(
            check="joins",
            condition=f"item_kind:{join}",
            details={"item": item.id},
            message=f"{piece.name} uses {join}, which {verb} in "
            f"{_alternatives(sorted(kinds))} items, but it {verb} in {item.id}, a "
            f"{item.kind} item",
            page=page,
        )
        for item, page, verb, kinds in (
            (piece.end, piece.earlier, "ends", JOIN_END_KINDS[join]),
            (piece.start, piece.later, "starts", JOIN_START_KINDS[join]),
        )
        if item is not None and item.kind not in kinds
    ]


def _join_role_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that a piece's two ends are items of the same role.

    A unit takes one role, so assembly cannot join items of two roles without giving
    part of the unit the wrong role, such as a heading that becomes a list entry.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure when the two ends have different roles. A missing end
        is left to the ``ids`` check, and an end in page furniture to the
        ``furniture`` check.
    """

    end, start = piece.end, piece.start
    if (
        end is None
        or start is None
        or ItemRole.ARTIFACT in (end.role, start.role)
        or end.role == start.role
    ):
        return []
    return [
        _failure(
            check="joins",
            condition="item_role",
            details={"item": end.id},
            message=f"{piece.name} ends in {end.id}, a {end.role} item, and starts in "
            f"{start.id}, a {start.role} item, but a piece joins items of one role. "
            "Content that opens the later page under an item of another role does "
            "not carry on from it",
            page=None,
        )
    ]


def _later_cell_problems(
    cell: ContinuingCell,
    *,
    count: int,
    name: str,
    piece: _Piece,
    row: Sequence[TableCell] | None,
) -> list[CheckFailure]:
    """Check a continuing cell's later cell and text join.

    Parameters
    ----------
    cell
        The continuing cell.
    count
        The piece's repeated header rows, so the later cell is in row ``count``.
    name
        How messages name the continuing cell.
    piece
        Its piece.
    row
        The later table's first row after the repeated header rows, empty when the
        table has no such row, or ``None`` when ``repeated_header_rows`` is out of
        range.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure when the later cell is not in that row, when the text
        join is set with no later cell, and, for ``merge_split_row``, when the later
        cell's value in ``cell_joins`` is not null.
    """

    item = piece.piece.later_item
    later = cell.later_cell
    details: dict[str, object] = {"cell": later, "item": item, "row": count}
    failures = []
    if later is None and cell.text_join is not None:
        failures.append(
            _failure(
                check="joins",
                condition="unexpected_join",
                details={
                    "cell": cell.earlier_cell,
                    "item": piece.piece.earlier_item,
                    "row": cell.earlier_row,
                },
                message=f"{name} has no later cell, so its text_join must be null",
                page=piece.earlier,
            )
        )
    if later is not None and row is not None and not 0 <= later < len(row):
        failures.append(
            _failure(
                check="joins",
                condition="missing_later_cell",
                details=details,
                message=f"{name} names cell {later} as its later cell, but row {count} "
                f"of {item}, its first row after the repeated header rows, has "
                f"{len(row)} cells",
                page=piece.later,
            )
        )
    value = _cell_join_value(piece.piece, cell=later)
    if piece.piece.join == "merge_split_row" and value is not None:
        failures.append(
            _failure(
                check="joins",
                condition="duplicate_join",
                details=details,
                message=f"{name} names cell {later} of row {count} of {item} as its "
                "later "
                f"cell, so that cell's value in cell_joins must be null, not {value}",
                page=piece.later,
            )
        )
    return failures


def _later_value(cell: ContinuingCell | None) -> dict[str, object] | None:
    """Give what two verdicts can differ on for one continuing cell.

    Parameters
    ----------
    cell
        The continuing cell, or ``None`` when a verdict does not name its earlier
        cell.

    Returns
    -------
    dict[str, object] | None
        Its later cell and text join, or ``None``.
    """

    if cell is None:
        return None
    return {"later_cell": cell.later_cell, "text_join": cell.text_join}


def _linked(items: list[str] | None) -> str:
    """Write the items a verdict links a caption to, for a message.

    Parameters
    ----------
    items
        The link's items, or ``None`` when the verdict gives the caption no link.

    Returns
    -------
    str
        The items in brackets, or ``nothing``.

    Examples
    --------
    >>> _linked(["p0004-001", "p0004-003"])
    '[p0004-001, p0004-003]'
    >>> _linked(None)
    'nothing'
    """

    return "nothing" if items is None else _value(items)


def _linked_caption_problems(
    link: CaptionLink, *, page: PageFile, side: _Side
) -> list[CheckFailure]:
    """Check the caption of a caption link, on the page it is on.

    Parameters
    ----------
    link
        The caption link.
    page
        The page file of the page the caption is on.
    side
        Which page of the break that is.

    Returns
    -------
    list[CheckFailure]
        A strict failure when the caption's role is not caption, else a failure that
        is not strict when its ``caption_of_page`` does not point to the other page.
    """

    caption = _items(page)[link.caption]
    name = f"the caption link of {link.caption}"
    if caption.role != ItemRole.CAPTION:
        return [
            _failure(
                check="caption_links",
                condition="caption_role",
                details={"item": link.caption},
                message=f"{name} names {link.caption} as its caption, but its role is "
                f"{caption.role.value}. Only an item with role caption can be a "
                "link's caption",
                page=page,
            )
        ]
    flag = _SIDES[side][1]
    if caption.caption_of_page == flag:
        return []
    other = _SIDES["later" if side == "earlier" else "earlier"][0]
    return [
        _failure(
            "caption_links",
            f"{name} links {link.caption}, on {_SIDES[side][0]}, to {other}, but "
            f"page extraction gave it caption_of_page {_value(caption.caption_of_page)}"
            f", not {flag}. Keep the link only when the pages show that the caption "
            f"names a table or figure on {other}",
            details={"item": link.caption},
            page=page,
            strict=False,
        )
    ]


def _linked_item_problems(
    item_id: str,
    *,
    caption_side: _Side | None,
    found: tuple[_Side, PageFile, Item] | None,
    name: str,
) -> list[CheckFailure]:
    """Check one item a caption link names.

    Parameters
    ----------
    item_id
        The item's ID.
    caption_side
        Which page of the break the link's caption is on, or ``None`` when it is on
        neither.
    found
        Which page the item is on, that page's file and the item, or ``None`` when
        neither page has it.
    name
        How messages name the link.

    Returns
    -------
    list[CheckFailure]
        A strict failure when the item is on neither page, is on the caption's page,
        is not a table or figure, or is page furniture.
    """

    if found is None:
        return [
            _failure(
                check="caption_links",
                condition="unknown_target",
                details={"item": item_id},
                message=f"{name} names {item_id}, which is not an item on either page",
                page=None,
            )
        ]
    side, page, item = found
    problems = []
    if side == caption_side:
        problems.append(
            Reason(
                condition="target_page",
                message=f"which is on {_SIDES[side][0]}, the same page as its caption. "
                "A link names tables and figures on the other page",
            )
        )
    if item.kind not in _CAPTIONED_KINDS:
        problems.append(
            Reason(
                condition="target_kind",
                message=f"which is a {item.kind.value} item. A link names only tables "
                "and figures",
            )
        )
    if item.role == ItemRole.ARTIFACT:
        problems.append(
            Reason(
                condition="target_role",
                message="which is page furniture (role artifact)",
            )
        )
    return [
        _failure(
            check="caption_links",
            condition=problem.condition,
            details={"item": item_id},
            message=f"{name} names {item_id}, {problem}",
            page=page,
        )
        for problem in problems
    ]


def _marked_entry_problem(piece: _Piece) -> CheckFailure | None:
    """Check that ``continue_entry`` does not start in an entry with its own marker.

    A printed number or bullet starts a new entry, after a lead-in as after another
    entry, so no text carries on into an entry that has one. The entry the piece
    starts in is the one it names, or else its list's first entry.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    CheckFailure | None
        A ``joins`` failure when the piece starts in a list item and that entry's
        marker is not blank, and otherwise ``None``.
    """

    start = piece.start
    if start is None or start.kind != ItemKind.LIST or not start.entries:
        return None

    entry_id = piece.piece.later_entry or start.entries[0].id
    entry = next((entry for entry in start.entries if entry.id == entry_id), None)
    if entry is None or entry.marker is None or not entry.marker.strip():
        return None
    return _failure(
        "joins",
        f"{piece.name} uses continue_entry, but {entry.id} has its own marker "
        f"{entry.marker!r}, and a printed number or bullet starts a new entry, so no "
        "text carries on into it",
        details={"entry": entry.id, "item": start.id},
        page=piece.later,
        strict=False,
    )


def _marker_carrier(marker: ContinuationMarker, item: Item) -> str:
    """Find the text of the item or cell that carries a continuation marker.

    Parameters
    ----------
    marker
        A marker on an item or cell that exists.
    item
        The item it names.

    Returns
    -------
    str
        The cell's text when the marker names a cell, and otherwise the item's printed
        text.
    """

    rows = _table_rows(item)
    if rows is None or marker.row is None or marker.cell is None:
        return _printed_text(item)
    return rows[marker.row][marker.cell].text or ""


def _marker_details(marker: ContinuationMarker) -> dict[str, object]:
    """Name the item, row and cell of a continuation marker for a failure.

    Parameters
    ----------
    marker
        The marker.

    Returns
    -------
    dict[str, object]
        The marker's ``cell``, ``item`` and ``row``.
    """

    return {"cell": marker.cell, "item": marker.item, "row": marker.row}


def _marker_id_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that each of a piece's markers is on an item or cell that exists.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        An ``ids`` failure for each marker whose item is not on the later page,
        whose cell the item's table does not have, or that names a row without a
        cell or a cell without a row.
    """

    failures = []
    for marker, problem in piece.markers:
        if problem is not None:
            failures.append(
                _failure(
                    check="ids",
                    condition=problem.condition,
                    details=_marker_details(marker),
                    message=f"{piece.name} has the marker {marker.text!r} on "
                    f"{_marker_place(marker)}, but {problem}",
                    page=piece.later,
                )
            )
    return failures


def _marker_place(marker: ContinuationMarker) -> str:
    """Describe where a continuation marker is, for a message.

    Parameters
    ----------
    marker
        The marker.

    Returns
    -------
    str
        Such as ``p0004-002``, ``row 0 of p0004-002`` or
        ``row 0, cell 2 of p0004-002``.
    """

    if marker.row is None:
        return marker.item
    if marker.cell is None:
        return f"row {marker.row} of {marker.item}"
    return f"row {marker.row}, cell {marker.cell} of {marker.item}"


def _merge_split_row_problems(piece: _Piece) -> list[CheckFailure]:
    """Check the tables, header rows and cell joins of ``merge_split_row``.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure when either table has no rows, when
        ``repeated_header_rows`` leaves no row of the later table to merge, and for
        each problem with ``cell_joins``.
    """

    failures = []
    for item, page in ((piece.end, piece.earlier), (piece.start, piece.later)):
        if item is not None and item.kind == ItemKind.TABLE and not _table_rows(item):
            failures.append(
                _failure(
                    check="joins",
                    condition="missing_merge_rows",
                    details={"item": item.id},
                    message=f"{piece.name} merges a split row, but {item.id} has no "
                    "table rows",
                    page=page,
                )
            )

    rows = _table_rows(piece.start)
    count = piece.piece.repeated_header_rows
    if not rows or count is None:
        return failures
    if not 0 <= count < len(rows):
        return [
            *failures,
            _failure(
                check="joins",
                condition="merge_header_count",
                details={"item": piece.piece.later_item},
                message=f"{piece.name} has repeated_header_rows {count}, but it must "
                f"be from 0 to {len(rows) - 1} so that a row of "
                f"{piece.piece.later_item} is left to merge",
                page=piece.later,
            ),
        ]
    return failures + _cell_join_problems(piece, cells=rows[count], row=count)


def _mismatched_box_problems(links: Sequence[BoxLink]) -> list[CheckFailure]:
    """Check that each box in two forms names a table item and a container.

    Parameters
    ----------
    links
        The verdict's links between boxes, from `box_links`.

    Returns
    -------
    list[CheckFailure]
        An ``ids`` failure for each ID that is not a table item or a container on
        the page it is named for, and one for each box whose two IDs are both table
        items or both containers.
    """

    failures = []
    for link in links:
        if link.field != "mismatched_boxes":
            continue
        unknown = [end for end in link.ends if end.form is None]
        failures += [
            _failure(
                check="ids",
                condition="unknown_box",
                details={end.key: end.id},
                message=f"mismatched_boxes names {end.id}, which is not a table item "
                f"or a container on the {end.side} page",
                page=end.page,
            )
            for end in unknown
        ]
        containers = [end.form == "container" for end in link.ends]
        if unknown or containers[0] != containers[1]:
            continue
        same = (
            "containers. A box that is a container on both pages goes in containers"
            if containers[0]
            else "tables. A table on both pages carries on as a piece"
        )
        earlier = link.earlier
        failures.append(
            _failure(
                check="ids",
                condition="box_form",
                details={earlier.key: earlier.id},
                message=f"mismatched_boxes pairs {earlier.id} and {link.later.id}, "
                f"which are both {same}. An entry pairs a table item on one page with "
                "a container on the other",
                page=earlier.page,
            )
        )
    return failures


def _named_twice_problems(
    piece: _Piece, *, cells: Sequence[ContinuingCell], count: int
) -> list[CheckFailure]:
    """Check that no cell is named in two continuing cells of one piece.

    Parameters
    ----------
    piece
        The piece.
    cells
        Its continuing cells.
    count
        Its repeated header rows, the row of the later cells.

    Returns
    -------
    list[CheckFailure]
        A ``joins`` failure for each earlier cell named more than once, and for
        each later cell named more than once.
    """

    earlier, later = piece.piece.earlier_item, piece.piece.later_item
    failures = [
        _failure(
            check="joins",
            condition="duplicate_earlier_cell",
            details={"cell": position, "item": earlier, "row": row},
            message=f"{piece.name} names cell {position} of row {row} of {earlier} in "
            f"{times} continuing cells, and each cell goes on in one at most",
            page=piece.earlier,
        )
        for (row, position), times in Counter(
            (cell.earlier_row, cell.earlier_cell) for cell in cells
        ).items()
        if times > 1
    ]
    failures += [
        _failure(
            check="joins",
            condition="duplicate_later_cell",
            details={"cell": position, "item": later, "row": count},
            message=f"{piece.name} names cell {position} of row {count} of {later} as "
            f"the later cell of {times} continuing cells, and a cell is the later cell "
            "of one at most",
            page=piece.later,
        )
        for position, times in Counter(
            cell.later_cell for cell in cells if cell.later_cell is not None
        ).items()
        if times > 1
    ]
    return failures


def _new_entry_problems(piece: _Piece) -> list[CheckFailure]:
    """Check the ``level_change`` of ``new_entry`` against the entry it ends in.

    An entry sits at most one level below the entry before it, and goes back out at
    most as many levels as the entry the piece ends in sits deep on its page, which
    is the level of its list's last entry, or 0 for a text item. That second limit
    does not hold when the item the piece ends in is the first item of its page that
    is not page furniture, since its list may itself carry on from the page before.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A strict ``joins`` failure when ``level_change`` is above 1, and one that is
        not strict when it goes back out further than the entry the piece ends in
        sits deep. Nothing when ``level_change`` is null, which
        `_join_field_problems` reports.
    """

    change = piece.piece.level_change
    end = piece.end
    if change is None:
        return []
    if change > 1:
        return [
            _failure(
                check="joins",
                condition="entry_level",
                details={"item": piece.piece.later_item},
                message=f"{piece.name} has level_change {change}, but an entry sits at "
                "most "
                "one level below the entry before it, so level_change is at most 1",
                page=piece.later,
            )
        ]
    if end is None:
        return []
    depth = end.entries[-1].level if end.entries else 0
    first = next(
        (item.id for item in piece.earlier.items if item.role != ItemRole.ARTIFACT),
        None,
    )
    if change >= -depth or end.id == first:
        return []
    return [
        _failure(
            "joins",
            f"{piece.name} has level_change {change}, but the entry it ends in, in "
            f"{end.id}, is at level {depth} on its page, so the entry after the break "
            f"goes back out at most {depth} level{'' if depth == 1 else 's'} and "
            f"level_change is at least {-depth}. Keep it only when the pages show "
            "the list goes back out further",
            details={"item": end.id},
            page=piece.earlier,
            strict=False,
        )
    ]


# Each join's own checks, beside the ones that every join gets.
_JOIN_RULES: dict[Join, _JoinRule] = {
    "append_rows": _append_rows_problems,
    "continue_entry": _continue_entry_problems,
    "continue_text": _continue_text_problems,
    "merge_split_row": _merge_split_row_problems,
    "new_entry": _new_entry_problems,
}


def _page_ids(page: PageFile) -> frozenset[str]:
    """Collect the IDs of a page's items and containers.

    Parameters
    ----------
    page
        The page file.

    Returns
    -------
    frozenset[str]
        The IDs.
    """

    return frozenset(item.id for item in page.items) | frozenset(
        container.id for container in page.containers
    )


def _pages(page_index: int) -> str:
    """Name a break's two pages by number, for a review issue's message.

    Parameters
    ----------
    page_index
        The page before the break (0-based).

    Returns
    -------
    str
        Such as ``pages 4 and 5``, numbered from 1 as a PDF viewer shows them.

    Examples
    --------
    >>> _pages(3)
    'pages 4 and 5'
    """

    return f"pages {page_index + 1} and {page_index + 2}"


def _pair_differences(
    kept: ContinuingPiece, verifier: ContinuingPiece, *, name: str, page_index: int
) -> list[CheckFailure]:
    """Compare two paired pieces field by field.

    The end, the start and the join are compared first. When the joins are the
    same, the text join, the cell joins, the continuing cells, the number of
    repeated header rows and the level change are compared too. When they differ,
    the other fields follow from the join and are not compared.

    Parameters
    ----------
    kept
        The kept verdict's piece.
    verifier
        The verifier's piece.
    name
        How messages name the kept verdict's piece.
    page_index
        The page before the break.

    Returns
    -------
    list[CheckFailure]
        A difference for each compared field that differs, for each cell whose join
        differs, and for each continuing cell that differs.
    """

    compared = [
        _Compared(
            field="end",
            kept=_point(kept.earlier_item, kept.earlier_entry),
            label="the end",
            verifier=_point(verifier.earlier_item, verifier.earlier_entry),
        ),
        _Compared(
            field="start",
            kept=_point(kept.later_item, kept.later_entry),
            label="the start",
            verifier=_point(verifier.later_item, verifier.later_entry),
        ),
        _Compared(
            field="join", kept=kept.join, label="the join", verifier=verifier.join
        ),
    ]
    if kept.join == verifier.join:
        compared.append(
            _Compared(
                field="text_join",
                kept=kept.text_join,
                label="the text join",
                verifier=verifier.text_join,
            )
        )
        compared += _cell_join_values(kept.cell_joins, verifier.cell_joins)
        compared += _continuing_cell_values(
            kept.continuing_cells, verifier.continuing_cells
        )
        compared.append(
            _Compared(
                field="repeated_header_rows",
                kept=kept.repeated_header_rows,
                label="the number of repeated header rows",
                verifier=verifier.repeated_header_rows,
            )
        )
        compared.append(
            _Compared(
                field="level_change",
                kept=kept.level_change,
                label="the level change",
                verifier=verifier.level_change,
            )
        )
    return [
        _difference(
            value,
            f"in {name}, {value.label} is {_value(value.kept)} in the kept verdict "
            f"and {_value(value.verifier)} in the verifier's",
            page_index=page_index,
            where=kept,
        )
        for value in compared
        if value.kept != value.verifier
    ]


def _pair_pieces(
    kept: Sequence[ContinuingPiece], verifier: Sequence[ContinuingPiece]
) -> dict[int, int]:
    """Pair the pieces of two verdicts that are about the same content.

    Each kept piece is paired with the first unpaired verifier piece with the same
    end, the earlier item and entry. Then each kept piece still unpaired is paired
    with the first unpaired verifier piece with the same start, the later item and
    entry.

    Parameters
    ----------
    kept
        The kept verdict's pieces.
    verifier
        The verifier's pieces.

    Returns
    -------
    dict[int, int]
        The position of each paired verifier piece by the position of its kept
        piece, both from 0, in the kept verdict's order.
    """

    pairs: dict[int, int] = {}
    for same in (
        attrgetter("earlier_item", "earlier_entry"),
        attrgetter("later_item", "later_entry"),
    ):
        for position, piece in enumerate(kept):
            if position in pairs:
                continue
            match = next(
                (
                    other_position
                    for other_position, other in enumerate(verifier)
                    if other_position not in pairs.values()
                    and same(other) == same(piece)
                ),
                None,
            )
            if match is not None:
                pairs[position] = match
    return dict(sorted(pairs.items()))


def _piece_difference(
    piece: ContinuingPiece, *, kept: bool, page_index: int, position: int
) -> CheckFailure:
    """Describe a piece that only one of two verdicts gives.

    Parameters
    ----------
    piece
        The piece.
    kept
        Whether the piece is the kept verdict's, rather than the verifier's.
    page_index
        The page before the break.
    position
        The piece's position in its verdict, from 1.

    Returns
    -------
    CheckFailure
        The difference, with the piece's ends as its verdict's value and ``None`` as
        the other's.
    """

    ends = (
        f"{_point(piece.earlier_item, piece.earlier_entry)} to "
        f"{_point(piece.later_item, piece.later_entry)}"
    )
    owner, other = ("kept verdict", "verifier's") if kept else ("verifier", "kept")
    return _difference(
        _Compared(
            field="piece",
            kept=ends if kept else None,
            label="the piece",
            verifier=None if kept else ends,
        ),
        f"the {owner}'s {_piece_name(position, piece)}, joined with {piece.join}, "
        f"matches no piece of the {other} verdict",
        page_index=page_index,
        where=piece,
    )


def _piece_name(position: int, piece: ContinuingPiece) -> str:
    """Name a piece for a message by its position and the items it joins.

    Parameters
    ----------
    position
        The piece's position in its verdict, from 1.
    piece
        The piece.

    Returns
    -------
    str
        Such as ``piece 2 (p0003-007 to p0004-001)``.
    """

    return f"piece {position} ({piece.earlier_item} to {piece.later_item})"


def _pieces(
    verdict: BreakVerdict, *, earlier: PageFile, later: PageFile
) -> list[_Piece]:
    """Pair each of a verdict's pieces with the items it joins.

    Parameters
    ----------
    verdict
        The verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    list[_Piece]
        The pieces in the verdict's order, numbered from 1 in their names.
    """

    earlier_items = _items(earlier)
    later_items = _items(later)
    return [
        _Piece(
            earlier=earlier,
            earlier_items=earlier_items,
            end=earlier_items.get(piece.earlier_item),
            later=later,
            later_items=later_items,
            name=_piece_name(position, piece),
            piece=piece,
            start=later_items.get(piece.later_item),
        )
        for position, piece in enumerate(verdict.pieces, start=1)
    ]


def _point(item: str, entry: str | None) -> str:
    """Name where a piece ends or starts, for a difference between two verdicts.

    Parameters
    ----------
    item
        The item's ID.
    entry
        The list entry's ID, or ``None`` when the piece names no entry.

    Returns
    -------
    str
        The item's ID when the piece names no entry, and the entry's ID when the
        entry belongs to the item, since an entry's ID starts with its item's.
        Otherwise both, so that two points with the same entry under different
        items differ.

    Examples
    --------
    >>> _point("p0004-002", "p0004-002.3")
    'p0004-002.3'
    >>> _point("p0004-002", None)
    'p0004-002'
    >>> _point("p0004-001", "p0004-002.3")
    'p0004-001 (entry p0004-002.3)'
    """

    if entry is None:
        return item
    # An entry's ID is its list's ID, a dot and its position, so the entry ID
    # alone names the item too. An entry from another item breaks the `ids` check,
    # and naming both keeps that point apart from the same entry under its own item.
    if entry.startswith(f"{item}."):
        return entry
    return f"{item} (entry {entry})"


def _printed_forms(page: PageFile) -> list[str]:
    """List the texts printed on a page that a repeated item can repeat.

    Parameters
    ----------
    page
        The page file.

    Returns
    -------
    list[str]
        In comparison form, leaving out empty ones, each item's text, each list
        entry's text and each table row's cell texts joined in order.
    """

    forms = (
        comparison_form(part) for item in page.items for part in _printed_parts(item)
    )
    return [form for form in forms if form]


def _printed_parts(item: Item) -> list[str]:
    """List the texts an item prints.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    list[str]
        Its text, each list entry's text and each table row's cell texts joined in
        order, leaving out empty ones.
    """

    parts = [item.text or ""]
    parts += [entry.text for entry in item.entries or []]
    parts += [_row_text(row) for row in _table_rows(item) or []]
    return [part for part in parts if part]


def _printed_text(item: Item) -> str:
    """Join the texts an item prints.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    str
        The parts from `_printed_parts`, joined with spaces.
    """

    return " ".join(_printed_parts(item))


def _repeat_cell_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that each ``repeat`` cell of a merged row repeats a cell above it.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        A ``repeats`` failure for each cell of the merged row whose cell join is
        ``repeat`` and that has no text, or whose text matches the text of no cell
        in the split row on the earlier page, the earlier table's last row. A cell
        join with no cell in the merged row, and missing tables or rows, are left to
        the ``joins`` check.
    """

    cell_joins = piece.piece.cell_joins
    count = piece.piece.repeated_header_rows
    earlier_rows, later_rows = _table_rows(piece.end), _table_rows(piece.start)
    if (
        piece.piece.join != "merge_split_row"
        or cell_joins is None
        or count is None
        or not earlier_rows
        or not later_rows
        or not 0 <= count < len(later_rows)
    ):
        return []

    # Any cell of the split row counts, so cells that span differently on the two
    # pages still match.
    split_row = [
        form for cell in earlier_rows[-1] if (form := comparison_form(cell.text or ""))
    ]
    item = piece.piece.later_item
    failures = []
    for position, (cell_join, cell) in enumerate(
        zip(cell_joins, later_rows[count], strict=False)
    ):
        form = comparison_form(cell.text or "")
        if cell_join != "repeat" or (
            form and any(repeat_matches(form, text) for text in split_row)
        ):
            continue
        problem = (
            f"its text matches no cell of the split row, the last row of "
            f"{piece.piece.earlier_item}"
            if form
            else "that cell has no text"
        )
        failures.append(
            _failure(
                check="repeats",
                condition="empty_repeat",
                details={"cell": position, "item": item, "row": count},
                message=f"{piece.name} gives cell {position} of row {count} of {item} "
                f"the cell join repeat, but {problem}",
                page=piece.later,
                # Text that matches no cell above is not strict. A cell with no
                # text is.
                strict=not form,
            )
        )
    return failures


def _repeat_note(text_join: TextJoin | None) -> str:
    """Say where ``repeat`` belongs, for a message about a piece's text join.

    Parameters
    ----------
    text_join
        The piece's text join.

    Returns
    -------
    str
        A sentence to end the message with when the text join is ``repeat``, and an
        empty string otherwise.
    """

    if text_join != "repeat":
        return ""
    return ". repeat is only for cells, in cell_joins and continuing_cells"


def _repeat_problems(
    piece: _Piece, *, late: set[tuple[str, str]], printed: Sequence[str]
) -> list[CheckFailure]:
    """Check each claimed repeat's position and recorded content.

    Parameters
    ----------
    piece
        The piece.
    late
        Each start paired with a claimed repeat that follows it.
    printed
        The texts printed on the earlier page, from `_printed_forms`.

    Returns
    -------
    list[CheckFailure]
        Strict failures for misplaced repeats and non-strict failures for
        unsupported content. The ID check handles missing items.
    """

    failures = []
    start = piece.piece.later_item
    for item_id in piece.piece.repeated_items:
        item = piece.later_items.get(item_id)
        if item is None:
            continue
        claim = f"{piece.name} names {item_id} as a repeated item"
        if (start, item_id) in late:
            failures.append(
                _failure(
                    check="repeats",
                    details={"item": item_id, "later_item": start},
                    message=(
                        f"{claim}, but it follows {start}. Repeated items must "
                        "come before the continuation starts"
                    ),
                    page=piece.later,
                )
            )
        problem = repeat_content_problem(earlier=piece.earlier, item=item)
        if problem is not None:
            field, reason = problem
            failures.append(
                _failure(
                    check="repeats",
                    details={"field": field, "item": item_id},
                    message=f"{claim}, but {reason}",
                    page=piece.later,
                    strict=False,
                )
            )
            # A formula's printed text is already part of the comparison.
            continue
        form = comparison_form(item.text or "")
        if form and not any(
            repeat_matches(form=form, printed=text) for text in printed
        ):
            failures.append(
                _failure(
                    check="repeats",
                    details={"item": item_id},
                    message=(
                        f"{claim}, but its text matches no text printed on the earlier "
                        "page"
                    ),
                    page=piece.later,
                    strict=False,
                )
            )
    return failures


def _repeated_id_problems(piece: _Piece) -> list[CheckFailure]:
    """Check that a piece's repeated items are on the later page.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    list[CheckFailure]
        An ``ids`` failure for each repeated item the later page does not have.
    """

    return [
        _failure(
            check="ids",
            condition="unknown_repeat",
            details={"item": item_id},
            message=f"{piece.name} names {item_id} as a repeated item, but it is not "
            "an item on the later page",
            page=piece.later,
        )
        for item_id in piece.piece.repeated_items
        if item_id not in piece.later_items
    ]


def _repeated_start_problems(
    verdict: BreakVerdict, *, later: PageFile
) -> list[CheckFailure]:
    """Check that no repeated item is also where a piece starts.

    Parameters
    ----------
    verdict
        The verdict.
    later
        The page file of the page after the break.

    Returns
    -------
    list[CheckFailure]
        A ``duplicates`` failure for each such item, once each.
    """

    starts = {piece.later_item for piece in verdict.pieces}
    repeated = dict.fromkeys(
        item_id for piece in verdict.pieces for item_id in piece.repeated_items
    )
    return [
        _failure(
            check="duplicates",
            condition="repeated_start",
            details={"item": item_id},
            message=f"{item_id} is both a repeated item and where a piece starts",
            page=later,
        )
        for item_id in repeated
        if item_id in starts
    ]


def _row_text(cells: Sequence[TableCell]) -> str:
    """Join a table row's cell texts in order.

    Parameters
    ----------
    cells
        The row's cells.

    Returns
    -------
    str
        The texts of the cells that have text, joined with spaces.
    """

    return " ".join(cell.text for cell in cells if cell.text)


def _start_has_marker(piece: _Piece) -> bool:
    """Tell whether the verdict names a continuation marker in a piece's start.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    bool
        Whether one of the piece's markers is on its start item and, when that item
        is a table, on the row its start text comes from, the first row after the
        repeated header rows.
    """

    start = piece.start
    if start is None:
        return False
    row = (
        (piece.piece.repeated_header_rows or 0)
        if start.kind == ItemKind.TABLE
        else None
    )
    return any(
        marker.item == start.id and (row is None or marker.row == row)
        for marker in piece.piece.markers
    )


def _start_text(piece: _Piece) -> str | None:
    """Find the text a piece starts with on the later page.

    Parameters
    ----------
    piece
        The piece.

    Returns
    -------
    str | None
        The start entry's text when the piece names one, a list item's first entry
        otherwise, the cell texts of a table's first row after the repeated header
        rows, or the item's text. ``None`` when there is no such text.
    """

    start = piece.start
    if start is None:
        return None
    if piece.piece.later_entry is not None:
        return _entry_text(start, piece.piece.later_entry)
    if start.kind == ItemKind.LIST:
        return next((entry.text for entry in start.entries or []), None)
    if start.kind == ItemKind.TABLE:
        rows = _table_rows(start) or []
        count = piece.piece.repeated_header_rows or 0
        return _row_text(rows[count]) if 0 <= count < len(rows) else None
    return start.text


def _table_rows(item: Item | None) -> list[list[TableCell]] | None:
    """Get an item's table rows.

    Parameters
    ----------
    item
        The item, if any.

    Returns
    -------
    list[list[TableCell]] | None
        The rows, or ``None`` when there is no item or it has no table.
    """

    if item is None or item.table is None:
        return None
    return item.table.rows


def _unlinked_caption_problems(
    verdict: BreakVerdict, *, earlier: PageFile, later: PageFile
) -> list[CheckFailure]:
    """Find the captions flagged as naming an item across the break that no link names.

    Parameters
    ----------
    verdict
        The verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    list[CheckFailure]
        A failure that is not strict for each caption on the earlier page with
        ``caption_of_page`` ``after``, and each on the later page with ``before``,
        that is the caption of no link.
    """

    linked = {link.caption for link in verdict.caption_links}
    failures = []
    for side, page in (("earlier", earlier), ("later", later)):
        here, flag = _SIDES[side]
        other = _SIDES["later" if side == "earlier" else "earlier"][0]
        failures += [
            _failure(
                "caption_links",
                f"{item.id}, on {here}, is a caption with caption_of_page {flag}, but "
                f"no caption link names it. Link it to the tables and figures it "
                f"names on {other}, or leave it out when it names none there",
                details={"item": item.id},
                page=page,
                strict=False,
            )
            for item in page.items
            if item.role == ItemRole.CAPTION
            and item.caption_of_page == flag
            and item.id not in linked
        ]
    return failures


def _value(value: object) -> str:
    """Write a verdict's value for a message, with ``null`` for a missing value.

    Parameters
    ----------
    value
        The value.

    Returns
    -------
    str
        The value as text, with a list's values in brackets and an object's fields in
        braces.

    Examples
    --------
    >>> _value(None)
    'null'
    >>> _value(["space", None, "repeat"])
    '[space, null, repeat]'
    >>> _value({"later_cell": 1, "text_join": None})
    '{later_cell: 1, text_join: null}'
    >>> _value(1)
    '1'
    """

    if value is None:
        return "null"
    if isinstance(value, list):
        return "[" + ", ".join(_value(part) for part in value) + "]"
    if isinstance(value, dict):
        parts = (f"{key}: {_value(part)}" for key, part in value.items())
        return "{" + ", ".join(parts) + "}"
    return str(value)


def box_links(
    verdict: BreakVerdict, *, earlier: PageFile, later: PageFile
) -> list[BoxLink]:
    """Read every link a verdict gives between boxes, for the checks and assembly.

    Parameters
    ----------
    verdict
        The verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    list[BoxLink]
        One link per entry of ``containers``, then of ``mismatched_boxes``, in order,
        with repeated and wrong entries included.
    """

    named: list[tuple[_BoxField, int, ContinuingContainer | MismatchedBox]] = [
        ("containers", position, pair)
        for position, pair in enumerate(verdict.containers)
    ]
    named += [
        ("mismatched_boxes", position, pair)
        for position, pair in enumerate(verdict.mismatched_boxes)
    ]
    pages: dict[_Side, PageFile] = {"earlier": earlier, "later": later}
    forms = {side: _box_forms(page) for side, page in pages.items()}
    # A dictionary keeps each partner once, in the order the verdict names them.
    partners: dict[tuple[_Side, str], dict[str, None]] = {}
    for _, _, pair in named:
        partners.setdefault(("earlier", pair.earlier), {})[pair.later] = None
        partners.setdefault(("later", pair.later), {})[pair.earlier] = None

    def end(box_id: str, *, side: _Side) -> _BoxEnd:
        """Read what a link names on one page."""

        form = forms[side].get(box_id)
        is_item = box_id in forms[side] and form != "container"
        return _BoxEnd(
            form=form,
            id=box_id,
            key="item" if is_item else "container",
            page=pages[side],
            partners=tuple(partners[side, box_id]),
            side=side,
        )

    return [
        BoxLink(
            earlier=end(pair.earlier, side="earlier"),
            field=field,
            later=end(pair.later, side="later"),
            position=position,
        )
        for field, position, pair in named
    ]


# The checks, in the order they run.
CHECKS: dict[BreakCheckName, Check] = {
    "ids": _check_ids,
    "continues": _check_continues,
    "duplicates": _check_duplicates,
    "joins": _check_joins,
    "caption_links": _check_caption_links,
    "furniture": _check_furniture,
    "header_rows": _check_header_rows,
    "repeats": _check_repeats,
    "markers": _check_markers,
}


def check_ids(
    verdict: BreakVerdict, earlier: PageFile, later: PageFile
) -> list[CheckFailure]:
    """Run only the ``ids`` check on a verdict.

    Parameters
    ----------
    verdict
        The verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    list[CheckFailure]
        The check's failures.
    """

    return run_checks(verdict, earlier, later)["ids"]


def check_issues(
    checks: Sequence[BreakCheckResult], *, earlier: PageFile, later: PageFile
) -> list[ReviewIssue]:
    """Turn each failure of the checks on a verdict into a review issue.

    Parameters
    ----------
    checks
        The check results on the verdict, from `check_results`.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    list[ReviewIssue]
        One issue per failure, in the order the checks run, each on the page before
        the break, naming both pages in its message, with step ``page_breaks``.
    """

    ids = _page_ids(earlier) | _page_ids(later)
    return [
        _issue(failure, ids=ids, name=result.name, page_index=earlier.page_index)
        for result in checks
        for failure in result.failures
    ]


def check_joins(
    verdict: BreakVerdict, earlier: PageFile, later: PageFile
) -> list[CheckFailure]:
    """Run only the ``joins`` check on a verdict.

    Parameters
    ----------
    verdict
        The verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    list[CheckFailure]
        The check's failures.
    """

    return run_checks(verdict, earlier, later)["joins"]


def check_results(
    failures: Mapping[BreakCheckName, list[CheckFailure]], *, attempts: int
) -> list[BreakCheckResult]:
    """Record each check's result on the kept verdict, in the order the checks run.

    Parameters
    ----------
    failures
        Each check's failures on the kept verdict, from `run_checks`.
    attempts
        How many verdicts were checked from the model that gave it.

    Returns
    -------
    list[BreakCheckResult]
        The results for the verdict file's ``checks``.
    """

    return [
        BreakCheckResult(
            attempts=attempts,
            failures=failures[name],
            name=name,
            passed=not failures[name],
        )
        for name in failures
    ]


def check_start_markers(
    verdict: BreakVerdict, earlier: PageFile, later: PageFile, context: BreakContext
) -> list[CheckFailure]:
    """Compare where pieces start with the survey's start markers.

    A piece starts with the start entry's text, a list's first entry, the cell texts
    of a table's first row after the repeated header rows, or the start item's text.
    A start marker whose comparison form is empty is skipped. Two kinds of piece are
    skipped too: an ``append_rows`` piece, whose new rows can begin with a start
    marker while the table carries on, and a piece whose verdict names a
    continuation marker in its start, on its start item and, for a table, on the
    row its start text comes from.

    Parameters
    ----------
    verdict
        The verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.
    context
        The break's context, with the survey's start markers.

    Returns
    -------
    list[CheckFailure]
        A difference for each piece that is not skipped and whose start begins with
        a start marker in comparison form, naming the first such marker.
    """

    markers = [
        (marker, form)
        for marker in context.start_markers
        if (form := comparison_form(marker.text))
    ]
    differences = []
    for piece in _pieces(verdict, earlier=earlier, later=later):
        if piece.piece.join == "append_rows" or _start_has_marker(piece):
            continue
        start = comparison_form(_start_text(piece) or "")
        found = next(
            (marker for marker, form in markers if start.startswith(form)), None
        )
        if found is not None:
            differences.append(
                _failure(
                    "start_markers",
                    f"{piece.name} starts with {found.text!r}, which the survey found "
                    "marks where a new unit of content starts, and the verdict joins "
                    "it to the earlier page",
                    details={
                        "entry": piece.piece.later_entry,
                        "item": piece.piece.later_item,
                        "marker": found.text,
                    },
                    page=later,
                    strict=False,
                )
            )
    return differences


# The hints, in the order they run.
HINTS: dict[BreakHintName, Hint] = {"start_markers": check_start_markers}


def compare_verdicts(
    kept: BreakVerdict, verifier: BreakVerdict, *, page_index: int
) -> list[CheckFailure]:
    """Compare the kept verdict for a break with the verifier's.

    When only one verdict says content continues, that is the one difference about
    pieces, and when neither does, no piece is compared. Otherwise the pieces are
    paired by their end, then by their start. Each piece left unpaired is a
    difference, the kept verdict's first, and each pair is compared field by field
    in the kept verdict's order. Continuing cells are paired by their earlier cell,
    and each one whose later cell or text join differs, or that only one verdict
    names, is a difference. Caption links are compared whatever ``continues`` says,
    paired by their caption, and each link only one verdict gives, or whose items
    differ, is a difference after those about pieces. Repeated items, markers,
    containers, boxes in two forms and the reason are not compared.

    Parameters
    ----------
    kept
        The kept verdict.
    verifier
        The verifier's verdict.
    page_index
        The page before the break, where every difference is recorded.

    Returns
    -------
    list[CheckFailure]
        One ``verdicts_differ`` difference per way the verdicts differ, empty when
        they match. Each names the field, both values, and the piece's end on the
        earlier page or the link's caption in its ``details``.
    """

    links = _caption_link_differences(kept, verifier, page_index=page_index)
    if kept.continues != verifier.continues:
        return [_continues_difference(kept, verifier, page_index=page_index), *links]
    if not kept.continues:
        return links

    pairs = _pair_pieces(kept.pieces, verifier.pieces)
    paired = set(pairs.values())
    differences = [
        _piece_difference(piece, kept=True, page_index=page_index, position=index + 1)
        for index, piece in enumerate(kept.pieces)
        if index not in pairs
    ]
    differences += [
        _piece_difference(piece, kept=False, page_index=page_index, position=index + 1)
        for index, piece in enumerate(verifier.pieces)
        if index not in paired
    ]
    for index, other in pairs.items():
        piece = kept.pieces[index]
        differences += _pair_differences(
            piece,
            verifier.pieces[other],
            name=_piece_name(index + 1, piece),
            page_index=page_index,
        )
    return differences + links


def compare_with_hints(
    verdict: BreakVerdict, earlier: PageFile, later: PageFile, context: BreakContext
) -> dict[BreakHintName, list[CheckFailure]]:
    """Compare a verdict with every hint, in order.

    Parameters
    ----------
    verdict
        The verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.
    context
        The break's context.

    Returns
    -------
    dict[BreakHintName, list[CheckFailure]]
        Each hint's differences, in the order the hints run, with an empty list for
        a hint the verdict agrees with.
    """

    return {
        name: hint(verdict, earlier, later, context) for name, hint in HINTS.items()
    }


def earlier_cell_problem(
    *, cell: ContinuingCell, item: str, rows: Sequence[Sequence[TableCell]]
) -> Reason | None:
    """Find what is wrong with the earlier cell that a verdict continues.

    Parameters
    ----------
    cell
        The link between the two cells.
    item
        The ID of the earlier table.
    rows
        The earlier table's rows.

    Returns
    -------
    Reason | None
        The problem, or ``None`` if the cell exists and reaches the table's last row.
    """

    row, position = cell.earlier_row, cell.earlier_cell
    found = _cell_at(rows, cell=position, row=row)
    named = f"names cell {position} of row {row} of {item}"
    if found is None:
        return Reason(
            condition="missing_earlier_cell",
            message=f"{named}, which {item} does not have",
        )
    if row + found.row_span != len(rows):
        return Reason(
            condition="earlier_span",
            message=f"{named}, whose rows end at row {row + found.row_span - 1}, but a "
            f"cell that goes on past the break reaches row {len(rows) - 1}, the last "
            f"row of {item}",
        )
    return None


def entry_end_message(
    *, entry: str | None, field: str, item: Item, last: bool
) -> Reason | None:
    """Say what is wrong with one end of ``continue_entry``, given its item's kind.

    Parameters
    ----------
    entry
        The entry the piece names at this end, if any.
    field
        The piece's field for the entry, ``earlier_entry`` or ``later_entry``.
    item
        The item at this end.
    last
        Whether the end is on the earlier page, where a list ends in its last entry.
        On the later page a list starts in its first entry.

    Returns
    -------
    Reason | None
        The problem when a text item's end names an entry, when a list item has no
        entries, or when a list item's end is not its last or first entry, and
        otherwise ``None``.
    """

    if item.kind == ItemKind.TEXT:
        if entry is None:
            return None
        return Reason(
            condition="unexpected_entry",
            message=f"{item.id} is a text item, so {field} must be null",
        )
    if item.kind != ItemKind.LIST:
        return None

    entries = _entry_ids(item)
    if not entries:
        return Reason(
            condition="empty_list", message=f"{item.id} is a list item with no entries"
        )
    wanted = entries[-1] if last else entries[0]
    if entry == wanted:
        return None
    return Reason(
        condition="entry_position",
        message=f"{item.id} is a list item, so {field} must be its "
        f"{'last' if last else 'first'} entry, {wanted}",
    )


def hint_results(
    differences: Mapping[BreakHintName, list[CheckFailure]],
) -> list[BreakHintResult]:
    """Record each hint's differences on the kept verdict, in the order the hints run.

    Parameters
    ----------
    differences
        Each hint's differences on the kept verdict, from `compare_with_hints`.

    Returns
    -------
    list[BreakHintResult]
        The results for the verdict file's ``hints``.
    """

    return [
        BreakHintResult(differences=found, name=name)
        for name, found in differences.items()
    ]


def marker_place_problem(
    marker: ContinuationMarker, item: Item | None
) -> Reason | None:
    """Say what is wrong with where a continuation marker is.

    A marker is on an item, with no row and no cell, or on a cell, with both. The
    checks and assembly both use this, so assembly places every marker that passes.

    Parameters
    ----------
    marker
        The marker.
    item
        The item it names, if it is on the later page.

    Returns
    -------
    Reason | None
        Why the marker is not on an item or cell that exists, or ``None`` when it is.
    """

    rows = _table_rows(item)
    if item is None:
        condition = "marker_item"
        message = f"{marker.item} is not an item on the later page"
    elif marker.row is None and marker.cell is None:
        return None
    elif marker.row is None:
        condition = "missing_marker_row"
        message = "the marker gives a cell and no row"
    elif rows is None:
        condition = "marker_table"
        message = f"{item.id} has no table rows"
    elif not 0 <= marker.row < len(rows):
        condition = "marker_row"
        message = f"{item.id} has no row {marker.row}"
    elif marker.cell is None:
        condition = "missing_marker_cell"
        message = "the marker gives a row and no cell"
    elif not 0 <= marker.cell < len(rows[marker.row]):
        condition = "marker_cell"
        message = f"row {marker.row} of {item.id} has no cell {marker.cell}"
    else:
        return None
    return Reason(condition=condition, message=message)


def rechecked(
    *,
    earlier: PageFile,
    later: PageFile,
    record: ProducerRecord,
    result: BreakFile | BreakVerification,
    retries: int,
) -> list[BreakCheckResult] | None:
    """Run today's checks on a saved verdict.

    Parameters
    ----------
    earlier
        The earlier page.
    later
        The later page.
    record
        The saved record of the request that gave the verdict.
    result
        The saved verdict or second judgment.
    retries
        How many times the model could answer again.

    Returns
    -------
    list[BreakCheckResult] | None
        The checks with each failure's reason, or ``None`` when a strict failure is not
        on record.
    """

    attempts = (
        result.attempts
        if isinstance(result, BreakVerification)
        else result.checks[0].attempts
    )
    checks = retained_checks(
        check_retries=retries,
        checks=check_results(
            attempts=attempts,
            failures=run_checks(earlier=earlier, later=later, verdict=result.verdict),
        ),
        exhausted_strict=record.exhausted_strict,
        saved=result.checks,
    )
    if checks is None:
        return None
    return [BreakCheckResult.model_validate(check) for check in checks]


def repeat_matches(form: str, printed: str) -> bool:
    """Decide whether a repeated item's text matches a text on the earlier page.

    Parameters
    ----------
    form
        The repeated item's text, in comparison form and not empty.
    printed
        A text on the earlier page, in comparison form and not empty.

    Returns
    -------
    bool
        Whether the two match by `_forms_match`, or either contains the other.

    Examples
    --------
    >>> repeat_matches("chapter3continued", "chapter3")
    True
    """

    return _forms_match(form, printed) or form in printed or printed in form


def retry_message(failures: Mapping[BreakCheckName, list[CheckFailure]]) -> str:
    """Write the message that sends a verdict back to the model.

    Parameters
    ----------
    failures
        Each check's failures to send back, from the retry rule's
        `pydelity.utils.check_retries.Ruling.send_back`.

    Returns
    -------
    str
        A line asking for the whole verdict again, then the failures in groups, one
        per line. Hint differences are never part of it.
    """

    return (
        "Your verdict has problems that can be checked without reading the pages. "
        "Answer again with the whole verdict.\n"
        + failure_groups(failures, shown="the two pages")
    )


def review_issues(  # noqa: PLR0913 - the break's pages, verdict, and what was found
    *,
    checks: Sequence[BreakCheckResult],
    earlier: PageFile,
    hints: Sequence[BreakHintResult],
    later: PageFile,
    verdict: BreakVerdict,
    verification: BreakVerification | None,
) -> list[ReviewIssue]:
    """Collect a break's review issues.

    Parameters
    ----------
    checks
        The check results on the kept verdict, from `check_results`.
    earlier
        The page file of the page before the break.
    hints
        The hint results on the kept verdict, from `hint_results`.
    later
        The page file of the page after the break.
    verdict
        The kept verdict, for the boxes in two forms it records.
    verification
        The verifier's second judgment, or ``None`` when no verifier ran.

    Returns
    -------
    list[ReviewIssue]
        The checks still failing on the kept verdict, then its hint differences,
        then each box in two forms that either verdict records, then each way the
        verifier's verdict differs from the kept verdict. Hint differences are left
        out when the verifier's verdict matches the kept verdict, since two
        judgments of the page images agree. Boxes in two forms are always listed.
        The checks the verifier's verdict fails are not listed. Each issue is on the
        page before the break and names both pages in its message.
    """

    ids = _page_ids(earlier) | _page_ids(later)
    issues = check_issues(checks, earlier=earlier, later=later)
    if verification is None or verification.differences:
        issues += [
            _issue(difference, ids=ids, name=result.name, page_index=earlier.page_index)
            for result in hints
            for difference in result.differences
        ]
    issues += _box_issues(
        earlier=earlier, later=later, verdict=verdict, verification=verification
    )
    if verification is not None:
        issues += [
            _issue(
                difference,
                ids=ids,
                name="verdicts_differ",
                page_index=earlier.page_index,
            )
            for difference in verification.differences
        ]
    return issues


def run_checks(
    verdict: BreakVerdict, earlier: PageFile, later: PageFile
) -> dict[BreakCheckName, list[CheckFailure]]:
    """Run every check on a verdict, in order.

    Parameters
    ----------
    verdict
        The verdict.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    dict[BreakCheckName, list[CheckFailure]]
        Each check's failures, in the order the checks run, with an empty list for
        a check that passed.
    """

    reading = _Reading(
        earlier=earlier,
        later=later,
        links=box_links(verdict, earlier=earlier, later=later),
        pieces=_pieces(verdict, earlier=earlier, later=later),
        verdict=verdict,
    )
    return {name: check(reading) for name, check in CHECKS.items()}
