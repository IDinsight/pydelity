"""Validate each wording request in its original context before sharing texts."""

# Standard Library
import textwrap

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import cast

# Third Party Library
from pydantic import BaseModel
from pydantic_ai.messages import CachePoint, UserContent

# Package Library
from pydelity.assembling.prompts import (
    PROMPT_VERSION as PLAIN_PROMPT_VERSION,
)
from pydelity.assembling.prompts import (
    PlainBatch,
    plain_batches,
    plain_request,
    review_text,
    verifier_instructions,
)
from pydelity.assembling.schemas import (
    AnswerRecord,
    AssemblyCheckResult,
    PlainAnswer,
    PlainAnswerFile,
    PlainSent,
    PlainVerifierVerdict,
    Text,
    TextOnlyPlainAnswer,
    TextOnlyPlainVerifierVerdict,
    TranslationCheckResult,
    Unit,
)
from pydelity.assembling.validators import _blank_replacement, run_plain_checks
from pydelity.assembling.validators import check_results as plain_results
from pydelity.pipeline import current as publication
from pydelity.providers.ledger_model import _plan_request
from pydelity.providers.profiles import _AnswerFormat, parse_model
from pydelity.review import CheckFailure, IssueName, ReviewIssue, StepName
from pydelity.styles import StyledText, StylePiece, StyleRun, runs_from_pieces
from pydelity.translating.prompts import PROMPT_VERSION, translation_request
from pydelity.translating.schemas import (
    TextOnlyTranslationAnswer,
    TextOnlyTranslationVerifierVerdict,
    TranslationAnswer,
    TranslationAnswerFile,
    TranslationVerifierVerdict,
)
from pydelity.translating.validators import check_results, run_checks
from pydelity.utils.answers import (
    _matching_review,
    _select_answer,
    answer_file_name,
    save_answer,
)
from pydelity.utils.check_retries import _covered
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, remove_stale_temp_files
from pydelity.utils.fingerprints import _Producer, _RequestInputs, _Review, prompt_hash

type _Answer = PlainAnswer | TranslationAnswer
type _Check = AssemblyCheckResult | TranslationCheckResult
type _File = PlainAnswerFile | TranslationAnswerFile
type _Value = tuple[str | None, list[StylePiece] | None]


