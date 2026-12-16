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
(`DomainCoverageFile`) lists the document's content that nothing in ``domain.json``
cites, the answers sent back for a verbatim string, and the fields two answers gave
different values.

Output models accept fields they do not know, so a file written by a newer pydelity
with the same major ``schema_version`` still loads.
"""

# Standard Library
from datetime import datetime
from typing import Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict, JsonValue, model_validator

# Package Library
from pydelity.assembling.schemas import (
    AnswerRecord,
    AnswerVerdict,
    AnswerVerification,
    ProjectionCheckResult,
)
from pydelity.providers.profiles import Effort
from pydelity.review import CheckFailure, ProjectionCheckName, ReviewIssue
from pydelity.styles import StyleRun

# The model's role in one of projection's requests: the projector, which fills a
# window, or the verifier, which reviews the projector's answer.
type ProjectionAgent = Literal["projector", "verifier"]

# Why the coverage report lists a place: its entry in the notes leaves it out, no entry
# places it, its entry names no node of the domain schema, it was sent to be filled and
# nothing in ``domain.json`` cites it, or the values that cite it leave out one of its
# words.
type UncitedReason = Literal[
    "left_out", "not_placed", "unknown_path", "uncited", "partly_cited"
]


class _Output(BaseModel):
    """Base for the models stored in output files."""

    model_config = ConfigDict(use_attribute_docstrings=True)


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
    """The window whose answer gave the value."""


class CoveragePlace(_Output):
    """A place of the reading flow that ``domain.json`` cites only in part, or not."""

    entry_reason: str | None
    """For a place left out, the reason its entry in the notes gives; else ``None``."""

    pages: list[int]
    """The pages the place is printed on (0-based), in order."""

    path: str | None
    """For a place whose entry names no node of the domain schema, or a place sent to
    be filled that nothing cites or that is cited in part, the JSON Pointer its entry
    names; else ``None``."""

    place: str
    """The place, named as a citation names it, such as ``u-p0003-007/r2``."""

    reason: UncitedReason
    """Why the place is listed: ``left_out`` when its entry leaves it out,
    ``not_placed`` when no entry places it, ``unknown_path`` when its entry names no
    node of the domain schema, ``uncited`` when it was sent to be filled and nothing
    cites it, and ``partly_cited`` when values cite it but one of its words is in none
    of the strings and numbers that cite it, a place inside it or a place holding
    it."""

    text: str
    """The place's printed text."""

    window: str | None
    """For a place sent to be filled that nothing cites or that is cited in part, its
    window; else ``None``."""


class CoverageSection(_Output):
    """The listed places of one section, or of the text before the first heading."""

    heading_path: list[str]
    """The printed headings from the top level of the outline down to the section;
    empty for the text before the first heading."""

    places: list[CoveragePlace]
    """The section's places that nothing cites or that are cited in part, in reading
    order."""

    unit: str | None
    """The ID of the section's heading unit; ``None`` for the text before the first
    heading."""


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

    It lists, by section, the content of ``document.json``'s reading flow that nothing
    in ``domain.json`` cites or that it cites only in part, the answers sent back for a
    verbatim string, and the fields that answers gave different values. A place counts
    as cited when a copy or a quote cites it or a place that holds it, or when an
    object cites it or a place that holds it and it is not a table, a table row or a
    table cell. So a table's rows and cells count as cited only through a copy or a
    quote. A cited place is cited in part when one of its words is in none of the
    strings and numbers that cite it, a place inside it or a place holding it. Words
    are compared by their letters, marks and numbers only.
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
    """Each section with places that nothing cites or that are cited in part, in
    reading order, then the text before the first heading."""

    verbatim_retries: list[VerbatimRetry]
    """Each answer sent back because a verbatim string differed from its cited text,
    in window order."""


class DomainInputs(_Output):
    """What ``domain.json`` depends on, which its fingerprint covers."""

    document_sha256: str
    """``sha256:`` and the hex digest of ``document.json``'s bytes."""

    notes_fingerprint: str
    """The ``fingerprint`` of the ``schema_notes.json`` filled."""

    prompt_version: int
    """The version of projection's prompts."""

    windows: list[str]
    """The fingerprint of each window's answer file, in window order."""


class DomainObject(_Output):
    """An object in ``domain.json``'s ``value``, with its identity and citations."""

    citations: list[Citation]
    """The places the object's content came from, in reading order: its own, those of
    its verbatim strings, or, when it has none, those of the objects inside it."""

    id: str
    """The object's ID: its key path as JSON with sorted keys and no spaces, such as
    ``["grades",{"grade":"Grade 3"}]``; ``[]`` for the root."""

    key_path: list[str | dict[str, JsonValue]]
    """The path from the root to the object: each property name, and for an array
    item, its key fields and values, ``{"$place": <place>}`` for an item told apart by
    the places it cites, or ``{"$index": <n>}`` for an item that cites none."""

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
    """The fill, as ``#rrggbb``, of the innermost table cell or box that holds every
    place the string cites; ``None`` when that holder has no fill or no box holds them
    all."""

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


class ProjectionSettings(_Output):
    """The projection settings its answers depend on."""

    check_retries: int
    """How many times a model could answer again after failing the checks."""

    effort: Effort
    """How hard the model thought before answering."""

    max_output_tokens: int
    """The most tokens one model answer could contain, thinking included."""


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
    """``sha256:`` and the hex digest of the window's text as sent, its context
    included, from its printed text only."""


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
    """``sha256:`` fingerprint of ``inputs``; a matching file is reused."""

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

    verification: AnswerVerification[WindowVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @model_validator(mode="before")
    @classmethod
    def _correction_checks(cls, data: object) -> object:
        """Read the check results of the verifier's correction as projection's.

        Two steps can have checks of the same name, such as ``verbatim``, so a check
        result read from a file fits more than one class.

        Parameters
        ----------
        data
            The file's contents as given.

        Returns
        -------
        object
            The contents, with each check result the correction still failed as a
            `ProjectionCheckResult`.
        """

        if not isinstance(data, dict):
            return data
        verification = data.get("verification")
        if not isinstance(verification, dict):
            return data
        failures = verification.get("correction_failures")
        if not isinstance(failures, list):
            return data

        results = [
            ProjectionCheckResult.model_validate(result)
            if isinstance(result, dict)
            else result
            for result in failures
        ]
        return {
            **data,
            "verification": {**verification, "correction_failures": results},
        }

    @property
    def kept(self) -> WindowAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer
