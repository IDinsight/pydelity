"""The domain schema's model answers, what they are made from, and its notes file.

Without a domain schema from the user, one request asks the model for a JSON Schema
for the document's content together with where the document's content goes in it
(`ProposalAnswer`). With a domain schema the user gave or edited, one request asks only
where the content goes (`MappingAnswer`). The answer gives three kinds of entry. Each
section of the document's outline, named by the ID of its heading unit, goes to a
schema node or is left out with a reason (`SectionAnswer`). The text before the first
heading, such as a cover, does the same (`BeforeFirstHeadingAnswer`). A unit or box
whose content fills a different place from its section is named by its ID and goes to
a schema node (`PartAnswer`). A schema node is named by its JSON Pointer, ``""`` for
the root. The schema is a JSON object, kept as the model gave it or as the file held
it, every annotation included.

Each accepted answer is saved in ``schema/`` as an answer file (`ProposalAnswerFile`
or `MappingAnswerFile`), with the verifier's review when the domain schema's verifier
is on. ``schema_notes.json`` (`SchemaNotesFile`) holds the schema in use, where it came
from, and the answer's entries.

Output models accept fields they do not know, so a file written by a newer pydelity
with the same major ``schema_version`` still loads.
"""

# Standard Library
from datetime import datetime
from typing import Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict, JsonValue

# Package Library
from pydelity.assembling.schemas import (
    AnswerRecord,
    AnswerVerdict,
    PdfAnswerVerification,
    SchemaCheckResult,
    document_outcomes,
)
from pydelity.providers.profiles import Effort
from pydelity.review import ReviewIssue
from pydelity.utils.fingerprints import FileOrigin, RecordedOutcome, recorded_outcomes


class _Output(BaseModel):
    """Base for the models stored in output files."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class BeforeFirstHeadingAnswer(_Output):
    """Where the text before the document's first heading goes in the domain schema.

    That text is every unit of the reading flow above the first heading, such as a
    cover or a masthead, or all the document's text when its outline has no
    sections.
    """

    path: str | None
    """The JSON Pointer of the schema node that the text fills, such as
    ``/properties/cover``, or ``""`` for the root; null when the text is left out."""

    reason: str | None
    """Why the text is left out of the schema; null when it goes to a schema node."""


class PartAnswer(_Output):
    """A unit or box whose content fills a different place from its section."""

    id: str
    """The ID of the unit or box in ``document.json``, such as ``u-p0004-002`` or
    ``c-p0022-c01``."""

    path: str
    """The JSON Pointer of the schema node that the unit's or box's content fills."""


class SectionAnswer(_Output):
    """Where one section of the document's outline goes in the domain schema."""

    path: str | None
    """The JSON Pointer of the schema node that the section's content fills, such as
    ``/properties/grades/items``, or ``""`` for the root; null when the section is
    left out."""

    reason: str | None
    """Why the section is left out of the schema; null when it goes to a schema
    node."""

    unit: str
    """The ID of the section's heading unit, as the outline lists it."""


class MappingAnswer(_Output):
    """Where the document's content goes in a given domain schema."""

    before_first_heading: BeforeFirstHeadingAnswer | None
    """Where the text before the first heading goes; null when the document has no
    such text."""

    parts: list[PartAnswer]
    """Each unit or box whose content fills a different place from its section, or
    from the text before the first heading, once."""

    sections: list[SectionAnswer]
    """Each section of the outline once, with the node of the given schema it goes to
    or the reason it is left out."""


class ProposalAnswer(_Output):
    """A domain schema for the document's content, and where the content goes in it."""

    # The schema comes first, so that the model writes it before the entries that
    # point into it.
    domain_schema: dict[str, JsonValue]
    """The JSON Schema for the document's content, as a JSON object."""

    before_first_heading: BeforeFirstHeadingAnswer | None
    """Where the text before the first heading goes; null when the document has no
    such text."""

    parts: list[PartAnswer]
    """Each unit or box whose content fills a different place from its section, or
    from the text before the first heading, once."""

    sections: list[SectionAnswer]
    """Each section of the outline once, with the node of ``domain_schema`` it goes
    to or the reason it is left out."""


class MappingVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on where the content goes in a given domain schema."""

    corrected: MappingAnswer | None
    """Every entry again with every problem fixed; null when the answer passed or
    cannot be corrected."""


class ProposalVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on a proposed domain schema and its entries."""

    corrected: ProposalAnswer | None
    """The whole schema and every entry again with every problem fixed; null when the
    answer passed or cannot be corrected."""


class SchemaSettings(_Output):
    """The domain schema settings its answers depend on."""

    check_retries: int
    """How many times a model could answer again after failing the checks."""

    effort: Effort
    """How hard the model thought before answering."""

    max_output_tokens: int
    """The most tokens one model answer could contain, thinking included."""


class ProposalInputs(_Output):
    """What a proposed domain schema depends on, which its fingerprint covers."""

    evidence_sha256: str
    """``sha256:`` and the hex digest of the evidence pack, the text sent with the
    PDF or alone in the text form, made from the part of ``document.json`` the
    request reads."""

    instructions: str | None
    """``advanced.schema.instructions``."""

    model: str
    """The domain schema model, as ``<provider>:<model-id>``."""

    pdf_sha256: str | None
    """The SHA-256 hex digest of the PDF the request carried, or null for the text
    form, which carries the document's text in place of the PDF."""

    prompt_version: int
    """The version of the domain schema's prompts."""

    settings: SchemaSettings
    """The domain schema settings the answer depends on."""

    styles: bool
    """Whether the evidence pack gave styles and fills and the instructions spoke of
    them, as ``document.json`` records the ``styles`` setting."""


