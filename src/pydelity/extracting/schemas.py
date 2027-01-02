"""Page extraction's data: the model's answer, the verifier's verdict, the page file.

`PageAnswer` is what the extraction model answers for one page, and `VerifierVerdict`
what the verifier answers about it. Like the survey's answer, they use only
strings, integers, booleans, enums, lists and objects, with no patterns or bounds, so
they fit every provider's structured output. Every item has the same fields, with the
fields its kind does not use set to null; `pydelity.extracting.validators` checks
which fields go with which kind, and everything else an answer could get partly
wrong.

The model gives boxes as ``[x0, y0, x1, y1]`` on a grid of 1000 units across and down
the upright page image, from its top-left corner, and names items with refs of its
own. The page file (``pages/<NNNN>.json``, `PageFile`) holds the items with IDs
pydelity assigns and boxes in PDF points on the displayed page, origin top left, as
the survey's regions and form fields are.

The answer gives the styles printed in a text (`pydelity.styles`) as pieces that join
to the text, and the color printed behind a table cell or a container as its fill. The
page file stores styles as runs with offsets into the text, and keeps each fill, with
white stored as no fill. With the ``styles`` setting off, the models answer with the
text-only classes, such as `TextOnlyPageAnswer`, whose JSON schema has no style or
fill field, and the page file holds no runs and no fills.

Output models accept fields they do not know, so a file written by a newer pydelity
with the same major ``schema_version`` still loads.
"""

# Standard Library
from collections import Counter
from dataclasses import replace
from datetime import datetime
from typing import Annotated, ClassVar, Literal, Self, get_args

# Third Party Library
from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    model_validator,
)
from pydantic.json_schema import SkipJsonSchema

# Package Library
from pydelity.providers.profiles import Effort
from pydelity.review import (
    CheckFailure,
    ExtractionCheckName,
    ExtractionHintName,
    ReviewIssue,
)
from pydelity.styles import Hidden, StylePiece, StyleRun, described
from pydelity.surveying.schemas import (
    Angle,
    Direction,
    FormField,
    ItemKind,
    ItemRole,
    Label,
    TextQuality,
)
from pydelity.utils.check_retries import kept_attempts, require_complete_checks
from pydelity.utils.fingerprints import (
    FileOrigin,
    RecordedOutcome,
    RequestEvidence,
    RequestInputs,
    fingerprint,
    recorded_outcomes,
)

MARKED_FIELD_TYPES = frozenset({"checkbox", "radio"})

# The order in which a page's columns of vertical text are read.
type ColumnOrder = Literal["left_to_right", "right_to_left"]

type ContainerStatus = Literal["root", "linked", "broken"]

# The type of a field item: a text box or line, a checkbox, a radio button, a choice
# among options, or a signature.
type FieldItemType = Literal["text", "checkbox", "radio", "choice", "signature"]

# What kind of problem the verifier found.
type ProblemCategory = Literal[
    "missing",
    "extra",
    "merged",
    "split",
    "kind_or_role",
    "label",
    "reading_order",
    "box",
    "text",
    "table",
    "field",
    "container",
    "caption",
    "other",
]

# What the survey decided a repeated line is on a page: page furniture, content, or
# neither, when its answer did not say.
type RepeatedLineUse = Literal["artifact", "content", "unclassified"]

# Whether the items' text was compared with the page's text layer, and if not, why:
# the page has no text layer, its text layer is garbled, or the text layer and the
# items' text share too little to be relied on.
type TextComparison = Literal[
    "compared", "no_text_layer", "garbled_text_layer", "text_layer_mismatch"
]

# The extractor and a reviewer's correction need the original JSON types
# of listed row and cell positions. Keep Booleans distinct for the content
# check so they can never identify an integer position.
EXTRACTION_DECODER_VERSION = 1


class _Output(BaseModel):
    """Base for the models the model answers and the files pydelity writes."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class _MistypedFigureCell(_Output):
    """Retain Boolean coordinates for the content check on a proposed link.

    The agent schema asks for integers. Keeping a bad proposal through the last
    retry lets the verifier's correction fail without losing the original page.
    """

    cell: StrictInt | StrictBool
    row: StrictInt | StrictBool
    table: str


class AnswerContainer(_Output):
    """A bordered or shaded box on the page that holds items."""

    box: list[StrictInt]
    """The box's ``[x0, y0, x1, y1]`` on the 0-1000 grid of the page image."""

    container: str | None
    """The ref of the container this box sits inside, or null."""

    fill: str | None
    """The color printed behind the box as ``#rrggbb``; null when it is white or the
    page's background, even for a white box inside a colored one."""

    label: str
    """A label from the profile for the box."""

    ref: str
    """A short name of your own for the box, unique on the page, such as ``c1``."""


