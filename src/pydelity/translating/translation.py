"""Translation: every text of ``document.json`` in the language ``translate_to`` names.

Before reusing wording, replay each contributing request with its original
number, proposal and checks. The document can be reused when its selected texts,
runs, answers and issues agree with that replay.

When all nonblank sources match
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
import dataclasses
import json
import math
import textwrap

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version

# Third Party Library
import langcodes

from loguru import logger

# Package Library
from pydelity.assembling.assembly import (
    DOCUMENT_FILE_NAME,
    document_basis,
    held_key,
    source_document,
)
from pydelity.assembling.chains import counted, map_texts, unit_texts
from pydelity.assembling.llm import StepModel
from pydelity.assembling.prompts import (
    PLAIN_BATCH_CHARS,
    simplifier_instructions,
    verifier_instructions,
)
from pydelity.assembling.prompts import PROMPT_VERSION as PLAIN_PROMPT_VERSION
from pydelity.assembling.schemas import (
    AnswerRecord,
    DocumentFile,
    PlainAnswer,
    PlainAnswerFile,
    PlainInputs,
    PlainSent,
    Text,
    TextOnlyPlainAnswer,
    TranslationInputs,
    TranslationRecord,
    TranslationSettings,
    Unit,
    language_key,
    verifier_outcome,
    without_texts,
)
from pydelity.assembling.validators import blank_replacement
from pydelity.assembling.wording import (
    CheckedBatch,
    FoundWording,
    PlannedBatch,
    batch_issues,
    batches_current,
    checked_batches,
    index_answers,
    plain_index,
    plan_batches,
    publish_batches,
    request_chars,
    text_key,
)
from pydelity.config.schemas import Config, is_language_tag
from pydelity.costs.budget import AssemblyRequestSize, estimate_translation
from pydelity.costs.schemas import StepEstimate
from pydelity.pipeline.current import OutputFolder
from pydelity.review import ReviewIssue
from pydelity.schema_versions import (
    DOCUMENT_SCHEMA_VERSION,
)
from pydelity.styles import StyledText, StylePiece
from pydelity.surveying.schemas import Facts
from pydelity.translating.prompts import (
    PROMPT_VERSION,
    translator_instructions,
)
from pydelity.translating.schemas import (
    TextOnlyTranslationAnswer,
    TranslationAnswer,
    TranslationAnswerFile,
    TranslationBatchInputs,
)
from pydelity.utils.coroutines import run_each
from pydelity.utils.fingerprints import prompt_hash
from pydelity.utils.pdf import request_fingerprint

# What one page adds to the translation requests, in characters, besides its
# text-layer characters, for the estimate before the page files exist: the ID,
# language and JSON of each of its texts, and the styled stretches of those printed
# with styles, which add a few hundred to a few thousand characters on a typical page.
_PAGE_CHARS = 6_000

# The kind of the answer file of a batch of translations' plain versions, the start of
# its name.
_PLAIN_KIND = "plain"

# The folder in the output folder that holds translation's answer files.
TRANSLATION_FOLDER_NAME = "translation"


class _Translator:
    """Gives texts their translations and plain versions, and notes who holds them.

    Attributes
    ----------
    complete
        Whether every required text has evidence, including reported omissions.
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
        found: dict[str, FoundWording],
        held: Mapping[str, str],
        plain_base: PlainInputs,
        plain_found: dict[str, FoundWording],
        plain_text: bool,
        styles: bool,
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
        styles
            Whether to display the selected runs.
        translate_to
            The language to translate into, as a BCP-47 tag.
        """

        self._base = base
        self._held = held
        self._plain_base = plain_base
        self._plain_text = plain_text
        self._styles = styles
        self._translate_to = translate_to
        self.complete = True
        self.copied = 0
        self.found = found
        self.holders: dict[str, Unit] = {}
        self.plain_found = plain_found
        self.plain_holders: dict[str, Unit] = {}

    def _plain(
        self, *, previous: Text | None, text: Text, translation: StyledText, unit: Unit
    ) -> StyledText | None:
        """Register only plain versions that survive the assembly pause."""

        key = self._plain_key(text=text, translation=translation)
        if key is None:
            return None
        answer = self.plain_found.get(key)
        if answer is None:
            self.complete = False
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

    def _plain_key(self, *, text: Text, translation: StyledText) -> str | None:
        """Use the selected source and target before changing the displayed runs."""

        if self._plain_text:
            target = _target_text(translation, translate_to=self._translate_to)
            return _translated_key(base=self._plain_base, source=text, target=target)
        source = _source_key(text=text, translate_to=self._translate_to)
        return self._held.get(source)

    def changer(
        self, unit: Unit, *, held: Mapping[str, Text] | None = None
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

            previous = None if held is None else held.get(held_key(text))
            if held is not None and previous is None:
                return text
            translation = _translation(
                text, base=self._base, found=self.found, translate_to=self._translate_to
            )
            if translation is None or (
                previous is not None
                and (
                    translation.text != previous.translation
                    or translation.runs != tuple(previous.translation_styles)
                )
            ):
                if held is None:
                    key = text_key(text, base=self._base, step="translation")
                    self.holders.setdefault(key, unit)
                    if key not in self.found:
                        self.complete = False
                return text
            if _in_language(text, translate_to=self._translate_to):
                self.copied += 1
            else:
                self.holders.setdefault(
                    text_key(text, base=self._base, step="translation"), unit
                )
            plain = self._plain(
                previous=previous,
                text=text,
                translation=translation,
                unit=unit,
            )
            return text.model_copy(
                update={
                    "translation": translation.text,
                    "translation_plain": None if plain is None else plain.text,
                    "translation_plain_styles": []
                    if plain is None or not self._styles
                    else list(plain.runs),
                    "translation_styles": list(translation.runs)
                    if self._styles
                    else [],
                }
            )

        return change

    def restrict(self, *, document: DocumentFile, held: dict[str, Text] | None) -> None:
        """Keep the answers that can affect this selection across all entry points."""

        found = {}
        plain = {}
        for text in _texts(document):
            if held is not None and held_key(text) not in held:
                continue
            key = text_key(text, base=self._base, step="translation")
            if key in self.found:
                found[key] = self.found[key]
            target = _translation(
                base=self._base,
                found=self.found,
                text=text,
                translate_to=self._translate_to,
            )
            if target is None:
                continue
            plain_key = self._plain_key(text=text, translation=target)
            if plain_key is not None and plain_key in self.plain_found:
                plain[plain_key] = self.plain_found[plain_key]
        self.found = found
        self.plain_found = plain

    def retained(self) -> dict[str, str]:
        """Keep the original answer identity with each surviving plain version."""

        return {
            source: _plain_hash(entry=self.plain_found[key], key=key)
            for source, key in self._held.items()
            if key in self.plain_holders
        }


@dataclass(frozen=True)
class _Wording:
    """The selected translations together with their proofs and objections."""

    complete: bool
    copied: int
    furniture: list[Unit]
    issues: list[ReviewIssue]
    records: list[AnswerRecord]
    retained: dict[str, str]
    units: list[Unit]


async def _answered[FileT: (PlainAnswerFile, TranslationAnswerFile)](
    batches: Sequence[PlannedBatch[FileT]], *, config: Config, model: StepModel
) -> dict[str, CheckedBatch[FileT]]:
    """Ask for or review every batch, and return the saved answers by fingerprint."""

    async def answer(planned: PlannedBatch[FileT]) -> CheckedBatch[FileT]:
        """Send one batch, and its review when that is due."""

        return await planned.answer(model=model, verify=config.verify_translation)

    found = await run_each(answer, items=batches, limit=model.concurrent_requests)
    return {checked.file.fingerprint: checked for checked in found}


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
    folder: OutputFolder,
    preview: bool = False,
) -> tuple[DocumentFile, dict[str, str]]:
    """Give every text its translation and the translation's plain version.

    Keep the selected checks and unresolved objections with the texts that
    still use the corresponding answer.

    Parameters
    ----------
    plan
        The plan, from `plan_translation`, with every answer and no document to
        reuse.
    config
        The run's settings.
    folder
        The output folder.
    preview
        Whether to leave out the log line, for a comparison.

    Returns
    -------
    tuple[DocumentFile, dict[str, str]]
        The document with its translations, and the plain versions that it keeps
        while ``plain_text`` is off.
    """

    document = plan.document
    translate_to = plan.inputs.translate_to
    selected = _wording(
        base=_base(config, pdf_sha256=document.pdf_sha256),
        document=document,
        plain_answers=plan.plain_answers,
        plain_text=config.plain_text,
        previous=None,
        retained=_previous_plain(folder),
        translation_answers=plan.translation_answers,
        verify=False,
    )
    furniture, units = selected.furniture, selected.units
    records = selected.records
    issues = [issue for issue in document.issues if issue.step != "translation"]
    issues.extend(selected.issues)

    every = [text for unit in [*units, *furniture] for text in unit_texts(unit)]
    if not preview:
        logger.info(
            "Translation: {translated} into {language} ({copied} already in it), "
            "{plain} with a plain version, {missed} without a translation",
            copied=selected.copied,
            language=translate_to,
            missed=counted(sum(text.translation is None for text in every), "text"),
            plain=counted(
                sum(text.translation_plain is not None for text in every), "text"
            ),
            translated=counted(
                sum(text.translation is not None for text in every), "text"
            ),
        )
    translated = document.model_copy(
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
    return translated, {} if config.plain_text else selected.retained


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

    return request_fingerprint(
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


def _held_answers(
    *,
    answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    document: DocumentFile,
    translate_to: str,
) -> dict[tuple[str, str], tuple[str, FoundWording]]:
    """Index saved answers by the full simplifier input and evidence of use."""

    record = document.translation
    files: set[str] = set()
    if (
        record is not None
        and record.language == translate_to
        and record.inputs.plain_text
    ):
        files = {answer.file for answer in record.answers if answer.kind == _PLAIN_KIND}

    styled = document.assembly.inputs.styles
    held: dict[tuple[str, str], tuple[str, FoundWording]] = {}
    for name, checked in answers.items():
        answer = checked.file
        if answer.inputs.pdf_sha256 != document.pdf_sha256:
            continue
        linked = f"{TRANSLATION_FOLDER_NAME}/{checked.name}" in files
        found = plain_index({name: checked})
        for sent in checked.members:
            entry = found.get(sent.key)
            if (
                entry is None
                or sent.language not in (translate_to, None)
                or not entry.given
            ):
                continue
            # Two translations can look alike after their runs are removed.
            # Compare the original input even when displaying plain text only.
            target = sent.key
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
    answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    base: TranslationBatchInputs,
    document: DocumentFile,
    found: Mapping[str, FoundWording],
    retained: Mapping[str, str],
) -> dict[str, tuple[str, FoundWording]]:
    """Match each source to its own plain answer before stripping any runs."""

    if not answers:
        return {}
    bases = {
        prompt_hash(item.file.inputs.model_dump(exclude={"texts"})): item.file.inputs
        for item in answers.values()
    }
    candidates = _held_answers(
        answers=answers, document=document, translate_to=base.translate_to
    )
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
            original=original is not None, saved=retained.get(source), text=text
        )
        if proof is None:
            continue
        translation = _translation(
            base=base, found=found, text=text, translate_to=base.translate_to
        )
        if translation is None or (
            text.translation is not None
            and (
                translation.text != text.translation
                or (
                    document.assembly.inputs.styles
                    and translation.runs != tuple(text.translation_styles)
                )
            )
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
        target = _target_text(translation, translate_to=base.translate_to)
        settings_used = (
            [_plain_base(original)]
            if original is not None and text.translation is not None
            else bases.values()
        )
        for settings in settings_used:
            key = _translated_key(base=settings, source=text, target=target)
            pair = candidates.get((key, proof))
            if pair is not None:
                held[source] = pair
                break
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


def _held_texts(
    previous: DocumentFile, *, found: Mapping[str, FoundWording]
) -> dict[str, Text]:
    """Prove the prior translation before matching it to a new source."""

    base = _held_base(previous)
    held = {}
    for text in _texts(previous):
        if text.translation is None:
            continue
        target = _translation(
            base=base, found=found, text=text, translate_to=base.translate_to
        )
        if target is None or target.text != text.translation:
            continue
        if previous.assembly.inputs.styles and target.runs != tuple(
            text.translation_styles
        ):
            continue
        held[held_key(text)] = text.model_copy(
            update={"translation_styles": list(target.runs)}
        )
    return held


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
    planned: Sequence[PlannedBatch[PlainAnswerFile]]
    | Sequence[PlannedBatch[TranslationAnswerFile]],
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
            batches=counted(len(new), "request"),
            missing=missing,
            texts=counted(sum(len(batch.batch.texts) for batch in new), noun),
        )
    reviews = len(planned) - len(new)
    if reviews:
        logger.info(
            "Translation: {answers} for the verifier to review",
            answers=counted(reviews, "saved answer"),
        )


def _plain_base(base: TranslationBatchInputs) -> PlainInputs:
    """Use the translator's settings for each translated plain request."""

    return PlainInputs(
        instructions=base.instructions,
        model=base.model,
        pdf_sha256=base.pdf_sha256,
        prompt_version=PLAIN_PROMPT_VERSION,
        settings=base.settings,
        styles=base.styles,
        texts=[],
    )


