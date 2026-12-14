"""The retry rule: whether an answer that fails a check goes back to the model.

Each output validator that runs checks asks a `RetryRule` about every answer the
checks run on, and the caller makes one rule for each agent run. The rule, for one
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
"""

# Standard Library
import json

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

# Package Library
from pydelity.review import CheckFailure

# What makes two failures the same: the check's name, the page index and the
# details as canonical JSON.
type _Key = tuple[str, int | None, str]

# What the rule decided about one answer. ``accepted``: it fails no check.
# ``model_kept``: it gives only non-strict failures the model was told about, so it
# is kept. ``retries_ran_out``: it fails a check on the last allowed attempt, so it
# is kept. ``sent_back``: it goes back to the model.
type Outcome = Literal["accepted", "model_kept", "retries_ran_out", "sent_back"]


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
    Fix each of these problems, whatever the page shows:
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
            f"Fix each of these problems, whatever {shown} shows:\n" + "\n".join(strict)
        )
    if other:
        groups.append(
            f"Check each of these problems against {shown}. Fix it where it is a "
            f"mistake. Where {shown} shows that your answer is right, give that part "
            "of your answer again as it was:\n" + "\n".join(other)
        )
    return "\n".join(groups)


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
    """The retry rule for one agent run, which remembers the answer before.

    Make a new rule for each run, such as each page or window. The output validator
    passes each answer's failures to `judge`, and once the run ends the caller reads
    the kept answer's failures, each with its mark, from `kept`.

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

        self._before: set[_Key] = set()
        self._kept: dict[NameT, list[CheckFailure]] | None = None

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
            If `judge` has not yet accepted or kept an answer.
        """

        if self._kept is None:
            raise RuntimeError("the retry rule has not kept an answer")
        return self._kept

    def judge(
        self, failures: Mapping[NameT, list[CheckFailure]], *, last_attempt: bool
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
