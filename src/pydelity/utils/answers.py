"""Answer files: one model answer per file, in a step's own folder.

A step that saves its model answers one by one, such as assembly in ``assembly/``,
names each file by what the answer is about and the first 16 hex digits of its
fingerprint, such as ``chain-3f2a9c41d07b8e65.json``. A file is written atomically as
soon as its answer is accepted. When the step runs again, its folder's files are
loaded and indexed by fingerprint, so an answer whose inputs are unchanged is found
and reused. A damaged file gives a warning and is ignored, so its answer is asked for
again.
"""

# Standard Library
from collections.abc import Sequence
from dataclasses import InitVar, dataclass, field
from pathlib import Path
from typing import Literal, Protocol, Self

# Third Party Library
from loguru import logger
from pydantic import BaseModel

# Package Library
from pydelity.assembling.schemas import RejectedCorrection
from pydelity.extracting.schemas import PageOriginal
from pydelity.pipeline import current as publication
from pydelity.surveying.schemas import SurveyOriginal
from pydelity.utils.check_retries import (
    _check_results,
    _covered,
    _RecordedCheck,
    _valid_exhaustion,
    mark_kept,
)
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, remove_stale_temp_files, write_model_atomic
from pydelity.utils.fingerprints import prompt_hash

# How many hex digits of an answer's fingerprint its file name carries.
_NAME_DIGITS = 16

# The fields every answer file has besides its answer, which these helpers read.
_SHARED_FIELDS = {"fingerprint", "schema_version"}


type _Job = Literal["producer", "reviewer"]


class _Checks[AnswerT](Protocol):
    """Run every live check on one complete answer before normalization."""

    def __call__(
        self, *, answer: AnswerT, attempts: int, correction: bool
    ) -> Sequence[_RecordedCheck]:
        """Check a submission or a correction in its current context."""


@dataclass(frozen=True, kw_only=True)
class _DecoderProof:
    """Keep the checks observed on one accepted answer or review.

    The request fingerprint already includes the source, target, model and
    effective output schema. The outcome excludes the decision to apply a
    correction and any checks that can be run again.
    """

    agent: str
    attempts: int
    compatibility: str = field(init=False)
    decoder_sha256: str
    fingerprint: str
    outcome: InitVar[object]
    rejected: bool
    streamed: bool

    def __post_init__(self, outcome: object) -> None:
        """Keep only the digest once the adapter has checked the typed output."""

        object.__setattr__(self, "compatibility", self._digest(outcome))

    def _digest(self, outcome: object) -> str:
        """Compare the same safe rejection fields before and after publication."""

        if isinstance(outcome, RejectedCorrection):
            outcome = {
                "problem": outcome.rejected_correction,
                "problems": outcome.problems,
            }
        return prompt_hash(
            self.fingerprint,
            self.agent,
            self.attempts,
            self.streamed,
            self.decoder_sha256,
            self.rejected,
            outcome,
        )

    def _matches(self, *, attempts: int, decoder_sha256: str, outcome: object) -> bool:
        """Require the original attempt, decoding rules and immutable output."""

        return (
            type(attempts) is int
            and self.attempts == attempts
            and self.decoder_sha256 == decoder_sha256
            and self.compatibility == self._digest(outcome)
        )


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


@dataclass(frozen=True, kw_only=True)
class _Selection[AnswerT]:
    """The retained answer and review, or the jobs that block their use.

    Jobs are per producer target. Resolve a producer first, then match any
    review again against the actual new submission before requesting it.
    A pending choice carries no diagnostics from the withdrawn answer.
    """

    answer: AnswerT | None = field(default=None, repr=False)
    attempts: int | None = None
    checks: Sequence[_RecordedCheck] = field(default=(), repr=False)
    jobs: tuple[_Job, ...] = ()
    verification: "_Verification[AnswerT] | RejectedCorrection | None" = field(
        default=None, repr=False
    )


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


