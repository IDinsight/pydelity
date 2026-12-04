"""Tests for the domain schema's checks on a proposed or given schema.

Each check must find every problem of its kind, with the JSON Pointer of the schema
node it is about, and none in a well-formed schema. The well-formed schema has a
record type holding text that fits none of the record types inside it, an enum, and
an annotation pydelity does not use.
"""

# Standard Library
import copy

from typing import Any

# Package Library
from pydelity.assembling.schemas import Outline
from pydelity.proposing.schemas import SectionAnswer
from pydelity.proposing.validators import (
    OTHER_TEXT_SCHEMA,
    check_enums,
    check_keys,
    check_keywords,
    check_other_text,
    check_paths,
    check_sections,
    check_verbatim,
)
from pydelity.review import CheckFailure

# A schema every check passes: a record type with a key, an enum, a nullable
# verbatim string, its own text that fits no record type, and an annotation pydelity
# does not use.
_GOOD: dict[str, Any] = {
    "additionalProperties": False,
    "properties": {
        "grades": {
            "items": {
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string", "x-verbatim": True},
                    "note": {"type": ["string", "null"], "x-verbatim": True},
                    "other_text": {
                        **OTHER_TEXT_SCHEMA,
                        "description": "Text inside a grade that fits no field.",
                        "x-review": "kept as is",
                    },
                    "term": {"enum": ["Term 1", "Term 2"], "type": "string"},
                },
                "required": ["name", "note", "other_text", "term"],
                "type": "object",
            },
            "type": "array",
            "x-key": ["name"],
        },
        "other_text": OTHER_TEXT_SCHEMA,
    },
    "required": ["grades", "other_text"],
    "type": "object",
}

# An outline of three sections, the third under the second.
_OUTLINE = Outline(
    left_out=[],
    nodes=[
        {"parent": None, "unit": "u-p0000-001"},
        {"parent": None, "unit": "u-p0001-001"},
        {"parent": "u-p0001-001", "unit": "u-p0001-004"},
    ],
    unmatched=[],
)

# The printed texts the good schema's enum values appear in.
_PRINTED = ["Grade 3  TERM 1 overview", "Term 2", "A figure's printed caption"]


def _changed(**changes: Any) -> dict[str, Any]:  # noqa: ANN401 - any JSON value
    """Copy the good schema with some of its grade item's properties changed.

    Parameters
    ----------
    **changes
        Property names and their new schemas; ``None`` removes the property.

    Returns
    -------
    dict[str, Any]
        The changed copy.
    """

    schema = copy.deepcopy(_GOOD)
    properties = schema["properties"]["grades"]["items"]["properties"]
    for name, value in changes.items():
        if value is None:
            del properties[name]
        else:
            properties[name] = value
    return schema


def _paths_and_messages(failures: list[CheckFailure]) -> list[tuple[object, str]]:
    """Reduce failures to their path and message, for comparing.

    Parameters
    ----------
    failures
        One check's failures.

    Returns
    -------
    list[tuple[object, str]]
        Each failure's ``path`` detail and message.
    """

    return [(failure.details.get("path"), failure.message) for failure in failures]


def _section(unit: str, path: str | None, reason: str | None = None) -> SectionAnswer:
    """Write one section of an answer.

    Parameters
    ----------
    unit
        The section's heading unit ID.
    path
        The JSON Pointer of the schema node it fills, or ``None``.
    reason
        Why it is left out, or ``None``.

    Returns
    -------
    SectionAnswer
        The section.
    """

    return SectionAnswer(path=path, reason=reason, unit=unit)


