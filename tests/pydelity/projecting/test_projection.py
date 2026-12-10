"""Tests for projection: filling the domain schema from ``document.json``.

Most tests run the grades document from ``conftest.py`` against the stand-in, with
one canned answer or more for each projection window, and read ``domain.json`` and
``domain_coverage.json`` back with `pydelity.load`.
"""

# Standard Library
import asyncio
import copy
import json

from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from typing import Any

# Third Party Library
import pytest

# Package Library
import pydelity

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
    (issue,) = domain.issues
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
    (issue,) = domain.issues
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
    before the first heading. The unit whose node is its section's joins the
    section's window, so only two windows are sent, and the run still writes both
    files. The coverage report lists each uncited unit by section, with why it is
    uncited.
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

    sent = {
        str(request.target): {
            unit
            for unit in (
                "u-p0000-001",
                "u-p0000-002",
                "u-p0000-003",
                "u-p0001-001",
                "u-p0001-002",
                "u-p0001-004",
                "u-p0002-002",
            )
            if any(f'"unit": "{unit}", "kind"' in text for text in request.texts)
        }
        for request in mock.requests
        if request.agent == "projector"
    }
    assert sent == {
        "section:u-p0000-002": {"u-p0000-002", "u-p0000-003", "u-p0001-002"},
        "part:c-p0001-c01": {"u-p0000-002", "u-p0001-001"},
    }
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
        "part:c-p0001-c01",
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
    citing none of them. The schema needs the grades at its root, so the value is an
    object with no grades. It cites nothing and validates.
    """

    grades_pdf()

    domain, _ = _loaded()
    assert domain.value == {"grades": []}
    assert [(item.id, _citations(item)) for item in domain.objects] == [("[]", [])]
    assert [
        (issue.check, issue.details["window"], issue.details["places"])
        for issue in domain.issues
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

    domain, _ = _loaded()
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
    assert [issue.message for issue in domain.issues] == [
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
    first section's answer gives an empty list, and the other three each give their
    own line. Two of them also copy the first heading, which is in their context.
    The list holds the heading once and the three lines, ordered as printed, with no
    conflict. Only the first window is listed, as citing none of its units.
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
            "section:u-p0000-001": {"value": {"lines": []}},
            "section:u-p0001-001": {
                "value": {"lines": [{"copy": "u-p0001-002"}, {"copy": "u-p0000-001"}]}
            },
            "section:u-p0002-001": {"value": {"lines": [{"copy": "u-p0002-002"}]}},
            "section:u-p0003-001": {
                "value": {"lines": [{"copy": "u-p0000-001"}, {"copy": "u-p0003-002"}]}
            },
        },
        run={"schema": "schema.json"},
    )

    domain, coverage = _loaded()
    assert domain.value == {"lines": ["Part 1", "Line 2.", "Line 3.", "Line 4."]}
    assert [(string.pointer, _citations(string)) for string in domain.strings] == [
        ("/lines/0", [("u-p0000-001", [0])]),
        ("/lines/1", [("u-p0001-002", [1])]),
        ("/lines/2", [("u-p0002-002", [2])]),
        ("/lines/3", [("u-p0003-002", [3])]),
    ]
    assert coverage.conflicts == []
    assert [(issue.check, issue.details["window"]) for issue in domain.issues] == [
        ("window_uncited", "section:u-p0000-001")
    ]


def test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Items told apart by places join only by places of their own window's units.

    The notes are a subsection of the grades, so their window may cite the "Grades"
    heading above it. Both windows give an item for that heading at the node they
    fill. The heading is not one of the notes window's units, so it does not identify
    the notes' item, and the two items stay apart with numbered IDs. The table's two
    rows each cite the "Subject" cell as their label as well as their own row, so
    they stay apart. Two items cite only the "Grade" cell, so neither has a place of
    its own: they stay apart and their IDs are numbered. The items follow the reading
    order of the units they start in. The table's items all start in the table, so
    they keep the order the answer gives, though the "Grade" cell is printed before
    the rows. The domain validates.
    """

    def item(cites: list[str], text: dict[str, object]) -> dict[str, object]:
        """Write an item of the other text that cites these places."""

        return {"$cites": cites, "text": text}

    heading = item(["u-p0000-001"], {"copy": "u-p0000-001"})
    label = "u-p0000-002/r0/c0"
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
            _FIRST: {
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
            _SECOND: {
                "value": {
                    "other_text": [
                        item(["u-p0001-002"], {"copy": "u-p0001-002"}),
                        heading,
                    ]
                }
            },
        },
        schema=_TEXTS_SCHEMA,
    )

    domain, _ = _loaded()
    assert domain.value == {
        "grades": [],
        "other_text": [
            {"text": "Grades"},
            {"text": "Grades"},
            {"text": "Reading"},
            {"text": "Maths"},
            {"text": "Gra"},
            {"text": "de"},
            {"text": "Grade 4 starts in May."},
        ],
    }
    assert [item.id for item in domain.objects[1:]] == [
        '["other_text",{"$n":1,"$place":"u-p0000-001"}]',
        '["other_text",{"$n":2,"$place":"u-p0000-001"}]',
        '["other_text",{"$place":"u-p0000-002/r1"}]',
        '["other_text",{"$place":"u-p0000-002/r2"}]',
        '["other_text",{"$n":1,"$place":"u-p0000-002/r0/c0"}]',
        '["other_text",{"$n":2,"$place":"u-p0000-002/r0/c0"}]',
        '["other_text",{"$place":"u-p0001-002"}]',
    ]
    assert domain.issues == []


