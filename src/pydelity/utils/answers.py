"""Choose which saved model answers can be used again.

One rule decides this in every step. A step describes the outcomes in its own files and
tells whether it would still send a recorded request. Reuse requires evidence for the
original request and any review, followed by current checks on the saved answers.
Nothing here reads or writes a file.
"""

# Standard Library
import re

from collections.abc import Callable, Iterable, Mapping, MutableMapping, Sequence
from dataclasses import dataclass, field
from functools import cache
from typing import Any, Final, Protocol, Self

# Third Party Library
from pydantic import BaseModel

# Package Library
from pydelity.errors import OutputError
from pydelity.utils.check_retries import (
    RecordedCheck,
    RecordedReview,
    covers_failures,
    mark_kept,
    require_complete_checks,
)
from pydelity.utils.files import answer_file_name
from pydelity.utils.fingerprints import (
    CompletedRequest,
    FileOrigin,
    ProducerRecord,
    PromptImage,
    PromptText,
    RecordedOutcome,
    RequestEvidence,
    RequestInputs,
    ReviewRecord,
    outcome_hash,
    prompt_hash,
)
from pydelity.utils.pdf import pdf_evidence, snapshot_digest


class _Attempted(Protocol):
    """A saved review, whether or not its correction could be read."""

    @property
    def attempts(self) -> int:
        """How many attempts the reviewer used."""


class _Original[AnswerT](Protocol):
    """The saved producer fields used to select a single answer."""

    @property
    def answer(self) -> AnswerT:
        """The submission before review."""

    @property
    def attempts(self) -> int:
        """How many attempts the producer used."""

    @property
    def checks(self) -> Sequence[RecordedCheck]:
        """The producer's own checks and retry decisions."""


class _Recorded(Protocol):
    """A saved file that can list the requests behind its answers."""

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List each answer and review in the order they were requested."""

    def model_dump_json(self) -> str:
        """Write the file's JSON text."""

    @classmethod
    def model_validate_json(cls, json_data: str) -> Self:
        """Read the file from its JSON text."""


class _RecordedFile[FileT: _Recorded](Protocol):
    """An intact file with its recorded requests and where it was saved."""

    @property
    def model(self) -> FileT:
        """The file's contents."""

    @property
    def origin(self) -> FileOrigin:
        """The PDF, recovery setting, name and fingerprint of the file."""

    @property
    def requests(self) -> Sequence[ReviewRecord]:
        """The requests recorded with the file."""


class _Reviewable[ReviewT](_Original[BaseModel], Protocol):
    """An answer file with the review of the answer in it."""

    @property
    def fingerprint(self) -> str:
        """The producer's request in its actual form."""

    def model_copy(self, *, update: dict[str, object]) -> Self:
        """Keep the submission while updating its checks and review."""

    @property
    def verification(self) -> ReviewT | None:
        """The review saved with this submission, if present."""


@dataclass(frozen=True, kw_only=True)
class _Selection[AnswerT]:
    """The correction or original to use, with its current checks and review."""

    answer: AnswerT = field(repr=False)
    attempts: int
    checks: Sequence[RecordedCheck] = field(repr=False)
    verification: "RecordedReview[AnswerT] | None" = field(repr=False)


def _compatibility(
    *,
    outcome: RecordedOutcome,
    record: ProducerRecord | ReviewRecord,
    visibility_sha256: str | None,
) -> str:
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
        snapshot_digest(inputs.pdf_sha256),
        _transport(evidence=record.evidence, inputs=inputs),
        visibility_sha256,
    )


def _live_record(
    *,
    completed: CompletedRequest,
    outcome: RecordedOutcome,
    visibility_sha256: str | None,
) -> ReviewRecord:
    """Require evidence from the completed adapter before issuing a record."""

    inputs = completed.inputs
    evidence = completed.evidence
    observed = (
        completed.attempts,
        completed.outcome,
        completed.decoder_sha256,
        completed.snapshot_sha256,
        completed.transport_sha256,
    )
    expected = (
        outcome.attempts,
        prompt_hash(outcome.answer),
        outcome.decoder_sha256,
        snapshot_digest(inputs.pdf_sha256),
        _transport(evidence=evidence, inputs=inputs),
    )
    if observed != expected:
        raise ValueError("The completed request and saved outcome differ.")
    details: dict[str, Any] = {
        "agent": inputs.agent,
        "evidence": evidence,
        "fingerprint": completed.fingerprint,
        "prompt_sha256": completed.prompt_sha256,
        "proposal_sha256": completed.proposal_sha256,
        "target": outcome.target,
    }
    # The digest omits itself. Validate the complete record before returning it.
    if completed.exhausted_strict is None:
        draft = ReviewRecord.model_construct(**details)
    else:
        draft = ProducerRecord.model_construct(
            **details, exhausted_strict=completed.exhausted_strict
        )
    digest = _compatibility(
        outcome=outcome, record=draft, visibility_sha256=visibility_sha256
    )
    return type(draft).model_validate(draft.model_dump() | {"compatibility": digest})


