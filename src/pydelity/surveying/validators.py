"""The survey's checks and hints on the model's answer.

Pydantic checks the answer's shape. Checks C1 to C8 test that the answer is well
formed and complete: labels and regions fit together, page ranges lie inside the PDF
without overlapping, every repeated line is accounted for, every language tag is
valid and an answer that lists page furniture has a label for it. They use the facts
only for the page count and the repeated-line IDs. While retries remain, an answer
that fails a check is sent back to the model. Each check returns every failure it
finds, one per affected page, so one retry message can name every problem and the
last attempt can record them all.

The hints compare the answer with what the probe measured: each page's rotation by
its text angle, and each page's printed number. These measurements can be wrong, and
the model's reading of the PDF decides. A hint difference never sends an answer
back. `pdf_survey.json` records it, and the review list shows it unless the
verifier passed the answer or its correction was kept. The checks and hints use page
indexes, values and IDs only, never word lists.

A request about a range of pages, made when the request with the whole PDF is too
long, is checked by `run_range_checks`: its page-tied fields must lie inside the
range, and its other fields are checked with the survey of the earlier ranges.
"""

# Standard Library
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol

# Package Library
from pydelity.config.schemas import is_language_tag
from pydelity.review import (
    CheckFailure,
    ReviewIssue,
    SurveyCheckName,
    SurveyHintName,
    with_condition,
)
from pydelity.surveying.schemas import (
    CheckResult,
    Facts,
    HintResult,
    ItemRole,
    PageFacts,
    PageNumberingRange,
    ProposedRegion,
    RepeatedLine,
    RotationRange,
    SurveyAnswer,
)
from pydelity.utils.check_retries import failure_groups

# Checks the answer using the facts, and returns every failure found.
type Check = Callable[[SurveyAnswer, Facts], list[CheckFailure]]

# Compares the answer with a hint on some pages of a PDF of a given page count, and
# returns every difference found.
type Hint = Callable[[SurveyAnswer, Sequence[PageFacts], int], list[CheckFailure]]


class _PageRange(Protocol):
    """A range of pages, from its first to its last index, inclusive."""

    @property
    def first_page_index(self) -> int:
        """The first page of the range."""

    @property
    def last_page_index(self) -> int:
        """The last page of the range, inclusive."""


def _artifact_failures(
    answer: SurveyAnswer, *, repeated_lines: Sequence[RepeatedLine]
) -> list[CheckFailure]:
    """Check that each repeated line is accounted for exactly once.

    Parameters
    ----------
    answer
        The model's answer.
    repeated_lines
        The repeated lines the request listed.

    Returns
    -------
    list[CheckFailure]
        One failure per missing, repeated or unknown ID.
    """

    proposed = [i for artifact in answer.artifacts for i in artifact.repeated_line_ids]
    proposed += [line.repeated_line_id for line in answer.non_artifact_lines]
    counts = Counter(proposed)
    failures = []
    for line in repeated_lines:
        count = counts[line.id]
        if count == 1:
            continue
        message = (
            f"repeated line {line.id} ({line.text!r}) is in no artifact and not in "
            "non_artifact_lines"
            if count == 0
            else f"repeated line {line.id} is listed {count} times; list it once"
        )
        failures.append(
            _failure(
                check="artifacts",
                condition="line_count",
                details={"proposed": count, "repeated_line_id": line.id},
                message=message,
                page_index=None,
            )
        )

    known = {line.id for line in repeated_lines}
    for unknown in sorted(set(proposed) - known):
        failures.append(
            _failure(
                check="artifacts",
                condition="unknown_line",
                details={"proposed": unknown},
                message=f"{unknown} is not a repeated line the facts list",
                page_index=None,
            )
        )
    return failures


def _failure(  # noqa: PLR0913 - each fact a failure records
    check: SurveyCheckName | SurveyHintName,
    message: str,
    *,
    condition: str | None = None,
    details: dict[str, object],
    page_index: int | None,
    strict: bool = True,
) -> CheckFailure:
    """Make a failure or difference whose message starts with the check's name.

    Parameters
    ----------
    check
        The check that failed, or the hint the answer differs from.
    message
        What is wrong, or what differs.
    condition
        The cause when the same check can fail in several ways at this location.
    details
        The proposed value and, where it applies, what it was checked against, or
        the measured and profile values.
    page_index
        The page the problem is on, or ``None``.
    strict
        Whether the failure is strict, as `CheckFailure.strict` defines it. False
        for a hint difference.

    Returns
    -------
    CheckFailure
        The failure, with no ``left_because``.
    """

    return with_condition(
        CheckFailure(
            details=details,
            left_because=None,
            message=f"{check}: {message}",
            page_index=page_index,
            strict=strict,
        ),
        condition,
    )


