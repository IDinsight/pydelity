"""Projection's answers and answer files, ``domain.json`` and the coverage report.

Projection groups the units of ``document.json``'s reading flow that
``schema_notes.json`` places into windows, one for each top-level section of the
outline, and asks one request to fill each window. The answer (`WindowAnswer`) holds
the domain schema's root object filled with the window's content, each unit's content
at the schema node its entry names. Each object in it cites the places in
``document.json`` its content came from, and each verbatim string names the place
whose printed text it copies, or quotes part of a text and cites where. A place is a
unit, or a list entry, table row or table cell within one.

Each accepted answer is saved in ``projection/`` as an answer file (`WindowAnswerFile`),
with the verifier's review when projection's verifier is on. Code merges the kept
answers into one tree and writes it to ``domain.json`` (`DomainFile`): the filled
instance in ``value``, and beside it each object's ID, key path and citations and each
verbatim string's citations, styles and fill. ``domain_coverage.json``
(`DomainCoverageFile`) lists the document's content that ``domain.json`` accounts for,
the content it leaves out or holds only in part, the answers sent back for a verbatim
string, and the fields two answers gave different values.

Output models accept fields they do not know, so a file written by a newer pydelity
with the same major ``schema_version`` still loads.
"""

# Standard Library
import sys

from dataclasses import replace
from datetime import datetime
from typing import Annotated, Literal

# Third Party Library
from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    JsonValue,
    PositiveInt,
    ValidateAs,
    field_validator,
)

# Package Library
from pydelity.assembling.schemas import (
    AnswerRecord,
    AnswerVerdict,
    AnswerVerification,
    ProjectionCheckResult,
    RejectedCorrection,
    window_review,
)
from pydelity.providers.profiles import OPENAI_STREAM_VERSION, Effort, parse_model
from pydelity.review import CheckFailure, ProjectionCheckName, ReviewIssue
from pydelity.styles import StyleRun
from pydelity.utils.fingerprints import (
    JSON_DECIMAL_LIMIT,
    FileOrigin,
    RecordedOutcome,
    RequestEvidence,
    RequestInputs,
    fingerprint,
    recorded_outcomes,
)

# Validate position and type with a tuple schema. Keep pairs as JSON
# lists in Python so the decoded ID matches the key path.
type ItemSegment = (
    dict[str, JsonValue]
    | Annotated[
        list[dict[str, JsonValue] | int],
        ValidateAs(tuple[dict[str, JsonValue], PositiveInt], instantiation_hook=list),
        BeforeValidator(_occurrence),
    ]
)


type Component = Literal[
    "text", "prompt", "value", "options", "mark", "checked", "figure", "figure_link"
]


type PlacementOutcome = Literal["placed", "left_out", "not_placed", "unknown_path"]

# The model's role in one of projection's requests: the projector, which fills a
# window, or the verifier, which reviews the projector's answer.
type ProjectionAgent = Literal["projector", "verifier"]

# Why the coverage report lists a place: its entry in the notes leaves it out, no entry
# places it, its entry names no node of the domain schema, it was sent to be filled and
# no value covers any part of it, or values cover only other parts of it.
type UncitedReason = Literal[
    "left_out", "not_placed", "unknown_path", "uncited", "partly_cited"
]

# Projectors and reviewers need the complete text with unique decoded names
# and numbers that survive the actual JSON writers and readers unchanged.
PROJECTION_DECODER_VERSION = 1

# A window review needs a genuine Boolean and a consistent envelope, including
# when the correction was rejected before its value could be retained.
PROJECTION_VERDICT_VERSION = 1


class _Output(BaseModel):
    """Base for the models stored in output files."""

    model_config = ConfigDict(use_attribute_docstrings=True)


def _occurrence(value: object) -> tuple[object, int]:
    """Read a pair before a boolean or numeric string can become a count."""

    match value:
        case [base, int() as ordinal] if not isinstance(ordinal, bool):
            return base, ordinal
    raise ValueError("Expected a base object and its integer occurrence number.")


def _sent_window(evidence: RequestEvidence, request: RequestInputs) -> bool:
    """Require a streamed request about a named window, without page images."""

    return evidence.streamed and evidence.sections == [] and request.target is not None


