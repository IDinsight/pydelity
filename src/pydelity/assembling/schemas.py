"""Assembly's data: ``document.json``, the model answers and what they are made from.

`DocumentFile` is the whole PDF as one document. Its units hold the page files' items
in reading order, each with the pages, items, list entries and boxes it was copied
from. Every string of the document's words is a `Text`, which keeps the text as
printed with its style runs (`pydelity.styles`) and leaves room for a plain version and
a translation. A table cell and a box keep the color printed behind them as their fill.

Page content is counted in atoms: a list entry of a list item, a cell of a table
item, and every other item whole. A list with no entries and a table with no cells
count as one atom each. Each atom is in one place in ``document.json``: a unit in the
reading flow, a page-furniture unit, or a ``left_out`` record.

A chain's answer (`ChainAnswer`) names page content by reference and holds none of
its text: code copies the text from the page files. Like the other steps' answers, it
uses only strings, integers, booleans, enums, lists and objects, with no patterns or
bounds, so it fits every provider's structured output. A decision at a break whose two
judgments differ is a page-break verdict (`BreakVerdict`). The outline's answer
(`OutlineAnswer`) puts the heading units in a tree by their IDs, and a batch of
plain versions (`PlainAnswer`) gives each text sent its plain version by a local ID.
With the ``styles`` setting off, the texts have no runs, the cells and boxes no fills,
and the simplifier answers with `TextOnlyPlainAnswer`, whose JSON schema has no style
field. Each accepted answer is saved in ``assembly/`` as an answer file, such as
`ChainAnswerFile`, `DecisionAnswerFile`, `OutlineAnswerFile` or `PlainAnswerFile`.

Translation fills each `Text`'s translation and its plain version, and records how in
`TranslationRecord`. Its answers are in `pydelity.translating.schemas`, except the
plain versions of translations, which are `PlainAnswerFile`s in ``translation/``.

With assembly's verifier on, a second request reviews each answer. Its verdict, such
as `ChainVerifierVerdict`, passes the answer or lists its problems and may give the
whole answer again with them fixed. The answer file keeps the verdict in its
``verification`` (`AnswerVerification`), and the correction is used in place of the
answer only when it passes every check.

Output models accept fields they do not know, so a file written by a newer pydelity
with the same major ``schema_version`` still loads.
"""

# Standard Library
from dataclasses import replace
from datetime import datetime
from typing import ClassVar, Literal, Protocol, Self

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, model_validator

# Package Library
from pydelity.costs.schemas import BatchTarget, ChainTarget
from pydelity.extracting.schemas import (
    ContainerStatus,
    FieldItemType,
    RenderingSettings,
)
from pydelity.providers.profiles import Effort
from pydelity.review import (
    AssemblyCheckName,
    CheckFailure,
    ProjectionCheckName,
    ReviewIssue,
    SchemaCheckName,
    TranslationCheckName,
)
from pydelity.styles import Hidden, StylePiece, StyleRun, described
from pydelity.surveying.schemas import Bookmark, ItemKind, ItemRole, Profile
from pydelity.utils.fingerprints import (
    FileOrigin,
    RecordedOutcome,
    RequestEvidence,
    RequestInputs,
    SavedInputs,
    prompt_hash,
    recorded_outcomes,
)
from pydelity.verifying.schemas import BreakCheckResult, BreakPage, BreakVerdict

# What a model answer is about: a chain of items joined across pages, a decision at a
# break whose two judgments differ, the outline, a batch of plain versions, a batch of
# translations, a proposed domain schema with its mapping of the document, or a
# mapping of the document to a domain schema the user gave or edited.
type AnswerKind = Literal[
    "chain",
    "decision",
    "outline",
    "plain",
    "translation",
    "proposal",
    "mapping",
    "window",
]

# Why a piece of page content is left out of the document: it is an item that
# repeats what the earlier page printed, a table row that repeats the earlier
# table's header, or a cell of a split row that repeats the cell above it.
type LeftOutReason = Literal["repeated_item", "repeated_header_row", "repeat_cell"]

# What goes between two neighboring texts of a slot that no verdict joins: a space,
# nothing, or a line break.
type Separator = Literal["space", "no_space", "newline"]


class _DocumentInputs(SavedInputs, Protocol):
    """The inputs of a request that sends the PDF or the document's text."""

    @property
    def pdf_sha256(self) -> str | None:
        """The PDF the request carried, or ``None`` for the document's text."""

    @property
    def prompt_version(self) -> int:
        """The version of the step's prompts."""


class _Output(BaseModel):
    """Base for the models stored in output files."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class _SavedAnswer[InputsT, ReviewT](Protocol):
    """The fields that every answer file keeps from its producer and reviewer."""

    @property
    def answer(self) -> BaseModel:
        """The answer before review."""

    @property
    def attempts(self) -> int:
        """How many answers the producer gave."""

    @property
    def inputs(self) -> InputsT:
        """What the answer depends on."""

    @property
    def kind(self) -> str:
        """What the answer is about."""

    @property
    def verification(self) -> ReviewT | None:
        """The saved review, if there is one."""


class _WordingInputs(SavedInputs, Protocol):
    """The inputs of a request about a numbered batch of texts."""

    @property
    def texts(self) -> "list[PlainSent]":
        """The texts sent, in order."""


def _projection_results(data: dict[str, object], *, field: str) -> dict[str, object]:
    """Read the check results in one field of a window's record as projection's.

    Two steps can have checks of the same name, such as ``verbatim``, so a check result
    read from a file fits more than one class. A window's answer is checked only by
    projection's checks.

    Parameters
    ----------
    data
        The record as given.
    field
        The field that holds the check results.

    Returns
    -------
    dict[str, object]
        A copy of the record, with each check result in the field given as a
        `ProjectionCheckResult`.
    """

    results = data.get(field)
    if not isinstance(results, list):
        return data
    return {
        **data,
        field: [
            ProjectionCheckResult.model_validate(result)
            if isinstance(result, dict)
            else result
            for result in results
        ],
    }


def _sent_chain(evidence: RequestEvidence, _request: RequestInputs) -> bool:
    """Require at least two page images."""

    sections = evidence.sections
    return (
        evidence.streamed
        and sections is not None
        and len(sections) > 1
        and set(sections) == {"visible"}
    )


def _sent_decision(evidence: RequestEvidence, _request: RequestInputs) -> bool:
    """Require the two pages at the break."""

    return evidence.streamed and evidence.sections == ["visible", "visible"]


class AnswerProblem(_Output):
    """A problem the verifier found in a model answer."""

    description: str
    """What is wrong and where, so that a person can find it."""

    ref: str | None
    """What the problem is about, as the request names it: an item, list entry, row,
    cell, unit, box or text ID, ``before_first_heading``, a JSON Pointer into the
    answer, or a place; null when it is about none in particular."""


class AnswerVerdict(_Output):
    """Base for the verifier's verdicts: whether the answer passed, and its problems.

    Each kind of answer of assembly, translation, the domain schema and projection has
    its own verdict, which adds the corrected answer.
    """

    passed: bool
    """Whether the answer is right, with nothing to fix."""

    problems: list[AnswerProblem]
    """The problems found; empty when the answer passed."""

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

        corrected = getattr(self, "corrected", None)
        if self.passed and (self.problems or corrected is not None):
            raise ValueError("a verdict that passed has no problems and no correction")
        if not self.passed and not self.problems:
            raise ValueError("a verdict that did not pass names at least one problem")
        return self


class AssemblyCheckResult(_Output):
    """The result of one of assembly's checks on a model answer."""

    attempts: int
    """How many answers were checked: 1 plus the retries used."""

    failures: list[CheckFailure]
    """The problems the check found in the answer."""

    name: AssemblyCheckName
    """The check."""

    passed: bool
    """Whether the answer passed: ``failures`` is empty."""


