"""Tests for the retry rule, which decides whether a failing answer goes back.

Each test passes the failures of a run's answers to one rule, as an output validator
does, and reads what the rule decided about each answer, which failures it sends
back and how the kept answer's failures are marked. The failures are made in the
test. Two failures are the same when the same check found them on the same page with
equal details.
"""

# Package Library
from pydelity.review import CheckFailure
from pydelity.utils.check_retries import RetryRule, failure_groups

# A failure a page could make right: a text item outside the container it names.
_OUTSIDE = CheckFailure(
    details={"item_ref": "t2"},
    left_because=None,
    message="t2 lies outside c1.",
    page_index=0,
    strict=False,
)

# A failure no page could make right: a text item with no text.
_NO_TEXT = CheckFailure(
    details={"item_ref": "t1"},
    left_because=None,
    message="t1 has no text.",
    page_index=0,
    strict=True,
)


def test_a_failure_with_other_details_is_new_and_goes_back_alone() -> None:
    """A failure on another item is new, so the answer goes back naming only it.

    The second answer gives the first answer's failure again and the same check's
    failure on another item. Only the new one is sent back. The third answer gives
    both again, so it is kept, and both are marked as kept by the model.
    """

    other = _OUTSIDE.model_copy(
        update={"details": {"item_ref": "t3"}, "message": "t3 lies outside c1."}
    )
    rule: RetryRule[str] = RetryRule()

    first = rule.judge({"containers": [_OUTSIDE]}, last_attempt=False)
    second = rule.judge({"containers": [_OUTSIDE, other]}, last_attempt=False)
    third = rule.judge({"containers": [_OUTSIDE, other]}, last_attempt=False)

    assert [ruling.outcome for ruling in (first, second, third)] == [
        "sent_back",
        "sent_back",
        "model_kept",
    ]
    assert second.send_back == {"containers": [other]}
    assert third.send_back == {"containers": []}
    assert [failure.left_because for failure in rule.kept["containers"]] == [
        "model_kept",
        "model_kept",
    ]


def test_a_repeated_non_strict_failure_is_kept_while_retries_remain() -> None:
    """An answer that gives only the failure it was told about is kept at once.

    The first answer goes back with its failure. The second gives the same failure,
    with retries left, so it is kept and the failure is marked as kept by the model.
    """

    rule: RetryRule[str] = RetryRule()

    first = rule.judge({"containers": [_OUTSIDE], "content": []}, last_attempt=False)
    second = rule.judge({"containers": [_OUTSIDE], "content": []}, last_attempt=False)

    assert (first.outcome, first.send_back) == (
        "sent_back",
        {"containers": [_OUTSIDE], "content": []},
    )
    assert (second.outcome, second.send_back) == (
        "model_kept",
        {"containers": [], "content": []},
    )
    assert rule.kept == {
        "containers": [_OUTSIDE.model_copy(update={"left_because": "model_kept"})],
        "content": [],
    }


def test_a_repeated_strict_failure_goes_back_until_no_retries_are_left() -> None:
    """A strict failure goes back each time, and a kept answer marks each failure.

    Each answer gives a strict and a non-strict failure. The second answer gives both
    again with a retry left, so it goes back, and the message lists the strict
    failure alone, asking for it to be fixed. The last allowed answer gives both
    again and is kept: the strict failure is marked as left when retries ran out,
    and the non-strict one, given again after the model was told about it, as kept
    by the model.
    """

    failures = {"containers": [_OUTSIDE], "content": [_NO_TEXT]}
    rule: RetryRule[str] = RetryRule()

    first = rule.judge(failures, last_attempt=False)
    second = rule.judge(failures, last_attempt=False)
    last = rule.judge(failures, last_attempt=True)

    assert [ruling.outcome for ruling in (first, second, last)] == [
        "sent_back",
        "sent_back",
        "retries_ran_out",
    ]
    assert failure_groups(second.send_back, shown="the page") == (
        "Fix each of these problems, even where your answer matches the page:\n"
        "- t1 has no text."
    )
    assert failure_groups(first.send_back, shown="the page") == (
        "Fix each of these problems, even where your answer matches the page:\n"
        "- t1 has no text.\n"
        "Check each of these problems against the page. Fix it where it is a "
        "mistake. Where your answer matches the page, give that part of your answer "
        "again as it was:\n"
        "- t2 lies outside c1."
    )
    assert {
        name: [failure.left_because for failure in listed]
        for name, listed in rule.kept.items()
    } == {"containers": ["model_kept"], "content": ["retries_ran_out"]}
