"""Translation: every text of ``document.json`` in the language ``translate_to`` names.

The translations' fingerprint covers the fingerprint of the assembly they were made
for, ``translate_to``, ``plain_text``, and translation's model, settings, instructions
and prompt version. When ``document.json``'s translations have a matching fingerprint
and ``overwrite`` is not set, the file is used as it is.

Otherwise every text gets its translation. A text whose language and script already
match ``translate_to`` is not sent: its translation is a copy of it. Every other text's
translation is found by a key made from the text, its language and what else a
translation depends on, in the answers saved in ``translation/``, so a batch's other
texts do not matter. The texts with no saved translation go to the model in batches,
each text and language once, in reading order. A text the model misses has no
translation and is listed.

While ``plain_text`` is on, each translation gets a plain version from assembly's
plain-version requests, made with translation's model, settings and instructions and
saved in ``translation/`` too. While it is off, nothing is asked, and each translation
keeps the plain version ``document.json`` held for it unless ``overwrite`` is set.

Each answer file is written as soon as its answer is accepted, so a run that stops
keeps the answers it has. With ``overwrite`` set, ``translation/`` is emptied before
the first request. ``document.json`` is then written again, with translation's review
issues after assembly's.
"""

# Standard Library
import asyncio
import json
import math
import textwrap

from collections.abc import Callable, Coroutine, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

# Third Party Library
import langcodes

from loguru import logger

# Package Library
from pydelity.assembling.assembly import DOCUMENT_FILE_NAME, PlannedBatch
from pydelity.assembling.chains import map_texts, unit_texts
from pydelity.assembling.llm import StepModel, ask_simplifier
from pydelity.assembling.prompts import (
    PLAIN_BATCH_CHARS,
    PlainBatch,
    plain_batches,
    plain_request,
    simplifier_instructions,
)
from pydelity.assembling.prompts import PROMPT_VERSION as PLAIN_PROMPT_VERSION
from pydelity.assembling.schemas import (
    AnswerKind,
    AnswerRecord,
    AssemblyCheckResult,
    DocumentFile,
    PlainAnswer,
    PlainAnswerFile,
    PlainInputs,
    PlainSent,
    Text,
    TranslationCheckResult,
    TranslationInputs,
    TranslationRecord,
    TranslationSettings,
    Unit,
)
from pydelity.assembling.validators import check_results as plain_check_results
from pydelity.assembling.validators import run_plain_checks
from pydelity.config.schemas import Config
from pydelity.costs.budget import AssemblyRequestSize
from pydelity.review import ReviewIssue
from pydelity.schema_versions import (
    DOCUMENT_SCHEMA_VERSION,
    TRANSLATION_ANSWER_SCHEMA_VERSION,
)
from pydelity.surveying.schemas import Facts
from pydelity.translating.llm import ask_translator
from pydelity.translating.prompts import (
    PROMPT_VERSION,
    translation_request,
    translator_instructions,
)
from pydelity.translating.schemas import (
    TranslationAnswer,
    TranslationAnswerFile,
    TranslationBatchInputs,
)
from pydelity.translating.validators import check_results, run_checks
from pydelity.utils.answers import (
    answer_file_name,
    clear_answers,
    load_answers,
    save_answer,
)
from pydelity.utils.files import write_model_atomic
from pydelity.utils.fingerprints import fingerprint

# What one page adds to the translation requests, in characters, besides its
# text-layer characters, for the estimate before the page files exist: the ID,
# language and JSON of each of its texts.
_PAGE_CHARS = 2_000

# The kind of the answer file of a batch of translations' plain versions, the start of
# its name.
_PLAIN_KIND = "plain"

# The kind of a batch of translations' answer file, the start of its name.
_TRANSLATION_KIND = "translation"

# The folder in the output folder that holds translation's answer files.
TRANSLATION_FOLDER_NAME = "translation"


@dataclass(frozen=True)
class _Found:
    """A text's answer in a saved answer file, found by the text's key.

    Attributes
    ----------
    fingerprint
        The fingerprint of the batch whose answer holds it.
    given
        Whether the answer gives the text's ID. A text the model missed has no
        answer, and is not sent again while the answer file is kept.
    value
        The translation or plain version, or ``None`` when it is not given, or when a
        plain version is the text itself.
    """

    fingerprint: str
    given: bool
    value: str | None