class MappingInputs(ProposalInputs):
    """What a mapping of the document to a given domain schema depends on.

    Its fingerprint covers the schema too.
    """

    schema_sha256: str
    """``sha256:`` and the hex digest of the schema's JSON with its keys sorted, no
    spaces, and characters outside ASCII kept."""


class MappingAnswerFile(_Output):
    """The contents of ``schema/mapping-<16 hex digits>.json``."""

    answer: MappingAnswer
    """The model's accepted answer."""

    answered_at: datetime
    """When the answer was accepted (UTC)."""

    attempts: int
    """How many answers the model gave: 1 plus the retries used."""

    checks: list[SchemaCheckResult]
    """The result of each check on the answer, in the order the checks run. An answer
    that still fails one is used and its failures are listed."""

    fingerprint: str
    """Fingerprint of the prepared PDF or text request."""

    inputs: MappingInputs
    """What the answer depends on."""

    kind: Literal["mapping"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: PdfAnswerVerification[MappingVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @property
    def kept(self) -> MappingAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List the mapper's answer and then its review."""

        return document_outcomes(self, agent="mapper", origin=origin, step="schema")


recorded_outcomes.register(MappingAnswerFile, MappingAnswerFile._outcomes)


class ProposalAnswerFile(_Output):
    """The contents of ``schema/proposal-<16 hex digits>.json``."""

    answer: ProposalAnswer
    """The model's accepted answer."""

    answered_at: datetime
    """When the answer was accepted (UTC)."""

    attempts: int
    """How many answers the model gave: 1 plus the retries used."""

    checks: list[SchemaCheckResult]
    """The result of each check on the answer, in the order the checks run. An answer
    that still fails one is used and its failures are listed."""

    fingerprint: str
    """Fingerprint of the prepared PDF or text request."""

    inputs: ProposalInputs
    """What the answer depends on."""

    kind: Literal["proposal"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: PdfAnswerVerification[ProposalVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @property
    def kept(self) -> ProposalAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List the proposer's answer and then its review."""

        return document_outcomes(self, agent="proposer", origin=origin, step="schema")


recorded_outcomes.register(ProposalAnswerFile, ProposalAnswerFile._outcomes)


class PartNote(_Output):
    """A unit or box whose content fills a different place from its section."""

    heading_path: list[str] | None
    """The printed headings of the section the unit or box sits in, from the top
    level of the outline down. A unit's is its ``section_path_text``. A box's comes
    from the first unit of the reading flow it holds. When that unit is a section's
    heading, the box sits in that section, and the path ends with the heading. It is
    empty only for a unit or box before the first heading, and null for a box that
    holds no unit of the reading flow or an ID that names nothing."""

    id: str
    """The ID of the unit or box in ``document.json``."""

    pages: list[int]
    """The pages the unit or box is on (0-based), in order; empty for an ID that
    names nothing."""

    path: str
    """The JSON Pointer of the schema node that the unit's or box's content fills,
    ``""`` for the root."""


class SectionNote(_Output):
    """One section of the document's outline and where it goes in the domain schema."""

    heading_path: list[str]
    """The printed headings from the top level of the outline down to this section, a
    heading with no text giving its label; empty for an ID that is no section of the
    outline."""

    path: str | None
    """The JSON Pointer of the schema node that the section's content fills, such as
    ``/properties/grades/items``, or ``""`` for the root; ``None`` when the section
    is left out."""

    reason: str | None
    """Why the section is left out of the schema; ``None`` when it goes to a schema
    node."""

    unit: str
    """The ID of the section's heading unit in ``document.json``."""


class SchemaNotesFile(_Output):
    """The contents of ``schema_notes.json``.

    It holds the domain schema in use, and where the document's content goes in it.
    A schema node is named by its JSON Pointer, ``""`` for the root.

    A section's heading goes with its section. Other units use their own entry
    in ``parts`` when present. Otherwise each piece uses the nearest mapped box
    on its page. A complete path without a mapped box uses the unit's section
    or ``before_first_heading``. Furniture outside the reading flow can use only
    an entry for itself or a box. All pieces must agree on one destination.
    """

    answer: AnswerRecord | None
    """The answer the notes come from: its file, kind, checks and the verifier's
    outcome. ``None`` when no request was needed, for a schema the user gave or edited
    and a document with no outline sections and no units in its reading flow."""

    before_first_heading: BeforeFirstHeadingAnswer | None
    """Where the text before the first heading goes, with a schema node or a reason,
    as the answer used gives it; ``None`` when the answer gives none."""

    checks: list[SchemaCheckResult]
    """The result of each check on the answer used, in the order the checks run. The
    failures a kept answer still has are in ``issues``."""

    domain_schema: dict[str, JsonValue]
    """The domain schema the entries map, as proposed or as read from its file, every
    annotation kept."""

    fingerprint: str
    """``sha256:`` fingerprint of ``inputs``."""

    inputs: MappingInputs | ProposalInputs
    """What the notes depend on: a proposal's inputs, or a mapping's, which add the
    schema's hash."""

    issues: list[ReviewIssue]
    """The domain schema's review issues."""

    parts: list[PartNote]
    """Each unit or box the answer used gives a place of its own, in its order."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_file: str
    """Where the domain schema is: ``schema_proposed.json`` for a proposed or edited
    schema, or the absolute path of the file the user gave."""

    schema_source: Literal["proposed", "edited", "user"]
    """Where the domain schema came from: ``proposed`` by the model, ``edited`` by the
    user in ``schema_proposed.json``, or given by the ``user`` with the ``schema``
    setting."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    sections: list[SectionNote]
    """Each section the answer gives, in its order, with the schema node it goes to or
    the reason it is left out."""

    verified: bool
    """Whether the verifier reviewed the answer used."""