def _plain_hash(*, entry: FoundWording, key: str) -> str:
    """Bind the answer file, original simplifier input and retained result."""

    return prompt_hash(entry.fingerprint, key, entry.value, entry.runs)


def _plan_plain(
    document: DocumentFile,
    *,
    answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    config: Config,
    found: Mapping[str, FoundWording],
) -> list[PlannedBatch[PlainAnswerFile]]:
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
    list[PlannedBatch[PlainAnswerFile]]
        The batches to ask for, each translation once, in reading order of its first
        use, then, while translation's verifier is on, the saved answers used that
        it has not reviewed; nothing while ``plain_text`` is off. A text with no
        translation yet has none to send.
    """

    if not config.plain_text:
        return []
    translate_to = _language(config)
    base = _base(config, pdf_sha256=document.pdf_sha256)
    plain_base = _plain_base(base)

    def targets() -> Iterable[tuple[str, Text]]:
        """Pair each available translation with the key for its source and target."""

        for text in _texts(document):
            translation = _translation(
                base=base, found=found, text=text, translate_to=translate_to
            )
            if translation is None:
                continue
            target = _target_text(translate_to=translate_to, translation=translation)
            key = _translated_key(base=plain_base, source=text, target=target)
            yield key, target

    return plan_batches(
        targets(),
        answers=answers,
        base=plain_base,
        found=plain_index(answers),
        model_type=PlainAnswerFile,
        step="translation",
        verify=config.verify_translation,
    )


def _plan_translations(
    document: DocumentFile,
    *,
    answers: Mapping[str, CheckedBatch[TranslationAnswerFile]],
    config: Config,
    found: Mapping[str, FoundWording],
) -> list[PlannedBatch[TranslationAnswerFile]]:
    """Find the texts with no translation in the saved answers, in batches.

    Parameters
    ----------
    document
        The document.
    answers
        The saved translation answer files, by fingerprint.
    config
        The run's settings.
    found
        The translations selected for planning both kinds of request.

    Returns
    -------
    list[PlannedBatch[TranslationAnswerFile]]
        The batches to ask for, each text and language once, in reading order of its
        first use, then, while translation's verifier is on, the saved answers used
        that it has not reviewed. A text already in the language to translate into
        is not sent.
    """

    translate_to = _language(config)
    base = _base(config, pdf_sha256=document.pdf_sha256)
    return plan_batches(
        (
            (text_key(text, base=base, step="translation"), text)
            for text in _texts(document)
            if not _in_language(text=text, translate_to=translate_to)
        ),
        answers=answers,
        base=base,
        found=found,
        model_type=TranslationAnswerFile,
        step="translation",
        verify=config.verify_translation,
    )


def _previous_plain(folder: OutputFolder) -> Mapping[str, str]:
    """Return the plain versions that the intact ``document.json`` keeps."""

    record = folder.record(DOCUMENT_FILE_NAME)
    if record is None or not record.translation:
        return {}
    saved = folder.saved(DOCUMENT_FILE_NAME, model_type=DocumentFile)
    return {} if saved is None else record.translation


def _record(
    checked: CheckedBatch[TranslationAnswerFile] | CheckedBatch[PlainAnswerFile],
    *,
    holders: Mapping[str, Unit],
) -> AnswerRecord:
    """Record the answer and the verdict for the texts in use."""

    answer = checked.file
    return without_texts(
        AnswerRecord(
            checks=[*checked.checks],
            file=f"{TRANSLATION_FOLDER_NAME}/{checked.name}",
            kind=answer.kind,
            page_index=None,
            target=None,
            verification=verifier_outcome(answer.verification),
        ),
        {text.id for text in answer.inputs.texts if text.key not in holders},
    )


def _records(
    *,
    plain_answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    texts: _Translator,
    translation_answers: Mapping[str, CheckedBatch[TranslationAnswerFile]],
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
    for checked, holders in [*translations, *plain]:
        answer = checked.file
        record = _record(checked, holders=holders)
        records.append(record)
        issues += batch_issues(
            answer=answer,
            checks=checked.checks,
            file=record.file,
            holders=holders,
            step="translation",
        )
        issues += _verifier_issues(record, holders=holders, sent=answer.inputs.texts)
    return records, issues


def _saved_answers(
    *,
    active: bool,
    config: Config,
    document: DocumentFile,
    folder: OutputFolder,
    quiet: bool,
) -> tuple[
    dict[str, CheckedBatch[TranslationAnswerFile]],
    dict[str, CheckedBatch[PlainAnswerFile]],
]:
    """Read translation and plain answers without scheduling any requests."""

    if config.overwrite:
        return {}, {}
    source = document.translation
    retained = (
        {answer.file for answer in source.answers} if source is not None else set()
    )
    checked = checked_batches(
        files=None if active else retained,
        folder=folder,
        model_type=TranslationAnswerFile,
        quiet=quiet,
        step="translation",
    )
    plain_active = active and config.plain_text
    if not plain_active and not retained and not _previous_plain(folder):
        return checked, {}
    # Held plain versions keep the instructions used when they were given.
    return checked, checked_batches(
        folder=folder,
        model_type=PlainAnswerFile,
        quiet=quiet or not plain_active,
        step="translation",
    )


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
    return [_text_size(fixed + math.ceil(sent / count)) for _ in range(count)]


def _source_key(*, text: Text, translate_to: str) -> str:
    """Identify the original text across translation requests and reassembly."""

    return prompt_hash(translate_to, text.text, language_key(text), text.styles)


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


def _text_size(chars: int) -> AssemblyRequestSize:
    """Size a forecast request for text that does not exist yet."""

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


async def _translate(
    plan: "TranslationPlan", *, config: Config, model: StepModel
) -> "TranslationPlan":
    """Ask for the translations, then find the plain versions they need."""

    answers = plan.translation_answers | await _answered(
        plan.translation_batches, config=config, model=model
    )
    plan = dataclasses.replace(
        plan, translation_answers=answers, translation_batches=[]
    )
    if not config.plain_text:
        return plan
    # A new answer or a correction can change the texts to simplify.
    plan = dataclasses.replace(
        plan,
        plain_batches=_plan_plain(
            answers=plan.plain_answers,
            config=config,
            document=plan.document,
            found=_translation_index(answers),
        ),
    )
    plan.plan_writes(model.model.folder)
    await model.model.plan(
        estimate=plan.estimate(config),
        reason="Plain text after translation and any corrections",
    )
    return plan


def _translated_key(*, base: PlainInputs, source: Text, target: Text) -> str:
    """Bind a translated plain version to both its source and its styled target."""

    return prompt_hash(
        held_key(source),
        text_key(target, base=base, step="translation"),
        target.language,
    )


def _translation(
    text: Text,
    *,
    base: TranslationBatchInputs,
    found: Mapping[str, FoundWording],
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
    held = found.get(text_key(text, base=base, step="translation"))
    if held is None or not held.given or held.value is None:
        return None
    return StyledText(runs=tuple(held.runs), text=held.value)


def _translation_index(
    answers: Mapping[str, CheckedBatch[TranslationAnswerFile]],
) -> dict[str, FoundWording]:
    """Find each text's translation in the saved answers, by the text's key.

    Parameters
    ----------
    answers
        The translation answer files, by fingerprint.

    Returns
    -------
    dict[str, FoundWording]
        Each text sent, by its key.
    """

    return index_answers(answers=answers, values=_translation_values)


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
        styles=config.styles,
        translate_to=_language(config),
    )


def _translation_values(
    file: TranslationAnswerFile,
) -> dict[str, tuple[str, list[StylePiece] | None]]:
    """Keep the first usable translation of each submitted ID."""

    sent = {text.id: text.text for text in file.inputs.texts}
    given: dict[str, tuple[str, list[StylePiece] | None]] = {}
    for text in file.kept.texts:
        if text.id in sent and not blank_replacement(
            plain=False, source=sent[text.id], value=text.translation
        ):
            given.setdefault(text.id, (text.translation, text.translation_styles))
    return given


def _translator(  # noqa: PLR0913 - selected translation and plain answers
    *,
    base: TranslationBatchInputs,
    document: DocumentFile,
    plain_answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    plain_text: bool,
    retained: Mapping[str, str],
    styles: bool,
    translation_answers: Mapping[str, CheckedBatch[TranslationAnswerFile]],
) -> _Translator:
    """Use the same answer keys for held texts and completed translations."""

    found = _translation_index(translation_answers)
    held = {}
    if plain_text:
        plain_found = plain_index(plain_answers)
    else:
        held = _held_plain(
            answers=plain_answers,
            base=base,
            document=document,
            found=found,
            retained=retained,
        )
        plain_found = dict(held.values())
    return _Translator(
        base=base,
        found=found,
        held={key: pair[0] for key, pair in held.items()},
        plain_base=_plain_base(base),
        plain_found=plain_found,
        plain_text=plain_text,
        styles=styles,
        translate_to=base.translate_to,
    )


def _used_batches(
    *,
    answers: Mapping[
        str, CheckedBatch[TranslationAnswerFile] | CheckedBatch[PlainAnswerFile]
    ],
    found: Mapping[str, FoundWording],
    holders: Mapping[str, Unit],
) -> Iterable[
    tuple[
        CheckedBatch[TranslationAnswerFile] | CheckedBatch[PlainAnswerFile],
        dict[str, Unit],
    ]
]:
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


def _wording(  # noqa: PLR0913 - checked evidence and selection
    *,
    base: TranslationBatchInputs,
    document: DocumentFile,
    plain_answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    plain_text: bool,
    previous: DocumentFile | None,
    retained: Mapping[str, str],
    translation_answers: Mapping[str, CheckedBatch[TranslationAnswerFile]],
    verify: bool,
) -> _Wording:
    """Apply checked answers to current units for planning, writing and load."""

    source = source_document(document)
    texts = _translator(
        base=base,
        document=previous if previous is not None else document,
        plain_answers=plain_answers,
        plain_text=plain_text,
        retained=retained,
        styles=source.assembly.inputs.styles,
        translation_answers=translation_answers,
    )
    held = None
    if previous is not None:
        eligible = _held_texts(previous, found=texts.found)
        sources = {held_key(text) for text in _texts(source)}
        held = {key: value for key, value in eligible.items() if key in sources}
    if verify:
        # An outstanding review can change the selected target before a pause.
        texts.found = {
            key: answer
            for key, answer in texts.found.items()
            if translation_answers[answer.fingerprint].file.verification is not None
        }
        if plain_text:
            texts.plain_found = {
                key: answer
                for key, answer in texts.plain_found.items()
                if plain_answers[answer.fingerprint].file.verification is not None
            }

    texts.restrict(document=source, held=held)
    units = [map_texts(u, texts.changer(u, held=held)) for u in source.units]
    furniture = [map_texts(u, texts.changer(u, held=held)) for u in source.furniture]
    records, issues = _records(
        plain_answers=plain_answers,
        texts=texts,
        translation_answers=translation_answers,
    )
    return _Wording(
        complete=texts.complete,
        copied=texts.copied,
        furniture=furniture,
        issues=issues,
        records=records,
        retained=texts.retained(),
        units=units,
    )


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
        Checked plain answers, including the ones needed for held translations.
    plain_batches
        The batches of translations known now with no plain version, then the saved
        answers the verifier is to review, or nothing while ``plain_text`` is off.
        They are found again once the translations are made.
    reused
        Whether ``document.json``'s translations are current, so the document is
        used as it is.
    translation_answers
        Checked translation answers by fingerprint, empty with ``overwrite``.
    translation_batches
        The batches of texts with no translation to reuse, then the saved answers
        the verifier is to review.
    """

    document: DocumentFile
    inputs: TranslationInputs
    plain_answers: dict[str, CheckedBatch[PlainAnswerFile]]
    plain_batches: list[PlannedBatch[PlainAnswerFile]]
    reused: bool
    translation_answers: dict[str, CheckedBatch[TranslationAnswerFile]]
    translation_batches: list[PlannedBatch[TranslationAnswerFile]]

    @property
    def asks_model(self) -> bool:
        """Whether a request is planned."""

        return bool(self.translation_batches or self.plain_batches)

    def estimate(self, config: Config) -> StepEstimate:
        """Estimate the requests the plan sends, before anything is spent.

        Each batch of texts still to translate also adds one request for the plain
        versions of its translations, since a translation is about as long as its
        text.

        Parameters
        ----------
        config
            The run's settings.

        Returns
        -------
        StepEstimate
            The step's estimate.
        """

        new = [batch for batch in self.translation_batches if batch.saved is None]
        return estimate_translation(
            config=config,
            plain=[batch.size for batch in self.plain_batches]
            + [
                _text_size(
                    request_chars(
                        batch.batch,
                        instructions=batch.inputs.instructions,
                        step="translation",
                        translate_to=None,
                    )
                )
                for batch in (new if config.plain_text else [])
            ],
            translations=[batch.size for batch in self.translation_batches],
        )

    def plan_writes(self, folder: OutputFolder) -> None:
        """Check where the next answers go before anything is sent.

        Parameters
        ----------
        folder
            The output folder.

        Raises
        ------
        OutputError
            If pydelity did not write a file that an answer would replace.
        """

        for batch in self.translation_batches or self.plain_batches:
            folder.plan_write(f"{TRANSLATION_FOLDER_NAME}/{batch.name}")

    def show_answers(self, document: DocumentFile, *, folder: OutputFolder) -> None:
        """Show the answers that a document's translations use.

        Parameters
        ----------
        document
            The translated document.
        folder
            The output folder.
        """

        if document.translation is not None:
            publish_batches(
                answers={**self.translation_answers, **self.plain_answers},
                folder=folder,
                records=document.translation.answers,
                step="translation",
            )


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