def _marked_checks(
    *,
    check_retries: int,
    checks: Sequence[RecordedCheck],
    original: bool,
    saved: Sequence[RecordedCheck],
) -> list[RecordedCheck]:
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
                # Drop a reason that the number of attempts rules out, or the review
                # list would give a wrong one.
                if attempts <= check_retries:
                    failure.left_because = "rechecked"
            elif failure.left_because == "model_kept" and attempts == 1:
                failure.left_because = "rechecked"
        results.append(check.model_copy(update={"failures": listed}))
    return results


def _ordered_records(
    *,
    outcomes: Sequence[RecordedOutcome],
    previous: Sequence[ReviewRecord],
    writing: bool,
) -> Sequence[ReviewRecord | None]:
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


def _planned_outcomes(file: _Recorded, *, origin: FileOrigin) -> list[RecordedOutcome]:
    """List a file's requests, if an answer has the name that its key gives."""

    kind = getattr(file, "kind", None)
    if kind is not None and not origin.name.endswith(
        "/" + answer_file_name(fingerprint=origin.fingerprint, kind=kind)
    ):
        raise ValueError("Unexpected answer key.")
    return file._outcomes(origin)


def _proves(
    *, outcome: RecordedOutcome, record: ReviewRecord, visibility_sha256: str | None
) -> bool:
    """Check the role, pages, final attempt, evidence and digest of one record."""

    inputs, evidence = outcome.inputs, record.evidence
    if (
        record.agent != inputs.agent
        or record.target != outcome.target
        or outcome.review != (record.proposal_sha256 is not None)
        or outcome.review == isinstance(record, ProducerRecord)
    ):
        return False
    attempts, limit = outcome.attempts, inputs.check_retries + 1
    if isinstance(record, ProducerRecord):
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
        and record.compatibility
        == _compatibility(
            outcome=outcome, record=record, visibility_sha256=visibility_sha256
        )
        and (evidence.transport is None) == (evidence.pdf_sha256 is None)
        and outcome.accepts(evidence, inputs)
    )


def _records(
    *,
    completed: Mapping[RequestInputs, CompletedRequest] | None,
    label: str | None,
    outcomes: Sequence[RecordedOutcome],
    previous: Sequence[ReviewRecord],
    visibility_sha256: str | None,
) -> list[ReviewRecord | None]:
    """Check each position independently. Only a completed call can supply new proof."""

    aligned = _ordered_records(
        outcomes=outcomes, previous=previous, writing=completed is not None
    )
    saved = []
    for part, prior in zip(outcomes, aligned, strict=True):
        outcome = part.labeled(label=label, record=prior)
        live = completed.get(outcome.inputs) if completed is not None else None
        record = (
            prior
            if live is None
            else _live_record(
                completed=live, outcome=outcome, visibility_sha256=visibility_sha256
            )
        )
        proven = record is not None and _proves(
            outcome=outcome, record=record, visibility_sha256=visibility_sha256
        )
        saved.append(record if proven else None)
    return saved


def _transport(*, evidence: RequestEvidence, inputs: RequestInputs) -> str | None:
    """Compare the actual attachment, including its cut boundaries."""

    if evidence.transport is None or evidence.pdf_sha256 is None:
        return None
    return pdf_evidence(
        bounds=inputs.bounds,
        pdf_sha256=evidence.pdf_sha256,
        source_sha256=inputs.pdf_sha256,
        transport=evidence.transport,
    ).compatibility


def _valid_exhaustion(
    *, attempts: int, check_retries: int, exhausted_strict: list[str]
) -> bool:
    """Check a matched producer's terminal record before considering its review.

    An explicit empty list records that the producer exhausted no strict failures.
    """

    if type(attempts) is not int or type(check_retries) is not int:
        return False
    limit = check_retries + 1
    if not 1 <= attempts <= limit or not isinstance(exhausted_strict, list):
        return False
    if not exhausted_strict:
        return True
    return attempts == limit and all(
        isinstance(digest, str) and re.fullmatch("sha256:[0-9a-f]{64}", digest)
        for digest in exhausted_strict
    )