class CorrectionProblem(BaseModel):
    """Describe an unreadable correction without retaining its keys or values."""

    model_config = ConfigDict(extra="forbid")

    location: str = Field(
        pattern=r"^corrected(?:\.value)?(?:, (?:field|item) [1-9]\d*)*$"
    )
    reason: Literal[
        "a field name is repeated",
        "a fraction loses precision",
        "a number exceeds the finite range",
        "a number is not finite",
        "an integer exceeds the supported size",
        "the correction cannot be saved and read unchanged",
    ]

    def failure(self, *, kept: bool) -> CheckFailure:
        """Describe the strict failure on a retry or the final review."""

        return CheckFailure(
            details=self.model_dump(),
            left_because="retries_ran_out" if kept else None,
            message=f"shape: {self.reason} at {self.location}.",
            page_index=None,
            strict=True,
        )


class ProjectionCheckResult(_Output):
    """The result of one of projection's checks on a model answer."""

    attempts: int
    """How many answers were checked: 1 plus the retries used."""

    failures: list[CheckFailure]
    """The problems the check found in the answer."""

    name: ProjectionCheckName
    """The check."""

    passed: bool
    """Whether the answer passed: ``failures`` is empty."""


class SchemaCheckResult(_Output):
    """The result of one of the domain schema's checks on a model answer."""

    attempts: int
    """How many answers were checked: 1 plus the retries used."""

    failures: list[CheckFailure]
    """The problems the check found in the answer."""

    name: SchemaCheckName
    """The check."""

    passed: bool
    """Whether the answer passed: ``failures`` is empty."""


class TranslationCheckResult(_Output):
    """The result of one of translation's checks on a model answer."""

    attempts: int
    """How many answers were checked: 1 plus the retries used."""

    failures: list[CheckFailure]
    """The problems the check found in the answer."""

    name: TranslationCheckName
    """The check."""

    passed: bool
    """Whether the answer passed: ``failures`` is empty."""


class AnswerVerification[VerdictT: AnswerVerdict](_Output):
    """The verifier's review of a model answer."""

    attempts: int
    """How many verdicts the verifier gave: 1 plus the retries its correction used."""

    correction_applied: bool
    """Whether the verifier's correction is used in place of the answer. A correction
    is used when it passes every check."""

    correction_failures: list[
        AssemblyCheckResult
        | BreakCheckResult
        | SchemaCheckResult
        | TranslationCheckResult
        | ProjectionCheckResult
    ]
    """The checks a correction that is not used still failed; empty when it is used or
    there is none."""

    verdict: VerdictT
    """The verdict as the verifier gave it."""


class PdfAnswerVerification[VerdictT: AnswerVerdict](AnswerVerification[VerdictT]):
    """The verifier's review of an answer whose request carries the PDF.

    The outline's and the domain schema's requests carry the PDF, or the document's
    text in its place when the request with the PDF is too long for the model's
    context window.
    """

    pdf_sha256: str | None
    """The SHA-256 hex digest of the PDF the review's request carried, or null when
    it carried the document's text in place of the PDF."""


class VerifierOutcome(_Output):
    """What the verifier made of a model answer that an output file was built from.

    The output file is ``document.json``, ``schema_notes.json`` or ``domain.json``.
    """

    attempts: int
    """How many verdicts the verifier gave: 1 plus the retries its correction used."""

    correction_applied: bool
    """Whether the verifier's correction is used in place of the answer."""

    correction_failures: list[
        AssemblyCheckResult
        | BreakCheckResult
        | SchemaCheckResult
        | TranslationCheckResult
        | ProjectionCheckResult
    ]
    """The checks a correction that is not used still failed; empty when it is used or
    there is none."""

    passed: bool
    """Whether the verifier passed the answer."""

    problems: list[AnswerProblem]
    """The problems the verifier found. A partial batch lists only problems
    relevant to the texts in use. The answer file keeps the full verdict."""


class RejectedCorrection(VerifierOutcome):
    """A failed window review whose correction could not be decoded safely."""

    model_config = ConfigDict(extra="forbid", strict=True)

    rejected_correction: CorrectionProblem
    """The reason and location of the first error in the proposed correction."""

    @model_validator(mode="after")
    def _check_rejection(self) -> Self:
        """Require a failed review and the matching strict shape failure."""

        expected = ProjectionCheckResult(
            attempts=self.attempts,
            failures=[self.rejected_correction.failure(kept=True)],
            name="shape",
            passed=False,
        )
        if (
            self.attempts < 1
            or self.passed
            or self.correction_applied
            or not self.problems
            or self.correction_failures != [expected]
        ):
            raise ValueError("Inconsistent rejected correction.")
        return self

    def submission(self) -> dict[str, object]:
        """Return the fields read from the response, as the decoder gave them."""

        return {"problem": self.rejected_correction, "problems": self.problems}


