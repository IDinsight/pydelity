"""Plan, ask for and check the batches of plain versions and translations.

Assembly and translation group the texts with no usable answer into batches in the
order of first use. Each batch's answer is checked and reviewed the same way, and is
validated against its own request before its texts are shared. The two kinds of batch
keep their own instructions, answer formats and checks.
"""

# Standard Library
import json
import textwrap

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, cast

# Third Party Library
from loguru import logger
from pydantic import BaseModel

# Package Library
from pydelity.assembling.llm import (
    SIMPLIFIER,
    StepModel,
    answer_basis,
    answer_name,
    ask_simplifier,
    batch_messages,
    save_answer,
    save_reviewed,
    verify_plain,
)
from pydelity.assembling.prompts import (
    PROMPT_VERSION as PLAIN_PROMPT_VERSION,
)
from pydelity.assembling.prompts import (
    PlainBatch,
    plain_batches,
    review_text,
    simplifier_instructions,
)
from pydelity.assembling.schemas import (
    AnswerRecord,
    AssemblyCheckResult,
    PlainAnswer,
    PlainAnswerFile,
    PlainInputs,
    PlainSent,
    PlainVerifierVerdict,
    Text,
    TextOnlyPlainAnswer,
    TextOnlyPlainVerifierVerdict,
    TranslationCheckResult,
    Unit,
    language_key,
)
from pydelity.assembling.validators import blank_replacement, run_plain_checks
from pydelity.assembling.validators import check_results as plain_results
from pydelity.costs.budget import AssemblyRequestSize
from pydelity.costs.schemas import Job
from pydelity.pipeline.current import OutputFolder
from pydelity.providers.ledger_model import plan_request
from pydelity.providers.profiles import AnswerFormat, parse_model
from pydelity.review import CheckFailure, IssueName, ReviewIssue, StepName
from pydelity.schema_versions import (
    ASSEMBLY_ANSWER_SCHEMA_VERSION,
    TRANSLATION_ANSWER_SCHEMA_VERSION,
)
from pydelity.styles import StyledText, StylePiece, StyleRun, runs_from_pieces
from pydelity.translating.llm import (
    TRANSLATOR,
    ask_translator,
    verify_translations,
)
from pydelity.translating.prompts import PROMPT_VERSION, translator_instructions
from pydelity.translating.schemas import (
    TextOnlyTranslationAnswer,
    TextOnlyTranslationVerifierVerdict,
    TranslationAnswer,
    TranslationAnswerFile,
    TranslationBatchInputs,
    TranslationVerifierVerdict,
)
from pydelity.translating.validators import check_results, run_checks
from pydelity.utils.answers import (
    matching_review,
    prove_requests,
    select_answer,
)
from pydelity.utils.check_retries import covers_failures
from pydelity.utils.coroutines import warn
from pydelity.utils.files import answer_file_name
from pydelity.utils.fingerprints import (
    ProducerRecord,
    RequestInputs,
    ReviewRecord,
    fingerprint,
    prompt_hash,
)
from pydelity.utils.pdf import request_fingerprint

type _Answer = PlainAnswer | TranslationAnswer
type _Check = AssemblyCheckResult | TranslationCheckResult
type _File = PlainAnswerFile | TranslationAnswerFile
type _Inputs = PlainInputs | TranslationBatchInputs
type _Step = Literal["assembly", "translation"]
type _Value = tuple[str | None, list[StylePiece] | None]

# The version of each step's answer files, by the name of the step and its folder.
_SCHEMA_VERSIONS = {
    "assembly": ASSEMBLY_ANSWER_SCHEMA_VERSION,
    "translation": TRANSLATION_ANSWER_SCHEMA_VERSION,
}


def _answer_fingerprint(inputs: _Inputs, *, step: _Step) -> str:
    """Identify the answer by its inputs, instructions and answer file version."""

    return request_fingerprint(
        inputs=inputs.model_dump(mode="json")
        | {"schema_version": _SCHEMA_VERSIONS[step]},
        prompt=prompt_hash(_batch_rules(inputs, step=step), inputs.texts),
    )