class _Translator:
    """Gives texts their translations and plain versions, and notes who holds them.

    Attributes
    ----------
    copied
        How many texts were copied as their translation, already in the language.
    found
        Each text's translation in the answers, by the text's key.
    holders
        The first unit that holds each text sent for its translation, by the text's
        key.
    plain_found
        Each translation's plain version in the answers, by the translation's key.
    plain_holders
        The first unit that holds each translation sent for its plain version, by
        the translation's key.
    """

    def __init__(  # noqa: PLR0913 - the lookups of both kinds of answer
        self,
        *,
        base: TranslationBatchInputs,
        found: dict[str, _Found],
        held: Mapping[str, str],
        plain_base: PlainInputs,
        plain_found: dict[str, _Found],
        plain_text: bool,
        translate_to: str,
    ) -> None:
        """Keep the lookups.

        Parameters
        ----------
        base
            What every batch of translations depends on, besides its texts.
        found
            Each text's translation in the answers, by the text's key.
        held
            The plain version ``document.json`` holds for each translation, used
            while ``plain_text`` is off.
        plain_base
            What every batch of plain versions depends on, besides its texts.
        plain_found
            Each translation's plain version in the answers, by the translation's
            key.
        plain_text
            Whether translations get plain versions from the answers.
        translate_to
            The language to translate into, as a BCP-47 tag.
        """

        self._base = base
        self._held = held
        self._plain_base = plain_base
        self._plain_text = plain_text
        self._translate_to = translate_to
        self.copied = 0
        self.found = found
        self.holders: dict[str, Unit] = {}
        self.plain_found = plain_found
        self.plain_holders: dict[str, Unit] = {}

    def _plain(self, translation: str, *, unit: Unit) -> str | None:
        """Return a translation's plain version, noting the unit that holds it.

        Parameters
        ----------
        translation
            The translation.
        unit
            The unit that holds its text.

        Returns
        -------
        str | None
            The plain version, the translation itself when the answer gives
            ``null``, or ``None`` when none is found or held.
        """

        if not self._plain_text:
            return self._held.get(translation)
        target = _target_text(translation, translate_to=self._translate_to)
        key = _key(target, base=self._plain_base)
        self.plain_holders.setdefault(key, unit)
        held = self.plain_found.get(key)
        if held is None or not held.given:
            return None
        return translation if held.value is None else held.value

    def changer(self, unit: Unit) -> Callable[[Text], Text]:
        """Return the change that gives each of a unit's texts its translation.

        Parameters
        ----------
        unit
            The unit.

        Returns
        -------
        Callable[[Text], Text]
            The change, for `map_texts`.
        """

        def change(text: Text) -> Text:
            """Give one text its translation and the translation's plain version."""

            translation: str | None = text.text
            if _in_language(text, translate_to=self._translate_to):
                self.copied += 1
            else:
                key = _key(text, base=self._base)
                self.holders.setdefault(key, unit)
                held = self.found.get(key)
                translation = held.value if held is not None and held.given else None
            return text.model_copy(
                update={
                    "translation": translation,
                    "translation_plain": None
                    if translation is None
                    else self._plain(translation, unit=unit),
                }
            )

        return change


def _answer_file(*, fingerprint: str, kind: str) -> str:
    """Name an answer file, relative to the output folder.

    Parameters
    ----------
    fingerprint
        The answer's fingerprint.
    kind
        What the answer is about, `_TRANSLATION_KIND` or `_PLAIN_KIND`.

    Returns
    -------
    str
        Such as ``translation/translation-5b07e1c93a2d4f68.json``.
    """

    name = answer_file_name(fingerprint=fingerprint, kind=kind)
    return f"{TRANSLATION_FOLDER_NAME}/{name}"


def _answer_fingerprint(inputs: PlainInputs | TranslationBatchInputs) -> str:
    """Return the fingerprint of what an answer file depends on.

    Parameters
    ----------
    inputs
        The answer's inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the answer file's schema
        version.
    """

    return fingerprint(
        inputs.model_dump(mode="json")
        | {"schema_version": TRANSLATION_ANSWER_SCHEMA_VERSION}
    )


async def _ask_plain(
    batches: Sequence[PlannedBatch], *, config: Config, model: StepModel
) -> dict[str, PlainAnswerFile]:
    """Ask for translations' plain versions, at most ``concurrent_requests`` at once.

    Parameters
    ----------
    batches
        The batches to ask for.
    config
        The run's settings.
    model
        Translation's model and settings.

    Returns
    -------
    dict[str, PlainAnswerFile]
        Each batch's answer file, by the batch's fingerprint, each written as soon
        as its answer is accepted.
    """

    folder = config.output_folder / TRANSLATION_FOLDER_NAME
    found: dict[str, PlainAnswerFile] = {}
    limit = asyncio.Semaphore(model.settings.concurrent_requests)

    async def simplify(planned: PlannedBatch) -> None:
        """Ask for a batch's plain versions once fewer than the limit are running."""

        async with limit:
            result = await ask_simplifier(planned.batch, model=model)
        attempts = result.attempts
        answer_file = PlainAnswerFile(
            answer=result.answer,
            answered_at=datetime.now(UTC),
            attempts=attempts,
            checks=plain_check_results(result.failures, attempts=attempts),
            fingerprint=planned.fingerprint,
            inputs=planned.inputs,
            kind=_PLAIN_KIND,
            pydelity_version=version("pydelity"),
            schema_version=TRANSLATION_ANSWER_SCHEMA_VERSION,
            verification=None,
        )
        _write_answer(answer_file, folder=folder)
        found[planned.fingerprint] = answer_file

    await _run_all([simplify(planned) for planned in batches])
    return found


