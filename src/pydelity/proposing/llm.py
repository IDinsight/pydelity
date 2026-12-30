"""Asking the model for the domain schema, or for the document's place in one.

The proposal request carries the whole PDF, attached as the survey attaches it, then
one text part: ``Domain schema proposal.`` and the evidence pack. The mapping request,
for a schema the user gave or edited, carries the PDF, then ``Domain schema
mapping.``, the evidence pack and the schema. Each ends with a cache point, so retries
read all of it from the provider's prompt cache. Both go through assembly's
`run_with_pdf_or_text` with the domain schema's model and settings, so they stream,
their errors are the domain schema's, and their text form, with the same text and no
PDF, goes instead when the request with the PDF is too long for the model's context
window.

A verifier request carries the PDF and the text part of the answer's request, then the
answer with the checks it still fails, and a cache point, or the same with no PDF in
its text form. Its correction is used only
when it passes every check of the answer's kind; a proposal's corrected schema must
also hold no ``NaN`` or infinity, which JSON cannot hold.
"""

# Standard Library
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

# Third Party Library
from pydantic import JsonValue
from pydantic_ai import Agent
from pydantic_ai.messages import CachePoint

# Package Library
from pydelity.assembling.agents import create_verifier_agent
from pydelity.assembling.llm import StepModel, run_with_pdf_or_text
from pydelity.assembling.prompts import review_text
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
from pydelity.pipeline import current as publication
from pydelity.proposing.agents import (
    SCHEMA_LABEL,
    create_mapper_agent,
    create_proposer_agent,
)
from pydelity.proposing.prompts import (
    EvidencePack,
    mapping_request,
    proposal_request,
    verifier_instructions,
)
from pydelity.proposing.schemas import (
    MappingAnswer,
    MappingVerifierVerdict,
    ProposalAnswer,
    ProposalInputs,
    ProposalVerifierVerdict,
)
from pydelity.proposing.validators import (
    check_results,
    run_mapping_checks,
    run_proposal_checks,
)
from pydelity.providers.ledger_model import _document_prompt, _prepared
from pydelity.providers.profiles import PdfTransport, _AnswerFormat, parse_model
from pydelity.review import CheckFailure, SchemaCheckName
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.fingerprints import _RequestInputs, canonical_json
from pydelity.utils.pdf import PdfInfo

# The names of the domain schema's agents that map the document to a given schema,
# propose a schema and review an answer, in the ledger and in errors.
MAPPER = "mapper"
PROPOSER = "proposer"
VERIFIER = "verifier"


@dataclass(frozen=True)
class _SchemaRequest:
    """Recreate a producer or reviewer request from the printed document."""

    inputs: ProposalInputs
    pack: EvidencePack
    schema: Mapping[str, JsonValue] | None

    def _prompt(self, *, as_text: bool, review: str | None) -> str:
        """Apply the model's local message and answer format rules."""

        inputs = self.inputs
        if inputs.pdf_sha256 is None:
            raise ValueError("Missing document digest.")
        system, texts = _schema_messages(
            as_text=as_text,
            instructions=inputs.instructions,
            pack=self.pack,
            review=review,
            schema=self.schema,
        )
        proposal = self.schema is None
        if review is None:
            agent = PROPOSER if proposal else MAPPER
            output = ProposalAnswer if proposal else MappingAnswer
        else:
            agent = VERIFIER
            output = ProposalVerifierVerdict if proposal else MappingVerifierVerdict

        settings = inputs.settings
        choice = parse_model(inputs.model)
        identity = _RequestInputs(
            agent=agent,
            bounds=None,
            check_retries=settings.check_retries,
            model=inputs.model,
            page_index=None,
            pdf_sha256=inputs.pdf_sha256,
            recover_obscured=publication.authorized(),
            step="schema",
            target=None,
        )
        effective, message, parameters = _prepared(
            answer=_AnswerFormat(
                check_retries=settings.check_retries,
                instructions=system,
                output_type=output,
                strict=None,
            ),
            choice=choice,
            content=[*texts, CachePoint()],
            settings=choice._settings(
                effort=settings.effort,
                max_output_tokens=settings.max_output_tokens,
                step=identity.step,
            ),
        )
        return _document_prompt(
            attachment=None if as_text else inputs.pdf_sha256,
            inputs=identity,
            message=message,
            parameters=parameters,
            settings=effective,
        )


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


