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
from functools import partial

# Package Library
from pydelity.assembling.llm import (
    Accepted,
    AnswerReview,
    StepModel,
    ask,
    batch_messages,
)
from pydelity.assembling.prompts import PlainBatch
from pydelity.assembling.schemas import AnswerVerification
from pydelity.review import TranslationCheckName
from pydelity.translating.agents import create_translation_agent, translation_label
from pydelity.translating.schemas import (
    TextOnlyTranslationVerifierVerdict,
    TranslationAnswer,
    TranslationVerifierVerdict,
)
from pydelity.translating.validators import check_results, run_checks

# The name of translation's agent that translates a batch, in the ledger and in errors.
TRANSLATOR = "translator"


async def ask_translator(
    batch: PlainBatch, *, model: StepModel, translate_to: str
) -> Accepted[TranslationAnswer, TranslationCheckName]:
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
    Accepted[TranslationAnswer, TranslationCheckName]
        The accepted answer, the number of answers and the check's failures on it.

    Raises
    ------
    ProviderError
        If a request fails after the provider retries.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format.
    """

    instructions, content = batch_messages(
        batch=batch,
        instructions=model.settings.instructions,
        review=None,
        step=model.step,
        translate_to=translate_to,
    )
    return await ask(
        partial(
            create_translation_agent,
            batch=batch,
            instructions=instructions,
            translate_to=translate_to,
        ),
        agent=TRANSLATOR,
        content=content,
        model=model,
        target=batch._target,
        where=f"{translation_label(batch, translate_to=translate_to)}, {TRANSLATOR}",
    )


async def verify_translations(
    batch: PlainBatch,
    *,
    answer: TranslationAnswer,
    model: StepModel,
    shown: str,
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
    shown
        The submitted answer with its current failures.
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

    instructions, content = batch_messages(
        batch=batch,
        instructions=model.settings.instructions,
        review=shown,
        step=model.step,
        translate_to=translate_to,
    )
    return await AnswerReview(
        about=translation_label(batch, translate_to=translate_to),
        answer=answer,
        checks=lambda corrected: run_checks(
            answer=corrected, original=answer, texts=batch.texts
        ),
        model=model,
        results=check_results,
        shown="the texts",
        target=batch._target,
        verdict_type=TranslationVerifierVerdict
        if batch.styles
        else TextOnlyTranslationVerifierVerdict,
        verification_type=AnswerVerification[TranslationVerifierVerdict],
    ).run(content, instructions=instructions)