class AnswerEntry(_Output):
    """One item of a list."""

    level: int
    """How deeply the entry is nested: 0 for the top level."""

    marker: str | None
    """The entry's bullet or number as printed, such as ``3.`` or ``b)``; null when
    there is none."""

    styles: list[StylePiece] | None
    """The styles printed in the entry's text, as pieces that join to it; null when
    no stretch of it is styled."""

    text: str
    """The entry's text as printed."""


class AnswerField(_Output):
    """A form field: a place on a form for a value, a mark or a signature."""

    checked: StrictBool | None
    """Whether a checkbox or radio button is marked; null for other fields."""

    field_type: FieldItemType
    """The field's type."""

    fillable_name: str | None
    """The name of the PDF's fillable form field this is, as listed with the page;
    null on a form that is only printed or scanned."""

    option_styles: list[list[StylePiece] | None]
    """The styles printed in each option, one entry per option in the order of
    options: null for an option with no styled stretch, else its pieces."""

    options: list[str]
    """The choices of a choice field, as printed; empty for other fields."""

    prompt: str | None
    """The field's printed label or question, such as ``Name``; null when it has
    none."""

    prompt_styles: list[StylePiece] | None
    """The styles printed in the prompt, as pieces that join to it; null when the
    prompt is null or no stretch of it is styled."""

    value: str | None
    """The value filled in or written on the field, as it appears; null when it is
    empty."""

    value_styles: list[StylePiece] | None
    """The styles printed in the value, as pieces that join to it; null when the
    value is null or no stretch of it is styled."""


class AnswerFigureCell(_Output):
    """The table cell a figure is shown inside."""

    cell: StrictInt
    """The cell's position in its row, from 0, counting the cells the row lists."""

    row: StrictInt
    """The row's position in the table, from 0."""

    table: str
    """The ref of the table item."""


class AnswerFigure(_Output):
    """A picture, chart, diagram, photo or other image on the page."""

    cell: AnswerFigureCell | SkipJsonSchema[_MistypedFigureCell] | None
    """The table cell the figure is shown inside, or null when no table cell shows
    it."""

    description: str
    """What the figure shows, in the language of the page's text."""

    description_language: str
    """The BCP-47 tag of the language the description is written in, such as ``en``
    or ``ar``. It can differ from the item's language, which is the language of the
    text printed inside the figure."""

    styles: list[StylePiece] | None
    """The styles printed in the figure's text, as pieces that join to it; null when
    the text is null or no stretch of it is styled."""

    text: str | None
    """Any text inside the figure, as printed; null when there is none."""


class AnswerTableCell(_Output):
    """One cell of a table. A cell covered by another cell's span is left out."""

    col_span: int
    """How many columns the cell spans: 1 for one column."""

    fill: str | None
    """The color printed behind the cell as ``#rrggbb``; null when it is white or the
    page's background, even for a white cell inside a colored box."""

    row_span: int
    """How many rows the cell spans: 1 for one row."""

    styles: list[StylePiece] | None
    """The styles printed in the cell's text, as pieces that join to it; null when
    the text is null or no stretch of it is styled."""

    text: str | None
    """The cell's text as printed; null when the cell is empty."""


class AnswerReadingPiece(_Output):
    """A literal fragment in a listed cell, in reading order."""

    cell: StrictInt
    occurrence: StrictInt
    row: StrictInt
    separator: str
    text: str


class AnswerReading(_Output):
    """One continuous handwritten answer crossing a printed boundary."""

    pieces: list[AnswerReadingPiece]


class AnswerTable(_Output):
    """A table: rows of cells, with spans as in HTML."""

    header_rows: int
    """How many rows at the top are header rows."""

    readings: list[AnswerReading]
    """Crossing answers, empty for ordinary tables."""

    rows: list[list[AnswerTableCell]]
    """The rows from top to bottom, each with its cells in reading order."""


