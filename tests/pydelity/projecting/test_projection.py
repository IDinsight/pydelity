"""Tests for projection: filling the domain schema from ``document.json``.

Most tests run the grades document from ``conftest.py`` against the stand-in, with
one canned answer or more for each projection window, and read ``domain.json`` and
``domain_coverage.json`` back with `pydelity.load`.
"""

# Standard Library
import asyncio
import copy
import json

from collections.abc import Callable, Sequence
from decimal import Decimal
from pathlib import Path
from typing import Any

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.assembling.evidence import Evidence
from pydelity.assembling.schemas import DocumentFile
from pydelity.errors import BudgetExceededError, ProjectionError, PydelityWarning
from pydelity.projecting.schemas import (
    ConflictValue,
    DomainCoverageFile,
    DomainFile,
    DomainObject,
    DomainString,
)
from pydelity.proposing.validators import OTHER_TEXT_SCHEMA
from pydelity.review import ReviewIssue
from pydelity.styles import StyleRun
from tests.fixtures.mock_providers import REFUSAL, MockProviders, RecordedRequest

# A schema node for a string copied word for word from the document.
_COPIED: dict[str, Any] = {"type": "string", "x-verbatim": True}

# The grades document's window for its first section, the table.
_FIRST = "section:u-p0000-001"

# An answer for the table's window that gives Grade 4 before Grade 3, each with its
# row's cells copied whole.
_FIRST_ANSWER: dict[str, Any] = {
    "value": {
        "grades": [
            {
                "$cites": ["u-p0000-002/r2"],
                "grade": {"copy": "u-p0000-002/r2/c0"},
                "subject": {"copy": "u-p0000-002/r2/c1"},
            },
            {
                "$cites": ["u-p0000-002/r1"],
                "grade": {"copy": "u-p0000-002/r1/c0"},
                "subject": {"copy": "u-p0000-002/r1/c1"},
            },
        ]
    }
}

# The OpenAI model the tests choose for projection.
_OPENAI = "openai:gpt-6.2-astra"

# A user's schema whose plan is a lesson or an activity. A lesson has a level and
# steps keyed by their name. An activity has minutes and steps keyed by position.
_PLAN_SCHEMA: dict[str, Any] = {
    "$defs": {
        "activity": {
            "additionalProperties": False,
            "properties": {
                "minutes": {"type": "integer"},
                "steps": {
                    "items": {"$ref": "#/$defs/step"},
                    "type": "array",
                    "x-key": "position",
                },
                "title": _COPIED,
            },
            "required": ["title"],
            "type": "object",
        },
        "lesson": {
            "additionalProperties": False,
            "properties": {
                "level": {"type": "integer"},
                "steps": {
                    "items": {"$ref": "#/$defs/step"},
                    "type": "array",
                    "x-key": ["name"],
                },
                "title": _COPIED,
            },
            "required": ["title"],
            "type": "object",
        },
        "step": {
            "additionalProperties": False,
            "properties": {"name": _COPIED},
            "required": ["name"],
            "type": "object",
        },
    },
    "additionalProperties": False,
    "properties": {
        "plan": {"anyOf": [{"$ref": "#/$defs/lesson"}, {"$ref": "#/$defs/activity"}]}
    },
    "required": ["plan"],
    "type": "object",
}

# The grades document's window for its second section, the notes.
_SECOND = "section:u-p0001-001"

# An answer for the notes' window. Grade 3's note is a whole text and its subject a
# word of it, which differs from the table's. Grade 4's note is part of a text.
_SECOND_ANSWER: dict[str, Any] = {
    "value": {
        "grades": [
            {
                "$cites": ["u-p0001-003"],
                "grade": {"from": ["u-p0001-003"], "quote": "Grade 3"},
                "note": {"copy": "u-p0001-003"},
                "subject": {"from": ["u-p0001-003"], "quote": "reads"},
            },
            {
                "$cites": ["u-p0001-002"],
                "grade": {"from": ["u-p0001-002"], "quote": "Grade 4"},
                "note": {"from": ["u-p0001-002"], "quote": "starts in May"},
            },
        ]
    }
}

# The settings `grades_pdf` runs with, which later runs of the same folder keep.
_SETTINGS: dict[str, object] = {
    "output_dir": "out",
    "pause": False,
    "schema": "schema.json",
}

# A user's schema with two arrays of texts, each item told apart by the places it
# cites.
_TEXTS_SCHEMA: dict[str, Any] = {
    "additionalProperties": False,
    "properties": {
        name: {
            "items": {
                "additionalProperties": False,
                "properties": {"text": {"type": "string", "x-verbatim": True}},
                "required": ["text"],
                "type": "object",
            },
            "type": "array",
            "x-key": "position",
        }
        for name in ("grades", "other_text")
    },
    "required": ["grades", "other_text"],
    "type": "object",
}

# A user's schema with a record type that refers to itself through ``$ref`` and a
# node with ``anyOf`` beside ``type``.
_TOPICS_SCHEMA: dict[str, Any] = {
    "$defs": {
        "topic": {
            "additionalProperties": False,
            "properties": {
                "level": {
                    "anyOf": [{"type": "integer"}, {"enum": ["first"]}],
                    "type": ["integer", "string"],
                },
                "name": {"type": "string", "x-verbatim": True},
                "subtopics": {
                    "items": {"$ref": "#/$defs/topic"},
                    "type": "array",
                    "x-key": ["name"],
                },
            },
            "required": ["name"],
            "type": "object",
        }
    },
    "additionalProperties": False,
    "properties": {
        "topics": {
            "items": {"$ref": "#/$defs/topic"},
            "type": "array",
            "x-key": ["name"],
        }
    },
    "required": ["topics"],
    "type": "object",
}


def _answer_form(request: RecordedRequest) -> dict[str, Any]:
    """Read the answer form a projector request gives the model.

    Parameters
    ----------
    request
        A projector request the stand-in received.

    Returns
    -------
    dict[str, Any]
        The answer form, from the line of JSON after the line that introduces it.
    """

    for text in request.texts:
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if line.startswith("The answer form, as one line of JSON."):
                return json.loads(lines[index + 1])
    raise AssertionError("The request holds no answer form.")


def _citations(
    record: ConflictValue | DomainObject | DomainString,
) -> list[tuple[str, list[int]]]:
    """Give the places and pages a record of ``domain.json`` cites.

    Parameters
    ----------
    record
        An object, string or conflict value of ``domain.json`` or the coverage
        report, with ``citations``.

    Returns
    -------
    list[tuple[str, list[int]]]
        Each citation's place and pages, in order.
    """

    return [(citation.place, citation.pages) for citation in record.citations]


def _issues_before_sections(
    domain: DomainFile, coverage: DomainCoverageFile
) -> list[ReviewIssue]:
    """Check the ``section_uncited`` issues ``domain.json`` ends with, and drop them.

    Parameters
    ----------
    domain
        ``domain.json``.
    coverage
        ``domain_coverage.json``, whose sections decide which issues come last.

    Returns
    -------
    list[ReviewIssue]
        The issues before them, in order.
    """

    count = len(domain.issues) - len(_uncited_sections(coverage))
    assert _section_issues(domain.issues[count:]) == _uncited_sections(coverage)
    return domain.issues[:count]


def _loaded() -> tuple[DomainFile, DomainCoverageFile]:
    """Load ``domain.json`` and the coverage report from ``out``.

    Returns
    -------
    tuple[DomainFile, DomainCoverageFile]
        ``domain.json`` and ``domain_coverage.json``.
    """

    result = pydelity.load("out")
    assert result.domain is not None
    assert result.domain_coverage is not None
    return result.domain, result.domain_coverage


def _mapping(first: str, second: str | None) -> dict[str, object]:
    """Write a mapping of the grades document's two sections to schema nodes.

    Parameters
    ----------
    first
        The JSON Pointer the table's section fills.
    second
        The JSON Pointer the notes' section fills, or ``None`` to leave the notes out
        with a reason.

    Returns
    -------
    dict[str, object]
        The mapper's answer.
    """

    return {
        "before_first_heading": None,
        "parts": [],
        "sections": [
            {"path": first, "reason": None, "unit": "u-p0000-001"},
            {
                "path": second,
                "reason": None if second else "Not needed.",
                "unit": "u-p0001-001",
            },
        ],
    }


def _projection_requests(mock: MockProviders, *, start: int = 0) -> list[str]:
    """Describe the projection requests the stand-in received.

    Parameters
    ----------
    mock
        The stand-in server.
    start
        How many of its requests to skip first.

    Returns
    -------
    list[str]
        ``projector <window>`` or ``verifier <window>`` for each request, in order.
    """

    return [
        f"{request.agent} {request.target}"
        for request in mock.requests[start:]
        if request.route == "model" and "projector" in {request.agent, request.reviews}
    ]


def _section_issues(
    issues: Sequence[ReviewIssue],
) -> list[tuple[str, object, object]]:
    """Reduce review issues to their check, section unit and places.

    Parameters
    ----------
    issues
        Issues from ``domain.json``.

    Returns
    -------
    list[tuple[str, object, object]]
        Each issue's check, the unit in its ``details`` and the places there, in
        order. An issue with no unit or places in its details gives ``None``.
    """

    return [
        (issue.check, issue.details.get("unit"), issue.details.get("places"))
        for issue in issues
    ]


def _step(place: str) -> dict[str, object]:
    """Write a step whose name quotes "Grade" from one place.

    Parameters
    ----------
    place
        The place the step cites and quotes.

    Returns
    -------
    dict[str, object]
        The step, as an answer gives it.
    """

    return {"$cites": [place], "name": {"from": [place], "quote": "Grade"}}


def _uncited_sections(
    coverage: DomainCoverageFile,
) -> list[tuple[str, str | None, list[str]]]:
    """List the ``section_uncited`` issue each coverage section should give.

    A section gets one when it lists a place for a reason other than ``left_out``.

    Parameters
    ----------
    coverage
        ``domain_coverage.json``.

    Returns
    -------
    list[tuple[str, str | None, list[str]]]
        For each such section, in order, the check, its unit and the places it lists
        that are not left out, as `_section_issues` gives them.
    """

    found = []
    for section in coverage.sections:
        places = [place.place for place in section.places if place.reason != "left_out"]
        if places:
            found.append(("section_uncited", section.unit, places))
    return found


def _window_lines(
    request: RecordedRequest,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Read the context lines and unit lines of a projector request.

    Parameters
    ----------
    request
        A projector request the stand-in received.

    Returns
    -------
    tuple[list[dict[str, Any]], list[dict[str, Any]]]
        The window's context lines and its unit lines, each line read as JSON, in
        the order the request gives them.
    """

    window = next(
        text for text in request.texts if text.startswith("Projection window")
    )
    _, context, units = window.split("one per line:\n")
    context = context.split("\nThe window's units")[0]
    return (
        [json.loads(line) for line in context.splitlines() if line != "none"],
        [json.loads(line) for line in units.splitlines() if line != "none"],
    )


def test_a_failing_answer_is_sent_back_and_kept_with_its_failures_listed(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """An answer that fails a check is sent back, and the last one is kept.

    The table's first answer names a place the document lacks and quotes a grade
    that the cell does not print, so it is sent back with both failures, and its
    second answer passes. Every answer for the notes cites a table row, which is
    outside the notes' window. The third is kept, and its failure is on the review
    list. The coverage report lists the answer sent back for its quote.
    """

    wrong = copy.deepcopy(_FIRST_ANSWER)
    wrong["value"]["grades"][1] |= {
        "$cites": ["u-p0009-009"],
        "grade": {"from": ["u-p0000-002/r1/c0"], "quote": "Grade three"},
    }
    outside = copy.deepcopy(_SECOND_ANSWER)
    outside["value"]["grades"][0]["$cites"] = ["u-p0000-002/r1"]
    del outside["value"]["grades"][0]["subject"]
    mock = grades_pdf(
        projection_answers={_FIRST: [wrong, _FIRST_ANSWER], _SECOND: outside},
        run={"advanced": {"projection": {"concurrent_requests": 1}}},
    )

    assert _projection_requests(mock) == [
        f"projector {_FIRST}",
        f"projector {_FIRST}",
        f"projector {_SECOND}",
        f"projector {_SECOND}",
        f"projector {_SECOND}",
    ]
    retry = [request for request in mock.requests if request.target == _FIRST][1]
    assert any("u-p0009-009" in text for text in retry.texts)
    assert any("Grade three" in text for text in retry.texts)
    domain, coverage = _loaded()
    issue, *sections = domain.issues
    assert _section_issues(sections) == _uncited_sections(coverage)
    assert (issue.check, issue.step, issue.details["window"]) == (
        "places",
        "projection",
        _SECOND,
    )
    assert "u-p0000-002/r1" in issue.message
    assert [
        (
            answer.target,
            answer.checks[0].attempts,
            all(check.passed for check in answer.checks),
        )
        for answer in domain.answers
    ] == [(_FIRST, 2, True), (_SECOND, 3, False)]
    (retried,) = coverage.verbatim_retries
    assert (retried.window, retried.agent, retried.attempt) == (_FIRST, "projector", 1)
    assert "Grade three" in retried.failures[0].message


def test_answers_for_one_grade_merge_and_rows_of_one_table_keep_the_answer_s_order(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Both windows' answers for a grade become one object, in the table's order.

    The table's answer lists Grade 4 before Grade 3. Both rows are in the one table,
    so they start in the same unit and keep the order the answer gives, though Grade
    3's row is printed first and the notes give Grade 3 first. Each object's ID is
    its key path, and its citations give their pages. The two subjects given for
    Grade 3 differ, so the table's is kept and the review list and the coverage
    report name both with their windows and citations. A whole text copied gets its
    plain version and translation, and part of a text gets neither. A new target
    language then changes the copies' translations with no projection request.
    """

    mock = grades_pdf(
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: _SECOND_ANSWER},
        run={"translate_to": "fr"},
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 4", "note": "starts in May", "subject": "Maths"},
            {"grade": "Grade 3", "note": "Grade 3 reads aloud.", "subject": "Reading"},
        ]
    }
    assert [(item.id, item.pointer, item.schema_path) for item in domain.objects] == [
        ("[]", "", ""),
        ('["grades",{"grade":"Grade 4"}]', "/grades/0", "/properties/grades/items"),
        ('["grades",{"grade":"Grade 3"}]', "/grades/1", "/properties/grades/items"),
    ]
    assert _citations(domain.objects[2]) == [
        ("u-p0000-002/r1", [0]),
        ("u-p0000-002/r1/c0", [0]),
        ("u-p0000-002/r1/c1", [0]),
        ("u-p0001-003", [1]),
    ]
    issue, *sections = domain.issues
    assert _section_issues(sections) == _uncited_sections(coverage)
    assert issue.check == "values_differ"
    (conflict,) = coverage.conflicts
    assert (conflict.object, conflict.pointer, conflict.property) == (
        '["grades",{"grade":"Grade 3"}]',
        "/grades/1/subject",
        "subject",
    )
    assert [
        (value.value, value.window, _citations(value)) for value in conflict.values
    ] == [
        ("Reading", _FIRST, [("u-p0000-002/r1/c1", [0])]),
        ("reads", _SECOND, [("u-p0001-003", [1])]),
    ]
    strings = {string.pointer: string for string in domain.strings}
    assert [
        (string.whole, string.plain, string.translation, _citations(string))
        for string in (strings["/grades/1/note"], strings["/grades/0/note"])
    ] == [
        (
            True,
            "Grade 3 reads aloud.",
            "[fr] Grade 3 reads aloud.",
            [("u-p0001-003", [1])],
        ),
        (False, None, None, [("u-p0001-002", [1])]),
    ]
    sent = len(mock.requests)

    changed = pydelity.run("blank.pdf", config=_SETTINGS | {"translate_to": "de"})

    assert _projection_requests(mock, start=sent) == []
    assert changed.record is not None
    assert (changed.record.steps[-1].name, changed.record.steps[-1].status) == (
        "projection",
        "completed",
    )
    assert changed.domain is not None
    assert changed.domain.value == domain.value
    strings = {string.pointer: string for string in changed.domain.strings}
    assert strings["/grades/1/note"].translation == "[de] Grade 3 reads aloud."


