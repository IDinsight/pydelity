"""Asking the model for the domain schema, or for the document's place in one.

The proposal request carries the whole PDF, attached as the survey attaches it, then
one text part: ``Domain schema proposal.`` and the evidence pack. The mapping request,
for a schema the user gave or edited, carries the PDF, then ``Domain schema
mapping.``, the evidence pack and the schema. Each ends with a cache point, so retries
read all of it from the provider's prompt cache. Both go through assembly's
`ask_document` with the domain schema's model and settings, so they stream, their
errors are the domain schema's, and their text form, with the same text and no PDF,
goes instead when the request with the PDF is too long for the model's context window.

A verifier request carries the PDF and the text part of the answer's request, then the
answer with the checks it still fails, and a cache point, or the same with no PDF in
its text form. Its correction is used only
when it passes every check of the answer's kind; a proposal's corrected schema must
also hold no ``NaN`` or infinity, which JSON cannot hold.
"""

# Standard Library
from abc import abstractmethod
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from typing import ClassVar

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.llm import (
    Accepted,
    DocumentRequest,
    StepModel,
    ask_document,
)
from pydelity.assembling.schemas import (
    DocumentFile,
    PdfAnswerVerification,
    SchemaCheckResult,
)
from pydelity.config.schemas import Config
from pydelity.costs.budget import (
    TYPICAL_MAPPING_OUTPUT_TOKENS,
    TYPICAL_PROPOSAL_OUTPUT_TOKENS,
)
from pydelity.proposing.agents import SCHEMA_LABEL, create_schema_agent
from pydelity.proposing.prompts import (
    EvidencePack,
    mapping_request,
    proposal_request,
    verifier_instructions,
)
from pydelity.proposing.schemas import (
    MappingAnswer,
    MappingAnswerFile,
    MappingVerifierVerdict,
    ProposalAnswer,
    ProposalAnswerFile,
    ProposalInputs,
    ProposalVerifierVerdict,
)
from pydelity.proposing.validators import (
    check_results,
    run_mapping_checks,
    run_proposal_checks,
)
from pydelity.providers.profiles import PdfTransport
from pydelity.review import CheckFailure, SchemaCheckName
from pydelity.schema_versions import SCHEMA_ANSWER_SCHEMA_VERSION
from pydelity.utils.fingerprints import canonical_json
from pydelity.utils.pdf import PdfInfo
from pydelity.utils.prompts import PromptPair

# The names of the domain schema's agents that map the document to a given schema,
# propose a schema and review an answer, in the ledger and in errors.
MAPPER = "mapper"
PROPOSER = "proposer"
VERIFIER = "verifier"


def _correction_failures(
    corrected: ProposalAnswer, *, document: DocumentFile, printed: Sequence[str]
) -> dict[SchemaCheckName, list[CheckFailure]]:
    """Run every check on a proposal's correction, and refuse a schema JSON cannot hold.

    Parameters
    ----------
    corrected
        The verifier's corrected proposal.
    document
        The contents of ``document.json``.
    printed
        Every printed text of the evidence pack.

    Returns
    -------
    dict[SchemaCheckName, list[CheckFailure]]
        Each check's failures, with one more ``keywords`` failure when the schema
        holds ``NaN`` or an infinity.
    """

    failures = run_proposal_checks(corrected, document=document, printed=printed)
    try:
        canonical_json(corrected.domain_schema)
    except ValueError:
        failures["keywords"] = [
            *failures["keywords"],
            CheckFailure(
                details={"path": ""},
                left_because=None,
                message="keywords: the schema holds NaN or an infinity, which JSON "
                "does not allow",
                page_index=None,
                strict=True,
            ),
        ]
    return failures


