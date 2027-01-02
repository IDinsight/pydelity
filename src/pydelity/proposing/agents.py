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
from collections.abc import Callable, Mapping

# Third Party Library
from loguru import logger
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.proposing.schemas import MappingAnswer, ProposalAnswer
from pydelity.proposing.validators import retry_message
from pydelity.providers.factory import create_agent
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


def create_schema_agent[AnswerT: (MappingAnswer, ProposalAnswer)](  # noqa: PLR0913 - the request's parts and checks
    answer_type: type[AnswerT],
    *,
    agent: str,
    check_retries: int,
    checks: Callable[[AnswerT], Mapping[SchemaCheckName, list[CheckFailure]]],
    instructions: str,
    model: LedgerModel,
    retry_rule: RetryRule[SchemaCheckName],
) -> Agent[None, AnswerT]:
    """Create the agent that proposes the domain schema or maps the document to one.

    Parameters
    ----------
    answer_type
        `ProposalAnswer` for a proposal, or `MappingAnswer` for a mapping to a schema
        the user gave or edited.
    agent
        The agent's name, for the log.
    check_retries
        How many times the model may answer again. An answer that does not match the
        answer format, or a proposed schema that holds ``NaN`` or an infinity, also
        uses one.
    checks
        Each check's failures on an answer.
    instructions
        The request's instructions.
    model
        The model, wrapped for the agent.
    retry_rule
        The request's retry rule, which decides whether an answer goes back.

    Returns
    -------
    Agent[None, AnswerT]
        The agent, to be run once.
    """

    created: Agent[None, AnswerT] = create_agent(
        check_retries=check_retries,
        instructions=instructions,
        model=model,
        output_type=answer_type,
        retry_rule=retry_rule,
    )
    label = f"{SCHEMA_LABEL}, {agent}"

    @created.output_validator
    def check_answer(run: RunContext[None], answer: AnswerT) -> AnswerT:
        """Run the checks on an answer and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        AnswerT
            The answer, when it passes every check, gives only non-strict failures
            that were on the answer before, or no retries are left.

        Raises
        ------
        ModelRetry
            If a proposed schema holds ``NaN`` or an infinity, or the retry rule sends
            the answer back. On the last attempt, the first makes the answer unusable.
        """

        kept = "the mapping"
        if isinstance(answer, ProposalAnswer):
            kept = "the schema"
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
        ruling = retry_rule.decide(
            checks(answer),
            kept=f"{kept} is kept and its failures are listed",
            run=run,
            subject=f"{label}: answer",
        )
        if ruling.outcome == "sent_back":
            raise ModelRetry(retry_message(ruling.send_back))
        return answer

    return created