def test_each_unit_goes_to_its_most_specific_entry_and_the_report_says_why_it_is_left(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A unit fills its own part's node, else its box's, else its section's.

    The mapping gives the box on page 2 a node, and one unit in it the node of its
    section. It leaves out one section with a reason, gives another a path the
    schema lacks, gives the first section twice and has no entry for the cover
    before the first heading. Every placed unit sits under the first section, so
    one window is sent, each line giving its unit's node, and the run still writes
    both files. The coverage report lists each uncited unit by section, with why it
    is uncited.
    """

    Path("schema.json").write_text(json.dumps(_TEXTS_SCHEMA), encoding="utf-8")
    mapping = {
        "before_first_heading": None,
        "parts": [
            {"id": "c-p0001-c01", "path": "/properties/other_text"},
            {"id": "u-p0001-002", "path": "/properties/grades"},
        ],
        "sections": [
            {"path": "/properties/grades", "reason": None, "unit": "u-p0000-002"},
            {"path": None, "reason": "Not needed.", "unit": "u-p0001-003"},
            {"path": "/properties/missing", "reason": None, "unit": "u-p0002-001"},
            {"path": "/properties/other_text", "reason": None, "unit": "u-p0000-002"},
        ],
    }
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(text="Cover"),
                page_item(label="Heading", role="heading", text="Grades"),
                page_item(text="Grade 3 is first."),
            ),
            page_answer(
                page_item(container="b1", text="Tip: read daily."),
                page_item(container="b1", text="Grade 4 is next."),
                page_item(label="Heading", role="heading", text="Extras"),
                page_item(text="Ignore this."),
                containers=[("b1", "Body")],
            ),
            page_answer(
                page_item(label="Heading", role="heading", text="Misc"),
                page_item(text="Odd text."),
            ),
        ],
        mapping_answers=[mapping],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": None, "unit": unit}
                    for unit in ("u-p0000-002", "u-p0001-003", "u-p0002-001")
                ],
                "unmatched": [],
            }
        ],
        run={"schema": "schema.json"},
    )

    (request,) = (request for request in mock.requests if request.agent == "projector")
    assert request.target == "section:u-p0000-002"
    context, units = _window_lines(request)
    assert context == []
    assert [(line["unit"], line.get("node")) for line in units] == [
        ("u-p0000-002", "/properties/grades"),
        ("u-p0000-003", "/properties/grades"),
        ("u-p0001-001", "/properties/other_text"),
        ("u-p0001-002", "/properties/grades"),
    ]
    _, coverage = _loaded()
    assert [
        (
            section.unit,
            [
                (place.place, place.reason, place.entry_reason)
                for place in section.places
            ],
        )
        for section in coverage.sections
    ] == [
        (
            "u-p0000-002",
            [
                ("u-p0000-002", "uncited", None),
                ("u-p0000-003", "uncited", None),
                ("u-p0001-001", "uncited", None),
                ("u-p0001-002", "uncited", None),
            ],
        ),
        (
            "u-p0001-003",
            [
                ("u-p0001-003", "left_out", "Not needed."),
                ("u-p0001-004", "left_out", "Not needed."),
            ],
        ),
        (
            "u-p0002-001",
            [
                ("u-p0002-001", "unknown_path", None),
                ("u-p0002-002", "unknown_path", None),
            ],
        ),
        (None, [("u-p0000-001", "not_placed", None)]),
    ]
    places = {
        place.place: place for section in coverage.sections for place in section.places
    }
    assert (places["u-p0001-001"].window, places["u-p0001-001"].path) == (
        "section:u-p0000-002",
        "/properties/other_text",
    )
    assert (places["u-p0001-002"].window, places["u-p0001-002"].path) == (
        "section:u-p0000-002",
        "/properties/grades",
    )


def test_a_projection_that_could_pass_max_cost_needs_allowing(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Projection's requests are not sent unasked when they could pass ``max_cost``.

    A run with ``schema_only`` ends after the domain schema with no projection
    request. The next run, with a ``max_cost`` just above the folder's spend, warns,
    raises `BudgetExceededError` and sends nothing. With ``allow_over_max_cost``, it
    warns and fills both windows.
    """

    mock = grades_pdf(
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: _SECOND_ANSWER},
        run={"schema_only": True},
    )

    record = pydelity.load("out").record
    assert record is not None
    assert (record.status, record.steps[-1].name) == ("completed", "schema")
    assert _projection_requests(mock) == []
    assert not Path("out/domain.json").exists()
    max_cost = str(Decimal(record.cost.output_folder_usd) + Decimal("0.01"))
    sent = len(mock.requests)

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        pydelity.run("blank.pdf", config=_SETTINGS | {"max_cost": max_cost})

    assert len(mock.requests) == sent

    with pytest.warns(PydelityWarning, match="could go over max_cost"):
        allowed = pydelity.run(
            "blank.pdf",
            allow_over_max_cost=True,
            config=_SETTINGS | {"max_cost": max_cost},
        )

    assert sorted(_projection_requests(mock, start=sent)) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
    ]
    assert allowed.domain is not None


def test_a_refused_window_stops_the_run_and_the_next_run_asks_only_for_it(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A refusal stops projection with `ProjectionError`, keeping the other answer.

    The table's answer is saved before the notes' request is refused. The run
    writes no ``domain.json`` and is recorded as failed. The next run asks only for
    the notes and writes ``domain.json``.
    """

    mock = grades_pdf(
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: [REFUSAL, _SECOND_ANSWER]},
        run={"schema_only": True},
    )
    settings = _SETTINGS | {"advanced": {"projection": {"concurrent_requests": 1}}}
    sent = len(mock.requests)

    with pytest.raises(ProjectionError):
        pydelity.run("blank.pdf", config=settings)

    assert _projection_requests(mock, start=sent) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
    ]
    assert len(list(Path("out/projection").glob("window-*.json"))) == 1
    assert not Path("out/domain.json").exists()
    failed = pydelity.load("out").record
    assert failed is not None
    assert (failed.status, failed.steps[-1].name, failed.steps[-1].status) == (
        "failed",
        "projection",
        "failed",
    )
    sent = len(mock.requests)

    resumed = pydelity.run("blank.pdf", config=settings)

    assert _projection_requests(mock, start=sent) == [f"projector {_SECOND}"]
    assert resumed.domain is not None
    assert [answer.target for answer in resumed.domain.answers] == [_FIRST, _SECOND]


def test_windows_that_fill_nothing_are_listed_and_the_domain_is_the_root_s_empty_value(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """When no answer fills anything, ``domain.json`` holds the root's empty value.

    Every window answers with a null value, so each is listed with its units as
    citing none of them, and then each section with the places nothing cites. The
    schema needs the grades at its root, so the value is an object with no grades.
    It cites nothing and validates.
    """

    grades_pdf()

    domain, coverage = _loaded()
    assert domain.value == {"grades": []}
    assert [(item.id, _citations(item)) for item in domain.objects] == [("[]", [])]
    assert _section_issues(domain.issues[2:]) == _uncited_sections(coverage)
    assert [unit for _, unit, _ in _section_issues(domain.issues[2:])] == [
        "u-p0000-001",
        "u-p0001-001",
    ]
    assert [
        (issue.check, issue.details["window"], issue.details["places"])
        for issue in domain.issues[:2]
    ] == [
        ("window_uncited", _FIRST, ["u-p0000-001", "u-p0000-002"]),
        ("window_uncited", _SECOND, ["u-p0001-001", "u-p0001-002", "u-p0001-003"]),
    ]


def test_every_record_gets_the_empty_values_of_the_required_properties_no_answer_gave(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """The fill gives each record its missing required properties as empty values.

    The table's answer gives each grade its name alone, and the notes' window answers
    null. Each grade gets a null subject, no terms and details made of their own
    empty values, listed with no citations, and the root gets no notes. A grade's
    year is an integer, which has no empty value, so it stays missing and the review
    list names each grade that lacks it.
    """

    schema = {
        "additionalProperties": False,
        "properties": {
            "grades": {
                "items": {
                    "additionalProperties": False,
                    "properties": {
                        "details": {
                            "additionalProperties": False,
                            "properties": {
                                "room": {"type": ["string", "null"]},
                                "times": {"items": {"type": "string"}, "type": "array"},
                            },
                            "required": ["room", "times"],
                            "type": "object",
                        },
                        "grade": _COPIED,
                        "subject": {"type": ["string", "null"]},
                        "terms": {"items": {"type": "string"}, "type": "array"},
                        "year": {"type": "integer"},
                    },
                    "required": ["details", "grade", "subject", "terms", "year"],
                    "type": "object",
                },
                "type": "array",
                "x-key": ["grade"],
            },
            "notes": {"items": _COPIED, "type": "array"},
        },
        "required": ["grades", "notes"],
        "type": "object",
    }
    grades_pdf(
        projection_answers={
            _FIRST: {
                "value": {
                    "grades": [
                        {"$cites": [f"u-p0000-002/r{row}"], "grade": {"copy": cell}}
                        for row, cell in (
                            (1, "u-p0000-002/r1/c0"),
                            (2, "u-p0000-002/r2/c0"),
                        )
                    ]
                }
            }
        },
        run={"advanced": {"projection": {"check_retries": 0}}},
        schema=schema,
    )

    domain, coverage = _loaded()
    empty = {"room": None, "times": []}
    assert domain.value == {
        "grades": [
            {"details": empty, "grade": "Grade 3", "subject": None, "terms": []},
            {"details": empty, "grade": "Grade 4", "subject": None, "terms": []},
        ],
        "notes": [],
    }
    assert [(item.pointer, _citations(item)) for item in domain.objects[1:]] == [
        ("/grades/0", [("u-p0000-002/r1", [0]), ("u-p0000-002/r1/c0", [0])]),
        ("/grades/0/details", []),
        ("/grades/1", [("u-p0000-002/r2", [0]), ("u-p0000-002/r2/c0", [0])]),
        ("/grades/1/details", []),
    ]
    assert [issue.message for issue in _issues_before_sections(domain, coverage)] == [
        f"window_uncited: the answer for {_SECOND} cites no place in the window's "
        "3 units",
        'domain_invalid: at /grades/0, the object has no "year"',
        'domain_invalid: at /grades/1, the object has no "year"',
    ]


def test_lists_of_values_from_several_windows_are_combined_in_reading_order(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """Every window's strings for one list are kept once each, in reading order.

    Four sections, each a heading and a line, fill one list of copied strings. The
    first is the parent of the others, and half of ``max_output_tokens`` holds one
    section's printed characters, so each section is a window of its own. The first
    window's answer gives an empty list, and the other three each give their own
    line. Two of them also copy the first heading, which is in their context.
    The list holds the heading once and the three lines in the order printed, with
    no conflict. A heading copied from the context has no place of its own in the
    list, so it stays beside the line the same answer gave. Only the first window
    is listed, as citing none of its units.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {"lines": {"items": _COPIED, "type": "array"}},
                "required": ["lines"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    headings = [f"u-p000{page}-001" for page in range(4)]
    assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text=f"Part {page + 1}"),
                page_item(text=f"Line {page + 1}."),
            )
            for page in range(4)
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "/properties/lines", "reason": None, "unit": unit}
                    for unit in headings
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {
                        "parent": None if unit == headings[0] else headings[0],
                        "unit": unit,
                    }
                    for unit in headings
                ],
                "unmatched": [],
            }
        ],
        projection_answers={
            "section:u-p0000-001#1": {"value": {"lines": []}},
            "section:u-p0000-001#2": {
                "value": {"lines": [{"copy": "u-p0001-002"}, {"copy": "u-p0000-001"}]}
            },
            "section:u-p0000-001#3": {"value": {"lines": [{"copy": "u-p0002-002"}]}},
            "section:u-p0000-001#4": {
                "value": {"lines": [{"copy": "u-p0000-001"}, {"copy": "u-p0003-002"}]}
            },
        },
        run={
            "advanced": {"projection": {"max_output_tokens": 26}},
            "schema": "schema.json",
        },
    )

    domain, coverage = _loaded()
    assert domain.value == {"lines": ["Line 2.", "Part 1", "Line 3.", "Line 4."]}
    assert [(string.pointer, _citations(string)) for string in domain.strings] == [
        ("/lines/0", [("u-p0001-002", [1])]),
        ("/lines/1", [("u-p0000-001", [0])]),
        ("/lines/2", [("u-p0002-002", [2])]),
        ("/lines/3", [("u-p0003-002", [3])]),
    ]
    assert coverage.conflicts == []
    assert [
        (issue.check, issue.details["window"])
        for issue in _issues_before_sections(domain, coverage)
    ] == [("window_uncited", "section:u-p0000-001#1")]


def test_an_equal_value_from_two_windows_keeps_the_support_of_both_places(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A title two windows give equal keeps the support each window gives it.

    Two top-level sections, each a heading and a line, are windows of their own.
    The first window copies the heading "Part 1" as the title. The second quotes
    "Part 1" as the title from its line "Part 1 returns.". The domain holds the
    title once, with no conflict, and both places as its support. The coverage
    report lists the quoted line as partly cited, not uncited, since the quote is
    kept as support for the title.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {"title": _COPIED},
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    headings = ["u-p0000-001", "u-p0001-001"]
    assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text=f"Part {page + 1}"),
                page_item(text=line),
            )
            for page, line in enumerate(["Line 1.", "Part 1 returns."])
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "", "reason": None, "unit": unit} for unit in headings
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": unit} for unit in headings],
                "unmatched": [],
            }
        ],
        projection_answers={
            "section:u-p0000-001": {"value": {"title": {"copy": "u-p0000-001"}}},
            "section:u-p0001-001": {
                "value": {"title": {"from": ["u-p0001-002"], "quote": "Part 1"}}
            },
        },
        run={"schema": "schema.json"},
    )

    domain, coverage = _loaded()
    assert domain.value == {"title": "Part 1"}
    assert coverage.conflicts == []
    assert sorted(
        (one.pointer, one.place, one.basis, one.start, one.end)
        for one in coverage.support
    ) == [
        ("/title", "u-p0000-001", "copy", 0, 6),
        ("/title", "u-p0001-002", "quote", 0, 6),
    ]
    listed = {
        place.place: place.reason
        for section in coverage.sections
        for place in section.places
    }
    assert listed["u-p0001-002"] == "partly_cited"
    assert "u-p0000-001" not in listed


