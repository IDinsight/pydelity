"""Translation's check on a batch of translations.

Pydantic checks only an answer's shape. The ``translations`` check tests the IDs,
blanks and style pieces of a batch. It does not judge the wording or which words
carry styles. Each list entry and table cell is a text of its own. When retries
run out, a missing translation or a blank that loses text is listed and left out.
A translation whose pieces do not join to it keeps no styles.

The plain versions of translations get assembly's ``plain_versions`` check
(`pydelity.assembling.validators.run_plain_checks`).

While retries remain, an answer that fails the check is sent back to the model. The
check returns every failure it finds, so one retry message can name them all. A
failure gives the text's ID in ``details``.
"""

# Standard Library
from collections import Counter
from collections.abc import Mapping, Sequence

# Package Library
from pydelity.assembling.schemas import PlainSent, TranslationCheckResult
from pydelity.assembling.validators import blank_replacement
from pydelity.review import CheckFailure, TranslationCheckName, with_condition
from pydelity.translating.schemas import TranslationAnswer
from pydelity.utils.check_retries import failure_groups


def _failure(message: str, *, condition: str, text_id: str) -> CheckFailure:
    """Make a ``translations`` failure whose message starts with the check's name.

    Parameters
    ----------
    message
        What is wrong.
    condition
        The cause when the same check can fail in several ways at this location.
    text_id
        The ID of the text the problem is about.

    Returns
    -------
    CheckFailure
        The failure, on no single page, which is strict, with no ``left_because``.
    """

    return with_condition(
        CheckFailure(
            details={"id": text_id},
            left_because=None,
            message=f"translations: {message}",
            page_index=None,
            strict=True,
        ),
        condition,
    )


def check_results(
    failures: Mapping[TranslationCheckName, list[CheckFailure]], *, attempts: int
) -> list[TranslationCheckResult]:
    """Record each check's result on an answer, in the order the checks run.

    Parameters
    ----------
    failures
        Each check's failures on the answer, from `run_checks`.
    attempts
        How many answers the model gave.

    Returns
    -------
    list[TranslationCheckResult]
        The results for the answer file's ``checks``.
    """

    return [
        TranslationCheckResult(
            attempts=attempts,
            failures=failures[name],
            name=name,
            passed=not failures[name],
        )
        for name in failures
    ]


def check_translations(
    answer: TranslationAnswer,
    texts: Sequence[PlainSent],
    *,
    original: TranslationAnswer | None = None,
) -> list[CheckFailure]:
    """Check that every text sent gets one translation, and no other text does.

    The style pieces of each translation must join to it. An empty list of pieces
    counts as none.

    Parameters
    ----------
    answer
        The batch's answer.
    texts
        The texts sent.
    original
        The answer under review when checking a proposed correction.

    Returns
    -------
    list[CheckFailure]
        One failure per translation for an ID not sent, then one per ID sent that is
        given more than once or not at all, in the order the texts were sent, then
        failures for blanks that lose text and for mismatched style pieces.
    """

    sent = {text.id: text.text for text in texts}
    previous: dict[str, str] = {}
    if original is not None:
        # A duplicate can survive exhaustion. The first version takes priority.
        for text in original.texts:
            previous.setdefault(text.id, text.translation)

    counts = Counter(text.id for text in answer.texts)
    failures = [
        _failure(
            condition="unknown_id",
            message=f"texts[{index}] names {text.id}, which is not a text in this "
            "batch. Give translations only for the IDs listed",
            text_id=text.id,
        )
        for index, text in enumerate(answer.texts)
        if text.id not in sent
    ]
    for text_id in sent:
        count = counts[text_id]
        if count > 1:
            failures.append(
                _failure(
                    condition="duplicate_id",
                    message=f"{text_id} is given {count} times in texts. Give each ID "
                    "once",
                    text_id=text_id,
                )
            )
        elif not count:
            failures.append(
                _failure(
                    condition="missing_id",
                    message=f"{text_id} has no translation. Give every ID listed",
                    text_id=text_id,
                )
            )
    failures += [
        _failure(
            condition="blank_translation",
            message=f"{text.id} has a blank translation. Give the full translation",
            text_id=text.id,
        )
        for text in answer.texts
        if text.id in sent
        and blank_replacement(
            plain=False,
            previous=previous.get(text.id),
            source=sent[text.id],
            value=text.translation,
        )
    ]
    failures += [
        _failure(
            condition="translation_styles",
            message=f"{text.id} has translation_styles whose pieces do not join to its "
            "translation. Split the translation itself into pieces, so that joined "
            "they give it character for character, spaces and line breaks included",
            text_id=text.id,
        )
        for text in answer.texts
        if text.translation_styles
        and "".join(piece.text for piece in text.translation_styles) != text.translation
    ]
    return failures


def retry_message(failures: Mapping[TranslationCheckName, list[CheckFailure]]) -> str:
    """Write the message that sends an answer back to the model.

    Parameters
    ----------
    failures
        Each check's failures to send back, from the retry rule's
        `pydelity.utils.check_retries.Ruling.send_back`.

    Returns
    -------
    str
        A line asking for the whole answer again, then the failures in groups, one
        per line.
    """

    return (
        "Your answer has problems that can be checked without reading the texts. "
        "Answer again with the whole answer.\n"
        + failure_groups(failures, shown="the texts")
    )


def run_checks(
    answer: TranslationAnswer,
    texts: Sequence[PlainSent],
    *,
    original: TranslationAnswer | None = None,
) -> dict[TranslationCheckName, list[CheckFailure]]:
    """Run the check on a batch of translations.

    Parameters
    ----------
    answer
        The batch's answer.
    texts
        The texts sent.
    original
        The answer under review when checking a proposed correction.

    Returns
    -------
    dict[TranslationCheckName, list[CheckFailure]]
        The ``translations`` check's failures, empty when it passed.
    """

    return {
        "translations": check_translations(
            answer=answer, original=original, texts=texts
        )
    }
