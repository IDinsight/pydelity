"""Page-break verification's data: the verdicts and the verdict file.

`BreakVerdict` is what page-break verification's model answers for the break between
two consecutive pages, as the judge and, when it is on, as the verifier, which judges
the break a second time without seeing the judge's verdict. Like the other steps'
answers, it uses only strings, integers, booleans, enums, lists and objects, with no
patterns or bounds, so it fits every provider's structured output. Every piece has
the same fields, with the fields its join does not use set to null.
`pydelity.verifying.validators` checks which fields go with which join, and what else
code can decide about a verdict.

A verdict names items, list entries and containers by the IDs in the two pages' page
files. A box or table that page extraction gave as a table on one page and as a
container on the other is recorded apart from the pieces, since no join links a
table's content to a container's. So is a caption on one page that names a table or
figure on the other, since a caption joins no text. The verdict file
(``page_breaks/<NNNN>-<NNNN>.json``, `BreakFile`) keeps the judge's verdict with its
checks, hints, review issues and what it was made from, and the verifier's verdict
with how it differs from the judge's.

Output models accept fields they do not know, so a file written by a newer pydelity
with the same major ``schema_version`` still loads.
"""

# Standard Library
import unicodedata

from dataclasses import replace
from datetime import datetime
from typing import Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict

# Package Library
from pydelity.extracting.schemas import (
    MARKED_FIELD_TYPES,
    FieldContent,
    Item,
    PageFile,
    RenderingSettings,
)
from pydelity.providers.profiles import Effort
from pydelity.review import BreakCheckName, BreakHintName, CheckFailure, ReviewIssue
from pydelity.surveying.schemas import ItemKind, StartMarker
from pydelity.utils.fingerprints import (
    FileOrigin,
    RecordedOutcome,
    RequestEvidence,
    RequestInputs,
    recorded_outcomes,
)

# How a continuing piece joins the later page's content to the earlier page's.
# ``continue_text`` joins a text item to a text item, or a code item to a code item.
# ``continue_entry`` joins text where at least one end is a list entry. ``new_entry``
# continues a list with a new entry, from the list on the earlier page, or from a text
# item when page extraction read the list's part on that page as text, and its
# ``level_change`` says how deep the new entry sits.
# ``append_rows`` continues a table with new rows. ``merge_split_row`` merges the row
# the break cuts with the later page's first row after any repeated header rows.
type Join = Literal[
    "continue_text",
    "continue_entry",
    "new_entry",
    "append_rows",
    "merge_split_row",
]

# How a verdict was made: by a model, or without a request because a page of the
# break has no content items, so nothing can continue.
type Judgment = Literal["model", "no_content"]

# How two pieces of text join across the break: with a space, with nothing between
# them, by removing the hyphen at the end of the earlier piece, or with a line break,
# for code and for the cells of a split row. ``repeat`` is only for the cells of a
# split row: the later cell only repeats the text of the cell above it, so the text
# is kept once.
type TextJoin = Literal["space", "no_space", "dehyphenate", "newline", "repeat"]


def _field_prompt(field: FieldContent) -> str:
    """Compare prompts across line breaks, preserving numbers and symbols."""

    text = unicodedata.normalize("NFKC", field.prompt or "")
    return " ".join(text.casefold().split())


def _repeat_content(item: Item) -> tuple[object, ...]:
    """Keep the printed parts of one item together for comparison.

    An empty tuple means there is no recorded content to compare. A
    figure's description says what a model saw in the image and cannot
    establish that the same picture was printed twice.
    """

    if item.field is not None:
        field = item.field
        prompt = _field_prompt(field)
        value = _repeat_text(field.value)
        options = tuple(_repeat_text(option) for option in field.options)
        if field.checked is None and not (prompt or value or options):
            return ()
        return field.field_type, prompt, field.checked, value, options
    if item.entries is not None:
        return tuple(
            (entry.level, _repeat_text(entry.marker), _repeat_text(entry.text))
            for entry in item.entries
        )
    if item.table is not None:
        rows = tuple(
            tuple(
                (cell.row_span, cell.col_span, _repeat_text(cell.text)) for cell in row
            )
            for row in item.table.rows
        )
        readings = tuple(
            tuple(
                (part.row, part.cell, part.occurrence, part.text, part.separator)
                for part in reading.pieces
            )
            for reading in item.table.readings
        )
        return item.table.header_rows, rows, readings
    if item.kind == ItemKind.FORMULA:
        return _repeat_text(item.text), _repeat_text(item.latex)
    text = _repeat_text(item.figure.text if item.figure is not None else item.text)
    return (text,) if text else ()