async def _ask_translations(
    batches: Sequence["PlannedTranslation"],
    *,
    config: Config,
    model: StepModel,
    translate_to: str,
) -> dict[str, TranslationAnswerFile]:
    """Ask for the batches' translations, at most ``concurrent_requests`` at once.

    Parameters
    ----------
    batches
        The batches to ask for.
    config
        The run's settings.
    model
        Translation's model and settings.
    translate_to
        The language to translate into, as a BCP-47 tag.

    Returns
    -------
    dict[str, TranslationAnswerFile]
        Each batch's answer file, by the batch's fingerprint, each written as soon
        as its answer is accepted.
    """

    folder = config.output_folder / TRANSLATION_FOLDER_NAME
    found: dict[str, TranslationAnswerFile] = {}
    limit = asyncio.Semaphore(model.settings.concurrent_requests)

    async def translate(planned: PlannedTranslation) -> None:
        """Ask for a batch's translations once fewer than the limit are running."""

        async with limit:
            result = await ask_translator(
                planned.batch, model=model, translate_to=translate_to
            )
        attempts = result.attempts
        answer_file = TranslationAnswerFile(
            answer=result.answer,
            answered_at=datetime.now(UTC),
            attempts=attempts,
            checks=check_results(result.failures, attempts=attempts),
            fingerprint=planned.fingerprint,
            inputs=planned.inputs,
            kind=_TRANSLATION_KIND,
            pydelity_version=version("pydelity"),
            schema_version=TRANSLATION_ANSWER_SCHEMA_VERSION,
        )
        _write_answer(answer_file, folder=folder)
        found[planned.fingerprint] = answer_file

    await _run_all([translate(planned) for planned in batches])
    return found


def _base(config: Config, *, pdf_sha256: str) -> TranslationBatchInputs:
    """Collect what every batch of translations depends on, besides its texts.

    Parameters
    ----------
    config
        The run's settings, with ``translate_to`` set.
    pdf_sha256
        The PDF's SHA-256 hex digest.

    Returns
    -------
    TranslationBatchInputs
        The inputs, with no texts.
    """

    return TranslationBatchInputs(
        instructions=config.advanced.translation.instructions,
        model=config.translation_model.setting,
        pdf_sha256=pdf_sha256,
        prompt_version=PROMPT_VERSION,
        settings=_settings(config),
        texts=[],
        translate_to=_language(config),
    )


def _build(
    plan: "TranslationPlan",
    *,
    config: Config,
    plain_answers: Mapping[str, PlainAnswerFile],
    translation_answers: Mapping[str, TranslationAnswerFile],
) -> DocumentFile:
    """Give every text its translation and the translation's plain version.

    The checks run again on each answer used, and their failures about the
    document's texts are listed after assembly's issues.

    Parameters
    ----------
    plan
        The plan, from `plan_translation`, with no document to reuse.
    config
        The run's settings.
    plain_answers
        The plain-version answer files of translations, by fingerprint, the new ones
        included; empty while ``plain_text`` is off.
    translation_answers
        The translation answer files, by fingerprint, the new ones included.

    Returns
    -------
    DocumentFile
        The document with its translations.
    """

    document = plan.document
    translate_to = plan.inputs.translate_to
    texts = _Translator(
        base=_base(config, pdf_sha256=document.pdf_sha256),
        found=_translation_index(translation_answers),
        held={}
        if config.plain_text or config.overwrite
        else _held_plain(document, translate_to=translate_to),
        plain_base=_plain_base(config, pdf_sha256=document.pdf_sha256),
        plain_found=_plain_index(plain_answers),
        plain_text=config.plain_text,
        translate_to=translate_to,
    )
    units = [map_texts(unit, texts.changer(unit)) for unit in document.units]
    furniture = [map_texts(unit, texts.changer(unit)) for unit in document.furniture]

    records: list[AnswerRecord] = []
    issues = [issue for issue in document.issues if issue.step != "translation"]
    for name in dict.fromkeys(
        texts.found[key].fingerprint for key in texts.holders if key in texts.found
    ):
        answer_file = translation_answers[name]
        file = _answer_file(fingerprint=name, kind=_TRANSLATION_KIND)
        checks = check_results(
            run_checks(answer_file.answer, answer_file.inputs.texts),
            attempts=answer_file.attempts,
        )
        records.append(_record(checks, file=file, kind=_TRANSLATION_KIND))
        issues += _issues(
            checks,
            file=file,
            holders=texts.holders,
            kind=_TRANSLATION_KIND,
            sent=answer_file.inputs.texts,
        )
    for name in dict.fromkeys(
        texts.plain_found[key].fingerprint
        for key in texts.plain_holders
        if key in texts.plain_found
    ):
        answer_file = plain_answers[name]
        file = _answer_file(fingerprint=name, kind=_PLAIN_KIND)
        plain_checks = plain_check_results(
            run_plain_checks(answer_file.kept, answer_file.inputs.texts),
            attempts=answer_file.attempts,
        )
        records.append(_record(plain_checks, file=file, kind=_PLAIN_KIND))
        issues += _issues(
            plain_checks,
            file=file,
            holders=texts.plain_holders,
            kind=_PLAIN_KIND,
            sent=answer_file.inputs.texts,
        )

    every = [text for unit in [*units, *furniture] for text in unit_texts(unit)]
    logger.info(
        "Translation: {translated} into {language} ({copied} already in it), "
        "{plain} with a plain version, {missed} without a translation",
        copied=texts.copied,
        language=translate_to,
        missed=_count(sum(text.translation is None for text in every), "text"),
        plain=_count(sum(text.translation_plain is not None for text in every), "text"),
        translated=_count(sum(text.translation is not None for text in every), "text"),
    )
    return document.model_copy(
        update={
            "furniture": furniture,
            "issues": issues,
            "pydelity_version": version("pydelity"),
            "translation": TranslationRecord(
                answers=records,
                fingerprint=_document_fingerprint(plan.inputs),
                inputs=plan.inputs,
                language=translate_to,
                translated_at=datetime.now(UTC),
                verified=config.verify_translation
                and all(record.verification is not None for record in records),
            ),
            "units": units,
        }
    )