def _label_failures(answer: SurveyAnswer, *, page_count: int) -> list[CheckFailure]:
    """Check that label names are present and unique, and regions use them.

    Parameters
    ----------
    answer
        The model's answer.
    page_count
        The PDF's number of pages, for the page of a region's failure.

    Returns
    -------
    list[CheckFailure]
        One failure per empty name, repeated name, label without kinds, and region
        whose label does not exist.
    """

    failures = []
    names = Counter(label.name.strip().casefold() for label in answer.labels)
    for name, count in names.items():
        if not name:
            failures.append(
                _failure(
                    check="labels",
                    condition="empty_name",
                    details={"proposed": ""},
                    message=f"{count} label(s) have an empty name",
                    page_index=None,
                )
            )
        elif count > 1:
            failures.append(
                _failure(
                    check="labels",
                    condition="duplicate_name",
                    details={"proposed": name},
                    message=f"the name {name!r} is used by {count} labels; names must "
                    "be unique regardless of case",
                    page_index=None,
                )
            )
    for label in answer.labels:
        if not label.kinds:
            failures.append(
                _failure(
                    check="labels",
                    condition="missing_kinds",
                    details={"proposed": label.name},
                    message=f"label {label.name!r} has no kinds; give it at least one",
                    page_index=None,
                )
            )

    known = set(names) | {"other"}
    for region in answer.regions:
        if region.label.strip().casefold() in known:
            continue
        page = region.page_index
        failures.append(
            _failure(
                check="labels",
                condition="undefined_label",
                details={"proposed": region.label},
                message=f"a region on page index {page} uses label {region.label!r}, "
                "which is not one of the labels",
                page_index=page if 0 <= page < page_count else None,
            )
        )
    return failures


def _page_number_differences(
    answer: SurveyAnswer, pages: Sequence[PageFacts], page_count: int
) -> list[CheckFailure]:
    """List the pages whose measured printed number the profile does not give.

    This is a hint. A page can differ only where the probe measured a printed
    number with a value. The profile's number for a page comes from the first
    numbering range inside the PDF that covers it.

    Parameters
    ----------
    answer
        The answer.
    pages
        The measured facts of the pages to compare.
    page_count
        The PDF's number of pages.

    Returns
    -------
    list[CheckFailure]
        One ``page_number_differs`` difference per differing page.
    """

    differences = []
    for page in pages:
        measured = page.printed_number
        if measured is None or measured.value is None:
            continue
        numbering = covering_range(
            answer.page_numbering, page_count=page_count, page_index=page.index
        )
        profile = _profile_number(numbering, page=page.index)
        if profile == measured.value:
            continue
        where = (
            f"page label {measured.text!r}"
            if measured.source == "page_label"
            else f"page text {measured.text!r}"
        )
        gives = "no number" if profile is None else f"{profile}"
        differences.append(
            _failure(
                "page_number_differs",
                f"page index {page.index} has the number {measured.value} in its "
                f"{where}, but the profile gives {gives}",
                details={
                    "measured": measured.value,
                    "profile": profile,
                    "source": measured.source,
                },
                page_index=page.index,
                strict=False,
            )
        )
    return differences


def _pages(page_range: _PageRange) -> range:
    """Return the page indexes a range covers.

    Parameters
    ----------
    page_range
        The range.

    Returns
    -------
    range
        From the first page to the last, inclusive.
    """

    return range(page_range.first_page_index, page_range.last_page_index + 1)


def _profile_number(numbering: PageNumberingRange | None, *, page: int) -> int | None:
    """Return the number the profile gives a page.

    Parameters
    ----------
    numbering
        The range that covers the page, if any.
    page
        The page index.

    Returns
    -------
    int | None
        The page index plus the range's offset for an arabic or roman range with an
        offset, otherwise ``None``.
    """

    if (
        numbering is None
        or numbering.style not in {"arabic", "roman"}
        or numbering.offset is None
    ):
        return None
    return page + numbering.offset


