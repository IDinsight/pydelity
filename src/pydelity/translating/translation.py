"""Translation: every text of ``document.json`` in the language ``translate_to`` names.

The translations' fingerprint covers the fingerprint of the assembly they were made
for, ``translate_to``, ``plain_text``, and translation's model, settings, instructions
and prompt version. When ``document.json``'s translations have a matching fingerprint
and ``overwrite`` is not set, the file is used as it is.

Otherwise every text gets its translation. When all nonblank sources match
``translate_to`` in language and script, the text is copied locally, runs included.
Every other text's translation is found by a key made from the text, its runs, its
language evidence and what else a translation depends on, in the answers saved in
``translation/``, so a batch's other texts do not matter and a change of style asks
again. The texts with no saved translation go to the model in batches, each text and
language once, in reading order. A translation keeps the styles the answer gives its
words. A text the model misses has no translation and is listed.

While ``plain_text`` is on, each translation gets a plain version from assembly's
plain-version requests, sent with the translation's runs, made with translation's
model, settings and instructions and saved in ``translation/`` too. While it is off,
nothing is asked, and each translation keeps the plain version ``document.json`` held
for the same translation and runs unless ``overwrite`` is set.

While translation's verifier is on, every answer used, translations and plain
versions alike, is reviewed right after it is accepted. A saved answer with no review
gets only the verifier's request, and the verifier's correction is used when it passes
the check. The saved translations are reused only when the verifier is off or reviewed
every answer they were taken from.

Each answer file is written as soon as its answer is accepted, and again with its
review, so a run that stops keeps the answers it has. With ``overwrite`` set,
saved answers are removed before the first request. ``document.json`` is then written
again, with translation's review issues after assembly's.
"""