def _schema_messages(
    *,
    as_text: bool,
    instructions: str | None,
    pack: EvidencePack,
    review: str | None = None,
    schema: Mapping[str, JsonValue] | None = None,
) -> tuple[str, list[str]]:
    """Build the instructions and ordered text parts for a schema request.

    The verifier gets the producer's rules followed by the review instructions.
    The user's instructions appear once at the end for either agent.

    Parameters
    ----------
    as_text
        Whether the request uses the text form without the PDF.
    instructions
        The user's domain schema instructions, if any.
    pack
        The document's evidence pack.
    review
        The submitted answer and its check failures, for a verifier request.
    schema
        The schema to map the document to, or ``None`` for a proposal.

    Returns
    -------
    tuple[str, list[str]]
        The system instructions and the text parts that precede the cache point.
    """

    producer_instructions = instructions if review is None else None
    if schema is None:
        pair = proposal_request(
            as_text=as_text, instructions=producer_instructions, pack=pack
        )
    else:
        pair = mapping_request(
            as_text=as_text,
            instructions=producer_instructions,
            pack=pack,
            schema=schema,
        )

    if review is None:
        return pair.system_message, [pair.user_message]
    system = verifier_instructions(instructions=instructions, rules=pair.system_message)
    return system, [pair.user_message, review]


def _verification[VerdictT: MappingVerifierVerdict | ProposalVerifierVerdict](
    verdict: VerdictT,
    *,
    attempts: int,
    checks: Sequence[SchemaCheckResult],
    pdf_sha256: str | None,
    verification_type: type[PdfAnswerVerification[VerdictT]],
) -> PdfAnswerVerification[VerdictT]:
    """Record the verifier's review, using its correction when it passes every check.

    Parameters
    ----------
    verdict
        The verdict the verifier gave.
    attempts
        How many verdicts the verifier gave.
    checks
        Each check's result on the verdict's correction, empty when it has none.
    pdf_sha256
        The SHA-256 hex digest of the PDF the review's request carried, or ``None``
        for its text form.
    verification_type
        The review's model for the kind of answer reviewed.

    Returns
    -------
    PdfAnswerVerification[VerdictT]
        The review, with the checks a correction that is not used still fails.
    """

    applied = verdict.corrected is not None and all(check.passed for check in checks)
    return verification_type(
        attempts=attempts,
        correction_applied=applied,
        correction_failures=[]
        if applied
        else [check for check in checks if not check.passed],
        pdf_sha256=pdf_sha256,
        verdict=verdict,
    )


@dataclass(frozen=True)
class MappingResult:
    """The mapper's accepted answer.

    Attributes
    ----------
    answer
        The accepted answer.
    as_text
        Whether the request carried the document's text in place of the PDF.
    attempts
        How many answers the model gave: 1 plus the retries used.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        Each check's failures on the accepted answer, in the order the checks run,
        each with its ``left_because``.
    """

    answer: MappingAnswer
    as_text: bool
    attempts: int
    exhausted_strict: list[str]
    failures: dict[SchemaCheckName, list[CheckFailure]]


@dataclass(frozen=True)
class ProposalResult:
    """The proposer's accepted answer.

    Attributes
    ----------
    answer
        The accepted answer.
    as_text
        Whether the request carried the document's text in place of the PDF.
    attempts
        How many answers the model gave: 1 plus the retries used.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        Each check's failures on the accepted answer, in the order the checks run,
        each with its ``left_because``.
    """

    answer: ProposalAnswer
    as_text: bool
    attempts: int
    exhausted_strict: list[str]
    failures: dict[SchemaCheckName, list[CheckFailure]]