def _batch_rules(inputs: _Inputs, *, step: _Step) -> str:
    """Identify the instructions for a batch of plain versions or translations."""

    if isinstance(inputs, PlainInputs):
        return simplifier_instructions(
            inputs.instructions, styles=inputs.styles, subject=step
        )
    return translator_instructions(
        inputs.instructions, styles=inputs.styles, translate_to=inputs.translate_to
    )


def _blocked(
    *, checks: Sequence[_Check], exhausted: list[str], file: _File
) -> frozenset[str]:
    """Isolate fresh strict causes only when they identify one submitted text."""

    ids = {sent.id for sent in file.inputs.texts}
    blocked = set()
    for check in checks:
        for key in {str(f.details.get("id")) for f in check.failures if f.strict}:
            failures = [f for f in check.failures if str(f.details.get("id")) == key]
            if not covers_failures(
                exhausted_strict=exhausted, failures={check.name: failures}
            ):
                if key not in ids:
                    return frozenset(ids)
                blocked.add(key)
    return frozenset(blocked)


def _checks(
    *, answer: _Answer, attempts: int, correction: bool, file: _File
) -> Sequence[_Check]:
    """Use the live checks with all submitted lines and the original proposal."""

    if isinstance(answer, PlainAnswer) and isinstance(file, PlainAnswerFile):
        return plain_results(
            attempts=attempts,
            failures=run_plain_checks(
                answer=answer,
                original=file.answer if correction else None,
                texts=file.inputs.texts,
            ),
        )
    if isinstance(answer, TranslationAnswer) and isinstance(
        file, TranslationAnswerFile
    ):
        return check_results(
            attempts=attempts,
            failures=run_checks(
                answer=answer,
                original=file.answer if correction else None,
                texts=file.inputs.texts,
            ),
        )
    raise ValueError("The wording answer belongs to a different request.")


def _matches(  # noqa: PLR0913 - one request and what it was sent with
    *,
    batch: PlainBatch,
    file: _File,
    record: ReviewRecord,
    recover_obscured: bool,
    review: str | None,
    step: str,
) -> bool:
    """Compare the prepared schema, settings and messages of one invocation."""

    inputs = file.inputs
    if (
        record.target.name != batch.target.name
        or record.evidence.number != batch.number
        or record.evidence.total != batch.total
    ):
        return False
    settings = inputs.settings
    choice = parse_model(inputs.model)
    instructions, content = batch_messages(
        batch=batch,
        instructions=inputs.instructions,
        review=review,
        step=step,
        translate_to=_translate_to(inputs),
    )
    planned = plan_request(
        answer=AnswerFormat(
            check_retries=settings.check_retries,
            instructions=instructions,
            output_type=_schema(
                review=review is not None,
                styles=inputs.styles,
                translated=isinstance(file, TranslationAnswerFile),
            ),
            strict=None,
        ),
        choice=choice,
        content=content,
        inputs=RequestInputs(
            agent=record.agent,
            bounds=None,
            check_retries=settings.check_retries,
            model=inputs.model,
            page_index=None,
            pdf_sha256=inputs.pdf_sha256,
            recover_obscured=recover_obscured,
            step=step,
            target=batch.target.name,
        ),
        pdf=None,
        settings=choice.settings(
            effort=settings.effort,
            max_output_tokens=settings.max_output_tokens,
            step=step,
        ),
        streamed=True,
    )
    return (record.fingerprint, record.prompt_sha256) == (
        planned.fingerprint,
        planned.prompt_sha256,
    )


def _plain_values(file: PlainAnswerFile) -> dict[str, _Value]:
    """Keep the first usable plain version of each submitted ID, including null."""

    sent = {text.id: text.text for text in file.inputs.texts}
    given: dict[str, _Value] = {}
    for text in file.kept.texts:
        if text.id in sent and not blank_replacement(
            plain=True, source=sent[text.id], value=text.plain
        ):
            given.setdefault(text.id, (text.plain, text.plain_styles))
    return given


