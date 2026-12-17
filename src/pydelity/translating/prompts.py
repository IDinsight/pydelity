"""Translation's prompts: the requests that translate a batch of texts.

A translation request carries only text: a batch of the document's texts in reading
order, one per line as JSON with a local ID, the language, the text and, for a text
printed with styles, its styled stretches, so each text comes with its neighbors as
context. Its instructions say to translate each text into the language
``translate_to`` names, by its BCP-47 tag, keeping the text's meaning, numbers and
names. The user's translation instructions come last. The answer gives each ID its
translation, and the translation's styles as pieces. The model decides which words of
the translation carry the styles. With the ``styles`` setting off, the request carries
no stretches and its instructions and answer format say nothing of styles.

The plain versions of translations are asked for with assembly's plain-version
request (`pydelity.assembling.prompts.plain_request`), under the user's translation
instructions.

No prompt names a language, a document type or a writing direction as a default.
"""

# Package Library
from pydelity.assembling.prompts import TEXT_STYLES, PlainBatch, text_line
from pydelity.utils.prompts import PromptPair
from pydelity.verifying.prompts import with_user_instructions

# The version of the prompts. Increase it whenever the text of the instructions or of
# the content sent changes, so a saved answer made with the older prompts is asked for
# again.
PROMPT_VERSION = 1


def translation_request(
    batch: PlainBatch, *, instructions: str | None, translate_to: str
) -> PromptPair:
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
    PromptPair
        The instructions and the request's only content, whose first line names the
        request and which lists each text as one line of JSON that starts with its ID,
        from `pydelity.assembling.prompts.text_line`.
    """

    lines = "\n".join(text_line(sent, styles=batch.styles) for sent in batch.texts)
    return PromptPair(
        system_message=translator_instructions(
            instructions, styles=batch.styles, translate_to=translate_to
        ),
        user_message=f"Translation into {translate_to}, batch {batch.number} of "
        f"{batch.total}.\n\nThe texts, one per line:\n{lines}",
    )


def translator_instructions(
    instructions: str | None, *, styles: bool, translate_to: str
) -> str:
    """Write the translation requests' instructions, the same for every batch.

    Parameters
    ----------
    instructions
        The user's translation instructions, or ``None``.
    styles
        Whether the texts come with their styled stretches and the answer gives the
        translations' styles, from the ``styles`` setting.
    translate_to
        The language to translate into, as a BCP-47 tag.

    Returns
    -------
    str
        The task, the format of the texts and the answer, and the user's
        instructions when set.
    """

    given = (
        "What you get. The texts come one per line as JSON, each with its ID, its "
        "language as a BCP-47 tag or null, and the text."
    )
    answer = (
        "Your answer. Give every ID once, with the text's translation. Add no other ID."
    )
    if styles:
        given += f" {TEXT_STYLES}"
        answer += (
            " In translation_styles, give the translation's words the styles of the "
            "words they translate: list the translation's pieces in order, split "
            "wherever the style changes, each with its characters and its whole "
            "style, so that the pieces' texts joined give the translation character "
            "for character. Give translation_styles null when no word of the "
            "translation is styled. Never write a style as a mark in the translation."
        )
    system_message = (
        "You translate texts copied from a PDF as printed. Translate each text into "
        f"the language whose BCP-47 tag is {translate_to}, keeping its meaning, its "
        "numbers and its names. The texts come in reading order: use the texts "
        "around each one as context, and keep each text's words in its own "
        "translation.\n\n"
        f"{given}\n\n{answer}\n\n"
        "Your answer is checked by code for consistency, and you will be told what "
        "to fix if a check fails."
    )
    return with_user_instructions(system_message, instructions, subject="translation")
