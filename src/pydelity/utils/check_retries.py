"""The retry rule: whether an answer that fails a check goes back to the model.

Each output validator that runs checks asks a `RetryRule` about every answer the
checks run on, and the caller makes one rule for each request. The rule, for one
answer:

1. It fails no check: accepted.
2. It is the last allowed attempt: kept.
3. Each of its failures is the same as a failure on the answer before, and none is
   strict: kept, with no further request.
4. Otherwise it goes back to the model.

Two failures are the same when the same check found them, on the same
``page_index``, with equal ``details``. The answer before is the last answer of the
run that the checks ran on, so a response that fails the answer format, which never
reaches the checks, changes nothing. A non-strict failure is one a document can make
right, so the model may give it again where what it sees shows that its answer is
right. A strict failure goes back while retries remain, however often the model gives
it.

The message that sends an answer back lists its strict failures and its failures
that were not on the answer before. A non-strict failure the model gives again is not
listed again.

The live rule marks a repeated non-strict failure ``model_kept``. Other
failures can remain only at the retry limit and receive ``retries_ran_out``.
A local check on retained work records new findings as ``rechecked``.
"""

# Standard Library
import json
import re

from collections import Counter, deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal, Protocol, Self

# Third Party Library
from loguru import logger
from pydantic import TypeAdapter, ValidationError
from pydantic_ai import AgentRunResult, RunContext

# Package Library
from pydelity.review import CheckFailure, IssueName, LeftBecause, failure_condition
from pydelity.utils.fingerprints import fingerprint

# Only structured evidence identifies a failure. Extra descriptions and
# diagnostic values may change when a check is run again. Add each new key that tells
# failures apart, or a new strict failure can pass as one the model already kept.
_FAILURE_DETAILS = frozenset(
    {
        "artifacts",
        "atoms",
        "before_first_heading",
        "cell",
        "container",
        "earlier",
        "earlier_page_index",
        "entry",
        "field",
        "id",
        "item",
        "item_ref",
        "items",
        "kind",
        "later",
        "later_item",
        "other",
        "page_count",
        "pages",
        "parent",
        "part",
        "path",
        "places",
        "pointer",
        "position",
        "proposed",
        "ref",
        "reference",
        "repeated_line_id",
        "row",
        "section",
        "unit",
        "units",
        "window",
    }
)

# Only the project's check names can appear in diagnostic output.
_ISSUE_NAME = TypeAdapter(IssueName)

# Extract only generated locations. A caller's full label may carry data.
_LOCATION = re.compile(
    r"Projection window (?:section:u-p[0-9]{4,}-[0-9]{3,}|before_first_heading)"
    r"(?:#[0-9]+)?|Projection window [0-9]+ of [0-9]+"
    r"|Page [0-9]+|Break after page [0-9]+"
    r"|Chain (?:u-p[0-9]{4,}-[0-9]{3,} )?across pages [0-9]+ to [0-9]+"
    r"|Plain versions, batch [0-9]+ of [0-9]+"
    r"|Survey|The survey verifier|Domain schema|Outline|Translation"
)

# What makes two failures the same: the check's name, the page index and the
# details as canonical JSON.
type _Key = tuple[str, int | None, str]

# A local check can distinguish causes that share the live retry key.
type _MarkKey = tuple[_Key, bool, str | None]

# What the rule decided about one answer. ``accepted``: it fails no check.
# ``model_kept``: it gives only non-strict failures the model was told about, so it
# is kept. ``retries_ran_out``: it fails a check on the last allowed attempt, so it
# is kept. ``sent_back``: it goes back to the model.
type Outcome = Literal["accepted", "model_kept", "retries_ran_out", "sent_back"]


@dataclass(frozen=True)
class _Attempt:
    """The validator's actual retry position when it kept an answer."""

    last: bool
    number: int
    retries: int


class _Checked(Protocol):
    """A check's result as an answer file saves it."""

    @property
    def failures(self) -> Sequence[CheckFailure]:
        """The check's failures, each with its mark."""

    @property
    def name(self) -> str:
        """The check's name."""


class _Disposition(Protocol):
    """The part of a review that identifies which answer supplied a result."""

    @property
    def correction_applied(self) -> bool:
        """Whether the review replaced the original."""


