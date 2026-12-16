"""The survey's agents: the survey model and its verifier.

Each agent's output validator runs checks C1 to C8 on each answer, or on the
verifier's correction, and asks the request's `RetryRule` whether it goes back. Every
survey check failure is strict, so while retries remain an answer that fails a check
is sent back with a message listing its failures. The answer given at the last allowed
attempt is accepted as it is, and the caller records the checks it still fails.
"""

# Standard Library
from collections.abc import Callable

# Third Party Library
from loguru import logger
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.providers.factory import structured_output
from pydelity.providers.ledger_model import LedgerModel
from pydelity.review import CheckFailure, SurveyCheckName
from pydelity.surveying.schemas import SurveyAnswer, SurveyVerdict
from pydelity.surveying.validators import retry_message
from pydelity.utils.check_retries import RetryRule, failure_groups

# Runs checks C1 to C8 on an answer, and returns each check's failures in order.
type SurveyChecks = Callable[[SurveyAnswer], dict[SurveyCheckName, list[CheckFailure]]]


def create_survey_agent(
    *,
    check_retries: int,
    checks: SurveyChecks,
    instructions: str,
    model: LedgerModel,
    retry_rule: RetryRule[SurveyCheckName],
) -> Agent[None, SurveyAnswer]:
    """Create the agent that surveys one PDF.

    Its output validator runs checks C1 to C8 on each answer, and the retry rule
    decides whether it goes back. The caller records the checks the kept answer
    still fails as review issues.

    Parameters
    ----------
    check_retries
        How many times the model may answer again. An answer that does not match
        `SurveyAnswer` also uses one.
    checks
        Runs the checks on an answer, against the whole PDF's facts or a range's.
    instructions
        The survey's instructions to the model.
    model
        The step's model.
    retry_rule
        The request's retry rule, which decides whether an answer goes back.

    Returns
    -------
    Agent[None, SurveyAnswer]
        The agent, to be run once.
    """

    agent: Agent[None, SurveyAnswer] = Agent(
        model,
        instructions=instructions,
        output_type=structured_output(model, SurveyAnswer),
        retries={"output": check_retries},
    )

    @agent.output_validator
    def check_answer(context: RunContext[None], answer: SurveyAnswer) -> SurveyAnswer:
        """Run the checks on an answer and send it back if the retry rule says so.

        Parameters
        ----------
        context
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        SurveyAnswer
            The answer, when it passes every check or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the answer back.
        """

        ruling = retry_rule.decide(
            checks(answer),
            kept="keeping it and recording each failure for review",
            run=context,
            subject="Survey answer",
        )
        if ruling.outcome == "sent_back":
            raise ModelRetry(retry_message(ruling.send_back))
        return answer

    return agent


def create_verifier_agent(
    *,
    check_retries: int,
    checks: SurveyChecks,
    instructions: str,
    model: LedgerModel,
    retry_rule: RetryRule[SurveyCheckName],
) -> Agent[None, SurveyVerdict]:
    """Create the agent that reviews the survey of one PDF.

    Its output validator runs checks C1 to C8 on a verdict's correction, when it has
    one, and the retry rule decides whether it goes back. A verdict whose correction
    is kept with a check failure is accepted as it is, and the caller then keeps the
    survey's answer.

    Parameters
    ----------
    check_retries
        How many times the verifier may answer again. A verdict that does not match
        `SurveyVerdict` also uses one.
    checks
        Runs the checks on a correction, against the whole PDF's facts or a range's.
    instructions
        The verifier's instructions.
    model
        The step's model, wrapped for the verifier.
    retry_rule
        The request's retry rule, which decides whether a correction goes back.

    Returns
    -------
    Agent[None, SurveyVerdict]
        The agent, to be run once.
    """

    agent: Agent[None, SurveyVerdict] = Agent(
        model,
        instructions=instructions,
        output_type=structured_output(model, SurveyVerdict),
        retries={"output": check_retries},
    )

    @agent.output_validator
    def check_verdict(
        context: RunContext[None], verdict: SurveyVerdict
    ) -> SurveyVerdict:
        """Check a verdict's correction and send it back if the retry rule says so.

        Parameters
        ----------
        context
            The run's context, for the retry count.
        verdict
            The verifier's verdict.

        Returns
        -------
        SurveyVerdict
            The verdict, when it has no correction, its correction passes every
            check, or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the correction back.
        """

        if verdict.corrected is None:
            logger.info(
                "The survey's verifier {outcome}",
                outcome="passed the survey"
                if verdict.passed
                else f"found {len(verdict.problems)} problems and gave no correction",
            )
            return verdict

        ruling = retry_rule.decide(
            checks(verdict.corrected),
            kept="the correction is not applied",
            run=context,
            subject="The survey verifier's correction in verdict",
        )
        if ruling.outcome == "sent_back":
            raise ModelRetry(
                "Your corrected survey does not pass every check. Give the whole "
                "verdict again.\n" + failure_groups(ruling.send_back, shown="the PDF")
            )
        return verdict

    return agent