class CorrectionChecks[AnswerT](Protocol):
    """Run every live check on a complete correction before normalization."""

    def __call__(self, *, answer: AnswerT, attempts: int) -> Sequence[RecordedCheck]:
        """Check a correction in its current context."""


@dataclass(frozen=True, kw_only=True)
class Submission[FileT]:
    """An owned answer file and its proven records, with a gap for each other one."""

    file: Final[FileT]
    records: Sequence[ReviewRecord | None]

    @property
    def producer(self) -> ReviewRecord | None:
        """The record of the request that gave the answer."""

        return self.records[0]

    @property
    def reviewer(self) -> ReviewRecord | None:
        """The record of the request that reviewed the answer."""

        return self.records[1] if len(self.records) > 1 else None


def issue_requests(  # noqa: PLR0913 - a file's answers and what proves them
    file: _Recorded,
    *,
    completed: MutableMapping[RequestInputs, CompletedRequest],
    label: str | None = None,
    origin: FileOrigin,
    previous: Sequence[ReviewRecord] = (),
    visibility_sha256: str | None = None,
) -> list[ProducerRecord | ReviewRecord]:
    """Record the requests behind every answer in a file that is about to be saved.

    Parameters
    ----------
    file
        The file's new contents.
    completed
        The answers that the step received and has not saved yet. Those that this
        file holds are taken out.
    label
        What the step calls the unit that it asked about.
    origin
        Where the file is saved.
    previous
        The recorded requests of the answers that the file keeps.
    visibility_sha256
        The rules that decided what the model could see, for a survey or a page.

    Returns
    -------
    list[ProducerRecord | ReviewRecord]
        The records, in the order of the file's answers.

    Raises
    ------
    OutputError
        If an answer has no request to prove it.
    """

    try:
        # An answer without styles comes in a class of its own. Its file writes them
        # as null, and the records cover the answer as a later run reads it.
        written = type(file).model_validate_json(file.model_dump_json())
        records = _records(
            completed=completed,
            label=label,
            outcomes=_planned_outcomes(written, origin=origin),
            previous=previous,
            visibility_sha256=visibility_sha256,
        )
        proven = [record for record in records if record is not None]
        if len(proven) != len(records):
            raise ValueError("Unproven request.")
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        raise OutputError(
            f"Cannot verify the requests for {origin.name}."
        )._for_display() from None
    saved = {record.fingerprint for record in proven}
    for inputs in [
        inputs for inputs, item in completed.items() if item.fingerprint in saved
    ]:
        del completed[inputs]
    return proven


def matching_document_review[ReviewT: _Attempted](
    *,
    check_retries: int,
    original: _Reviewable[ReviewT],
    prompt: Callable[[bool], str],
    sources: Mapping[str, Submission[_Reviewable[ReviewT]]],
) -> tuple[str | None, ReviewT | None]:
    """Match a review in the form of the document that the reviewer saw.

    Prefer the review saved with this answer. A producer that falls back to
    text can repeat a submission whose reviewer saw the PDF, or vice versa.
    ``prompt`` hashes today's review request with the PDF or, given ``True``,
    with the document's text.

    Parameters
    ----------
    check_retries
        How many times the reviewer could answer again.
    original
        The answer file in use.
    prompt
        Hashes today's review request.
    sources
        The saved answer files by fingerprint.

    Returns
    -------
    tuple[str | None, ReviewT | None]
        The fingerprint of the file that holds the review, and the review. Both are
        ``None`` when no review matches.
    """

    prepared = cache(prompt)
    found = matching_review(
        answer=original.answer,
        check_retries=check_retries,
        matches=lambda record, _review: record.repeats(
            prompt_sha256=prepared(record.evidence.pdf_sha256 is None)
        ),
        sources=(
            (key, sources[key].reviewer, sources[key].file.verification)
            for key in sorted(sources, key=lambda key: key != original.fingerprint)
        ),
    )
    return (None, None) if found is None else found


def matching_producer(
    record: ReviewRecord | None,
    *,
    parts: Sequence[PromptImage | PromptText] = (),
    prompt_sha256: str,
) -> ProducerRecord | None:
    """Return a producer's record if the step would still send the same request.

    Parameters
    ----------
    record
        The saved record, if there is one.
    parts
        The page images and texts that the request would carry.
    prompt_sha256
        The hash of today's request.

    Returns
    -------
    ProducerRecord | None
        The record, or ``None`` when the request must be sent again.
    """

    if isinstance(record, ProducerRecord) and record.repeats(
        parts=parts, prompt_sha256=prompt_sha256
    ):
        return record
    return None