class AnswerRecord(_Output):
    """A model answer that an output file was built from.

    The output file is ``document.json``, ``schema_notes.json`` or ``domain.json``.
    """

    checks: list[
        AssemblyCheckResult
        | BreakCheckResult
        | SchemaCheckResult
        | TranslationCheckResult
        | ProjectionCheckResult
    ]
    """The result of each check on the answer used, the verifier's correction when it
    is used, in the order the checks run. A decision is checked with page-break
    verification's checks, a batch of translations with translation's, a domain
    schema's answer with the domain schema's, and a window's answer with
    projection's."""

    file: str
    """The answer file, relative to the output folder, such as
    ``assembly/chain-3f2a9c41d07b8e65.json``,
    ``translation/translation-5b07e1c93a2d4f68.json``,
    ``schema/proposal-9c2e47b1a0d3f856.json`` or
    ``projection/window-7d1e0a5c93b2f486.json``."""

    kind: AnswerKind
    """What the answer is about."""

    page_index: int | None
    """The first page the answer is about (0-based): a chain's first page or the
    page before a decision's break, or ``None`` when no single page applies."""

    target: str | None
    """What the answer is about besides its page: a chain's unit ID, a window's ID,
    or ``None``, as for a batch of plain versions."""

    verification: RejectedCorrection | VerifierOutcome | None
    """What the step's verifier made of the answer, or ``None`` when no verifier
    reviewed it."""

    @model_validator(mode="before")
    @classmethod
    def _window_checks(cls, data: object) -> object:
        """Read a window's check results as projection's.

        Parameters
        ----------
        data
            The record as given.

        Returns
        -------
        object
            The record, with the check results of a window's answer and of the
            verifier's correction read as `ProjectionCheckResult`s.
        """

        if not isinstance(data, dict) or data.get("kind") != "window":
            return data

        return window_review(_projection_results(data, field="checks"))


class AssemblySettings(_Output):
    """The assembly settings ``document.json`` depends on."""

    check_retries: int
    """How many times a model could answer again after failing the checks."""

    effort: Effort
    """How hard the models thought before answering."""

    max_output_tokens: int
    """The most tokens one model answer could contain, thinking included."""


class TranslationSettings(_Output):
    """The translation settings the translations depend on."""

    check_retries: int
    """How many times a model could answer again after failing the checks."""

    effort: Effort
    """How hard the models thought before answering."""

    max_output_tokens: int
    """The most tokens one model answer could contain, thinking included."""


class AssemblyInputs(_Output):
    """What ``document.json`` depends on, which its fingerprint covers."""

    bookmarks: list[Bookmark] | None
    """The PDF's bookmarks, from the survey's facts; ``None`` when they could not be
    read."""

    files: dict[str, str]
    """Each page file and verdict file assembly read, by its path relative to the
    output folder, such as ``pages/0003.json``, with the ``sha256:`` digest of its
    bytes."""

    instructions: str | None
    """The user's assembly instructions, if any."""

    keep_page_furniture: bool
    """Whether page furniture is placed in the reading flow."""

    model: str
    """The assembly model, as ``<provider>:<model-id>``."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    plain_text: bool
    """Whether texts get plain versions."""

    profile: Profile
    """The survey's profile of the PDF."""

    prompt_version: int
    """The version of assembly's prompts."""

    rendering: RenderingSettings
    """How the page images were made."""

    settings: AssemblySettings
    """The assembly settings used."""

    styles: bool
    """Whether the page files hold styles and fills and the plain-version requests
    ask for styles, from the ``styles`` setting."""


class AssemblyRecord(_Output):
    """How ``document.json`` was assembled."""

    answers: list[AnswerRecord]
    """The model answers the document was built from, in the order they were
    planned; empty when no model answer was needed."""

    assembled_at: datetime
    """When ``document.json`` was assembled (UTC)."""

    fingerprint: str
    """``sha256:`` fingerprint of ``inputs``; a matching file is reused."""

    inputs: AssemblyInputs
    """What ``document.json`` depends on."""

    verified: bool
    """Whether assembly's verifier was on and reviewed every model answer used."""


class BreakDecision(_Output):
    """A decision on a break whose judgments differ, used in place of its verdict."""

    checks: list[BreakCheckResult]
    """The result of each page-break check on the decision, in the order the checks
    run."""

    earlier_page_index: int
    """The page before the break (0-based)."""

    file: str
    """The answer file that holds the decision, relative to the output folder."""

    verdict: BreakVerdict
    """The decision, with its reason."""


class Slot(_Output):
    """Text that joins the text of one or more pieces of page content, in order."""

    separator: Separator | None
    """What goes between two neighboring sources that no piece of the verdicts
    joins: space, no_space (nothing) or newline (a line break). Null when the slot has
    one source, or when a piece joins every neighboring pair."""

    sources: list[str]
    """References to the page content whose text the slot joins, in reading order:
    the ID of a text or code item, the ID of a list entry, or a table cell as
    <item>/r<row>/c<cell>."""


class CellAnswer(_Output):
    """One cell of a joined table, built from references."""

    col_span: int
    """How many columns the cell spans: 1 for one column."""

    figures: list[str]
    """The IDs of figure items shown in the cell, from the figures offered to the
    chain or the chain's own figure items that page extraction placed in no table
    cell; empty when it shows none. The figures placed in the page cells the cell
    holds are added by code."""

    row_span: int
    """How many rows the cell spans: 1 for one row."""

    separator: Separator | None
    """What goes between two neighboring sources that no piece of the verdicts
    joins: space, no_space or newline. Null when the cell has at most one source, or
    when a piece joins every neighboring pair."""

    sources: list[str]
    """References to the page content whose text the cell joins, in reading order,
    usually table cells as <item>/r<row>/c<cell>; empty for an empty cell."""


class RowAnswer(_Output):
    """One row of a joined table: a page row copied whole, or its cells."""

    cells: list[CellAnswer] | None
    """The row's cells in reading order when the row is built cell by cell; null when
    source copies a row."""

    source: str | None
    """A table row copied whole, cells and spans as extracted, as <item>/r<row>;
    null when cells lists the row's cells."""


class TableAnswer(_Output):
    """A joined table: its header row count and its rows."""

    header_rows: int
    """How many rows at the top of the joined table are header rows."""

    rows: list[RowAnswer]
    """The joined table's rows, from top to bottom."""


class ChainUnit(_Output):
    """One unit of a joined chain, which fills the field its kind uses."""

    entries: list[Slot] | None
    """For a list, its entries in order, each a slot; null for other kinds."""

    item: str | None
    """For a figure, form field or formula, the ID of the item, kept whole; null for
    other kinds."""

    kind: ItemKind
    """The kind of content the unit holds."""

    table: TableAnswer | None
    """For a table, the joined table; null for other kinds."""

    text: Slot | None
    """For text and code, the slot that holds the text; null for other kinds."""


class ChainAnswer(_Output):
    """How a chain's items join into units across pages."""

    joined: bool
    """Whether the chain's items could be joined into units; false when they cannot,
    with no units."""

    reason: str
    """How the items were joined, or why they could not be, in a sentence or two."""

    units: list[ChainUnit]
    """The units the chain's items join into, in reading order; empty when joined is
    false."""


class ChainPage(_Output):
    """One page of a chain and the page file its answer was made from."""

    page_file_sha256: str
    """``sha256:`` digest of the page file's bytes, as written."""

    page_index: int
    """The page (0-based)."""