def test_items_follow_the_units_they_start_in_and_not_a_heading_cited_from_context(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Each array's items are sorted by the first unit of their own content.

    The table's answer gives a row before the "Grades" heading printed above it, so
    the heading's item comes first in ``domain.json``. The notes are a subsection of
    the grades, and the notes' item cites the "Grades" heading from its context as
    well as its own line. A heading from the context does not set an item's place,
    so the notes' item comes after the table's row, at its own line.
    """

    def item(cites: list[str], copied: str) -> dict[str, object]:
        """Write an item of the other text that cites these places."""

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
            _FIRST: {
                "value": {
                    "other_text": [
                        item(["u-p0000-002/r2"], "u-p0000-002/r2/c1"),
                        item(["u-p0000-001"], "u-p0000-001"),
                    ]
                }
            },
            _SECOND: {
                "value": {
                    "other_text": [item(["u-p0000-001", "u-p0001-002"], "u-p0001-002")]
                }
            },
        },
        schema=_TEXTS_SCHEMA,
    )

    domain, _ = _loaded()
    assert domain.value == {
        "grades": [],
        "other_text": [
            {"text": "Grades"},
            {"text": "Maths"},
            {"text": "Grade 4 starts in May."},
        ],
    }
    assert [item.id for item in domain.objects[1:]] == [
        '["other_text",{"$place":"u-p0000-001"}]',
        '["other_text",{"$place":"u-p0000-002/r2"}]',
        '["other_text",{"$place":"u-p0001-002"}]',
    ]
    assert domain.issues == []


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
    assert {json.dumps(request.body.get("reasoning")) for request in projection} == {
        json.dumps({"effort": "low"})
    }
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
    domain, _ = _loaded()
    assert domain.issues == []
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
        for issue in domain.issues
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
    assert domain.issues == []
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
    domain, _ = _loaded()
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
    assert domain.issues == []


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
    domain, _ = _loaded()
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
    assert domain.issues == []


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
    domain, _ = _loaded()
    assert domain.schema_source == "proposed"
    assert domain.value == {"grades": [{"grade": "Grade 4", "starts": "May"}]}
    assert domain.issues == []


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
    assert domain.issues == []
    assert coverage.conflicts == []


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
    domain, _ = _loaded()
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
    problems = [issue for issue in domain.issues if issue.check != "values_differ"]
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
    domain, _ = _loaded()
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
    assert domain.issues == []


def test_a_unit_placed_inside_its_section_s_record_joins_the_section_s_window(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A part placed inside the records its section fills is sent with the section.

    The notes' section fills the grades, and its second note has its own entry for
    a grade's note. The note joins the notes' window, so only the two section windows
    are asked. Its line gives its node, and the other lines give none. Both windows'
    answers merge into the two grades.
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
    assert nodes == {"u-p0001-001": None, "u-p0001-002": None, "u-p0001-003": note}
    domain, _ = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 4", "note": "starts in May", "subject": "Maths"},
            {"grade": "Grade 3", "note": "Grade 3 reads aloud.", "subject": "Reading"},
        ]
    }


def test_a_window_inside_keyed_records_sees_the_records_around_it_and_gives_their_key(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A window that fills a field of keyed records names its record by its key.

    Two sections are each one grade, keyed by its name, and the note printed between
    them fills a grade's note. The note's window holds the headings of both grades
    as context. Its first answer leaves out the grade's name, so it is sent back
    naming the key field. Its second answer gives the name from the "Grade 4"
    heading and no subject, which the schema requires but a window need not give.
    The note joins Grade 4, and the domain validates.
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
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text=heading),
                page_item(text=text),
            )
            for heading, text in (
                ("Grade 3", "Reading"),
                ("Note", "Starts in May."),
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
                {"value": {"grades": [note | {"grade": {"copy": "u-p0002-001"}}]}},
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
    window = next(text for text in first.texts if text.startswith("Projection window"))
    context = window.split("one per line:\n")[1].split("\nThe window's units")[0]
    assert [json.loads(line)["unit"] for line in context.splitlines()] == [
        "u-p0000-001",
        "u-p0002-001",
    ]
    assert any(
        'shape: at /grades/0, the object has no "grade"' in text
        for text in second.texts
    )
    domain, _ = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 3", "subject": "Reading"},
            {"grade": "Grade 4", "note": "Starts in May.", "subject": "Maths"},
        ]
    }
    assert domain.issues == []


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

    domain, _ = _loaded()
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
    assert domain.issues == []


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
    assert domain.issues == []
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
    assert [(issue.check, issue.details["pointer"]) for issue in domain.issues] == [
        ("domain_invalid", "/plan")
    ]
    assert coverage.conflicts == []


def test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A grade that holds the notes' window cites a place, as its array has no key.

    The grade's node gives its properties and no ``type``, so the grades need no
    ``x-key`` and are told apart by places. The notes' section fills a grade's note,
    and its answers give nothing else of the grade. Its first answer gives the grade
    with its note and no citation, so it is sent back naming the ``citations`` check.
    The second answer cites the note's line and passes every check. That line is one
    of the window's units, not the heading of a grade, so the note's grade stays a
    grade of its own, and the review list names the grade it lacks.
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
            ],
        },
        schema=schema,
    )

    first, second = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == _SECOND
    )
    assert not any("citations:" in text for text in first.texts)
    assert any("citations: at /grades/0" in text for text in second.texts)
    domain, _ = _loaded()
    assert [
        (
            answer.target,
            answer.checks[0].attempts,
            [check.passed for check in answer.checks],
        )
        for answer in domain.answers
    ] == [(_FIRST, 1, [True] * 4), (_SECOND, 2, [True] * 4)]
    assert domain.value == {
        "grades": [{"grade": "Grade 3"}, {"note": "Grade 4 starts in May."}]
    }
    assert [issue.message for issue in domain.issues] == [
        'domain_invalid: at /grades/1, the object has no "grade"'
    ]


def test_furniture_placed_by_its_own_entry_is_sent_once_and_is_context_on_its_pages(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A gazette's header and masthead fill its issue, and its footers are context.

    The header is printed on both pages and the masthead on the first. Each has its
    own entry at the issue, so the first header and the masthead are sent in one
    window as page furniture. The second header has the first one's text, so it is
    not sent. The footers have no entry of their own and are not sent. Each
    window's context gives the page furniture on its pages that is not one of its
    units. The furniture's window comes first, as furniture sorts at the start of
    its page. No page furniture is in the coverage report.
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
            "part:u-p0000-001": {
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
        "projector part:u-p0000-001",
        "projector section:u-p0000-003",
    ]
    lines = {
        request.target: _window_lines(request)
        for request in mock.requests
        if request.agent == "projector"
    }
    context, units = lines["part:u-p0000-001"]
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
        "part:u-p0000-001",
        "section:u-p0000-003",
    ]
    assert domain.value == {
        "issue": {"header": "Official Gazette", "masthead": "No. 9, 1 May"},
        "notices": ["Notice one.", "Notice two."],
    }
    strings = {string.pointer: string for string in domain.strings}
    assert _citations(strings["/issue/header"]) == [("u-p0000-001", [0])]
    assert domain.issues == []
    assert [
        place.place for section in coverage.sections for place in section.places
    ] == ["u-p0000-003"]


def test_a_page_tab_fills_a_week_but_a_lesson_above_a_window_must_cite_its_heading(
    lessons_pdf: Callable[..., MockProviders],
) -> None:
    """A lesson's week comes from its page tab, but a tab alone cites no lesson.

    The first lesson's window copies the week from the page tab in its context. The
    copy passes every check and cites the tab with its page. The windows of the
    second lesson's two activities each first give their lesson citing only the
    page tab of their page. The lessons are told apart by the places they cite, and
    "Lesson 2" is in each window's context, so each answer is sent back to cite that
    heading. The second answers cite it and the tab, and both activities join the
    second lesson.
    """

    mock = lessons_pdf(
        projection_answers={
            "part:u-p0001-003": {
                "value": {
                    "lessons": [
                        {
                            "$cites": ["u-p0001-004"],
                            "contents": [{"copy": "u-p0001-003"}],
                        }
                    ]
                }
            },
            "section:u-p0000-002": {
                "value": {
                    "lessons": [
                        {
                            "$cites": ["u-p0000-002", "u-p0000-001"],
                            "title": {"copy": "u-p0000-002"},
                            "week": {"copy": "u-p0000-001"},
                        }
                    ]
                }
            },
            "section:u-p0000-003": {
                "value": {
                    "lessons": [
                        {
                            "$cites": ["u-p0000-002"],
                            "activities": [
                                {
                                    "$cites": ["u-p0000-003", "u-p0000-004"],
                                    "name": {"copy": "u-p0000-003"},
                                }
                            ],
                        }
                    ]
                }
            },
            "section:u-p0001-004": {
                "value": {
                    "lessons": [
                        {"$cites": ["u-p0001-004"], "title": {"copy": "u-p0001-004"}}
                    ]
                }
            },
            **{
                f"section:{heading}": [
                    {
                        "value": {
                            "lessons": [
                                {
                                    "$cites": cites,
                                    "activities": [
                                        {
                                            "$cites": [heading, text],
                                            "name": {"copy": heading},
                                        }
                                    ],
                                }
                            ]
                        }
                    }
                    for cites in (["u-p0001-001"], ["u-p0001-004", "u-p0001-001"])
                ]
                for heading, text in (
                    ("u-p0001-005", "u-p0001-006"),
                    ("u-p0001-007", "u-p0001-008"),
                )
            },
        }
    )

    assert sorted(_projection_requests(mock)) == [
        "projector part:u-p0001-003",
        "projector section:u-p0000-002",
        "projector section:u-p0000-003",
        "projector section:u-p0001-004",
        "projector section:u-p0001-005",
        "projector section:u-p0001-005",
        "projector section:u-p0001-007",
        "projector section:u-p0001-007",
    ]
    for target in ("section:u-p0001-005", "section:u-p0001-007"):
        _, second = (
            request
            for request in mock.requests
            if request.agent == "projector" and request.target == target
        )
        sent_back = [text for text in second.texts if "citations: at" in text]
        assert len(sent_back) == 1
        assert (
            "citations: at /lessons/0, the object is above the schema node the window "
            "fills and cites no heading of its list's records in the context."
        ) in sent_back[0]
        assert 'one of u-p0001-004 "Lesson 2"' in sent_back[0]
    domain, _ = _loaded()
    assert domain.value == {
        "lessons": [
            {
                "activities": [{"name": "Activity A"}],
                "title": "Lesson 1",
                "week": "Week 1",
            },
            {
                "activities": [{"name": "Activity B"}, {"name": "Activity C"}],
                "contents": ["Contents: reading and writing."],
                "title": "Lesson 2",
            },
        ]
    }
    strings = {string.pointer: string for string in domain.strings}
    assert _citations(strings["/lessons/0/week"]) == [("u-p0000-001", [0])]
    assert domain.issues == []


def test_a_record_above_a_nested_window_joins_its_record_through_the_heading_it_cites(
    lessons_pdf: Callable[..., MockProviders],
) -> None:
    """Activities and contents join their lessons through the lesson headings they cite.

    The contents are printed under the teacher notes, before the second lesson's
    heading, and fill a lesson's contents inside ``$defs``. The lessons array leads
    to that record through ``$ref``, so the contents' window has the nearest lesson
    headings before and after it as context, after the teacher notes' heading and
    before the page tab. Each activity's window and the contents' window give their
    lesson above their node citing only its heading from their context, and each
    joins that lesson.
    """

    def lesson(heading: str, **fields: object) -> dict[str, Any]:
        """Write an answer that gives one lesson citing its heading."""

        return {"value": {"lessons": [{"$cites": [heading]} | fields]}}

    def activity(heading: str, text: str) -> dict[str, object]:
        """Write an activity that cites its heading and its text."""

        return {"$cites": [heading, text], "name": {"copy": heading}}

    mock = lessons_pdf(
        projection_answers={
            "part:u-p0001-003": lesson(
                "u-p0001-004", contents=[{"copy": "u-p0001-003"}]
            ),
            "section:u-p0000-002": lesson("u-p0000-002", title={"copy": "u-p0000-002"}),
            "section:u-p0000-003": lesson(
                "u-p0000-002", activities=[activity("u-p0000-003", "u-p0000-004")]
            ),
            "section:u-p0001-004": lesson("u-p0001-004", title={"copy": "u-p0001-004"}),
            "section:u-p0001-005": lesson(
                "u-p0001-004", activities=[activity("u-p0001-005", "u-p0001-006")]
            ),
            "section:u-p0001-007": lesson(
                "u-p0001-004", activities=[activity("u-p0001-007", "u-p0001-008")]
            ),
        }
    )

    (request,) = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == "part:u-p0001-003"
    )
    context, units = _window_lines(request)
    assert [line["unit"] for line in context] == [
        "u-p0000-002",
        "u-p0001-002",
        "u-p0001-004",
        "u-p0001-001",
    ]
    assert [line["unit"] for line in units] == ["u-p0001-003"]
    domain, _ = _loaded()
    assert all(
        all(check.passed for check in answer.checks) for answer in domain.answers
    )
    assert domain.value == {
        "lessons": [
            {"activities": [{"name": "Activity A"}], "title": "Lesson 1"},
            {
                "activities": [{"name": "Activity B"}, {"name": "Activity C"}],
                "contents": ["Contents: reading and writing."],
                "title": "Lesson 2",
            },
        ]
    }
    assert domain.issues == []


def test_contents_before_a_lesson_s_heading_must_cite_a_lesson_heading_from_ref(
    lessons_pdf: Callable[..., MockProviders],
) -> None:
    """Lessons placed in ``$defs`` give their headings to contents printed before one.

    The lessons' sections fill ``/$defs/lesson``, which the lessons array reaches
    through ``$ref``, so their headings are the headings of the array's records. The
    contents, printed under the teacher notes before the second lesson's heading,
    get the nearest lesson headings before and after them as context. Their first
    answer gives their lesson citing only the contents, so it is sent back naming
    both lesson headings with their text. The second answer cites "Lesson 2", and the
    contents join that lesson.
    """

    def lesson(cites: list[str], **fields: object) -> dict[str, Any]:
        """Write an answer that gives one lesson citing these places."""

        return {"value": {"lessons": [{"$cites": cites} | fields]}}

    def activity(heading: str, text: str) -> dict[str, object]:
        """Write an activity that cites its heading and its text."""

        return {"$cites": [heading, text], "name": {"copy": heading}}

    contents = [{"copy": "u-p0001-003"}]
    mock = lessons_pdf(
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [
                    {"id": "u-p0001-003", "path": "/$defs/lesson/properties/contents"}
                ],
                "sections": [
                    {
                        "path": path,
                        "reason": None if path else "Not needed.",
                        "unit": unit,
                    }
                    for unit, path in (
                        ("u-p0000-002", "/$defs/lesson"),
                        ("u-p0000-003", "/$defs/activity"),
                        ("u-p0001-002", None),
                        ("u-p0001-004", "/$defs/lesson"),
                        ("u-p0001-005", "/$defs/activity"),
                        ("u-p0001-007", "/$defs/activity"),
                    )
                ],
            }
        ],
        projection_answers={
            "part:u-p0001-003": [
                lesson(["u-p0001-003"], contents=contents),
                lesson(["u-p0001-004"], contents=contents),
            ],
            "section:u-p0000-002": lesson(
                ["u-p0000-002"], title={"copy": "u-p0000-002"}
            ),
            "section:u-p0000-003": lesson(
                ["u-p0000-002"], activities=[activity("u-p0000-003", "u-p0000-004")]
            ),
            "section:u-p0001-004": lesson(
                ["u-p0001-004"], title={"copy": "u-p0001-004"}
            ),
            "section:u-p0001-005": lesson(
                ["u-p0001-004"], activities=[activity("u-p0001-005", "u-p0001-006")]
            ),
            "section:u-p0001-007": lesson(
                ["u-p0001-004"], activities=[activity("u-p0001-007", "u-p0001-008")]
            ),
        },
    )

    first, second = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == "part:u-p0001-003"
    )
    context, _ = _window_lines(first)
    assert [line["unit"] for line in context] == [
        "u-p0000-002",
        "u-p0001-002",
        "u-p0001-004",
        "u-p0001-001",
    ]
    sent_back = [text for text in second.texts if "citations: at" in text]
    assert len(sent_back) == 1
    assert (
        "citations: at /lessons/0, the object is above the schema node the window "
        "fills and cites no heading of its list's records in the context."
    ) in sent_back[0]
    assert 'one of u-p0000-002 "Lesson 1" or u-p0001-004 "Lesson 2"' in sent_back[0]
    domain, _ = _loaded()
    assert domain.value == {
        "lessons": [
            {"activities": [{"name": "Activity A"}], "title": "Lesson 1"},
            {
                "activities": [{"name": "Activity B"}, {"name": "Activity C"}],
                "contents": ["Contents: reading and writing."],
                "title": "Lesson 2",
            },
        ]
    }
    assert domain.issues == []


def test_a_lesson_above_a_window_joins_by_its_own_heading_not_a_parent_heading_cited(
    lessons_pdf: Callable[..., MockProviders],
) -> None:
    """A heading above two lessons that both cite it joins neither to the other.

    Here the teacher notes' heading is the parent of the second lesson, so the
    windows of its activities have it as context, and the contents under it have it
    and both lesson headings. The contents' answer gives their lesson citing the
    teacher notes and "Lesson 1", and each activity's answer gives its lesson citing
    the teacher notes and "Lesson 2". Only the lesson heading a record cites joins
    it, so the contents join the first lesson and both activities the second.
    """

    def lesson(cites: list[str], **fields: object) -> dict[str, Any]:
        """Write an answer that gives one lesson citing these places."""

        return {"value": {"lessons": [{"$cites": cites} | fields]}}

    def activity(heading: str, text: str) -> dict[str, object]:
        """Write an activity that cites its heading and its text."""

        return {"$cites": [heading, text], "name": {"copy": heading}}

    notes = "u-p0001-002"
    lessons_pdf(
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": parent, "unit": unit}
                    for unit, parent in (
                        ("u-p0000-002", None),
                        ("u-p0000-003", "u-p0000-002"),
                        (notes, None),
                        ("u-p0001-004", notes),
                        ("u-p0001-005", "u-p0001-004"),
                        ("u-p0001-007", "u-p0001-004"),
                    )
                ],
                "unmatched": [],
            }
        ],
        projection_answers={
            "part:u-p0001-003": lesson(
                [notes, "u-p0000-002"], contents=[{"copy": "u-p0001-003"}]
            ),
            "section:u-p0000-002": lesson(
                ["u-p0000-002"], title={"copy": "u-p0000-002"}
            ),
            "section:u-p0000-003": lesson(
                ["u-p0000-002"], activities=[activity("u-p0000-003", "u-p0000-004")]
            ),
            "section:u-p0001-004": lesson(
                ["u-p0001-004"], title={"copy": "u-p0001-004"}
            ),
            "section:u-p0001-005": lesson(
                [notes, "u-p0001-004"],
                activities=[activity("u-p0001-005", "u-p0001-006")],
            ),
            "section:u-p0001-007": lesson(
                [notes, "u-p0001-004"],
                activities=[activity("u-p0001-007", "u-p0001-008")],
            ),
        },
    )

    domain, _ = _loaded()
    assert all(
        all(check.passed for check in answer.checks) for answer in domain.answers
    )
    assert domain.value == {
        "lessons": [
            {
                "activities": [{"name": "Activity A"}],
                "contents": ["Contents: reading and writing."],
                "title": "Lesson 1",
            },
            {
                "activities": [{"name": "Activity B"}, {"name": "Activity C"}],
                "title": "Lesson 2",
            },
        ]
    }
    assert domain.issues == []


def test_an_illustration_only_its_window_gives_is_sent_back_for_its_description(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """An illustration that leaves out its description is sent back for it.

    An activity's illustrations are told apart by places, so no other window gives
    an illustration of this window. The figure's line gives its description. The
    first answer gives the illustration with only its citation, so it is sent back
    naming the description, which must be a string. It does not name the caption,
    which may be null. The second answer gives the description and passes, and the
    caption is filled with null.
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
        projection_answers={window: [answer({}), answer({"description": description})]},
        run={"schema": "schema.json"},
    )

    first, second = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == window
    )
    _, units = _window_lines(first)
    assert [(line["unit"], line.get("description")) for line in units] == [
        ("u-p0000-001", None),
        ("u-p0000-002", description),
    ]
    sent_back = [text for text in second.texts if "shape: at" in text]
    assert len(sent_back) == 1
    assert (
        'shape: at /activities/0/illustrations/0, the object has no "description"'
        in sent_back[0]
    )
    assert '"caption"' not in sent_back[0]
    domain, _ = _loaded()
    assert domain.value == {
        "activities": [
            {
                "illustrations": [{"caption": None, "description": description}],
                "name": "Activity A",
            }
        ]
    }
    assert domain.issues == []