def _count(number: int, noun: str) -> str:
    """Write a count with its noun, adding ``s`` for any number but 1.

    Parameters
    ----------
    number
        The count.
    noun
        The noun for one.

    Returns
    -------
    str
        Such as ``1 text`` or ``3 texts``.
    """

    return f"{number} {noun}" + ("" if number == 1 else "s")


def _document_fingerprint(inputs: TranslationInputs) -> str:
    """Return the fingerprint of what ``document.json``'s translations depend on.

    Parameters
    ----------
    inputs
        The translations' inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the document's schema version.
    """

    return fingerprint(
        inputs.model_dump(mode="json") | {"schema_version": DOCUMENT_SCHEMA_VERSION}
    )


def _held_plain(document: DocumentFile, *, translate_to: str) -> dict[str, str]:
    """Collect the plain versions of translations into a language a document holds.

    Parameters
    ----------
    document
        The document.
    translate_to
        The language, as a BCP-47 tag.

    Returns
    -------
    dict[str, str]
        Each held plain version, by its translation, the first one found when the
        same translation has more than one; empty when the document's translations
        are into another language or it has none.
    """

    record = document.translation
    if record is None or record.language != translate_to:
        return {}
    held: dict[str, str] = {}
    for unit in [*document.units, *document.furniture]:
        for text in unit_texts(unit):
            if text.translation is not None and text.translation_plain is not None:
                held.setdefault(text.translation, text.translation_plain)
    return held


def _in_language(text: Text, *, translate_to: str) -> bool:
    """Tell whether a text is already in the language to translate into.

    The text's language and the target are compared by language and script, each
    with its likely script filled in, so ``fr-CA`` text counts as ``fr``. A text
    with no language, or one whose tag names no language, is not.

    Parameters
    ----------
    text
        The text.
    translate_to
        The language to translate into, as a BCP-47 tag.

    Returns
    -------
    bool
        Whether the text's language and script match the target's.

    Examples
    --------
    >>> def text(language):
    ...     return Text(language=language, plain=None, text="x", translation=None,
    ...                 translation_plain=None)
    >>> _in_language(text("fr-CA"), translate_to="fr")
    True
    >>> _in_language(text("sr"), translate_to="sr-Latn")
    False
    >>> _in_language(text("und"), translate_to="en")
    False
    """

    if text.language is None:
        return False
    try:
        language = langcodes.Language.get(text.language)
    except ValueError:
        return False
    if language.language is None:
        return False
    found = language.maximize()
    target = langcodes.Language.get(translate_to).maximize()
    return (found.language, found.script) == (target.language, target.script)


def _index(
    answers: Iterable[tuple[str, Sequence[PlainSent], Mapping[str, str | None]]],
) -> dict[str, _Found]:
    """Find each text's answer in the saved answers, by the text's key.

    Parameters
    ----------
    answers
        Each answer file's fingerprint, the texts it was sent, and what its answer
        gives each ID, the first when an ID is given more than once.

    Returns
    -------
    dict[str, _Found]
        Each text sent, by its key. When more than one answer holds the same key,
        one that gives its ID is kept over one that does not.
    """

    found: dict[str, _Found] = {}
    for name, sent_texts, given in answers:
        for sent in sent_texts:
            held = found.get(sent.key)
            if held is None or (not held.given and sent.id in given):
                found[sent.key] = _Found(
                    fingerprint=name, given=sent.id in given, value=given.get(sent.id)
                )
    return found


def _issues(
    checks: Sequence[AssemblyCheckResult | TranslationCheckResult],
    *,
    file: str,
    holders: Mapping[str, Unit],
    kind: AnswerKind,
    sent: Sequence[PlainSent],
) -> list[ReviewIssue]:
    """List a batch's check failures about texts the document holds.

    Parameters
    ----------
    checks
        Each check's result on the answer.
    file
        The answer file, relative to the output folder.
    holders
        The first unit that holds each text sent, by the text's key.
    kind
        What the answer is about, `_TRANSLATION_KIND` or `_PLAIN_KIND`.
    sent
        The texts sent.

    Returns
    -------
    list[ReviewIssue]
        One issue per failure whose ID names a text the document holds, in the
        order the checks run, on that text's first unit. Other failures are only in
        the answer's record.
    """

    by_id = {text.id: text for text in sent}
    issues = []
    for result in checks:
        for failure in result.failures:
            text = by_id.get(str(failure.details.get("id")))
            unit = None if text is None else holders.get(text.key)
            if text is None or unit is None:
                continue
            page = unit.pages[0]
            snippet = textwrap.shorten(text.text, placeholder=" ...", width=60)
            issues.append(
                ReviewIssue(
                    check=result.name,
                    details=failure.details
                    | {
                        "file": file,
                        "kind": kind,
                        "pages": unit.pages,
                        "text": text.text,
                        "unit": unit.id,
                    },
                    item_id=unit.pieces[0].item,
                    message=f"page {page + 1}: {failure.message} (unit {unit.id}, "
                    f'text "{snippet}")',
                    page_index=page,
                    step="translation",
                )
            )
    return issues


def _key(text: Text, *, base: PlainInputs | TranslationBatchInputs) -> str:
    """Return a text's key: what its translation or plain version depends on.

    Parameters
    ----------
    text
        The text.
    base
        What every batch of the kind depends on, besides its texts.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the text, its language, ``base`` and the
        answer file's schema version.
    """

    return fingerprint(
        base.model_dump(mode="json", exclude={"texts"})
        | {
            "language": text.language,
            "schema_version": TRANSLATION_ANSWER_SCHEMA_VERSION,
            "text": text.text,
        }
    )