def _repeat_state_problem(item: Item, *, earlier: PageFile) -> str | None:
    """Compare a claimed repeat with recorded marks of the same type and prompt.

    Two unlabeled controls can still have comparable states. A missing state
    provides no evidence for either a checked or an unchecked control.
    """

    field = item.field
    if field is None or field.field_type not in MARKED_FIELD_TYPES:
        return None
    if field.checked is None:
        return "it has no recorded checked state to compare"

    prompt = _field_prompt(field)
    comparable = False
    for candidate in earlier.items:
        other = candidate.field
        if (
            other is None
            or other.field_type != field.field_type
            or other.checked is None
            or _field_prompt(other) != prompt
        ):
            continue
        if other.checked == field.checked:
            return None
        comparable = True

    if not comparable:
        return "the earlier page has no comparable checked state"
    return "its checked state is opposite to every comparable state on the earlier page"


def _repeat_text(text: str | None) -> str:
    """Allow line wrapping while preserving signs, case and superscripts."""

    return " ".join(unicodedata.normalize("NFC", text or "").split())


def _sent_pages(evidence: RequestEvidence, _request: RequestInputs) -> bool:
    """Require the two pages at the break."""

    return not evidence.streamed and evidence.sections == ["visible", "visible"]


class _Output(BaseModel):
    """Base for the models the model answers and the files pydelity writes."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class BreakCheckResult(_Output):
    """The result of one check on a verdict for the break."""

    attempts: int
    """How many verdicts were checked: 1 plus the retries used."""

    failures: list[CheckFailure]
    """The problems the check found in the verdict. A review issue made from a
    failure on the kept verdict names its item by ID in ``item_id``."""

    name: BreakCheckName
    """The check."""

    passed: bool
    """Whether the verdict passed: ``failures`` is empty."""


class BreakContext(_Output):
    """What a break's requests are made from besides its two pages."""

    continuation_notes: list[str]
    """The survey's notes on how content continues from one page to the next."""

    instructions: str | None
    """The user's page-break verification instructions, if any."""

    page_count: int
    """The PDF's number of pages."""

    start_markers: list[StartMarker]
    """The survey's start markers: text that marks where a new unit of content
    starts."""


class BreakHintResult(_Output):
    """How the break's kept verdict compares with one hint."""

    differences: list[CheckFailure]
    """Where the kept verdict differs from what the survey found; empty when it
    agrees. A review issue made from a difference names its item by ID in
    ``item_id``."""

    name: BreakHintName
    """The hint."""


class BreakPage(_Output):
    """One page of a break and the page file the verdict was made from."""

    page_file_sha256: str
    """``sha256:`` digest of the page file's bytes, as written."""

    page_index: int
    """The page (0-based)."""


class BreakSettings(_Output):
    """The page-break verification settings a verdict depends on."""

    check_retries: int
    """How many times a model could answer again after failing the checks."""

    effort: Effort
    """How hard the models thought before answering."""

    max_output_tokens: int
    """The most tokens one model answer could contain, thinking included."""


class BreakInputs(_Output):
    """The request settings, context and both page files used for publication."""

    context: BreakContext
    """What the break's requests are made from besides its two pages."""

    earlier: BreakPage
    """The page before the break and its page file."""

    later: BreakPage
    """The page after the break and its page file."""

    model: str
    """The model, as ``<provider>:<model-id>``."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    prompt_version: int
    """The version of page-break verification's prompts."""

    rendering: RenderingSettings
    """How the page images were made."""

    settings: BreakSettings
    """The page-break verification settings used."""


class CaptionLink(_Output):
    """A caption on one page of a break that names tables or figures on the other."""

    caption: str
    """The ID of the caption item, on either page."""

    items: list[str]
    """The IDs of the tables and figures on the other page that the caption names,
    in reading order."""


class ContinuationMarker(_Output):
    """Words or symbols on the continued unit that say it continues."""

    cell: int | None
    """When a table cell carries the marker, the cell's position in its row, from 0;
    null otherwise."""

    item: str
    """The ID of the item on the later page that carries the marker."""

    row: int | None
    """When a table cell carries the marker, the row's position among the table's
    rows, from 0; null otherwise."""

    text: str
    """The marker, as printed."""


class ContinuingCell(_Output):
    """A cell of the earlier page's table that goes on past the break.

    Such a cell reaches the bottom of the earlier page's table and covers rows on the
    later page, while the other cells of its rows end at the break, such as a label
    that spans the rows beside it.
    """

    earlier_cell: int
    """The cell's position in its row of the earlier page's table, from 0."""

    earlier_row: int
    """The position of the cell's row in the earlier page's table, from 0. The rows
    the cell spans reach that table's last row."""

    later_cell: int | None
    """The position, from 0, of the cell under it in the later page's table's first
    row after the repeated header rows, or null when that row has no cell under it."""

    text_join: TextJoin | None
    """How the later cell's text joins the earlier cell's text, with the values of
    ``cell_joins``: ``space``, ``no_space``, ``dehyphenate``, ``newline``, or
    ``repeat`` when the later cell only repeats the earlier cell's text, so that the
    text is kept once. Null when either cell has no text, or when there is no later
    cell."""