class AnswerItem(_Output):
    """One item on the page, such as a paragraph, a heading, a list or a table."""

    box: list[StrictInt]
    """The item's ``[x0, y0, x1, y1]`` on the 0-1000 grid of the page image."""

    caption_of: list[str] | None
    """For a caption, the refs of the items on this page it captions, in reading
    order, such as each part of a table printed in parts; null for every other item,
    and for a caption that names only a table or figure on the page before or
    after."""

    caption_of_page: Literal["before", "after"] | None
    """For a caption that names a table or figure on the page before or after this
    one, the page that item is on: ``before`` or ``after``; null for every other
    caption and every other item."""

    container: str | None
    """The ref of the container the item sits inside, or null."""

    entries: list[AnswerEntry] | None
    """A list's entries in reading order; null for other kinds."""

    field: AnswerField | None
    """A field's content; null for other kinds."""

    figure: AnswerFigure | None
    """A figure's content; null for other kinds."""

    kind: ItemKind
    """What kind of content the item holds."""

    label: str
    """A label from the profile whose role and kinds match the item."""

    language: str | None
    """The BCP-47 tag of the language of the item's text, such as ``en`` or ``ar``;
    null when the item has no text."""

    latex: str | None
    """A formula in LaTeX; null for other kinds."""

    ref: str
    """A short name of your own for the item, unique on the page, such as ``t1``."""

    role: ItemRole
    """The role the item plays on the page."""

    styles: list[StylePiece] | None
    """The styles printed in text, as pieces that join to it; null when text is null
    or no stretch of it is styled."""

    table: AnswerTable | None
    """A table's content; null for other kinds."""

    text: str | None
    """The text of a text, code or formula item, as printed; null for other kinds."""


class Container(_Output):
    """A bordered or shaded box on the page that holds items."""

    bbox_valid: bool
    """Whether the box identifies a real extent on the displayed page."""

    bbox: list[float]
    """The box's ``[x0, y0, x1, y1]`` in points on the displayed page."""

    container: str | None
    """The ID of the container this box sits inside, or ``None``."""

    container_status: ContainerStatus
    """Whether the parent is absent, identified or unresolved on this page."""

    fill: str | None
    """The color printed behind the box as ``#rrggbb``, or ``None`` when it is white
    or the page's background."""

    id: str
    """The container's ID, such as ``p0003-c01``: the page index and its position
    among the page's containers."""

    label: str
    """The container's label from the profile."""


class Entry(_Output):
    """One item of a list."""

    id: str
    """The entry's ID: its list's ID and its position in the list from 1, such as
    ``p0003-007.2``."""

    level: int
    """How deeply the entry is nested: 0 for the top level."""

    marker: str | None
    """The entry's bullet or number as printed, or ``None``."""

    styles: list[StyleRun]
    """The runs of the entry's text; empty when it has no style."""

    text: str
    """The entry's text as printed."""


class ExtractionCheckResult(_Output):
    """The result of one check on a page answer."""

    attempts: StrictInt
    """How many answers were checked: 1 plus the retries used."""

    failures: list[CheckFailure]
    """The problems the check found in the answer. A review issue made from a
    failure names its item by ID in ``item_id``."""

    name: ExtractionCheckName
    """The check."""

    passed: StrictBool
    """Whether the check found no failures."""


class ExtractionHintResult(_Output):
    """How the page's kept answer compares with one hint."""

    differences: list[CheckFailure]
    """Where the kept answer differs from what code measured or the survey found;
    empty when it agrees. A review issue made from a difference names its item by ID
    in ``item_id``."""

    name: ExtractionHintName
    """The hint."""


class ExtractionSettings(_Output):
    """The page extraction settings a page's result depends on."""

    check_retries: int
    """How many times a model could answer again after failing the checks."""

    effort: Effort
    """How hard the models thought before answering."""

    max_output_tokens: int
    """The most tokens one model answer could contain, thinking included."""


class FieldContent(_Output):
    """A form field: a place on a form for a value, a mark or a signature."""

    checked: StrictBool | None
    """Whether a checkbox or radio button is marked; ``None`` for other fields."""

    field_type: FieldItemType
    """The field's type."""

    fillable_name: str | None
    """The name of the PDF's fillable form field this is; ``None`` on a form that is
    only printed or scanned."""

    option_styles: list[list[StyleRun]]
    """The runs of each option, one list per option in the order of ``options``."""

    options: list[str]
    """The choices of a choice field, as printed; empty for other fields."""

    prompt: str | None
    """The field's printed label or question, such as ``Name``, or ``None``."""

    prompt_styles: list[StyleRun]
    """The runs of the prompt; empty when it is ``None`` or has no style."""

    value: str | None
    """The value filled in or written on the field, as it appears; ``None`` when it
    is empty."""

    value_styles: list[StyleRun]
    """The runs of the value; empty when it is ``None`` or has no style."""