def test_enums_finds_values_not_printed_and_ignores_case_spacing_and_numbers() -> None:
    """An enum string passes only when one printed text holds it.

    Case and runs of whitespace do not matter, and numbers are not compared. A value
    split across two printed texts is not printed.
    """

    term = {
        "enum": ["term 1", "Term  2", "Term 3", "caption Term", 4],
        "type": "string",
    }

    failures = check_enums(_changed(term=term), printed=_PRINTED)

    path = "/properties/grades/items/properties/term"
    assert check_enums(_GOOD, printed=_PRINTED) == []
    assert _paths_and_messages(failures) == [
        (
            path,
            f'enums: at {path}, the enum value "Term 3" is not printed in the '
            "document. Copy each enum value word for word from text printed in the "
            "document",
        ),
        (
            path,
            f'enums: at {path}, the enum value "caption Term" is not printed in the '
            "document. Copy each enum value word for word from text printed in the "
            "document",
        ),
    ]


def test_keys_finds_arrays_of_objects_without_a_required_key() -> None:
    """Every array of objects needs ``x-key``, naming required fields of its items.

    An array of objects without ``x-key``, an ``x-key`` naming a field the items do
    not require, and an ``x-key`` on a node that is not an array of objects each
    fail, at that node.
    """

    unkeyed = copy.deepcopy(_GOOD)
    del unkeyed["properties"]["grades"]["x-key"]
    not_required = copy.deepcopy(_GOOD)
    not_required["properties"]["grades"]["x-key"] = ["name", "rank"]
    not_required["properties"]["grades"]["items"]["properties"]["rank"] = {
        "type": "integer"
    }
    misplaced = _changed(name={"type": "string", "x-key": ["name"]})

    assert check_keys(_GOOD) == []
    assert [failure.details for failure in check_keys(unkeyed)] == [
        {"path": "/properties/grades"}
    ]
    assert [failure.details for failure in check_keys(not_required)] == [
        {"path": "/properties/grades"}
    ]
    assert "rank" in check_keys(not_required)[0].message
    assert _paths_and_messages(check_keys(misplaced)) == [
        (
            "/properties/grades/items/properties/name",
            "keys: at /properties/grades/items/properties/name, "
            '"x-key" is only for arrays of objects. Remove it',
        )
    ]


def test_keywords_finds_keywords_pydelity_does_not_accept() -> None:
    """A keyword outside the accepted set, or a bad value, fails at its node.

    ``x-`` annotations are not keywords, a property named like a keyword is a
    property, and a root that is not an object schema fails at the root.
    """

    unaccepted = _changed(
        format={"format": "date", "type": "string"},
        minimum={"minimum": 1, "type": "integer"},
        ref={"$ref": "#/$defs/missing"},
    )
    not_an_object = {**copy.deepcopy(_GOOD), "type": "array"}

    failures = check_keywords(unaccepted)

    base = "/properties/grades/items/properties"
    assert check_keywords(_GOOD) == []
    assert check_keywords(_changed(enum={"type": "string"})) == []
    assert [failure.details for failure in failures] == [
        {"path": f"{base}/format"},
        {"path": f"{base}/minimum"},
        {"path": f"{base}/ref"},
    ]
    assert all(failure.message.startswith("keywords: at ") for failure in failures)
    assert '"format"' in failures[0].message
    assert '"minimum"' in failures[1].message
    assert "#/$defs/missing" in failures[2].message
    assert _paths_and_messages(check_keywords(not_an_object))[0] == (
        "",
        'keywords: at the root, "type" must be "object"',
    )


def test_other_text_needs_one_shape_at_the_root_and_inside_records() -> None:
    """The root needs ``other_text``, and every ``other_text`` needs the one shape.

    Descriptions, annotations and key order do not matter, so the good schema's
    record-level ``other_text`` passes. A record-level one with another shape fails
    at its path, and a root without one fails at the root.
    """

    reshaped: dict[str, Any] = copy.deepcopy(OTHER_TEXT_SCHEMA)
    reshaped["items"]["properties"]["kind"] = {"enum": ["note"], "type": "string"}
    no_root = copy.deepcopy(_GOOD)
    del no_root["properties"]["other_text"]
    no_root["required"] = ["grades"]

    failures = check_other_text(_changed(other_text=reshaped))

    path = "/properties/grades/items/properties/other_text"
    assert check_other_text(_GOOD) == []
    assert [failure.details for failure in failures] == [{"path": path}]
    assert failures[0].message.startswith(
        f'other_text: at {path}, the schema is not the one every "other_text" has.'
    )
    assert [failure.details for failure in check_other_text(no_root)] == [{"path": ""}]