class ChainInputs(_Output):
    """The page links, verdicts and settings used for a chain."""

    instructions: str | None
    """The user's assembly instructions, if any."""

    items: list[str]
    """The IDs of the chain's items, in reading order."""

    model: str
    """The assembly model, as ``<provider>:<model-id>``."""

    offered: list[str]
    """The IDs of the figures offered to the chain, in reading order."""

    pages: list[ChainPage]
    """The chain's pages and their page files, in page order."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    prompt_version: int
    """The version of assembly's prompts."""

    rendering: RenderingSettings
    """How the page images were made."""

    settings: AssemblySettings
    """The assembly settings used."""

    verdicts: list[BreakVerdict]
    """The effective verdict of each break the chain crosses, in page order."""


class ChainVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on a chain's answer."""

    corrected: ChainAnswer | None
    """The chain's whole answer again with every problem fixed; null when the answer
    passed or cannot be corrected."""


class ChainWindow(_Output):
    """One window of pages that a chain was joined in.

    A chain is joined in windows of pages when its request with every page is longer
    than the model's context window. Each window starts on the page where the one
    before it ends.
    """

    answer: ChainAnswer
    """The window's original answer, before any correction."""

    fingerprint: str
    """Fingerprint of the prepared joiner request including the units shown."""

    attempts: int
    """How many answers the joiner gave for the window: 1 plus the retries used."""

    checks: list[AssemblyCheckResult]
    """The result of each check on the window's kept answer, in the order the checks
    run. The answer is checked with the units of the earlier windows that it does not
    give again, against the chain's content up to the window's last page."""

    first_page_index: int
    """The window's first page (0-based)."""

    last_page_index: int
    """The window's last page, inclusive."""

    verification: AnswerVerification[ChainVerifierVerdict] | None
    """The verifier's review of the window's answer, or ``None`` when no verifier
    reviewed it."""