def _read[FileT: (PlainAnswerFile, TranslationAnswerFile)](
    *, folder: OutputFolder, model_type: type[FileT], name: str, step: str
) -> "CheckedBatch[FileT] | None":
    """Check a saved answer against its own printed batch and request records."""

    saved = prove_requests(folder.saved(name, model_type=model_type))
    if saved is None:
        return None
    file, producer = saved.file, saved.producer
    version = (
        PLAIN_PROMPT_VERSION if isinstance(file, PlainAnswerFile) else PROMPT_VERSION
    )
    if (
        not isinstance(producer, ProducerRecord)
        or file.inputs.prompt_version != version
    ):
        return None
    number, total = producer.evidence.number, producer.evidence.total
    if number is None or total is None:
        return None
    batch = PlainBatch(
        number=number, styles=file.inputs.styles, texts=file.inputs.texts, total=total
    )
    if not _matches(
        batch=batch,
        file=file,
        record=producer,
        recover_obscured=folder.recover_obscured,
        review=None,
        step=step,
    ):
        return None
    return _select(
        batch=batch,
        checks=_checks(
            answer=file.answer, attempts=file.attempts, correction=False, file=file
        ),
        exhausted=producer.exhausted_strict,
        file=file,
        recover_obscured=folder.recover_obscured,
        reviewer=saved.reviewer,
        step=step,
    )


def _schema(*, review: bool, styles: bool, translated: bool) -> type[BaseModel]:
    """Use the schema shown to the agent, including hidden style fields."""

    if translated:
        if review:
            return (
                TranslationVerifierVerdict
                if styles
                else TextOnlyTranslationVerifierVerdict
            )
        return TranslationAnswer if styles else TextOnlyTranslationAnswer
    if review:
        return PlainVerifierVerdict if styles else TextOnlyPlainVerifierVerdict
    return PlainAnswer if styles else TextOnlyPlainAnswer


def _select[FileT: (PlainAnswerFile, TranslationAnswerFile)](  # noqa: PLR0913 - original request and both proofs
    *,
    batch: PlainBatch,
    checks: Sequence[_Check],
    exhausted: list[str],
    file: FileT,
    recover_obscured: bool,
    reviewer: ReviewRecord | None,
    step: str,
) -> "CheckedBatch[FileT]":
    """Check a whole correction before excluding any original members."""

    blocked = _blocked(checks=checks, exhausted=exhausted, file=file)
    shown = shown_answer(checks=checks, file=file)
    matched = matching_review(
        answer=file.answer,
        check_retries=file.inputs.settings.check_retries,
        matches=lambda record, _review: _matches(
            batch=batch,
            file=file,
            record=record,
            recover_obscured=recover_obscured,
            review=shown,
            step=step,
        ),
        sources=[(file, reviewer, file.verification)],
    )

    def check(*, answer: _Answer, attempts: int) -> Sequence[_Check]:
        """Require a complete correction, whatever the original can keep."""

        return _checks(answer=answer, attempts=attempts, correction=True, file=file)

    selected = select_answer(
        check=check,
        check_retries=file.inputs.settings.check_retries,
        checks=_unblocked(batch=batch, blocked=blocked, checks=checks),
        exhausted_strict=exhausted,
        original=file,
        review=None if matched is None else matched[1],
    )
    if selected is None:
        raise ValueError("Incomplete proof for the original wording.")
    review = selected.verification
    if review is not None and review.correction_applied:
        blocked = frozenset()
    current = file.model_copy(update={"verification": review})
    return CheckedBatch(
        batch=batch,
        blocked=blocked,
        checks=cast("Sequence[_Check]", selected.checks),
        file=current,
        original=file,
        shown=shown,
    )


def _translate_to(inputs: _Inputs) -> str | None:
    """Return the language of a batch of translations, or ``None`` for plain text."""

    return inputs.translate_to if isinstance(inputs, TranslationBatchInputs) else None


def _unblocked(
    *, batch: PlainBatch, blocked: frozenset[str], checks: Sequence[_Check]
) -> Sequence[_Check]:
    """Leave out the failures of members that wait for a replacement."""

    if not blocked:
        return checks
    retained = []
    for item in checks:
        failures = [
            f
            for f in item.failures
            if f.details.get("id") not in blocked
            # A strict failure that names no sent text blocks the whole batch. Drop it,
            # or the rerun stops with an error instead of asking again.
            and (not f.strict or len(blocked) < len(batch.texts))
        ]
        retained.append(
            item.model_copy(update={"failures": failures, "passed": not failures})
        )
    return retained