def current_translations(
    document: DocumentFile,
    *,
    config: Config,
    folder: OutputFolder,
    previous: DocumentFile | None,
    publish: bool,
) -> DocumentFile:
    """Select proven variants for the current assembly, including at a pause.

    The earlier document identifies the requested wording. Use the checked
    answers and current units to rebuild every reference and objection.
    Estimates set ``publish`` to false and leave the output folder untouched.
    """

    if previous is None or previous.translation is None:
        return document
    record = previous.translation
    active = config.translate_to is not None
    if active and config.translate_to != record.language:
        return source_document(document)
    inputs = _translation_inputs(document, config=config) if active else record.inputs
    translations, plain = _saved_answers(
        active=active, config=config, document=previous, folder=folder, quiet=True
    )
    selected = _wording(
        base=_base(config, pdf_sha256=document.pdf_sha256)
        if active
        else _held_base(previous),
        document=document,
        plain_answers=plain,
        plain_text=active and config.plain_text,
        previous=previous,
        retained=_previous_plain(folder),
        translation_answers=translations,
        verify=active and config.verify_translation,
    )
    if publish:
        publish_batches(
            answers={**translations, **plain},
            folder=folder,
            records=selected.records,
            step="translation",
        )
    source = source_document(document)
    issues = [*source.issues, *selected.issues]
    if (
        document.translation == record
        and inputs == record.inputs
        and selected.records == record.answers
        and selected.units == document.units
        and selected.furniture == document.furniture
        and issues == document.issues
    ):
        return document
    if not any(
        text.translation is not None
        for unit in [*selected.units, *selected.furniture]
        for text in unit_texts(unit)
    ):
        return source
    return source.model_copy(
        update={
            "furniture": selected.furniture,
            "issues": issues,
            "translation": record.model_copy(
                update={
                    "answers": selected.records,
                    "fingerprint": None,
                    "inputs": inputs,
                    "verified": _verified(
                        enabled=record.verified, records=selected.records
                    ),
                }
            ),
            "units": selected.units,
        }
    )