@dataclass(frozen=True)
class SchemaRequest(DocumentRequest):
    """A request of the domain schema, for a proposal or for a mapping.

    Attributes
    ----------
    document
        The document, as ``document.json`` holds it.
    inputs
        What the answer depends on when its request carries the PDF.
    pack
        The document's evidence pack.
    recover_obscured
        Whether the document was read with its covered content.
    """

    about = SCHEMA_LABEL
    file_type: ClassVar[type[MappingAnswerFile | ProposalAnswerFile]]
    noun = "schema answer"
    schema_version = SCHEMA_ANSWER_SCHEMA_VERSION
    step = "schema"

    document: DocumentFile
    inputs: ProposalInputs
    pack: EvidencePack
    recover_obscured: bool

    @abstractmethod
    def _prompts(self, *, as_text: bool, instructions: str | None) -> PromptPair:
        """Write one form of the request for its own agent."""

    def messages(self, *, as_text: bool, review: str | None) -> tuple[str, list[str]]:
        """Give the verifier the rules of the answer, then the review instructions.

        The user's instructions appear once, at the end, for either agent.
        """

        given = self.inputs.instructions
        if review is None:
            pair = self._prompts(as_text=as_text, instructions=given)
            return pair.system_message, [pair.user_message]
        pair = self._prompts(as_text=as_text, instructions=None)
        instructions = verifier_instructions(
            instructions=given, rules=pair.system_message
        )
        return instructions, [pair.user_message, review]

    @property
    def needed(self) -> bool:
        """Whether there is anything to ask. A proposal always has a schema to give."""

        return True

    @property
    def page_count(self) -> int:
        """How many pages the PDF has."""

        return self.document.page_count

    @property
    def pdf_sha256(self) -> str:
        """The PDF's digest."""

        return self.document.pdf_sha256

    def request_inputs(self, *, as_text: bool) -> ProposalInputs:
        """Leave only the PDF out of the text form, which carries the same text."""

        if as_text:
            return self.inputs.model_copy(update={"pdf_sha256": None})
        return self.inputs

    def results(
        self, failures: Mapping[SchemaCheckName, list[CheckFailure]], *, attempts: int
    ) -> list[SchemaCheckResult]:
        """Record each check's result on the answer."""

        return check_results(failures, attempts=attempts)


@dataclass(frozen=True)
class MappingRequest(SchemaRequest):
    """The request to map the document to a schema the user gave or edited.

    Attributes
    ----------
    schema
        The schema.
    """

    agent = MAPPER
    answer_type = MappingAnswer
    file_type = MappingAnswerFile
    kind = "mapping"
    typical = TYPICAL_MAPPING_OUTPUT_TOKENS
    verdict_type = MappingVerifierVerdict
    verification_type = PdfAnswerVerification[MappingVerifierVerdict]

    schema: Mapping[str, JsonValue]

    def _prompts(self, *, as_text: bool, instructions: str | None) -> PromptPair:
        """Write one form of the request for the mapper."""

        return mapping_request(
            as_text=as_text,
            instructions=instructions,
            pack=self.pack,
            schema=self.schema,
        )

    def checks(
        self, answer: MappingAnswer, *, correction: bool = False
    ) -> dict[SchemaCheckName, list[CheckFailure]]:
        """Check a mapping against the document and the schema it fills."""

        return run_mapping_checks(answer, document=self.document, schema=self.schema)

    @property
    def needed(self) -> bool:
        """Whether the document has a section or a unit to place in the schema."""

        return bool(self.document.outline.nodes) or bool(self.document.units)


@dataclass(frozen=True)
class ProposalRequest(SchemaRequest):
    """The request to propose a schema for the printed document."""

    agent = PROPOSER
    answer_type = ProposalAnswer
    file_type = ProposalAnswerFile
    kind = "proposal"
    typical = TYPICAL_PROPOSAL_OUTPUT_TOKENS
    verdict_type = ProposalVerifierVerdict
    verification_type = PdfAnswerVerification[ProposalVerifierVerdict]

    def _prompts(self, *, as_text: bool, instructions: str | None) -> PromptPair:
        """Write one form of the request for the proposer."""

        return proposal_request(
            as_text=as_text, instructions=instructions, pack=self.pack
        )

    def checks(
        self, answer: ProposalAnswer, *, correction: bool = False
    ) -> dict[SchemaCheckName, list[CheckFailure]]:
        """Check a proposal against the document and its printed texts."""

        check = _correction_failures if correction else run_proposal_checks
        return check(answer, document=self.document, printed=self.pack.printed)


async def ask_mapper(
    request: MappingRequest,
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> Accepted[MappingAnswer, SchemaCheckName]:
    """Ask the model for a mapping, as `ask_document` asks about a document."""

    return await ask_document(
        request,
        config=config,
        create=partial(
            create_schema_agent, MappingAnswer, agent=MAPPER, checks=request.checks
        ),
        model=model,
        on_attached=on_attached,
        pdf=pdf,
    )


async def ask_proposer(
    request: ProposalRequest,
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> Accepted[ProposalAnswer, SchemaCheckName]:
    """Ask the model for a proposal, as `ask_document` asks about a document."""

    return await ask_document(
        request,
        config=config,
        create=partial(
            create_schema_agent, ProposalAnswer, agent=PROPOSER, checks=request.checks
        ),
        model=model,
        on_attached=on_attached,
        pdf=pdf,
    )