def matching_review[SourceT, ReviewT: _Attempted](
    *,
    answer: BaseModel,
    check_retries: int,
    matches: Callable[[ReviewRecord, ReviewT], bool],
    sources: Iterable[tuple[SourceT, ReviewRecord | None, ReviewT | None]],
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

    proposal = outcome_hash(answer)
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


def prove_requests[FileT: _Recorded](
    saved: _RecordedFile[FileT] | None,
    *,
    label: str | None = None,
    visibility_sha256: str | None = None,
) -> Submission[FileT] | None:
    """Check the recorded request behind every answer in a saved file.

    Parameters
    ----------
    saved
        The file, or None when there is none.
    label
        What the step would call the unit that it asked about.
    visibility_sha256
        The rules that decide what the model can see, for a survey or a page.

    Returns
    -------
    Submission[FileT] | None
        The file with its proven records, or None when nothing about it can be used.
    """

    if saved is None:
        return None
    try:
        records = _records(
            completed=None,
            label=label,
            outcomes=_planned_outcomes(saved.model, origin=saved.origin),
            previous=saved.requests,
            visibility_sha256=visibility_sha256,
        )
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return None
    return Submission(file=saved.model, records=records)


def retained_checks(
    *,
    check_retries: int,
    checks: Sequence[RecordedCheck],
    exhausted_strict: list[str],
    saved: Sequence[RecordedCheck],
) -> list[RecordedCheck] | None:
    """Label a producer's failures if its record covers every strict one.

    Parameters
    ----------
    check_retries
        How many times the producer could answer again.
    checks
        The current checks of the producer's answer.
    exhausted_strict
        The digests of the strict failures left when the retries ran out.
    saved
        The checks saved with the answer.

    Returns
    -------
    list[RecordedCheck] | None
        The checks with each failure's reason, or ``None`` when a strict failure is not
        on record.
    """

    if not covers_failures(
        exhausted_strict=exhausted_strict,
        failures={check.name: check.failures for check in checks},
    ):
        return None
    return _marked_checks(
        check_retries=check_retries, checks=checks, original=True, saved=saved
    )


def reviewed_answer[AnswerT](
    *,
    check: CorrectionChecks[AnswerT],
    check_retries: int,
    eligible: bool,
    names: tuple[str, ...],
    review: RecordedReview[AnswerT],
) -> tuple[RecordedReview[AnswerT], _Selection[AnswerT] | None]:
    """Check a reviewer's correction and say whether to use it.

    Parameters
    ----------
    check
        Runs the current checks on a correction.
    check_retries
        How many times the reviewer could answer again.
    eligible
        Whether the original answer can be kept, so the correction's failures are saved.
    names
        The checks that must be present, in order.
    review
        The saved review.

    Returns
    -------
    tuple[RecordedReview[AnswerT], _Selection[AnswerT] | None]
        The review as it applies now, and the correction if it passes every check.
    """

    correction = review.verdict.corrected
    if correction is None:
        return review, None

    checks = check(answer=correction, attempts=review.attempts)
    require_complete_checks(attempts=review.attempts, checks=checks, names=names)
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


def select_answer[AnswerT](  # noqa: PLR0913 - one producer and its review
    *,
    check: CorrectionChecks[AnswerT],
    check_retries: int,
    checks: Sequence[RecordedCheck],
    exhausted_strict: list[str],
    original: _Original[AnswerT],
    review: RecordedReview[AnswerT] | None,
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
    require_complete_checks(attempts=original.attempts, checks=checks, names=names)
    retained = retained_checks(
        check_retries=check_retries,
        checks=checks,
        exhausted_strict=exhausted_strict,
        saved=original.checks,
    )
    if review is not None:
        review, corrected = reviewed_answer(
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


def select_file[FileT: _Reviewable](
    *,
    check: CorrectionChecks[Any],
    check_retries: int,
    exhausted_strict: list[str],
    original: FileT,
    review: RecordedReview[Any] | None,
) -> FileT | None:
    """Select a file's answer, keeping the producer's checks beside a correction.

    The parameters are those of `select_answer`, with the current checks in the
    file. The returned file holds the review as it applies now, or is ``None`` when
    the producer must be asked again.
    """

    selected = select_answer(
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