# Standard Library
import asyncio
import dataclasses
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
from pydelity.assembling.assembly import (
    DOCUMENT_FILE_NAME,
    PlannedBatch,
    _checked_plain,
    _plain_jobs,
    _plain_texts,
)
from pydelity.assembling.chains import map_texts, unit_texts
from pydelity.assembling.llm import StepModel, ask_simplifier, verify_plain
from pydelity.assembling.prompts import (
    PLAIN_BATCH_CHARS,
    PlainBatch,
    plain_batches,
    plain_request,
    review_chars,
    simplifier_instructions,
    verifier_instructions,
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
    TextOnlyPlainAnswer,
    TranslationCheckResult,
    TranslationInputs,
    TranslationRecord,
    TranslationSettings,
    Unit,
    VerifierOutcome,
)
from pydelity.assembling.validators import _blank_replacement, run_plain_checks
from pydelity.assembling.validators import check_results as plain_check_results
from pydelity.config.schemas import Config, is_language_tag
from pydelity.costs.budget import (
    AssemblyRequestSize,
    _Job,
    estimate_translation,
)
from pydelity.pipeline import current as publication
from pydelity.review import ReviewIssue
from pydelity.schema_versions import (
    DOCUMENT_SCHEMA_VERSION,
    TRANSLATION_ANSWER_SCHEMA_VERSION,
)
from pydelity.styles import StyledText, StyleRun, runs_from_pieces
from pydelity.surveying.schemas import Facts
from pydelity.translating.llm import TRANSLATOR, ask_translator, verify_translations
from pydelity.translating.prompts import (
    PROMPT_VERSION,
    translation_request,
    translator_instructions,
)
from pydelity.translating.schemas import (
    TextOnlyTranslationAnswer,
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
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.files import write_model_atomic
from pydelity.utils.fingerprints import fingerprint, prompt_hash

# What one page adds to the translation requests, in characters, besides its
# text-layer characters, for the estimate before the page files exist: the ID,
# language and JSON of each of its texts, and the styled stretches of those printed
# with styles, which add a few hundred to a few thousand characters on a typical page.
_PAGE_CHARS = 6_000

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
        Whether the answer gives a usable version, including a null copy.
        Missing or rejected versions stay absent while the answer file is kept.
    runs
        The runs of ``value``, from `pydelity.styles.runs_from_pieces`.
    value
        The translation or plain version, or ``None`` when it is not given, or when a
        plain version is the text itself.
    """

    fingerprint: str
    given: bool
    runs: list[StyleRun]
    value: str | None

    def plain(self, translation: StyledText) -> StyledText | None:
        """Use the translation itself when the plain answer gives null."""

        if not self.given:
            return None
        if self.value is None:
            return translation
        return StyledText(runs=tuple(self.runs), text=self.value)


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
            The saved plain answer key for each original source.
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

    def _plain(
        self, *, previous: Text | None, text: Text, translation: StyledText, unit: Unit
    ) -> StyledText | None:
        """Register only plain versions that survive the assembly pause."""

        if self._plain_text:
            target = _target_text(translation, translate_to=self._translate_to)
            key = _key(base=self._plain_base, text=target)
        else:
            source = _source_key(text=text, translate_to=self._translate_to)
            key = self._held.get(source)
            if key is None:
                return None
        answer = self.plain_found.get(key)
        if answer is None:
            return None
        plain = answer.plain(translation)
        # A held answer was matched against the previous display before
        # restoring its runs. An active simplifier can supply a new answer.
        if previous is not None and (
            plain is None
            or plain.text != previous.translation_plain
            or (
                self._plain_text
                and plain.runs != tuple(previous.translation_plain_styles)
            )
        ):
            return None
        self.plain_holders.setdefault(key, unit)
        return plain

    def changer(
        self, unit: Unit, *, held: TranslationRecord | None = None
    ) -> Callable[[Text], Text]:
        """Return the change that gives each of a unit's texts its translation.

        Parameters
        ----------
        unit
            The unit.
        held
            Before translation runs, keep only matching values already in the
            document. Otherwise apply all the answers.

        Returns
        -------
        Callable[[Text], Text]
            The change, for `map_texts`.
        """

        def change(text: Text) -> Text:
            """Give one text its translation and the translation's plain version."""

            if held is not None and text.translation is None:
                return text
            translation = _translation(
                text, base=self._base, found=self.found, translate_to=self._translate_to
            )
            if translation is None or (
                held is not None
                and (
                    held.language != self._translate_to
                    or translation.text != text.translation
                    or translation.runs != tuple(text.translation_styles)
                )
            ):
                if held is None:
                    self.holders.setdefault(_key(base=self._base, text=text), unit)
                return text.model_copy(
                    update={
                        "translation": None,
                        "translation_plain": None,
                        "translation_plain_styles": [],
                        "translation_styles": [],
                    }
                )
            if _in_language(text, translate_to=self._translate_to):
                self.copied += 1
            else:
                self.holders.setdefault(_key(base=self._base, text=text), unit)
            plain = self._plain(
                previous=text if held is not None else None,
                text=text,
                translation=translation,
                unit=unit,
            )
            return text.model_copy(
                update={
                    "translation": translation.text,
                    "translation_plain": None if plain is None else plain.text,
                    "translation_plain_styles": []
                    if plain is None
                    else list(plain.runs),
                    "translation_styles": list(translation.runs),
                }
            )

        return change

    def retained(self) -> dict[str, str]:
        """Keep the original answer identity with each surviving plain version."""

        return {
            source: _plain_hash(entry=self.plain_found[key], key=key)
            for source, key in self._held.items()
            if key in self.plain_holders
        }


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

    return publication.request(
        inputs=inputs.model_dump(mode="json")
        | {"schema_version": TRANSLATION_ANSWER_SCHEMA_VERSION},
        prompt=prompt_hash(_batch_rules(inputs), inputs.texts),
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
        Each batch's new or reviewed answer file, by the batch's fingerprint, each
        written as soon as its answer is accepted and again with its review.
    """

    folder = config.output_folder / TRANSLATION_FOLDER_NAME
    found: dict[str, PlainAnswerFile] = {}
    limit = asyncio.Semaphore(model.concurrent_requests)

    async def simplify(planned: PlannedBatch) -> None:
        """Ask for or review a batch's plain versions once fewer than the limit run."""

        async with limit:
            answer_file = planned.saved
            if answer_file is None:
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
            if config.verify_translation and answer_file.verification is None:
                verification = await verify_plain(
                    planned.batch, answer=answer_file.answer, model=model
                )
                answer_file = answer_file.model_copy(
                    update={"verification": verification}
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
        Each batch's new or reviewed answer file, by the batch's fingerprint, each
        written as soon as its answer is accepted and again with its review.
    """

    folder = config.output_folder / TRANSLATION_FOLDER_NAME
    found: dict[str, TranslationAnswerFile] = {}
    limit = asyncio.Semaphore(model.concurrent_requests)

    async def translate(planned: PlannedTranslation) -> None:
        """Ask for or review a batch's translations once fewer than the limit run."""

        async with limit:
            answer_file = planned.saved
            if answer_file is None:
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
                    verification=None,
                )
                _write_answer(answer_file, folder=folder)
            if config.verify_translation and answer_file.verification is None:
                verification = await verify_translations(
                    planned.batch,
                    answer=answer_file.answer,
                    model=model,
                    translate_to=translate_to,
                )
                answer_file = answer_file.model_copy(
                    update={"verification": verification}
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
        styles=config.styles,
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

    The checks run again on each answer used, the verifier's correction when it is
    used, and their failures about the document's texts are listed after assembly's
    issues, with the problems the verifier found that no correction fixed.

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
    texts = _translator(
        config=config,
        document=document,
        plain_answers=plain_answers,
        translation_answers=translation_answers,
    )
    units = [map_texts(unit, texts.changer(unit)) for unit in document.units]
    furniture = [map_texts(unit, texts.changer(unit)) for unit in document.furniture]

    records, translation_issues = _records(
        plain_answers=plain_answers,
        texts=texts,
        translation_answers=translation_answers,
    )
    issues = [issue for issue in document.issues if issue.step != "translation"]
    issues.extend(translation_issues)

    if not config.plain_text:
        publication.retain_plain(texts.retained())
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
                verified=_verified(enabled=config.verify_translation, records=records),
            ),
            "units": units,
        }
    )


def _checked_translation(file: TranslationAnswerFile) -> TranslationAnswerFile:
    """Restore the original batch if a saved correction fails the current checks."""

    review = file.verification
    if review is None or not review.correction_applied:
        return file
    failures = run_checks(
        answer=file.kept, original=file.answer, texts=file.inputs.texts
    )
    if not any(failures.values()):
        return file
    checks = check_results(
        attempts=review.attempts,
        failures=mark_kept(failures=failures, saved=review.correction_failures),
    )
    rejected = review.model_copy(
        update={
            "correction_applied": False,
            "correction_failures": [check for check in checks if not check.passed],
        }
    )
    return file.model_copy(update={"verification": rejected})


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


def _batch_rules(inputs: PlainInputs | TranslationBatchInputs) -> str:
    """Identify the instructions for translation or its plain text."""

    if isinstance(inputs, PlainInputs):
        return simplifier_instructions(
            inputs.instructions, styles=inputs.styles, subject="translation"
        )
    return translator_instructions(
        inputs.instructions, styles=inputs.styles, translate_to=inputs.translate_to
    )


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

    return publication.request(
        inputs=inputs.model_dump(mode="json")
        | {"schema_version": DOCUMENT_SCHEMA_VERSION},
        prompt=_document_rules(inputs),
    )