class FigureCell(_Output):
    """The table cell a figure is shown inside."""

    cell: StrictInt
    """The cell's position in its row, from 0, counting the cells the row lists."""

    row: StrictInt
    """The row's position in the table, from 0."""

    table: str
    """The table item's ID, such as ``p0003-007``."""


class Figure(_Output):
    """A picture, chart, diagram, photo or other image."""

    cell: FigureCell | None
    """The table cell the figure is shown inside, or ``None`` when the answer
    gives no cell or the link failed the content check."""

    crop: str | None
    """The figure's image, cut from the page: its path relative to the output folder,
    such as ``figures/p0003-004.png``."""

    description: str
    """What the figure shows."""

    description_language: str
    """The BCP-47 tag of the description's language, in standard form when it is a
    valid tag and as the model gave it otherwise. It can differ from the item's
    ``language``, which is the language of the text printed inside the figure."""

    styles: list[StyleRun]
    """The runs of the figure's text; empty when it is ``None`` or has no style."""

    text: str | None
    """Any text inside the figure, as printed, or ``None``."""


class TableCell(_Output):
    """One cell of a table. A cell covered by another cell's span is left out."""

    col_span: int
    """How many columns the cell spans: 1 for one column."""

    fill: str | None
    """The color printed behind the cell as ``#rrggbb``, or ``None`` when it is white
    or the page's background."""

    row_span: int
    """How many rows the cell spans: 1 for one row."""

    styles: list[StyleRun]
    """The runs of the cell's text; empty when it is ``None`` or has no style."""

    text: str | None
    """The cell's text as printed; ``None`` when the cell is empty."""


class ReadingPiece(AnswerReadingPiece):
    """A fragment with half-open offsets in the cell and styles in the fragment."""

    end: int
    start: int
    styles: list[StyleRun]


class Reading(_Output):
    """A checked sequence of fragments of the physical cells."""

    pieces: list[ReadingPiece]


class Table(_Output):
    """A table: rows of cells, with spans as in HTML."""

    header_rows: int
    """How many rows at the top are header rows."""

    readings: list[Reading]

    rows: list[list[TableCell]]
    """The rows from top to bottom, each with its cells in reading order."""


class Item(_Output):
    """One item on the page, in the page file."""

    bbox_valid: bool
    """Whether the box identifies a real extent on the displayed page."""

    bbox: list[float]
    """The item's ``[x0, y0, x1, y1]`` in points on the displayed page."""

    caption_of: list[str] | None
    """For a caption, the IDs of the items it captions on the page, in reading order;
    ``None`` for other items, and for a caption whose answer named none of the
    page's items."""

    caption_of_page: Literal["before", "after"] | None
    """For a caption that names a table or figure on the page before or after, the
    page that item is on: ``"before"`` or ``"after"``; ``None`` for other captions
    and other items."""

    container: str | None
    """The ID of the container the item sits inside, or ``None``."""

    container_status: ContainerStatus
    """Whether the enclosing box is absent, identified or unresolved."""

    entries: list[Entry] | None
    """A list's entries in reading order; ``None`` for other kinds."""

    field: FieldContent | None
    """A field's content; ``None`` for other kinds."""

    figure: Figure | None
    """A figure's content; ``None`` for other kinds."""

    id: str
    """The item's ID, such as ``p0003-007``: the page index and its position in
    reading order from 1. The same extraction always gives the same IDs."""

    kind: ItemKind
    """What kind of content the item holds."""

    label: str
    """The item's label from the profile."""

    language: str | None
    """The BCP-47 tag of the item's text, in standard form; ``None`` when the item has
    no text."""

    latex: str | None
    """A formula in LaTeX; ``None`` for other kinds."""

    role: ItemRole
    """The role the item plays on the page."""

    styles: list[StyleRun]
    """The runs of ``text``; empty when it is ``None`` or has no style."""

    table: Table | None
    """A table's content; ``None`` for other kinds."""

    text: str | None
    """The text of a text, code or formula item, as printed; ``None`` for other
    kinds."""

    @model_validator(mode="after")
    def _check_crop(self) -> Self:
        """Require a figure crop precisely when its geometry is usable."""
        if self.figure is not None and self.bbox_valid != (
            self.figure.crop is not None
        ):
            raise ValueError("The figure crop must match the box validity.")
        return self