class Citation(_Output):
    """A place in ``document.json`` that a value came from, with its pages."""

    pages: list[int]
    """The pages the place is printed on (0-based), in order."""

    place: str
    """The place: a unit's ID, such as ``u-p0003-007``, a list entry's ID, such as
    ``u-p0003-007.2``, a table row, such as ``u-p0003-007/r2``, or a table cell, such
    as ``u-p0003-007/r2/c1``. Rows and cells count from 0."""


class ConflictValue(_Output):
    """One of the values that answers gave for a field."""

    citations: list[Citation]
    """The places the value came from, in reading order."""

    value: JsonValue
    """The value, with each verbatim string as its text."""

    window: str
    """The first window to give this alternative. A kept array or record can
    include items or fields from later windows."""


class CoverageComponent(Citation):
    """One part of a place, with offsets in the place's printed text."""

    cell: str | None = None
    """For ``figure_link``, the table cell that holds the picture; else ``None``."""

    component: Component
    """What the part is: ``text`` for words and numbers, ``mark`` for a printed symbol,
    ``prompt``, ``value`` or ``options`` for a form field's texts, ``checked`` for the
    state of a checkbox or radio button, ``figure`` for a picture, or ``figure_link``
    for a picture's link to the table cell that holds it."""

    end: int | None = None
    """The offset just after the part's last character in the place's printed text;
    ``None`` for a part that is not text."""

    start: int | None = None
    """The offset of the part's first character in the place's printed text, from 0;
    ``None`` for a part that is not text."""


class Destination(_Output):
    """The mapping decision for one piece of an unplaced unit."""

    page_index: int
    """The page the piece is on (0-based)."""

    path: str | None
    """The domain schema path its entry in the notes gives, or ``None`` when it has no
    entry or the entry leaves it out."""

    reason: str | None
    """Why the piece is left out or has no place, when a reason is known."""

    status: PlacementOutcome
    """Whether the notes place the piece, leave it out, give it no place or name a path
    that is not in the domain schema."""


class CoveragePlace(CoverageComponent):
    """One part of a place that no value in ``domain.json`` accounts for.

    A place has one entry for each part that is missing.
    """

    destinations: list[Destination]
    """Each piece's route when placement failed or the pieces disagree."""

    entry_reason: str | None
    """For a place left out, the reason its entry in the notes gives; else ``None``."""

    path: str | None
    """The domain schema path its entry in the notes gives; ``None`` for a place left
    out or not placed."""

    reason: UncitedReason
    """Why the part is missing. ``left_out``: the notes leave the place out.
    ``not_placed``: no entry of the notes places it, or its pieces lead to different
    places. ``unknown_path``: its entry names no node of the domain schema.
    ``uncited``: it was sent to be filled and no value covers any part of the place.
    ``partly_cited``: it was sent to be filled and values cover other parts of the
    place."""

    text: str
    """The place's whole printed text."""

    window: str | None
    """The window a place was sent in to be filled; ``None`` for a place left out, not
    placed or with an unknown path."""


class CoverageSection(_Output):
    """The listed places of one section, or of the text before the first heading."""

    heading_path: list[str]
    """The printed headings from the top level of the outline down to the section;
    empty for the text before the first heading."""

    places: list[CoveragePlace]
    """The parts of the section's places that no value accounts for, in reading
    order."""

    unit: str | None
    """The ID of the section's heading unit; ``None`` for the text before the first
    heading."""


class CoverageSupport(CoverageComponent):
    """A value or record in ``domain.json`` that accounts for one part of a place."""

    basis: Literal["copy", "quote", "value", "record"]
    """How the part is accounted for. ``copy``: the value copies the place's whole text.
    ``quote``: the value quotes these characters. ``value``: the answer names the place
    as the value's source. ``record``: the value was matched to a place its record
    cites."""

    pointer: str
    """The JSON Pointer of the value or record in ``domain.json``'s ``value``."""


class MergeConflict(_Output):
    """A field that two or more answers gave different values."""

    object: str
    """The ID of the object holding the field, as ``domain.json``'s ``objects``
    give it."""

    pointer: str
    """The JSON Pointer of the field in ``domain.json``'s ``value``."""

    property: str | None
    """The field's property name; ``None`` when the conflict is about the root."""

    values: list[ConflictValue]
    """Each value given, the kept one first."""