@dataclass(frozen=True, kw_only=True)
class CheckedBatch[FileT: _File]:
    """A checked answer and the members still waiting for a replacement."""

    batch: PlainBatch
    blocked: frozenset[str]
    checks: Sequence[_Check]
    file: FileT
    original: FileT
    shown: str

    @property
    def members(self) -> list[PlainSent]:
        """Return only the eligible texts after checking both complete answers."""

        return [sent for sent in self.batch.texts if sent.id not in self.blocked]

    @property
    def name(self) -> str:
        """The name of the answer's file."""

        return answer_file_name(fingerprint=self.file.fingerprint, kind=self.file.kind)


@dataclass(frozen=True, kw_only=True)
class FoundWording:
    """A submitted text and the wording selected from its checked batch.

    Attributes
    ----------
    fingerprint
        The batch used for review and issue reporting.
    given
        Whether the answer gave a usable value. An omitted value still counts
        as a submission while the batch remains eligible.
    runs
        The style runs of the selected value.
    value
        The translation or plain version. A null plain version with
        ``given=True`` copies the input and its styles.
    """

    fingerprint: str
    given: bool
    runs: list[StyleRun]
    value: str | None

    def plain(self, source: StyledText) -> StyledText | None:
        """Use the input itself when the plain answer gives null."""

        if not self.given:
            return None
        if self.value is None:
            return source
        return StyledText(runs=tuple(self.runs), text=self.value)


@dataclass(frozen=True, kw_only=True)
class PlannedBatch[FileT: (PlainAnswerFile, TranslationAnswerFile)]:
    """A batch of texts to send, or one whose saved answer needs a review.

    Attributes
    ----------
    batch
        The texts, with their IDs in the batch.
    fingerprint
        The ``sha256:`` fingerprint of ``inputs`` with the instructions and the answer
        file's version.
    inputs
        What the batch's answer depends on.
    model_type
        The model of the answer's file.
    saved
        The saved answer the verifier is to review, or ``None`` when the model is to
        be asked.
    step
        The step that sends the batch.
    """

    batch: PlainBatch
    fingerprint: str
    inputs: _Inputs
    model_type: type[FileT]
    saved: CheckedBatch[FileT] | None = None
    step: _Step

    async def _ask(self, *, model: StepModel) -> FileT:
        """Ask for the answer, and keep an earlier review that still matches it."""

        inputs = self.inputs
        plain = isinstance(inputs, PlainInputs)
        accepted = (
            await ask_simplifier(self.batch, model=model)
            if plain
            else await ask_translator(
                self.batch, model=model, translate_to=inputs.translate_to
            )
        )
        file = accepted.file(
            self.model_type,
            fingerprint=self.fingerprint,
            inputs=inputs,
            kind="plain" if plain else "translation",
            results=plain_results if plain else check_results,
            schema_version=_SCHEMA_VERSIONS[self.step],
        )
        folder = model.model.folder
        source = prove_requests(
            folder.saved(f"{self.step}/{self.name}", model_type=self.model_type)
        )
        # A file read back holds another settings class. Comparing the models would
        # never match, and the review would be paid for again.
        if (
            source is None
            or source.reviewer is None
            or source.file.inputs.model_dump() != file.inputs.model_dump()
        ):
            return file
        return _select(
            batch=self.batch,
            checks=file.checks,
            exhausted=accepted.exhausted_strict,
            file=file.model_copy(update={"verification": source.file.verification}),
            recover_obscured=folder.recover_obscured,
            reviewer=source.reviewer,
            step=self.step,
        ).file

    async def answer(self, *, model: StepModel, verify: bool) -> CheckedBatch[FileT]:
        """Ask for the batch unless its answer is saved, then save it once reviewed.

        Parameters
        ----------
        model
            The step's model and settings.
        verify
            Whether the step's verifier is on.

        Returns
        -------
        CheckedBatch[FileT]
            The saved answer, checked again with its review.
        """

        target = self.batch.target
        if self.saved is None:
            file = await self._ask(model=model)
            shown = shown_answer(checks=file.checks, file=file)
        else:
            file, shown = self.saved.file, self.saved.shown

        async def review(file: FileT) -> FileT:
            """Ask the verifier about the answer as it was submitted."""

            if isinstance(file, PlainAnswerFile):
                verification = await verify_plain(
                    self.batch, answer=file.answer, model=model, shown=shown
                )
            else:
                verification = await verify_translations(
                    self.batch,
                    answer=file.answer,
                    model=model,
                    shown=shown,
                    translate_to=file.inputs.translate_to,
                )
            return file.model_copy(update={"verification": verification})

        reviewed = await save_reviewed(
            file,
            fresh=self.saved is None,
            label=target.name,
            model=model,
            review=review,
            target=target,
            verify=verify,
        )
        if reviewed is not file:
            # Assembly's agent writes every plain version, a translation's included.
            logger.info(
                "{step}: wrote {folder}/{name}",
                folder=self.step,
                name=self.name,
                step="Assembly" if isinstance(file, PlainAnswerFile) else "Translation",
            )
        return completed_batch(file=reviewed, folder=model.model.folder, step=self.step)

    @property
    def name(self) -> str:
        """The name of the answer's file."""

        kind = "plain" if isinstance(self.inputs, PlainInputs) else "translation"
        return answer_file_name(fingerprint=self.fingerprint, kind=kind)

    @property
    def size(self) -> AssemblyRequestSize:
        """The size of the request, or of the review of a saved answer."""

        translate_to = _translate_to(self.inputs)
        return AssemblyRequestSize(
            answered=self.saved is not None,
            chars=request_chars(
                self.batch,
                instructions=self.inputs.instructions,
                step=self.step,
                translate_to=translate_to,
            ),
            images=0,
            job=Job(
                agent=SIMPLIFIER if translate_to is None else TRANSLATOR,
                step=self.step,
                target=self.batch.target,
            ),
            pdf_pages=0,
            review_chars=None if self.saved is None else len(self.saved.shown),
        )


