"""Translation's prompts: the requests that translate a batch of texts.

A translation request carries only text: a batch of the document's texts in reading
order, one per line as JSON with a local ID, the language and the text, so each text
comes with its neighbors as context. Its instructions say to translate each text into
the language ``translate_to`` names, by its BCP-47 tag, keeping the text's meaning,
numbers and names. The user's translation instructions come last. The answer gives
each ID its translation.

The plain versions of translations are asked for with assembly's plain-version
request (`pydelity.assembling.prompts.plain_request`), under the user's translation
instructions.

No prompt names a language, a document type or a writing direction as a default.
"""

# Standard Library
from dataclasses import dataclass

# Package Library
from pydelity.assembling.prompts import PlainBatch
from pydelity.verifying.prompts import json_line, with_user_instructions

# The version of the prompts. Increase it whenever the text of the instructions or of
# the content sent changes, so a saved answer made with the older prompts is asked for
# again.
PROMPT_VERSION = 1


@dataclass(frozen=True)
class TranslationPrompts:
    """The instructions and text of a translation request.

    Attributes
    ----------
    system_message
        The instructions.
    text
        The request's only content. Its first line names the request.
    """

    system_message: str
    text: str


def translation_request(
    batch: PlainBatch, *, instructions: str | None, translate_to: str
) -> TranslationPrompts:
    """Write the messages of a translation request.

    Parameters
    ----------
    batch
        The texts to send.
    instructions
        The user's translation instructions, or ``None``.
    translate_to
        The language to translate into, as a BCP-47 tag.

    Returns
    -------
    TranslationPrompts
        The instructions and the text, which lists each text as one line of JSON
        that starts with its ID.
    """

    lines = "\n".join(
        json_line({"id": sent.id, "language": sent.language, "text": sent.text})
        for sent in batch.texts
    )
    return TranslationPrompts(
        system_message=translator_instructions(instructions, translate_to=translate_to),
        text=f"Translation into {translate_to}, batch {batch.number} of "
        f"{batch.total}.\n\nThe texts, one per line:\n{lines}",
    )


def translator_instructions(instructions: str | None, *, translate_to: str) -> str:
    """Write the translation requests' instructions, the same for every batch.

    Parameters
    ----------
    instructions
        The user's translation instructions, or ``None``.
    translate_to
        The language to translate into, as a BCP-47 tag.

    Returns
    -------
    str
        The task, the format of the texts and the answer, and the user's
        instructions when set.
    """

    system_message = (
        "You translate texts copied from a PDF as printed. Translate each text into "
        f"the language whose BCP-47 tag is {translate_to}, keeping its meaning, its "
        "numbers and its names. The texts come in reading order: use the texts "
        "around each one as context, and keep each text's words in its own "
        "translation.\n\n"
        "What you get. The texts come one per line as JSON, each with its ID, its "
        "language as a BCP-47 tag or null, and the text.\n\n"
        "Your answer. Give every ID once, with the text's translation. Add no other "
        "ID.\n\n"
        "Your answer is checked by code for consistency, and you will be told what "
        "to fix if a check fails."
    )
    return with_user_instructions(system_message, instructions, subject="translation")