def is_current_translation(document: DocumentFile, *, folder: OutputFolder) -> bool:
    """Say whether a saved document's translations still follow from their answers.

    Parameters
    ----------
    document
        The document, as ``document.json`` holds it.
    folder
        The output folder.

    Returns
    -------
    bool
        Whether the recorded settings and answers give the same translations.
    """

    record = document.translation
    source = source_document(document)
    if record is None:
        return document == source
    inputs = record.inputs
    complete = record.fingerprint is not None
    if (
        record.language != inputs.translate_to
        or inputs.prompt_version != PROMPT_VERSION
        or (
            complete
            and (
                record.fingerprint != _document_fingerprint(inputs)
                or inputs.assembly_fingerprint != document.assembly.fingerprint
                or inputs.styles != document.assembly.inputs.styles
            )
        )
    ):
        return False

    used = {answer.file for answer in record.answers}
    translations = checked_batches(
        files=used,
        folder=folder,
        model_type=TranslationAnswerFile,
        quiet=True,
        step="translation",
    )
    plain = checked_batches(
        files=used,
        folder=folder,
        model_type=PlainAnswerFile,
        quiet=True,
        step="translation",
    )
    selected = _wording(
        base=_held_base(document),
        document=document if complete else source,
        plain_answers=plain,
        plain_text=complete and inputs.plain_text,
        previous=None if complete else document,
        retained=_previous_plain(folder),
        translation_answers=translations,
        verify=False,
    )
    return (
        (not complete or selected.complete)
        and selected.units == document.units
        and selected.furniture == document.furniture
        and selected.records == record.answers
        and [*source.issues, *selected.issues] == document.issues
        and _verified(enabled=record.verified, records=selected.records)
        == record.verified
        and batches_current(
            answers={**translations, **plain},
            folder=TRANSLATION_FOLDER_NAME,
            records=record.answers,
        )
    )