def _language(config: Config) -> str:
    """Return the language to translate into.

    Parameters
    ----------
    config
        The run's settings.

    Returns
    -------
    str
        ``translate_to``.

    Raises
    ------
    RuntimeError
        If ``translate_to`` is not set, which the caller checks first.
    """

    if config.translate_to is None:
        raise RuntimeError("translation needs translate_to")
    return config.translate_to


def _plain_base(config: Config, *, pdf_sha256: str) -> PlainInputs:
    """Collect what every batch of translations' plain versions depends on.

    Parameters
    ----------
    config
        The run's settings.
    pdf_sha256
        The PDF's SHA-256 hex digest.

    Returns
    -------
    PlainInputs
        The inputs, with translation's model, settings and instructions and no
        texts.
    """

    return PlainInputs(
        instructions=config.advanced.translation.instructions,
        model=config.translation_model.setting,
        pdf_sha256=pdf_sha256,
        prompt_version=PLAIN_PROMPT_VERSION,
        settings=_settings(config),
        texts=[],
    )


def _plain_index(answers: Mapping[str, PlainAnswerFile]) -> dict[str, _Found]:
    """Find each translation's plain version in the saved answers, by its key.

    Parameters
    ----------
    answers
        The plain-version answer files, by fingerprint.

    Returns
    -------
    dict[str, _Found]
        Each translation sent, by its key.
    """

    entries = []
    for name, answer_file in answers.items():
        given: dict[str, str | None] = {}
        for text in answer_file.kept.texts:
            given.setdefault(text.id, text.plain)
        entries.append((name, answer_file.inputs.texts, given))
    return _index(entries)


def _plan_plain(
    document: DocumentFile,
    *,
    answers: Mapping[str, PlainAnswerFile],
    config: Config,
    found: Mapping[str, _Found],
) -> list[PlannedBatch]:
    """Find the translations with no plain version in the saved answers, in batches.

    Parameters
    ----------
    document
        The document.
    answers
        The saved plain-version answer files, by fingerprint.
    config
        The run's settings.
    found
        Each text's translation in the saved and new answers, by the text's key.

    Returns
    -------
    list[PlannedBatch]
        The batches to ask for, each translation once, in reading order of its first
        use, or nothing while ``plain_text`` is off. A text with no translation yet
        has none to send.
    """

    if not config.plain_text:
        return []
    translate_to = _language(config)
    base = _base(config, pdf_sha256=document.pdf_sha256)
    plain_base = _plain_base(config, pdf_sha256=document.pdf_sha256)
    plain_found = _plain_index(answers)
    texts: dict[str, Text] = {}
    for text in _texts(document):
        translation = _translation(
            text, base=base, found=found, translate_to=translate_to
        )
        if translation is None:
            continue
        target = _target_text(translation, translate_to=translate_to)
        key = _key(target, base=plain_base)
        if key not in plain_found:
            texts.setdefault(key, target)
    planned = []
    for batch in plain_batches(list(texts.items())):
        inputs = plain_base.model_copy(update={"texts": batch.texts})
        planned.append(
            PlannedBatch(
                batch=batch,
                fingerprint=_answer_fingerprint(inputs),
                inputs=inputs,
                saved=None,
            )
        )
    return planned


def _plan_translations(
    document: DocumentFile, *, config: Config, found: Mapping[str, _Found]
) -> list["PlannedTranslation"]:
    """Find the texts with no translation in the saved answers, in batches.

    Parameters
    ----------
    document
        The document.
    config
        The run's settings.
    found
        Each text's translation in the saved answers, by the text's key.

    Returns
    -------
    list[PlannedTranslation]
        The batches to ask for, each text and language once, in reading order of its
        first use. A text already in the language to translate into is not sent.
    """

    translate_to = _language(config)
    base = _base(config, pdf_sha256=document.pdf_sha256)
    texts: dict[str, Text] = {}
    for text in _texts(document):
        if _in_language(text, translate_to=translate_to):
            continue
        key = _key(text, base=base)
        if key not in found:
            texts.setdefault(key, text)
    planned = []
    for batch in plain_batches(list(texts.items())):
        inputs = base.model_copy(update={"texts": batch.texts})
        planned.append(
            PlannedTranslation(
                batch=batch, fingerprint=_answer_fingerprint(inputs), inputs=inputs
            )
        )
    return planned


def _record(
    checks: Sequence[AssemblyCheckResult | TranslationCheckResult],
    *,
    file: str,
    kind: AnswerKind,
) -> AnswerRecord:
    """Record an answer the translations were taken from.

    Parameters
    ----------
    checks
        Each check's result on the answer.
    file
        The answer file, relative to the output folder.
    kind
        What the answer is about, `_TRANSLATION_KIND` or `_PLAIN_KIND`.

    Returns
    -------
    AnswerRecord
        The record, with no page, no target and no review.
    """

    return AnswerRecord(
        checks=[*checks],
        file=file,
        kind=kind,
        page_index=None,
        target=None,
        verification=None,
    )