class PageAnswer(_Output):
    """The model's reading of one page: its items in reading order."""

    column_order: ColumnOrder | None
    """On a page written top to bottom, the order its columns are read in; null on
    other pages."""

    containers: list[AnswerContainer]
    """The bordered or shaded boxes on the page; empty when there are none."""

    items: list[AnswerItem]
    """Every item on the page, in reading order."""


class PageRepeatedLine(_Output):
    """A repeated line that appears on the page, with what the survey decided it is."""

    id: str
    """The line's ID in ``pdf_facts.json``, such as ``R1``."""

    normalized: str
    """The form the line is compared in: Unicode NFKC, case-folded, whitespace
    collapsed, each run of digits written as ``#``."""

    text: str
    """The line as printed where it first appears in the PDF."""

    use: RepeatedLineUse
    """Whether the survey decided the line is page furniture (``artifact``), content
    (``content``), or neither (``unclassified``)."""


class PageContext(_Output):
    """What one page's requests are made from and its answers are checked against."""

    form_fields: list[FormField]
    """The PDF's fillable form fields on the page, with boxes in points on the
    displayed page; empty when there are none or the form could not be read. A field
    whose box has no width or height, such as a hidden signature field, is left
    out."""

    height_pt: float
    """The displayed page's height in points."""

    instructions: str | None
    """The user's page extraction instructions, if any."""

    labels: list[Label]
    """The profile's labels."""

    languages: list[str]
    """The profile's languages, as BCP-47 tags in standard form."""

    neighbor_pages: int
    """The most pages before and the most pages after the page that its requests show,
    from ``advanced.extraction.neighbor_pages``."""

    page_count: int
    """The PDF's number of pages."""

    page_index: int
    """The page (0-based)."""

    repeated_lines: list[PageRepeatedLine]
    """The repeated lines that appear on the page."""

    rotation: Angle
    """The clockwise rotation, from the profile, that makes the page upright."""

    rotation_attribute: int
    """The page's rotation attribute in the PDF, in degrees."""

    spelling_guide: bool
    """Whether the page's requests send its stored text as a spelling guide when its
    text layer is readable (``text_quality`` is ``good``), from
    ``advanced.extraction.spelling_guide``."""

    styles: bool
    """Whether the page's requests ask for the styles printed in its text and the
    fills of its table cells and boxes, and code compares them with the text layer,
    from the ``styles`` setting."""

    text_quality: TextQuality
    """Whether the page's text layer is readable, as measured."""

    width_pt: float
    """The displayed page's width in points."""

    writing_direction: Direction
    """The page's writing direction, from the profile."""


class PageImageSize(_Output):
    """The size of the page image the models were sent."""

    height_px: int
    """Its height in pixels."""

    width_px: int
    """Its width in pixels."""


class RenderingSettings(_Output):
    """How page images and figure crops are made."""

    crop_dpi: int
    """The resolution of figure crops, in dots per inch."""

    crop_margin_pt: float
    """How far each figure crop reaches beyond the figure's box on every side, in
    points on the displayed page, so a box a little short of its figure still crops
    all of it. The crop stops at the page's edges, and the item's box is not
    changed."""

    jpeg_quality: int
    """The JPEG quality of page images, from 0 to 100."""

    max_dpi: int
    """The highest resolution of a page image, in dots per inch."""


class Neighbor(_Output):
    """A page near the page to extract, which its requests show for context only.

    Attributes
    ----------
    page_index
        The neighboring page (0-based), one or two pages before or after the page to
        extract.
    rotation
        The clockwise rotation that makes the neighboring page's content upright.
    """

    page_index: int
    rotation: Angle


class Supplement(_Output):
    """Identify the supplementary page evidence without storing its pixels."""

    status: Literal["off", "absent", "present", "failed"]
    sha256: str | None
    width_px: int | None
    height_px: int | None


