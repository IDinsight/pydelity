"""Answer files: one model answer per file, in a step's own folder.

A step that saves its model answers one by one, such as assembly in ``assembly/``,
names each file by what the answer is about and the first 16 hex digits of its
fingerprint, such as ``chain-3f2a9c41d07b8e65.json``. A file is written atomically as
soon as its answer is accepted. Reuse requires evidence for the original request
and any review, followed by current checks on the saved answers.

One rule decides what can be reused in every step. A step describes the outcomes in
its own files and tells whether it would still send a recorded request.
"""

# Standard Library
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any, Final, Protocol, Self

# Third Party Library
from loguru import logger
from pydantic import BaseModel

# Package Library
from pydelity.pipeline import current as publication
from pydelity.utils.check_retries import (
    _check_results,
    _covered,
    _RecordedCheck,
    _valid_exhaustion,
    mark_kept,
)
from pydelity.utils.files import remove_stale_temp_files, write_model_atomic
from pydelity.utils.fingerprints import (
    _Completed,
    _Evidence,
    _ImagePart,
    _Outcome,
    _outcome_hash,
    _Producer,
    _RequestInputs,
    _Review,
    _TextPart,
    prompt_hash,
)
from pydelity.utils.pdf import _pdf_evidence, _snapshot_sha256

# How many hex digits of an answer's fingerprint its file name carries.
_NAME_DIGITS = 16

# The fields every answer file has besides its answer, which these helpers read.
_SHARED_FIELDS = {"fingerprint", "schema_version"}


class _Attempted(Protocol):
    """A saved review, whether or not its correction could be read."""

    @property
    def attempts(self) -> int:
        """How many attempts the reviewer used."""


class _Checks[AnswerT](Protocol):
    """Run every live check on a complete correction before normalization."""

    def __call__(self, *, answer: AnswerT, attempts: int) -> Sequence[_RecordedCheck]:
        """Check a correction in its current context."""


class _Original[AnswerT](Protocol):
    """The saved producer fields used to select a single answer."""

    @property
    def answer(self) -> AnswerT:
        """The submission before review."""

    @property
    def attempts(self) -> int:
        """How many attempts the producer used."""

    @property
    def checks(self) -> Sequence[_RecordedCheck]:
        """The producer's own checks and retry decisions."""


class _Reviewable[ReviewT](_Original[BaseModel], Protocol):
    """An answer file with the review of the answer in it."""

    def model_copy(self, *, update: dict[str, object]) -> Self:
        """Keep the submission while updating its checks and review."""

    @property
    def fingerprint(self) -> str:
        """The producer's request in its actual form."""

    @property
    def verification(self) -> ReviewT | None:
        """The review saved with this submission, if present."""


@dataclass(frozen=True, kw_only=True)
class _Selection[AnswerT]:
    """The correction or original to use, with its current checks and review."""

    answer: AnswerT = field(repr=False)
    attempts: int
    checks: Sequence[_RecordedCheck] = field(repr=False)
    verification: "_Verification[AnswerT] | None" = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class _Submission[FileT]:
    """An owned answer file and its proven records, with a gap for each other one."""

    file: Final[FileT]
    records: Sequence[_Review | None]

    @property
    def _producer(self) -> _Review | None:
        """The record of the request that gave the answer."""

        return self.records[0]

    @property
    def _reviewer(self) -> _Review | None:
        """The record of the request that reviewed the answer."""

        return self.records[1] if len(self.records) > 1 else None


class _Verdict[AnswerT](Protocol):
    """A verifier can propose a complete replacement."""

    @property
    def corrected(self) -> AnswerT | None:
        """The proposed answer when present."""


class _Verification[AnswerT](Protocol):
    """The recorded review, including its own retry decisions."""

    @property
    def attempts(self) -> int:
        """How many attempts the reviewer used."""

    @property
    def correction_applied(self) -> bool:
        """Whether the selected result uses the correction."""

    @property
    def correction_failures(self) -> Sequence[_RecordedCheck]:
        """The checks that failed on the correction."""

    @property
    def verdict(self) -> _Verdict[AnswerT]:
        """The verdict that belongs to the reviewed proposal."""

    def model_copy(self, *, update: dict[str, object]) -> Self:
        """Keep the verdict while updating its local disposition."""