def batch_issue(
    *, check: IssueName, failure: CheckFailure, file: str, kind: str, step: StepName
) -> ReviewIssue:
    """Report an inseparable failure without assigning it to an unrelated unit."""

    return ReviewIssue(
        check=check,
        details=failure.details | {"file": file, "kind": kind},
        item_id=None,
        left_because=failure.left_because,
        message=failure.message,
        page_index=None,
        step=step,
    )


def batch_issues(
    *,
    answer: _File,
    checks: Sequence[_Check],
    file: str,
    holders: Mapping[str, Unit],
    step: StepName,
) -> list[ReviewIssue]:
    """Report check failures in order for one plain text or translation batch.

    Keep failures with missing or unknown IDs on the batch. Skip submitted
    texts that no unit uses from this batch. Report each remaining failure
    on the first unit that uses the text.
    """

    sent = {text.id: text for text in answer.inputs.texts}
    issues = []
    for check in checks:
        for failure in check.failures:
            text = sent.get(str(failure.details.get("id")))
            if text is None:
                issues.append(
                    batch_issue(
                        check=check.name,
                        failure=failure,
                        file=file,
                        kind=answer.kind,
                        step=step,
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
                    check=check.name,
                    details=failure.details
                    | {
                        "file": file,
                        "kind": answer.kind,
                        "pages": unit.pages,
                        "text": text.text,
                        "unit": unit.id,
                    },
                    item_id=unit.pieces[0].item,
                    left_because=failure.left_because,
                    message=(
                        f"page {page + 1}: {failure.message} "
                        f'(unit {unit.id}, text "{snippet}")'
                    ),
                    page_index=page,
                    step=step,
                )
            )
    return issues


