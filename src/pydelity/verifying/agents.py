"""Page-break verification's agent, which the judge and the verifier both use.

The agent's output validator runs every check on each verdict, and the request's
`RetryRule` decides whether it goes back. While retries remain, a verdict that fails a
check is sent back with a message listing its strict failures and its new ones, unless
each of its failures is non-strict and was on the verdict before. Such a verdict, and
the verdict given at the last allowed attempt, are kept as they are, and the caller
records the checks they still fail. The validator never compares a verdict with the
hints, so a hint difference never sends a verdict back.
"""

# Third Party Library
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.extracting.schemas import PageFile
from pydelity.providers.factory import create_agent
from pydelity.providers.ledger_model import LedgerModel
from pydelity.review import BreakCheckName
from pydelity.utils.check_retries import RetryRule
from pydelity.verifying.schemas import BreakVerdict
from pydelity.verifying.validators import retry_message, run_checks


def _break_label(earlier: PageFile, *, agent: str) -> str:
    """Name a break and the agent judging it for log lines.

    Parameters
    ----------
    earlier
        The page file of the page before the break.
    agent
        The agent's name, ``judge`` or ``verifier``.

    Returns
    -------
    str
        Such as ``Break after page 4 (pages 4 and 5), judge``.
    """

    number = earlier.page_index + 1
    return f"Break after page {number} (pages {number} and {number + 1}), {agent}"


def create_break_agent(  # noqa: PLR0913 - the agent's name, its pages and settings
    *,
    agent: str,
    check_retries: int,
    earlier: PageFile,
    instructions: str,
    later: PageFile,
    model: LedgerModel,
    retry_rule: RetryRule[BreakCheckName],
) -> Agent[None, BreakVerdict]:
    """Create the agent that judges one break, for the judge or the verifier.

    Parameters
    ----------
    agent
        The agent's name, ``judge`` or ``verifier``, for log lines.
    check_retries
        How many times the model may answer again. A verdict that does not match
        `BreakVerdict` also uses one.
    earlier
        The page file of the page before the break, which verdicts are checked
        against.
    instructions
        The request's instructions.
    later
        The page file of the page after the break, which verdicts are checked
        against.
    model
        The model, wrapped for this break and agent.
    retry_rule
        The request's retry rule, which decides whether a verdict goes back.

    Returns
    -------
    Agent[None, BreakVerdict]
        The agent, to be run once.
    """

    created: Agent[None, BreakVerdict] = create_agent(
        check_retries=check_retries,
        instructions=instructions,
        model=model,
        output_type=BreakVerdict,
        retry_rule=retry_rule,
    )
    label = _break_label(earlier, agent=agent)

    @created.output_validator
    def check_verdict(run: RunContext[None], verdict: BreakVerdict) -> BreakVerdict:
        """Run the checks on a verdict and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        verdict
            The model's verdict.

        Returns
        -------
        BreakVerdict
            The verdict, when it passes every check, gives only non-strict failures
            that were on the verdict before, or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the verdict back.
        """

        ruling = retry_rule.decide(
            run_checks(verdict, earlier, later),
            kept="keeping it and recording each failure",
            run=run,
            subject=f"{label}: verdict",
        )
        if ruling.outcome == "sent_back":
            raise ModelRetry(retry_message(ruling.send_back))
        return verdict

    return created