class ChainAnswerFile(_Output):
    """The contents of ``assembly/chain-<16 hex digits>.json``: one chain's answer."""

    answer: ChainAnswer
    """The model's accepted answer."""

    answered_at: datetime
    """When the answer was accepted (UTC)."""

    attempts: int
    """How many answers the model gave: 1 plus the retries used."""

    checks: list[AssemblyCheckResult]
    """The result of each check on the answer, in the order the checks run. An answer
    that still fails one is not used, and the chain stays split."""

    fingerprint: str
    """Fingerprint of the whole joiner request used to find the chain."""

    inputs: ChainInputs
    """What the answer depends on."""

    kind: Literal["chain"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: AnswerVerification[ChainVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it, as for a chain joined in windows, whose windows are reviewed one by one."""

    windows: list[ChainWindow]
    """Each window of pages the chain was joined in, in reading order. Empty when one
    request carried every page. ``answer`` and ``checks`` describe the combined
    answer, the units of the windows' kept answers, and ``attempts`` counts the
    joiner's answers for every window."""

    @property
    def kept(self) -> ChainAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer

    def _check_windows(self) -> None:
        """Require windows that overlap on one page and cover the chain."""

        if self.verification is not None:
            raise ValueError("A windowed chain has no aggregate review.")
        pages = [page.page_index for page in self.inputs.pages]
        for window in self.windows:
            first, last = window.first_page_index, window.last_page_index
            if not pages or pages[0] != first or last <= first:
                raise ValueError("Unexpected chain window.")
            # The next join needs the previous window's last page.
            pages = pages[pages.index(last) :]
        if (
            len(pages) > 1
            and self.answer.joined
            and all(check.passed for check in self.windows[-1].checks)
        ):
            raise ValueError("Incomplete chain windows.")

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List each window's answer and review, or the whole chain's."""

        if self.windows:
            self._check_windows()
            parts = [
                (part, part.first_page_index, part.last_page_index)
                for part in self.windows
            ]
        else:
            pages = self.inputs.pages
            parts = [(self, pages[0].page_index, pages[-1].page_index)]
        outcomes = []
        for part, first, last in parts:
            # A later page can change the whole chain's request. Each proven
            # window stays bound to its PDF, permission, unit, pages and prompt.
            joined = RecordedOutcome(
                accepts=_sent_chain,
                answer=part.answer,
                attempts=part.attempts,
                context=self.inputs.prompt_version,
                first=first,
                inputs=origin.request(
                    agent="joiner",
                    inputs=self.inputs,
                    page_index=first,
                    step="assembly",
                ),
                last=last,
                name="assembly/chain",
                # The unit's ID comes from the label planned for this file.
                suffix=ChainTarget(
                    first=first, last=last if self.windows else None, unit=""
                ).name,
            )
            outcomes.extend([joined, *joined.reviews(part.verification)])
        return outcomes


recorded_outcomes.register(ChainAnswerFile, ChainAnswerFile._outcomes)


class ContainerPiece(_Output):
    """One page's part of a document container."""

    bbox_valid: bool
    """Whether the box identifies a real extent on the displayed page."""

    bbox: list[float]
    """The container's ``[x0, y0, x1, y1]`` in points on the displayed page."""

    container: str
    """The container's ID in the page file, such as ``p0003-c01``."""

    fill: str | None
    """The background recorded on this page when styles are enabled."""

    page_index: int
    """The page (0-based)."""

    parent: str | None
    """The enclosing box's ID on this page, when identified."""

    status: ContainerStatus
    """The status of this page's parent link."""


class DecisionInputs(_Output):
    """The assembly settings, two page links and break used for a decision."""

    break_file_sha256: str
    """``sha256:`` digest of the break's verdict file, which holds both judgments
    and the survey's hints."""

    earlier: BreakPage
    """The page before the break and its page file."""

    instructions: str | None
    """The user's assembly instructions, if any."""

    later: BreakPage
    """The page after the break and its page file."""

    model: str
    """The assembly model, as ``<provider>:<model-id>``."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    prompt_version: int
    """The version of assembly's prompts."""

    rendering: RenderingSettings
    """How the page images were made."""

    settings: AssemblySettings
    """The assembly settings used."""


class DecisionVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on a decision at a break whose two judgments differ."""

    corrected: BreakVerdict | None
    """The whole decision again with every problem fixed; null when the decision
    passed or cannot be corrected."""


class DecisionAnswerFile(_Output):
    """The contents of ``assembly/decision-<16 hex digits>.json``: one decision.

    A decision is made at a break whose verifier ran and whose two judgments differ.
    It takes the place of the break's kept verdict.
    """

    answer: BreakVerdict
    """The model's accepted decision, with its reason."""

    answered_at: datetime
    """When the decision was accepted (UTC)."""

    attempts: int
    """How many answers the model gave: 1 plus the retries used."""

    checks: list[BreakCheckResult]
    """The result of each page-break check on the decision, in the order the checks
    run. A decision that still fails one is used and its failures are listed."""

    fingerprint: str
    """Fingerprint of the arbiter's prepared request, independent of its review."""

    inputs: DecisionInputs
    """What the decision depends on."""

    kind: Literal["decision"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: AnswerVerification[DecisionVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @property
    def kept(self) -> BreakVerdict:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List the arbiter's answer and then its review."""

        first = self.inputs.earlier.page_index
        # The file name binds the prepared arbiter request. The page and
        # break links can change without changing either model's input.
        decided = RecordedOutcome(
            accepts=_sent_decision,
            answer=self.answer,
            attempts=self.attempts,
            context=self.inputs.prompt_version,
            first=first,
            inputs=origin.request(
                agent="arbiter", inputs=self.inputs, page_index=first, step="assembly"
            ),
            key=origin.fingerprint,
            last=self.inputs.later.page_index,
            name=origin.name,
        )
        return [decided, *decided.reviews(self.verification)]


recorded_outcomes.register(DecisionAnswerFile, DecisionAnswerFile._outcomes)


class DocumentContainer(_Output):
    """A bordered or shaded box in the document, which can span pages."""

    container: str | None
    """The direct parent shared by all pieces, if established."""

    fill: str | None
    """The color printed behind its first page container as ``#rrggbb``, or ``None``
    when it is the page's background."""

    id: str
    """The container's ID: ``c-`` and the ID of its first page container, such as
    ``c-p0003-c01``."""

    label: str
    """The label of its first page container."""

    pages: list[int]
    """The pages it is on (0-based), in order."""

    pieces: list[ContainerPiece]
    """Its page containers, in page order."""


class LeftOut(_Output):
    """A piece of page content left out because a page-break verdict names a repeat."""

    cell: int | None
    """For a cell, its position in its row, from 0; ``None`` otherwise."""

    decided: bool
    """Whether a decision named it, rather than the break's kept verdict."""

    earlier_page_index: int
    """The page before the break whose verdict names it (0-based)."""

    item: str
    """The ID of the item it is, or is part of."""

    page_index: int
    """The page it is on (0-based)."""

    reason: LeftOutReason
    """Why it is left out."""

    row: int | None
    """For a table row or a cell, the row's position in its table, from 0; ``None``
    otherwise."""


class MarkerRecord(_Output):
    """Words or symbols on a page that say content continues from the page before."""

    cell: int | None
    """When a table cell carries the marker, the cell's position in its row, from 0;
    ``None`` otherwise."""

    earlier_page_index: int
    """The page before the break the marker is about (0-based)."""

    item: str
    """The ID of the item that carries the marker."""

    page_index: int
    """The page the marker is on (0-based)."""

    row: int | None
    """When a table cell carries the marker, the row's position in its table, from
    0; ``None`` otherwise."""

    text: str
    """The marker, as printed."""

    unit: str | None
    """The ID of the unit holding the marker. For a split item, the marker's
    cell identifies that unit. ``None`` when no single unit can be identified."""


class OutlineLeftOut(_Output):
    """A heading left out of the outline."""

    reason: str
    """Why it is left out, such as that it titles a box or a table."""

    unit: str
    """The heading unit's ID."""


class OutlineNode(_Output):
    """A heading in the outline."""

    parent: str | None
    """The ID of the heading unit it sits under, or null at the top level."""

    unit: str
    """The heading unit's ID."""


class Unmatched(_Output):
    """A contents-page entry or bookmark that matches no heading in the outline."""

    reason: str
    """Why it matches none."""

    ref: str
    """A contents-page unit's ID, an entry's ID, a row as <unit id>/r<row>, or a
    bookmark as bookmark-<n>, numbered from 0."""


class OutlineAnswer(_Output):
    """The document's headings as a tree, with what the tree leaves out."""

    left_out: list[OutlineLeftOut]
    """The heading units left out of the outline, each with why."""

    nodes: list[OutlineNode]
    """The heading units in the outline, in reading order, each with its parent."""

    unmatched: list[Unmatched]
    """The contents-page units, entries and rows and the bookmarks that match no
    heading in the outline, each with why."""


class Outline(OutlineAnswer):
    """The document's headings as a tree.

    It is the outline's answer, or an empty outline when the document has no heading
    units.
    """


class OutlineInputs(_Output):
    """What the outline's answer depends on, which its fingerprint covers."""

    instructions: str | None
    """The user's assembly instructions, if any."""

    model: str
    """The assembly model, as ``<provider>:<model-id>``."""

    pdf_sha256: str | None
    """The SHA-256 hex digest of the PDF the request carried, or null for the text
    form, which carries the document's text in place of the PDF."""

    prompt_version: int
    """The version of assembly's prompts."""

    settings: AssemblySettings
    """The assembly settings used."""

    text: str
    """The text sent with the PDF, or alone in the text form: the heading units, the
    contents-page units, the bookmarks and the survey's profile, then in the text
    form every unit of the document."""


class OutlineVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on the outline's answer."""

    corrected: OutlineAnswer | None
    """The whole outline again with every problem fixed; null when the outline passed
    or cannot be corrected."""


class OutlineAnswerFile(_Output):
    """The contents of ``assembly/outline-<16 hex digits>.json``: the outline."""

    answer: OutlineAnswer
    """The model's accepted answer."""

    answered_at: datetime
    """When the answer was accepted (UTC)."""

    attempts: int
    """How many answers the model gave: 1 plus the retries used."""

    checks: list[AssemblyCheckResult]
    """The result of each check on the answer, in the order the checks run. An answer
    that still fails one is used and its failures are listed."""

    fingerprint: str
    """Fingerprint of the outliner's prepared request in its actual form."""

    inputs: OutlineInputs
    """What the answer depends on."""

    kind: Literal["outline"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: PdfAnswerVerification[OutlineVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @property
    def kept(self) -> OutlineAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List the outliner's answer and then its review."""

        return document_outcomes(self, agent="outliner", origin=origin, step="assembly")


recorded_outcomes.register(OutlineAnswerFile, OutlineAnswerFile._outcomes)


class PlainText(_Output):
    """One text's plain version."""

    id: str
    """The text's ID, as the request lists it."""

    plain: str | None
    """The text as plain words without the marks and notation that annotate them, or
    null when the text needs no change."""

    plain_styles: list[StylePiece] | None
    """The styles of the plain version, as pieces that join to it, giving its words
    the styles they have in the text; null when plain is null or no stretch of it is
    styled."""


class PlainAnswer(_Output):
    """The plain versions of a batch of texts."""

    texts: list[PlainText]
    """One plain version for each text listed, each text once."""


class PlainSent(_Output):
    """A text sent in a batch, for its plain version or its translation."""

    id: str
    """The text's ID in its batch, such as ``t3``."""

    key: str
    """``sha256:`` fingerprint of the text, its runs, its language and what else the
    batch's answer depends on. A text whose key matches gets this answer's plain
    version or translation, whatever the batch's other texts."""

    language: str | None
    """The text's language, as sent."""

    styles: list[StyleRun]
    """The text's runs, as sent; empty when it has no style."""

    text: str
    """The text, as sent."""


class PlainInputs(_Output):
    """What a batch of plain versions depends on.

    Assembly asks for the plain versions of the document's texts, and translation for
    the plain versions of their translations, each with its own model, settings and
    instructions.
    """

    instructions: str | None
    """The step's instructions: ``advanced.assembly.instructions``, or
    ``advanced.translation.instructions`` for the plain versions of translations."""

    model: str
    """The step's model, as ``<provider>:<model-id>``."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    prompt_version: int
    """The version of assembly's prompts, which plain-version requests use."""

    # Both steps' settings have the same fields, so a file read back gives
    # AssemblySettings for either. Only the fingerprint depends on them.
    settings: AssemblySettings | TranslationSettings
    """The step's settings the answer depends on."""

    styles: bool
    """Whether the request sent the texts' styles and asked for the plain versions'
    styles, from the ``styles`` setting."""

    texts: list[PlainSent]
    """The texts sent, in the order the request lists them."""


class PlainVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on a batch of plain versions."""

    corrected: PlainAnswer | None
    """Every text's plain version again with every problem fixed; null when the
    answer passed or cannot be corrected."""


class PlainAnswerFile(_Output):
    """The contents of ``assembly/plain-<16 hex digits>.json``: plain versions.

    Translation keeps the plain versions of translations in the same form, in
    ``translation/plain-<16 hex digits>.json``.
    """

    answer: PlainAnswer
    """The model's accepted answer."""

    answered_at: datetime
    """When the answer was accepted (UTC)."""

    attempts: int
    """How many answers the model gave: 1 plus the retries used."""

    checks: list[AssemblyCheckResult]
    """The result of each check on the answer, in the order the checks run. An answer
    that still fails one is used, its failures are listed, and a text it gives no
    plain version keeps none."""

    fingerprint: str
    """``sha256:`` fingerprint of ``inputs``."""

    inputs: PlainInputs
    """What the answer depends on."""

    kind: Literal["plain"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: AnswerVerification[PlainVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @property
    def kept(self) -> PlainAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List the simplifier's answer and then its review."""

        return wording_outcomes(self, agent="simplifier", origin=origin)


recorded_outcomes.register(PlainAnswerFile, PlainAnswerFile._outcomes)


class Source(_Output):
    """The page content a list entry or table cell was copied from."""

    cell: int | None
    """For a table cell, its position in its row, from 0; ``None`` otherwise."""

    entry: str | None
    """For a list entry, its ID in the page file, such as ``p0003-007.2``; ``None``
    otherwise."""

    item: str
    """The item's ID in the page file."""

    page_index: int
    """The page (0-based)."""

    row: int | None
    """For a table cell, the row's position in its table, from 0; ``None``
    otherwise."""


class Text(_Output):
    """A string of the document's words, with its plain version and translation."""

    language: str | None
    """The BCP-47 tag of the text's language, from the item it was copied from;
    ``None`` when page extraction gave none."""

    plain: str | None
    """The text without the marks and notation that annotate it; ``None`` when no
    plain version is held."""

    plain_styles: list[StyleRun]
    """The runs of ``plain``; empty when it is ``None`` or has no style."""

    source_languages: list[str | None]
    """The BCP-47 tag of each source that contributed nonblank text, in order,
    including repeated tags and ``None`` for each unknown language."""

    styles: list[StyleRun]
    """The runs of ``text``; empty when it has no style."""

    text: str
    """The text as printed."""

    translation: str | None
    """The text translated into ``translation.language``; ``None`` when no
    translation is held."""

    translation_plain: str | None
    """The translation's plain version; ``None`` when none is held."""

    translation_plain_styles: list[StyleRun]
    """The runs of ``translation_plain``; empty when it is ``None`` or has no style."""

    translation_styles: list[StyleRun]
    """The runs of ``translation``; empty when it is ``None`` or has no style."""


class UnitCell(_Output):
    """One cell of a table unit. A cell covered by another cell's span is left out."""

    col_span: int
    """How many columns the cell spans: 1 for one column."""

    figures: list[str]
    """The figure unit IDs in reading order, including pictures on repeated
    labels that a break links to this cell."""

    fill: str | None
    """The color printed behind its first source cell as ``#rrggbb``, or ``None``
    when it is the page's background or its first source is not a table cell."""

    row_span: int
    """How many rows the cell spans: 1 for one row."""

    sources: list[Source]
    """The page cells its text was copied from, in order."""

    text: Text | None
    """The cell's text; ``None`` when the cell is empty."""


class UnitEntry(_Output):
    """One entry of a list unit."""

    id: str
    """The entry's ID: its unit's ID and its position from 1, such as
    ``u-p0003-007.2``."""

    level: int
    """How deeply the entry is nested: 0 for the top level. In a list joined across
    pages, it is its first source's level on its page, moved by the depth changes the
    page-break verdicts give, so that the list keeps its depth across the breaks."""

    marker: str | None
    """The entry's bullet or number as printed, from its first source, or ``None``."""

    sources: list[Source]
    """The page entries or text items its text was copied from, in order."""

    text: Text
    """The entry's text."""


class UnitField(_Output):
    """A form field's content."""

    checked: bool | None
    """Whether a checkbox or radio button is marked; ``None`` for other fields."""

    field_type: FieldItemType
    """The field's type."""

    fillable_name: str | None
    """The name of the PDF's fillable form field this is, or ``None``."""

    options: list[Text]
    """The choices of a choice field; empty for other fields."""

    prompt: Text | None
    """The field's printed label or question, or ``None``."""

    value: Text | None
    """The value filled in or written on the field, or ``None`` when it is empty."""


class UnitFigure(_Output):
    """A figure's content."""

    crop: str | None
    """The figure's image, cut from the page: its path relative to the output folder,
    such as ``figures/p0003-004.png``."""

    description: Text
    """What the figure shows, in the page file's ``description_language``. It can
    differ from the language of the text inside the figure."""

    text: Text | None
    """Any text inside the figure, in the item's ``language``, or ``None``."""


class UnitPiece(_Output):
    """One page item a unit was made from."""

    bbox_valid: bool
    """Whether the box identifies a real extent on the displayed page."""

    bbox: list[float]
    """The item's ``[x0, y0, x1, y1]`` in points on the displayed page."""

    container: str | None
    """The ID of the page container the item sits inside, or ``None``."""

    entries: list[str] | None
    """For a list item, the IDs of its entries the unit holds; ``None`` for other
    kinds."""

    item: str
    """The item's ID in the page file."""

    page_index: int
    """The page (0-based)."""

    status: ContainerStatus
    """The status of the item's link to its enclosing box on this page."""


class UnitReadingPiece(_Output):
    """A page source and the retained range in an assembled cell."""

    cell: int
    end: int
    row: int
    separator: str
    source: Source
    start: int
    styles: list[StyleRun]
    text: str

    def place(self, table: str) -> str:
        """Name the final listed cell containing this slice."""

        return f"{table}/r{self.row}/c{self.cell}"


class UnitReading(_Output):
    """One ordered sequence of ranges, numbered from zero within its table."""

    ordinal: int
    pages: list[int]
    pieces: list[UnitReadingPiece]

    @property
    def text(self) -> str:
        """Read the surviving fragments in the order given on the page."""

        return "".join(piece.separator + piece.text for piece in self.pieces)


class UnitTable(_Output):
    """A table unit's content: rows of cells, with spans as in HTML."""

    header_rows: int
    """How many rows at the top are header rows."""

    readings: list[UnitReading]

    rows: list[list[UnitCell]]
    """The rows from top to bottom, each with its cells in reading order."""


class Unit(_Output):
    """One unit of the document: an item, or items joined across pages."""

    caption_of: list[str] | None
    """For a caption, the IDs of the units that hold the items it captions, each
    once. A split target lists all its units in reading order. Each piece's local
    targets come first, followed by the tables and figures linked across page
    breaks. ``None`` for other units and when no unit holds any of those items."""

    container: str | None
    """The direct container shared by all pieces, if established."""

    entries: list[UnitEntry] | None
    """A list's entries in reading order; ``None`` for other kinds."""

    field: UnitField | None
    """A field's content; ``None`` for other kinds."""

    figure: UnitFigure | None
    """A figure's content; ``None`` for other kinds."""

    id: str
    """The unit's ID: ``u-`` and the ID of its earliest item, such as
    ``u-p0003-007``."""

    joined: bool
    """Whether the unit joins items from more than one page."""

    kind: ItemKind
    """What kind of content the unit holds. A unit made from one item has that
    item's kind, and a unit built from a chain's answer has the kind the answer
    gives it."""

    label: str
    """The label of its earliest item of the unit's kind, or of its earliest item
    when none has that kind."""

    latex: str | None
    """A formula in LaTeX; ``None`` for other kinds."""

    pages: list[int]
    """The pages it was made from (0-based), in order."""

    pieces: list[UnitPiece]
    """The page items it was made from, in reading order."""

    role: ItemRole
    """The role of its earliest item of the unit's kind, or of its earliest item when
    none has that kind. A table joined across pages whose first piece is a heading
    has its table's role."""

    section_path: list[str]
    """The IDs of the outline headings it sits under, outermost first; empty when it
    sits under none."""

    section_path_text: list[str]
    """The printed text of each heading in ``section_path``, in the same order. A
    heading with no text gives its label, and an ID that names no unit gives an
    empty string."""

    table: UnitTable | None
    """A table's content; ``None`` for other kinds."""

    text: Text | None
    """The text of a text, code or formula unit; ``None`` for other kinds."""

    @model_validator(mode="after")
    def _check_crop(self) -> Self:
        """Match a figure's crop to its source item's geometry."""
        if self.figure is not None and (
            not self.pieces
            or self.pieces[0].bbox_valid != (self.figure.crop is not None)
        ):
            raise ValueError("The figure crop must match the source box validity.")
        return self


class TranslationInputs(_Output):
    """What the translations depend on, which their fingerprint covers."""

    assembly_fingerprint: str
    """The fingerprint of the assembly the translations were made for."""

    instructions: str | None
    """The user's translation instructions, if any."""

    model: str
    """The translation model, as ``<provider>:<model-id>``."""

    plain_text: bool
    """Whether translations get plain versions."""

    prompt_version: int
    """The version of translation's prompts."""

    settings: TranslationSettings
    """The translation settings used."""

    styles: bool
    """Whether the translation requests sent the texts' styles and asked for the
    translations' styles, from the ``styles`` setting."""

    translate_to: str
    """The language translated into, as a BCP-47 tag."""


class TranslationRecord(_Output):
    """How the document's translations were made."""

    answers: list[AnswerRecord]
    """The model answers the translations and their plain versions were taken from,
    including answers for retained wording. Translation batches come first,
    each in the order of its first text. Local copies need no answer."""

    fingerprint: str | None
    """``sha256:`` fingerprint of ``inputs``; ``None`` while the translations are held
    from an earlier run."""

    inputs: TranslationInputs
    """The inputs that produced the translations, including held translations."""

    language: str
    """The language of the translations, as a BCP-47 tag."""

    translated_at: datetime
    """When the translations were made (UTC)."""

    verified: bool
    """Whether translation's verifier was on and reviewed every model answer used."""


class UnresolvedFigure(_Output):
    """A picture whose original cell has no proven destination after assembly."""

    figure: str
    """The ID of the independent picture unit."""

    source: Source
    """The original page cell, even when its text was left out as a repeat."""


class DocumentFile(_Output):
    """The contents of ``document.json``: the whole PDF as one document."""

    assembly: AssemblyRecord
    """How the document was assembled."""

    containers: list[DocumentContainer]
    """The document's bordered or shaded boxes, in order of their first page."""

    decisions: list[BreakDecision]
    """The decisions on breaks whose two judgments differ, in break order."""

    furniture: list[Unit]
    """The page furniture, such as running headers, footers and page numbers, in
    reading order, outside the reading flow; empty with
    ``advanced.assembly.keep_page_furniture``, which places it in ``units``."""

    issues: list[ReviewIssue]
    """Assembly's review issues, then translation's."""

    left_out: list[LeftOut]
    """The pieces of page content left out as repeats, in page order."""

    markers: list[MarkerRecord]
    """The continuation markers, in page order."""

    outline: Outline
    """The document's headings as a tree."""

    page_count: int
    """The PDF's number of pages."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    translation: TranslationRecord | None
    """How the translations were made; ``None`` when the document holds none."""

    units: list[Unit]
    """The reading flow: the document's units in reading order."""

    unresolved_figures: list[UnresolvedFigure]
    """Picture links without a surviving cell, in page reading order."""


# The text-only plain-version classes, which the simplifier and its verifier answer
# with while the ``styles`` setting is off. Their docstrings are the styled classes'
# docstrings, which their JSON schemas show the model.


class TextOnlyPlainText(PlainText):
    """One text's plain version."""

    plain_styles: Hidden = None  # ty: ignore[incompatible-mutable-override]


class TextOnlyPlainAnswer(PlainAnswer):
    """The plain versions of a batch of texts."""

    saved_as: ClassVar[type[BaseModel]] = PlainAnswer

    texts: list[TextOnlyPlainText] = described(  # ty: ignore[incompatible-attribute-override]
        PlainAnswer, "texts"
    )


class TextOnlyPlainVerifierVerdict(PlainVerifierVerdict):
    """The verifier's verdict on a batch of plain versions."""

    saved_as: ClassVar[type[BaseModel]] = PlainVerifierVerdict

    corrected: TextOnlyPlainAnswer | None = described(  # ty: ignore[incompatible-mutable-override]
        PlainVerifierVerdict, "corrected"
    )


def batch_language(text: Text) -> str | None:
    """Give the request a single tag only when it describes every source."""

    key = language_key(text)
    return key if isinstance(key, str) else None


def document_outcomes(
    file: "_SavedAnswer[_DocumentInputs, PdfAnswerVerification]",
    *,
    agent: str,
    origin: FileOrigin,
    step: str,
) -> list[RecordedOutcome]:
    """List an answer about the PDF or its text, and then its review.

    Parameters
    ----------
    file
        The saved answer file.
    agent
        The agent that gave the answer.
    origin
        The PDF, recovery setting, name and fingerprint of the file.
    step
        The step that asked for the answer.

    Returns
    -------
    list[RecordedOutcome]
        The answer, then its review if the file has one.
    """

    inputs, review = file.inputs, file.verification

    def sent(evidence: RequestEvidence, request: RequestInputs) -> bool:
        """Require the form of the document that this agent's record names."""

        named = inputs.pdf_sha256
        if request.agent == "verifier" and review is not None:
            named = review.pdf_sha256
        return (
            evidence.whole
            and evidence.streamed
            and evidence.pdf_sha256 == named
            and named in (None, origin.pdf_sha256)
        )

    original = RecordedOutcome(
        accepts=sent,
        answer=file.answer,
        attempts=file.attempts,
        context=inputs,
        inputs=origin.request(agent=agent, inputs=inputs, step=step),
        key=origin.fingerprint,
        name=origin.name,
    )
    # The same proposal may survive a new producer request. The reviewer
    # sees its own form of the document and the current findings.
    return [
        original,
        *(
            replace(
                item,
                context=inputs.prompt_version,
                key=None,
                name=f"{step}/{file.kind}",
            )
            for item in original.reviews(review)
        ),
    ]


def language_key(text: Text) -> str | tuple[str | None, ...] | None:
    """Share answers for one common tag and distinguish mixed sources in order."""

    if len(set(text.source_languages)) == 1:
        return text.source_languages[0]
    return tuple(text.source_languages)


def verifier_outcome(
    verification: "AnswerVerification | RejectedCorrection | None",
) -> "VerifierOutcome | None":
    """Summarize a review for an output file or the HTML report.

    Parameters
    ----------
    verification
        The review from the answer file, or ``None`` if no verifier ran.

    Returns
    -------
    VerifierOutcome | None
        The review summary, or ``None`` for an unreviewed answer. A rejected
        correction already contains the summary and its reason and location.
    """

    if verification is None or isinstance(verification, RejectedCorrection):
        return verification
    verdict: AnswerVerdict = verification.verdict
    return VerifierOutcome(
        attempts=verification.attempts,
        correction_applied=verification.correction_applied,
        correction_failures=verification.correction_failures,
        passed=verdict.passed,
        problems=verdict.problems,
    )


def window_review(data: dict[str, object]) -> dict[str, object]:
    """Read a projection window's review, which can hold a rejected correction.

    Parameters
    ----------
    data
        The raw fields of a window's answer file or of its summary.

    Returns
    -------
    dict[str, object]
        The data with its review read as the right kind.
    """

    verification = data.get("verification")
    if not isinstance(verification, dict):
        return data
    review = _projection_results(verification, field="correction_failures")
    # A malformed rejection must not load as an ordinary failed review.
    if "rejected_correction" in review:
        return {**data, "verification": RejectedCorrection.model_validate(review)}
    return {**data, "verification": review}


def without_texts(record: AnswerRecord, omitted: set[str]) -> AnswerRecord:
    """Limit a batch summary to texts in use while preserving the verdict.

    Parameters
    ----------
    record
        The summary of the batch's answer.
    omitted
        The IDs of the batch's texts that the output doesn't use.

    Returns
    -------
    AnswerRecord
        The summary without those texts' failures and problems.
    """

    if not omitted:
        return record
    checks = []
    for check in record.checks:
        failures = [
            failure
            for failure in check.failures
            if str(failure.details.get("id")) not in omitted
        ]
        checks.append(
            check.model_copy(update={"failures": failures, "passed": not failures})
        )
    review = record.verification
    if review is not None:
        problems = [
            problem for problem in review.problems if problem.ref not in omitted
        ]
        failed = []
        for result in review.correction_failures:
            remaining = [
                failure
                for failure in result.failures
                if str(failure.details.get("id")) not in omitted
            ]
            if remaining:
                failed.append(result.model_copy(update={"failures": remaining}))
        review = review.model_copy(
            update={"correction_failures": failed, "problems": problems}
        )
    return record.model_copy(update={"checks": checks, "verification": review})


def wording_outcomes(
    file: "_SavedAnswer[_WordingInputs, AnswerVerification]",
    *,
    agent: str,
    origin: FileOrigin,
) -> list[RecordedOutcome]:
    """List an answer about a numbered batch of texts, and then its review.

    Parameters
    ----------
    file
        The saved answer file.
    agent
        The agent that gave the answer.
    origin
        The PDF, recovery setting, name and fingerprint of the file.

    Returns
    -------
    list[RecordedOutcome]
        The answer, then its review if the file has one.
    """

    inputs = file.inputs

    def sent(evidence: RequestEvidence, request: RequestInputs) -> bool:
        """Require the batch that the request's label names."""

        number, total = evidence.number, evidence.total
        return (
            number is not None
            and total is not None
            and number <= total
            and evidence.streamed
            and evidence.transport is None
            and not evidence.parts
            and request.target
            == BatchTarget(
                number=number, texts_sha256=prompt_hash(inputs.texts), total=total
            ).name
        )

    original = RecordedOutcome(
        accepts=sent,
        answer=file.answer,
        attempts=file.attempts,
        context=inputs,
        inputs=origin.request(
            agent=agent, inputs=inputs, step=origin.name.partition("/")[0]
        ),
        key=origin.fingerprint,
        name=origin.name,
        suffix="",
    )
    return [original, *original.reviews(file.verification)]
