"""Translation's check on a batch of translations.

Pydantic checks only an answer's shape. The ``translations`` check tests only that
every text sent gets exactly one translation, that no translation names a text not
sent, and that each translation's style pieces join to it. Nothing checks what a
translation says or which of its words carry styles. Each list entry and table cell is
a text of its own, so a list or table keeps its entries and cells. A batch that still
fails the check when the retries run out is used. A text it gives no translation keeps
none and is listed, and a translation whose pieces do not join to it keeps no styles.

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
from pydelity.review import CheckFailure, TranslationCheckName
from pydelity.translating.schemas import TranslationAnswer
from pydelity.utils.check_retries import failure_groups


def _failure(message: str, *, text_id: str) -> CheckFailure:
    """Make a ``translations`` failure whose message starts with the check's name.

    Parameters
    ----------
    message
        What is wrong.
    text_id
        The ID of the text the problem is about.

    Returns
    -------
    CheckFailure
        The failure, on no single page, which is strict, with no ``left_because``.
    """

    return CheckFailure(
        details={"id": text_id},
        left_because=None,
        message=f"translations: {message}",
        page_index=None,
        strict=True,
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
    answer: TranslationAnswer, texts: Sequence[PlainSent]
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

    Returns
    -------
    list[CheckFailure]
        One failure per translation for an ID not sent, then one per ID sent that is
        given more than once or not at all, in the order the texts were sent, then
        one per translation whose pieces do not join to it, in the answer's order.
    """

    sent = [text.id for text in texts]
    known = set(sent)
    counts = Counter(text.id for text in answer.texts)
    failures = [
        _failure(
            f"texts[{index}] names {text.id}, which is not a text in this batch. "
            "Give translations only for the IDs listed",
            text_id=text.id,
        )
        for index, text in enumerate(answer.texts)
        if text.id not in known
    ]
    for text_id in sent:
        count = counts[text_id]
        if count > 1:
            failures.append(
                _failure(
                    f"{text_id} is given {count} times in texts. Give each ID once",
                    text_id=text_id,
                )
            )
        elif not count:
            failures.append(
                _failure(
                    f"{text_id} has no translation. Give every ID listed",
                    text_id=text_id,
                )
            )
    failures += [
        _failure(
            f"{text.id} has translation_styles whose pieces do not join to its "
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
    answer: TranslationAnswer, texts: Sequence[PlainSent]
) -> dict[TranslationCheckName, list[CheckFailure]]:
    """Run the check on a batch of translations.

    Parameters
    ----------
    answer
        The batch's answer.
    texts
        The texts sent.

    Returns
    -------
    dict[TranslationCheckName, list[CheckFailure]]
        The ``translations`` check's failures, empty when it passed.
    """

    return {"translations": check_translations(answer, texts)}