def test_items_that_cite_nothing_keep_their_place_and_one_answer_s_nulls_are_kept(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """An uncited item sorts with its neighbor, and nulls one answer repeats stay.

    The schema has grades told apart by places, a list of notes and table rows. The
    table's answer gives the grades for Grade 3, then one that cites nothing, then
    Grade 4. It gives the row ``[null, Reading, null]`` and Grade 4's row, and an
    empty list of notes. The notes' answer gives no grades or rows and the notes
    ``[Grade 4 starts in May., null, null]``. The uncited grade keeps its place
    between the others, the first row keeps its nulls on either side of "Reading",
    and the notes keep both nulls. With no retries, the uncited grade's
    ``citations`` failure stays on the review list.
    """

    nullable = {"type": ["string", "null"], "x-verbatim": True}
    schema = {
        "additionalProperties": False,
        "properties": {
            "grades": {
                "items": {
                    "additionalProperties": False,
                    "properties": {"grade": nullable},
                },
                "type": "array",
            },
            "notes": {"items": nullable, "type": "array"},
            "rows": {"items": {"items": nullable, "type": "array"}, "type": "array"},
        },
        "required": ["grades", "notes", "rows"],
        "type": "object",
    }
    first = {
        "value": {
            "grades": [
                {"$cites": ["u-p0000-002/r1"], "grade": {"copy": "u-p0000-002/r1/c0"}},
                {"grade": None},
                {"$cites": ["u-p0000-002/r2"], "grade": {"copy": "u-p0000-002/r2/c0"}},
            ],
            "notes": [],
            "rows": [
                [None, {"copy": "u-p0000-002/r1/c1"}, None],
                [{"copy": "u-p0000-002/r2/c0"}, {"copy": "u-p0000-002/r2/c1"}],
            ],
        }
    }
    second = {
        "value": {
            "grades": [],
            "notes": [{"copy": "u-p0001-002"}, None, None],
            "rows": [],
        }
    }

    grades_pdf(
        mapping_answers=[_mapping("", "")],
        projection_answers={_FIRST: first, _SECOND: second},
        run={"advanced": {"projection": {"check_retries": 0}}},
        schema=schema,
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [{"grade": "Grade 3"}, {"grade": None}, {"grade": "Grade 4"}],
        "notes": ["Grade 4 starts in May.", None, None],
        "rows": [[None, "Reading", None], ["Grade 4", "Maths"]],
    }
    assert [
        (issue.check, issue.left_because, issue.details["pointer"])
        for issue in _issues_before_sections(domain, coverage)
    ] == [("citations", "retries_ran_out", "/grades/1")]


def test_coverage_lists_a_cell_no_copy_cites_and_a_line_quoted_only_in_part(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Only copies and quotes cover a table's cells, and a line can be partly cited.

    The table's answer gives Grade 3 citing the whole table, with only its grade
    copied, and Grade 4 with both of its cells copied. The notes' answer quotes
    "Grade 4" from "Grade 4 starts in May." and copies Grade 3's note whole. The
    coverage report lists each header cell and Grade 3's subject cell as uncited,
    though the record cites the whole table, and the Grade 4 note as partly cited,
    since "starts in May" is in no value that cites it. Each section with listed
    places gets one ``section_uncited`` issue that names it.
    """

    first = {
        "value": {
            "grades": [
                {"$cites": ["u-p0000-002"], "grade": {"copy": "u-p0000-002/r1/c0"}},
                {
                    "$cites": ["u-p0000-002/r2"],
                    "grade": {"copy": "u-p0000-002/r2/c0"},
                    "subject": {"copy": "u-p0000-002/r2/c1"},
                },
            ]
        }
    }
    second = {
        "value": {
            "grades": [
                {
                    "$cites": ["u-p0001-002"],
                    "grade": {"from": ["u-p0001-002"], "quote": "Grade 4"},
                },
                {
                    "$cites": ["u-p0001-003"],
                    "grade": {"from": ["u-p0001-003"], "quote": "Grade 3"},
                    "note": {"copy": "u-p0001-003"},
                },
            ]
        }
    }

    grades_pdf(projection_answers={_FIRST: first, _SECOND: second})

    domain, coverage = _loaded()
    assert [
        (
            section.heading_path,
            [(place.place, place.reason, place.text) for place in section.places],
        )
        for section in coverage.sections
    ] == [
        (
            ["Grades"],
            [
                ("u-p0000-001", "uncited", "Grades"),
                ("u-p0000-002/r0/c0", "uncited", "Grade"),
                ("u-p0000-002/r0/c1", "uncited", "Subject"),
                ("u-p0000-002/r1/c1", "uncited", "Reading"),
            ],
        ),
        (
            ["Notes"],
            [
                ("u-p0001-001", "uncited", "Notes"),
                ("u-p0001-002", "partly_cited", "Grade 4 starts in May."),
            ],
        ),
    ]
    assert [issue.message for issue in domain.issues] == [
        "section_uncited: domain_coverage.json lists 4 places of the section "
        "'Grades' on page 1 that domain.json cites in part or not at all",
        "section_uncited: domain_coverage.json lists 2 places of the section 'Notes' "
        "on page 2 that domain.json cites in part or not at all",
    ]


def test_a_number_cited_from_a_cell_of_two_numbers_leaves_the_other_one_uncited(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """An amount of 100 cited from a cell printing "10 100" covers only "100".

    The page holds a one-cell table that prints two amounts. The answer gives the
    amount 100 and cites the cell. The digits "10" inside "100" do not count as the
    first amount, so the coverage report credits only the second amount and lists
    the cell as partly cited, with "10" missing.
    """

    schema = {
        "additionalProperties": False,
        "properties": {"amount": {"type": "integer"}, "other_text": OTHER_TEXT_SCHEMA},
        "type": "object",
    }
    cell = "u-p0000-001/r0/c0"

    assemble_pdf(
        [page_answer(page_item("table", table=table([["10 100"]], header_rows=0)))],
        projection_answers={
            "before_first_heading": {"value": {"$cites": [cell], "amount": 100}}
        },
        proposal_answers=[
            {
                "before_first_heading": {"path": "", "reason": None},
                "domain_schema": schema,
                "parts": [],
                "sections": [],
            }
        ],
    )

    domain, coverage = _loaded()
    assert domain.value == {"amount": 100}
    assert [
        (one.pointer, one.place, one.start, one.end) for one in coverage.support
    ] == [("/amount", cell, 3, 6)]
    assert [
        (gap.place, gap.reason, gap.start, gap.end)
        for section in coverage.sections
        for gap in section.places
    ] == [(cell, "partly_cited", 0, 2)]
    assert [issue.message for issue in domain.issues] == [
        "section_uncited: domain_coverage.json lists 1 place of the text before the "
        "first heading on page 1 that domain.json cites in part or not at all"
    ]


@pytest.mark.parametrize("link", ["attribution", "field state", "quote", "string"])
def test_a_mark_whose_value_lost_a_conflict_is_listed_and_supports_no_other_value(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    link: str,
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A box read for one value is not counted for a yes-or-no value beside it.

    Each of two pages prints a box for blue, ticked on the first page and empty on
    the second, and "Red" with no box. Each answer cites both lines. Only the second
    gives red, as false, and it names no mark for it. Blue names the box by an
    attribution, a checkbox field's state, a quote or the same string. The two values
    for blue differ, so the first is kept. The coverage report lists the second box as
    uncited, and nothing says that red comes from it.
    """

    field = {"field_type": "checkbox", "fillable_name": None, "options": []}
    component = "checked" if link == "field state" else "mark"
    given = link in ("attribution", "field state")
    blue = {
        "attribution": {"type": "boolean"},
        "field state": {"type": "boolean"},
        "quote": _COPIED,
        "string": {"type": "string"},
    }[link]
    schema = {
        "additionalProperties": False,
        "properties": {
            "blue": blue,
            "other_text": OTHER_TEXT_SCHEMA,
            "red": {"type": "boolean"},
        },
        "type": "object",
    }
    answers, pages, sections = {}, [], []
    for index, (mark, ticked) in enumerate((("☑", True), ("☐", False))):
        heading, box, red = (f"u-p{index:04}-{number:03}" for number in (1, 2, 3))
        printed = (
            page_item(
                "field",
                field=field | {"checked": ticked, "prompt": "Blue", "value": None},
            )
            if link == "field state"
            else page_item(text=mark)
        )
        pages.append(
            page_answer(
                page_item(label="Heading", role="heading", text=f"Page {index + 1}"),
                printed,
                page_item(text="Red"),
            )
        )
        value: dict[str, object] = {"$cites": [box, red]}
        if index:
            value["red"] = False
        value["blue"] = {
            "attribution": ticked,
            "field state": ticked,
            "quote": {"from": [box], "quote": mark},
            "string": mark,
        }[link]
        if given:
            source = (
                {"checked": ticked}
                if link == "field state"
                else {"occurrence": 0, "text": mark}
            )
            value["$supports"] = [{"place": box, "pointer": "/blue"} | source]
        answers[f"section:{heading}"] = {"value": value}
        sections.append({"path": "", "reason": None, "unit": heading})

    assemble_pdf(
        pages,
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": None, "unit": section["unit"]} for section in sections
                ],
                "unmatched": [],
            }
        ],
        projection_answers=answers,
        proposal_answers=[
            {
                "before_first_heading": None,
                "domain_schema": schema,
                "parts": [],
                "sections": sections,
            }
        ],
    )

    domain, coverage = _loaded()
    assert domain.value == {"blue": True if given else "☑", "red": False}
    assert [
        (one.pointer, one.place)
        for one in coverage.support
        if one.component == component
    ] == [("/blue", "u-p0000-002")]
    assert [
        gap.place
        for section in coverage.sections
        for gap in section.places
        if gap.component == component
    ] == ["u-p0001-002"]
    assert "values_differ" in {issue.check for issue in domain.issues}


@pytest.mark.parametrize(
    ("printed", "wrong", "right", "covered", "uncovered"),
    [
        ("3.0", 30, 3.0, (0, 3), []),
        (".50 2.0", 2.0, 0.5, (0, 3), [(4, 7)]),
        ("3,0", 30, 3.0, (0, 3), []),
    ],
    ids=["zero after the point", "no zero before the point", "decimal comma"],
)
def test_a_correction_to_a_number_printed_with_decimals_is_kept_and_cites_the_cell(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    covered: tuple[int, int],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    printed: str,
    right: float,
    table: Callable[..., dict[str, object]],
    uncovered: list[tuple[int, int]],
    wrong: float,
) -> None:
    """JSON spells a number differently from the page, and its citation still holds.

    The page holds a one-cell table. The projector gives the wrong amount, and the
    verifier corrects it to the amount printed in the cell. The saved number has no
    trailing zero, and always has a zero before its point. The first correction is
    kept, and the coverage report credits every printed character of the amount.
    Another amount in the cell stays uncited.
    """

    cell = "u-p0000-001/r0/c0"
    schema = {
        "additionalProperties": False,
        "properties": {"amount": {"type": "number"}, "other_text": OTHER_TEXT_SCHEMA},
        "type": "object",
    }

    def answer(amount: float) -> dict[str, object]:
        """Give this amount and cite the cell for it."""

        supports = [{"place": cell, "pointer": "/amount"}]
        return {"value": {"$supports": supports, "amount": amount}}

    mock, _ = assemble_pdf(
        [page_answer(page_item("table", table=table([[printed]], header_rows=0)))],
        answer_verdicts={
            "projector": [
                {
                    "corrected": answer(right),
                    "passed": False,
                    "problems": [{"description": "Another amount.", "ref": None}],
                }
            ]
        },
        projection_answers={"before_first_heading": answer(wrong)},
        proposal_answers=[
            {
                "before_first_heading": {"path": "", "reason": None},
                "domain_schema": schema,
                "parts": [],
                "sections": [],
            }
        ],
        run={"advanced": {"projection": {"verify": True}}},
    )

    assert _projection_requests(mock) == [
        "projector before_first_heading",
        "verifier before_first_heading",
    ]
    domain, coverage = _loaded()
    assert domain.value == {"amount": right}
    assert [
        (one.pointer, one.place, one.start, one.end) for one in coverage.support
    ] == [("/amount", cell, *covered)]
    assert [
        (gap.place, gap.start, gap.end)
        for section in coverage.sections
        for gap in section.places
    ] == [(cell, *gap) for gap in uncovered]


def test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Items told apart by places join only by places no other item of theirs has.

    The notes are a subsection of the grades, and half of ``max_output_tokens`` is
    below the section's printed characters, so the notes are a window of their own
    with the "Grades" heading as context. Both windows give an item for that heading
    at the node they fill. A heading of the context identifies an item, so the two
    items are one. The table's two rows each cite the "Subject" cell as their label
    as well as their own row, so they stay apart. Two items cite only the "Grade"
    cell, so neither has a place of its own: they stay apart and their IDs are
    numbered. The items follow the reading order of the units they start in. The
    table's items all start in the table, so they keep the order the answer gives,
    though the "Grade" cell is printed before the rows. The domain validates.
    """

    def item(cites: list[str], text: dict[str, object]) -> dict[str, object]:
        """Write an item of the other text that cites these places."""

        return {"$cites": cites, "text": text}

    heading = item(["u-p0000-001"], {"copy": "u-p0000-001"})
    label = "u-p0000-002/r0/c0"
    mock = grades_pdf(
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "/properties/other_text", "reason": None, "unit": unit}
                    for unit in ("u-p0000-001", "u-p0001-001")
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": None, "unit": "u-p0000-001"},
                    {"parent": "u-p0000-001", "unit": "u-p0001-001"},
                ],
                "unmatched": [],
            }
        ],
        projection_answers={
            f"{_FIRST}#1": {
                "value": {
                    "other_text": [
                        item(
                            ["u-p0000-002/r0/c1", "u-p0000-002/r1"],
                            {"copy": "u-p0000-002/r1/c1"},
                        ),
                        item(
                            ["u-p0000-002/r0/c1", "u-p0000-002/r2"],
                            {"copy": "u-p0000-002/r2/c1"},
                        ),
                        heading,
                        item([label], {"from": [label], "quote": "Gra"}),
                        item([label], {"from": [label], "quote": "de"}),
                    ]
                }
            },
            f"{_FIRST}#2": {
                "value": {
                    "other_text": [
                        item(["u-p0001-002"], {"copy": "u-p0001-002"}),
                        heading,
                    ]
                }
            },
        },
        run={"advanced": {"projection": {"max_output_tokens": 100}}},
        schema=_TEXTS_SCHEMA,
    )

    (request,) = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == f"{_FIRST}#2"
    )
    context, units = _window_lines(request)
    assert [line["unit"] for line in context] == ["u-p0000-001"]
    assert [line["unit"] for line in units] == [
        "u-p0001-001",
        "u-p0001-002",
        "u-p0001-003",
    ]
    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [],
        "other_text": [
            {"text": "Grades"},
            {"text": "Reading"},
            {"text": "Maths"},
            {"text": "Gra"},
            {"text": "de"},
            {"text": "Grade 4 starts in May."},
        ],
    }
    assert [item.id for item in domain.objects[1:]] == [
        '["other_text",{"$place":"u-p0000-001"}]',
        '["other_text",{"$place":"u-p0000-002/r1"}]',
        '["other_text",{"$place":"u-p0000-002/r2"}]',
        '["other_text",{"$n":1,"$place":"u-p0000-002/r0/c0"}]',
        '["other_text",{"$n":2,"$place":"u-p0000-002/r0/c0"}]',
        '["other_text",{"$place":"u-p0001-002"}]',
    ]
    assert _citations(domain.objects[1]) == [("u-p0000-001", [0])]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_items_follow_the_units_they_start_in_and_not_a_heading_cited_from_context(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Each array's items are sorted by the first unit of their own content.

    The table's answer gives a row before the "Grades" heading printed above it, so
    the heading's item comes first in ``domain.json``. The notes are a subsection of
    the grades, and half of ``max_output_tokens`` is below the section's printed
    characters, so the notes are a window of their own with the "Grades" heading as
    context. The notes' item of the other text cites that heading as well as its own
    line. A heading from the context does not set an item's place, so the notes'
    item comes after the table's other row, at its own line.
    """

    def item(cites: list[str], copied: str) -> dict[str, object]:
        """Write an item that cites these places and copies one."""

        return {"$cites": cites, "text": {"copy": copied}}

    grades_pdf(
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "/properties/other_text", "reason": None, "unit": unit}
                    for unit in ("u-p0000-001", "u-p0001-001")
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": None, "unit": "u-p0000-001"},
                    {"parent": "u-p0000-001", "unit": "u-p0001-001"},
                ],
                "unmatched": [],
            }
        ],
        projection_answers={
            f"{_FIRST}#1": {
                "value": {
                    "grades": [
                        item(["u-p0000-002/r2"], "u-p0000-002/r2/c1"),
                        item(["u-p0000-001"], "u-p0000-001"),
                    ],
                    "other_text": [item(["u-p0000-002/r1"], "u-p0000-002/r1/c1")],
                }
            },
            f"{_FIRST}#2": {
                "value": {
                    "other_text": [item(["u-p0000-001", "u-p0001-002"], "u-p0001-002")]
                }
            },
        },
        run={"advanced": {"projection": {"max_output_tokens": 100}}},
        schema=_TEXTS_SCHEMA,
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [{"text": "Grades"}, {"text": "Maths"}],
        "other_text": [{"text": "Reading"}, {"text": "Grade 4 starts in May."}],
    }
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_project_fills_the_schema_without_pausing_and_load_drops_a_stale_domain(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """`project` maps and fills a document-only folder, and `aproject` reuses it.

    With the pause on by default, `project` maps the outline to the user's schema
    and fills both windows in one call. `aproject` then returns the same
    ``domain.json`` with no request. Once the user's schema changes, `load` returns
    no ``domain.json`` or coverage report, since they were made from other notes.
    """

    mock = grades_pdf(
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: _SECOND_ANSWER},
        run={"document_only": True},
    )
    sent = len(mock.requests)

    domain = pydelity.project("blank.pdf", output_dir="out", schema="schema.json")

    assert sorted(
        str(request.agent)
        for request in mock.requests[sent:]
        if request.route == "model"
    ) == ["mapper", "projector", "projector"]
    assert domain is not None
    assert domain.schema_source == "user"
    assert [item.id for item in domain.objects[1:]] == [
        '["grades",{"grade":"Grade 4"}]',
        '["grades",{"grade":"Grade 3"}]',
    ]
    loaded = pydelity.load("out")
    assert loaded.domain is not None
    assert loaded.domain.fingerprint == domain.fingerprint
    sent = len(mock.requests)

    awaited = asyncio.run(
        pydelity.aproject("blank.pdf", output_dir="out", schema="schema.json")
    )

    assert len(mock.requests) == sent
    assert awaited is not None
    assert awaited.fingerprint == domain.fingerprint
    Path("schema.json").write_text(json.dumps(_TEXTS_SCHEMA), encoding="utf-8")

    pydelity.run("blank.pdf", config=_SETTINGS | {"schema_only": True})

    stale = pydelity.load("out")
    assert stale.schema_notes is not None
    assert stale.schema_notes.domain_schema == _TEXTS_SCHEMA
    assert (stale.domain, stale.domain_coverage) == (None, None)
    assert Path("out/domain.json").exists()