class VerbatimRetry(_Output):
    """An answer sent back because a verbatim string differed from its cited text."""

    agent: ProjectionAgent
    """Whose answer was sent back: the projector's, or the verifier's correction."""

    attempt: int
    """Which of the agent's answers for the window it was, from 1."""

    failures: list[CheckFailure]
    """The ``verbatim`` check's problems with the answer."""

    window: str
    """The window the answer was for."""


class DomainCoverageFile(_Output):
    """The contents of ``domain_coverage.json``.

    The report compares the values in ``domain.json`` with the reading flow of
    ``document.json``. ``support`` lists the parts that a value accounts for, and
    ``sections`` the parts that none does. It does not compare either file with the
    PDF, so text that page extraction left out is not listed.
    """

    conflicts: list[MergeConflict]
    """Each field that answers gave different values, as the ``values_differ``
    review issues name them."""

    domain_fingerprint: str
    """The ``fingerprint`` of the ``domain.json`` this report describes."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    sections: list[CoverageSection]
    """Each section with parts that no value accounts for, in reading order, then the
    text before the first heading."""

    support: list[CoverageSupport]
    """Each part of the reading flow that a value or record in ``domain.json`` accounts
    for."""

    verbatim_retries: list[VerbatimRetry]
    """Each answer sent back because a verbatim string differed from its cited text,
    in window order."""


class ProjectionSettings(_Output):
    """The projection settings its answers depend on."""

    check_retries: int
    """How many times a model could answer again after failing the checks."""

    effort: Effort
    """How hard the model thought before answering."""

    max_output_tokens: int
    """The most tokens one model answer could contain, thinking included."""


class DomainInputs(_Output):
    """What ``domain.json`` depends on, which its fingerprint covers."""

    document_sha256: str
    """``sha256:`` and the hex digest of ``document.json``'s bytes."""

    instructions: str | None
    """The user's projection instructions, including when no window was sent."""

    model: str
    """The effective projection model in provider:model-id form."""

    notes_fingerprint: str
    """The ``fingerprint`` of the ``schema_notes.json`` filled."""

    prompt_version: int
    """The version of projection's prompts."""

    settings: ProjectionSettings
    """The settings used to cut windows and prepare each request."""

    windows: list[str]
    """The fingerprint of each window's answer file, in window order."""


class DomainObject(_Output):
    """An object in ``domain.json``'s ``value``, with its identity and citations."""

    citations: list[Citation]
    """The places the object's content came from, in reading order: its own, those of
    its verbatim strings, or, when it has none, those of the objects inside it."""

    id: str
    """The key path as compact Unicode JSON with sorted keys. The root has ID
    ``[]``. A grade might have ID ``["grades",{"grade":"Grade 3"}]``."""

    key_path: list[str | ItemSegment]
    """Literal property names and one segment per array item from the root.

    An item's base holds its normalized key fields, its earliest identifying
    or own place as ``{"$place": place}``, or its zero-based final index as
    ``{"$index": index}``. Repeated bases include a one-based ``$n`` in
    final order. If that would overwrite a field or match another base, each
    occurrence uses ``[base, ordinal]`` as one segment instead.
    """

    pointer: str
    """The JSON Pointer of the object in ``value``, ``""`` for the root."""

    schema_path: str | None
    """The JSON Pointer of the object's domain schema node, after following ``$ref``,
    such as ``""`` for the root, or ``None`` when no object node of the schema
    describes it."""


class DomainString(_Output):
    """A verbatim string in ``domain.json``'s ``value``, with its citations and styles.

    Its runs are offsets into the string at its ``pointer``.
    """

    citations: list[Citation]
    """The places whose printed text the string copies, in reading order."""

    fill: str | None
    """The innermost common cell's fill, or the common box's fill as
    ``#rrggbb`` when its cited pieces agree. Absent or ambiguous fills are null."""

    plain: str | None
    """The plain version of the copied text, as ``document.json`` holds it, when the
    string copies a whole text; else ``None``."""

    plain_styles: list[StyleRun]
    """The runs of ``plain``, as ``document.json`` holds them; empty when ``plain`` is
    ``None`` or has no style."""

    pointer: str
    """The JSON Pointer of the string in ``value``."""

    styles: list[StyleRun]
    """The string's runs. A copy takes them from its place's texts, and a quote from the
    printed characters it matches. Empty when it has no style or a quote matches
    none."""

    translation: str | None
    """The translation of the copied text, as ``document.json`` holds it, when the
    string copies a whole text; else ``None``."""

    translation_plain: str | None
    """The plain version of that translation, as ``document.json`` holds it, when the
    string copies a whole text; else ``None``."""

    translation_plain_styles: list[StyleRun]
    """The runs of ``translation_plain``, as ``document.json`` holds them; empty when it
    is ``None`` or has no style."""

    translation_styles: list[StyleRun]
    """The runs of ``translation``, as ``document.json`` holds them; empty when it is
    ``None`` or has no style."""

    whole: bool
    """Whether the string copies the whole printed text of one place."""


