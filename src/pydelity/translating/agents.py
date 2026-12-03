"""Translation's agent, which translates one batch of texts.

The agent's output validator runs the check on each answer. While retries remain, an
answer that fails it is sent back with a message listing every failure. The answer
given at the last allowed attempt is accepted as it is, and the caller keeps it with
its failures listed.
"""

# Third Party Library
from loguru import logger
from pydantic_ai import Agent, ModelRetry, RunContext

# Package Library
from pydelity.assembling.prompts import PlainBatch
from pydelity.providers.factory import structured_output
from pydelity.providers.ledger_model import LedgerModel
from pydelity.translating.schemas import TranslationAnswer
from pydelity.translating.validators import retry_message, run_checks


def create_translation_agent(
    *,
    batch: PlainBatch,
    check_retries: int,
    instructions: str,
    model: LedgerModel,
    translate_to: str,
) -> Agent[None, TranslationAnswer]:
    """Create the agent that translates one batch of texts.

    Parameters
    ----------
    batch
        The texts sent, which answers are checked against.
    check_retries
        How many times the model may answer again. An answer that does not match
        `TranslationAnswer` also uses one.
    instructions
        The request's instructions.
    model
        The model, wrapped for this batch and the translator.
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
        output_type=structured_output(model, TranslationAnswer),
        retries={"output": check_retries},
    )
    label = f"{translation_label(batch, translate_to=translate_to)}, translator"

    @created.output_validator
    def check_answer(
        run: RunContext[None], answer: TranslationAnswer
    ) -> TranslationAnswer:
        """Run the check on an answer and ask for a corrected one if it fails.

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
            If the answer fails the check and retries remain.
        """

        failures = run_checks(answer, batch.texts)
        count = sum(len(found) for found in failures.values())
        number = run.retry + 1
        if not count:
            logger.info(
                "{label}: answer {number} passed the check", label=label, number=number
            )
            return answer
        for found in failures.values():
            for failure in found:
                logger.debug("  {message}", message=failure.message)
        if run.last_attempt:
            logger.info(
                "{label}: answer {number} has {count} check failures and no retries "
                "are left; the batch is kept and its failures are listed",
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
        raise ModelRetry(retry_message(failures))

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