def test_a_value_above_the_window_s_node_is_sent_back_with_the_way_down(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A subject the notes' window gives above its node is sent back.

    The notes' section fills a grade's note, so above the note an answer gives only
    the way down, the grade's citations and its name, which keys the grades. The
    grade holds the note, so it may take a heading of the window. The first answer
    also gives the grade's subject, quoted from a line of the notes and not from
    their heading, so it is sent back at the subject alone, saying the window fills
    the note and that the record holding it takes a heading of the window. The
    second answer leaves the subject out and passes, and the note joins its grade.
    """

    grade: dict[str, Any] = {
        "$cites": ["u-p0001-003"],
        "grade": {"from": ["u-p0001-003"], "quote": "Grade 3"},
        "note": {"copy": "u-p0001-003"},
    }
    mock = grades_pdf(
        mapping_answers=[
            _mapping("/properties/grades", "/properties/grades/items/properties/note")
        ],
        projection_answers={
            _FIRST: _FIRST_ANSWER,
            _SECOND: [
                {
                    "value": {
                        "grades": [
                            grade
                            | {"subject": {"from": ["u-p0001-003"], "quote": "reads"}}
                        ]
                    }
                },
                {"value": {"grades": [grade]}},
            ],
        },
    )

    _, second = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == _SECOND
    )
    sent_back = [text for text in second.texts if "shape: at" in text]
    assert len(sent_back) == 1
    assert (
        "shape: at /grades/0/subject, this is above the schema node the window "
        'fills, "/properties/grades/items/properties/note".'
    ) in sent_back[0]
    assert (
        "The object that holds that node takes a heading of the window, copied or "
        "quoted, in a field it has for that heading"
    ) in sent_back[0]
    assert "at /grades/0/grade" not in sent_back[0]
    domain, _ = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 4", "subject": "Maths"},
            {"grade": "Grade 3", "note": "Grade 3 reads aloud.", "subject": "Reading"},
        ]
    }
    assert domain.issues == []


def test_the_record_holding_a_list_takes_its_heading_and_a_record_above_it_does_not(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """A grade takes the notes' heading in its own field, and the root does not.

    The notes' section fills a note, and the schema gives each grade a list of notes
    and a field for the heading printed above them. The root has a list of notes too.
    The first answer gives each grade its note, and also copies the heading into the
    root's title. The grade is the nearest record above the notes, so the root's
    title is sent back alone. The second answer copies the heading only into each
    grade's field, which passes, so each grade holds the heading, cited on its page.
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
            _SECOND: [
                {"value": {"grades": grades, "title": {"copy": "u-p0001-001"}}},
                {"value": {"grades": grades}},
            ],
        },
        schema=schema,
    )

    _, second = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == _SECOND
    )
    sent_back = [text for text in second.texts if "shape: at" in text]
    assert len(sent_back) == 1
    assert (
        "shape: at /title, this is above the schema node the window fills, "
        '"/$defs/note".'
    ) in sent_back[0]
    assert "notes_heading" not in sent_back[0]
    domain, _ = _loaded()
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
        ]
    }
    strings = {string.pointer: string for string in domain.strings}
    assert [
        _citations(strings[f"/grades/{index}/notes_heading"]) for index in (0, 1)
    ] == [[("u-p0001-001", [1])], [("u-p0001-001", [1])]]
    assert domain.issues == []


