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


def test_answers_for_one_grade_merge_into_one_object_in_reading_order(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Both windows' answers for a grade become one object, ordered as printed.

    The table's answer lists Grade 4 first, but Grade 3's row comes first in the
    document, so it is first in ``domain.json``. Each object's ID is its key path,
    and its citations give their pages. The two subjects given for Grade 3 differ,
    so the table's is kept and the review list and the coverage report name both
    with their windows and citations. A whole text copied gets its plain version and
    translation, and part of a text gets neither. A new target language then
    changes the copies' translations with no projection request.
    """

    mock = grades_pdf(
        projection_answers={_FIRST: _FIRST_ANSWER, _SECOND: _SECOND_ANSWER},
        run={"translate_to": "fr"},
    )

    domain, coverage = _loaded()
    assert domain.value == {
        "grades": [
            {"grade": "Grade 3", "note": "Grade 3 reads aloud.", "subject": "Reading"},
            {"grade": "Grade 4", "note": "starts in May", "subject": "Maths"},
        ]
    }
    assert [(item.id, item.pointer, item.schema_path) for item in domain.objects] == [
        ("[]", "", ""),
        ('["grades",{"grade":"Grade 3"}]', "/grades/0", "/properties/grades/items"),
        ('["grades",{"grade":"Grade 4"}]', "/grades/1", "/properties/grades/items"),
    ]
    assert _citations(domain.objects[1]) == [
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
        "/grades/0/subject",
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
        for string in (strings["/grades/0/note"], strings["/grades/1/note"])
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
    assert strings["/grades/0/note"].translation == "[de] Grade 3 reads aloud."


def test_each_unit_goes_to_its_most_specific_entry_and_the_report_says_why_it_is_left(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A unit fills its own part's node, else its box's, else its section's.

    The mapping gives the box on page 2 a node, and one unit in it another. It
    leaves out one section with a reason, gives another a path the schema lacks,
    gives the first section twice and has no entry for the cover before the first
    heading. Only the three windows that place units are sent, each with its own
    units, and the run still writes both files. The coverage report lists each
    uncited unit by section, with why it is uncited.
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
        "section:u-p0000-002": {"u-p0000-002", "u-p0000-003"},
        "part:c-p0001-c01": {"u-p0000-002", "u-p0001-001"},
        "part:u-p0001-002": {"u-p0000-002", "u-p0001-002"},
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


def test_a_window_that_fills_nothing_leaves_an_invalid_domain_on_the_review_list(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """When no answer fills anything, ``domain.json`` says its value does not validate.

    Every window answers with a null value. The schema needs an object at its root,
    so ``domain.json`` is written with a ``domain_invalid`` issue at the root.
    """

    grades_pdf()

    domain, _ = _loaded()
    assert domain.value is None
    assert [(issue.check, issue.details["pointer"]) for issue in domain.issues] == [
        ("domain_invalid", "")
    ]


def test_items_keyed_by_position_are_told_apart_by_the_places_they_cite(
    grades_pdf: Callable[..., MockProviders],
) -> None:
    """Items that cite one place are one item, and items citing others stay apart.

    The notes are a subsection of the grades, so their window may cite the "Grades"
    heading above it. Both windows give an item for that heading, which becomes one
    item. Each window's other item cites a place of its own. The items follow the
    reading order of their places, and the missing grades are on the review list.
    """

    def item(place: str, text: dict[str, object]) -> dict[str, object]:
        """Write an item of the other text that cites one place."""

        return {"$cites": [place], "text": text}

    heading = item("u-p0000-001", {"copy": "u-p0000-001"})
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
                            "u-p0000-002/r1",
                            {"from": ["u-p0000-002/r1"], "quote": "Grade 3 Reading"},
                        ),
                        heading,
                    ]
                }
            },
            _SECOND: {
                "value": {
                    "other_text": [
                        item("u-p0001-002", {"copy": "u-p0001-002"}),
                        heading,
                    ]
                }
            },
        },
    )

    domain, _ = _loaded()
    assert domain.value == {
        "other_text": [
            {"text": "Grades"},
            {"text": "Grade 3 Reading"},
            {"text": "Grade 4 starts in May."},
        ]
    }
    assert [item.id for item in domain.objects[1:]] == [
        '["other_text",{"$place":"u-p0000-001"}]',
        '["other_text",{"$place":"u-p0000-002/r1"}]',
        '["other_text",{"$place":"u-p0001-002"}]',
    ]
    assert [issue.message for issue in domain.issues] == [
        'domain_invalid: at the root, the object has no "grades"'
    ]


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
        '["grades",{"grade":"Grade 3"}]',
        '["grades",{"grade":"Grade 4"}]',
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
    ``domain.json``, and nowhere else. ``domain.json`` still holds the grade's copied
    text and its objects with their citations, and the coverage report does not list
    the places the grade cites.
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
    assert [(issue.check, issue.details["pointer"]) for issue in domain.issues] == [
        ("shape", "/grade/level"),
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

    The notes are a subsection of the grades, so both windows may cite the "Grades"
    heading. Each window gives a note for that heading, which becomes one item, and
    items of its own. Every item is kept, in the reading order of its places, with
    its own record kind's schema path and no conflict.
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
    heading = {"$cites": ["u-p0000-001"], "note": {"copy": "u-p0000-001"}}
    grades_pdf(
        mapping_answers=[_mapping("/properties/entries", "/properties/entries")],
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
                    "entries": [
                        {
                            "$cites": ["u-p0000-002/r1"],
                            "grade": {"copy": "u-p0000-002/r1/c0"},
                            "subject": {"copy": "u-p0000-002/r1/c1"},
                        },
                        heading,
                    ]
                }
            },
            _SECOND: {
                "value": {
                    "entries": [
                        {"$cites": ["u-p0001-002"], "note": {"copy": "u-p0001-002"}},
                        heading,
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
    Projection then fills the grade and its start, the run completes, and
    ``domain.json`` lists no issue.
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
            }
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
        strings["/grades/1/subject"].whole,
        _citations(strings["/grades/1/subject"]),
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