def _blocked(
    *, checks: Sequence[_Check], exhausted: list[str], file: _File
) -> frozenset[str]:
    """Isolate fresh strict causes only when they identify one submitted text."""

    ids = {sent.id for sent in file.inputs.texts}
    blocked = set()
    for check in checks:
        for key in {str(f.details.get("id")) for f in check.failures if f.strict}:
            failures = [f for f in check.failures if str(f.details.get("id")) == key]
            if not _covered(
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


def _matches(
    *, batch: PlainBatch, file: _File, record: _Review, review: str | None, step: str
) -> bool:
    """Compare the prepared schema, settings and messages of one invocation."""

    inputs = file.inputs
    if (
        record.target.name != batch._target.name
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
        translate_to=file.inputs.translate_to
        if isinstance(file, TranslationAnswerFile)
        else None,
    )
    planned = _plan_request(
        answer=_AnswerFormat(
            check_retries=settings.check_retries,
            instructions=instructions,
            output_type=_schema(file=file, review=review is not None),
            strict=None,
        ),
        choice=choice,
        content=content,
        inputs=_RequestInputs(
            agent=record.agent,
            bounds=None,
            check_retries=settings.check_retries,
            model=inputs.model,
            page_index=None,
            pdf_sha256=inputs.pdf_sha256,
            recover_obscured=publication.authorized(),
            step=step,
            target=batch._target.name,
        ),
        pdf=None,
        settings=choice._settings(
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
        if text.id in sent and not _blank_replacement(
            plain=True, source=sent[text.id], value=text.plain
        ):
            given.setdefault(text.id, (text.plain, text.plain_styles))
    return given


def _read[FileT: (PlainAnswerFile, TranslationAnswerFile)](
    *, model_type: type[FileT], path: Path, schema_version: str
) -> "CheckedBatch[FileT] | None":
    """Check a confined file against its own printed batch and request records."""

    saved = publication._page_result(model_type=model_type, path=path)
    if saved is None:
        return None
    file, records = saved
    producer = records[0]
    version = (
        PLAIN_PROMPT_VERSION if isinstance(file, PlainAnswerFile) else PROMPT_VERSION
    )
    if (
        not isinstance(producer, _Producer)
        or file.inputs.prompt_version != version
        or file.schema_version != schema_version
        or path.name != answer_file_name(fingerprint=file.fingerprint, kind=file.kind)
    ):
        return None
    number, total = producer.evidence.number, producer.evidence.total
    if number is None or total is None:
        return None
    batch = PlainBatch(
        number=number, styles=file.inputs.styles, texts=file.inputs.texts, total=total
    )
    step = path.parent.name
    plans = publication._batch_plans()
    key = prompt_hash(step, file, records)
    if key in plans:
        return cast("CheckedBatch[FileT]", plans[key])
    if not _matches(batch=batch, file=file, record=producer, review=None, step=step):
        return None
    checks = _checks(
        answer=file.answer, attempts=file.attempts, correction=False, file=file
    )
    reviewer = records[1] if len(records) > 1 else None
    checked = _select(
        batch=batch,
        checks=checks,
        exhausted=producer.exhausted_strict,
        file=file,
        reviewer=reviewer,
        step=step,
    )
    plans[key] = cast("CheckedBatch[_File]", checked)
    return checked


def _schema(file: _File, *, review: bool) -> type[BaseModel]:
    """Use the schema shown to the agent, including hidden style fields."""

    if isinstance(file, PlainAnswerFile):
        if review:
            return (
                PlainVerifierVerdict
                if file.inputs.styles
                else TextOnlyPlainVerifierVerdict
            )
        return PlainAnswer if file.inputs.styles else TextOnlyPlainAnswer
    if review:
        return (
            TranslationVerifierVerdict
            if file.inputs.styles
            else TextOnlyTranslationVerifierVerdict
        )
    return TranslationAnswer if file.inputs.styles else TextOnlyTranslationAnswer


def _select[FileT: (PlainAnswerFile, TranslationAnswerFile)](  # noqa: PLR0913 - original request and both proofs
    *,
    batch: PlainBatch,
    checks: Sequence[_Check],
    exhausted: list[str],
    file: FileT,
    reviewer: _Review | None,
    step: str,
) -> "CheckedBatch[FileT]":
    """Check a whole correction before excluding any original members."""

    blocked = _blocked(checks=checks, exhausted=exhausted, file=file)
    shown = shown_answer(checks=checks, file=file)
    matched = _matching_review(
        answer=file.answer,
        check_retries=file.inputs.settings.check_retries,
        matches=lambda record, _review: _matches(
            batch=batch, file=file, record=record, review=shown, step=step
        ),
        sources=[(file, reviewer, file.verification)],
    )

    def check(*, answer: _Answer, attempts: int) -> Sequence[_Check]:
        """Require a complete correction, whatever the original can keep."""

        return _checks(answer=answer, attempts=attempts, correction=True, file=file)

    selected = _select_answer(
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

    def publish(self, folder: Path) -> None:
        """Publish a selected answer only while its original is still intact."""

        file = self.file
        name = answer_file_name(fingerprint=file.fingerprint, kind=file.kind)
        path = folder / name
        if load_model(model_type=type(file), path=path).model != self.original:
            raise ValueError("The saved wording changed before publication.")
        if file != self.original:
            publication._target(key=file.fingerprint, label=self.batch._target.name)
            save_answer(answer_file=file, folder=folder, kind=file.kind)
        publication.select_outputs(
            expected={f"{folder.name}/{name}": file.fingerprint}, folder=folder.parent
        )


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


def batch_messages(
    batch: PlainBatch,
    *,
    instructions: str | None,
    review: str | None,
    step: str,
    translate_to: str | None,
) -> tuple[str, list[UserContent]]:
    """Render the original numbered request and any proposal shown for review."""

    given = instructions if review is None else None
    prompts = (
        plain_request(batch=batch, instructions=given, subject=step)
        if translate_to is None
        else translation_request(
            batch=batch, instructions=given, translate_to=translate_to
        )
    )
    if review is None:
        return prompts.system_message, [prompts.user_message, CachePoint()]
    return verifier_instructions(
        instructions=instructions, rules=prompts.system_message, subject=step
    ), [prompts.user_message, review, CachePoint()]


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
        for name, checked in answers.items()
        if f"{folder}/{answer_file_name(fingerprint=name, kind=checked.file.kind)}"
        in used
    )


def checked_batches[FileT: (PlainAnswerFile, TranslationAnswerFile)](
    folder: Path,
    *,
    files: set[str] | None = None,
    model_type: type[FileT],
    quiet: bool,
    schema_version: str,
) -> dict[str, CheckedBatch[FileT]]:
    """Replay each intact batch before indexing any of its members."""

    if not quiet:
        remove_stale_temp_files(folder)
    kind = "plain" if model_type is PlainAnswerFile else "translation"
    checked: dict[str, CheckedBatch[FileT]] = {}
    for path in sorted(folder.glob(f"{kind}-*.json")):
        if files is not None and f"{folder.name}/{path.name}" not in files:
            continue
        current = _read(model_type=model_type, path=path, schema_version=schema_version)
        if current is not None:
            checked[current.file.fingerprint] = current
        elif not quiet:
            warn(
                f"Cannot verify {path.name}. Checking which texts need answers.",
                code="damaged_output",
                details={"file": f"{folder.name}/{path.name}"},
            )
    return checked


def completed_batch[FileT: (PlainAnswerFile, TranslationAnswerFile)](
    *, file: FileT, folder: Path
) -> CheckedBatch[FileT]:
    """Use the same member selection after a producer or a review finishes."""

    name = answer_file_name(fingerprint=file.fingerprint, kind=file.kind)
    checked = _read(
        model_type=type(file), path=folder / name, schema_version=file.schema_version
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


def plan_batches[FileT: _File](
    *,
    answers: Mapping[str, CheckedBatch[FileT]],
    found: Mapping[str, FoundWording],
    styles: bool,
    texts: Iterable[tuple[str, Text]],
    verify: bool,
) -> tuple[list[PlainBatch], dict[str, CheckedBatch[FileT]]]:
    """Group missing texts and select whole saved batches for review.

    Both groups follow first use. A review keeps the original texts, IDs
    and batch numbers even when only one member is used.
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

    return plain_batches(styles=styles, texts=list(missing.items())), reviews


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


def prepare_review[FileT: (PlainAnswerFile, TranslationAnswerFile)](
    *,
    batch: PlainBatch,
    exhausted: list[str],
    file: FileT,
    folder: Path,
    required: bool,
) -> FileT:
    """Rematch an earlier review against a fresh answer before requesting one."""

    name = answer_file_name(fingerprint=file.fingerprint, kind=file.kind)
    path = folder / name
    source = publication._page_result(model_type=type(file), path=path)
    if (
        source is not None
        and len(source[1]) > 1
        and source[0].inputs.model_dump() == file.inputs.model_dump()
    ):
        proposed = file.model_copy(update={"verification": source[0].verification})
        file = _select(
            batch=batch,
            checks=file.checks,
            exhausted=exhausted,
            file=proposed,
            reviewer=source[1][1],
            step=folder.name,
        ).file
    if required and file.verification is None:
        publication._hold_judgment(path=path, result=file)
    else:
        save_answer(answer_file=file, folder=folder, kind=file.kind)
    return file


def publish_batches(
    *,
    answers: Mapping[
        str, CheckedBatch[PlainAnswerFile] | CheckedBatch[TranslationAnswerFile]
    ],
    folder: Path,
    records: Sequence[AnswerRecord],
) -> None:
    """Restore or update just the files used by this document."""

    used = {record.file for record in records}
    for name, checked in answers.items():
        file = answer_file_name(fingerprint=name, kind=checked.file.kind)
        if f"{folder.name}/{file}" in used:
            checked.publish(folder)


def shown_answer(*, checks: Sequence[_Check], file: _File) -> str:
    """Render the submitted answer in the same form as the requested schema."""

    shown = _schema(file=file, review=False).model_validate(file.answer.model_dump())
    return review_text(
        answer=shown, failures={check.name: check.failures for check in checks}
    )
