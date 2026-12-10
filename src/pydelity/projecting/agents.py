"""Projection's agents, which fill a window of the document or review an answer.

The projector's output validator first makes sure the answer is JSON: an answer holding
``NaN`` or an infinity is sent back, and an answer that still holds one when no retries
are left is not usable. It then runs every check on the answer. While retries remain,
an answer that fails a check is sent back with a message listing every failure, and
recorded as sent back. The answer given at the last allowed attempt is accepted as it
is, and the caller keeps it with its failures listed.

The verifier's output validator runs every check on a verdict's correction, when it
has one, and sends the verdict back while retries remain, recording the correction as
sent back. A verdict whose correction still fails a check on the last attempt is
accepted as it is, and the caller keeps the answer.
"""

# Standard Library
from collections.abc import Callable, Mapping

# Third Party Library
from loguru import logger
from pydantic import JsonValue
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.projecting.places import Window
from pydelity.projecting.schemas import (
    ProjectionAgent,
    SentBackAnswer,
    WindowAnswer,
    WindowVerifierVerdict,
)
from pydelity.projecting.validators import retry_message
from pydelity.providers.factory import structured_output
from pydelity.providers.ledger_model import LedgerModel
from pydelity.review import CheckFailure, ProjectionCheckName
from pydelity.utils.fingerprints import canonical_json

# What is sent back for an answer that JSON cannot hold.
_NOT_JSON = (
    "Your value holds NaN or an infinity, which JSON does not allow. Answer again "
    "with the whole answer, with every number finite."
)

# The names of projection's agents that fill a window and review an answer, in the
# ledger, in errors and in answer files.
PROJECTOR: ProjectionAgent = "projector"
VERIFIER: ProjectionAgent = "verifier"

# The checks on an answer's value: each check's failures, in the order the checks run.
type WindowChecks = Callable[
    [JsonValue], Mapping[ProjectionCheckName, list[CheckFailure]]
]


def _sent_back(
    failures: Mapping[ProjectionCheckName, list[CheckFailure]],
    *,
    agent: ProjectionAgent,
    run: RunContext[None],
) -> SentBackAnswer:
    """Record an answer that is sent back for another try.

    Parameters
    ----------
    failures
        Each check's failures on the answer.
    agent
        Whose answer it is.
    run
        The run's context, for the retry count.

    Returns
    -------
    SentBackAnswer
        The agent, which of its answers it is, from 1, and the failures of each
        check that has any.
    """

    return SentBackAnswer(
        agent=agent,
        attempt=run.retry + 1,
        failures={name: found for name, found in failures.items() if found},
    )


def create_projector_agent(  # noqa: PLR0913 - the request's parts and checks
    *,
    check_retries: int,
    checks: WindowChecks,
    instructions: str,
    label: str,
    model: LedgerModel,
    sent_back: list[SentBackAnswer],
) -> Agent[None, WindowAnswer]:
    """Create the agent that fills one window.

    Parameters
    ----------
    check_retries
        How many times the model may answer again. An answer that does not match
        `WindowAnswer`, or whose value holds ``NaN`` or an infinity, also uses one.
    checks
        The checks on an answer's value.
    instructions
        The projector's instructions.
    label
        What the request is about and the agent, for the log, such as ``Projection
        window section:u-p0003-001, projector``.
    model
        The model, wrapped for the projector and the window.
    sent_back
        The list each answer sent back for failing a check is added to.

    Returns
    -------
    Agent[None, WindowAnswer]
        The agent, to be run once.
    """

    created: Agent[None, WindowAnswer] = Agent(
        model,
        instructions=instructions,
        output_type=structured_output(model, WindowAnswer),
        retries={"output": check_retries},
    )

    @created.output_validator
    def check_answer(run: RunContext[None], answer: WindowAnswer) -> WindowAnswer:
        """Run the checks on an answer and ask for a corrected one if it fails any.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        WindowAnswer
            The answer, when it passes every check or no retries are left.

        Raises
        ------
        ModelRetry
            If the value holds ``NaN`` or an infinity, or the answer fails a check
            and retries remain. On the last attempt, the first makes the answer
            unusable.
        """

        number = run.retry + 1
        # The answer is written as JSON, which has no NaN or infinities.
        try:
            canonical_json(answer.value)
        except ValueError as error:
            logger.info(
                "{label}: answer {number} holds NaN or an infinity",
                label=label,
                number=number,
            )
            raise ModelRetry(_NOT_JSON) from error

        failures = checks(answer.value)
        count = sum(len(found) for found in failures.values())
        if not count:
            logger.info(
                "{label}: answer {number} passed the checks", label=label, number=number
            )
            return answer
        for found in failures.values():
            for failure in found:
                logger.debug("  {message}", message=failure.message)
        if run.last_attempt:
            logger.info(
                "{label}: answer {number} has {count} check failures and no retries "
                "are left; the answer is kept and its failures are listed",
                count=count,
                label=label,
                number=number,
            )
            return answer
        logger.info(
            "{label}: answer {number} has {count} check failures; asking the model to "
            "fix them",
            count=count,
            label=label,
            number=number,
        )
        sent_back.append(_sent_back(failures, agent=PROJECTOR, run=run))
        raise ModelRetry(retry_message(failures))

    return created