class _Verdict[AnswerT](Protocol):
    """A verifier can propose a complete replacement."""

    @property
    def corrected(self) -> AnswerT | None:
        """The proposed answer when present."""


def _key(name: str, failure: CheckFailure) -> _Key:
    """Say what makes a failure the same as another.

    Parameters
    ----------
    name
        The check that found the failure.
    failure
        The failure.

    Returns
    -------
    _Key
        The check's name, the failure's page index and its details as canonical
        JSON.
    """

    details = json.dumps(
        failure.details, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    )
    return name, failure.page_index, details


def _log_failures[NameT: str](failures: Mapping[NameT, Sequence[CheckFailure]]) -> None:
    """Count failures by check and page without reading their evidence.

    Parameters
    ----------
    failures
        The failures of one attempt, grouped by check.
    """

    for name, listed in failures.items():
        if not listed:
            continue
        try:
            check = _ISSUE_NAME.validate_python(name)
        except ValidationError:
            check = "unknown"
        for index, count in Counter(f.page_index for f in listed).items():
            logger.debug(
                "  {check}{page} failures: {count}",
                check=check,
                count=count,
                page="" if index is None else f" on page {index + 1}",
            )


def _strict_digests[NameT: str](
    failures: Mapping[NameT, Sequence[CheckFailure]],
) -> list[str]:
    """Identify strict occurrences independently of prose and reporting order.

    The same cause can occur twice at one location. Sorting retains both
    occurrences so each can cover only one finding on a later check.
    """

    return sorted(
        fingerprint(
            {
                "check": name,
                "condition": failure_condition(failure),
                "details": {
                    key: value
                    for key, value in failure.details.items()
                    if key in _FAILURE_DETAILS
                },
                "page_index": failure.page_index,
            }
        )
        for name, listed in failures.items()
        for failure in listed
        if failure.strict
    )


def covers_failures[NameT: str](
    *, exhausted_strict: Sequence[str], failures: Mapping[NameT, Sequence[CheckFailure]]
) -> bool:
    """Tell whether each strict failure is on the producer's record.

    Parameters
    ----------
    exhausted_strict
        The digests of the strict failures left when the retries ran out.
    failures
        The current failures of each check.

    Returns
    -------
    bool
        Whether the record has a separate entry for each strict failure.
    """

    return Counter(_strict_digests(failures)) <= Counter(exhausted_strict)


def failure_groups[NameT: str](
    failures: Mapping[NameT, Sequence[CheckFailure]], *, shown: str
) -> str:
    """Write the failures that send an answer back, in two groups.

    The strict failures come first, then the others, each group in check order and
    left out when empty.

    Parameters
    ----------
    failures
        Each check's failures to send back, from `Ruling.send_back`.
    shown
        What the model is shown, as it reads in the middle of a sentence, such as
        ``the page``.

    Returns
    -------
    str
        Each group's opening line, then one line for each of its failures.

    Examples
    --------
    >>> strict = CheckFailure(
    ...     details={"item_ref": "t1"},
    ...     left_because=None,
    ...     message="t1 has no text.",
    ...     page_index=0,
    ...     strict=True,
    ... )
    >>> other = strict.model_copy(
    ...     update={"message": "t2 lies outside c1.", "strict": False}
    ... )
    >>> text = failure_groups(
    ...     {"content": [strict], "containers": [other]}, shown="the page"
    ... )
    >>> print(text)  # doctest: +ELLIPSIS
    Fix each of these problems, even where your answer matches the page:
    - t1 has no text.
    Check each of these problems against the page. Fix it where it is a mistake. ...
    - t2 lies outside c1.
    """

    found = [failure for listed in failures.values() for failure in listed]
    strict = [f"- {failure.message}" for failure in found if failure.strict]
    other = [f"- {failure.message}" for failure in found if not failure.strict]
    groups: list[str] = []
    if strict:
        groups.append(
            f"Fix each of these problems, even where your answer matches {shown}:\n"
            + "\n".join(strict)
        )
    if other:
        groups.append(
            f"Check each of these problems against {shown}. Fix it where it is a "
            f"mistake. Where your answer matches {shown}, give that part of your "
            "answer again as it was:\n" + "\n".join(other)
        )
    return "\n".join(groups)