def _compatibility(*, outcome: _Outcome, record: _Producer | _Review) -> str:
    """Bind the immutable output independently of later review and publication."""

    inputs = outcome.inputs
    return prompt_hash(
        outcome.name,
        outcome.key,
        inputs,
        outcome.context,
        record.model_dump(exclude={"compatibility"}, mode="json"),
        outcome.answer,
        outcome.attempts,
        outcome.proposal,
        outcome.schema,
        outcome.decoder_sha256,
        _snapshot_sha256(inputs.pdf_sha256),
        _transport(evidence=record.evidence, inputs=inputs),
        publication._visibility(inputs),
    )


def _live_record(*, completed: _Completed, outcome: _Outcome) -> _Review:
    """Require evidence from the completed adapter before issuing a record."""

    inputs = completed.inputs
    evidence = completed.evidence
    observed = (
        completed.attempts,
        completed.outcome,
        completed.decoder_sha256,
        completed.snapshot_sha256,
        completed.transport_sha256,
        completed.visibility_sha256,
    )
    expected = (
        outcome.attempts,
        prompt_hash(outcome.answer),
        outcome.decoder_sha256,
        _snapshot_sha256(inputs.pdf_sha256),
        _transport(evidence=evidence, inputs=inputs),
        publication._visibility(inputs),
    )
    if observed != expected:
        raise ValueError("The completed request and saved outcome differ.")
    details: dict[str, Any] = {
        "agent": inputs.agent,
        "evidence": evidence,
        "fingerprint": completed.fingerprint,
        "prompt_sha256": completed.prompt_sha256,
        "proposal_sha256": completed.proposal_sha256,
        "target": outcome._target,
    }
    # The digest omits itself. Validate the complete record before returning it.
    if completed.exhausted_strict is None:
        draft = _Review.model_construct(**details)
    else:
        draft = _Producer.model_construct(
            **details, exhausted_strict=completed.exhausted_strict
        )
    digest = _compatibility(outcome=outcome, record=draft)
    return type(draft).model_validate(draft.model_dump() | {"compatibility": digest})


def _marked_checks(
    *,
    check_retries: int,
    checks: Sequence[_RecordedCheck],
    original: bool,
    saved: Sequence[_RecordedCheck],
) -> list[_RecordedCheck]:
    """Label only selected work after accounting for every strict occurrence."""

    attempts = checks[0].attempts
    failures = mark_kept(
        failures={check.name: check.failures for check in checks},
        saved=[check for check in saved if check.attempts == attempts],
    )
    results = []
    for check in checks:
        listed = failures[check.name]
        for failure in listed:
            if original and failure.strict:
                # Every strict occurrence on this producer matched its live record.
                failure.left_because = "retries_ran_out"
            elif failure.left_because == "retries_ran_out":
                if attempts <= check_retries:
                    failure.left_because = "rechecked"
            elif failure.left_because == "model_kept" and attempts == 1:
                failure.left_because = "rechecked"
        results.append(check.model_copy(update={"failures": listed}))
    return results


def _matching_document_review[ReviewT: _Attempted](
    *,
    check_retries: int,
    original: _Reviewable[ReviewT],
    prompt: Callable[[bool], str],
    sources: Mapping[str, _Submission[_Reviewable[ReviewT]]],
) -> tuple[str | None, ReviewT | None]:
    """Match a review in the form of the document that the reviewer saw.

    Prefer the review saved with this answer. A producer that falls back to
    text can repeat a submission whose reviewer saw the PDF, or vice versa.
    ``prompt`` hashes today's review request with the PDF or, given ``True``,
    with the document's text.
    """

    prepared = cache(prompt)
    found = _matching_review(
        answer=original.answer,
        check_retries=check_retries,
        matches=lambda record, _review: record._repeats(
            prompt_sha256=prepared(record.evidence.pdf_sha256 is None)
        ),
        sources=(
            (key, sources[key]._reviewer, sources[key].file.verification)
            for key in sorted(sources, key=lambda key: key != original.fingerprint)
        ),
    )
    return (None, None) if found is None else found


