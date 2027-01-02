"""Choose which saved model answers can be used again.

One rule decides this in every step. A step describes the outcomes in its own files and
tells whether it would still send a recorded request. Reuse requires evidence for the
original request and any review, followed by current checks on the saved answers.
Nothing here reads or writes a file.
"""

# Standard Library
from collections.abc import Callable, Iterable, Mapping, MutableMapping, Sequence
from dataclasses import dataclass, field
from functools import cache
from typing import Any, Final, Protocol, Self

# Third Party Library
from pydantic import BaseModel

# Package Library
from pydelity.errors import OutputError
from pydelity.utils.check_retries import (
    _check_results,
    _covered,
    _RecordedCheck,
    _valid_exhaustion,
    mark_kept,
)
from pydelity.utils.files import answer_file_name
from pydelity.utils.fingerprints import (
    _Completed,
    _Evidence,
    _ImagePart,
    _Origin,
    _Outcome,
    _outcome_hash,
    _Producer,
    _RequestInputs,
    _Review,
    _TextPart,
    prompt_hash,
)
from pydelity.utils.pdf import _pdf_evidence, _snapshot_sha256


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


class _Recorded(Protocol):
    """A saved file that can list the requests behind its answers."""

    def _outcomes(self, origin: _Origin) -> list[_Outcome]:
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
    def origin(self) -> _Origin:
        """The PDF, recovery setting, name and fingerprint of the file."""

    @property
    def requests(self) -> Sequence[_Review]:
        """The requests recorded with the file."""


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


def _compatibility(
    *, outcome: _Outcome, record: _Producer | _Review, visibility_sha256: str | None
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
        _snapshot_sha256(inputs.pdf_sha256),
        _transport(evidence=record.evidence, inputs=inputs),
        visibility_sha256,
    )


def _live_record(
    *, completed: _Completed, outcome: _Outcome, visibility_sha256: str | None
) -> _Review:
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
        _snapshot_sha256(inputs.pdf_sha256),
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
        "target": outcome._target,
    }
    # The digest omits itself. Validate the complete record before returning it.
    if completed.exhausted_strict is None:
        draft = _Review.model_construct(**details)
    else:
        draft = _Producer.model_construct(
            **details, exhausted_strict=completed.exhausted_strict
        )
    digest = _compatibility(
        outcome=outcome, record=draft, visibility_sha256=visibility_sha256
    )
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


def _planned_outcomes(file: _Recorded, *, origin: _Origin) -> list[_Outcome]:
    """List a file's requests, if an answer has the name that its key gives."""

    kind = getattr(file, "kind", None)
    if kind is not None and not origin.name.endswith(
        "/" + answer_file_name(fingerprint=origin.fingerprint, kind=kind)
    ):
        raise ValueError("Unexpected answer key.")
    return file._outcomes(origin)


def _proves(
    *, outcome: _Outcome, record: _Review, visibility_sha256: str | None
) -> bool:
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
        and record.compatibility
        == _compatibility(
            outcome=outcome, record=record, visibility_sha256=visibility_sha256
        )
        and (evidence.transport is None) == (evidence.pdf_sha256 is None)
        and outcome.accepts(evidence, inputs)
    )


def _records(
    *,
    completed: Mapping[_RequestInputs, _Completed] | None,
    label: str | None,
    outcomes: Sequence[_Outcome],
    previous: Sequence[_Review],
    visibility_sha256: str | None,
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


def issue_requests(  # noqa: PLR0913 - a file's answers and what proves them
    file: _Recorded,
    *,
    completed: MutableMapping[_RequestInputs, _Completed],
    label: str | None = None,
    origin: _Origin,
    previous: Sequence[_Review] = (),
    visibility_sha256: str | None = None,
) -> list[_Producer | _Review]:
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
    list[_Producer | _Review]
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


def prove_requests[FileT: _Recorded](
    saved: _RecordedFile[FileT] | None,
    *,
    label: str | None = None,
    visibility_sha256: str | None = None,
) -> _Submission[FileT] | None:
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
    _Submission[FileT] | None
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
    return _Submission(file=saved.model, records=records)