class RecordedCheck(_Checked, Protocol):
    """A check saved with an original or a selected answer."""

    @property
    def attempts(self) -> int:
        """The number of answers from the model that supplied this one."""

    def model_copy(self, *, update: dict[str, object]) -> Self:
        """Copy the check with the current findings."""

    @property
    def passed(self) -> bool:
        """Whether the check found no failures."""


class RecordedReview[AnswerT](Protocol):
    """The recorded review, including its own retry decisions."""

    @property
    def attempts(self) -> int:
        """How many attempts the reviewer used."""

    @property
    def correction_applied(self) -> bool:
        """Whether the selected result uses the correction."""

    @property
    def correction_failures(self) -> Sequence[RecordedCheck]:
        """The checks that failed on the correction."""

    @property
    def verdict(self) -> _Verdict[AnswerT]:
        """The verdict that belongs to the reviewed proposal."""

    def model_copy(self, *, update: dict[str, object]) -> Self:
        """Keep the verdict while updating its local disposition."""


def kept_attempts(
    *,
    attempts: int,
    retries: int,
    verification: RecordedReview[Any] | None,
) -> int:
    """Return the attempt count of the model that supplied the selected answer.

    Parameters
    ----------
    attempts
        How many answers the producer gave.
    retries
        How many times each model could answer again.
    verification
        The saved review, if there is one.

    Returns
    -------
    int
        The reviewer's count if its correction was applied, or else the producer's.

    Raises
    ------
    ValueError
        If the review's count or its applied correction cannot be right.
    """

    if verification is None:
        return attempts
    if not 1 <= verification.attempts <= retries + 1:
        raise ValueError("The review attempt count is outside its retry limit.")
    if verification.correction_applied:
        if verification.verdict.corrected is None or verification.correction_failures:
            raise ValueError("An applied correction needs a complete passing answer.")
        return verification.attempts
    return attempts


def mark_kept[NameT: str](
    failures: Mapping[NameT, Sequence[CheckFailure]],
    *,
    review: _Disposition | None = None,
    saved: Sequence[_Checked],
) -> dict[NameT, list[CheckFailure]]:
    """Describe the findings on an answer already selected for use.

    Each saved occurrence supplies at most one mark. A local check can find
    another problem without the model having seen it. This function labels
    retained work only. Producer eligibility requires the live strict record.

    Parameters
    ----------
    failures
        The findings from the current checks.
    review
        The review of the original, when marking the selected answer. An
        applied correction cannot inherit the producer's retry decisions.
    saved
        The original checks, or an empty sequence for a local result.
        When rechecking a correction itself, use only its own saved failures.

    Returns
    -------
    dict[NameT, list[CheckFailure]]
        Copies in check order with the reason for each finding.

    Examples
    --------
    >>> from types import SimpleNamespace
    >>> failure = CheckFailure(
    ...     details={"item_ref": "t2"},
    ...     left_because=None,
    ...     message="t2 lies outside c1.",
    ...     page_index=0,
    ...     strict=False,
    ... )
    >>> kept = failure.model_copy(update={"left_because": "model_kept"})
    >>> saved = [SimpleNamespace(failures=[kept], name="containers")]
    >>> marked = mark_kept({"containers": [failure], "boxes": []}, saved=saved)
    >>> marked["containers"][0].left_because
    'model_kept'
    >>> mark_kept({"containers": [failure]}, saved=[])["containers"][0].left_because
    'rechecked'
    """

    if review is not None and review.correction_applied:
        saved = ()

    marks: dict[_MarkKey, deque[LeftBecause]] = {}
    for check in saved:
        for failure in check.failures:
            reason = failure.left_because
            if reason is None or (reason == "model_kept" and failure.strict):
                continue
            key = (
                _key(failure=failure, name=check.name),
                failure.strict,
                failure_condition(failure),
            )
            marks.setdefault(key, deque()).append(reason)

    marked: dict[NameT, list[CheckFailure]] = {}
    for name, listed in failures.items():
        marked[name] = []
        for failure in listed:
            location = _key(failure=failure, name=name)
            previous = marks.get((location, failure.strict, failure_condition(failure)))
            if not previous and failure_condition(failure) is not None:
                # Serialized checks omit the private condition. They can supply
                # a display label but never authorize reuse of a strict failure.
                previous = marks.get((location, failure.strict, None))
            reason = previous.popleft() if previous else "rechecked"
            marked[name].append(failure.model_copy(update={"left_because": reason}))
    return marked