def batches_current(
    *,
    answers: Mapping[
        str, CheckedBatch[PlainAnswerFile] | CheckedBatch[TranslationAnswerFile]
    ],
    folder: str,
    records: Sequence[AnswerRecord],
) -> bool:
    """Require any changed review disposition to be saved with its producer."""

    used = {record.file for record in records}
    return all(
        checked.file == checked.original
        for checked in answers.values()
        if f"{folder}/{checked.name}" in used
    )


def checked_batches[FileT: (PlainAnswerFile, TranslationAnswerFile)](
    folder: OutputFolder,
    *,
    files: set[str] | None = None,
    model_type: type[FileT],
    quiet: bool,
    step: _Step,
) -> dict[str, CheckedBatch[FileT]]:
    """Replay each intact batch before indexing any of its members."""

    kind = "plain" if model_type is PlainAnswerFile else "translation"
    checked: dict[str, CheckedBatch[FileT]] = {}
    # Look at every file there, so one that pydelity cannot verify gives a warning.
    for path in sorted((folder.folder / step).glob(f"{kind}-*.json")):
        name = f"{step}/{path.name}"
        if files is not None and name not in files:
            continue
        current = _read(folder=folder, model_type=model_type, name=name, step=step)
        if current is not None:
            checked[current.file.fingerprint] = current
        elif not quiet:
            warn(
                f"Cannot verify {path.name}. Checking which texts need answers.",
                code="damaged_output",
                details={"file": name},
            )
    return checked


def completed_batch[FileT: (PlainAnswerFile, TranslationAnswerFile)](
    *, file: FileT, folder: OutputFolder, step: _Step
) -> CheckedBatch[FileT]:
    """Use the same member selection after a producer or a review finishes."""

    checked = _read(
        folder=folder,
        model_type=type(file),
        name=answer_name(file, step=step),
        step=step,
    )
    if checked is None:
        raise ValueError("The completed wording request could not be verified.")
    return checked


def index_answers[FileT: _File](
    *,
    answers: Mapping[str, CheckedBatch[FileT]],
    values: Callable[[FileT], Mapping[str, _Value]],
) -> dict[str, FoundWording]:
    """Select a usable answer for each eligible text, keeping its batch identity.

    An unanswered submission can still need review. A member blocked by a new
    strict failure is absent from ``members`` and can be requested again.
    """

    found: dict[str, FoundWording] = {}
    for name, checked in preferred_batches(answers):
        given = values(checked.file)
        for sent in checked.members:
            held = found.get(sent.key)
            if held is None or (not held.given and sent.id in given):
                value, pieces = given.get(sent.id, (None, None))
                found[sent.key] = FoundWording(
                    fingerprint=name,
                    given=sent.id in given,
                    runs=runs_from_pieces(pieces=pieces, text=value),
                    value=value,
                )
    return found


def plain_index(
    answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
) -> dict[str, FoundWording]:
    """Look up plain versions of source texts or translations by their full keys."""

    return index_answers(answers=answers, values=_plain_values)


def plan_batches[FileT: (PlainAnswerFile, TranslationAnswerFile)](  # noqa: PLR0913 - the texts, their request and saved answers
    texts: Iterable[tuple[str, Text]],
    *,
    answers: Mapping[str, CheckedBatch[FileT]],
    base: _Inputs,
    found: Mapping[str, FoundWording],
    model_type: type[FileT],
    step: _Step,
    verify: bool,
) -> list[PlannedBatch[FileT]]:
    """Group the texts with no answer, then add the saved batches to review.

    Both groups follow first use. A review keeps the original texts, IDs
    and batch numbers even when only one member is used.

    Parameters
    ----------
    texts
        Each text in use with its key, in reading order.
    answers
        The checked answers, by fingerprint.
    base
        What every new batch depends on, besides its texts.
    found
        The answer selected for each text, by the text's key.
    model_type
        The model of the answers' files.
    step
        The step that sends the batches.
    verify
        Whether the step's verifier is on.

    Returns
    -------
    list[PlannedBatch[FileT]]
        The new batches, then the saved ones with no review.
    """

    missing: dict[str, Text] = {}
    reviews: dict[str, CheckedBatch[FileT]] = {}
    for key, text in texts:
        held = found.get(key)
        if held is None:
            missing.setdefault(key, text)
        elif verify:
            saved = answers[held.fingerprint]
            if saved.file.verification is None:
                reviews.setdefault(held.fingerprint, saved)

    planned = []
    for batch in plain_batches(list(missing.items()), styles=base.styles):
        inputs = base.model_copy(update={"texts": batch.texts})
        planned.append(
            PlannedBatch(
                batch=batch,
                fingerprint=_answer_fingerprint(inputs, step=step),
                inputs=inputs,
                model_type=model_type,
                step=step,
            )
        )
    for name, saved in reviews.items():
        planned.append(
            PlannedBatch(
                batch=saved.batch,
                fingerprint=name,
                inputs=saved.file.inputs,
                model_type=model_type,
                saved=saved,
                step=step,
            )
        )
    return planned


