"""Asking the model to translate a batch of texts.

A translation request carries one text part with a batch of texts, then a cache point,
so retries read all of it from the provider's prompt cache. Anthropic requests also
cache the instructions, which are the same for every batch of a run. OpenAI caches
such prefixes itself. Requests run through assembly's `run_agent` with translation's
`StepModel`, so their errors are `TranslationError`s. The plain versions of
translations are asked for with assembly's `ask_simplifier`, with the same model.
"""

# Standard Library
from dataclasses import dataclass

# Third Party Library
from pydantic_ai.messages import CachePoint

# Package Library
from pydelity.assembling.llm import StepModel, run_agent
from pydelity.assembling.prompts import PlainBatch
from pydelity.review import CheckFailure, TranslationCheckName
from pydelity.translating.agents import create_translation_agent, translation_label
from pydelity.translating.prompts import translation_request
from pydelity.translating.schemas import TranslationAnswer
from pydelity.translating.validators import run_checks

# The name of translation's agent that translates a batch, in the ledger and in errors.
TRANSLATOR = "translator"


@dataclass(frozen=True)
class BatchResult:
    """The translator's accepted answer for a batch.

    Attributes
    ----------
    answer
        The accepted answer.
    attempts
        How many answers the model gave: 1 plus the retries used.
    failures
        The check's failures on the accepted answer.
    """

    answer: TranslationAnswer
    attempts: int
    failures: dict[TranslationCheckName, list[CheckFailure]]


async def ask_translator(
    batch: PlainBatch, *, model: StepModel, translate_to: str
) -> BatchResult:
    """Ask the model to translate a batch of texts, with the check enforced.

    Parameters
    ----------
    batch
        The texts to send.
    model
        Translation's model and settings. Requests are recorded for the translator
        with no page and the target ``batch <n>``.
    translate_to
        The language to translate into, as a BCP-47 tag.

    Returns
    -------
    BatchResult
        The accepted answer, the number of answers and the check's failures on it.

    Raises
    ------
    ProviderError
        If a request fails after the provider retries.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format.
    """

    prompts = translation_request(
        batch, instructions=model.settings.instructions, translate_to=translate_to
    )
    created = create_translation_agent(
        batch=batch,
        check_retries=model.settings.check_retries,
        instructions=prompts.system_message,
        model=model.model.for_target(
            agent=TRANSLATOR, page_index=None, target=f"batch {batch.number}"
        ),
        translate_to=translate_to,
    )
    result = await run_agent(
        created,
        content=[prompts.text, CachePoint()],
        model=model,
        where=f"{translation_label(batch, translate_to=translate_to)}, {TRANSLATOR}",
    )
    return BatchResult(
        answer=result.output,
        attempts=result.usage.requests,
        failures=run_checks(result.output, batch.texts),
    )