class ContinuingContainer(_Output):
    """A bordered or shaded box that continues across the break."""

    earlier: str
    """The box's container ID on the earlier page."""

    later: str
    """The box's container ID on the later page."""


class ContinuingPiece(_Output):
    """A piece of content that carries on from the earlier page to the later page."""

    cell_joins: list[TextJoin | None] | None
    """For ``merge_split_row``, one value per cell of the later page's merged row
    (its first row after the repeated header rows), in the row's cell order: how that
    cell's text joins the text of the cell above it on the earlier page (``space``,
    ``no_space`` or ``dehyphenate``), ``newline`` when the earlier cell's text ends
    with a finished line and the later cell's text starts a new line, such as a new
    bullet or sub-heading, ``repeat`` when the later cell only repeats the earlier
    cell's text, such as a row label printed again, so that the text is kept once, or
    null when either cell has no text. A cell that ``continuing_cells`` names as a
    later cell gets null, since its continuing cell says how it joins. Null for every
    other join."""

    continuing_cells: list[ContinuingCell] | None
    """For ``append_rows`` and ``merge_split_row``, each cell of the earlier page's
    table that goes on past the break and covers rows on the later page, such as a
    label that spans the rows beside it. Empty when no cell goes on. The first row
    after the break is still a new row, or the split row's continuation, as the join
    says. Null for every other join."""

    earlier_entry: str | None
    """The ID of the list entry the piece ends in on the earlier page. Only
    ``continue_entry`` sets it. Null when that piece ends in a text item, and null
    for every other join."""

    earlier_item: str
    """The ID of the item where the piece ends on the earlier page."""

    join: Join
    """How the piece joins across the break."""

    later_entry: str | None
    """The ID of the list entry the piece starts in on the later page. Only
    ``continue_entry`` sets it. Null when that piece starts in a text item, and null
    for every other join."""

    later_item: str
    """The ID of the item where the piece starts on the later page."""

    level_change: int | None
    """For ``new_entry``, how many levels deeper the later page's first entry sits
    than the entry the piece ends in on the earlier page, counting a text item the
    piece ends in as level 0. It is 1 for a sub-list under that entry, 0 for the next
    entry of the same list, and -1 or less for an entry that goes back out to a list
    further out. Null for every other join."""

    markers: list[ContinuationMarker]
    """Words or symbols on the continued unit on the later page that say it
    continues; empty when there are none."""

    repeated_header_rows: int | None
    """For ``append_rows`` and ``merge_split_row``, how many rows at the top of the
    later page's table repeat the earlier table's header, 0 when none do; null for
    every other join."""

    repeated_items: list[str]
    """The IDs of items on the later page, before the continued unit, that repeat
    what the earlier page printed for it, such as a repeated title; empty when there
    are none."""

    text_join: TextJoin | None
    """For ``continue_text`` and ``continue_entry``, how the two pieces of text join:
    ``space``, ``no_space`` or ``dehyphenate``, or ``newline`` between code items.
    Null for every other join."""


class MismatchedBox(_Output):
    """A box that is a table on one page of a break and a container on the other."""

    earlier: str
    """On the earlier page, the table's item ID or the box's container ID."""

    later: str
    """On the later page, the table's item ID or the box's container ID."""


class BreakVerdict(_Output):
    """A verdict on one break: whether content continues across it, and how."""

    caption_links: list[CaptionLink]
    """Each caption on one page that names a table or figure on the other page.
    A link joins no text and does not count toward ``continues``. Empty when there
    is none."""

    containers: list[ContinuingContainer]
    """Each bordered or shaded box that continues across the break, also when the
    content inside it starts a new unit on the later page; empty when none does."""

    continues: bool
    """Whether any content carries on from the earlier page to the later page."""

    mismatched_boxes: list[MismatchedBox]
    """Each box or table that carries on across the break as a table item on one page
    and a container on the other, named by the table's item ID on its page and the
    container's ID on the other. No piece joins such a box's content. Empty when there
    is none."""

    pieces: list[ContinuingPiece]
    """Each piece of content that carries on across the break; empty when nothing
    continues."""

    reason: str
    """Why, in a sentence or two, quoting the text that decides it."""


class BreakVerification(_Output):
    """The verifier's second judgment of the break, compared with the kept verdict."""

    attempts: int
    """How many verdicts the verifier gave: 1 plus the retries used."""

    checks: list[BreakCheckResult]
    """The result of each check on the verifier's verdict, in the order the checks
    run. Its failures are not review issues."""

    differences: list[CheckFailure]
    """Each way the verifier's verdict differs from the kept verdict, each a
    ``verdicts_differ`` review issue; empty when the two verdicts match."""

    verdict: BreakVerdict
    """The verifier's verdict, as accepted."""


