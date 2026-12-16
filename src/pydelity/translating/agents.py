"""Translation's agent, which translates one batch of texts.

The agent's output validator runs the check on each answer, and the request's
`RetryRule` decides whether it goes back. The check's failures are all strict, so
while retries remain an answer that fails it is sent back with a message listing its
failures. The answer given at the last allowed attempt is accepted as it is, and the
caller keeps it with its failures listed.
"""

# Third Party Library
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.assembling.prompts import PlainBatch
from pydelity.providers.factory import structured_output
from pydelity.providers.ledger_model import LedgerModel
from pydelity.review import TranslationCheckName
from pydelity.translating.schemas import TextOnlyTranslationAnswer, TranslationAnswer
from pydelity.translating.validators import retry_message, run_checks
from pydelity.utils.check_retries import RetryRule


def create_translation_agent(  # noqa: PLR0913 - the request's parts and checks
    *,
    batch: PlainBatch,
    check_retries: int,
    instructions: str,
    model: LedgerModel,
    retry_rule: RetryRule[TranslationCheckName],
    translate_to: str,
) -> Agent[None, TranslationAnswer]:
    """Create the agent that translates one batch of texts.

    Parameters
    ----------
    batch
        The texts sent, which answers are checked against. With its ``styles`` off,
        the model answers with `TextOnlyTranslationAnswer`.
    check_retries
        How many times the model may answer again. An answer that does not match
        the answer format also uses one.
    instructions
        The request's instructions.
    model
        The model, wrapped for this batch and the translator.
    retry_rule
        The request's retry rule, which decides whether an answer goes back.
    translate_to
        The language translated into, as a BCP-47 tag, for the log.

    Returns
    -------
    Agent[None, TranslationAnswer]
        The agent, to be run once.
    """

    created: Agent[None, TranslationAnswer] = Agent(
        model,
        instructions=instructions,
        output_type=structured_output(
            model, TranslationAnswer if batch.styles else TextOnlyTranslationAnswer
        ),
        retries={"output": check_retries},
    )
    label = f"{translation_label(batch, translate_to=translate_to)}, translator"

    @created.output_validator
    def check_answer(
        run: RunContext[None], answer: TranslationAnswer
    ) -> TranslationAnswer:
        """Run the check on an answer and send it back if the retry rule says so.

        Parameters
        ----------
        run
            The run's context, for the retry count.
        answer
            The model's answer.

        Returns
        -------
        TranslationAnswer
            The answer, when it passes the check or no retries are left.

        Raises
        ------
        ModelRetry
            If the retry rule sends the answer back.
        """

        ruling = retry_rule.decide(
            run_checks(answer, batch.texts),
            kept="the batch is kept and its failures are listed",
            run=run,
            subject=f"{label}: answer",
        )
        if ruling.outcome == "sent_back":
            raise ModelRetry(retry_message(ruling.send_back))
        return answer

    return created


def translation_label(batch: PlainBatch, *, translate_to: str) -> str:
    """Name a batch of translations for log lines and errors.

    Parameters
    ----------
    batch
        The batch.
    translate_to
        The language translated into, as a BCP-47 tag.

    Returns
    -------
    str
        Such as ``Translation into fr, batch 2 of 5``.
    """

    return f"Translation into {translate_to}, batch {batch.number} of {batch.total}"