def _document_rules(inputs: TranslationInputs) -> str:
    """Check both sets of translation instructions before whole-document reuse."""

    return prompt_hash(
        translator_instructions(
            inputs.instructions, styles=inputs.styles, translate_to=inputs.translate_to
        ),
        simplifier_instructions(
            inputs.instructions, styles=inputs.styles, subject="translation"
        )
        if inputs.plain_text
        else None,
        verifier_instructions(
            "", instructions=inputs.instructions, subject="translation"
        ),
    )


def _has_runs(document: DocumentFile) -> bool:
    """Check whether a previous assembly kept any translated style runs."""

    return any(
        text.translation_styles or text.translation_plain_styles
        for text in _texts(document)
    )


def _held_answers(
    *,
    answers: Mapping[str, PlainAnswerFile],
    document: DocumentFile,
    translate_to: str,
) -> dict[tuple[str, str], tuple[str, _Found]]:
    """Index saved answers by the full simplifier input and evidence of use."""

    record = document.translation
    files: set[str] = set()
    if (
        record is not None
        and record.language == translate_to
        and record.inputs.plain_text
    ):
        files = {answer.file for answer in record.answers if answer.kind == _PLAIN_KIND}

    # The saved document may have lost its runs on an earlier assembly.
    # The new display setting applies only after matching the answer.
    styled = _has_runs(document)
    held: dict[tuple[str, str], tuple[str, _Found]] = {}
    for name, answer in answers.items():
        if answer.inputs.pdf_sha256 != document.pdf_sha256:
            continue
        linked = _answer_file(fingerprint=name, kind=_PLAIN_KIND) in files
        found = _plain_index({name: answer})
        for sent in answer.inputs.texts:
            entry = found[sent.key]
            if sent.language != translate_to or not entry.given:
                continue
            # Two translations can look alike after their runs are removed.
            # Compare the original input even when displaying plain text only.
            target = prompt_hash(sent.text, sent.styles)
            held[target, _plain_hash(entry=entry, key=sent.key)] = sent.key, entry
            if linked:
                plain = sent.text if entry.value is None else entry.value
                runs = sent.styles if entry.value is None else entry.runs
                visible = prompt_hash(plain, runs if styled else [])
                held[target, visible] = sent.key, entry
    return held


def _held_base(document: DocumentFile) -> TranslationBatchInputs:
    """Recover the inputs used for the displayed translations."""

    record = document.translation
    if record is None:
        raise RuntimeError("held translations need their original inputs")
    return TranslationBatchInputs.model_validate(
        record.inputs.model_dump() | {"pdf_sha256": document.pdf_sha256, "texts": []}
    )


def _held_plain(
    *,
    answers: Mapping[str, PlainAnswerFile],
    base: TranslationBatchInputs,
    document: DocumentFile,
    found: Mapping[str, _Found],
) -> dict[str, tuple[str, _Found]]:
    """Match each source to its own plain answer before stripping any runs."""

    if not answers:
        return {}
    candidates = _held_answers(
        answers=answers, document=document, translate_to=base.translate_to
    )
    saved = publication.previous_plain()
    record = document.translation
    original = (
        _held_base(document)
        if record is not None and record.inputs.plain_text
        else None
    )
    held = {}
    for text in _texts(document):
        source = _source_key(text=text, translate_to=base.translate_to)
        proof = _held_proof(
            original=original is not None, saved=saved.get(source), text=text
        )
        if proof is None:
            continue
        translation = _translation(
            base=base, found=found, text=text, translate_to=base.translate_to
        )
        if translation is None or (
            text.translation is not None and translation.text != text.translation
        ):
            continue
        if original is not None and original != base and text.translation is not None:
            prior = _translation(
                base=original,
                found=found,
                text=text,
                translate_to=original.translate_to,
            )
            if prior != translation:
                continue
        pair = candidates.get((prompt_hash(translation.text, translation.runs), proof))
        if pair is not None:
            held[source] = pair
    return held


def _held_proof(*, original: bool, saved: str | None, text: Text) -> str | None:
    """Use displayed wording only when its original batch is still linked."""

    if text.translation is None:
        return saved
    if text.translation_plain is None:
        return None
    if original:
        return prompt_hash(text.translation_plain, text.translation_plain_styles)
    return saved


def _in_language(text: Text, *, translate_to: str) -> bool:
    """Tell whether a text is already in the language to translate into.

    Compare every contributor with the target by language and script, filling
    in likely scripts so ``fr-CA`` counts as ``fr``. A missing or unknown language
    on any nonblank part calls for translation of the whole text.

    Parameters
    ----------
    text
        The text.
    translate_to
        The language to translate into, as a BCP-47 tag.

    Returns
    -------
    bool
        Whether all contributors match or the text is blank.

    Examples
    --------
    >>> def text(*languages):
    ...     return Text(language=languages[0], plain=None, plain_styles=[],
    ...                 source_languages=list(languages), styles=[],
    ...                 text="x", translation=None, translation_plain=None,
    ...                 translation_plain_styles=[], translation_styles=[])
    >>> _in_language(text("fr", "fr-CA"), translate_to="fr")
    True
    >>> _in_language(text("fr", "en"), translate_to="fr")
    False
    >>> _in_language(text("sr"), translate_to="sr-Latn")
    False
    >>> _in_language(text("und"), translate_to="en")
    False
    >>> _in_language(text("en"), translate_to="und")
    False
    """

    if not text.source_languages:
        return not text.text.strip()

    # Filling in likely subtags can supply a language even for an unknown tag.
    target = langcodes.Language.get(translate_to)
    if target.language is None:
        return False
    target = target.maximize()
    for tag in text.source_languages:
        if tag is None or not is_language_tag(tag):
            return False
        language = langcodes.Language.get(tag)
        if language.language is None:
            return False
        found = language.maximize()
        if (found.language, found.script) != (target.language, target.script):
            return False
    return True