def create_verifier_agent(  # noqa: PLR0913 - the request's parts and checks
    *,
    check_retries: int,
    checks: WindowChecks,
    instructions: str,
    label: str,
    model: LedgerModel,
    sent_back: list[SentBackAnswer],
) -> Agent[None, WindowVerifierVerdict]:
    """Create the agent that reviews a window's answer.

    Parameters
    ----------
    check_retries
        How many times the verifier may answer again. A verdict that does not match
        `WindowVerifierVerdict` also uses one.
    checks
        The checks on a correction's value. A value holding ``NaN`` or an infinity
        fails them too.
    instructions
        The verifier's instructions.
    label
        What the request is about and the agent, for the log, such as ``Projection
        window section:u-p0003-001, verifier``.
    model
        The model, wrapped for the verifier and the window.
    sent_back
        The list each correction sent back for failing a check is added to.

    Returns
    -------
    Agent[None, WindowVerifierVerdict]
        The agent, to be run once.
    """

    created: Agent[None, WindowVerifierVerdict] = Agent(
        model,
        instructions=instructions,
        output_type=structured_output(model, WindowVerifierVerdict),
        retries={"output": check_retries},
    )

    @created.output_validator
    def check_verdict(
        run: RunContext[None], verdict: WindowVerifierVerdict
    ) -> WindowVerifierVerdict:
        """Run the checks on a verdict's correction and ask again if it fails any.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        verdict
            The verifier's verdict.

        Returns
        -------
        WindowVerifierVerdict
            The verdict, when it has no correction, its correction passes every
            check, or no retries are left.

        Raises
        ------
        ModelRetry
            If the correction fails a check and retries remain.
        """

        if verdict.corrected is None:
            logger.info(
                "{label}: {outcome}",
                label=label,
                outcome="passed the answer"
                if verdict.passed
                else f"found {len(verdict.problems)} problems and gave no correction",
            )
            return verdict

        failures = checks(verdict.corrected.value)
        lines = [
            f"- {failure.message}" for found in failures.values() for failure in found
        ]
        if not lines or run.last_attempt:
            logger.info(
                "{label}: found {problems} problems; its correction {outcome}",
                label=label,
                outcome="passed the checks"
                if not lines
                else f"still has {len(lines)} check failures and no retries are left",
                problems=len(verdict.problems),
            )
            return verdict
        logger.info(
            "{label}: the correction has {count} check failures; asking the verifier "
            "to fix them",
            count=len(lines),
            label=label,
        )
        sent_back.append(_sent_back(failures, agent=VERIFIER, run=run))
        raise ModelRetry(
            "Your correction does not pass every check. Give the whole verdict again, "
            "with the correction fixed:\n" + "\n".join(lines)
        )

    return created


def window_label(window: Window) -> str:
    """Name a window's requests in log lines and errors.

    Parameters
    ----------
    window
        The window.

    Returns
    -------
    str
        ``Projection window`` and the window's ID.
    """

    return f"Projection window {window.id}"
