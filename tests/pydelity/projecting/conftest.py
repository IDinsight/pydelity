"""Fixtures for projection runs on two small documents: school grades and lessons.

The grades document's first page has the heading "Grades" and a table of grades and
subjects. The second has the heading "Notes" and two lines of text, one about each
grade. The user's schema has an array of grades keyed by the grade's name and an
array of other text told apart by the places it cites, and the mapping sends each
section to the grades.

The lessons document is a teacher's guide whose week is printed only in a page tab.
Its lessons hold activities, and its second page starts with teacher notes that hold
the second lesson's contents, printed before that lesson's heading.
"""

# Standard Library
import json

from collections.abc import Callable
from pathlib import Path

# Third Party Library
import pytest

# Package Library
from pydelity.assembling.schemas import DocumentFile
from tests.fixtures.mock_providers import MockProviders

# A user's schema for the grades document: grades keyed by their name, each with
# strings copied word for word, and other text keyed by position.
_GRADES_SCHEMA: dict[str, object] = {
    "additionalProperties": False,
    "properties": {
        "grades": {
            "items": {
                "additionalProperties": False,
                "properties": {
                    "grade": {"type": "string", "x-verbatim": True},
                    "note": {"type": "string", "x-verbatim": True},
                    "subject": {"type": "string", "x-verbatim": True},
                },
                "required": ["grade"],
                "type": "object",
            },
            "type": "array",
            "x-key": ["grade"],
        },
        "other_text": {
            "items": {
                "additionalProperties": False,
                "properties": {"text": {"type": "string", "x-verbatim": True}},
                "required": ["text"],
                "type": "object",
            },
            "type": "array",
            "x-key": "position",
        },
    },
    "required": ["grades"],
    "type": "object",
}

# The mapping of the lessons document: each lesson to a lesson, each activity to an
# activity, the teacher notes left out and the contents in them to a lesson's
# contents.
_LESSONS_MAPPING: dict[str, object] = {
    "before_first_heading": None,
    "parts": [{"id": "u-p0001-003", "path": "/$defs/lesson/properties/contents"}],
    "sections": [
        {"path": path, "reason": None if path else "Not needed.", "unit": unit}
        for unit, path in (
            ("u-p0000-002", "/properties/lessons/items"),
            ("u-p0000-003", "/$defs/activity"),
            ("u-p0001-002", None),
            ("u-p0001-004", "/properties/lessons/items"),
            ("u-p0001-005", "/$defs/activity"),
            ("u-p0001-007", "/$defs/activity"),
        )
    ],
}

# The outline of the lessons document: each activity under its lesson, and the
# teacher notes at the top level.
_LESSONS_OUTLINE: dict[str, object] = {
    "left_out": [],
    "nodes": [
        {"parent": parent, "unit": unit}
        for unit, parent in (
            ("u-p0000-002", None),
            ("u-p0000-003", "u-p0000-002"),
            ("u-p0001-002", None),
            ("u-p0001-004", None),
            ("u-p0001-005", "u-p0001-004"),
            ("u-p0001-007", "u-p0001-004"),
        )
    ],
    "unmatched": [],
}

# A user's schema for the lessons document: lessons told apart by the places they
# cite, each with activities told apart the same way, from records in ``$defs``.
_LESSONS_SCHEMA: dict[str, object] = {
    "$defs": {
        "activity": {
            "additionalProperties": False,
            "properties": {"name": {"type": "string", "x-verbatim": True}},
            "required": ["name"],
            "type": "object",
        },
        "lesson": {
            "additionalProperties": False,
            "properties": {
                "activities": {
                    "items": {"$ref": "#/$defs/activity"},
                    "type": "array",
                    "x-key": "position",
                },
                "contents": {
                    "items": {"type": "string", "x-verbatim": True},
                    "type": "array",
                },
                "title": {"type": "string", "x-verbatim": True},
                "week": {"type": "string", "x-verbatim": True},
            },
            "required": ["title"],
            "type": "object",
        },
    },
    "additionalProperties": False,
    "properties": {
        "lessons": {
            "items": {"$ref": "#/$defs/lesson"},
            "type": "array",
            "x-key": "position",
        }
    },
    "required": ["lessons"],
    "type": "object",
}

# The mapping of the grades document's two sections to the grades.
_MAPPING: dict[str, object] = {
    "before_first_heading": None,
    "parts": [],
    "sections": [
        {"path": "/properties/grades", "reason": None, "unit": "u-p0000-001"},
        {"path": "/properties/grades", "reason": None, "unit": "u-p0001-001"},
    ],
}

# The outline of the grades document: its two headings at the top level.
_OUTLINE: dict[str, object] = {
    "left_out": [],
    "nodes": [
        {"parent": None, "unit": "u-p0000-001"},
        {"parent": None, "unit": "u-p0001-001"},
    ],
    "unmatched": [],
}


