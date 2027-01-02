"""Projection's agents, which fill a window of the document or review an answer.

An answer's value may hold any JSON, since its shape is the PDF's domain schema. A
provider's strict mode cannot describe any JSON, so a model that takes the answer's
schema natively, as OpenAI's do, is asked for its answer with strict mode off. The
answer is still parsed into its model, and one that does not match is sent back.

Both agents check the complete JSON text before parsing the answer or verdict.
The projector runs every check on the answer, and the request's `RetryRule`
decides whether it goes back. While retries remain, an answer that fails a
check is sent back with a message listing its
strict failures and its new ones, and recorded as sent back, unless each of its
failures is non-strict and was on the answer before. Such an answer, and the answer
given at the last allowed attempt, are kept as they are, and the caller keeps them
with their failures listed.

The verifier's output validator runs every check on a verdict's correction, when it
has one, and the retry rule decides whether the verdict goes back, recording a
correction sent back. A verdict whose correction is kept with a check failure is
accepted as it is, and the caller keeps the answer.
"""

# Standard Library
import re

from collections.abc import Callable, Mapping
from typing import cast

# Third Party Library
from loguru import logger
from pydantic import JsonValue
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.projecting.decoding import ProjectionOutput, RejectedVerdict
from pydelity.projecting.places import Window
from pydelity.projecting.schemas import (
    ProjectionAgent,
    SentBackAnswer,
    WindowAnswer,
    WindowVerifierVerdict,
)
from pydelity.projecting.validators import retry_message
from pydelity.providers.factory import create_agent
from pydelity.providers.ledger_model import LedgerModel
from pydelity.review import CheckFailure, ProjectionCheckName
from pydelity.utils.check_retries import RetryRule, failure_groups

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
    retry_rule: RetryRule[ProjectionCheckName],
    sent_back: list[SentBackAnswer],
) -> Agent[None, WindowAnswer]:
    """Create the agent that fills one window.

    Parameters
    ----------
    check_retries
        How many times the model may answer again, including retries for invalid
        JSON or a response that does not match `WindowAnswer`.
    checks
        The checks on an answer's value.
    instructions
        The projector's instructions.
    label
        What the request is about and the agent, for the log, such as ``Projection
        window section:u-p0003-001, projector``.
    model
        The model, wrapped for the projector and the window.
    retry_rule
        The request's retry rule, which decides whether an answer goes back.
    sent_back
        The list each answer sent back for failing a check is added to.

    Returns
    -------
    Agent[None, WindowAnswer]
        The agent, to be run once.
    """

    created: Agent[None, WindowAnswer] = create_agent(
        capabilities=[ProjectionOutput(model=model)],
        check_retries=check_retries,
        instructions=instructions,
        model=model,
        output_type=WindowAnswer,
        retry_rule=retry_rule,
        strict=False,
    )

    @created.output_validator
    def check_answer(run: RunContext[None], answer: WindowAnswer) -> WindowAnswer:
        """Run the checks on an answer and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        WindowAnswer
            The answer, when it passes every check, gives only non-strict failures
            that were on the answer before, or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the answer back.
        """

        failures = checks(answer.value)
        ruling = retry_rule.decide(
            failures,
            kept="the answer is kept and its failures are listed",
            run=run,
            subject=f"{label}: answer",
        )
        if ruling.outcome == "sent_back":
            sent_back.append(_sent_back(failures, agent=PROJECTOR, run=run))
            raise ModelRetry(retry_message(ruling.send_back))
        return answer

    return created


def create_verifier_agent(  # noqa: PLR0913 - the request's parts and checks
    *,
    check_retries: int,
    checks: WindowChecks,
    instructions: str,
    label: str,
    model: LedgerModel,
    retry_rule: RetryRule[ProjectionCheckName],
    sent_back: list[SentBackAnswer],
) -> Agent[None, WindowVerifierVerdict | RejectedVerdict]:
    """Create the agent that reviews a window's answer.

    Parameters
    ----------
    check_retries
        How many times the verifier may answer again. A verdict that does not match
        `WindowVerifierVerdict` also uses one.
    checks
        The checks on a correction's value.
    instructions
        The verifier's instructions.
    label
        What the request is about and the agent, for the log, such as ``Projection
        window section:u-p0003-001, verifier``.
    model
        The model, wrapped for the verifier and the window.
    retry_rule
        The request's retry rule, which decides whether a correction goes back.
    sent_back
        The list each correction sent back for failing a check is added to.

    Returns
    -------
    Agent[None, WindowVerifierVerdict | RejectedVerdict]
        The agent, to be run once.
    """

    # The decoder can reject a correction without adding a rejection to the schema.
    created = cast(
        Agent[None, WindowVerifierVerdict | RejectedVerdict],
        create_agent(
            capabilities=[ProjectionOutput(model=model, verifier=True)],
            check_retries=check_retries,
            instructions=instructions,
            model=model,
            output_type=WindowVerifierVerdict,
            strict=False,
        ),
    )

    @created.output_validator
    def check_verdict(
        run: RunContext[None], verdict: WindowVerifierVerdict | RejectedVerdict
    ) -> WindowVerifierVerdict | RejectedVerdict:
        """Check a verdict's correction and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        verdict
            The verifier's verdict.

        Returns
        -------
        WindowVerifierVerdict | RejectedVerdict
            The verdict, when it has no correction, its correction passes every
            check, or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the correction back.
        """

        failures: Mapping[ProjectionCheckName, list[CheckFailure]]
        if isinstance(verdict, RejectedVerdict):
            failures = {"shape": [verdict.problem.failure(kept=False)]}
        elif verdict.corrected is None:
            logger.info(
                "{label}: {outcome}",
                label=label,
                outcome="passed the answer"
                if verdict.passed
                else f"found {len(verdict.problems)} problems and gave no correction",
            )
            return verdict
        else:
            failures = checks(verdict.corrected.value)

        ruling = retry_rule.decide(
            failures,
            kept="the correction is not applied",
            run=run,
            subject=f"{label}: the correction in verdict",
        )
        if ruling.outcome == "sent_back":
            sent_back.append(_sent_back(failures, agent=VERIFIER, run=run))
            raise ModelRetry(
                "Your correction does not pass every check. Give the whole verdict "
                "again.\n" + failure_groups(ruling.send_back, shown="the window's text")
            )
        return verdict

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
        The numbered section or the chunk's position within its section.
    """

    if re.fullmatch(
        r"(?:section:u-p[0-9]{4,}-[0-9]{3,}|before_first_heading)(?:#[0-9]+)?",
        window.id,
    ):
        return f"Projection window {window.id}"
    return f"Projection window {window.chunk} of {window.chunks}"