def _matching_producer(
    record: _Review | None,
    *,
    parts: Sequence[_ImagePart | _TextPart] = (),
    prompt_sha256: str,
) -> _Producer | None:
    """Return a producer's record if the step would still send the same request."""

    if isinstance(record, _Producer) and record._repeats(
        parts=parts, prompt_sha256=prompt_sha256
    ):
        return record
    return None


def _matching_review[SourceT, ReviewT: _Attempted](
    *,
    answer: BaseModel,
    check_retries: int,
    matches: Callable[[_Review, ReviewT], bool],
    sources: Iterable[tuple[SourceT, _Review | None, ReviewT | None]],
) -> tuple[SourceT, ReviewT] | None:
    """Find a proven review of exactly this answer.

    Parameters
    ----------
    answer
        The answer that the reviewer must have been shown.
    check_retries
        The retry allowance for the review.
    matches
        Whether the step would still send the recorded request. It is called
        only for a review of this answer, since it can prepare a long prompt.
    sources
        Where each saved review comes from, with its record, in order of
        preference.

    Returns
    -------
    tuple[SourceT, ReviewT] | None
        The first match and where it comes from.
    """

    proposal = _outcome_hash(answer)
    for source, record, review in sources:
        if (
            record is not None
            and review is not None
            and record.proposal_sha256 == proposal
            and type(review.attempts) is int
            and 1 <= review.attempts <= check_retries + 1
            and matches(record, review)
        ):
            return source, review
    return None


def _ordered_records(
    *, outcomes: Sequence[_Outcome], previous: Sequence[_Review], writing: bool
) -> Sequence[_Review | None]:
    """Leave a gap for missing proof without shifting another role or range.

    Require the surviving roles and targets in order on read. A rewrite
    may drop a review or split a range after the source was checked.
    """

    if not writing and len(previous) == len(outcomes):
        return previous
    retained = {
        (
            record.agent,
            record.target.first_page_index,
            record.target.last_page_index,
        ): record
        for record in previous
    }
    records = [
        retained.get((part.inputs.agent, part.first, part.last)) for part in outcomes
    ]
    if not writing and [item for item in records if item is not None] != list(previous):
        raise ValueError("Unexpected request order.")
    return records


def _proves(*, outcome: _Outcome, record: _Review) -> bool:
    """Check the role, pages, final attempt, evidence and digest of one record."""

    inputs, evidence = outcome.inputs, record.evidence
    if (
        record.agent != inputs.agent
        or record.target != outcome._target
        or outcome.review != (record.proposal_sha256 is not None)
        or outcome.review == isinstance(record, _Producer)
    ):
        return False
    attempts, limit = outcome.attempts, inputs.check_retries + 1
    if isinstance(record, _Producer):
        valid = _valid_exhaustion(
            attempts=attempts,
            check_retries=inputs.check_retries,
            exhausted_strict=record.exhausted_strict,
        )
    else:
        valid = (
            type(attempts) is int
            and 1 <= attempts <= limit
            and (not outcome.final or attempts == limit)
        )
    return (
        valid
        and record.compatibility == _compatibility(outcome=outcome, record=record)
        and (evidence.transport is None) == (evidence.pdf_sha256 is None)
        and outcome.accepts(evidence, inputs)
    )