async def _run_all(jobs: Sequence[Coroutine[object, object, None]]) -> None:
    """Run jobs together, stopping the others at the first error and raising it.

    Parameters
    ----------
    jobs
        The jobs, each a coroutine that limits itself to the step's requests at once.

    Raises
    ------
    Exception
        The first error a job raises, with its own cause.
    """

    try:
        async with asyncio.TaskGroup() as group:
            for job in jobs:
                group.create_task(job)
    except ExceptionGroup as errors:
        # The task group cancels the other jobs after the first error, which is the
        # one the step reports.
        first = errors.exceptions[0]
        raise first from first.__cause__


def _settings(config: Config) -> TranslationSettings:
    """Collect the translation settings that answers and translations depend on.

    Parameters
    ----------
    config
        The run's settings.

    Returns
    -------
    TranslationSettings
        The settings.
    """

    settings = config.advanced.translation
    return TranslationSettings(
        check_retries=settings.check_retries,
        effort=settings.effort,
        max_output_tokens=settings.max_output_tokens,
    )


def _sizes_before_document(*, facts: Facts, fixed: int) -> list[AssemblyRequestSize]:
    """Size requests that carry the PDF's text, before the page files exist.

    Each page adds an allowance plus its text-layer characters to what is sent.
    That is split into requests of about `PLAIN_BATCH_CHARS` characters each.

    Parameters
    ----------
    facts
        The measured facts, for each page's text-layer characters.
    fixed
        What every request carries besides its texts, in characters: the
        instructions and the answer format.

    Returns
    -------
    list[AssemblyRequestSize]
        One request size per expected batch, or nothing when the PDF has no pages.
    """

    if not facts.pages:
        return []
    sent = sum(_PAGE_CHARS + page.text.chars for page in facts.pages)
    count = math.ceil(sent / PLAIN_BATCH_CHARS)
    return [_text_size(fixed + sent // count) for _ in range(count)]


def _target_text(translation: str, *, translate_to: str) -> Text:
    """Make a translation a text in the language it is in, for its plain version.

    Parameters
    ----------
    translation
        The translation.
    translate_to
        Its language, as a BCP-47 tag.

    Returns
    -------
    Text
        The translation as a text, with no plain version or translation.
    """

    return Text(
        language=translate_to,
        plain=None,
        text=translation,
        translation=None,
        translation_plain=None,
    )


def _text_size(chars: int) -> AssemblyRequestSize:
    """Size a request that carries text only, with no image or PDF.

    Parameters
    ----------
    chars
        The request's instructions, text and answer format, in characters.

    Returns
    -------
    AssemblyRequestSize
        The size, with no saved answer.
    """

    return AssemblyRequestSize(answered=False, chars=chars, images=0, pdf_pages=0)


def _texts(document: DocumentFile) -> list[Text]:
    """List every text of a document, the reading flow first, then page furniture.

    Parameters
    ----------
    document
        The document.

    Returns
    -------
    list[Text]
        The texts, in the order their units hold them.
    """

    return [
        text
        for unit in [*document.units, *document.furniture]
        for text in unit_texts(unit)
    ]


def _translation(
    text: Text,
    *,
    base: TranslationBatchInputs,
    found: Mapping[str, _Found],
    translate_to: str,
) -> str | None:
    """Return a text's translation: itself if already in the language, else its answer.

    Parameters
    ----------
    text
        The text.
    base
        What every batch of translations depends on, besides its texts.
    found
        Each text's translation in the answers, by the text's key.
    translate_to
        The language to translate into, as a BCP-47 tag.

    Returns
    -------
    str | None
        The translation, or ``None`` when no answer gives one.
    """

    if _in_language(text, translate_to=translate_to):
        return text.text
    held = found.get(_key(text, base=base))
    return held.value if held is not None and held.given else None


def _translation_index(
    answers: Mapping[str, TranslationAnswerFile],
) -> dict[str, _Found]:
    """Find each text's translation in the saved answers, by the text's key.

    Parameters
    ----------
    answers
        The translation answer files, by fingerprint.

    Returns
    -------
    dict[str, _Found]
        Each text sent, by its key.
    """

    entries = []
    for name, answer_file in answers.items():
        given: dict[str, str | None] = {}
        for text in answer_file.answer.texts:
            given.setdefault(text.id, text.translation)
        entries.append((name, answer_file.inputs.texts, given))
    return _index(entries)


def _translation_inputs(document: DocumentFile, *, config: Config) -> TranslationInputs:
    """Collect what the document's translations with these settings depend on.

    Parameters
    ----------
    document
        The assembled document.
    config
        The run's settings, with ``translate_to`` set.

    Returns
    -------
    TranslationInputs
        The inputs, as stored in ``document.json``.
    """

    return TranslationInputs(
        assembly_fingerprint=document.assembly.fingerprint,
        instructions=config.advanced.translation.instructions,
        model=config.translation_model.setting,
        plain_text=config.plain_text,
        prompt_version=PROMPT_VERSION,
        settings=_settings(config),
        translate_to=_language(config),
    )


def _write_answer(
    answer_file: PlainAnswerFile | TranslationAnswerFile, *, folder: Path
) -> None:
    """Write an answer file in translation's folder, and log its name.

    Parameters
    ----------
    answer_file
        The answer file.
    folder
        Translation's folder in the output folder.
    """

    name = save_answer(answer_file, folder=folder, kind=answer_file.kind)
    logger.info("Translation: wrote {name}", name=name)


@dataclass(frozen=True)
class PlannedTranslation:
    """A batch of texts to send for their translations.

    Attributes
    ----------
    batch
        The texts, with their IDs in the batch.
    fingerprint
        The ``sha256:`` fingerprint of ``inputs``.
    inputs
        What the batch's answer depends on.
    """

    batch: PlainBatch
    fingerprint: str
    inputs: TranslationBatchInputs


@dataclass(frozen=True)
class TranslationPlan:
    """What translation reuses, and what it asks for, before it asks.

    Attributes
    ----------
    document
        The assembled document, as ``document.json`` holds it.
    inputs
        What the document's translations depend on.
    plain_answers
        The saved plain-version answer files of translations, by fingerprint; empty
        with ``overwrite``, while ``plain_text`` is off, or when the document is
        reused.
    plain_batches
        The batches of translations known now with no plain version, or nothing
        while ``plain_text`` is off. They are found again once the translations are
        made.
    reused
        Whether ``document.json``'s translations are current, so the document is
        used as it is.
    translation_answers
        The saved translation answer files, by fingerprint; empty with
        ``overwrite`` or when the document is reused.
    translation_batches
        The batches of texts with no translation to reuse.
    """

    document: DocumentFile
    inputs: TranslationInputs
    plain_answers: dict[str, PlainAnswerFile]
    plain_batches: list[PlannedBatch]
    reused: bool
    translation_answers: dict[str, TranslationAnswerFile]
    translation_batches: list[PlannedTranslation]

    @property
    def asks_model(self) -> bool:
        """Whether a request is planned."""

        return bool(self.translation_batches or self.plain_batches)


@dataclass(frozen=True)
class TranslationResult:
    """The document translation wrote or reused, and how many texts it sent.

    Attributes
    ----------
    copied
        How many texts were copied as their translations, already in the language;
        0 when the document is reused.
    document
        The document.
    plain_asked
        How many translations were sent for their plain versions.
    translations_asked
        How many texts were sent for their translations.
    """

    copied: int
    document: DocumentFile
    plain_asked: int
    translations_asked: int


def plan_translation(
    document: DocumentFile, *, config: Config, quiet: bool = False
) -> TranslationPlan:
    """Plan translation: reuse ``document.json``'s translations, or find what to ask.

    The document is reused when its translations' fingerprint matches and
    ``overwrite`` is not set. Otherwise the saved answers are loaded, unless
    ``overwrite`` is set, and a text is batched only when it is not already in the
    language and no saved answer holds its key.

    Parameters
    ----------
    document
        The assembled document, as ``document.json`` holds it.
    config
        The run's settings, with ``translate_to`` set.
    quiet
        Whether to leave out the warnings and log lines and remove no file, for the
        cost estimate.

    Returns
    -------
    TranslationPlan
        The plan.
    """

    inputs = _translation_inputs(document, config=config)
    saved = document.translation
    if (
        saved is not None
        and saved.fingerprint == _document_fingerprint(inputs)
        and not config.overwrite
    ):
        if not quiet:
            logger.info(
                "Translation: the translations in {name} reused",
                name=DOCUMENT_FILE_NAME,
            )
        return TranslationPlan(
            document=document,
            inputs=inputs,
            plain_answers={},
            plain_batches=[],
            reused=True,
            translation_answers={},
            translation_batches=[],
        )

    folder = config.output_folder / TRANSLATION_FOLDER_NAME
    translation_answers = (
        {}
        if config.overwrite
        else load_answers(
            folder,
            kind=_TRANSLATION_KIND,
            model_type=TranslationAnswerFile,
            quiet=quiet,
            schema_version=TRANSLATION_ANSWER_SCHEMA_VERSION,
        )
    )
    plain_answers = (
        {}
        if config.overwrite or not config.plain_text
        else load_answers(
            folder,
            kind=_PLAIN_KIND,
            model_type=PlainAnswerFile,
            quiet=quiet,
            schema_version=TRANSLATION_ANSWER_SCHEMA_VERSION,
        )
    )
    found = _translation_index(translation_answers)
    batches = _plan_translations(document, config=config, found=found)
    if not quiet:
        if batches:
            logger.info(
                "Translation: {texts} with no translation into {language}; asking the "
                "model in {batches}",
                batches=_count(len(batches), "request"),
                language=inputs.translate_to,
                texts=_count(
                    sum(len(planned.batch.texts) for planned in batches), "text"
                ),
            )
        else:
            logger.info("Translation: every text has its translation; answers reused")
    return TranslationPlan(
        document=document,
        inputs=inputs,
        plain_answers=plain_answers,
        plain_batches=_plan_plain(
            document, answers=plain_answers, config=config, found=found
        ),
        reused=False,
        translation_answers=translation_answers,
        translation_batches=batches,
    )


async def translate_document(
    plan: TranslationPlan, *, config: Config, model: StepModel | None
) -> TranslationResult:
    """Ask for the translations and plain versions not saved, then write the document.

    The translations come first. Once they are made, the translations with no
    plain version are found again and asked for. With ``overwrite`` set,
    ``translation/`` is emptied before the first request. A request that fails stops
    the step before ``document.json`` is written, and the answers already saved are
    kept.

    Parameters
    ----------
    plan
        The plan, from `plan_translation`. Its document, when reused, is returned as
        it is.
    config
        The run's settings.
    model
        Translation's model and settings, or ``None`` when the plan has nothing to
        ask.

    Returns
    -------
    TranslationResult
        The document, and how many texts the model was sent for their translations
        and for their plain versions.

    Raises
    ------
    ProviderError
        If a request fails after the provider retries.
    TranslationError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer.
    """

    if plan.reused:
        return TranslationResult(
            copied=0, document=plan.document, plain_asked=0, translations_asked=0
        )
    if config.overwrite and plan.asks_model:
        for path in clear_answers(config.output_folder / TRANSLATION_FOLDER_NAME):
            logger.debug("Removed {path}, for overwrite", path=path)
    translation_answers = dict(plan.translation_answers)
    if plan.translation_batches:
        if model is None:
            raise RuntimeError("translation needs a model to translate texts")
        translation_answers |= await _ask_translations(
            plan.translation_batches,
            config=config,
            model=model,
            translate_to=plan.inputs.translate_to,
        )
    batches = _plan_plain(
        plan.document,
        answers=plan.plain_answers,
        config=config,
        found=_translation_index(translation_answers),
    )
    plain_answers = dict(plan.plain_answers)
    if batches:
        logger.info(
            "Translation: {texts} with no plain version; asking the model in {batches}",
            batches=_count(len(batches), "request"),
            texts=_count(
                sum(len(planned.batch.texts) for planned in batches), "translation"
            ),
        )
        if model is None:
            raise RuntimeError("translation needs a model to make plain versions")
        plain_answers |= await _ask_plain(batches, config=config, model=model)
    document = _build(
        plan,
        config=config,
        plain_answers=plain_answers,
        translation_answers=translation_answers,
    )
    write_model_atomic(model=document, path=config.output_folder / DOCUMENT_FILE_NAME)
    logger.info("Translation: wrote {name}", name=DOCUMENT_FILE_NAME)
    translate_to = plan.inputs.translate_to
    return TranslationResult(
        copied=sum(
            _in_language(text, translate_to=translate_to)
            for text in _texts(plan.document)
        ),
        document=document,
        plain_asked=sum(len(planned.batch.texts) for planned in batches),
        translations_asked=sum(
            len(planned.batch.texts) for planned in plan.translation_batches
        ),
    )


def translation_plain_request_sizes(
    plan: TranslationPlan, *, config: Config
) -> list[AssemblyRequestSize]:
    """Measure the plain-version requests of translations, for the cost estimate.

    The batches of translations known now are measured as they are. Each batch of
    texts still to translate adds one plain-version request of its texts, since a
    translation is about as long as its text.

    Parameters
    ----------
    plan
        The plan, from `plan_translation`.
    config
        The run's settings.

    Returns
    -------
    list[AssemblyRequestSize]
        The request size of each batch, or nothing while ``plain_text`` is off or
        when the document is reused.
    """

    if not config.plain_text:
        return []
    answer_format = len(json.dumps(PlainAnswer.model_json_schema()))
    batches = [planned.batch for planned in plan.plain_batches] + [
        planned.batch for planned in plan.translation_batches
    ]
    sizes = []
    for batch in batches:
        prompts = plain_request(
            batch,
            instructions=config.advanced.translation.instructions,
            subject="translation",
        )
        sizes.append(
            _text_size(len(prompts.system_message) + len(prompts.text) + answer_format)
        )
    return sizes


def translation_plain_request_sizes_before_document(
    *, config: Config, facts: Facts
) -> list[AssemblyRequestSize]:
    """Size the plain-version requests of translations before ``document.json`` exists.

    Every page's text is counted as translated, so a text already in the language,
    or one with a saved translation, is counted too.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The measured facts, for each page's text-layer characters.

    Returns
    -------
    list[AssemblyRequestSize]
        One request size per expected batch, or nothing while ``translate_to`` is
        unset or ``plain_text`` is off.
    """

    if config.translate_to is None or not config.plain_text:
        return []
    instructions = simplifier_instructions(
        config.advanced.translation.instructions, subject="translation"
    )
    return _sizes_before_document(
        facts=facts,
        fixed=len(instructions) + len(json.dumps(PlainAnswer.model_json_schema())),
    )


def translation_request_sizes(plan: TranslationPlan) -> list[AssemblyRequestSize]:
    """Measure the translation requests, for the cost estimate.

    Parameters
    ----------
    plan
        The plan, from `plan_translation`.

    Returns
    -------
    list[AssemblyRequestSize]
        The request size of each batch of texts to translate, in batch order.
    """

    answer_format = len(json.dumps(TranslationAnswer.model_json_schema()))
    sizes = []
    for planned in plan.translation_batches:
        prompts = translation_request(
            planned.batch,
            instructions=planned.inputs.instructions,
            translate_to=planned.inputs.translate_to,
        )
        sizes.append(
            _text_size(len(prompts.system_message) + len(prompts.text) + answer_format)
        )
    return sizes


def translation_request_sizes_before_document(
    *, config: Config, facts: Facts
) -> list[AssemblyRequestSize]:
    """Size the translation requests before ``document.json`` exists.

    Every page's text is counted as sent, so a text already in the language, or one
    with a saved translation, is counted too.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The measured facts, for each page's text-layer characters.

    Returns
    -------
    list[AssemblyRequestSize]
        One request size per expected batch, or nothing while ``translate_to`` is
        unset.
    """

    if config.translate_to is None:
        return []
    instructions = translator_instructions(
        config.advanced.translation.instructions, translate_to=config.translate_to
    )
    return _sizes_before_document(
        facts=facts,
        fixed=len(instructions)
        + len(json.dumps(TranslationAnswer.model_json_schema())),
    )
