"""Assembly's agents that join a chain, make the outline and write plain versions.

Each agent's output validator runs every check on each answer. While retries remain,
an answer that fails a check is sent back with a message listing every failure. The
answer given at the last allowed attempt is accepted as it is. The caller keeps a
chain split when its answer still fails a check, and keeps an outline or a batch of
plain versions that still fails one with its failures listed.
"""

# Standard Library
from collections.abc import Mapping

# Third Party Library
from loguru import logger
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.assembling.chains import ChainContext, OutlineContext
from pydelity.assembling.prompts import PlainBatch
from pydelity.assembling.schemas import ChainAnswer, OutlineAnswer, PlainAnswer
from pydelity.assembling.validators import (
    retry_message,
    run_checks,
    run_outline_checks,
    run_plain_checks,
)
from pydelity.providers.factory import structured_output
from pydelity.providers.ledger_model import LedgerModel
from pydelity.review import AssemblyCheckName, CheckFailure

# What the outline's requests are called in log lines and errors.
OUTLINE_LABEL = "Outline"


def _check(
    failures: Mapping[AssemblyCheckName, list[CheckFailure]],
    *,
    kept: str,
    label: str,
    run: RunContext[None],
) -> None:
    """Log an answer's check failures, and ask for a corrected one while retries remain.

    Parameters
    ----------
    failures
        Each check's failures on the answer.
    kept
        What happens to an answer that still fails a check when no retries are left,
        for the log, such as ``the chain stays split``.
    label
        What the request is about and the agent, for the log.
    run
        The run's context, for the retry count.

    Raises
    ------
    ModelRetry
        If the answer fails a check and retries remain.
    """

    count = sum(len(found) for found in failures.values())
    number = run.retry + 1
    if not count:
        logger.info(
            "{label}: answer {number} passed the checks", label=label, number=number
        )
        return

    for found in failures.values():
        for failure in found:
            logger.debug("  {message}", message=failure.message)
    if run.last_attempt:
        logger.info(
            "{label}: answer {number} has {count} check failures and no retries are "
            "left; {kept}",
            count=count,
            kept=kept,
            label=label,
            number=number,
        )
        return
    logger.info(
        "{label}: answer {number} has {count} check failures; asking the model to fix "
        "them",
        count=count,
        label=label,
        number=number,
    )
    raise ModelRetry(retry_message(failures))


def chain_label(context: ChainContext) -> str:
    """Name a chain for log lines and errors.

    Parameters
    ----------
    context
        The chain's context.

    Returns
    -------
    str
        Such as ``Chain u-p0003-007 across pages 4 to 6``.
    """

    chain = context.chain
    return (
        f"Chain {chain.unit_id} across pages {chain.pages[0] + 1} to "
        f"{chain.pages[-1] + 1}"
    )


def create_chain_agent(
    *,
    check_retries: int,
    context: ChainContext,
    instructions: str,
    model: LedgerModel,
) -> Agent[None, ChainAnswer]:
    """Create the agent that joins one chain.

    Parameters
    ----------
    check_retries
        How many times the model may answer again. An answer that does not match
        `ChainAnswer` also uses one.
    context
        The chain's context, which answers are checked against.
    instructions
        The request's instructions.
    model
        The model, wrapped for this chain and the joiner.

    Returns
    -------
    Agent[None, ChainAnswer]
        The agent, to be run once.
    """

    created: Agent[None, ChainAnswer] = Agent(
        model,
        instructions=instructions,
        output_type=structured_output(model, ChainAnswer),
        retries={"output": check_retries},
    )
    label = f"{chain_label(context)}, joiner"

    @created.output_validator
    def check_answer(run: RunContext[None], answer: ChainAnswer) -> ChainAnswer:
        """Run the checks on an answer and ask for a corrected one if it fails any.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        ChainAnswer
            The answer, when it passes every check or no retries are left.
        """

        _check(
            run_checks(answer, context),
            kept="the chain stays split",
            label=label,
            run=run,
        )
        return answer

    return created


def create_outline_agent(
    *,
    check_retries: int,
    context: OutlineContext,
    instructions: str,
    model: LedgerModel,
) -> Agent[None, OutlineAnswer]:
    """Create the agent that makes the outline.

    Parameters
    ----------
    check_retries
        How many times the model may answer again. An answer that does not match
        `OutlineAnswer` also uses one.
    context
        The outline's context, which answers are checked against.
    instructions
        The request's instructions.
    model
        The model, wrapped for the outliner.

    Returns
    -------
    Agent[None, OutlineAnswer]
        The agent, to be run once.
    """

    created: Agent[None, OutlineAnswer] = Agent(
        model,
        instructions=instructions,
        output_type=structured_output(model, OutlineAnswer),
        retries={"output": check_retries},
    )

    @created.output_validator
    def check_answer(run: RunContext[None], answer: OutlineAnswer) -> OutlineAnswer:
        """Run the checks on an answer and ask for a corrected one if it fails any.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        OutlineAnswer
            The answer, when it passes every check or no retries are left.
        """

        _check(
            run_outline_checks(answer, context),
            kept="the outline is kept and its failures are listed",
            label=f"{OUTLINE_LABEL}, outliner",
            run=run,
        )
        return answer

    return created


def create_plain_agent(
    *,
    batch: PlainBatch,
    check_retries: int,
    instructions: str,
    model: LedgerModel,
) -> Agent[None, PlainAnswer]:
    """Create the agent that writes the plain versions of one batch of texts.

    Parameters
    ----------
    batch
        The texts sent, which answers are checked against.
    check_retries
        How many times the model may answer again. An answer that does not match
        `PlainAnswer` also uses one.
    instructions
        The request's instructions.
    model
        The model, wrapped for this batch and the simplifier.

    Returns
    -------
    Agent[None, PlainAnswer]
        The agent, to be run once.
    """

    created: Agent[None, PlainAnswer] = Agent(
        model,
        instructions=instructions,
        output_type=structured_output(model, PlainAnswer),
        retries={"output": check_retries},
    )
    label = f"{plain_label(batch)}, simplifier"

    @created.output_validator
    def check_answer(run: RunContext[None], answer: PlainAnswer) -> PlainAnswer:
        """Run the check on an answer and ask for a corrected one if it fails.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        PlainAnswer
            The answer, when it passes the check or no retries are left.
        """

        _check(
            run_plain_checks(answer, batch.texts),
            kept="the batch is kept and its failures are listed",
            label=label,
            run=run,
        )
        return answer

    return created


def plain_label(batch: PlainBatch) -> str:
    """Name a batch of plain versions for log lines and errors.

    Parameters
    ----------
    batch
        The batch.

    Returns
    -------
    str
        Such as ``Plain versions, batch 2 of 5``.
    """

    return f"Plain versions, batch {batch.number} of {batch.total}"
