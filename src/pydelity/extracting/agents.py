"""Page extraction's agents: the extraction model and the verifier.

Each agent's output validator runs every check on each answer, or on the verifier's
correction, and asks the run's `RetryRule` whether it goes back. While retries remain,
an answer that fails a check is sent back with a message listing its strict failures
and its new ones, unless each of its failures is non-strict and was on the answer
before. Such an answer, and the answer given at the last allowed attempt, are kept as
they are, and the caller records the checks they still fail. The validators never
compare an answer with the hints, so a hint difference never sends an answer back.

With the ``styles`` setting off, the agents answer with the text-only classes,
`TextOnlyPageAnswer` and `TextOnlyVerifierVerdict`, whose JSON schemas have no style
or fill field.
"""

# Standard Library

# Third Party Library
from loguru import logger
from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.capabilities import (
    AbstractCapability,
    OutputContext,
    RawOutput,
    WrapOutputValidateHandler,
)

# Package Library
from pydelity.extracting.schemas import (
    PageAnswer,
    PageContext,
    TextOnlyPageAnswer,
    TextOnlyVerifierVerdict,
    VerifierVerdict,
)
from pydelity.extracting.text_layer import PageText
from pydelity.extracting.validators import retry_message, run_checks
from pydelity.providers.factory import _agent
from pydelity.providers.ledger_model import LedgerModel
from pydelity.review import ExtractionCheckName
from pydelity.utils.check_retries import RetryRule, failure_groups
from pydelity.utils.fingerprints import fingerprint

# The extractor and a reviewer's correction need the original JSON types
# of listed row and cell positions. Keep Booleans distinct for the content
# check so they can never identify an integer position.
EXTRACTION_DECODER_VERSION = 1


class _FigureCoordinates(AbstractCapability[None]):
    """Observe strict figure validation on the live page or correction."""

    def __init__(self, model: LedgerModel) -> None:
        """Keep each agent's decoding evidence on its own request."""

        self._model = model

    async def wrap_output_validate(
        self,
        ctx: RunContext[None],
        *,
        handler: WrapOutputValidateHandler,
        output_context: OutputContext,
        output: RawOutput,
    ) -> object:
        """Require the text supplied to the strict coordinate fields."""

        # AnswerFigureCell requires StrictInt on both axes. The diagnostic
        # alternative accepts StrictBool too, without converting it to 0 or 1.
        # A prebuilt object cannot demonstrate that these checks ran on JSON.
        if ctx.partial_output or not isinstance(output, str):
            return await handler(output)
        rules = _coordinate_sha256()
        value = await handler(output)
        if _has_coordinates(value):
            self._model._decoded(ctx=ctx, decoder_sha256=rules, outcome=value)
        return value


def _coordinate_sha256() -> str:
    """Identify the integer check separately from later link validation."""

    return fingerprint({"extraction_decoder_version": EXTRACTION_DECODER_VERSION})


def _has_coordinates(value: object) -> bool:
    """Require coordinate evidence only for an actual figure placement."""

    page = value.corrected if isinstance(value, VerifierVerdict) else value
    return isinstance(page, PageAnswer) and any(
        item.figure is not None and item.figure.cell is not None for item in page.items
    )


def _page_label(context: PageContext) -> str:
    """Name a page for log lines.

    Parameters
    ----------
    context
        The page's context.

    Returns
    -------
    str
        Such as ``Page 4 (index 3)``.
    """

    return f"Page {context.page_index + 1} (index {context.page_index})"