def test_paths_finds_paths_that_name_no_schema_node() -> None:
    """A section's path must be the JSON Pointer of a node of the schema it maps.

    The pointers of a record type and its items pass, and a section left out has
    no path to check.
    """

    sections = [
        _section("u-p0000-001", "/properties/grades"),
        _section("u-p0001-001", "/properties/grades/items"),
        _section("u-p0001-004", "/properties/grade/items"),
        _section("u-p0002-001", None, "A cover page."),
    ]

    failures = check_paths(sections, schema=_GOOD)

    assert [failure.details for failure in failures] == [
        {"path": "/properties/grade/items", "section": "u-p0001-004"}
    ]
    assert failures[0].message.startswith(
        'paths: sections[2] (u-p0001-004) has the path "/properties/grade/items", '
        "which is not a schema node."
    )


def test_sections_finds_each_section_missing_repeated_unknown_or_unclear() -> None:
    """Every outline section is given once, with a path or a reason that is not blank.

    A section of no outline, a section with both or neither of a path and a reason,
    a blank reason, a repeated section and a missing one each fail, naming the
    section, and a well-formed answer passes.
    """

    good = [
        _section("u-p0000-001", "/properties/grades/items"),
        _section("u-p0001-001", None, "A cover page."),
        _section("u-p0001-004", "/properties/other_text"),
    ]
    bad = [
        _section("u-p0000-001", "/properties/grades/items", "Also left out."),
        _section("u-p0000-001", None, None),
        _section("u-p0001-001", None, "  "),
        _section("u-p0009-001", "/properties/grades"),
    ]

    failures = check_sections(bad, outline=_OUTLINE)

    assert check_sections(good, outline=_OUTLINE) == []
    assert [(failure.details["section"], failure.message) for failure in failures] == [
        (
            "u-p0000-001",
            "sections: sections[0] (u-p0000-001) has both a path and a reason. Give "
            "the JSON Pointer of the schema node it fills, or a reason to leave it "
            "out, and set the other to null",
        ),
        (
            "u-p0000-001",
            "sections: sections[1] (u-p0000-001) has neither a path nor a reason. "
            "Give the JSON Pointer of the schema node it fills, or a reason to leave "
            "it out",
        ),
        (
            "u-p0001-001",
            "sections: sections[2] (u-p0001-001) has a blank reason. Say why the "
            "section is left out",
        ),
        (
            "u-p0009-001",
            "sections: sections[3] names u-p0009-001, which is not a section of the "
            "outline. Give only the outline's sections",
        ),
        (
            "u-p0000-001",
            "sections: u-p0000-001 is given 2 times in sections. Give each section "
            "once",
        ),
        (
            "u-p0001-004",
            "sections: u-p0001-004 is not in sections. Give every section of the "
            "outline, with a path or a reason",
        ),
    ]


def test_verbatim_finds_x_verbatim_off_strings_or_not_true() -> None:
    """``x-verbatim`` is ``true`` and only on a string or a nullable string."""

    schema = _changed(
        count={"type": "integer", "x-verbatim": True},
        name={"type": "string", "x-verbatim": False},
    )

    failures = check_verbatim(schema)

    base = "/properties/grades/items/properties"
    assert check_verbatim(_GOOD) == []
    assert _paths_and_messages(failures) == [
        (
            f"{base}/name",
            f'verbatim: at {base}/name, "x-verbatim" must be true. Leave it out where '
            "the text need not be copied word for word",
        ),
        (
            f"{base}/count",
            f'verbatim: at {base}/count, "x-verbatim" is only for strings: a "type" '
            'of "string", or of "string" and "null"',
        ),
    ]