class PageInputs(_Output):
    """Keep the inputs used to produce the page and its original figures."""

    context: PageContext
    """The page's context."""

    hints_sha256: str
    neighbors: list[Neighbor]
    recover_obscured: bool
    supplement: Supplement

    model: str
    """The model, as ``<provider>:<model-id>``."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    prompt_version: int
    """The version of the extraction and verifier prompts."""

    rendering: RenderingSettings
    """How the page and figures were first rendered. The page fingerprint
    excludes crop settings. Rebuilt figures have their own current records."""

    settings: ExtractionSettings
    """The page extraction settings used."""


class PageOriginal(_Output):
    """The extractor's accepted answer before review and page ID assignment."""

    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, strict=True)

    answer: "PageAnswer | TextOnlyPageAnswer" = Field(repr=False)
    """The unmodified proposal with the extractor's refs and grid coordinates."""

    attempts: StrictInt = Field(ge=1)
    """The number of extractor answers, including format retries."""

    checks: list[ExtractionCheckResult] = Field(repr=False)
    """All checks on that proposal with their original retry decisions."""


class VerifierProblem(_Output):
    """A problem the verifier found in the extraction."""

    category: ProblemCategory
    """What kind of problem it is."""

    description: str
    """What is wrong and where, so that a person can find it."""

    item_ref: str | None
    """The ref of the item or container the problem is about; null when it is about
    no single one, such as a missing item."""


class VerifierVerdict(_Output):
    """The verifier's verdict on one page's extraction."""

    corrected: PageAnswer | None
    """The whole page extracted again with the problems fixed; null when the
    extraction passed or cannot be corrected."""

    passed: bool
    """Whether the extraction is faithful to the page, with nothing to fix."""

    problems: list[VerifierProblem]
    """The problems found; empty when the extraction passed."""

    @model_validator(mode="after")
    def _agree(self) -> Self:
        """Check that ``passed`` agrees with the problems and the correction.

        Returns
        -------
        Self
            The verdict.

        Raises
        ------
        ValueError
            If a passed verdict lists problems or a correction, or a failed verdict
            lists no problem.
        """

        if self.passed and (self.problems or self.corrected is not None):
            raise ValueError(
                "a verdict that passed has no problems and no corrected extraction"
            )
        if not self.passed and not self.problems:
            raise ValueError("a verdict that did not pass names at least one problem")
        return self


class PageVerification(_Output):
    """The verifier's review of the page's extraction."""

    attempts: StrictInt
    """How many verdicts the verifier gave: 1 plus the retries its correction used."""

    correction_applied: StrictBool
    """Whether the verifier's corrected extraction replaced the extraction model's.
    A correction replaces it when it passes every check, whatever its hint
    differences."""

    correction_failures: list[ExtractionCheckResult]
    """The checks a correction that was not applied still failed; empty when it was
    applied or there was none."""

    verdict: VerifierVerdict
    """The verdict as the verifier gave it."""