def test_a_section_before_its_keyed_record_s_heading_gets_it_as_context_and_joins_it(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A category heading's text joins the order whose number follows it.

    Cabinet orders are keyed by their number. The category heading and the order's
    heading under it are both placed at the orders' items. The category's window
    holds its own section, and its context still gives the next order's heading,
    because the orders are told apart by key fields. Its answer takes the number
    from that heading, so both windows' orders are one order.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {
                    "orders": {
                        "items": {
                            "additionalProperties": False,
                            "properties": {
                                "body": _COPIED,
                                "number": _COPIED,
                                "promulgation": _COPIED,
                            },
                            "required": ["number"],
                            "type": "object",
                        },
                        "type": "array",
                        "x-key": ["number"],
                    }
                },
                "required": ["orders"],
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    number = {"from": ["u-p0000-003"], "quote": "143"}
    mock, _ = assemble_pdf(
        [
            page_answer(
                page_item(label="Heading", role="heading", text="Cabinet orders"),
                page_item(text="The cabinet enacts this order."),
                page_item(label="Heading", role="heading", text="Order No. 143"),
                page_item(text="Article 1."),
            )
        ],
        mapping_answers=[
            {
                "before_first_heading": None,
                "parts": [],
                "sections": [
                    {"path": "/properties/orders/items", "reason": None, "unit": unit}
                    for unit in ("u-p0000-001", "u-p0000-003")
                ],
            }
        ],
        outline_answers=[
            {
                "left_out": [],
                "nodes": [
                    {"parent": None, "unit": "u-p0000-001"},
                    {"parent": "u-p0000-001", "unit": "u-p0000-003"},
                ],
                "unmatched": [],
            }
        ],
        projection_answers={
            "section:u-p0000-001": {
                "value": {
                    "orders": [
                        {
                            "$cites": ["u-p0000-002", "u-p0000-003"],
                            "number": number,
                            "promulgation": {"copy": "u-p0000-002"},
                        }
                    ]
                }
            },
            "section:u-p0000-003": {
                "value": {
                    "orders": [
                        {
                            "$cites": ["u-p0000-003", "u-p0000-004"],
                            "body": {"copy": "u-p0000-004"},
                            "number": number,
                        }
                    ]
                }
            },
        },
        run={"schema": "schema.json"},
    )

    (request,) = (
        request
        for request in mock.requests
        if request.agent == "projector" and request.target == "section:u-p0000-001"
    )
    context, units = _window_lines(request)
    assert [line["unit"] for line in context] == ["u-p0000-003"]
    assert [line["unit"] for line in units] == ["u-p0000-001", "u-p0000-002"]
    domain, _ = _loaded()
    assert domain.value == {
        "orders": [
            {
                "body": "Article 1.",
                "number": "143",
                "promulgation": "The cabinet enacts this order.",
            }
        ]
    }
    assert domain.issues == []


def test_records_of_a_window_cut_into_chunks_are_not_sent_back_and_join_by_its_heading(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    monkeypatch: pytest.MonkeyPatch,
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """An activity cut into two windows is one activity, and no window is sent back.

    With a small window size, the activity's heading and first text are one window
    and its second text another. Each gives the activity without the minutes the
    schema requires, and the second also without its name. Another window gives the
    rest of the record, so neither is sent back. The second window's activity cites
    the heading from its context, which the first window holds, so the two are one
    activity. The review list names the minutes no answer gave.
    """

    monkeypatch.setattr("pydelity.projecting.places.WINDOW_CHARS", 40)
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
        run={"schema": "schema.json"},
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