def plan_translation(
    document: DocumentFile, *, config: Config, folder: OutputFolder, quiet: bool = False
) -> TranslationPlan:
    """Find missing translations and replay the selected batches before reuse.

    Check eligible texts and any required reviews under the current settings.
    Replan translated plain versions after the actual translations are selected.

    Parameters
    ----------
    document
        The assembled document, as ``document.json`` holds it.
    config
        The run's settings, with ``translate_to`` set.
    folder
        The output folder.
    quiet
        Whether to leave out the warnings and log lines and remove no file, for the
        cost estimate.

    Returns
    -------
    TranslationPlan
        The plan.
    """

    inputs = _translation_inputs(document, config=config)
    translation_answers, plain_answers = _saved_answers(
        active=True, config=config, document=document, folder=folder, quiet=quiet
    )
    found = _translation_index(translation_answers)
    batches = _plan_translations(
        answers=translation_answers, config=config, document=document, found=found
    )
    if not quiet:
        if all(planned.saved is not None for planned in batches):
            logger.info("Translation: every text has its translation; answers reused")
        _log_requests(
            batches,
            missing=f"with no translation into {inputs.translate_to}",
            noun="text",
        )
    plan = TranslationPlan(
        document=document,
        inputs=inputs,
        plain_answers=plain_answers,
        plain_batches=_plan_plain(
            answers=plain_answers, config=config, document=document, found=found
        ),
        reused=False,
        translation_answers=translation_answers,
        translation_batches=batches,
    )
    saved = document.translation
    if saved is None or plan.asks_model or config.overwrite:
        return plan
    rebuilt, _ = _build(plan, config=config, folder=folder, preview=True)
    if rebuilt.translation is None:
        return plan
    comparable = rebuilt.model_copy(
        update={
            "pydelity_version": document.pydelity_version,
            "translation": rebuilt.translation.model_copy(
                update={"translated_at": saved.translated_at}
            ),
        }
    )
    return dataclasses.replace(
        plan,
        reused=comparable == document
        and batches_current(
            answers={**translation_answers, **plain_answers},
            folder=TRANSLATION_FOLDER_NAME,
            records=saved.answers,
        ),
    )