def test_projection_settings_reach_only_its_requests_and_a_change_asks_again(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Projection's model, effort, verifier and instructions apply to it alone.

    Its projector and verifier requests go to OpenAI with low effort and carry the
    instructions, which no other request holds, while the earlier steps use the
    default Anthropic model. New instructions ask projection again and nothing
    else, and ``overwrite`` asks it again too.
    """

    advanced = {
        "projection": {
            "effort": "low",
            "instructions": "Grades are school years.",
            "model": _OPENAI,
            "verify": True,
        }
    }
    mock = grades_pdf(
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: _SECOND_ANSWER},
        run={"advanced": advanced},
    )

    projection = [
        request
        for request in mock.requests
        if request.route == "model" and "projector" in {request.agent, request.reviews}
    ]
    assert sorted(_projection_requests(mock)) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
        f"verifier {_FIRST}",
        f"verifier {_SECOND}",
    ]
    assert {request.provider for request in projection} == {"openai"}
    assert {
        json.dumps(request.body.get("reasoning"), sort_keys=True)
        for request in projection
    } == {json.dumps({"context": "auto", "effort": "low"})}
    assert all(
        any("Grades are school years." in text for text in request.texts)
        for request in projection
    )
    others = [
        request
        for request in mock.requests
        if request.route == "model" and request not in projection
    ]
    assert {request.provider for request in others} == {"anthropic"}
    assert not any(
        "Grades are school years." in text
        for request in others
        for text in request.texts
    )
    advanced["projection"]["instructions"] = "Grades are classes."
    sent = len(mock.requests)

    pydelity.run("blank.pdf", config=_SETTINGS | {"advanced": advanced})

    asked = [request for request in mock.requests[sent:] if request.route == "model"]
    assert len(asked) == 4
    assert all("projector" in {request.agent, request.reviews} for request in asked)
    sent = len(mock.requests)

    pydelity.run(
        "blank.pdf", config=_SETTINGS | {"advanced": advanced, "overwrite": True}
    )

    assert sorted(_projection_requests(mock, start=sent)) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
        f"verifier {_FIRST}",
        f"verifier {_SECOND}",
    ]


def test_projection_asks_openai_for_its_answers_with_strict_mode_off(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """On OpenAI, projection asks for its answers with strict mode off.

    Every step runs on an OpenAI model, with projection's verifier on, and every
    request asks for a JSON-schema answer. The projector's ``WindowAnswer`` and the
    verifier's ``WindowVerifierVerdict`` have ``strict`` false, since a window
    answer's value may hold any JSON. Every other step's answer keeps strict mode on.
    """

    mock = grades_pdf(
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: _SECOND_ANSWER},
        run={"advanced": {"projection": {"verify": True}}, "model": _OPENAI},
    )

    requests = [request for request in mock.requests if request.route == "model"]
    formats: set[tuple[object, object, object]] = set()
    for request in requests:
        text = request.body["text"]
        assert isinstance(text, dict)
        output_format = text["format"]
        formats.add(
            (output_format["name"], output_format["type"], output_format["strict"])
        )
    assert {request.provider for request in requests} == {"openai"}
    assert sorted(_projection_requests(mock)) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
        f"verifier {_FIRST}",
        f"verifier {_SECOND}",
    ]
    assert formats == {
        ("BreakVerdict", "json_schema", True),
        ("MappingAnswer", "json_schema", True),
        ("OutlineAnswer", "json_schema", True),
        ("SurveyAnswer", "json_schema", True),
        ("TextOnlyPageAnswer", "json_schema", True),
        ("TextOnlyPlainAnswer", "json_schema", True),
        ("WindowAnswer", "json_schema", False),
        ("WindowVerifierVerdict", "json_schema", False),
    }


@pytest.mark.parametrize("model", [None, _OPENAI], ids=["Anthropic", "OpenAI"])
def test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged(
    grades_pdf: Callable[..., MockProviders],
    model: str | None,
) -> None:
    """A topic inside a topic through ``$ref``, and ``anyOf`` beside ``type``, work.

    The answer form in each request keeps the ``$ref`` and ``anyOf``. The nested
    answer passes every check, ``domain.json`` follows the ``$ref`` for each object's
    schema path and has no issue, and the user's schema file keeps its bytes.
    """

    def topic(place: str, **fields: object) -> dict[str, object]:
        """Write a topic whose name copies one place."""

        return {"$cites": [place], "name": {"copy": place}} | fields

    mock = grades_pdf(
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "/properties/topics", "reason": None, "unit": unit}
                    for unit in ("u-p0000-001", "u-p0001-001")
                ],
            }
        ],
        projection_answers={
            _FIRST: {
                "value": {
                    "topics": [
                        topic(
                            "u-p0000-001",
                            level=1,
                            subtopics=[
                                topic(
                                    "u-p0000-002/r1/c0",
                                    subtopics=[topic("u-p0000-002/r1/c1")],
                                )
                            ],
                        )
                    ]
                }
            },
            _SECOND: {"value": {"topics": [topic("u-p0001-001", level="first")]}},
        },
        run={"advanced": {"projection": {"model": model}}},
        schema=_TOPICS_SCHEMA,
    )
    written = Path("schema.json").read_bytes()

    requests = [request for request in mock.requests if request.agent == "projector"]
    assert {request.provider for request in requests} == {
        "openai" if model else "anthropic"
    }
    for request in requests:
        sent = "\n".join(request.texts)
        assert '"$ref": "#/$defs/topic"' in sent
        assert '"anyOf": [{"type": "integer"}, {"enum": ["first"]}]' in sent
    domain, coverage = _loaded()
    assert _section_issues(domain.issues) == _uncited_sections(coverage)
    assert domain.value == {
        "topics": [
            {
                "level": 1,
                "name": "Grades",
                "subtopics": [{"name": "Grade 3", "subtopics": [{"name": "Reading"}]}],
            },
            {"level": "first", "name": "Notes"},
        ]
    }
    assert {item.schema_path for item in domain.objects[1:]} == {"/$defs/topic"}
    assert Path("schema.json").read_bytes() == written
    assert not Path("out/schema_proposed.json").exists()


def test_a_nullable_record_with_a_wrong_value_is_resolved_and_listed_where_it_fails(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A record that may be null keeps its text and IDs when one of its values fails.

    The grade is a record or null, and its level must be one of two words. The kept
    answer gives another word. The review list names the level, in the answer and in
    ``domain.json``, and no other place in the domain. The notes' window answers
    null, so it is listed as citing none of its units. ``domain.json`` still holds
    the grade's copied text and its objects with their citations, and the coverage
    report does not list the places the grade cites.
    """

    schema = {
        "$defs": {
            "grade": {
                "additionalProperties": False,
                "properties": {
                    "level": {"enum": ["primary", "secondary"], "type": "string"},
                    "name": _COPIED,
                    "subjects": {
                        "items": {
                            "additionalProperties": False,
                            "properties": {"subject": _COPIED},
                            "required": ["subject"],
                            "type": "object",
                        },
                        "type": "array",
                        "x-key": "position",
                    },
                },
                "required": ["level", "name", "subjects"],
                "type": "object",
            }
        },
        "additionalProperties": False,
        "properties": {
            "grade": {"anyOf": [{"$ref": "#/$defs/grade"}, {"type": "null"}]}
        },
        "required": ["grade"],
        "type": "object",
    }
    grades_pdf(
        mapping_answers=[_mapping("/properties/grade", "/properties/grade")],
        projection_answers={
            _FIRST: {
                "value": {
                    "grade": {
                        "$cites": ["u-p0000-002/r1"],
                        "level": "Third",
                        "name": {"copy": "u-p0000-002/r1/c0"},
                        "subjects": [
                            {
                                "$cites": ["u-p0000-002/r1/c1"],
                                "subject": {"copy": "u-p0000-002/r1/c1"},
                            }
                        ],
                    }
                }
            }
        },
        run={"advanced": {"projection": {"check_retries": 0}}},
        schema=schema,
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "grade": {
            "level": "Third",
            "name": "Grade 3",
            "subjects": [{"subject": "Reading"}],
        }
    }
    assert [
        (item.pointer, item.schema_path, _citations(item))
        for item in domain.objects[1:]
    ] == [
        (
            "/grade",
            "/$defs/grade",
            [("u-p0000-002/r1", [0]), ("u-p0000-002/r1/c0", [0])],
        ),
        (
            "/grade/subjects/0",
            "/$defs/grade/properties/subjects/items",
            [("u-p0000-002/r1/c1", [0])],
        ),
    ]
    assert [
        (issue.check, issue.details.get("pointer", issue.details.get("window")))
        for issue in _issues_before_sections(domain, coverage)
    ] == [
        ("shape", "/grade/level"),
        ("window_uncited", _SECOND),
        ("domain_invalid", "/grade/level"),
    ]
    uncited = {place.place for section in coverage.sections for place in section.places}
    assert not uncited & {
        "u-p0000-002/r1",
        "u-p0000-002/r1/c0",
        "u-p0000-002/r1/c1",
    }


def test_items_of_two_record_kinds_from_both_windows_are_merged_in_reading_order(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """An array whose items are one of two record kinds keeps every window's items.

    The table's window gives a row and a note for the "Grades" heading, and the
    notes' window gives a note for its first line. Every item is kept, in the reading
    order of its places, with its own record kind's schema path and no conflict.
    """

    schema = {
        "$defs": {
            "note": {
                "additionalProperties": False,
                "properties": {"note": _COPIED},
                "required": ["note"],
                "type": "object",
            },
            "row": {
                "additionalProperties": False,
                "properties": {"grade": _COPIED, "subject": _COPIED},
                "required": ["grade"],
                "type": "object",
            },
        },
        "additionalProperties": False,
        "properties": {
            "entries": {
                "items": {"anyOf": [{"$ref": "#/$defs/row"}, {"$ref": "#/$defs/note"}]},
                "type": "array",
            }
        },
        "required": ["entries"],
        "type": "object",
    }
    grades_pdf(
        mapping_answers=[_mapping("/properties/entries", "/properties/entries")],
        projection_answers={
            _FIRST: {
                "value": {
                    "entries": [
                        {
                            "$cites": ["u-p0000-002/r1"],
                            "grade": {"copy": "u-p0000-002/r1/c0"},
                            "subject": {"copy": "u-p0000-002/r1/c1"},
                        },
                        {"$cites": ["u-p0000-001"], "note": {"copy": "u-p0000-001"}},
                    ]
                }
            },
            _SECOND: {
                "value": {
                    "entries": [
                        {"$cites": ["u-p0001-002"], "note": {"copy": "u-p0001-002"}}
                    ]
                }
            },
        },
        schema=schema,
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "entries": [
            {"note": "Grades"},
            {"grade": "Grade 3", "subject": "Reading"},
            {"note": "Grade 4 starts in May."},
        ]
    }
    assert [(item.id, item.schema_path) for item in domain.objects[1:]] == [
        ('["entries",{"$place":"u-p0000-001"}]', "/$defs/note"),
        ('["entries",{"$place":"u-p0000-002/r1"}]', "/$defs/row"),
        ('["entries",{"$place":"u-p0001-002"}]', "/$defs/note"),
    ]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)
    assert coverage.conflicts == []


def test_records_without_an_object_type_get_citations_and_their_copies_resolve(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A record node given only by its properties is filled like a typed one.

    The heading's node and the two kinds of note leave ``type`` out. The answer
    form asks each of them for citations, each window's first answer passes every
    check, and ``domain.json`` holds the copied text, each record with its own
    node's schema path, and no issue.
    """

    def closed(name: str) -> dict[str, Any]:
        """Write a record node with one copied field and no ``type``."""

        return {
            "additionalProperties": False,
            "properties": {name: _COPIED},
            "required": [name],
        }

    schema = {
        "additionalProperties": False,
        "properties": {
            "heading": closed("title"),
            "notes": {
                "items": {"anyOf": [closed("grade"), closed("note")], "type": "object"},
                "type": "array",
                "x-key": "position",
            },
        },
        "required": ["heading", "notes"],
        "type": "object",
    }
    mock = grades_pdf(
        mapping_answers=[_mapping("/properties/heading", "/properties/notes")],
        projection_answers={
            _FIRST: {
                "value": {
                    "heading": {
                        "$cites": ["u-p0000-001"],
                        "title": {"copy": "u-p0000-001"},
                    }
                }
            },
            _SECOND: {
                "value": {
                    "notes": [
                        {"$cites": ["u-p0001-002"], "note": {"copy": "u-p0001-002"}},
                        {
                            "$cites": ["u-p0001-003"],
                            "grade": {"from": ["u-p0001-003"], "quote": "Grade 3"},
                        },
                    ]
                }
            },
        },
        schema=schema,
    )

    request = next(request for request in mock.requests if request.agent == "projector")
    form = _answer_form(request)["properties"]
    assert [
        ("$cites" in node["properties"], node["required"][0])
        for node in (form["heading"], *form["notes"]["items"]["anyOf"])
    ] == [(True, "$cites")] * 3
    domain, coverage = _loaded()
    assert [
        (answer.target, [(check.attempts, check.passed) for check in answer.checks])
        for answer in domain.answers
    ] == [(_FIRST, [(1, True)] * 4), (_SECOND, [(1, True)] * 4)]
    assert domain.value == {
        "heading": {"title": "Grades"},
        "notes": [{"note": "Grade 4 starts in May."}, {"grade": "Grade 3"}],
    }
    assert [(item.pointer, item.schema_path) for item in domain.objects[1:]] == [
        ("/heading", "/properties/heading"),
        ("/notes/0", "/properties/notes/items/anyOf/1"),
        ("/notes/1", "/properties/notes/items/anyOf/0"),
    ]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_every_property_of_an_open_record_is_checked_and_resolved(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Each property of a record that fits two open choices is checked and read.

    The contact's first choice names the grade and its second the subject, and
    both leave other properties open. The first answer copies the subject from a
    place the document lacks, so it is sent back, and the second copies the right
    cell. The answer also gives a record under a property neither choice names.
    ``domain.json`` holds every copied text, and that record with its citations and
    no schema path.
    """

    def answer(subject: str) -> dict[str, Any]:
        """Write the contact's answer with the subject copied from one place."""

        return {
            "value": {
                "contact": {
                    "$cites": ["u-p0000-002/r1"],
                    "extra": {"$cites": ["u-p0000-002/r2"], "label": "Grade 4"},
                    "grade": {"copy": "u-p0000-002/r1/c0"},
                    "subject": {"copy": subject},
                }
            }
        }

    schema = {
        "additionalProperties": False,
        "properties": {
            "contact": {
                "anyOf": [
                    {
                        "properties": {"grade": _COPIED},
                        "required": ["grade"],
                        "type": "object",
                    },
                    {
                        "properties": {"subject": _COPIED},
                        "required": ["subject"],
                        "type": "object",
                    },
                ]
            }
        },
        "required": ["contact"],
        "type": "object",
    }
    mock = grades_pdf(
        mapping_answers=[_mapping("/properties/contact", None)],
        projection_answers={
            _FIRST: [answer("u-p0009-009"), answer("u-p0000-002/r1/c1")]
        },
        schema=schema,
    )

    assert _projection_requests(mock) == [f"projector {_FIRST}", f"projector {_FIRST}"]
    retry = [request for request in mock.requests if request.target == _FIRST][1]
    assert any("u-p0009-009" in text for text in retry.texts)
    domain, coverage = _loaded()
    assert domain.value == {
        "contact": {
            "extra": {"label": "Grade 4"},
            "grade": "Grade 3",
            "subject": "Reading",
        }
    }
    assert [
        (item.pointer, item.schema_path, _citations(item))
        for item in domain.objects[1:]
    ] == [
        (
            "/contact",
            "/properties/contact/anyOf/0",
            [
                ("u-p0000-002/r1", [0]),
                ("u-p0000-002/r1/c0", [0]),
                ("u-p0000-002/r1/c1", [0]),
            ],
        ),
        ("/contact/extra", None, [("u-p0000-002/r2", [0])]),
    ]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_a_kept_proposal_with_an_unknown_type_name_is_filled_without_an_error(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A proposed field whose type the accepted subset does not know limits nothing.

    The proposal types a grade's start as ``date``, which fails the domain schema's
    keyword check. With no retry allowed, the proposal is kept with that issue.
    Projection then fills the grade and its start from both windows, the run
    completes, and ``domain.json`` lists no issue.
    """

    proposal = {
        "before_first_heading": None,
        "domain_schema": {
            "additionalProperties": False,
            "properties": {
                "grades": {
                    "items": {
                        "additionalProperties": False,
                        "properties": {"grade": _COPIED, "starts": {"type": "date"}},
                        "required": ["grade"],
                        "type": "object",
                    },
                    "type": "array",
                    "x-key": ["grade"],
                },
                "other_text": OTHER_TEXT_SCHEMA,
            },
            "required": ["grades"],
            "type": "object",
        },
        "parts": [],
        "sections": [
            {"path": "/properties/grades", "reason": None, "unit": unit}
            for unit in ("u-p0000-001", "u-p0001-001")
        ],
    }
    grades_pdf(
        projection_answers={
            _FIRST: {
                "value": {
                    "grades": [
                        {
                            "$cites": ["u-p0000-002/r2"],
                            "grade": {"copy": "u-p0000-002/r2/c0"},
                            "starts": "May",
                        }
                    ]
                }
            },
            _SECOND: {
                "value": {
                    "grades": [
                        {
                            "$cites": ["u-p0001-002"],
                            "grade": {"from": ["u-p0001-002"], "quote": "Grade 4"},
                            "starts": "May",
                        }
                    ]
                }
            },
        },
        proposal_answers=[proposal],
        run={"advanced": {"schema": {"check_retries": 0}}, "schema": None},
    )

    result = pydelity.load("out")
    assert result.schema_notes is not None
    assert "keywords" in {issue.check for issue in result.schema_notes.issues}
    assert result.record is not None
    assert (result.record.status, result.record.steps[-1].name) == (
        "completed",
        "projection",
    )
    domain, coverage = _loaded()
    assert domain.schema_source == "proposed"
    assert domain.value == {"grades": [{"grade": "Grade 4", "starts": "May"}]}
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_a_null_from_one_window_gives_way_to_a_value_from_the_other(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A field one window leaves null and another fills keeps the filled value.

    Each grade needs a subject and a note, which may be null. The table's window
    gives each subject and a null note, and the notes' window each note and a null
    subject. Both fields keep the value given, and nothing is listed as a conflict.
    """

    nullable = {"type": ["string", "null"], "x-verbatim": True}
    schema = {
        "additionalProperties": False,
        "properties": {
            "grades": {
                "items": {
                    "additionalProperties": False,
                    "properties": {
                        "grade": _COPIED,
                        "note": nullable,
                        "subject": nullable,
                    },
                    "required": ["grade", "note", "subject"],
                    "type": "object",
                },
                "type": "array",
                "x-key": ["grade"],
            }
        },
        "required": ["grades"],
        "type": "object",
    }
    grades_pdf(
        projection_answers={
            _FIRST: {
                "value": {
                    "grades": [
                        {
                            "$cites": [f"u-p0000-002/r{row}"],
                            "grade": {"copy": f"u-p0000-002/r{row}/c0"},
                            "note": None,
                            "subject": {"copy": f"u-p0000-002/r{row}/c1"},
                        }
                        for row in (1, 2)
                    ]
                }
            },
            _SECOND: {
                "value": {
                    "grades": [
                        {
                            "$cites": ["u-p0001-003"],
                            "grade": {"from": ["u-p0001-003"], "quote": "Grade 3"},
                            "note": {"copy": "u-p0001-003"},
                            "subject": None,
                        },
                        {
                            "$cites": ["u-p0001-002"],
                            "grade": {"from": ["u-p0001-002"], "quote": "Grade 4"},
                            "note": {"from": ["u-p0001-002"], "quote": "starts in May"},
                            "subject": None,
                        },
                    ]
                }
            },
        },
        schema=schema,
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 3", "note": "Grade 3 reads aloud.", "subject": "Reading"},
            {"grade": "Grade 4", "note": "starts in May", "subject": "Maths"},
        ]
    }
    assert _section_issues(domain.issues) == _uncited_sections(coverage)
    assert coverage.conflicts == []


def test_the_reason_a_correction_could_not_be_read_is_in_the_domain_record(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A review whose correction cannot be read keeps its problem and the reason.

    The verifier fails the table's answer with a correction that holds ``NaN``. It
    gives the same correction on every retry, so the projector's answer is used. The
    window's record in ``domain.json`` holds the verifier's problem and says where
    the correction could not be read and why.
    """

    problem = {"description": "Copy the whole cell.", "ref": None}
    passing = {"corrected": None, "passed": True, "problems": []}
    unreadable = {
        "corrected": {"value": {"grades": float("nan")}},
        "passed": False,
        "problems": [problem],
    }
    grades_pdf(
        answer_verdicts={"projector": [unreadable] * 3 + [passing]},
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: _SECOND_ANSWER},
        run={"advanced": {"projection": {"concurrent_requests": 1, "verify": True}}},
    )

    domain, _ = _loaded()
    first, second = (answer.verification for answer in domain.answers)
    assert first is not None
    assert (first.attempts, first.passed, first.correction_applied) == (3, False, False)
    assert [each.model_dump() for each in first.problems] == [problem]
    (check,) = first.correction_failures
    (failure,) = check.failures
    assert failure.details == {
        "location": "corrected.value, field 1",
        "reason": "a number is not finite",
    }
    assert second is not None
    assert second.passed


def test_the_verifier_s_correction_is_kept_only_when_it_passes_every_check(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A correction that passes is kept, and one that fails is sent back, then dropped.

    The verifier corrects the table's Grade 4 subject from part of the cell to the
    whole cell, and that correction is kept. Its correction for the notes names a
    place the document lacks. The verifier is asked again and gives the same
    correction, which is dropped, so the projector's answer is used and the
    verifier's problem is on the review list.
    """

    partial = copy.deepcopy(_FIRST_ANSWER)
    partial["value"]["grades"][0]["subject"] = {
        "from": ["u-p0000-002/r2/c1"],
        "quote": "Math",
    }
    missing = copy.deepcopy(_SECOND_ANSWER)
    missing["value"]["grades"][0]["$cites"] = ["u-p0009-009"]
    mock = grades_pdf(
        answer_verdicts={
            "projector": [
                {
                    "corrected": _FIRST_ANSWER,
                    "passed": False,
                    "problems": [{"description": "Copy the whole cell.", "ref": None}],
                },
                {
                    "corrected": missing,
                    "passed": False,
                    "problems": [
                        {"description": "Grade 3's row is elsewhere.", "ref": None}
                    ],
                },
            ]
        },
        projection_answers={_FIRST: partial, _SECOND: _SECOND_ANSWER},
        run={"advanced": {"projection": {"concurrent_requests": 1, "verify": True}}},
    )

    assert _projection_requests(mock) == [
        f"projector {_FIRST}",
        f"verifier {_FIRST}",
        f"projector {_SECOND}",
        f"verifier {_SECOND}",
        f"verifier {_SECOND}",
        f"verifier {_SECOND}",
    ]
    domain, coverage = _loaded()
    assert domain.verified
    strings = {string.pointer: string for string in domain.strings}
    assert (
        strings["/grades/0/subject"].whole,
        _citations(strings["/grades/0/subject"]),
    ) == (
        True,
        [("u-p0000-002/r2/c1", [0])],
    )
    assert [
        (answer.target, answer.verification and answer.verification.correction_applied)
        for answer in domain.answers
    ] == [(_FIRST, True), (_SECOND, False)]
    problems = [
        issue
        for issue in _issues_before_sections(domain, coverage)
        if issue.check != "values_differ"
    ]
    assert [issue.message for issue in problems] == [
        "verifier: Grade 3's row is elsewhere."
    ]


def test_a_quote_may_be_a_list_marker_or_a_leading_number_with_or_without_the_rest(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """Quotes are checked against the printed lines, list markers included.

    The heading is "3.1 GRADE R" and the list under it has the entries "Reads
    aloud" marked ``•`` and "Counts to ten" marked ``3.1``. The answer quotes the
    section number ``3.1`` from the heading, the marker ``•`` alone, the first entry
    with its marker, the second entry's marker, and the second entry without its
    marker. Every quote passes, so the window is asked once. A quote equal to its
    entry once the marker is dropped is whole.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {
                    "grade": {
                        "additionalProperties": False,
                        "properties": {
                            "number": _COPIED,
                            "steps": {
                                "items": {
                                    "additionalProperties": False,
                                    "properties": {"marker": _COPIED, "text": _COPIED},
                                    "required": ["text"],
                                    "type": "object",
                                },
                                "type": "array",
                                "x-key": "position",
                            },
                        },
                        "required": ["number", "steps"],
                        "type": "object",
                    }
                },
                "required": ["grade"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )

    def quote(place: str, text: str) -> dict[str, object]:
        """Write a quote of this text from one place."""

        return {"from": [place], "quote": text}

    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text="3.1 GRADE R"),
                page_item(
                    "list",
                    entries=[
                        {"level": 0, "marker": "•", "text": "Reads aloud"},
                        {"level": 0, "marker": "3.1", "text": "Counts to ten"},
                    ],
                ),
            )
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "/properties/grade", "reason": None, "unit": "u-p0000-001"}
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": "u-p0000-001"}],
                "unmatched": [],
            }
        ],
        projection_answers={
            "section:u-p0000-001": {
                "value": {
                    "grade": {
                        "$cites": ["u-p0000-001"],
                        "number": quote("u-p0000-001", "3.1"),
                        "steps": [
                            {
                                "$cites": [entry],
                                "marker": quote(entry, marker),
                                "text": quote(entry, text),
                            }
                            for entry, marker, text in (
                                ("u-p0000-002.1", "•", "• Reads aloud"),
                                ("u-p0000-002.2", "3.1", "Counts to ten"),
                            )
                        ],
                    }
                }
            }
        },
        run={"schema": "schema.json"},
    )

    assert _projection_requests(mock) == ["projector section:u-p0000-001"]
    domain, coverage = _loaded()
    assert domain.value == {
        "grade": {
            "number": "3.1",
            "steps": [
                {"marker": "•", "text": "• Reads aloud"},
                {"marker": "3.1", "text": "Counts to ten"},
            ],
        }
    }
    assert [(string.pointer, string.whole) for string in domain.strings] == [
        ("/grade/number", False),
        ("/grade/steps/0/marker", False),
        ("/grade/steps/0/text", True),
        ("/grade/steps/1/marker", False),
        ("/grade/steps/1/text", True),
    ]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_a_crossing_answer_is_quoted_once_in_order_beside_both_option_states(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A reading's quote becomes one domain string cited by the cells it reads.

    One row prints a checked box, an answer written as "go go home" and an
    unchecked option "no" with "now" written after it. The page's reading is "go
    now home": the second "go", then "now" in the next cell, then "home". The
    projection answer quotes that reading by its table and ordinal and cites the
    two checkbox states with their marks. With the verifier on, ``domain.json``
    holds the quote once, cited by the two cells in first-use order, and both
    states as given. The coverage report credits only the quoted ranges and the two
    marks, so the unquoted first "go" and the option's own "no" leave both answer
    cells partly cited.
    """

    crossing = table([["☑", "go go home", "☐ no now"]], header_rows=0)
    crossing["readings"] = [
        {
            "pieces": [
                {"cell": 1, "occurrence": 1, "row": 0, "separator": "", "text": "go"},
                {"cell": 2, "occurrence": 0, "row": 0, "separator": " ", "text": "now"},
                {
                    "cell": 1,
                    "occurrence": 0,
                    "row": 0,
                    "separator": " ",
                    "text": "home",
                },
            ]
        }
    ]
    schema = {
        "additionalProperties": False,
        "properties": {
            "answer": {"type": ["string", "null"], "x-verbatim": True},
            "no": {"type": "boolean"},
            "other_text": OTHER_TEXT_SCHEMA,
            "yes": {"type": "boolean"},
        },
        "type": "object",
    }
    unit = "u-p0000-001"
    cells = [f"{unit}/r0/c{index}" for index in range(3)]
    answer = {
        "value": {
            "$cites": [cells[0], cells[2]],
            "$supports": [
                {"occurrence": 0, "place": cells[0], "pointer": "/yes", "text": "☑"},
                {"occurrence": 0, "place": cells[2], "pointer": "/no", "text": "☐"},
            ],
            "answer": {
                "from": cells[1:],
                "quote": "go now home",
                "reading": {"ordinal": 0, "table": unit},
            },
            "no": False,
            "yes": True,
        }
    }

    assemble_pdf(
        [page_answer(page_item("table", table=crossing))],
        projection_answers={"before_first_heading": answer},
        proposal_answers=[
            {
                "before_first_heading": {"path": "", "reason": None},
                "domain_schema": schema,
                "parts": [],
                "sections": [],
            }
        ],
        run={"advanced": {"projection": {"verify": True}}},
    )

    domain, coverage = _loaded()
    assert domain.value == {"answer": "go now home", "no": False, "yes": True}
    assert domain.verified
    (quoted,) = domain.strings
    assert [(citation.place, citation.pages) for citation in quoted.citations] == [
        (cells[1], [0]),
        (cells[2], [0]),
    ]
    assert sorted(
        (one.pointer, one.place, one.component, one.basis, one.start, one.end)
        for one in coverage.support
    ) == [
        ("/answer", cells[1], "text", "quote", 3, 5),
        ("/answer", cells[1], "text", "quote", 6, 10),
        ("/answer", cells[2], "text", "quote", 5, 8),
        ("/no", cells[2], "mark", "value", 0, 1),
        ("/yes", cells[0], "mark", "value", 0, 1),
    ]
    assert [
        (gap.place, gap.reason)
        for section in coverage.sections
        for gap in section.places
    ] == [(cells[1], "partly_cited"), (cells[2], "partly_cited")]


def test_a_checkbox_and_a_radio_button_alike_in_print_reach_each_later_model_by_type(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """Two fields with the same prompt and state keep their own types downstream.

    A page with no PDF widgets has a checkbox and a radio button, both printed as
    "Smoker" and both unchecked. With verification on, the schema proposer, the
    projector and both of their verifiers each see the two fields with the same
    prompt and false state but different types, so the models can tell them apart.
    """

    def field(field_type: str) -> dict[str, object]:
        """Write an unchecked field printed as "Smoker" with the given type."""

        return {
            "checked": False,
            "field_type": field_type,
            "fillable_name": None,
            "option_styles": None,
            "options": [],
            "prompt": "Smoker",
            "prompt_styles": None,
            "value": None,
            "value_styles": None,
        }

    schema = {
        "additionalProperties": False,
        "properties": {
            "box": {"type": "boolean"},
            "other_text": OTHER_TEXT_SCHEMA,
            "radio": {"type": "boolean"},
        },
        "type": "object",
    }
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item("field", field=field("checkbox"), label="Form item"),
                page_item("field", field=field("radio"), label="Form item"),
            )
        ],
        projection_answers={
            "before_first_heading": {
                "value": {
                    "$cites": ["u-p0000-001", "u-p0000-002"],
                    "box": False,
                    "radio": False,
                }
            }
        },
        proposal_answers=[
            {
                "before_first_heading": {"path": "", "reason": None},
                "domain_schema": schema,
                "parts": [],
                "sections": [],
            }
        ],
        run={"advanced": {"projection": {"verify": True}, "schema": {"verify": True}}},
    )

    # Each request's unit lines are JSON objects that start with the unit's ID.
    seen = {}
    for request in mock.requests:
        if request.route != "model" or request.agent in {"extractor", "surveyor"}:
            continue
        lines = [
            json.loads(line)
            for text in request.texts
            for line in text.splitlines()
            if line.startswith('{"unit": ')
        ]
        fields = [line for line in lines if line["kind"] == "field"]
        seen[(request.agent, request.reviews)] = [
            (line["unit"], line["field_type"], line["prompt"], line["checked"])
            for line in fields
        ]
    expected = [
        ("u-p0000-001", "checkbox", "Smoker", False),
        ("u-p0000-002", "radio", "Smoker", False),
    ]
    assert {key: lines for key, lines in seen.items() if lines} == {
        ("proposer", None): expected,
        ("verifier", "proposer"): expected,
        ("projector", None): expected,
        ("verifier", "projector"): expected,
    }
    domain, _ = _loaded()
    assert domain.value == {"box": False, "radio": False}


def test_a_picture_the_mapping_leaves_out_shows_in_its_cell_as_left_out_with_why(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A cell's picture that the mapping leaves out is shown as left out, not missing.

    The table sits under "Animals" and the picture placed in its cell sits under
    "Decorations", which the proposal leaves out as decoration. The only window is
    the animals section's. Its table line lists the picture in that cell as
    ``left_out`` with the proposal's reason, and the picture itself is in no window.
    """

    pictures = table([["Animal", "Picture"], ["Cat", ""]])
    page = page_answer(
        page_item(label="Heading", role="heading", text="Animals"),
        page_item("table", box=[100, 180, 900, 400], table=pictures),
        page_item(label="Heading", role="heading", text="Decorations"),
        page_item(
            "figure",
            box=[500, 300, 900, 400],
            figure={
                "cell": {"cell": 1, "row": 1, "table": "t2"},
                "description": "A cat.",
                "description_language": "en",
                "text": None,
            },
            label="Figure",
        ),
    )
    schema = {
        "additionalProperties": False,
        "properties": {"animals": {"items": _COPIED, "type": "array"}},
        "type": "object",
    }
    mock, _ = assemble_pdf(
        [page],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": None, "unit": "u-p0000-001"},
                    {"parent": None, "unit": "u-p0000-003"},
                ],
                "unmatched": [],
            }
        ],
        projection_answers={"section:u-p0000-001": {"value": {"animals": []}}},
        proposal_answers=[
            {
                "before_first_heading": None,
                "domain_schema": schema,
                "parts": [],
                "sections": [
                    {
                        "path": "/properties/animals",
                        "reason": None,
                        "unit": "u-p0000-001",
                    },
                    {"path": None, "reason": "Decoration only.", "unit": "u-p0000-003"},
                ],
            }
        ],
    )

    (request,) = (request for request in mock.requests if request.agent == "projector")
    assert request.target == "section:u-p0000-001"
    context, units = _window_lines(request)
    assert context == []
    assert [line["unit"] for line in units] == ["u-p0000-001", "u-p0000-002"]
    picture_cell = units[1]["rows"][1]["cells"][1]
    assert picture_cell["figures"] == [
        {"place": "u-p0000-004", "reason": "Decoration only.", "status": "left_out"}
    ]


def test_a_cell_naming_no_figure_is_broken_and_a_figure_two_cells_name_is_a_conflict(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """A link to nothing and a picture claimed twice are flagged, never guessed.

    The assembled table's picture cell lists its figure. Then its header cell is
    made to name a figure the document lacks, and a second cell also names the
    real figure. The evidence marks the first link ``broken`` on both sides. It
    marks the real figure's links ``conflict`` from both cells and from the figure,
    and gives the figure no table to travel with, so neither cell owns it.
    """

    _, document = assemble_pdf(
        [
            page_answer(
                page_item(
                    "table",
                    box=[100, 100, 900, 240],
                    table=table([["Animal", "Picture"], ["Cat", ""]]),
                ),
                page_item(
                    "figure",
                    box=[500, 180, 900, 240],
                    figure={
                        "cell": {"cell": 1, "row": 1, "table": "t1"},
                        "description": "A cat.",
                        "description_language": "en",
                        "text": None,
                    },
                    label="Figure",
                ),
            )
        ]
    )
    # Change the stored links: a header cell names a missing figure, and the cell
    # beside the picture names the same figure as the picture's own cell.
    data = document.model_dump(mode="json")
    (unit,) = (unit for unit in data["units"] if unit["id"] == "u-p0000-001")
    assert unit["table"]["rows"][1][1]["figures"] == ["u-p0000-002"]
    unit["table"]["rows"][0][1]["figures"] = ["u-p0000-009"]
    unit["table"]["rows"][1][0]["figures"] = ["u-p0000-002"]

    evidence = Evidence(DocumentFile.model_validate(data))

    assert evidence.figures == {
        "u-p0000-001/r0/c1": [{"place": "u-p0000-009", "status": "broken"}],
        "u-p0000-001/r1/c0": [{"place": "u-p0000-002", "status": "conflict"}],
        "u-p0000-001/r1/c1": [{"place": "u-p0000-002", "status": "conflict"}],
    }
    assert evidence.cells == {
        "u-p0000-009": [{"place": "u-p0000-001/r0/c1", "status": "broken"}],
        "u-p0000-002": [
            {"place": "u-p0000-001/r1/c0", "status": "conflict"},
            {"place": "u-p0000-001/r1/c1", "status": "conflict"},
        ],
    }
    assert evidence.owners == {}


def test_a_table_and_its_picture_share_one_window_and_a_spanning_cell_lists_it_once(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A tight window limit cuts around a table and its picture, never between them.

    A paragraph, a table, the picture placed in the table's cell that spans two
    rows, and another paragraph come before any heading. Half of
    ``max_output_tokens`` is below each paragraph's printed length, so each
    paragraph gets its own window. The table and the picture share the middle
    window, the spanning cell lists the picture once, the picture lists that one
    cell, and no other window holds the picture.
    """

    def cell(text: str, *, row_span: int = 1) -> dict[str, object]:
        """Write one table cell spanning one column."""

        return {
            "col_span": 1,
            "fill": None,
            "row_span": row_span,
            "styles": None,
            "text": text,
        }

    pictures = {
        "header_rows": 1,
        "readings": [],
        "rows": [
            [cell("Animal"), cell("Picture")],
            [cell("Cat"), cell("", row_span=2)],
            [cell("Kitten")],
        ],
    }
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(text="A long opening paragraph about animals and pets."),
                page_item("table", box=[100, 180, 900, 320], table=pictures),
                page_item(
                    "figure",
                    box=[500, 220, 900, 320],
                    figure={
                        "cell": {"cell": 1, "row": 1, "table": "t2"},
                        "description": "A cat.",
                        "description_language": "en",
                        "text": None,
                    },
                    label="Figure",
                ),
                page_item(text="A long closing paragraph about animals and pets."),
            )
        ],
        proposal_answers=[
            {
                "before_first_heading": {"path": "", "reason": None},
                "domain_schema": {
                    "additionalProperties": False,
                    "properties": {"other_text": OTHER_TEXT_SCHEMA},
                    "type": "object",
                },
                "parts": [],
                "sections": [],
            }
        ],
        run={"advanced": {"projection": {"max_output_tokens": 40}}},
    )

    windows = {}
    for request in mock.requests:
        if request.agent == "projector":
            context, units = _window_lines(request)
            windows[request.target] = (context, units)
    # Each window's unit IDs, and whether any window names the picture as context.
    assert {
        key: [line["unit"] for line in units] for key, (_, units) in windows.items()
    } == {
        "before_first_heading#1": ["u-p0000-001"],
        "before_first_heading#2": ["u-p0000-002", "u-p0000-003"],
        "before_first_heading#3": ["u-p0000-004"],
    }
    assert not any(
        line.get("unit") == "u-p0000-003"
        for context, _ in windows.values()
        for line in context
    )
    table_line, picture_line = windows["before_first_heading#2"][1]
    assert [[one["figures"] for one in row["cells"]] for row in table_line["rows"]] == [
        [[], []],
        [[], [{"place": "u-p0000-003", "status": "placed"}]],
        [[]],
    ]
    assert table_line["rows"][1]["cells"][1]["row_span"] == 2
    assert picture_line["cells"] == [{"place": "u-p0000-002/r1/c1", "status": "placed"}]