def require_complete_checks(
    *,
    attempts: int,
    checks: Sequence[RecordedCheck],
    names: tuple[str, ...],
    retries: int | None = None,
) -> None:
    """Require a complete set of checks for one answer.

    Only an original has a producer retry limit. A joined survey can cover
    several calls and a selected answer can come from a correction.

    Parameters
    ----------
    attempts
        How many answers the model gave.
    checks
        The saved checks.
    names
        The checks that must be present, in order.
    retries
        How many times the producer could answer again, for an original answer.

    Raises
    ------
    ValueError
        If a check is missing, or its result or attempt count cannot be right.
    """

    if tuple(check.name for check in checks) != names:
        raise ValueError("The answer needs each check once in order.")
    if any(
        check.attempts != attempts or check.passed == bool(check.failures)
        for check in checks
    ):
        raise ValueError("The check results disagree with the answer.")
    if retries is None:
        return

    if not 1 <= attempts <= retries + 1:
        raise ValueError("The original attempt count is outside its retry limit.")
    for check in checks:
        for failure in check.failures:
            if failure.left_because == "model_kept":
                if failure.strict or attempts == 1:
                    raise ValueError("Only a repeated non-strict failure can be kept.")
            elif failure.left_because != "retries_ran_out" or attempts != retries + 1:
                raise ValueError("The original failure needs a valid retry decision.")


@dataclass(frozen=True)
class Ruling[NameT: str]:
    """What the rule decided about one answer.

    Attributes
    ----------
    outcome
        Whether the answer was accepted, kept or sent back, and why.
    send_back
        Each check's failures to tell the model about, in check order: every strict
        failure and every failure that was not on the answer before. Each list is
        empty unless the answer was sent back.
    """

    outcome: Outcome
    send_back: dict[NameT, list[CheckFailure]]


