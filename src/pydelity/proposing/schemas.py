"""The domain schema's model answers, what they are made from, and its notes file.

Without a domain schema from the user, one request asks the model for a JSON Schema
for the document's content together with where each section of the document's
outline goes in it (`ProposalAnswer`). With a domain schema the user gave or edited,
one request asks only where each section goes (`MappingAnswer`). A section is named by
the ID of its heading unit and goes to a schema node, named by its JSON Pointer, or is
left out with a reason (`SectionAnswer`). The schema is a JSON object, kept as the
model gave it or as the file held it, every annotation included.

Each accepted answer is saved in ``schema/`` as an answer file (`ProposalAnswerFile`
or `MappingAnswerFile`), with the verifier's review when the domain schema's verifier
is on. ``schema_notes.json`` (`SchemaNotesFile`) holds the schema in use, where it came
from, and each section with its schema node or reason.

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
    AnswerVerification,
    SchemaCheckResult,
)
from pydelity.providers.profiles import Effort
from pydelity.review import ReviewIssue


class _Output(BaseModel):
    """Base for the models stored in output files."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class SectionAnswer(_Output):
    """Where one section of the document's outline goes in the domain schema."""

    path: str | None
    """The JSON Pointer of the schema node that the section's content fills, such as
    ``/properties/grades/items``; null when the section is left out."""

    reason: str | None
    """Why the section is left out of the schema; null when it goes to a schema
    node."""

    unit: str
    """The ID of the section's heading unit, as the outline lists it."""


class MappingAnswer(_Output):
    """Where each section of the document's outline goes in a given domain schema."""

    sections: list[SectionAnswer]
    """Each section of the outline once, with the node of the given schema it goes to
    or the reason it is left out."""


class ProposalAnswer(_Output):
    """A domain schema for the document's content, and where each section goes in it."""

    domain_schema: dict[str, JsonValue]
    """The JSON Schema for the document's content, as a JSON object."""

    sections: list[SectionAnswer]
    """Each section of the outline once, with the node of ``domain_schema`` it goes
    to or the reason it is left out."""


class MappingVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on where each section goes in a given domain schema."""

    corrected: MappingAnswer | None
    """Every section again with every problem fixed; null when the answer passed or
    cannot be corrected."""


class ProposalVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on a proposed domain schema and its sections."""

    corrected: ProposalAnswer | None
    """The whole schema and every section again with every problem fixed; null when
    the answer passed or cannot be corrected."""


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
    """``sha256:`` and the hex digest of the text sent with the PDF, made from the
    part of ``document.json`` the request reads."""

    instructions: str | None
    """``advanced.schema.instructions``."""

    model: str
    """The domain schema model, as ``<provider>:<model-id>``."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    prompt_version: int
    """The version of the domain schema's prompts."""

    settings: SchemaSettings
    """The domain schema settings the answer depends on."""


class MappingInputs(ProposalInputs):
    """What a mapping of the outline to a given domain schema depends on.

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
    """``sha256:`` fingerprint of ``inputs``; a matching file is reused."""

    inputs: MappingInputs
    """What the answer depends on."""

    kind: Literal["mapping"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: AnswerVerification[MappingVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @property
    def kept(self) -> MappingAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer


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
    """``sha256:`` fingerprint of ``inputs``; a matching file is reused."""

    inputs: ProposalInputs
    """What the answer depends on."""

    kind: Literal["proposal"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: AnswerVerification[ProposalVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @property
    def kept(self) -> ProposalAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer


class SectionNote(_Output):
    """One section of the document's outline and where it goes in the domain schema."""

    heading_path: list[str]
    """The printed headings from the top level of the outline down to this section, a
    heading with no text giving its label; empty for an ID that is no section of the
    outline."""

    path: str | None
    """The JSON Pointer of the schema node that the section's content fills, such as
    ``/properties/grades/items``; ``None`` when the section is left out."""

    reason: str | None
    """Why the section is left out of the schema; ``None`` when it goes to a schema
    node."""

    unit: str
    """The ID of the section's heading unit in ``document.json``."""


class SchemaNotesFile(_Output):
    """The contents of ``schema_notes.json``.

    It holds the domain schema in use, and where each section of the document's outline
    goes in it.
    """

    answer: AnswerRecord | None
    """The answer the notes come from: its file, kind, checks and the verifier's
    outcome. ``None`` when no request was needed, for a schema the user gave or edited
    and an outline with no sections."""

    checks: list[SchemaCheckResult]
    """The result of each check on the answer used, in the order the checks run. The
    failures a kept answer still has are in ``issues``."""

    domain_schema: dict[str, JsonValue]
    """The domain schema the sections go to, as proposed or as read from its file,
    every annotation kept."""

    fingerprint: str
    """``sha256:`` fingerprint of ``inputs``."""

    inputs: MappingInputs | ProposalInputs
    """What the notes depend on: a proposal's inputs, or a mapping's, which add the
    schema's hash."""

    issues: list[ReviewIssue]
    """The domain schema's review issues."""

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
