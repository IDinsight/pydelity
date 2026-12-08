"""Fixtures for projection runs on a two-page document of school grades.

The first page has the heading "Grades" and a table of grades and subjects. The
second has the heading "Notes" and two lines of text, one about each grade. The
user's schema has an array of grades keyed by the grade's name and an array of
other text told apart by the places it cites, and the mapping sends each section to
the grades.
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
        other settings for the run, and as ``schema`` a user's schema in place of the
        grades schema. It writes the schema to ``schema.json``, runs ``blank.pdf``
        into ``out`` without pauses and returns the stand-in.
    """

    def run(
        *,
        run: dict[str, object] | None = None,
        schema: dict[str, object] | None = None,
        **options: object,
    ) -> MockProviders:
        """Write the schema, run every step and return the stand-in."""

        Path("schema.json").write_text(
            json.dumps(schema or _GRADES_SCHEMA), encoding="utf-8"
        )
        pages = [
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