class DomainFile(_Output):
    """The contents of ``domain.json``.

    ``value`` is the domain schema filled with the document's content, each required
    property no answer gave holding the empty value its schema allows. Each part of it
    that does not fit the schema is a ``domain_invalid`` review issue. Beside it,
    ``objects`` and ``strings`` give each object's identity and citations and each
    verbatim string's citations, by JSON Pointer into ``value``.
    """

    answers: list[AnswerRecord]
    """The answer for each window, in window order: its file, checks and the
    verifier's outcome."""

    domain_schema: dict[str, JsonValue]
    """The domain schema filled, as ``schema_notes.json`` holds it."""

    fingerprint: str
    """``sha256:`` fingerprint of ``inputs``."""

    inputs: DomainInputs
    """What ``domain.json`` depends on."""

    issues: list[ReviewIssue]
    """Projection's review issues: each check a kept answer still fails, each problem
    the verifier found whose correction was not kept, each kept answer that cites
    none of its window's units, each field that answers gave different values, each
    part of ``value`` that fails validation, and each section whose content ``value``
    cites in part or not at all."""

    objects: list[DomainObject]
    """Each object in ``value``, in pre-order."""

    projected_at: datetime
    """When ``domain.json`` was written (UTC)."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_source: Literal["proposed", "edited", "user"]
    """Where the domain schema came from, as ``schema_notes.json`` gives it."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    strings: list[DomainString]
    """Each verbatim string in ``value``, in pre-order."""

    translation_language: str | None
    """The language of the translations in ``strings``, as a BCP-47 tag;
    ``None`` when ``document.json`` holds no translations."""

    value: JsonValue
    """The domain schema filled with the document's content; ``None`` when no answer
    fills anything."""

    verified: bool
    """Whether the verifier reviewed every window's answer."""


class SentBackAnswer(_Output):
    """An answer that failed a check and was sent back for another try."""

    agent: ProjectionAgent
    """Whose answer it was: the projector's, or the verifier's correction."""

    attempt: int
    """Which of the agent's answers for the window it was, from 1."""

    failures: dict[ProjectionCheckName, list[CheckFailure]]
    """The problems that sent the answer back, by check."""


class WindowAnswer(_Output):
    """The domain schema's root object, filled with one window's content."""

    value: JsonValue
    """The root object in the answer form, filled from the window, each unit's content
    at the schema node its line gives, inside the records it belongs to; null when
    nothing in the window fills the schema."""


class WindowInputs(_Output):
    """What a window's answer depends on, which its fingerprint covers."""

    answer_form_sha256: str
    """``sha256:`` and the hex digest of the answer form's JSON with its keys sorted,
    no spaces, and characters outside ASCII kept."""

    instructions: str | None
    """``advanced.projection.instructions``."""

    model: str
    """The projection model, as ``<provider>:<model-id>``."""

    prompt_version: int
    """The version of projection's prompts."""

    settings: ProjectionSettings
    """The projection settings the answer depends on."""

    styles: bool
    """Whether the window's lines gave styles and fills and the instructions spoke of
    them, as ``document.json`` records the ``styles`` setting."""

    text_sha256: str
    """Digest of the full window message including its ID, cut and context."""


class WindowVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on a window's answer."""

    corrected: WindowAnswer | None
    """The whole answer again with every problem fixed; null when the answer passed or
    cannot be corrected."""