def _range_failures(
    check: SurveyCheckName, ranges: Sequence[_PageRange], *, span: "PageSpan"
) -> list[CheckFailure]:
    """Check that page ranges lie inside the request's pages and do not overlap.

    Parameters
    ----------
    check
        The check the ranges belong to.
    ranges
        The answer's ranges.
    span
        The pages the request covers.

    Returns
    -------
    list[CheckFailure]
        One failure per range outside the pages, and one per page that several
        ranges cover.
    """

    failures = []
    inside = []
    for page_range in ranges:
        first = page_range.first_page_index
        last = page_range.last_page_index
        if span.first <= first <= last <= span.last:
            inside.append(page_range)
            continue
        failures.append(
            _failure(
                check=check,
                condition="range_bounds",
                details=(
                    span.details
                    | {"proposed": {"first_page_index": first, "last_page_index": last}}
                ),
                message=f"range {first}-{last} is not inside {span.owner} page indexes "
                f"{span.first}-{span.last}, or ends before it starts",
                page_index=None,
            )
        )

    covering = Counter(page for page_range in inside for page in _pages(page_range))
    for page, count in sorted(covering.items()):
        if count > 1:
            failures.append(
                _failure(
                    check=check,
                    condition="overlap",
                    details={"proposed": count},
                    message=f"page index {page} is in {count} ranges; ranges must not "
                    "overlap",
                    page_index=page,
                )
            )
    return failures


def _region_failures(
    regions: Sequence[ProposedRegion], *, span: "PageSpan"
) -> list[CheckFailure]:
    """Check that each region is on a page of the request, with a box inside it.

    Parameters
    ----------
    regions
        The answer's regions.
    span
        The pages the request covers.

    Returns
    -------
    list[CheckFailure]
        One failure per region on another page, and one per region whose box is
        not ``0 <= x0 < x1 <= 1`` and ``0 <= y0 < y1 <= 1``.
    """

    failures = []
    for region in regions:
        page = region.page_index
        if not span.first <= page <= span.last:
            failures.append(
                _failure(
                    check="regions",
                    condition="page_bounds",
                    details=span.details | {"proposed": page},
                    message=f"a region is on page index {page}, but {span.owner} page "
                    f"indexes are {span.first}-{span.last}",
                    page_index=None,
                )
            )
            continue
        box = region.bbox
        if 0 <= box.x0 < box.x1 <= 1 and 0 <= box.y0 < box.y1 <= 1:
            continue
        values = [box.x0, box.y0, box.x1, box.y1]
        failures.append(
            _failure(
                check="regions",
                condition="region_box",
                details={"proposed": values},
                message=f"a region on page index {page} has the box {values}; a box "
                "needs 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1",
                page_index=page,
            )
        )
    return failures


def _review_issue(
    failure: CheckFailure, *, name: SurveyCheckName | SurveyHintName
) -> ReviewIssue:
    """Turn a check failure or hint difference on the kept answer into a review issue.

    Parameters
    ----------
    failure
        The failure or difference.
    name
        The check or hint that found it.

    Returns
    -------
    ReviewIssue
        The issue.
    """

    return ReviewIssue(
        check=name,
        details=failure.details,
        item_id=None,
        left_because=failure.left_because,
        message=failure.message,
        page_index=failure.page_index,
        step="survey",
    )


def _rotation_differences(
    answer: SurveyAnswer, pages: Sequence[PageFacts], page_count: int
) -> list[CheckFailure]:
    """List the pages whose confident measured rotation the profile does not give.

    This is a hint. A page can differ only where the probe measured a confident text
    angle. The profile's rotation for a page comes from the first rotation range
    inside the PDF that covers it, and is 0 when none does.

    Parameters
    ----------
    answer
        The answer.
    pages
        The measured facts of the pages to compare.
    page_count
        The PDF's number of pages.

    Returns
    -------
    list[CheckFailure]
        One ``rotation_differs`` difference per differing page.
    """

    differences = []
    for page in pages:
        measured = page.orientation.dominant
        if not page.orientation.confident or measured is None:
            continue
        turn: RotationRange | None = covering_range(
            answer.rotation, page_count=page_count, page_index=page.index
        )
        profile = 0 if turn is None else turn.degrees
        if profile == measured:
            continue
        differences.append(
            _failure(
                "rotation_differs",
                f"page index {page.index} needs {measured} degrees by its measured "
                f"text angle, but the profile gives {profile}",
                details={"measured": measured, "profile": profile},
                page_index=page.index,
                strict=False,
            )
        )
    return differences