async def ask_mapper(  # noqa: PLR0913 - the request's parts and the PDF
    pack: EvidencePack,
    *,
    config: Config,
    document: DocumentFile,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    schema: Mapping[str, JsonValue],
) -> MappingResult:
    """Attach the PDF and ask the model to map the document to a schema, with checks.

    The PDF is attached as in `ask_proposer`, and the text form goes instead when
    the request with the PDF is too long for the model's context window.

    Parameters
    ----------
    pack
        The document's evidence pack.
    config
        The run's settings, for the upload and the output folder.
    document
        The contents of ``document.json``, which the answer's entries are checked
        against.
    model
        The domain schema's model and settings. Requests are recorded for the
        mapper, with no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.
    schema
        The schema the user gave or edited.

    Returns
    -------
    MappingResult
        The accepted answer, whether it came from the text form, the number of
        answers and the checks it still fails.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    SchemaError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, or the text form is too long for the
        model's context window too.
    """

    retry_rule: RetryRule[SchemaCheckName] = RetryRule()

    def request(as_text: bool) -> tuple[Agent[None, MappingAnswer], list[str]]:
        """Make the mapper's agent and text parts for one form of the request."""

        system, texts = _schema_messages(
            as_text=as_text,
            instructions=model.settings.instructions,
            pack=pack,
            schema=schema,
        )
        created = create_mapper_agent(
            check_retries=model.settings.check_retries,
            document=document,
            instructions=system,
            model=model.model.for_agent(agent=MAPPER),
            retry_rule=retry_rule,
            schema=schema,
        )
        return created, texts

    sent = await run_with_pdf_or_text(
        request,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        typical=TYPICAL_MAPPING_OUTPUT_TOKENS,
        where=f"{SCHEMA_LABEL}, {MAPPER}",
    )
    result = sent.result
    return MappingResult(
        answer=result.output,
        as_text=sent.as_text,
        attempts=result.usage.requests,
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


async def ask_proposer(  # noqa: PLR0913 - the request's parts and the PDF
    pack: EvidencePack,
    *,
    config: Config,
    document: DocumentFile,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> ProposalResult:
    """Attach the PDF and ask the model for the domain schema, with the checks enforced.

    The PDF's upload on the step's provider is reused or made, or the PDF goes inside
    the request when the upload fails. If the provider answers that it no longer has
    the uploaded file, the PDF is uploaded again once and the request starts over.
    When the request with the PDF is too long for the model's context window, its
    text form goes instead, with the same text and no PDF.

    Parameters
    ----------
    pack
        The document's evidence pack.
    config
        The run's settings, for the upload and the output folder.
    document
        The contents of ``document.json``, which the answer's entries are checked
        against.
    model
        The domain schema's model and settings. Requests are recorded for the
        proposer, with no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.

    Returns
    -------
    ProposalResult
        The accepted answer, whether it came from the text form, the number of
        answers and the checks it still fails.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    SchemaError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format and holds a schema JSON can hold, or the
        text form is too long for the model's context window too.
    """

    retry_rule: RetryRule[SchemaCheckName] = RetryRule()

    def request(as_text: bool) -> tuple[Agent[None, ProposalAnswer], list[str]]:
        """Make the proposer's agent and text parts for one form of the request."""

        system, texts = _schema_messages(
            as_text=as_text,
            instructions=model.settings.instructions,
            pack=pack,
        )
        created = create_proposer_agent(
            check_retries=model.settings.check_retries,
            document=document,
            instructions=system,
            model=model.model.for_agent(agent=PROPOSER),
            printed=pack.printed,
            retry_rule=retry_rule,
        )
        return created, texts

    sent = await run_with_pdf_or_text(
        request,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        typical=TYPICAL_PROPOSAL_OUTPUT_TOKENS,
        where=f"{SCHEMA_LABEL}, {PROPOSER}",
    )
    result = sent.result
    return ProposalResult(
        answer=result.output,
        as_text=sent.as_text,
        attempts=result.usage.requests,
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


async def verify_mapping(  # noqa: PLR0913 - the mapping's parts and the PDF
    pack: EvidencePack,
    *,
    answer: MappingAnswer,
    config: Config,
    document: DocumentFile,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    schema: Mapping[str, JsonValue],
) -> PdfAnswerVerification[MappingVerifierVerdict]:
    """Attach the PDF and ask the verifier to review a mapping, checks enforced.

    The PDF is attached as for the mapping's request, and the review's text form
    goes instead when the review with the PDF is too long for the model's context
    window.

    Parameters
    ----------
    pack
        The document's evidence pack.
    answer
        The mapper's accepted answer.
    config
        The run's settings, for the upload and the output folder.
    document
        The contents of ``document.json``.
    model
        The domain schema's model and settings. Requests are recorded for the
        verifier, with no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.
    schema
        The schema the user gave or edited.

    Returns
    -------
    PdfAnswerVerification[MappingVerifierVerdict]
        The review, with whether its correction is used and the PDF its request
        carried.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    SchemaError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format, or the text form is too long for the
        model's context window too.
    """

    def check_correction(
        verdict: MappingVerifierVerdict,
    ) -> dict[SchemaCheckName, list[CheckFailure]]:
        """Run the checks on the verdict's correction, if it has one."""

        corrected = verdict.corrected
        if corrected is None:
            return {}
        return run_mapping_checks(corrected, document=document, schema=schema)

    label = f"{SCHEMA_LABEL}, {VERIFIER}"
    retry_rule: RetryRule[SchemaCheckName] = RetryRule()

    def request(
        as_text: bool,
    ) -> tuple[Agent[None, MappingVerifierVerdict], list[str]]:
        """Make the verifier's agent and text parts for one form of the review."""

        failures = run_mapping_checks(answer=answer, document=document, schema=schema)
        system, texts = _schema_messages(
            as_text=as_text,
            instructions=model.settings.instructions,
            pack=pack,
            review=review_text(answer=answer, failures=failures),
            schema=schema,
        )
        created = create_verifier_agent(
            check_retries=model.settings.check_retries,
            correction_failures=check_correction,
            instructions=system,
            label=label,
            model=model.model.for_agent(agent=VERIFIER)._reviewing(answer),
            retry_rule=retry_rule,
            shown="the document",
            verdict_type=MappingVerifierVerdict,
        )
        return created, texts

    sent = await run_with_pdf_or_text(
        request,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        typical=TYPICAL_MAPPING_OUTPUT_TOKENS,
        where=label,
    )
    verdict, attempts = sent.result.output, sent.result.usage.requests
    return _verification(
        verdict,
        attempts=attempts,
        checks=check_results(
            {} if verdict.corrected is None else retry_rule.kept, attempts=attempts
        ),
        pdf_sha256=None if sent.as_text else pdf.sha256,
        verification_type=PdfAnswerVerification[MappingVerifierVerdict],
    )


async def verify_proposal(  # noqa: PLR0913 - the proposal's parts and the PDF
    pack: EvidencePack,
    *,
    answer: ProposalAnswer,
    config: Config,
    document: DocumentFile,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> PdfAnswerVerification[ProposalVerifierVerdict]:
    """Attach the PDF and ask the verifier to review a proposal, checks enforced.

    The PDF is attached as for the proposal's request, and the review's text form
    goes instead when the review with the PDF is too long for the model's context
    window.

    Parameters
    ----------
    pack
        The document's evidence pack.
    answer
        The proposer's accepted answer.
    config
        The run's settings, for the upload and the output folder.
    document
        The contents of ``document.json``.
    model
        The domain schema's model and settings. Requests are recorded for the
        verifier, with no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.

    Returns
    -------
    PdfAnswerVerification[ProposalVerifierVerdict]
        The review, with whether its correction is used and the PDF its request
        carried.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    SchemaError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format, or the text form is too long for the
        model's context window too.
    """

    def check_correction(
        verdict: ProposalVerifierVerdict,
    ) -> dict[SchemaCheckName, list[CheckFailure]]:
        """Run the checks on the verdict's correction, if it has one."""

        corrected = verdict.corrected
        if corrected is None:
            return {}
        return _correction_failures(corrected, document=document, printed=pack.printed)

    label = f"{SCHEMA_LABEL}, {VERIFIER}"
    retry_rule: RetryRule[SchemaCheckName] = RetryRule()

    def request(
        as_text: bool,
    ) -> tuple[Agent[None, ProposalVerifierVerdict], list[str]]:
        """Make the verifier's agent and text parts for one form of the review."""

        failures = run_proposal_checks(
            answer=answer, document=document, printed=pack.printed
        )
        system, texts = _schema_messages(
            as_text=as_text,
            instructions=model.settings.instructions,
            pack=pack,
            review=review_text(answer=answer, failures=failures),
        )
        created = create_verifier_agent(
            check_retries=model.settings.check_retries,
            correction_failures=check_correction,
            instructions=system,
            label=label,
            model=model.model.for_agent(agent=VERIFIER)._reviewing(answer),
            retry_rule=retry_rule,
            shown="the document",
            verdict_type=ProposalVerifierVerdict,
        )
        return created, texts

    sent = await run_with_pdf_or_text(
        request,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        typical=TYPICAL_PROPOSAL_OUTPUT_TOKENS,
        where=label,
    )
    verdict, attempts = sent.result.output, sent.result.usage.requests
    return _verification(
        verdict,
        attempts=attempts,
        checks=check_results(
            {} if verdict.corrected is None else retry_rule.kept, attempts=attempts
        ),
        pdf_sha256=None if sent.as_text else pdf.sha256,
        verification_type=PdfAnswerVerification[ProposalVerifierVerdict],
    )