def preferred_batches[FileT: _File](
    answers: Mapping[str, CheckedBatch[FileT]],
) -> list[tuple[str, CheckedBatch[FileT]]]:
    """Prefer a matching review, then the newest answer among equal choices."""

    return sorted(
        answers.items(),
        key=lambda pair: (
            pair[1].file.verification is not None,
            pair[1].file.answered_at,
            pair[0],
        ),
        reverse=True,
    )


def publish_batches(
    *,
    answers: Mapping[
        str, CheckedBatch[PlainAnswerFile] | CheckedBatch[TranslationAnswerFile]
    ],
    folder: OutputFolder,
    records: Sequence[AnswerRecord],
    step: _Step,
) -> None:
    """Show just the answers that this document uses, saving those that changed."""

    used = {record.file for record in records}
    shown = {}
    for checked in answers.values():
        file, name = checked.file, f"{step}/{checked.name}"
        if name not in used:
            continue
        if file == checked.original:
            shown[name] = answer_basis(file)
        else:
            save_answer(
                file,
                completed={},
                folder=folder,
                label=checked.batch.target.name,
                step=step,
            )
    folder.select(shown)


def request_chars(
    batch: PlainBatch,
    *,
    instructions: str | None,
    step: _Step,
    translate_to: str | None,
) -> int:
    """Count a batch's instructions, texts and answer format, in characters.

    Parameters
    ----------
    batch
        The texts.
    instructions
        The user's instructions for the step, or ``None``.
    step
        The step that sends the batch.
    translate_to
        The language to translate into, or ``None`` for plain versions.

    Returns
    -------
    int
        The characters of the request that asks for the answer.
    """

    system, content = batch_messages(
        batch,
        instructions=instructions,
        review=None,
        step=step,
        translate_to=translate_to,
    )
    answer = _schema(
        review=False, styles=batch.styles, translated=translate_to is not None
    )
    return (
        len(system)
        + sum(len(part) for part in content if isinstance(part, str))
        + len(json.dumps(answer.model_json_schema()))
    )


def shown_answer(*, checks: Sequence[_Check], file: _File) -> str:
    """Render the submitted answer in the same form as the requested schema."""

    schema = _schema(
        review=False,
        styles=file.inputs.styles,
        translated=isinstance(file, TranslationAnswerFile),
    )
    return review_text(
        schema.model_validate(file.answer.model_dump()),
        failures={check.name: check.failures for check in checks},
    )


def text_key(text: Text, *, base: _Inputs, step: _Step) -> str:
    """Return a text's key: what its plain version or translation depends on.

    Parameters
    ----------
    text
        The text.
    base
        What every batch of the kind depends on, besides its texts.
    step
        The step that sends the batch.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the text, its runs, its language evidence,
        ``base``, the instructions and the version of the step's answer files.
    """

    # The inputs record has its own entry, so the text's runs under "styles" cannot
    # replace the record's own ``styles`` setting.
    return fingerprint(
        {
            "inputs": base.model_dump(mode="json", exclude={"texts"}),
            "language": language_key(text),
            "prompt_sha256": _batch_rules(base, step=step),
            "schema_version": _SCHEMA_VERSIONS[step],
            "step": step,
            "styles": [run.model_dump(mode="json") for run in text.styles],
            "text": text.text,
        }
    )