def _whole(facts: Facts) -> "PageSpan":
    """Return the span of every page of the PDF.

    Parameters
    ----------
    facts
        The measured facts, for the page count.

    Returns
    -------
    PageSpan
        From page 0 to the last page.
    """

    page_count = len(facts.pages)
    return PageSpan(first=0, last=page_count - 1, page_count=page_count)


@dataclass(frozen=True)
class PageSpan:
    """The pages one survey request covers, in a PDF of ``page_count`` pages.

    Attributes
    ----------
    first
        The first page (0-based).
    last
        The last page, inclusive.
    page_count
        The PDF's number of pages.
    """

    first: int
    last: int
    page_count: int

    @property
    def details(self) -> dict[str, object]:
        """What a failure about the span gives in its details.

        The PDF's page count, and for a span short of the whole PDF its first and
        last page as ``pages``.
        """

        if self.whole:
            return {"page_count": self.page_count}
        return {"page_count": self.page_count, "pages": [self.first, self.last]}

    @property
    def owner(self) -> str:
        """Say whose page indexes the span holds, for a failure's message.

        ``the PDF's``, or ``this request's`` for a span short of the whole PDF.
        """

        return "the PDF's" if self.whole else "this request's"

    @property
    def whole(self) -> bool:
        """Whether the span covers every page of the PDF."""

        return self.first == 0 and self.last == self.page_count - 1


# The hints an answer is compared with, in the order they run. A difference never
# sends the answer back.
HINTS: dict[SurveyHintName, Hint] = {
    "rotation_differs": _rotation_differences,
    "page_number_differs": _page_number_differences,
}


def check_artifact_label(answer: SurveyAnswer, facts: Facts) -> list[CheckFailure]:
    """C8: an answer that lists page furniture has a label for it.

    An answer that lists at least one artifact gives at least one label the role
    ``artifact``. The ``other`` label that pydelity adds to every profile is not part
    of the answer and never counts.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts (not used).

    Returns
    -------
    list[CheckFailure]
        One failure when the answer lists artifacts and no label has role
        ``artifact``, otherwise none.
    """

    count = len(answer.artifacts)
    roles = {str(label.role) for label in answer.labels}
    if not count or ItemRole.ARTIFACT in roles:
        return []

    noun = "artifact" if count == 1 else "artifacts"
    return [
        _failure(
            "artifact_label",
            f"the answer lists {count} {noun}, but no label has role "
            f"{ItemRole.ARTIFACT}; give the page furniture a label with role "
            f"{ItemRole.ARTIFACT}",
            details={"artifacts": count, "proposed": sorted(roles)},
            page_index=None,
        )
    ]


def check_artifacts(answer: SurveyAnswer, facts: Facts) -> list[CheckFailure]:
    """C5: every repeated line is accounted for exactly once.

    Each repeated line ID appears once, in an artifact or in ``non_artifact_lines``,
    and no other ID appears.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts, for the repeated lines.

    Returns
    -------
    list[CheckFailure]
        One failure per missing, repeated or unknown ID.
    """

    return _artifact_failures(answer, repeated_lines=facts.repeated_lines)


def check_labels(answer: SurveyAnswer, facts: Facts) -> list[CheckFailure]:
    """C1: label names are present and unique, labels have kinds, regions use them.

    Names compare regardless of case. A region may also use ``other``, which pydelity
    adds to every profile.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts, for the page count.

    Returns
    -------
    list[CheckFailure]
        One failure per empty name, repeated name, label without kinds, and region
        whose label does not exist.
    """

    return _label_failures(answer, page_count=len(facts.pages))


def check_languages(answer: SurveyAnswer, facts: Facts) -> list[CheckFailure]:
    """C7: the answer lists at least one language, as valid BCP-47 tags.

    A tag is valid when ``langcodes`` finds every part of it in the IANA language
    subtag registry; special tags such as ``zxx`` are valid.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts (not used).

    Returns
    -------
    list[CheckFailure]
        One failure per invalid tag, or one for an empty list.
    """

    if not answer.languages:
        return [
            _failure(
                check="languages",
                condition="missing_languages",
                details={"proposed": []},
                message="no language is listed; list at least one BCP-47 tag (zxx "
                "when the PDF has no text in any language)",
                page_index=None,
            )
        ]
    return [
        _failure(
            check="languages",
            condition="invalid_tag",
            details={"proposed": tag},
            message=f"{tag!r} is not a valid BCP-47 language tag",
            page_index=None,
        )
        for tag in answer.languages
        if not is_language_tag(tag)
    ]