def create_extraction_agent(  # noqa: PLR0913 - the model, its checks and its retries
    *,
    check_retries: int,
    context: PageContext,
    instructions: str,
    model: LedgerModel,
    page_text: PageText,
    retry_rule: RetryRule[ExtractionCheckName],
) -> Agent[None, PageAnswer]:
    """Create the agent that extracts one page.

    Parameters
    ----------
    check_retries
        How many times the model may answer again. An answer that does not match
        `PageAnswer`, or `TextOnlyPageAnswer` with the ``styles`` setting off, also
        uses one.
    context
        The page's context, which the answers are checked against and which says
        whether the run extracts styles and fills.
    instructions
        The extraction model's instructions.
    model
        The model, wrapped for this page and agent.
    page_text
        The page's text layer, which the checks are given.
    retry_rule
        The run's retry rule, which decides whether an answer goes back and holds
        the kept answer's failures.

    Returns
    -------
    Agent[None, PageAnswer]
        The agent, to be run once.
    """

    agent: Agent[None, PageAnswer] = _agent(
        capabilities=[_FigureCoordinates(model)],
        check_retries=check_retries,
        instructions=instructions,
        model=model,
        output_type=PageAnswer if context.styles else TextOnlyPageAnswer,
        retry_rule=retry_rule,
    )

    @agent.output_validator
    def check_answer(run: RunContext[None], answer: PageAnswer) -> PageAnswer:
        """Run the checks on an answer and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        PageAnswer
            The answer, when it passes every check, gives only non-strict failures
            that were on the answer before, or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the answer back.
        """

        ruling = retry_rule.decide(
            run_checks(answer, context, page_text),
            kept="keeping it and recording each failure for review",
            run=run,
            subject=f"{_page_label(context)}: answer",
        )
        if ruling.outcome == "sent_back":
            raise ModelRetry(retry_message(ruling.send_back))
        return answer

    return agent


def create_verifier_agent(  # noqa: PLR0913 - the model, its checks and its retries
    *,
    check_retries: int,
    context: PageContext,
    instructions: str,
    model: LedgerModel,
    page_text: PageText,
    retry_rule: RetryRule[ExtractionCheckName],
) -> Agent[None, VerifierVerdict]:
    """Create the agent that reviews one page's extraction.

    Its output validator runs every check on a verdict's correction, when it has
    one, and the retry rule compares each correction with the one before. A verdict
    whose correction the rule keeps with a check failure is accepted as it is, and
    the caller then keeps the extraction.

    Parameters
    ----------
    check_retries
        How many times the verifier may answer again. A verdict that does not match
        `VerifierVerdict`, or `TextOnlyVerifierVerdict` with the ``styles`` setting
        off, also uses one.
    context
        The page's context, which corrections are checked against and which says
        whether the run extracts styles and fills.
    instructions
        The verifier's instructions.
    model
        The model, wrapped for this page and agent.
    page_text
        The page's text layer, which the checks are given.
    retry_rule
        The run's retry rule, which decides whether a correction goes back and
        holds the kept correction's failures.

    Returns
    -------
    Agent[None, VerifierVerdict]
        The agent, to be run once.
    """

    agent: Agent[None, VerifierVerdict] = _agent(
        capabilities=[_FigureCoordinates(model)],
        check_retries=check_retries,
        instructions=instructions,
        model=model,
        output_type=VerifierVerdict if context.styles else TextOnlyVerifierVerdict,
    )

    @agent.output_validator
    def check_verdict(
        run: RunContext[None], verdict: VerifierVerdict
    ) -> VerifierVerdict:
        """Check a verdict's correction and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        verdict
            The verifier's verdict.

        Returns
        -------
        VerifierVerdict
            The verdict, when it has no correction, its correction passes every
            check, its correction gives only non-strict failures that were on the
            correction before, or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the correction back.
        """

        label = _page_label(context)
        if verdict.corrected is None:
            logger.info(
                "{label}: the verifier {outcome}",
                label=label,
                outcome="passed the extraction"
                if verdict.passed
                else f"found {len(verdict.problems)} problems and gave no correction",
            )
            return verdict

        ruling = retry_rule.decide(
            run_checks(verdict.corrected, context, page_text),
            kept="the correction is not applied",
            run=run,
            subject=f"{label}: the correction in verdict",
        )
        if ruling.outcome == "sent_back":
            raise ModelRetry(
                "Your corrected extraction does not pass every check. Give the whole "
                "verdict again.\n" + failure_groups(ruling.send_back, shown="the page")
            )
        return verdict

    return agent