def _records(
    *,
    completed: dict[_RequestInputs, _Completed] | None,
    label: str | None,
    outcomes: Sequence[_Outcome],
    previous: Sequence[_Review],
) -> list[_Review | None]:
    """Check each position independently. Only a completed call can supply new proof."""

    aligned = _ordered_records(
        outcomes=outcomes, previous=previous, writing=completed is not None
    )
    saved = []
    for part, prior in zip(outcomes, aligned, strict=True):
        outcome = part._labeled(label=label, record=prior)
        live = completed.get(outcome.inputs) if completed is not None else None
        record = (
            prior if live is None else _live_record(completed=live, outcome=outcome)
        )
        proven = record is not None and _proves(outcome=outcome, record=record)
        saved.append(record if proven else None)
    return saved


def _retained_checks(
    *,
    check_retries: int,
    checks: Sequence[_RecordedCheck],
    exhausted_strict: list[str],
    saved: Sequence[_RecordedCheck],
) -> list[_RecordedCheck] | None:
    """Label a producer's failures if its record covers every strict one."""

    if not _covered(
        exhausted_strict=exhausted_strict,
        failures={check.name: check.failures for check in checks},
    ):
        return None
    return _marked_checks(
        check_retries=check_retries, checks=checks, original=True, saved=saved
    )


def _reviewed_answer[AnswerT](
    *,
    check: _Checks[AnswerT],
    check_retries: int,
    eligible: bool,
    names: tuple[str, ...],
    review: _Verification[AnswerT],
) -> tuple[_Verification[AnswerT], _Selection[AnswerT] | None]:
    """Recheck the complete correction and keep findings only on retained work."""

    correction = review.verdict.corrected
    if correction is None:
        return review, None

    checks = check(answer=correction, attempts=review.attempts)
    _check_results(attempts=review.attempts, checks=checks, names=names)
    failed = [result for result in checks if not result.passed]
    if not failed:
        applied = review.model_copy(
            update={"correction_applied": True, "correction_failures": []}
        )
        return applied, _Selection(
            answer=correction,
            attempts=review.attempts,
            checks=checks,
            verification=applied,
        )
    if not eligible:
        return review, None

    rejected = _marked_checks(
        check_retries=check_retries,
        checks=failed,
        original=False,
        saved=review.correction_failures,
    )
    return review.model_copy(
        update={"correction_applied": False, "correction_failures": rejected}
    ), None


def _select_answer[AnswerT](  # noqa: PLR0913 - one producer and its review
    *,
    check: _Checks[AnswerT],
    check_retries: int,
    checks: Sequence[_RecordedCheck],
    exhausted_strict: list[str],
    original: _Original[AnswerT],
    review: _Verification[AnswerT] | None,
) -> _Selection[AnswerT] | None:
    """Select a checked answer before building any dependent result.

    Parameters
    ----------
    check
        Run the checks on the complete correction.
    check_retries
        The retry allowance for each matching request.
    checks
        The current results of every check on the producer's answer.
    exhausted_strict
        The strict failures that the matching producer had left when its retries
        ran out.
    original
        The producer's unmodified submission, attempts and checks.
    review
        The matching review of that submission, if any.

    Returns
    -------
    _Selection | None
        The checked correction or original with current diagnostics, or ``None``
        when the producer must be asked again. No model requests are made here.
    """

    if not _valid_exhaustion(
        attempts=original.attempts,
        check_retries=check_retries,
        exhausted_strict=exhausted_strict,
    ):
        return None

    names = tuple(dict.fromkeys(result.name for result in checks))
    if not names:
        raise ValueError("A producer needs its complete set of checks.")
    _check_results(attempts=original.attempts, checks=checks, names=names)
    retained = _retained_checks(
        check_retries=check_retries,
        checks=checks,
        exhausted_strict=exhausted_strict,
        saved=original.checks,
    )
    if review is not None:
        review, corrected = _reviewed_answer(
            check=check,
            check_retries=check_retries,
            eligible=retained is not None,
            names=names,
            review=review,
        )
        if corrected is not None:
            return corrected
    if retained is None:
        return None
    return _Selection(
        answer=original.answer,
        attempts=original.attempts,
        checks=retained,
        verification=review,
    )