class WindowAnswerFile(_Output):
    """The contents of ``projection/window-<16 hex digits>.json``."""

    answer: WindowAnswer
    """The model's accepted answer."""

    answered_at: datetime
    """When the answer was accepted (UTC)."""

    attempts: int
    """How many answers the model gave: 1 plus the retries used."""

    checks: list[ProjectionCheckResult]
    """The result of each check on the answer, in the order the checks run. An answer
    that still fails one is used and its failures are listed."""

    fingerprint: str
    """Fingerprint of the prepared projector request for this window."""

    inputs: WindowInputs
    """What the answer depends on."""

    kind: Literal["window"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    sent_back: list[SentBackAnswer]
    """Each answer sent back for another try, the projector's and then the
    verifier's corrections', in the order given."""

    verification: RejectedCorrection | AnswerVerification[WindowVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @field_validator("verification", mode="before")
    @classmethod
    def _correction_checks(cls, data: object) -> object:
        """Read the check results of the verifier's correction as projection's.

        Two steps can have checks of the same name, such as ``verbatim``, so a check
        result read from a file fits more than one class.

        Parameters
        ----------
        data
            The review as given.

        Returns
        -------
        object
            The contents, with each check result the correction still failed as a
            `ProjectionCheckResult`.
        """

        # Keep the timestamp in JSON mode during strict validation of a file.
        return window_review({"verification": data})["verification"]

    @property
    def kept(self) -> WindowAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if (
            verification is None
            or isinstance(verification, RejectedCorrection)
            or not verification.correction_applied
        ):
            return self.answer
        return verification.verdict.corrected or self.answer

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List the projector's answer and then its review."""

        model = self.inputs.model
        filled = RecordedOutcome(
            accepts=_sent_window,
            answer=self.answer,
            attempts=self.attempts,
            context=self._retries("projector"),
            decoder_sha256=window_decoder(model, streamed=True, verifier=False),
            inputs=origin.request(
                agent="projector", inputs=self.inputs, step="projection"
            ),
            key=origin.fingerprint,
            name=origin.name,
            schema=WindowAnswer.model_json_schema(),
            suffix="",
        )
        review = self.verification
        if review is None:
            return [filled]
        rejected = isinstance(review, RejectedCorrection)
        return [
            filled,
            replace(
                filled.reviewed(
                    answer=review.submission() if rejected else review.verdict,
                    attempts=review.attempts,
                ),
                context=self._retries("verifier"),
                decoder_sha256=window_decoder(model, streamed=True, verifier=True),
                # A correction that can't be read is kept only when no retry is left.
                final=rejected,
                key=None,
                name="projection/window",
                schema=WindowVerifierVerdict.model_json_schema(),
            ),
        ]

    def _retries(self, agent: ProjectionAgent) -> list[object]:
        """Keep the retry history with the role that incurred it.

        A replacement can still give the reviewer an identical submission.
        """

        return [
            self.inputs.prompt_version,
            [item for item in self.sent_back if item.agent == agent],
        ]


recorded_outcomes.register(WindowAnswerFile, WindowAnswerFile._outcomes)


def decoder_sha256(*, stream_version: int | None, verifier: bool) -> str:
    """Identify the rules that read a projection answer.

    Parameters
    ----------
    stream_version
        The version of the rules for a streamed OpenAI answer, if they apply.
    verifier
        Whether the answer is a verifier's verdict.

    Returns
    -------
    str
        The digest, which changes when the rules do.
    """

    rules = {
        "finite_limit": str(JSON_DECIMAL_LIMIT),
        "integer_digits": sys.get_int_max_str_digits(),
        "projection_decoder_version": PROJECTION_DECODER_VERSION,
    }
    if stream_version is not None:
        rules["openai_stream_version"] = stream_version
    if verifier:
        rules["projection_verdict_version"] = PROJECTION_VERDICT_VERSION
    return fingerprint(rules)


def window_decoder(model: str, *, streamed: bool, verifier: bool) -> str:
    """Identify the rules that read one model's projection answers.

    Parameters
    ----------
    model
        The model, such as ``openai:gpt-5.2``.
    streamed
        Whether the answer arrived as a stream.
    verifier
        Whether the answer is a verifier's verdict.

    Returns
    -------
    str
        The digest from `decoder_sha256`.
    """

    version = (
        OPENAI_STREAM_VERSION
        if streamed and parse_model(model).provider == "openai"
        else None
    )
    return decoder_sha256(stream_version=version, verifier=verifier)