def retained_plain_hashes(
    document: DocumentFile,
    *,
    config: Config,
    folder: OutputFolder,
    previous: DocumentFile | None,
) -> dict[str, str]:
    """Keep the plain answer for each unchanged source through assembly.

    Bind the original answer before changing translation settings. Later
    assemblies can only carry that binding forward for surviving sources.
    """

    if previous is None:
        return {}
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

    saved = _previous_plain(folder)
    if record is not None and (record.inputs.plain_text or saved):
        if record.inputs.plain_text and config.translate_to is None:
            # The original answer records still identify the displayed pair.
            return {}
        translations, plain = _saved_answers(
            active=False, config=config, document=previous, folder=folder, quiet=True
        )
        held = _held_plain(
            answers=plain,
            base=_held_base(previous),
            document=previous,
            found=_translation_index(translations),
            retained=saved,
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
    plan: TranslationPlan,
    *,
    config: Config,
    folder: OutputFolder,
    model: StepModel | None,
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
    folder
        The output folder.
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
    if plan.asks_model:
        if model is None:
            raise RuntimeError("translation needs a model for the requests it plans")
        await model.model.plan()
        if config.overwrite:
            for name in folder.clear_answers(TRANSLATION_FOLDER_NAME):
                logger.debug("Removed {path}, for overwrite", path=folder.folder / name)
    translated = plan
    if model is not None and plan.translation_batches:
        translated = await _translate(plan, config=config, model=model)
    batches = translated.plain_batches
    finished = translated
    if model is not None and batches:
        _log_requests(batches, missing="with no plain version", noun="translation")
        finished = dataclasses.replace(
            translated,
            plain_answers=translated.plain_answers
            | await _answered(batches, config=config, model=model),
        )
    document, retained = _build(finished, config=config, folder=folder)
    finished.show_answers(document, folder=folder)
    folder.save(
        DOCUMENT_FILE_NAME,
        document_basis(document, folder=folder, retained=retained),
        data=document,
    )
    logger.info("Translation: wrote {name}", name=DOCUMENT_FILE_NAME)
    translate_to = plan.inputs.translate_to
    return TranslationResult(
        copied=sum(
            _in_language(text, translate_to=translate_to)
            for text in _texts(plan.document)
        ),
        document=document,
        plain_asked=sum(
            len(planned.batch.texts) for planned in batches if planned.saved is None
        ),
        reviewed=0 if model is None else model.model.reviews(),
        translations_asked=sum(
            len(planned.batch.texts)
            for planned in plan.translation_batches
            if planned.saved is None
        ),
    )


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