class PageFile(_Output):
    """The contents of ``pages/<NNNN>.json``: one page's items, checks and hints."""

    model_config = ConfigDict(hide_input_in_errors=True)

    checks: list[ExtractionCheckResult]
    """The result of each check on the kept answer, in the order the checks run."""

    column_order: ColumnOrder | None
    """On a page written top to bottom, the order its columns are read in; ``None``
    on other pages."""

    containers: list[Container]
    """The bordered or shaded boxes on the page."""

    extracted_at: datetime
    """When the page file was written (UTC)."""

    fingerprint: str
    """``sha256:`` fingerprint of ``inputs``; a matching file is reused."""

    height_pt: float
    """The displayed page's height in points."""

    hints: list[ExtractionHintResult]
    """Each hint's differences on the kept answer, in the order the hints run,
    whether or not the review list shows them."""

    image: PageImageSize
    """The size of the page image the models were sent."""

    inputs: PageInputs
    """What the page's extraction depends on."""

    issues: list[ReviewIssue]
    """The page's review issues: checks still failing on the kept answer, hint
    differences, content no label fits, and verifier problems that were not
    corrected. Hint differences are listed unless the verifier passed the page or
    its correction was kept, so on a page no verifier reviewed every one is listed.
    The ``hints`` list keeps them either way."""

    items: list[Item]
    """The page's items, in reading order."""

    original: PageOriginal = Field(repr=False)
    """The extractor's answer, even when a correction supplied the page's items."""

    page_index: int
    """The page (0-based)."""

    page_number: int
    """The page's number from 1, as a PDF viewer shows it."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    rotation: Angle
    """The clockwise rotation applied to make the page upright for the models."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    text_comparison: TextComparison
    """Whether the items' text was compared with the page's text layer, and if not,
    why."""

    verification: PageVerification | None
    """The verifier's review; ``None`` when no verifier reviewed the page."""

    width_pt: float
    """The displayed page's width in points."""

    writing_direction: Direction
    """The page's writing direction."""

    @model_validator(mode="after")
    def _check_original(self) -> Self:
        """Check the page identity and separate producer and review counts."""

        context = self.inputs.context
        if not (
            self.page_index == context.page_index
            and 0 <= self.page_index < context.page_count
            and self.page_number == self.page_index + 1
        ):
            raise ValueError("The extraction and its context must name the same page.")
        original = self.original
        answer = original.answer
        if (answer.items or answer.containers) and (
            isinstance(answer, TextOnlyPageAnswer) == context.styles
        ):
            raise ValueError("The original must use the requested page format.")
        retries = self.inputs.settings.check_retries
        names = get_args(ExtractionCheckName.__value__)
        require_complete_checks(
            attempts=original.attempts,
            checks=original.checks,
            names=names,
            retries=retries,
        )
        if any(
            failure.page_index != self.page_index
            for check in original.checks
            for failure in check.failures
        ):
            raise ValueError("An original check belongs to a different page.")
        attempts = kept_attempts(
            attempts=original.attempts, retries=retries, verification=self.verification
        )
        require_complete_checks(attempts=attempts, checks=self.checks, names=names)
        return self

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List the extractor's answer and then its review."""

        index = self.page_index
        if origin.name != f"pages/{index:04d}.json":
            raise ValueError("Page target changed.")
        inputs = self.inputs
        # Hint comparisons and crop settings belong to the page file. Each
        # model sees only the sections and views in its own request.
        original = RecordedOutcome(
            accepts=self._sent_views,
            answer=self.original.answer,
            attempts=self.original.attempts,
            context=[inputs.prompt_version, inputs.context.rotation, inputs.neighbors],
            decoder_sha256=figure_decoder(self.original.answer),
            first=index,
            inputs=origin.request(
                agent="extractor", inputs=inputs, page_index=index, step="extraction"
            ),
            last=index,
            name=origin.name,
        )
        return [
            original,
            *(
                replace(review, decoder_sha256=figure_decoder(review.answer))
                for review in original.reviews(self.verification)
            ),
        ]

    def _sent_views(self, evidence: RequestEvidence, request: RequestInputs) -> bool:
        """Check the page views and sections that this agent can receive."""

        sections = evidence.sections
        if sections is None:
            return False
        kinds = Counter(sections)
        allowed = {"guide", "supplement", "visible"}
        if request.agent == "verifier":
            if kinds["differences"] != 1 or kinds["legend"] != 1:
                return False
            allowed |= {"differences", "legend", "sheet"}
        return (
            kinds["visible"] == len(self.inputs.neighbors) + 1
            and kinds["supplement"] <= int(bool(request.recover_obscured))
            and kinds["guide"] <= 1
            and kinds.keys() <= allowed
        )


recorded_outcomes.register(PageFile, PageFile._outcomes)


# The text-only answer classes, which the models answer with while the ``styles``
# setting is off. Each leaves out the styled class's style and fill fields and holds
# the text-only form of each answer class inside it. Their docstrings are the styled
# classes' docstrings, which their JSON schemas show the model.


class TextOnlyAnswerContainer(AnswerContainer):
    """A bordered or shaded box on the page that holds items."""

    fill: Hidden = None  # ty: ignore[incompatible-mutable-override]


class TextOnlyAnswerEntry(AnswerEntry):
    """One item of a list."""

    styles: Hidden = None  # ty: ignore[incompatible-mutable-override]


class TextOnlyAnswerField(AnswerField):
    """A form field: a place on a form for a value, a mark or a signature."""

    # Not null, unlike the other hidden fields, so that the field keeps one entry per
    # option, as the styled class does.
    option_styles: SkipJsonSchema[
        Annotated[
            list[list[StylePiece] | None],
            BeforeValidator(lambda _value: []),
            Field(exclude=True),
        ]
    ] = Field(default_factory=list)

    prompt_styles: Hidden = None  # ty: ignore[incompatible-mutable-override]

    value_styles: Hidden = None  # ty: ignore[incompatible-mutable-override]

    @model_validator(mode="after")
    def _unstyled_options(self) -> Self:
        """Give every option no styles.

        Returns
        -------
        Self
            The field, with a null ``option_styles`` entry for each option.
        """

        self.option_styles = [None] * len(self.options)
        return self