def check_page_numbering(answer: SurveyAnswer, facts: Facts) -> list[CheckFailure]:
    """C4: page-numbering ranges lie inside the PDF and do not overlap.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts, for the page count.

    Returns
    -------
    list[CheckFailure]
        The failures, one per affected page where a page applies.
    """

    return _range_failures("page_numbering", answer.page_numbering, span=_whole(facts))


def check_regions(answer: SurveyAnswer, facts: Facts) -> list[CheckFailure]:
    """C2: each region is on a page of the PDF, with a box inside the page.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts, for the page count.

    Returns
    -------
    list[CheckFailure]
        One failure per region on a page the PDF does not have, and one per region
        whose box is not ``0 <= x0 < x1 <= 1`` and ``0 <= y0 < y1 <= 1``.
    """

    return _region_failures(answer.regions, span=_whole(facts))


def check_results(
    failures: dict[SurveyCheckName, list[CheckFailure]], *, attempts: int
) -> list[CheckResult]:
    """Record each check's result on the accepted answer, C1 to C8 in order.

    Parameters
    ----------
    failures
        Each check's failures on the accepted answer, from `run_checks`.
    attempts
        How many model answers were checked.

    Returns
    -------
    list[CheckResult]
        The results for ``pdf_survey.json`` ``checks``.
    """

    return [
        CheckResult(
            attempts=attempts,
            failures=failures[name],
            name=name,
            passed=not failures[name],
        )
        for name in CHECKS
    ]


def check_rotation(answer: SurveyAnswer, facts: Facts) -> list[CheckFailure]:
    """C3: rotation ranges lie inside the PDF and do not overlap.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts, for the page count.

    Returns
    -------
    list[CheckFailure]
        The failures, one per affected page where a page applies.
    """

    return _range_failures("rotation", answer.rotation, span=_whole(facts))


def check_writing_direction(answer: SurveyAnswer, facts: Facts) -> list[CheckFailure]:
    """C6: writing-direction ranges lie inside the PDF and do not overlap.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts, for the page count.

    Returns
    -------
    list[CheckFailure]
        The failures, one per affected page where a page applies.
    """

    return _range_failures(
        "writing_direction", answer.writing_direction.ranges, span=_whole(facts)
    )


# The checks, C1 to C8 in order.
CHECKS: dict[SurveyCheckName, Check] = {
    "labels": check_labels,
    "regions": check_regions,
    "rotation": check_rotation,
    "page_numbering": check_page_numbering,
    "artifacts": check_artifacts,
    "writing_direction": check_writing_direction,
    "languages": check_languages,
    "artifact_label": check_artifact_label,
}


def compare_with_hints(
    answer: SurveyAnswer, facts: Facts, *, page_count: int | None = None
) -> dict[SurveyHintName, list[CheckFailure]]:
    """Compare an answer with every hint on the facts' pages, in order.

    A comparison never changes the answer and never sends it back to the model.

    Parameters
    ----------
    answer
        The answer.
    facts
        The measured facts, of every page or of a range's pages.
    page_count
        The PDF's number of pages, when the facts hold only a range's pages.

    Returns
    -------
    dict[SurveyHintName, list[CheckFailure]]
        Each hint's differences, ``rotation_differs`` then ``page_number_differs``;
        an empty list when the answer agrees with it.
    """

    count = len(facts.pages) if page_count is None else page_count
    return {name: hint(answer, facts.pages, count) for name, hint in HINTS.items()}


def covering_range[RangeT: _PageRange](
    ranges: Sequence[RangeT], *, page_count: int, page_index: int
) -> RangeT | None:
    """Find the first range that covers a page, ignoring ranges outside the PDF.

    Every use of a profile's ranges reads them this way, so a range that a failed
    check left in the profile, such as one running past the last page, gives the
    same result everywhere.

    Parameters
    ----------
    ranges
        The ranges, in the answer's order.
    page_count
        The PDF's number of pages.
    page_index
        The page (0-based).

    Returns
    -------
    RangeT | None
        The range, or ``None`` when no range inside the PDF covers the page.

    Examples
    --------
    On a 7-page PDF, a range that runs past the last page is skipped:

    >>> ranges = [
    ...     RotationRange(degrees=90, first_page_index=5, last_page_index=99),
    ...     RotationRange(degrees=180, first_page_index=0, last_page_index=6),
    ... ]
    >>> covering_range(ranges, page_count=7, page_index=5).degrees
    180
    """

    for page_range in ranges:
        first, last = page_range.first_page_index, page_range.last_page_index
        if 0 <= first <= last < page_count and first <= page_index <= last:
            return page_range
    return None


