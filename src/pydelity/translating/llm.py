"""Asking the model to translate a batch of texts.

A translation request carries one text part with a batch of texts, then a cache point,
so retries read all of it from the provider's prompt cache. Anthropic requests also
cache the instructions, which are the same for every batch of a run. Google and
OpenAI cache such prefixes themselves. Requests run through assembly's `run_agent`
with translation's `StepModel`, so their errors are `TranslationError`s. The plain
versions of translations are asked for with assembly's `ask_simplifier`, with the same
model.

While translation's verifier is on, a verifier request reviews each batch's answer: the
batch's request without its cache point, then the answer and the check failures it
still has, then a cache point. Its correction is used only when it passes the check.
The plain versions of translations are reviewed with assembly's `verify_plain`.
"""

# Standard Library
from dataclasses import dataclass

# Third Party Library
from pydantic_ai.messages import CachePoint

# Package Library
from pydelity.assembling.agents import create_verifier_agent
from pydelity.assembling.llm import VERIFIER, StepModel, run_agent
from pydelity.assembling.prompts import PlainBatch, review_text, verifier_instructions
from pydelity.assembling.schemas import AnswerVerification
from pydelity.review import CheckFailure, TranslationCheckName
from pydelity.translating.agents import create_translation_agent, translation_label
from pydelity.translating.prompts import translation_request, translator_instructions
from pydelity.translating.schemas import (
    TextOnlyTranslationAnswer,
    TextOnlyTranslationVerifierVerdict,
    TranslationAnswer,
    TranslationVerifierVerdict,
)
from pydelity.translating.validators import check_results, run_checks
from pydelity.utils.check_retries import RetryRule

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
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        The check's failures on the accepted answer, each with its
        ``left_because``.
    """

    answer: TranslationAnswer
    attempts: int
    exhausted_strict: list[str]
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
    retry_rule: RetryRule[TranslationCheckName] = RetryRule()
    created = create_translation_agent(
        batch=batch,
        check_retries=model.settings.check_retries,
        instructions=prompts.system_message,
        model=model.model.for_target(
            agent=TRANSLATOR,
            batch=(batch.number, batch.total),
            page_index=None,
            target=f"batch {batch.number}",
        ),
        retry_rule=retry_rule,
        translate_to=translate_to,
    )
    result = await run_agent(
        created,
        content=[prompts.user_message, CachePoint()],
        model=model,
        where=f"{translation_label(batch, translate_to=translate_to)}, {TRANSLATOR}",
    )
    return BatchResult(
        answer=result.output,
        attempts=result.usage.requests,
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


async def verify_translations(
    batch: PlainBatch,
    *,
    answer: TranslationAnswer,
    model: StepModel,
    translate_to: str,
) -> AnswerVerification[TranslationVerifierVerdict]:
    """Ask the verifier to review a batch's translations, with the check enforced.

    Parameters
    ----------
    batch
        The texts sent. With its ``styles`` off, the verifier is shown the answer
        without its style fields and answers with
        `TextOnlyTranslationVerifierVerdict`.
    answer
        The translator's accepted answer.
    model
        Translation's model and settings. Requests are recorded for the verifier
        with no page and the target ``batch <n>``.
    translate_to
        The language translated into, as a BCP-47 tag.

    Returns
    -------
    AnswerVerification[TranslationVerifierVerdict]
        The review, with whether its correction is used: only when it passes the
        check.

    Raises
    ------
    ProviderError
        If a request fails after the provider retries.
    TranslationError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    """

    def check_correction(
        verdict: TranslationVerifierVerdict,
    ) -> dict[TranslationCheckName, list[CheckFailure]]:
        """Run the check on the verdict's correction, if it has one."""

        corrected = verdict.corrected
        if corrected is None:
            return {}
        return run_checks(answer=corrected, original=answer, texts=batch.texts)

    label = f"{translation_label(batch, translate_to=translate_to)}, {VERIFIER}"
    retry_rule: RetryRule[TranslationCheckName] = RetryRule()
    created = create_verifier_agent(
        check_retries=model.settings.check_retries,
        correction_failures=check_correction,
        instructions=verifier_instructions(
            translator_instructions(
                None, styles=batch.styles, translate_to=translate_to
            ),
            instructions=model.settings.instructions,
            subject=model.step,
        ),
        label=label,
        model=model.model.for_target(
            agent=VERIFIER,
            batch=(batch.number, batch.total),
            page_index=None,
            target=f"batch {batch.number}",
        )._reviewing(answer),
        retry_rule=retry_rule,
        shown="the texts",
        verdict_type=TranslationVerifierVerdict
        if batch.styles
        else TextOnlyTranslationVerifierVerdict,
    )
    request = translation_request(batch, instructions=None, translate_to=translate_to)
    # A saved answer reads back with its style fields as null, so it is shown as the
    # answer format of the request.
    shown = (
        answer
        if batch.styles
        else TextOnlyTranslationAnswer.model_validate(answer.model_dump())
    )
    result = await run_agent(
        created,
        content=[
            request.user_message,
            review_text(shown, failures=run_checks(answer, batch.texts)),
            CachePoint(),
        ],
        model=model,
        where=label,
    )
    verdict, attempts = result.output, result.usage.requests
    checks = check_results(
        {} if verdict.corrected is None else retry_rule.kept, attempts=attempts
    )
    applied = verdict.corrected is not None and all(check.passed for check in checks)
    return AnswerVerification[TranslationVerifierVerdict](
        attempts=attempts,
        correction_applied=applied,
        correction_failures=[]
        if applied
        else [check for check in checks if not check.passed],
        verdict=verdict,
    )