def test_a_unit_placed_inside_its_section_s_record_joins_the_section_s_window(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A part placed inside the records its section fills is sent with the section.

    The notes' section fills the grades, and its second note has its own entry for
    a grade's note. The note joins the notes' window, so only the two section windows
    are asked. Its line gives its node, and the other lines give the section's node.
    Both windows' answers merge into the two grades.
    """

    note = "/properties/grades/items/properties/note"
    mock = grades_pdf(
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [{"id": "u-p0001-003", "path": note}],
                "sections": [
                    {"path": "/properties/grades", "reason": None, "unit": unit}
                    for unit in ("u-p0000-001", "u-p0001-001")
                ],
            }
        ],
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: _SECOND_ANSWER},
    )

    assert sorted(_projection_requests(mock)) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
    ]
    (request,) = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == _SECOND
    )
    lines = [
        json.loads(line)
        for text in request.texts
        for line in text.splitlines()
        if line.startswith('{"unit": "u-p0001-')
    ]
    nodes = {line["unit"]: line.get("node") for line in lines}
    assert nodes == {
        "u-p0001-001": "/properties/grades",
        "u-p0001-002": "/properties/grades",
        "u-p0001-003": note,
    }
    domain, _ = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 4", "note": "starts in May", "subject": "Maths"},
            {"grade": "Grade 3", "note": "Grade 3 reads aloud.", "subject": "Reading"},
        ]
    }


def test_a_window_inside_keyed_records_gives_their_key_and_not_their_required_fields(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A window that fills a field of keyed records names its record by its key.

    Two sections are each one grade, keyed by its name, and the note printed between
    them fills a grade's note. The note's window holds its own section and no
    context. Its first answer leaves out the grade's name, so it is sent back
    naming the key field. Its second answer quotes the name from the note and gives
    no subject, which the schema requires but a window need not give. The note joins
    Grade 4, and the domain validates.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {
                    "grades": {
                        "items": {
                            "additionalProperties": False,
                            "properties": {
                                "grade": _COPIED,
                                "note": _COPIED,
                                "subject": _COPIED,
                            },
                            "required": ["grade", "subject"],
                            "type": "object",
                        },
                        "type": "array",
                        "x-key": ["grade"],
                    }
                },
                "required": ["grades"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    grade = "/properties/grades/items"

    def record(heading: str, text: str) -> dict[str, object]:
        """Write an answer that gives one grade from its heading and its subject."""

        return {
            "value": {
                "grades": [
                    {
                        "$cites": [heading, text],
                        "grade": {"copy": heading},
                        "subject": {"copy": text},
                    }
                ]
            }
        }

    note: dict[str, Any] = {"$cites": ["u-p0001-002"], "note": {"copy": "u-p0001-002"}}
    named = note | {"grade": {"from": ["u-p0001-002"], "quote": "Grade 4"}}
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text=heading),
                page_item(text=text),
            )
            for heading, text in (
                ("Grade 3", "Reading"),
                ("Note", "Grade 4 starts in May."),
                ("Grade 4", "Maths"),
            )
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": path, "reason": None, "unit": unit}
                    for unit, path in (
                        ("u-p0000-001", grade),
                        ("u-p0001-001", f"{grade}/properties/note"),
                        ("u-p0002-001", grade),
                    )
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": None, "unit": f"u-p000{page}-001"} for page in range(3)
                ],
                "unmatched": [],
            }
        ],
        projection_answers={
            "section:u-p0000-001": record("u-p0000-001", "u-p0000-002"),
            "section:u-p0001-001": [
                {"value": {"grades": [note]}},
                {"value": {"grades": [named]}},
            ],
            "section:u-p0002-001": record("u-p0002-001", "u-p0002-002"),
        },
        run={"schema": "schema.json"},
    )

    assert sorted(_projection_requests(mock)) == [
        "projector section:u-p0000-001",
        "projector section:u-p0001-001",
        "projector section:u-p0001-001",
        "projector section:u-p0002-001",
    ]
    first, second = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == "section:u-p0001-001"
    )
    context, units = _window_lines(first)
    assert context == []
    assert [line["unit"] for line in units] == ["u-p0001-001", "u-p0001-002"]
    sent_back = [text for text in second.texts if "shape: at" in text]
    assert len(sent_back) == 1
    assert 'shape: at /grades/0, the object has no "grade"' in sent_back[0]
    assert '"subject"' not in sent_back[0]
    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 3", "subject": "Reading"},
            {"grade": "Grade 4", "note": "Grade 4 starts in May.", "subject": "Maths"},
        ]
    }
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_a_record_under_any_of_is_labeled_with_the_kind_whose_required_fields_it_has(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Each object gets the schema path of the kind it fits with its required fields.

    The entries are headings, which have a text and a level and need both, or
    paragraphs, which have a text. A paragraph's properties fit both kinds, but it
    has only the paragraph's required fields. Each window gives a heading and a
    paragraph. ``domain.json`` labels every heading and every paragraph with its own
    kind and lists no issue.
    """

    schema = {
        "$defs": {
            "heading": {
                "additionalProperties": False,
                "properties": {"level": {"type": "integer"}, "text": _COPIED},
                "required": ["level", "text"],
                "type": "object",
            },
            "paragraph": {
                "additionalProperties": False,
                "properties": {"text": _COPIED},
                "required": ["text"],
                "type": "object",
            },
        },
        "additionalProperties": False,
        "properties": {
            "entries": {
                "items": {
                    "anyOf": [
                        {"$ref": "#/$defs/heading"},
                        {"$ref": "#/$defs/paragraph"},
                    ]
                },
                "type": "array",
            }
        },
        "required": ["entries"],
        "type": "object",
    }

    def entries(heading: str, paragraph: str) -> dict[str, object]:
        """Write an answer that gives a heading of level 1 and a paragraph."""

        return {
            "value": {
                "entries": [
                    {"$cites": [heading], "level": 1, "text": {"copy": heading}},
                    {"$cites": [paragraph], "text": {"copy": paragraph}},
                ]
            }
        }

    grades_pdf(
        mapping_answers=[_mapping("/properties/entries", "/properties/entries")],
        projection_answers={
            _FIRST: entries("u-p0000-001", "u-p0000-002/r1/c0"),
            _SECOND: entries("u-p0001-001", "u-p0001-002"),
        },
        schema=schema,
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "entries": [
            {"level": 1, "text": "Grades"},
            {"text": "Grade 3"},
            {"level": 1, "text": "Notes"},
            {"text": "Grade 4 starts in May."},
        ]
    }
    assert [(item.pointer, item.schema_path) for item in domain.objects[1:]] == [
        ("/entries/0", "/$defs/heading"),
        ("/entries/1", "/$defs/paragraph"),
        ("/entries/2", "/$defs/heading"),
        ("/entries/3", "/$defs/paragraph"),
    ]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_steps_of_a_record_whose_kinds_key_them_differently_are_told_apart_by_places(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Two steps with one name stay two items when the answer does not say the kind.

    The plan gives a title and steps only, so it fits a lesson, which keys its steps
    by name, and an activity, which keys them by position. Its two steps are both
    named "Grade", from different rows. They stay two items, each with its own place
    as its ID, and nothing conflicts.
    """

    grades_pdf(
        mapping_answers=[_mapping("/properties/plan", None)],
        projection_answers={
            _FIRST: {
                "value": {
                    "plan": {
                        "$cites": ["u-p0000-001"],
                        "steps": [_step("u-p0000-002/r1"), _step("u-p0000-002/r2")],
                        "title": {"copy": "u-p0000-001"},
                    }
                }
            }
        },
        schema=_PLAN_SCHEMA,
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "plan": {"steps": [{"name": "Grade"}, {"name": "Grade"}], "title": "Grades"}
    }
    assert [item.id for item in domain.objects[2:]] == [
        '["plan","steps",{"$place":"u-p0000-002/r1"}]',
        '["plan","steps",{"$place":"u-p0000-002/r2"}]',
    ]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)
    assert coverage.conflicts == []


def test_steps_keyed_by_name_in_one_window_and_by_position_in_another_are_kept_apart(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A lesson's steps and an activity's steps for one plan are told apart by places.

    The table's window gives the plan as a lesson, with its level and one step named
    "Grade". The notes' window gives it as an activity, with its minutes and two
    steps named "Grade" from its two lines. The two answers key the steps
    differently, so the lesson's step, kept first, and the activity's steps are
    three items with place IDs, in reading order. The plan holds a level and
    minutes, which no kind allows together, so it is listed as invalid.
    """

    grades_pdf(
        mapping_answers=[_mapping("/properties/plan", "/properties/plan")],
        projection_answers={
            _FIRST: {
                "value": {
                    "plan": {
                        "$cites": ["u-p0000-001"],
                        "level": 1,
                        "steps": [_step("u-p0000-002/r1")],
                        "title": {"copy": "u-p0000-001"},
                    }
                }
            },
            _SECOND: {
                "value": {
                    "plan": {
                        "$cites": ["u-p0001-001"],
                        "minutes": 30,
                        "steps": [_step("u-p0001-002"), _step("u-p0001-003")],
                    }
                }
            },
        },
        schema=_PLAN_SCHEMA,
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "plan": {
            "level": 1,
            "minutes": 30,
            "steps": [{"name": "Grade"}, {"name": "Grade"}, {"name": "Grade"}],
            "title": "Grades",
        }
    }
    assert [item.id for item in domain.objects[2:]] == [
        '["plan","steps",{"$place":"u-p0000-002/r1"}]',
        '["plan","steps",{"$place":"u-p0001-002"}]',
        '["plan","steps",{"$place":"u-p0001-003"}]',
    ]
    assert [
        (issue.check, issue.details["pointer"])
        for issue in _issues_before_sections(domain, coverage)
    ] == [("domain_invalid", "/plan")]
    assert coverage.conflicts == []


def test_records_one_answer_gives_with_one_key_stay_two_and_a_later_one_joins_the_first(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Two grades the table's answer gives with one key are two objects.

    The table's answer gives each row as a grade whose key quotes "Grade" from the
    row's first cell. The model gave them apart, so they stay two objects, each with
    its own subject and citations, told apart in their IDs by ``$n``, and no
    conflict compares their subjects. The notes' answer gives a grade with the same
    key and a note, which joins the first of the two.
    """

    def grade(row: str) -> dict[str, object]:
        """Write a grade from a table row, its key quoted from the row's first cell."""

        return {
            "$cites": [f"u-p0000-002/{row}"],
            "grade": {"from": [f"u-p0000-002/{row}/c0"], "quote": "Grade"},
            "subject": {"copy": f"u-p0000-002/{row}/c1"},
        }

    grades_pdf(
        projection_answers={
            _FIRST: {"value": {"grades": [grade("r1"), grade("r2")]}},
            _SECOND: {
                "value": {
                    "grades": [
                        {
                            "$cites": ["u-p0001-003"],
                            "grade": {"from": ["u-p0001-003"], "quote": "Grade"},
                            "note": {"copy": "u-p0001-003"},
                        }
                    ]
                }
            },
        }
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade", "note": "Grade 3 reads aloud.", "subject": "Reading"},
            {"grade": "Grade", "subject": "Maths"},
        ]
    }
    assert [item.id for item in domain.objects[1:]] == [
        '["grades",{"$n":1,"grade":"Grade"}]',
        '["grades",{"$n":2,"grade":"Grade"}]',
    ]
    assert [_citations(item) for item in domain.objects[1:]] == [
        [
            ("u-p0000-002/r1", [0]),
            ("u-p0000-002/r1/c0", [0]),
            ("u-p0000-002/r1/c1", [0]),
            ("u-p0001-003", [1]),
        ],
        [
            ("u-p0000-002/r2", [0]),
            ("u-p0000-002/r2/c0", [0]),
            ("u-p0000-002/r2/c1", [0]),
        ],
    ]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)
    assert coverage.conflicts == []


def test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A grade that holds the notes' window cites a place, as its array has no key.

    The grade's node gives its properties and no ``type``, so the grades need no
    ``x-key`` and are told apart by places. The notes' section fills a grade's note,
    and its answers give nothing else of the grade. Its first answer gives the grade
    with its note and no citation, so it is sent back naming the ``citations`` check.
    The second answer cites the note's line, which is one of the window's units and
    not the heading of a grade. Every place the grade cites is then in the window, so
    no other window completes it, and lacking its required ``grade`` is a new
    ``shape`` failure that sends it back. The third answer gives the same grade
    again, so it is kept with a retry left, and its ``shape`` failure, which is not
    strict, is marked as kept by the model on the review list. The note's grade
    stays a grade of its own, and the review list also names the grade it lacks.
    """

    schema = {
        "additionalProperties": False,
        "properties": {
            "grades": {
                "items": {
                    "additionalProperties": False,
                    "properties": {"grade": _COPIED, "note": _COPIED},
                    "required": ["grade"],
                },
                "type": "array",
            }
        },
        "required": ["grades"],
        "type": "object",
    }
    grade = {"note": {"copy": "u-p0001-002"}}
    mock = grades_pdf(
        mapping_answers=[
            _mapping("/properties/grades", "/properties/grades/items/properties/note")
        ],
        projection_answers={
            _FIRST: {
                "value": {
                    "grades": [
                        {
                            "$cites": ["u-p0000-002/r1"],
                            "grade": {"copy": "u-p0000-002/r1/c0"},
                        }
                    ]
                }
            },
            _SECOND: [
                {"value": {"grades": [grade]}},
                {"value": {"grades": [{"$cites": ["u-p0001-002"]} | grade]}},
                {"value": {"grades": [{"$cites": ["u-p0001-002"]} | grade]}},
            ],
        },
        run={"advanced": {"projection": {"check_retries": 3}}},
        schema=schema,
    )

    first, second, third = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == _SECOND
    )
    missing = 'shape: at /grades/0, the object has no "grade"'
    assert not any("citations:" in text for text in first.texts)
    assert any("citations: at /grades/0" in text for text in second.texts)
    assert not any(missing in text for text in second.texts)
    assert any(missing in text for text in third.texts)
    domain, coverage = _loaded()
    assert [
        (
            answer.target,
            answer.checks[0].attempts,
            [check.passed for check in answer.checks],
        )
        for answer in domain.answers
    ] == [(_FIRST, 1, [True] * 4), (_SECOND, 3, [False, True, True, True])]
    (failure,) = domain.answers[1].checks[0].failures
    assert (failure.strict, failure.left_because) == (False, "model_kept")
    assert domain.value == {
        "grades": [{"grade": "Grade 3"}, {"note": "Grade 4 starts in May."}]
    }
    assert [
        (issue.check, issue.left_because, issue.message)
        for issue in _issues_before_sections(domain, coverage)
    ] == [
        ("shape", "model_kept", failure.message),
        (
            "domain_invalid",
            None,
            'domain_invalid: at /grades/1, the object has no "grade"',
        ),
    ]
    assert failure.message.startswith(missing)


def test_furniture_placed_by_its_own_entry_is_sent_once_and_is_context_on_its_pages(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A gazette's header and masthead fill its issue, and its footers are context.

    The header is printed on both pages and the masthead on the first. Each has its
    own entry at the issue, so the first header and the masthead are sent in one
    window as page furniture, which sits under no heading. The second header has the
    first one's text, so it is not sent. The footers have no entry of their own and
    are not sent. Each window's context gives the page furniture on its pages that
    is not one of its units. The furniture's window comes first, as furniture sorts
    at the start of its page. No page furniture is in the coverage report.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {
                    "issue": {
                        "additionalProperties": False,
                        "properties": {"header": _COPIED, "masthead": _COPIED},
                        "type": "object",
                    },
                    "notices": {"items": _COPIED, "type": "array"},
                },
                "required": ["issue", "notices"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )

    def furniture(text: str) -> dict[str, object]:
        """Write a unit of page furniture."""

        return page_item(label="Page furniture", role="artifact", text=text)

    mock, _ = assemble_pdf(
        [
            page_answer(
                furniture("Official Gazette"),
                furniture("No. 9, 1 May"),
                page_item(label="Heading", role="heading", text="Notices"),
                page_item(text="Notice one."),
                furniture("Page 1"),
            ),
            page_answer(
                furniture("Official  Gazette"),
                page_item(text="Notice two."),
                furniture("Page 2"),
            ),
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [
                    {"id": unit, "path": "/properties/issue"}
                    for unit in ("u-p0000-001", "u-p0000-002", "u-p0001-001")
                ],
                "sections": [
                    {
                        "path": "/properties/notices",
                        "reason": None,
                        "unit": "u-p0000-003",
                    }
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": "u-p0000-003"}],
                "unmatched": [],
            }
        ],
        projection_answers={
            "before_first_heading": {
                "value": {
                    "issue": {
                        "$cites": ["u-p0000-001", "u-p0000-002"],
                        "header": {"copy": "u-p0000-001"},
                        "masthead": {"copy": "u-p0000-002"},
                    }
                }
            },
            "section:u-p0000-003": {
                "value": {"notices": [{"copy": "u-p0001-002"}, {"copy": "u-p0000-004"}]}
            },
        },
        run={"schema": "schema.json"},
    )

    assert sorted(_projection_requests(mock)) == [
        "projector before_first_heading",
        "projector section:u-p0000-003",
    ]
    lines = {
        request.target: _window_lines(request)
        for request in mock.requests
        if request.agent == "projector"
    }
    context, units = lines["before_first_heading"]
    assert [(line["unit"], line["role"]) for line in units] == [
        ("u-p0000-001", "artifact"),
        ("u-p0000-002", "artifact"),
    ]
    assert [line["unit"] for line in context] == ["u-p0000-005"]
    context, units = lines["section:u-p0000-003"]
    assert [line["unit"] for line in units] == [
        "u-p0000-003",
        "u-p0000-004",
        "u-p0001-002",
    ]
    assert [(line["unit"], line["role"]) for line in context] == [
        ("u-p0000-001", "artifact"),
        ("u-p0000-002", "artifact"),
        ("u-p0000-005", "artifact"),
        ("u-p0001-001", "artifact"),
        ("u-p0001-003", "artifact"),
    ]
    domain, coverage = _loaded()
    assert [answer.target for answer in domain.answers] == [
        "before_first_heading",
        "section:u-p0000-003",
    ]
    assert domain.value == {
        "issue": {"header": "Official Gazette", "masthead": "No. 9, 1 May"},
        "notices": ["Notice one.", "Notice two."],
    }
    strings = {string.pointer: string for string in domain.strings}
    assert _citations(strings["/issue/header"]) == [("u-p0000-001", [0])]
    assert _section_issues(domain.issues) == _uncited_sections(coverage)
    assert [
        place.place for section in coverage.sections for place in section.places
    ] == ["u-p0000-003"]


def test_a_value_copied_from_a_page_tab_cites_it_and_records_citing_a_tab_stay_apart(
    lessons_pdf: Callable[..., MockProviders],
) -> None:
    """A lesson's week comes from its page tab, and a tab joins no two lessons.

    The first lesson's window copies the week from the page tab in its context. The
    copy passes every check and cites the tab with its page. The contents' window
    and the second lesson's window are both on the second page, and each gives a
    lesson citing that page's tab and copying the week from it. Page furniture never
    identifies a record, so the two lessons stay apart, in reading order, and the
    review list names the title the contents' lesson lacks.
    """

    def lesson(cites: list[str], week: str, **fields: object) -> dict[str, Any]:
        """Write an answer that gives one lesson with its week."""

        return {
            "value": {"lessons": [{"$cites": cites, "week": {"copy": week}} | fields]}
        }

    def activity(heading: str, text: str) -> dict[str, object]:
        """Write an activity that cites its heading and its text."""

        return {"$cites": [heading, text], "name": {"copy": heading}}

    mock = lessons_pdf(
        projection_answers={
            "section:u-p0000-002": lesson(
                ["u-p0000-002", "u-p0000-001"],
                "u-p0000-001",
                activities=[activity("u-p0000-003", "u-p0000-004")],
                title={"copy": "u-p0000-002"},
            ),
            "section:u-p0001-002": lesson(
                ["u-p0001-001"], "u-p0001-001", contents=[{"copy": "u-p0001-003"}]
            ),
            "section:u-p0001-004": lesson(
                ["u-p0001-004", "u-p0001-001"],
                "u-p0001-001",
                activities=[
                    activity("u-p0001-005", "u-p0001-006"),
                    activity("u-p0001-007", "u-p0001-008"),
                ],
                title={"copy": "u-p0001-004"},
            ),
        }
    )

    assert sorted(_projection_requests(mock)) == [
        "projector section:u-p0000-002",
        "projector section:u-p0001-002",
        "projector section:u-p0001-004",
    ]
    domain, coverage = _loaded()
    assert all(
        all(check.passed for check in answer.checks) for answer in domain.answers
    )
    assert domain.value == {
        "lessons": [
            {
                "activities": [{"name": "Activity A"}],
                "title": "Lesson 1",
                "week": "Week 1",
            },
            {"contents": ["Contents: reading and writing."], "week": "Week 2"},
            {
                "activities": [{"name": "Activity B"}, {"name": "Activity C"}],
                "title": "Lesson 2",
                "week": "Week 2",
            },
        ]
    }
    strings = {string.pointer: string for string in domain.strings}
    assert _citations(strings["/lessons/0/week"]) == [("u-p0000-001", [0])]
    assert _citations(strings["/lessons/1/week"]) == [("u-p0001-001", [1])]
    assert [issue.message for issue in _issues_before_sections(domain, coverage)] == [
        'domain_invalid: at /lessons/1, the object has no "title"'
    ]


def test_a_figure_s_line_gives_its_description_and_an_answer_may_leave_it_out(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A figure's line gives its description, and an answer may still leave it out.

    The figure's line gives its description. The answer gives the activity's
    illustration with only its citation. The illustrations are told apart by places,
    and every place the illustration cites is in the window, so no other window
    completes it. Lacking its required description is a ``shape`` failure that
    sends the answer back. The model gives the same answer again, so it is kept with
    retries left, and its ``shape`` failure, which is not strict, is marked as kept
    by the model. The caption, which may be null, is filled with null, and the review
    list names the description no answer gave.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {
                    "activities": {
                        "items": {
                            "additionalProperties": False,
                            "properties": {
                                "illustrations": {
                                    "items": {
                                        "additionalProperties": False,
                                        "properties": {
                                            "caption": {"type": ["string", "null"]},
                                            "description": {"type": "string"},
                                        },
                                        "required": ["caption", "description"],
                                        "type": "object",
                                    },
                                    "type": "array",
                                    "x-key": "position",
                                },
                                "name": _COPIED,
                            },
                            "type": "object",
                        },
                        "type": "array",
                        "x-key": "position",
                    }
                },
                "required": ["activities"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    description = "A child reads a book aloud."

    def answer(illustration: dict[str, object]) -> dict[str, object]:
        """Write an answer that gives the activity with one illustration."""

        return {
            "value": {
                "activities": [
                    {
                        "$cites": ["u-p0000-001"],
                        "illustrations": [{"$cites": ["u-p0000-002"]} | illustration],
                        "name": {"copy": "u-p0000-001"},
                    }
                ]
            }
        }

    window = "section:u-p0000-001"
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text="Activity A"),
                page_item(
                    "figure",
                    figure={
                        "cell": None,
                        "description": description,
                        "description_language": "en",
                        "text": None,
                    },
                    label="Figure",
                ),
            )
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {
                        "path": "/properties/activities",
                        "reason": None,
                        "unit": "u-p0000-001",
                    }
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": "u-p0000-001"}],
                "unmatched": [],
            }
        ],
        projection_answers={window: answer({})},
        run={"schema": "schema.json"},
    )

    request, again = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == window
    )
    _, units = _window_lines(request)
    assert [(line["unit"], line.get("description")) for line in units] == [
        ("u-p0000-001", None),
        ("u-p0000-002", description),
    ]
    missing = 'shape: at /activities/0/illustrations/0, the object has no "description"'
    assert not any(missing in text for text in request.texts)
    assert any(missing in text for text in again.texts)
    domain, coverage = _loaded()
    (kept,) = domain.answers
    assert [(check.passed, check.attempts) for check in kept.checks] == [
        (False, 2),
        (True, 2),
        (True, 2),
        (True, 2),
    ]
    (failure,) = kept.checks[0].failures
    assert failure.message.startswith(missing)
    assert (failure.strict, failure.left_because) == (False, "model_kept")
    assert domain.value == {
        "activities": [{"illustrations": [{"caption": None}], "name": "Activity A"}]
    }
    assert [
        (issue.check, issue.left_because, issue.message)
        for issue in _issues_before_sections(domain, coverage)
    ] == [
        ("shape", "model_kept", failure.message),
        (
            "domain_invalid",
            None,
            "domain_invalid: at /activities/0/illustrations/0, the object has no "
            '"description"',
        ),
    ]


def test_a_value_at_another_node_than_its_unit_s_is_kept_where_the_answer_puts_it(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """The notes' window may give a grade's subject, though it fills a grade's note.

    The notes' section fills a grade's note, and the answer also gives the grade's
    subject, quoted from a line of the notes. Content at another node than its
    unit's is not sent back, so the notes' window is asked once. The subject joins
    Grade 3, whose table row gives another, so the table's is kept and the review
    list names both.
    """

    grade: dict[str, Any] = {
        "$cites": ["u-p0001-003"],
        "grade": {"from": ["u-p0001-003"], "quote": "Grade 3"},
        "note": {"copy": "u-p0001-003"},
        "subject": {"from": ["u-p0001-003"], "quote": "reads"},
    }
    mock = grades_pdf(
        mapping_answers=[
            _mapping("/properties/grades", "/properties/grades/items/properties/note")
        ],
        projection_answers={
            _FIRST: _FIRST_ANSWER,
            _SECOND: {"value": {"grades": [grade]}},
        },
    )

    assert sorted(_projection_requests(mock)) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
    ]
    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 4", "subject": "Maths"},
            {"grade": "Grade 3", "note": "Grade 3 reads aloud.", "subject": "Reading"},
        ]
    }
    (conflict,) = coverage.conflicts
    assert conflict.pointer == "/grades/1/subject"
    assert [(value.value, value.window) for value in conflict.values] == [
        ("Reading", _FIRST),
        ("reads", _SECOND),
    ]
    assert [issue.check for issue in _issues_before_sections(domain, coverage)] == [
        "values_differ"
    ]


def test_a_heading_copied_into_each_record_holding_its_list_passes_and_cites_it(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Each grade takes the notes' heading in its own field, and the root's title too.

    The notes' section fills a note, and the schema gives each grade a list of notes
    and a field for the heading printed above them. The root has a list of notes and
    a title too. The answer gives each grade its note and copies the heading into
    each grade's field and into the root's title. Every check passes, so the answer
    is not sent back, and each grade and the root hold the heading, cited on its
    page.
    """

    notes = {"items": {"$ref": "#/$defs/note"}, "type": "array"}
    schema = {
        "$defs": {"note": _COPIED},
        "additionalProperties": False,
        "properties": {
            "grades": {
                "items": {
                    "additionalProperties": False,
                    "properties": {
                        "grade": _COPIED,
                        "notes": notes,
                        "notes_heading": _COPIED,
                        "subject": _COPIED,
                    },
                    "required": ["grade"],
                    "type": "object",
                },
                "type": "array",
                "x-key": ["grade"],
            },
            "notes": notes,
            "title": _COPIED,
        },
        "required": ["grades"],
        "type": "object",
    }
    grades = [
        {
            "$cites": [place],
            "grade": {"from": [place], "quote": name},
            "notes": [{"copy": place}],
            "notes_heading": {"copy": "u-p0001-001"},
        }
        for name, place in (("Grade 4", "u-p0001-002"), ("Grade 3", "u-p0001-003"))
    ]
    mock = grades_pdf(
        mapping_answers=[_mapping("/properties/grades", "/$defs/note")],
        projection_answers={
            _FIRST: _FIRST_ANSWER,
            _SECOND: {"value": {"grades": grades, "title": {"copy": "u-p0001-001"}}},
        },
        schema=schema,
    )

    assert sorted(_projection_requests(mock)) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
    ]
    domain, coverage = _loaded()
    assert all(
        all(check.passed for check in answer.checks) for answer in domain.answers
    )
    assert domain.value == {
        "grades": [
            {
                "grade": "Grade 4",
                "notes": ["Grade 4 starts in May."],
                "notes_heading": "Notes",
                "subject": "Maths",
            },
            {
                "grade": "Grade 3",
                "notes": ["Grade 3 reads aloud."],
                "notes_heading": "Notes",
                "subject": "Reading",
            },
        ],
        "title": "Notes",
    }
    strings = {string.pointer: string for string in domain.strings}
    assert [
        _citations(strings[pointer])
        for pointer in ("/grades/0/notes_heading", "/grades/1/notes_heading", "/title")
    ] == [[("u-p0001-001", [1])]] * 3
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_a_record_cut_into_two_windows_is_one_record_and_neither_is_sent_back(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """An activity cut into two windows is one activity, and no window is sent back.

    With half of ``max_output_tokens`` at 40 printed characters, the activity's
    heading and first text are one window and its second text another. Each gives
    the activity without the minutes the schema requires, and the second also
    without its name. Another window gives the rest of the record, so neither is
    sent back. The second window's activity cites the heading from its context,
    which the first window holds, so the two are one activity. The review list names
    the minutes no answer gave.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {
                    "activities": {
                        "items": {
                            "additionalProperties": False,
                            "properties": {
                                "minutes": {"type": "integer"},
                                "name": _COPIED,
                                "texts": {"items": _COPIED, "type": "array"},
                            },
                            "required": ["minutes", "name"],
                            "type": "object",
                        },
                        "type": "array",
                        "x-key": "position",
                    }
                },
                "required": ["activities"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text="Activity"),
                page_item(text="First part of the activity."),
                page_item(text="Second part."),
            )
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {
                        "path": "/properties/activities",
                        "reason": None,
                        "unit": "u-p0000-001",
                    }
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": "u-p0000-001"}],
                "unmatched": [],
            }
        ],
        projection_answers={
            "section:u-p0000-001#1": {
                "value": {
                    "activities": [
                        {
                            "$cites": ["u-p0000-001", "u-p0000-002"],
                            "name": {"copy": "u-p0000-001"},
                            "texts": [{"copy": "u-p0000-002"}],
                        }
                    ]
                }
            },
            "section:u-p0000-001#2": {
                "value": {
                    "activities": [
                        {
                            "$cites": ["u-p0000-001", "u-p0000-003"],
                            "texts": [{"copy": "u-p0000-003"}],
                        }
                    ]
                }
            },
        },
        run={
            "advanced": {"projection": {"max_output_tokens": 80}},
            "schema": "schema.json",
        },
    )

    assert sorted(_projection_requests(mock)) == [
        "projector section:u-p0000-001#1",
        "projector section:u-p0000-001#2",
    ]
    domain, _ = _loaded()
    assert domain.value == {
        "activities": [
            {
                "name": "Activity",
                "texts": ["First part of the activity.", "Second part."],
            }
        ]
    }
    assert [issue.message for issue in domain.issues] == [
        'domain_invalid: at /activities/0, the object has no "minutes"'
    ]


def test_the_root_and_an_object_at_a_fixed_location_are_not_sent_back_for_a_string(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """The root and a fixed-location object may leave out a string they require.

    The table's section fills the root's title and the notes' section fills the
    notes object, which requires a heading and a text. The notes' answer gives the
    root and the notes object, each citing only a line of the window, and gives
    neither the root's title nor the notes' heading. Both merge with the object at
    the same location in every other window's answer, so the answer is not sent
    back. The table's answer completes the root's title. No answer gives the notes'
    heading, so the review list names it.
    """

    schema = {
        "additionalProperties": False,
        "properties": {
            "notes": {
                "additionalProperties": False,
                "properties": {"heading": _COPIED, "text": _COPIED},
                "required": ["heading", "text"],
                "type": "object",
            },
            "title": _COPIED,
        },
        "required": ["notes", "title"],
        "type": "object",
    }
    mock = grades_pdf(
        mapping_answers=[_mapping("/properties/title", "/properties/notes")],
        projection_answers={
            _FIRST: {
                "value": {"$cites": ["u-p0000-001"], "title": {"copy": "u-p0000-001"}}
            },
            _SECOND: {
                "value": {
                    "$cites": ["u-p0001-002"],
                    "notes": {
                        "$cites": ["u-p0001-002"],
                        "text": {"copy": "u-p0001-002"},
                    },
                }
            },
        },
        run={"advanced": {"projection": {"check_retries": 2}}},
        schema=schema,
    )

    assert sorted(_projection_requests(mock)) == [
        f"projector {_FIRST}",
        f"projector {_SECOND}",
    ]
    domain, coverage = _loaded()
    assert [
        (
            answer.target,
            answer.checks[0].attempts,
            [check.passed for check in answer.checks],
        )
        for answer in domain.answers
    ] == [(_FIRST, 1, [True] * 4), (_SECOND, 1, [True] * 4)]
    assert domain.value == {
        "notes": {"text": "Grade 4 starts in May."},
        "title": "Grades",
    }
    assert [
        (issue.check, issue.message)
        for issue in _issues_before_sections(domain, coverage)
    ] == [
        (
            "domain_invalid",
            'domain_invalid: at /notes, the object has no "heading"',
        )
    ]


def test_a_section_is_one_window_wherever_the_reading_order_prints_its_parts(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A top-level section's units are one window, though another section is between.

    The first page prints unit A, then unit B, each a top-level heading and a line.
    The second page prints a subsection of unit A and its line. The windows hold
    each top-level section's units in reading order, unit A's from both pages, and
    are asked in the order of their first units. Neither has a heading above it, so
    each context holds only the page tabs of its pages.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {"texts": {"items": _COPIED, "type": "array"}},
                "required": ["texts"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )

    def heading(text: str) -> dict[str, object]:
        """Write a heading item."""

        return page_item(label="Heading", role="heading", text=text)

    def tab(text: str) -> dict[str, object]:
        """Write a page tab, which is page furniture."""

        return page_item(label="Page furniture", role="artifact", text=text)

    mock, _ = assemble_pdf(
        [
            page_answer(
                tab("Term 1"),
                heading("Unit A"),
                page_item(text="About A."),
                heading("Unit B"),
                page_item(text="About B."),
            ),
            page_answer(
                tab("Term 1, again"),
                heading("More on A"),
                page_item(text="Still A."),
            ),
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "/properties/texts", "reason": None, "unit": unit}
                    for unit in ("u-p0000-002", "u-p0000-004", "u-p0001-002")
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": parent, "unit": unit}
                    for unit, parent in (
                        ("u-p0000-002", None),
                        ("u-p0000-004", None),
                        ("u-p0001-002", "u-p0000-002"),
                    )
                ],
                "unmatched": [],
            }
        ],
        run={
            "advanced": {"projection": {"concurrent_requests": 1}},
            "schema": "schema.json",
        },
    )

    assert _projection_requests(mock) == [
        "projector section:u-p0000-002",
        "projector section:u-p0000-004",
    ]
    lines = {
        request.target: _window_lines(request)
        for request in mock.requests
        if request.agent == "projector"
    }
    context, units = lines["section:u-p0000-002"]
    assert [line["unit"] for line in units] == [
        "u-p0000-002",
        "u-p0000-003",
        "u-p0001-002",
        "u-p0001-003",
    ]
    assert [line["unit"] for line in context] == ["u-p0000-001", "u-p0001-001"]
    context, units = lines["section:u-p0000-004"]
    assert [line["unit"] for line in units] == ["u-p0000-004", "u-p0000-005"]
    assert [line["unit"] for line in context] == ["u-p0000-001"]


def test_a_section_over_the_size_limit_is_cut_before_its_headings_and_packed_in_order(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A section over half of ``max_output_tokens`` is cut into windows in order.

    The unit's printed characters are 115 and the limit is 42. The unit's heading
    and introduction are the first window. Part A fits with Part B's heading and
    first line in the second window, which is exactly 42 characters. Part B is over
    the limit, so it is cut between its units, and its last line, 49 characters,
    is a window alone. Each window's context holds the headings above its first unit
    that it does not hold, and each request says which of the three windows it is.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {"texts": {"items": _COPIED, "type": "array"}},
                "required": ["texts"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    heading = {"label": "Heading", "role": "heading"}
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(text="Unit one", **heading),
                page_item(text="Intro text here."),
                page_item(text="Part A", **heading),
                page_item(text="Read the word."),
                page_item(text="Part B", **heading),
                page_item(text="Write the words."),
                page_item(text="Copy the words from the board into your notebook."),
            )
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "/properties/texts", "reason": None, "unit": unit}
                    for unit in ("u-p0000-001", "u-p0000-003", "u-p0000-005")
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": parent, "unit": unit}
                    for unit, parent in (
                        ("u-p0000-001", None),
                        ("u-p0000-003", "u-p0000-001"),
                        ("u-p0000-005", "u-p0000-001"),
                    )
                ],
                "unmatched": [],
            }
        ],
        run={
            "advanced": {"projection": {"max_output_tokens": 84}},
            "schema": "schema.json",
        },
    )

    requests = {
        str(request.target): request
        for request in mock.requests
        if request.agent == "projector"
    }
    assert sorted(requests) == [f"{_FIRST}#1", f"{_FIRST}#2", f"{_FIRST}#3"]
    windows = [
        tuple([line["unit"] for line in lines] for lines in _window_lines(request))
        for _, request in sorted(requests.items())
    ]
    assert windows == [
        ([], ["u-p0000-001", "u-p0000-002"]),
        (["u-p0000-001"], ["u-p0000-003", "u-p0000-004", "u-p0000-005", "u-p0000-006"]),
        (["u-p0000-001", "u-p0000-005"], ["u-p0000-007"]),
    ]
    assert any(
        "Its section is cut into 3 windows in reading order, and this is window 2. "
        "Other requests fill the others." in text
        for text in requests[f"{_FIRST}#2"].texts
    )


def test_a_window_holding_marks_printed_at_its_page_s_end_follows_the_earlier_section(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A section's window is asked and merged by its first unit of the reading flow.

    The page prints the orders section, then the notices section, then layout marks,
    which are page furniture. The marks' own entry sends them, and their section is
    the notices, where the page ended. Page furniture sorts at the start of its
    page, so the notices' window holds the marks before its heading. It still goes
    after the orders' window, which the page prints first, so the requests, the
    answers in ``domain.json`` and the root's properties follow the orders first.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {
                    "marks": _COPIED,
                    "notices": {"items": _COPIED, "type": "array"},
                    "orders": {"items": _COPIED, "type": "array"},
                },
                "required": ["marks", "notices", "orders"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    heading = {"label": "Heading", "role": "heading"}
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(text="Orders", **heading),
                page_item(text="Order one."),
                page_item(text="Notices", **heading),
                page_item(text="Notice one."),
                page_item(label="Page furniture", role="artifact", text="o > o"),
            )
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [{"id": "u-p0000-005", "path": "/properties/marks"}],
                "sections": [
                    {
                        "path": "/properties/orders",
                        "reason": None,
                        "unit": "u-p0000-001",
                    },
                    {
                        "path": "/properties/notices",
                        "reason": None,
                        "unit": "u-p0000-003",
                    },
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": None, "unit": "u-p0000-001"},
                    {"parent": None, "unit": "u-p0000-003"},
                ],
                "unmatched": [],
            }
        ],
        projection_answers={
            "section:u-p0000-001": {"value": {"orders": [{"copy": "u-p0000-002"}]}},
            "section:u-p0000-003": {
                "value": {
                    "marks": {"copy": "u-p0000-005"},
                    "notices": [{"copy": "u-p0000-004"}],
                }
            },
        },
        run={
            "advanced": {"projection": {"concurrent_requests": 1}},
            "schema": "schema.json",
        },
    )

    assert _projection_requests(mock) == [
        "projector section:u-p0000-001",
        "projector section:u-p0000-003",
    ]
    (request,) = (
        request for request in mock.requests if request.target == "section:u-p0000-003"
    )
    _, units = _window_lines(request)
    assert [line["unit"] for line in units] == [
        "u-p0000-005",
        "u-p0000-003",
        "u-p0000-004",
    ]
    domain, coverage = _loaded()
    assert [answer.target for answer in domain.answers] == [
        "section:u-p0000-001",
        "section:u-p0000-003",
    ]
    assert isinstance(domain.value, dict)
    assert list(domain.value) == ["orders", "marks", "notices"]
    assert domain.value == {
        "marks": "o > o",
        "notices": ["Notice one."],
        "orders": ["Order one."],
    }
    assert _section_issues(domain.issues) == _uncited_sections(coverage)


def test_styled_texts_show_their_stretches_and_fills_and_copies_keep_their_runs(
    grades_pdf: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """With ``styles`` on, windows show styles and fills, and copies keep runs.

    The grades table's ``Grade 3`` cell is pink with ``3`` in bold, and the notes sit
    in a yellow box with ``May`` in bold and ``aloud`` underlined. Each window shows
    those stretches and fills. A copied cell keeps its runs and its cell's fill. A
    quote of part of a note gets the runs inside the quote, with offsets into the
    string, and the box's fill. A whole note copied keeps its plain version's and
    its translation's runs. Every answer passes its checks on the first try.
    """

    grid: dict[str, Any] = table(
        [["Grade", "Subject"], ["Grade 3", "Reading"], ["Grade 4", "Maths"]]
    )
    grid["rows"][1][0].update(
        fill="#F4B6C2", styles=[style_piece("Grade "), style_piece("3", bold=True)]
    )
    pages: list[dict[str, Any]] = [
        page_answer(
            page_item(label="Heading", role="heading", text="Grades"),
            page_item("table", table=grid),
        ),
        page_answer(
            page_item(label="Heading", role="heading", text="Notes"),
            page_item(
                container="c1",
                styles=[
                    style_piece("Grade 4 starts in "),
                    style_piece("May", bold=True),
                    style_piece("."),
                ],
                text="Grade 4 starts in May.",
            ),
            page_item(
                container="c1",
                styles=[
                    style_piece("Grade 3 reads "),
                    style_piece("aloud", underline=True),
                    style_piece("."),
                ],
                text="Grade 3 reads aloud.",
            ),
            containers=[("c1", "Body")],
        ),
    ]
    pages[1]["containers"][0]["fill"] = "#FFFF00"
    first = {
        "value": {
            "grades": [
                {"$cites": ["u-p0000-002/r1"], "text": {"copy": "u-p0000-002/r1/c0"}}
            ],
            "other_text": [],
        }
    }
    second = {
        "value": {
            "grades": [
                {
                    "$cites": ["u-p0001-002"],
                    "text": {"from": ["u-p0001-002"], "quote": "starts in May"},
                },
                {"$cites": ["u-p0001-003"], "text": {"copy": "u-p0001-003"}},
            ],
            "other_text": [],
        }
    }
    translated = {
        "translation": "Le CE2 lit à voix haute.",
        "translation_styles": [
            style_piece("Le CE2 lit à "),
            style_piece("voix haute", underline=True),
            style_piece("."),
        ],
    }

    mock = grades_pdf(
        pages=pages,
        projection_answers={_FIRST: first, _SECOND: second},
        run={"styles": True, "translate_to": "fr"},
        schema=_TEXTS_SCHEMA,
        translation_texts={"Grade 3 reads aloud.": translated},
    )

    windows = {
        str(request.target): " ".join(request.texts)
        for request in mock.requests
        if request.agent == "projector"
    }
    assert '"styles": [{"text": "3", "bold": true}]' in windows[_FIRST]
    assert '"fill": "#f4b6c2"' in windows[_FIRST]
    assert '"container": "c-p0001-c01"' in windows[_SECOND]
    assert (
        '{"id": "c-p0001-c01", "parent": null, "label": "Body", "pages": [1], '
        '"fill": "#ffff00"}'
    ) in windows[_SECOND]
    assert '"styles": [{"text": "aloud", "underline": true}]' in windows[_SECOND]
    domain, _ = _loaded()
    assert all(
        check.passed and check.attempts == 1
        for answer in domain.answers
        for check in answer.checks
    )
    assert isinstance(domain.value, dict)
    assert domain.value["grades"] == [
        {"text": "Grade 3"},
        {"text": "starts in May"},
        {"text": "Grade 3 reads aloud."},
    ]
    cell, quote, note = domain.strings

    def marked(text: str | None, runs: list[StyleRun]) -> list[str]:
        """Give the characters each run covers."""

        assert text is not None
        return [text[run.start : run.end] for run in runs]

    assert (cell.fill, marked("Grade 3", cell.styles)) == ("#f4b6c2", ["3"])
    assert (quote.whole, quote.fill) == (False, "#ffff00")
    assert [(run.start, run.end, run.bold) for run in quote.styles] == [(10, 13, True)]
    assert (note.whole, note.fill) == (True, "#ffff00")
    assert marked("Grade 3 reads aloud.", note.styles) == ["aloud"]
    assert marked(note.plain, note.plain_styles) == ["aloud"]
    assert note.translation == "Le CE2 lit à voix haute."
    assert marked(note.translation, note.translation_styles) == ["voix haute"]
    assert marked(note.translation_plain, note.translation_plain_styles) == [
        "voix haute"
    ]