class RetryRule[NameT: str]:
    """The retry rule for one request, which remembers the answer before.

    Make a new rule for each request, such as each page or window. The output
    validator passes each answer's failures to `decide`, and once the run ends the
    caller reads the kept answer's failures, each with its mark, from `kept`. When
    the agent runs again for the same request, such as after the provider lost an
    uploaded PDF or with the request's text form, the rule starts again with no
    answer before.

    Examples
    --------
    >>> failure = CheckFailure(
    ...     details={"item_ref": "t2"},
    ...     left_because=None,
    ...     message="t2 lies outside c1.",
    ...     page_index=0,
    ...     strict=False,
    ... )
    >>> rule = RetryRule()
    >>> rule.judge({"containers": [failure]}, last_attempt=False).outcome
    'sent_back'
    >>> rule.judge({"containers": [failure]}, last_attempt=False).outcome
    'model_kept'
    >>> rule.kept["containers"][0].left_because
    'model_kept'
    """

    def __init__(self) -> None:
        """Start a run with no answer before."""

        self._attempt: _Attempt | None = None
        self._before: set[_Key] = set()
        self._kept: dict[NameT, list[CheckFailure]] | None = None
        self._run_id: str | None = None

    @property
    def kept(self) -> dict[NameT, list[CheckFailure]]:
        """Each check's failures on the kept answer, each with its ``left_because``.

        A failure is marked ``model_kept`` when it is not strict and the same failure
        was on the answer before, and ``retries_ran_out`` otherwise.

        Returns
        -------
        dict[NameT, list[CheckFailure]]
            The failures, in check order.

        Raises
        ------
        RuntimeError
            If the rule has not yet accepted or kept an answer.
        """

        if self._kept is None:
            raise RuntimeError("the retry rule has not kept an answer")
        return self._kept

    def decide(
        self,
        failures: Mapping[NameT, Sequence[CheckFailure]],
        *,
        kept: str,
        run: RunContext[None],
        subject: str,
    ) -> Ruling[NameT]:
        """Judge an answer in its run and log the outcome.

        Parameters
        ----------
        failures
            Each check's failures on the answer, in check order.
        kept
            How the caller handles failures left on an answer.
        run
            The run's context. An answer from another run than the last answer
            judged has no answer before.
        subject
            The caller's label for the answer or verdict.

        Returns
        -------
        Ruling[NameT]
            The outcome and the failures to send back, which the caller sends back
            when the outcome is ``sent_back``.
        """

        if run.run_id != self._run_id:
            self._before, self._kept, self._run_id = set(), None, run.run_id
        ruling = self.judge(failures, last_attempt=run.last_attempt)
        if ruling.outcome != "sent_back":
            self._attempt = _Attempt(
                last=run.last_attempt, number=run.retry + 1, retries=run.max_retries
            )
        count = sum(len(listed) for listed in failures.values())
        _log_failures(failures)
        sent = sum(len(listed) for listed in ruling.send_back.values())

        location = _LOCATION.match(subject)
        kind = "verdict" if subject.endswith(": verdict") else "answer"
        action = "keeping the answer for review"
        if kept == "the correction is not applied":
            kind, action = "correction", "leaving the original answer in place"
        elif kept == "the chain stays split":
            action = "leaving the chain split"
        outcome = {
            "accepted": "passed the checks",
            "model_kept": f"only repeated non-strict failures, {action}",
            "retries_ran_out": f"no retries left, {action}",
            "sent_back": f"sending back {sent} strict or new",
        }[ruling.outcome]
        logger.info(
            "{where}{kind} {number}, check failures {count}, {outcome}",
            count=count,
            kind=kind,
            number=run.retry + 1,
            outcome=outcome,
            where=f"{location.group()}, " if location else "",
        )
        return ruling

    def exhausted_strict[OutputT](
        self, *, check_retries: int, result: AgentRunResult[OutputT]
    ) -> list[str]:
        """Return the strict failures the producer kept at its retry limit.

        Only the successful run that produced the checked original can supply
        this evidence. Format retries count even though they skip the validator.

        Parameters
        ----------
        check_retries
            The retry allowance of this invocation.
        result
            The completed producer run.

        Returns
        -------
        list[str]
            One digest per strict occurrence, empty for a pass or an early stop.

        Raises
        ------
        RuntimeError
            If the run, attempt count or retry limit disagrees with the decision.
        """

        attempt = self._attempt
        if (
            attempt is None
            or self._run_id != result.run_id
            or attempt.retries != check_retries
            or attempt.number != result.usage.requests
            or not 1 <= attempt.number <= check_retries + 1
            or attempt.last != (attempt.number == check_retries + 1)
        ):
            raise RuntimeError("The producer run does not match its retry decision.")
        return _strict_digests(self.kept) if attempt.last else []

    def judge(
        self, failures: Mapping[NameT, Sequence[CheckFailure]], *, last_attempt: bool
    ) -> Ruling[NameT]:
        """Decide whether an answer goes back to the model.

        Parameters
        ----------
        failures
            Each check's failures on the answer, in check order.
        last_attempt
            Whether this is the run's last allowed attempt.

        Returns
        -------
        Ruling[NameT]
            The outcome and the failures to send back. An answer that is accepted or
            kept becomes the one `kept` gives.
        """

        self._attempt = None
        before = self._before
        found = [
            (name, failure) for name, listed in failures.items() for failure in listed
        ]
        repeated = all(
            not failure.strict and _key(name, failure) in before
            for name, failure in found
        )
        if not found or last_attempt or repeated:
            self._kept = {
                name: [
                    failure.model_copy(
                        update={
                            "left_because": "model_kept"
                            if not failure.strict and _key(name, failure) in before
                            else "retries_ran_out"
                        }
                    )
                    for failure in listed
                ]
                for name, listed in failures.items()
            }
            outcome: Outcome = "model_kept"
            if not found:
                outcome = "accepted"
            elif last_attempt:
                outcome = "retries_ran_out"
            return Ruling(outcome=outcome, send_back={name: [] for name in failures})

        self._before = {_key(name, failure) for name, failure in found}
        self._kept = None
        send_back = {
            name: [
                failure
                for failure in listed
                if failure.strict or _key(name, failure) not in before
            ]
            for name, listed in failures.items()
        }
        return Ruling(outcome="sent_back", send_back=send_back)