class TextOnlyAnswerFigure(AnswerFigure):
    """A picture, chart, diagram, photo or other image on the page."""

    styles: Hidden = None  # ty: ignore[incompatible-mutable-override]


class TextOnlyAnswerTableCell(AnswerTableCell):
    """One cell of a table. A cell covered by another cell's span is left out."""

    fill: Hidden = None  # ty: ignore[incompatible-mutable-override]

    styles: Hidden = None  # ty: ignore[incompatible-mutable-override]


class TextOnlyAnswerTable(AnswerTable):
    """A table: rows of cells, with spans as in HTML."""

    rows: list[list[TextOnlyAnswerTableCell]] = described(  # ty: ignore[incompatible-attribute-override]
        AnswerTable, "rows"
    )


class TextOnlyAnswerItem(AnswerItem):
    """One item on the page, such as a paragraph, a heading, a list or a table."""

    entries: list[TextOnlyAnswerEntry] | None = described(  # ty: ignore[incompatible-attribute-override]
        AnswerItem, "entries"
    )

    field: TextOnlyAnswerField | None = described(  # ty: ignore[incompatible-mutable-override]
        AnswerItem, "field"
    )

    figure: TextOnlyAnswerFigure | None = described(  # ty: ignore[incompatible-mutable-override]
        AnswerItem, "figure"
    )

    styles: Hidden = None  # ty: ignore[incompatible-mutable-override]

    table: TextOnlyAnswerTable | None = described(  # ty: ignore[incompatible-mutable-override]
        AnswerItem, "table"
    )


class TextOnlyPageAnswer(PageAnswer):
    """The model's reading of one page: its items in reading order."""

    containers: list[TextOnlyAnswerContainer] = described(  # ty: ignore[incompatible-attribute-override]
        PageAnswer, "containers"
    )

    items: list[TextOnlyAnswerItem] = described(  # ty: ignore[incompatible-attribute-override]
        PageAnswer, "items"
    )


class TextOnlyVerifierVerdict(VerifierVerdict):
    """The verifier's verdict on one page's extraction."""

    saved_as: ClassVar[type[BaseModel]] = VerifierVerdict

    corrected: TextOnlyPageAnswer | None = described(  # ty: ignore[incompatible-mutable-override]
        VerifierVerdict, "corrected"
    )


def caption_page(
    item: "AnswerItem | Item", *, context: "PageContext"
) -> Literal["before", "after"] | None:
    """Keep a caption's direction only if that page exists in the PDF.

    Parameters
    ----------
    item
        The caption. Any other item gives ``None``.
    context
        The page's index and the number of pages.

    Returns
    -------
    Literal["before", "after"] | None
        The side the caption points to, or ``None``.
    """

    direction = item.caption_of_page
    if item.role != ItemRole.CAPTION or direction is None:
        return None
    neighbor = context.page_index + (-1 if direction == "before" else 1)
    return direction if 0 <= neighbor < context.page_count else None


def field_values(
    field: "AnswerField | FieldContent",
) -> tuple[bool | None, list[str]]:
    """Keep only the mark or choices that the declared field type supports.

    Parameters
    ----------
    field
        The form field.

    Returns
    -------
    tuple[bool | None, list[str]]
        Whether the field is marked, and the options it lists.
    """

    checked = field.checked if field.field_type in MARKED_FIELD_TYPES else None
    options = field.options if field.field_type == "choice" else []
    return checked, options


def figure_decoder(answer: object) -> str | None:
    """Identify the coordinate rules when an answer places a figure in a cell.

    Parameters
    ----------
    answer
        A page's answer, or the verifier's verdict on one.

    Returns
    -------
    str | None
        The digest of the rules, or ``None`` when no figure is in a cell.
    """

    page = answer.corrected if isinstance(answer, VerifierVerdict) else answer
    if not isinstance(page, PageAnswer) or not any(
        item.figure is not None and item.figure.cell is not None for item in page.items
    ):
        return None
    return fingerprint({"extraction_decoder_version": EXTRACTION_DECODER_VERSION})