def _select_file[FileT: _Reviewable](
    *,
    check: _Checks[Any],
    check_retries: int,
    exhausted_strict: list[str],
    original: FileT,
    review: _Verification[Any] | None,
) -> FileT | None:
    """Select a file's answer, keeping the producer's checks beside a correction.

    The parameters are those of `_select_answer`, with the current checks in the
    file. The returned file holds the review as it applies now, or is ``None`` when
    the producer must be asked again.
    """

    selected = _select_answer(
        check=check,
        check_retries=check_retries,
        checks=original.checks,
        exhausted_strict=exhausted_strict,
        original=original,
        review=review,
    )
    if selected is None:
        return None
    kept = selected.verification
    update: dict[str, object] = {"verification": kept}
    if kept is None or not kept.correction_applied:
        update["checks"] = list(selected.checks)
    return original.model_copy(update=update)


def _shared(answer_file: BaseModel) -> tuple[str, str]:
    """Read an answer file's fingerprint and schema version.

    Parameters
    ----------
    answer_file
        The answer file.

    Returns
    -------
    tuple[str, str]
        Its ``fingerprint`` and ``schema_version``.
    """

    fields = answer_file.model_dump(include=_SHARED_FIELDS)
    return fields["fingerprint"], fields["schema_version"]


def _transport(*, evidence: _Evidence, inputs: _RequestInputs) -> str | None:
    """Compare the actual attachment, including its cut boundaries."""

    if evidence.transport is None or evidence.pdf_sha256 is None:
        return None
    return _pdf_evidence(
        bounds=inputs.bounds,
        pdf_sha256=evidence.pdf_sha256,
        source_sha256=inputs.pdf_sha256,
        transport=evidence.transport,
    ).compatibility


def answer_file_name(*, fingerprint: str, kind: str) -> str:
    """Name an answer's file by its kind and fingerprint.

    Parameters
    ----------
    fingerprint
        The answer's ``sha256:`` fingerprint.
    kind
        What the answer is about, such as ``chain``.

    Returns
    -------
    str
        The file name, such as ``chain-3f2a9c41d07b8e65.json``.

    Examples
    --------
    >>> answer_file_name(fingerprint="sha256:3f2a9c41d07b8e65aa", kind="chain")
    'chain-3f2a9c41d07b8e65.json'
    """

    digits = fingerprint.removeprefix("sha256:")[:_NAME_DIGITS]
    return f"{kind}-{digits}.json"


def clear_answers(folder: Path) -> list[Path]:
    """Remove only owned, unchanged answers for ``overwrite``.

    Parameters
    ----------
    folder
        The step's folder. A folder that does not exist has nothing to delete.

    Returns
    -------
    list[Path]
        The files deleted, sorted by path.
    """

    for leftover in remove_stale_temp_files(folder):
        logger.debug("Removed {path}, left by an interrupted write", path=leftover)
    answers = {
        path: entry.sha256
        for path, entry in publication._answers(folder).items()
        if path.name
        == answer_file_name(
            fingerprint=entry.fingerprint, kind=path.name.partition("-")[0]
        )
    }
    publication.invalidate(*(f"{folder.name}/{path.name}" for path in answers))
    removed = []
    for path, digest in sorted(answers.items()):
        publication._check_destination(path)
        if publication._owns_file(digest=digest, path=path):
            publication._unlink(path)
            removed.append(path)
    return removed


def save_answer(answer_file: BaseModel, *, folder: Path, kind: str) -> str:
    """Write an answer file atomically, creating the step's folder if needed.

    Parameters
    ----------
    answer_file
        The answer file, which has a ``fingerprint`` field.
    folder
        The step's folder, such as ``<output folder>/assembly``.
    kind
        What the answer is about, such as ``chain``.

    Returns
    -------
    str
        The file's path relative to the output folder, such as
        ``assembly/chain-3f2a9c41d07b8e65.json``.
    """

    name = answer_file_name(fingerprint=_shared(answer_file)[0], kind=kind)
    publication._make_folder(folder)
    write_model_atomic(model=answer_file, path=folder / name)
    return f"{folder.name}/{name}"