@pytest.fixture
def grades_pdf(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> Callable[..., MockProviders]:
    """Return a function that runs every step on the grades document.

    The units are ``u-p0000-001`` (the heading "Grades"), ``u-p0000-002`` (the table,
    whose rows ``/r1`` and ``/r2`` hold "Grade 3" with "Reading" and "Grade 4" with
    "Maths"), ``u-p0001-001`` (the heading "Notes"), ``u-p0001-002`` ("Grade 4 starts
    in May.") and ``u-p0001-003`` ("Grade 3 reads aloud."). The windows are
    ``section:u-p0000-001`` and ``section:u-p0001-001``.

    Returns
    -------
    Callable[..., MockProviders]
        Takes the stand-in's other options, such as ``projection_answers``, as ``run``
        other settings for the run, as ``schema`` a user's schema in place of the
        grades schema, and as ``pages`` page answers with the same items in place of
        the grades document's. It writes the schema to ``schema.json``, runs
        ``blank.pdf`` into ``out`` without pauses and returns the stand-in.
    """

    def run(
        *,
        pages: list[dict[str, object]] | None = None,
        run: dict[str, object] | None = None,
        schema: dict[str, object] | None = None,
        **options: object,
    ) -> MockProviders:
        """Write the schema, run every step and return the stand-in."""

        Path("schema.json").write_text(
            json.dumps(schema or _GRADES_SCHEMA), encoding="utf-8"
        )
        pages = pages or [
            page_answer(
                page_item(label="Heading", role="heading", text="Grades"),
                page_item(
                    "table",
                    table=table(
                        [
                            ["Grade", "Subject"],
                            ["Grade 3", "Reading"],
                            ["Grade 4", "Maths"],
                        ]
                    ),
                ),
            ),
            page_answer(
                page_item(label="Heading", role="heading", text="Notes"),
                page_item(text="Grade 4 starts in May."),
                page_item(text="Grade 3 reads aloud."),
            ),
        ]
        mock, _ = assemble_pdf(
            pages,
            **{"mapping_answers": [_MAPPING], "outline_answers": [_OUTLINE]} | options,
            run={"schema": "schema.json"} | (run or {}),
        )
        return mock

    return run


@pytest.fixture
def lessons_pdf(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> Callable[..., MockProviders]:
    """Return a function that runs every step on the lessons document.

    The first page has the page tab ``u-p0000-001`` ("Week 1"), the lesson heading
    ``u-p0000-002`` ("Lesson 1"), the activity heading ``u-p0000-003`` ("Activity A")
    and its text ``u-p0000-004``. The second has the page tab ``u-p0001-001`` ("Week
    2"), the heading ``u-p0001-002`` ("Teacher notes") and the contents
    ``u-p0001-003`` under it, the lesson heading ``u-p0001-004`` ("Lesson 2"), and
    the activity headings ``u-p0001-005`` ("Activity B") and ``u-p0001-007``
    ("Activity C"), each followed by its text. The page tabs are page furniture. The
    windows are ``section:u-p0000-002`` and ``section:u-p0001-004``, each a lesson
    with its activities, and ``section:u-p0001-002`` for the contents under the
    teacher notes.

    Returns
    -------
    Callable[..., MockProviders]
        Takes the stand-in's other options, such as ``projection_answers``, and as
        ``mapping_answers`` or ``outline_answers`` a mapping or an outline in place
        of the lessons document's. It writes the schema to ``schema.json``, runs
        ``blank.pdf`` into ``out`` without pauses and returns the stand-in.
    """

    def heading(text: str) -> dict[str, object]:
        """Write a heading item."""

        return page_item(label="Heading", role="heading", text=text)

    def tab(text: str) -> dict[str, object]:
        """Write a page tab, which is page furniture."""

        return page_item(label="Page furniture", role="artifact", text=text)

    def run(**options: object) -> MockProviders:
        """Write the schema, run every step and return the stand-in."""

        Path("schema.json").write_text(json.dumps(_LESSONS_SCHEMA), encoding="utf-8")
        pages = [
            page_answer(
                tab("Week 1"),
                heading("Lesson 1"),
                heading("Activity A"),
                page_item(text="Read aloud."),
            ),
            page_answer(
                tab("Week 2"),
                heading("Teacher notes"),
                page_item(text="Contents: reading and writing."),
                heading("Lesson 2"),
                heading("Activity B"),
                page_item(text="Write a word."),
                heading("Activity C"),
                page_item(text="Draw a line."),
            ),
        ]
        mock, _ = assemble_pdf(
            pages,
            **{
                "mapping_answers": [_LESSONS_MAPPING],
                "outline_answers": [_LESSONS_OUTLINE],
            }
            | options,
            run={"schema": "schema.json"},
        )
        return mock

    return run
