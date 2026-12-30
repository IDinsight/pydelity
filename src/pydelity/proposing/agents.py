"""The domain schema's agents, which propose a schema or map the document to one.

The proposer's output validator first makes sure the proposed schema is JSON. An
answer holding ``NaN`` or an infinity is sent back, never compared with another
answer, and an answer that still holds one when no retries are left is not usable.
Each agent's output validator then runs every check on the answer, and the request's
`RetryRule` decides whether it goes back. While retries remain, an answer that fails a
check is sent back with a message listing its strict failures and its new ones,
unless each of its failures is non-strict and was on the answer before. Such an
answer, and the answer given at the last allowed attempt, are kept as they are, and
the caller keeps them with their failures listed.
"""

# Standard Library
from collections.abc import Mapping, Sequence

# Third Party Library
from loguru import logger
from pydantic import JsonValue
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.assembling.schemas import DocumentFile
from pydelity.proposing.schemas import MappingAnswer, ProposalAnswer
from pydelity.proposing.validators import (
    retry_message,
    run_mapping_checks,
    run_proposal_checks,
)
from pydelity.providers.factory import _agent
from pydelity.providers.ledger_model import LedgerModel
from pydelity.review import CheckFailure, SchemaCheckName
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.fingerprints import canonical_json

# What is sent back for a schema that JSON cannot hold.
_NOT_JSON = (
    "Your domain_schema holds NaN or an infinity, which JSON does not allow. Answer "
    "again with the whole answer, with every number in the schema finite."
)

# What the domain schema's requests are called in log lines and errors.
SCHEMA_LABEL = "Domain schema"


def _check(
    failures: Mapping[SchemaCheckName, list[CheckFailure]],
    *,
    kept: str,
    label: str,
    retry_rule: RetryRule[SchemaCheckName],
    run: RunContext[None],
) -> None:
    """Send an answer back when the retry rule says so.

    Parameters
    ----------
    failures
        Each check's failures on the answer.
    kept
        What is kept when an answer is kept with check failures, for the log, such
        as ``the schema``.
    label
        What the request is about and the agent, for the log.
    retry_rule
        The request's retry rule.
    run
        The run's context, for the retry count.

    Raises
    ------
    ModelRetry
        If the retry rule sends the answer back.
    """

    ruling = retry_rule.decide(
        failures,
        kept=f"{kept} is kept and its failures are listed",
        run=run,
        subject=f"{label}: answer",
    )
    if ruling.outcome == "sent_back":
        raise ModelRetry(retry_message(ruling.send_back))


def create_mapper_agent(  # noqa: PLR0913 - the request's parts and checks
    *,
    check_retries: int,
    document: DocumentFile,
    instructions: str,
    model: LedgerModel,
    retry_rule: RetryRule[SchemaCheckName],
    schema: Mapping[str, JsonValue],
) -> Agent[None, MappingAnswer]:
    """Create the agent that maps the document to a schema the user gave or edited.

    Parameters
    ----------
    check_retries
        How many times the model may answer again. An answer that does not match
        `MappingAnswer` also uses one.
    document
        The contents of ``document.json``, which the answer's entries are checked
        against.
    instructions
        The request's instructions.
    model
        The model, wrapped for the mapper.
    retry_rule
        The request's retry rule, which decides whether an answer goes back.
    schema
        The schema, which the answer's paths are checked against.

    Returns
    -------
    Agent[None, MappingAnswer]
        The agent, to be run once.
    """

    created: Agent[None, MappingAnswer] = _agent(
        check_retries=check_retries,
        instructions=instructions,
        model=model,
        output_type=MappingAnswer,
        retry_rule=retry_rule,
    )

    @created.output_validator
    def check_answer(run: RunContext[None], answer: MappingAnswer) -> MappingAnswer:
        """Run the checks on an answer and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        MappingAnswer
            The answer, when it passes every check, gives only non-strict failures
            that were on the answer before, or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the answer back.
        """

        _check(
            run_mapping_checks(answer, document=document, schema=schema),
            kept="the mapping",
            label=f"{SCHEMA_LABEL}, mapper",
            retry_rule=retry_rule,
            run=run,
        )
        return answer

    return created


def create_proposer_agent(  # noqa: PLR0913 - the request's parts and checks
    *,
    check_retries: int,
    document: DocumentFile,
    instructions: str,
    model: LedgerModel,
    printed: Sequence[str],
    retry_rule: RetryRule[SchemaCheckName],
) -> Agent[None, ProposalAnswer]:
    """Create the agent that proposes the domain schema.

    Parameters
    ----------
    check_retries
        How many times the model may answer again. An answer that does not match
        `ProposalAnswer`, or whose schema holds ``NaN`` or an infinity, also uses
        one.
    document
        The contents of ``document.json``, which the answer's entries are checked
        against.
    instructions
        The request's instructions.
    model
        The model, wrapped for the proposer.
    printed
        Every printed text of the evidence pack, which enum values are checked
        against.
    retry_rule
        The request's retry rule, which decides whether an answer goes back.

    Returns
    -------
    Agent[None, ProposalAnswer]
        The agent, to be run once.
    """

    created: Agent[None, ProposalAnswer] = _agent(
        check_retries=check_retries,
        instructions=instructions,
        model=model,
        output_type=ProposalAnswer,
        retry_rule=retry_rule,
    )
    label = f"{SCHEMA_LABEL}, proposer"

    @created.output_validator
    def check_answer(run: RunContext[None], answer: ProposalAnswer) -> ProposalAnswer:
        """Run the checks on an answer and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        ProposalAnswer
            The answer, when it passes every check, gives only non-strict failures
            that were on the answer before, or no retries are left.

        Raises
        ------
        ModelRetry
            If the schema holds ``NaN`` or an infinity, or the retry rule sends the
            answer back. On the last attempt, the first makes the answer unusable.
        """

        # The schema is written as JSON, which has no NaN or infinities.
        try:
            canonical_json(answer.domain_schema)
        except ValueError as error:
            logger.info(
                "{label}: answer {number} holds NaN or an infinity",
                label=label,
                number=run.retry + 1,
            )
            raise ModelRetry(_NOT_JSON) from error
        _check(
            run_proposal_checks(answer, document=document, printed=printed),
            kept="the schema",
            label=label,
            retry_rule=retry_rule,
            run=run,
        )
        return answer

    return created