def _index(
    answers: Iterable[
        tuple[str, Sequence[PlainSent], Mapping[str, tuple[str | None, list[StyleRun]]]]
    ],
) -> dict[str, _Found]:
    """Find each text's answer in the saved answers, by the text's key.

    Parameters
    ----------
    answers
        Each answer file's fingerprint, the texts it was sent, and what its answer
        gives each ID with its runs, the first when an ID is given more than once.

    Returns
    -------
    dict[str, _Found]
        Each text sent, by its key. When more than one answer holds the same key,
        prefer a usable version to a missing or rejected one.
    """

    found: dict[str, _Found] = {}
    for name, sent_texts, given in answers:
        for sent in sent_texts:
            held = found.get(sent.key)
            if held is None or (not held.given and sent.id in given):
                value, runs = given.get(sent.id, (None, []))
                found[sent.key] = _Found(
                    fingerprint=name, given=sent.id in given, runs=runs, value=value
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
                    left_because=failure.left_because,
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
        The ``sha256:`` fingerprint of the text, its runs, its language evidence,
        ``base`` and the answer file's schema version.
    """

    # The inputs record has its own entry, so the text's runs under "styles" cannot
    # replace the record's own ``styles`` setting.
    return fingerprint(
        {
            "inputs": base.model_dump(mode="json", exclude={"texts"}),
            "prompt_sha256": _batch_rules(base),
            "language": text._language_key,
            "schema_version": TRANSLATION_ANSWER_SCHEMA_VERSION,
            "styles": [run.model_dump(mode="json") for run in text.styles],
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


def _log_requests(
    planned: Sequence["PlannedTranslation"] | Sequence[PlannedBatch],
    *,
    missing: str,
    noun: str,
) -> None:
    """Log how many texts go to the model, and how many saved answers to review.

    Parameters
    ----------
    planned
        The batches planned, new and saved.
    missing
        What the texts sent lack, such as ``with no plain version``.
    noun
        What is sent, such as ``text`` or ``translation``.
    """

    new = [batch for batch in planned if batch.saved is None]
    if new:
        logger.info(
            "Translation: {texts} {missing}; asking the model in {batches}",
            batches=_count(len(new), "request"),
            missing=missing,
            texts=_count(sum(len(batch.batch.texts) for batch in new), noun),
        )
    reviews = len(planned) - len(new)
    if reviews:
        logger.info(
            "Translation: {answers} for the verifier to review",
            answers=_count(reviews, "saved answer"),
        )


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
        styles=config.styles,
        texts=[],
    )


def _plain_hash(*, entry: _Found, key: str) -> str:
    """Bind the answer file, original simplifier input and retained result."""

    return prompt_hash(entry.fingerprint, key, entry.value, entry.runs)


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
        given = {
            text.id: (text.plain, runs_from_pieces(text.plain_styles, text=text.plain))
            for text in _plain_texts(answer_file).values()
        }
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
        use, then, while translation's verifier is on, the saved answers used that
        it has not reviewed; nothing while ``plain_text`` is off. A text with no
        translation yet has none to send.
    """

    if not config.plain_text:
        return []
    translate_to = _language(config)
    base = _base(config, pdf_sha256=document.pdf_sha256)
    plain_base = _plain_base(config, pdf_sha256=document.pdf_sha256)
    plain_found = _plain_index(answers)
    texts: dict[str, Text] = {}
    used: dict[str, None] = {}
    for text in _texts(document):
        translation = _translation(
            text, base=base, found=found, translate_to=translate_to
        )
        if translation is None:
            continue
        target = _target_text(translation, translate_to=translate_to)
        key = _key(target, base=plain_base)
        held = plain_found.get(key)
        if held is None:
            texts.setdefault(key, target)
        else:
            used.setdefault(held.fingerprint)
    batches = plain_batches(list(texts.items()), styles=config.styles)
    to_review = [
        answers[name]
        for name in used
        if config.verify_translation and answers[name].verification is None
    ]
    total = len(batches) + len(to_review)
    planned = []
    for batch in batches:
        inputs = plain_base.model_copy(update={"texts": batch.texts})
        planned.append(
            PlannedBatch(
                batch=dataclasses.replace(batch, total=total),
                fingerprint=_answer_fingerprint(inputs),
                inputs=inputs,
                saved=None,
            )
        )
    # A file does not keep its batch number, so the saved answers are numbered on.
    for number, answer_file in enumerate(to_review, start=len(batches) + 1):
        planned.append(
            PlannedBatch(
                batch=PlainBatch(
                    number=number,
                    styles=answer_file.inputs.styles,
                    texts=answer_file.inputs.texts,
                    total=total,
                ),
                fingerprint=answer_file.fingerprint,
                inputs=answer_file.inputs,
                saved=answer_file,
            )
        )
    return planned


def _plan_translations(
    document: DocumentFile,
    *,
    answers: Mapping[str, TranslationAnswerFile],
    config: Config,
) -> list["PlannedTranslation"]:
    """Find the texts with no translation in the saved answers, in batches.

    Parameters
    ----------
    document
        The document.
    answers
        The saved translation answer files, by fingerprint.
    config
        The run's settings.

    Returns
    -------
    list[PlannedTranslation]
        The batches to ask for, each text and language once, in reading order of its
        first use, then, while translation's verifier is on, the saved answers used
        that it has not reviewed. A text already in the language to translate into
        is not sent.
    """

    translate_to = _language(config)
    base = _base(config, pdf_sha256=document.pdf_sha256)
    found = _translation_index(answers)
    texts: dict[str, Text] = {}
    used: dict[str, None] = {}
    for text in _texts(document):
        if _in_language(text, translate_to=translate_to):
            continue
        key = _key(text, base=base)
        held = found.get(key)
        if held is None:
            texts.setdefault(key, text)
        else:
            used.setdefault(held.fingerprint)
    batches = plain_batches(list(texts.items()), styles=config.styles)
    to_review = [
        answers[name]
        for name in used
        if config.verify_translation and answers[name].verification is None
    ]
    total = len(batches) + len(to_review)
    planned = []
    for batch in batches:
        inputs = base.model_copy(update={"texts": batch.texts})
        planned.append(
            PlannedTranslation(
                batch=dataclasses.replace(batch, total=total),
                fingerprint=_answer_fingerprint(inputs),
                inputs=inputs,
                saved=None,
            )
        )
    # A file does not keep its batch number, so the saved answers are numbered on.
    for number, answer_file in enumerate(to_review, start=len(batches) + 1):
        planned.append(
            PlannedTranslation(
                batch=PlainBatch(
                    number=number,
                    styles=answer_file.inputs.styles,
                    texts=answer_file.inputs.texts,
                    total=total,
                ),
                fingerprint=answer_file.fingerprint,
                inputs=answer_file.inputs,
                saved=answer_file,
            )
        )
    return planned


def _record(
    *,
    answer: TranslationAnswerFile | PlainAnswerFile,
    checks: Sequence[AssemblyCheckResult | TranslationCheckResult],
    holders: Mapping[str, Unit],
) -> AnswerRecord:
    """Record the answer and the verdict for the texts in use."""

    verification = answer.verification
    outcome = None
    if verification is not None:
        verdict = verification.verdict
        outcome = VerifierOutcome(
            attempts=verification.attempts,
            correction_applied=verification.correction_applied,
            correction_failures=verification.correction_failures,
            passed=verdict.passed,
            problems=verdict.problems,
        )
    return AnswerRecord(
        checks=[*checks],
        file=_answer_file(fingerprint=answer.fingerprint, kind=answer.kind),
        kind=answer.kind,
        page_index=None,
        target=None,
        verification=outcome,
    )._without_texts(
        {text.id for text in answer.inputs.texts if text.key not in holders}
    )


def _records(
    *,
    plain_answers: Mapping[str, PlainAnswerFile],
    texts: _Translator,
    translation_answers: Mapping[str, TranslationAnswerFile],
) -> tuple[list[AnswerRecord], list[ReviewIssue]]:
    """Record checks and objections for the batches and texts actually used."""

    translations = _used_batches(
        answers=translation_answers, found=texts.found, holders=texts.holders
    )
    plain = _used_batches(
        answers=plain_answers, found=texts.plain_found, holders=texts.plain_holders
    )
    records: list[AnswerRecord] = []
    issues: list[ReviewIssue] = []
    for answer, holders in [*translations, *plain]:
        sent = answer.inputs.texts
        if isinstance(answer, TranslationAnswerFile):
            checks = check_results(
                attempts=answer.attempts,
                failures=mark_kept(
                    failures=run_checks(answer=answer.kept, texts=sent),
                    review=answer.verification,
                    saved=answer.checks,
                ),
            )
        else:
            checks = plain_check_results(
                attempts=answer.attempts,
                failures=mark_kept(
                    failures=run_plain_checks(answer=answer.kept, texts=sent),
                    review=answer.verification,
                    saved=answer.checks,
                ),
            )
        record = _record(answer=answer, checks=checks, holders=holders)
        records.append(record)
        issues += _issues(
            checks=checks,
            file=record.file,
            holders=holders,
            kind=answer.kind,
            sent=sent,
        )
        issues += _verifier_issues(holders=holders, record=record, sent=sent)
    return records, issues


def _reusable(
    *, config: Config, inputs: TranslationInputs, saved: TranslationRecord | None
) -> bool:
    """Check the whole document before looking for individual answers."""

    return (
        saved is not None
        and saved.fingerprint == _document_fingerprint(inputs)
        and not config.overwrite
        and publication._reviews_current(
            saved.answers,
            plain_text=config.plain_text,
            require_review=config.verify_translation and not saved.verified,
        )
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


def _saved_answers(
    *, active: bool, config: Config, document: DocumentFile, quiet: bool
) -> tuple[dict[str, TranslationAnswerFile], dict[str, PlainAnswerFile]]:
    """Read translation and plain answers without scheduling any requests."""

    if config.overwrite:
        return {}, {}
    folder = config.output_folder / TRANSLATION_FOLDER_NAME
    translations = load_answers(
        folder,
        check_review=active,
        kind=_TRANSLATION_KIND,
        model_type=TranslationAnswerFile,
        quiet=quiet,
        schema_version=TRANSLATION_ANSWER_SCHEMA_VERSION,
    )
    source = document.translation
    retained = (
        {answer.file for answer in source.answers} if source is not None else set()
    )
    checked = {
        name: _checked_translation(file)
        for name, file in translations.items()
        if active or _answer_file(fingerprint=name, kind=_TRANSLATION_KIND) in retained
    }
    plain_active = active and config.plain_text
    if not plain_active and not retained and not publication.previous_plain():
        return checked, {}
    return checked, _saved_plain(config, active=plain_active, quiet=quiet)


def _saved_plain(
    config: Config, *, active: bool, quiet: bool
) -> dict[str, PlainAnswerFile]:
    """Read held reviews under the instructions used when they were given."""

    plain = load_answers(
        config.output_folder / TRANSLATION_FOLDER_NAME,
        check_review=active,
        kind=_PLAIN_KIND,
        model_type=PlainAnswerFile,
        quiet=quiet or not active,
        schema_version=TRANSLATION_ANSWER_SCHEMA_VERSION,
    )
    return {name: _checked_plain(file) for name, file in plain.items()}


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
    return [
        _text_size(fixed + math.ceil(sent / count), review=None) for _ in range(count)
    ]


def _source_key(*, text: Text, translate_to: str) -> str:
    """Identify the original text across translation requests and reassembly."""

    return prompt_hash(translate_to, text.text, text._language_key, text.styles)


def _target_text(translation: StyledText, *, translate_to: str) -> Text:
    """Make a translation a text in the language it is in, for its plain version.

    Parameters
    ----------
    translation
        The translation and its runs.
    translate_to
        Its language, as a BCP-47 tag.

    Returns
    -------
    Text
        The translation as a text with its runs, and no plain version or
        translation.
    """

    return Text(
        language=translate_to,
        plain=None,
        plain_styles=[],
        source_languages=[translate_to] if translation.text.strip() else [],
        styles=list(translation.runs),
        text=translation.text,
        translation=None,
        translation_plain=None,
        translation_plain_styles=[],
        translation_styles=[],
    )


def _text_size(chars: int, *, review: int | None) -> AssemblyRequestSize:
    """Size a request that carries text only, with no image or PDF.

    Parameters
    ----------
    chars
        The request's instructions, text and answer format, in characters.
    review
        The saved answer and checks in characters when only a review is pending.

    Returns
    -------
    AssemblyRequestSize
        The size.
    """

    return AssemblyRequestSize(
        answered=review is not None,
        chars=chars,
        images=0,
        pdf_pages=0,
        review_chars=review,
    )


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
) -> StyledText | None:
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
    StyledText | None
        The translation and its runs, the text's own for a copy, or ``None`` when
        no answer gives one.
    """

    if _in_language(text, translate_to=translate_to):
        return StyledText(runs=tuple(text.styles), text=text.text)
    held = found.get(_key(text, base=base))
    if held is None or not held.given or held.value is None:
        return None
    return StyledText(runs=tuple(held.runs), text=held.value)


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
        given: dict[str, tuple[str | None, list[StyleRun]]] = {}
        sent = {text.id: text.text for text in answer_file.inputs.texts}
        for text in answer_file.kept.texts:
            if text.id not in sent or _blank_replacement(
                plain=False, source=sent[text.id], value=text.translation
            ):
                continue
            runs = runs_from_pieces(text.translation_styles, text=text.translation)
            given.setdefault(text.id, (text.translation, runs))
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

    publication.reviewer(
        folder=TRANSLATION_FOLDER_NAME,
        rules=verifier_instructions(
            "",
            instructions=config.advanced.translation.instructions,
            subject="translation",
        ),
    )
    return TranslationInputs(
        assembly_fingerprint=document.assembly.fingerprint,
        instructions=config.advanced.translation.instructions,
        model=config.translation_model.setting,
        plain_text=config.plain_text,
        prompt_version=PROMPT_VERSION,
        settings=_settings(config),
        styles=config.styles,
        translate_to=_language(config),
    )


def _translator(
    *,
    config: Config,
    document: DocumentFile,
    plain_answers: Mapping[str, PlainAnswerFile],
    translation_answers: Mapping[str, TranslationAnswerFile],
) -> _Translator:
    """Use the same answer keys for held texts and completed translations."""

    active = config.translate_to is not None
    plain_text = active and config.plain_text
    base = (
        _base(config, pdf_sha256=document.pdf_sha256)
        if active
        else _held_base(document)
    )
    found = _translation_index(translation_answers)
    styles = config.styles and (active or _has_runs(document))

    held = {}
    if plain_text:
        plain_found = _plain_index(plain_answers)
    else:
        held = _held_plain(
            answers=plain_answers, base=base, document=document, found=found
        )
        plain_found = dict(held.values())
    if not active and not styles:
        found = {
            key: dataclasses.replace(entry, runs=[]) for key, entry in found.items()
        }
        plain_found = {
            key: dataclasses.replace(entry, runs=[])
            for key, entry in plain_found.items()
        }
    return _Translator(
        base=base,
        found=found,
        held={key: pair[0] for key, pair in held.items()},
        plain_base=_plain_base(config, pdf_sha256=document.pdf_sha256),
        plain_found=plain_found,
        plain_text=plain_text,
        translate_to=base.translate_to,
    )


def _used_batches(
    *,
    answers: Mapping[str, TranslationAnswerFile | PlainAnswerFile],
    found: Mapping[str, _Found],
    holders: Mapping[str, Unit],
) -> Iterable[tuple[TranslationAnswerFile | PlainAnswerFile, dict[str, Unit]]]:
    """Group current locations by the batch that supplied the chosen wording."""

    batches: dict[str, dict[str, Unit]] = {}
    for key, unit in holders.items():
        if key in found:
            batches.setdefault(found[key].fingerprint, {})[key] = unit
    for name, places in batches.items():
        yield answers[name], places


def _verified(*, enabled: bool, records: Sequence[AnswerRecord]) -> bool:
    """Require a review for every translation and plain answer in use."""

    return enabled and all(record.verification is not None for record in records)


def _verifier_issues(
    record: AnswerRecord, *, holders: Mapping[str, Unit], sent: Sequence[PlainSent]
) -> list[ReviewIssue]:
    """List the problems the verifier found in an answer that no correction fixed.

    Parameters
    ----------
    record
        The answer's record, with what the verifier made of it.
    holders
        The first unit that holds each text sent, by the text's key.
    sent
        The texts sent.

    Returns
    -------
    list[ReviewIssue]
        One ``verifier`` issue per problem, in the verdict's order, when the
        verifier found problems and its correction is not used, or nothing. An issue
        whose ref names a text the document holds is on that text's first unit. One
        whose ref names a text the document no longer holds is left out, and one
        with no ref, or a ref that names no text sent, is on no page.
    """

    verification = record.verification
    if verification is None or verification.correction_applied:
        return []
    by_id = {text.id: text for text in sent}
    issues = []
    for problem in verification.problems:
        details: dict[str, object] = {
            "file": record.file,
            "kind": record.kind,
            "ref": problem.ref,
        }
        message = f"verifier: {problem.description}"
        text = by_id.get(problem.ref or "")
        if text is None:
            issues.append(
                ReviewIssue(
                    check="verifier",
                    details=details,
                    item_id=None,
                    left_because=None,
                    message=message,
                    page_index=None,
                    step="translation",
                )
            )
            continue
        unit = holders.get(text.key)
        if unit is None:
            continue
        page = unit.pages[0]
        snippet = textwrap.shorten(text.text, placeholder=" ...", width=60)
        issues.append(
            ReviewIssue(
                check="verifier",
                details=details
                | {"pages": unit.pages, "text": text.text, "unit": unit.id},
                item_id=unit.pieces[0].item,
                left_because=None,
                message=f"page {page + 1}: {message} (unit {unit.id}, text "
                f'"{snippet}")',
                page_index=page,
                step="translation",
            )
        )
    return issues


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
    """A batch of texts to send for their translations, or a saved one to review.

    Attributes
    ----------
    batch
        The texts, with their IDs in the batch.
    fingerprint
        The ``sha256:`` fingerprint of ``inputs``.
    inputs
        What the batch's answer depends on.
    saved
        The saved answer file the verifier is to review, or ``None`` when the model
        is to be asked.
    """

    batch: PlainBatch
    fingerprint: str
    inputs: TranslationBatchInputs
    saved: TranslationAnswerFile | None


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
        The batches of translations known now with no plain version, then the saved
        answers the verifier is to review, or nothing while ``plain_text`` is off.
        They are found again once the translations are made.
    reused
        Whether ``document.json``'s translations are current, so the document is
        used as it is.
    translation_answers
        The saved translation answer files, by fingerprint; empty with
        ``overwrite`` or when the document is reused.
    translation_batches
        The batches of texts with no translation to reuse, then the saved answers
        the verifier is to review.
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
    reviewed
        How many answers the verifier reviewed, translations and plain versions; 0
        when the document is reused.
    translations_asked
        How many texts were sent for their translations.
    """

    copied: int
    document: DocumentFile
    plain_asked: int
    reviewed: int
    translations_asked: int


def current_translations(document: DocumentFile, *, config: Config) -> DocumentFile:
    """Keep only translations that can be shown before the translation step.

    Assembly has already matched the source text, language evidence and runs. When a
    target is selected, check each held value against the answers translation
    would use, including any required reviews. This also works after a run with
    translation off, using the original inputs for retained versions.
    """

    record = document.translation
    if record is None:
        return document
    inputs = record.inputs
    if config.translate_to is not None:
        inputs = _translation_inputs(document, config=config)
        if _reusable(config=config, inputs=inputs, saved=record):
            return document
    elif record.fingerprint is not None:
        return document
    translation_answers, plain_answers = _saved_answers(
        active=config.translate_to is not None,
        config=config,
        document=document,
        quiet=True,
    )
    texts = _translator(
        config=config,
        document=document,
        plain_answers=plain_answers,
        translation_answers=translation_answers,
    )
    # A pending review can change the answer before it is used.
    if config.translate_to is not None and config.verify_translation:
        texts.found = {
            key: answer
            for key, answer in texts.found.items()
            if translation_answers[answer.fingerprint].verification is not None
        }
        texts.plain_found = {
            key: answer
            for key, answer in texts.plain_found.items()
            if not config.plain_text
            or plain_answers[answer.fingerprint].verification is not None
        }
    units = [map_texts(u, texts.changer(u, held=record)) for u in document.units]
    furniture = [
        map_texts(u, texts.changer(u, held=record)) for u in document.furniture
    ]
    kept = any(
        text.translation is not None
        for unit in [*units, *furniture]
        for text in unit_texts(unit)
    )
    records, translation_issues = _records(
        plain_answers=plain_answers,
        texts=texts,
        translation_answers=translation_answers,
    )
    issues = [issue for issue in document.issues if issue.step != "translation"]
    # Different saved answers can give the same wording. Assembly can
    # preserve a verified result only while every selected answer has a review.
    return document.model_copy(
        update={
            "furniture": furniture,
            "issues": [*issues, *translation_issues],
            "translation": record.model_copy(
                update={
                    "answers": records,
                    "fingerprint": None,
                    "inputs": inputs,
                    "verified": _verified(enabled=record.verified, records=records),
                }
            )
            if kept
            else None,
            "units": units,
        }
    )


def plan_translation(
    document: DocumentFile, *, config: Config, quiet: bool = False
) -> TranslationPlan:
    """Plan translation: reuse ``document.json``'s translations, or find what to ask.

    The document is reused when its translations' fingerprint matches, ``overwrite``
    is not set, and translation's verifier is off or reviewed every answer used.
    Otherwise the saved answers are loaded, unless ``overwrite`` is set, and a text
    is batched only when it is not already in the language and no saved answer holds
    its key. While the verifier is on, each saved answer used that it has not
    reviewed is batched for its review.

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
    if _reusable(config=config, inputs=inputs, saved=document.translation):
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

    translation_answers, plain_answers = _saved_answers(
        active=True, config=config, document=document, quiet=quiet
    )
    found = _translation_index(translation_answers)
    batches = _plan_translations(document, answers=translation_answers, config=config)
    if not quiet:
        if all(planned.saved is not None for planned in batches):
            logger.info("Translation: every text has its translation; answers reused")
        _log_requests(
            batches,
            missing=f"with no translation into {inputs.translate_to}",
            noun="text",
        )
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


def retained_plain_hashes(
    document: DocumentFile, *, config: Config, previous: DocumentFile
) -> dict[str, str]:
    """Keep the plain answer for each unchanged source through assembly.

    Bind the original answer before changing translation settings. Later
    assemblies can only carry that binding forward for surviving sources.
    """

    record = previous.translation
    target = config.translate_to
    if target is None and record is not None:
        target = record.language
    if (
        target is None
        or config.overwrite
        or (config.translate_to is not None and config.plain_text)
        or (record is not None and record.language != target)
    ):
        return {}

    saved = publication.previous_plain()
    if record is not None and record.inputs.plain_text:
        if config.translate_to is None:
            # The original answer records still identify the displayed pair.
            return {}
        translations, plain = _saved_answers(
            active=False, config=config, document=previous, quiet=True
        )
        held = _held_plain(
            answers=plain,
            base=_held_base(previous),
            document=previous,
            found=_translation_index(translations),
        )
        saved = {
            source: _plain_hash(entry=entry, key=key)
            for source, (key, entry) in held.items()
        }

    retained = {}
    for text in _texts(document):
        source = _source_key(text=text, translate_to=target)
        if source in saved and (
            text.translation_plain is not None or text.translation is None
        ):
            retained[source] = saved[source]
    return retained


async def translate_document(
    plan: TranslationPlan, *, config: Config, model: StepModel | None
) -> TranslationResult:
    """Ask for the translations and plain versions not saved, then write the document.

    The translations come first. Once they are made, the translations with no
    plain version are found again and asked for. While translation's verifier is on,
    each answer, new or saved without a review, is reviewed right after it is
    accepted. With ``overwrite`` set, saved answers are removed before the first
    request. A request that fails stops the step before ``document.json`` is
    written, and the answers already saved are kept.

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
        The document, how many texts the model was sent for their translations and
        for their plain versions, and how many answers the verifier reviewed.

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
            copied=0,
            document=plan.document,
            plain_asked=0,
            reviewed=0,
            translations_asked=0,
        )
    if model is not None and plan.asks_model:
        verify = config.verify_translation
        jobs = [
            job
            for item in plan.translation_batches
            for job in _Job(
                agent=TRANSLATOR, target=f"batch {item.batch.number}"
            )._pending(answered=item.saved is not None, verify=verify)
        ]
        await model.model._plan(
            jobs=jobs or _plain_jobs(plan.plain_batches, verify=verify)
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
    if model is not None and plan.translation_batches and config.plain_text:
        remaining = dataclasses.replace(
            plan, plain_batches=batches, translation_batches=[]
        )
        await model.model._plan(
            estimate=estimate_translation(
                config=config,
                plain=translation_plain_request_sizes(remaining, config=config),
                translations=[],
            ),
            jobs=_plain_jobs(batches, verify=config.verify_translation),
            reason="Plain text after translation and any corrections",
        )
    if batches:
        _log_requests(batches, missing="with no plain version", noun="translation")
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
    # Every batch planned gets a review while the verifier is on: a saved answer is
    # batched only for its review.
    sent = [*plan.translation_batches, *batches]
    return TranslationResult(
        copied=sum(
            _in_language(text, translate_to=translate_to)
            for text in _texts(plan.document)
        ),
        document=document,
        plain_asked=sum(
            len(planned.batch.texts) for planned in batches if planned.saved is None
        ),
        reviewed=len(sent) if config.verify_translation else 0,
        translations_asked=sum(
            len(planned.batch.texts)
            for planned in plan.translation_batches
            if planned.saved is None
        ),
    )


def translation_plain_request_sizes(
    plan: TranslationPlan, *, config: Config
) -> list[AssemblyRequestSize]:
    """Measure the plain-version requests of translations, for the cost estimate.

    The batches of translations known now are measured as they are, a saved answer
    to review marked as answered. Each batch of texts still to translate adds one
    plain-version request of its texts, since a translation is about as long as its
    text.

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
    answer = PlainAnswer if config.styles else TextOnlyPlainAnswer
    answer_format = len(json.dumps(answer.model_json_schema()))
    batches = [(planned.batch, planned.saved) for planned in plan.plain_batches] + [
        (planned.batch, None)
        for planned in plan.translation_batches
        if planned.saved is None
    ]
    sizes = []
    for batch, saved in batches:
        prompts = plain_request(
            batch,
            instructions=config.advanced.translation.instructions,
            subject="translation",
        )
        sizes.append(
            _text_size(
                len(prompts.system_message) + len(prompts.user_message) + answer_format,
                review=review_chars(
                    saved, text_only=None if batch.styles else TextOnlyPlainAnswer
                ),
            )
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
        config.advanced.translation.instructions,
        styles=config.styles,
        subject="translation",
    )
    answer = PlainAnswer if config.styles else TextOnlyPlainAnswer
    return _sizes_before_document(
        facts=facts,
        fixed=len(instructions) + len(json.dumps(answer.model_json_schema())),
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
        The request size of each batch of texts to translate, then of each saved
        answer to review, marked as answered, in batch order.
    """

    answer_formats = {
        styles: len(json.dumps(answer.model_json_schema()))
        for styles, answer in (
            (True, TranslationAnswer),
            (False, TextOnlyTranslationAnswer),
        )
    }
    sizes = []
    for planned in plan.translation_batches:
        prompts = translation_request(
            planned.batch,
            instructions=planned.inputs.instructions,
            translate_to=planned.inputs.translate_to,
        )
        sizes.append(
            _text_size(
                len(prompts.system_message)
                + len(prompts.user_message)
                + answer_formats[planned.batch.styles],
                review=review_chars(
                    planned.saved,
                    text_only=None
                    if planned.batch.styles
                    else TextOnlyTranslationAnswer,
                ),
            )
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
        config.advanced.translation.instructions,
        styles=config.styles,
        translate_to=config.translate_to,
    )
    answer = TranslationAnswer if config.styles else TextOnlyTranslationAnswer
    return _sizes_before_document(
        facts=facts,
        fixed=len(instructions) + len(json.dumps(answer.model_json_schema())),
    )
