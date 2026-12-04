"""Asking the model for the domain schema, or for the outline's place in one.

The proposal request carries the whole PDF, attached as the survey attaches it, then
one text part: ``Domain schema proposal.`` and the evidence pack. The mapping request,
for a schema the user gave or edited, carries the PDF, then ``Domain schema
mapping.``, the evidence pack and the schema. Each ends with a cache point, so retries
read all of it from the provider's prompt cache. Both go through assembly's
`run_with_pdf` with the domain schema's model and settings, so they stream, and their
errors are the domain schema's.
"""

# Standard Library
from collections.abc import Callable, Mapping
from dataclasses import dataclass

# Third Party Library
from pydantic import JsonValue

# Package Library
from pydelity.assembling.llm import StepModel, run_with_pdf
from pydelity.assembling.schemas import Outline
from pydelity.config.schemas import Config
from pydelity.proposing.agents import (
    SCHEMA_LABEL,
    create_mapper_agent,
    create_proposer_agent,
)
from pydelity.proposing.prompts import EvidencePack, mapping_request, proposal_request
from pydelity.proposing.schemas import MappingAnswer, ProposalAnswer
from pydelity.proposing.validators import run_mapping_checks, run_proposal_checks
from pydelity.providers.profiles import PdfTransport
from pydelity.review import CheckFailure, SchemaCheckName
from pydelity.utils.pdf import PdfInfo

# The names of the domain schema's agents that map the outline to a given schema and
# propose a schema, in the ledger and in errors.
MAPPER = "mapper"
PROPOSER = "proposer"


@dataclass(frozen=True)
class MappingResult:
    """The mapper's accepted answer.

    Attributes
    ----------
    answer
        The accepted answer.
    attempts
        How many answers the model gave: 1 plus the retries used.
    failures
        Each check's failures on the accepted answer, in the order the checks run.
    """

    answer: MappingAnswer
    attempts: int
    failures: dict[SchemaCheckName, list[CheckFailure]]


@dataclass(frozen=True)
class ProposalResult:
    """The proposer's accepted answer.

    Attributes
    ----------
    answer
        The accepted answer.
    attempts
        How many answers the model gave: 1 plus the retries used.
    failures
        Each check's failures on the accepted answer, in the order the checks run.
    """

    answer: ProposalAnswer
    attempts: int
    failures: dict[SchemaCheckName, list[CheckFailure]]


async def ask_mapper(  # noqa: PLR0913 - the request's parts and the PDF
    pack: EvidencePack,
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    outline: Outline,
    pdf: PdfInfo,
    schema: Mapping[str, JsonValue],
) -> MappingResult:
    """Attach the PDF and ask the model to map the outline to a schema, with checks.

    The PDF is attached as in `ask_proposer`.

    Parameters
    ----------
    pack
        The document's evidence pack.
    config
        The run's settings, for the upload and the output folder.
    model
        The domain schema's model and settings. Requests are recorded for the
        mapper, with no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    outline
        The outline of ``document.json``, which the answer's sections are checked
        against.
    pdf
        The PDF.
    schema
        The schema the user gave or edited.

    Returns
    -------
    MappingResult
        The accepted answer, the number of answers and the checks it still fails.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    SchemaError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format.
    """

    prompts = mapping_request(
        pack, instructions=model.settings.instructions, schema=schema
    )
    created = create_mapper_agent(
        check_retries=model.settings.check_retries,
        instructions=prompts.system_message,
        model=model.model.for_agent(agent=MAPPER),
        outline=outline,
        schema=schema,
    )
    result = await run_with_pdf(
        created,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        texts=[prompts.user_message],
        where=f"{SCHEMA_LABEL}, {MAPPER}",
    )
    return MappingResult(
        answer=result.output,
        attempts=result.usage.requests,
        failures=run_mapping_checks(result.output, outline=outline, schema=schema),
    )


async def ask_proposer(  # noqa: PLR0913 - the request's parts and the PDF
    pack: EvidencePack,
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    outline: Outline,
    pdf: PdfInfo,
) -> ProposalResult:
    """Attach the PDF and ask the model for the domain schema, with the checks enforced.

    The PDF's upload on the step's provider is reused or made, or the PDF goes inside
    the request when the upload fails. If the provider answers that it no longer has
    the uploaded file, the PDF is uploaded again once and the request starts over.

    Parameters
    ----------
    pack
        The document's evidence pack.
    config
        The run's settings, for the upload and the output folder.
    model
        The domain schema's model and settings. Requests are recorded for the
        proposer, with no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    outline
        The outline of ``document.json``, which the answer's sections are checked
        against.
    pdf
        The PDF.

    Returns
    -------
    ProposalResult
        The accepted answer, the number of answers and the checks it still fails.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    SchemaError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format and holds a schema JSON can hold.
    """

    prompts = proposal_request(pack, instructions=model.settings.instructions)
    created = create_proposer_agent(
        check_retries=model.settings.check_retries,
        instructions=prompts.system_message,
        model=model.model.for_agent(agent=PROPOSER),
        outline=outline,
        printed=pack.printed,
    )
    result = await run_with_pdf(
        created,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        texts=[prompts.user_message],
        where=f"{SCHEMA_LABEL}, {PROPOSER}",
    )
    return ProposalResult(
        answer=result.output,
        attempts=result.usage.requests,
        failures=run_proposal_checks(
            result.output, outline=outline, printed=pack.printed
        ),
    )