def _matching_review[AnswerT](
    *,
    check_retries: int,
    review: _Verification[AnswerT] | RejectedCorrection | None,
    review_matches: bool,
) -> _Verification[AnswerT] | RejectedCorrection | None:
    """Require matching evidence and a final attempt for an unsafe correction."""

    if not review_matches or review is None:
        return None
    if (
        type(review.attempts) is not int
        or not 1 <= review.attempts <= check_retries + 1
    ):
        return None
    if isinstance(review, RejectedCorrection) and review.attempts != check_retries + 1:
        return None
    return review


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

    checks = check(answer=correction, attempts=review.attempts, correction=True)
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
    exhausted_strict: list[str] | None,
    original: _Original[AnswerT],
    require_review: bool,
    review: _Verification[AnswerT] | RejectedCorrection | None,
    review_matches: bool,
) -> _Selection[AnswerT]:
    """Select a checked answer before building any dependent result.

    Parameters
    ----------
    check
        Run the producer or correction checks on the complete typed answer.
    check_retries
        The retry allowance for each matching request.
    exhausted_strict
        Strict digests bound to the live producer. Supply ``None`` if the
        producer or its record could not be matched.
    original
        The producer's unmodified submission, attempts and checks.
    require_review
        Whether the selected work must have a current review.
    review
        The recorded review, including a rejected correction, if any.
    review_matches
        Whether the review request, proposal, verdict and proof match.

    Returns
    -------
    _Selection
        The checked correction or original with current diagnostics, or the
        outstanding jobs. No model requests or attempts are made here.
    """

    replace = _Selection[AnswerT](
        jobs=("producer", "reviewer") if require_review else ("producer",)
    )
    if exhausted_strict is None or not _valid_exhaustion(
        attempts=original.attempts,
        check_retries=check_retries,
        exhausted_strict=exhausted_strict,
    ):
        return replace

    checks = check(answer=original.answer, attempts=original.attempts, correction=False)
    names = tuple(dict.fromkeys(result.name for result in checks))
    if not names:
        raise ValueError("A producer needs its complete set of checks.")
    _check_results(attempts=original.attempts, checks=checks, names=names)
    eligible = _covered(
        exhausted_strict=exhausted_strict,
        failures={result.name: result.failures for result in checks},
    )
    current = _matching_review(
        check_retries=check_retries, review=review, review_matches=review_matches
    )
    if current is not None and not isinstance(current, RejectedCorrection):
        current, selected = _reviewed_answer(
            check=check,
            check_retries=check_retries,
            eligible=eligible,
            names=names,
            review=current,
        )
        if selected is not None:
            return selected

    if not eligible:
        return replace
    if require_review and current is None:
        if review is None and isinstance(original, (PageOriginal, SurveyOriginal)):
            return replace
        return _Selection(jobs=("reviewer",))
    return _Selection(
        answer=original.answer,
        attempts=original.attempts,
        checks=_marked_checks(
            check_retries=check_retries,
            checks=checks,
            original=True,
            saved=original.checks,
        ),
        verification=current,
    )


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
            publication._check_destination(path)
            path.unlink(missing_ok=True)
            removed.append(path)
    return removed


def load_answers[FileT: BaseModel](  # noqa: PLR0913 - answer and review options
    folder: Path,
    *,
    check_review: bool = True,
    kind: str,
    model_type: type[FileT],
    quiet: bool = False,
    schema_version: str,
) -> dict[str, FileT]:
    """Load a step's answer files of one kind, indexed by fingerprint.

    Temporary files that an interrupted write left in the folder are removed first.
    A file that is not valid, or whose schema has another major version, gives a
    ``damaged_output`` warning and is left out.

    Parameters
    ----------
    folder
        The step's folder, such as ``<output folder>/assembly``. A folder that does
        not exist holds no answers.
    check_review
        Check the current verifier rules. Disable only to identify a proposal
        by the schema kept when it was written.
    kind
        What the answers are about, the start of their file names, such as
        ``chain``.
    model_type
        The answer file's model, which has ``fingerprint`` and ``schema_version``
        fields.
    quiet
        Whether to remove no file and give no warning, for the cost estimate.
    schema_version
        The schema version this pydelity writes, ``"MAJOR.MINOR"``.

    Returns
    -------
    dict[str, FileT]
        Each valid answer file by its recorded fingerprint.
    """

    if not quiet:
        for leftover in remove_stale_temp_files(folder):
            logger.debug("Removed {path}, left by an interrupted write", path=leftover)
    if not folder.is_dir():
        return {}

    major = schema_version.split(".", maxsplit=1)[0]
    found: dict[str, FileT] = {}
    for path in sorted(folder.glob(f"{kind}-*.json")):
        loaded = load_model(model_type=model_type, path=path)
        damage, model = loaded.damage, loaded.model
        if model is not None:
            answer_fingerprint, version = _shared(model)
            if path.name != answer_file_name(fingerprint=answer_fingerprint, kind=kind):
                damage = f"{path.name} does not match the saved answer's fingerprint"
            elif version.split(".", maxsplit=1)[0] == major:
                found[answer_fingerprint] = (
                    publication.reviewed(model, path=path) if check_review else model
                )
                continue
            else:
                damage = (
                    f"{path.name} has schema version {version}; this pydelity reads "
                    f"version {major}.x"
                )
        if not quiet and damage is not None:
            warn(
                f"{damage}; asking for its answer again",
                code="damaged_output",
                details={"file": f"{folder.name}/{path.name}"},
            )
    return found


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
    publication._check_destination(folder)
    folder.mkdir(exist_ok=True, parents=True)
    write_model_atomic(model=answer_file, path=folder / name)
    return f"{folder.name}/{name}"