class BreakFile(_Output):
    """The contents of ``page_breaks/<NNNN>-<NNNN>.json``: one break's verdict."""

    checks: list[BreakCheckResult]
    """The result of each check on the kept verdict, in the order the checks run."""

    earlier_page_index: int
    """The page before the break (0-based)."""

    fingerprint: str
    """Fingerprint of the first prepared request or the local no-content inputs."""

    hints: list[BreakHintResult]
    """Each hint's differences on the kept verdict, in the order the hints run,
    whether or not the review list shows them."""

    inputs: BreakInputs
    """What the verdict depends on."""

    issues: list[ReviewIssue]
    """The break's review issues, in this order: checks still failing on the kept
    verdict, hint differences, each box in two forms that either verdict records,
    and each way the verifier's verdict differs from the kept verdict. Hint
    differences are listed unless the verifier's verdict matches the kept verdict, so
    on a break no verifier judged every one is listed. The ``hints`` list keeps them
    either way. Boxes in two forms are always listed."""

    judged_at: datetime
    """When the verdict file was written (UTC)."""

    judgment: Judgment
    """How the verdict was made: ``model`` when a model judged the break, or
    ``no_content`` when a page of the break has no content items, so nothing can
    continue and no request was made."""

    later_page_index: int
    """The page after the break (0-based): ``earlier_page_index`` plus 1."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verdict: BreakVerdict
    """The kept verdict, always the judge's."""

    verification: BreakVerification | None
    """The verifier's second judgment of the break; ``None`` when no verifier judged
    it."""

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List both judgments. The second one doesn't see the first."""

        first, last = self.earlier_page_index, self.later_page_index
        if (
            last != first + 1
            or origin.name != f"page_breaks/{first:04d}-{last:04d}.json"
        ):
            raise ValueError("Break target changed.")
        second = self.verification
        if self.judgment == "no_content":
            if second is not None:
                raise ValueError("Unexpected second judgment.")
            return []
        # A page rewrite changes the published links. Each judgment still
        # has its own prepared prompt, ordered views and retry decision.
        judged = RecordedOutcome(
            accepts=_sent_pages,
            answer=self.verdict,
            attempts=self.checks[0].attempts,
            context=self.inputs.prompt_version,
            first=first,
            inputs=origin.request(
                agent="judge", inputs=self.inputs, page_index=first, step="page_breaks"
            ),
            last=last,
            name=origin.name,
        )
        if second is None:
            return [judged]
        return [
            judged,
            replace(
                judged,
                answer=second.verdict,
                attempts=second.attempts,
                inputs=replace(judged.inputs, agent="verifier"),
            ),
        ]


recorded_outcomes.register(BreakFile, BreakFile._outcomes)


def repeat_content_problem(item: Item, *, earlier: PageFile) -> tuple[str, str] | None:
    """Give the checked part and reason for an unsupported whole-item repeat.

    Require a single earlier counterpart. A matching label in one field
    and a matching value in another cannot establish a repeated answer.

    Parameters
    ----------
    item
        The item on the later page.
    earlier
        The earlier page.

    Returns
    -------
    tuple[str, str] | None
        The part that does not match, with the reason, or ``None`` if the repeat is
        supported.
    """

    # Ordinary text has its own matching rule. A standalone symbol needs
    # a literal comparison because that rule discards symbols.
    if item.kind in {ItemKind.TEXT, ItemKind.CODE} and any(
        char.isalnum() for char in item.text or ""
    ):
        return None
    problem = _repeat_state_problem(earlier=earlier, item=item)
    if problem is not None:
        return "checked", problem
    content = _repeat_content(item)
    if not content:
        return "content", f"this {item.kind} has no printed content to compare"
    if any(
        candidate.kind == item.kind and _repeat_content(candidate) == content
        for candidate in earlier.items
    ):
        return None
    return "content", f"no {item.kind} on the earlier page matches its content"


def repeats_after_start(
    *, later: PageFile, verdict: "BreakVerdict"
) -> set[tuple[str, str]]:
    """Pair each continuation start with repeats that follow it in reading order.

    A page can have several continuations. A repeat belongs to the piece
    that names it. Missing IDs and items that are themselves starts have
    separate checks.

    Parameters
    ----------
    later
        The later page.
    verdict
        The verdict on the break.

    Returns
    -------
    set[tuple[str, str]]
        Each pair of a starting item's ID and a repeated item's ID.
    """

    positions = {item.id: index for index, item in enumerate(later.items)}
    return {
        (piece.later_item, item)
        for piece in verdict.pieces
        if piece.later_item in positions
        for item in piece.repeated_items
        if item in positions and positions[item] > positions[piece.later_item]
    }