def hint_issues(results: Sequence[HintResult]) -> list[ReviewIssue]:
    """Turn the kept answer's hint differences into review issues.

    Parameters
    ----------
    results
        The hint results, from `hint_results`.

    Returns
    -------
    list[ReviewIssue]
        One issue per difference, in the order the hints run, with the hint's name
        in ``check``.
    """

    return [
        _review_issue(difference, name=result.name)
        for result in results
        for difference in result.differences
    ]


def hint_results(
    differences: Mapping[SurveyHintName, list[CheckFailure]],
) -> list[HintResult]:
    """Record each hint's differences on the kept answer, in the order the hints run.

    Parameters
    ----------
    differences
        Each hint's differences on the kept answer, from `compare_with_hints`.

    Returns
    -------
    list[HintResult]
        The results for ``pdf_survey.json``'s ``hints``.
    """

    return [
        HintResult(differences=found, name=name) for name, found in differences.items()
    ]


def retry_message(failures: Mapping[SurveyCheckName, list[CheckFailure]]) -> str:
    """Write the message that sends an answer back to the model.

    Parameters
    ----------
    failures
        Each check's failures to send back, from the retry rule's
        `pydelity.utils.check_retries.Ruling.send_back`.

    Returns
    -------
    str
        A line asking for the whole answer again, then the failures in groups, one
        per line. Hint differences are never part of it.
    """

    return (
        "Your answer is not yet well formed and complete. Answer again with the whole "
        "answer.\n" + failure_groups(failures, shown="the PDF")
    )


def review_issues(results: list[CheckResult]) -> list[ReviewIssue]:
    """Turn the failures still on the accepted answer into review issues.

    Parameters
    ----------
    results
        The check results, from `check_results`.

    Returns
    -------
    list[ReviewIssue]
        One issue per failure, C1 to C8 in order.
    """

    return [
        _review_issue(failure, name=result.name)
        for result in results
        for failure in result.failures
    ]


def run_checks(
    answer: SurveyAnswer, facts: Facts
) -> dict[SurveyCheckName, list[CheckFailure]]:
    """Run checks C1 to C8 on an answer.

    Parameters
    ----------
    answer
        The model's answer.
    facts
        The measured facts, for the page count and the repeated-line IDs.

    Returns
    -------
    dict[SurveyCheckName, list[CheckFailure]]
        Each check's failures, C1 to C8 in order; an empty list when it passed.
    """

    return {name: check(answer, facts) for name, check in CHECKS.items()}


def run_range_checks(
    answer: SurveyAnswer, *, facts: Facts, so_far: SurveyAnswer, span: PageSpan
) -> dict[SurveyCheckName, list[CheckFailure]]:
    """Run checks C1 to C8 on the answer to a request about a range of pages.

    The answer's regions, rotation, page numbering and writing-direction ranges must
    lie inside the range. The labels, the repeated lines, the languages and the
    artifact label are checked on the survey so far, which joins the earlier ranges'
    page-tied fields to this answer.

    Parameters
    ----------
    answer
        The model's answer for the range.
    facts
        The measured facts of the range, from
        `pydelity.surveying.facts.range_facts`, with the repeated lines found up to
        its last page.
    so_far
        The survey so far, with this answer.
    span
        The range's pages.

    Returns
    -------
    dict[SurveyCheckName, list[CheckFailure]]
        Each check's failures, C1 to C8 in order; an empty list when it passed.
    """

    return {
        "labels": _label_failures(so_far, page_count=span.page_count),
        "regions": _region_failures(answer.regions, span=span),
        "rotation": _range_failures("rotation", answer.rotation, span=span),
        "page_numbering": _range_failures(
            "page_numbering", answer.page_numbering, span=span
        ),
        "artifacts": _artifact_failures(so_far, repeated_lines=facts.repeated_lines),
        "writing_direction": _range_failures(
            "writing_direction", answer.writing_direction.ranges, span=span
        ),
        "languages": check_languages(so_far, facts),
        "artifact_label": check_artifact_label(so_far, facts),
    }
