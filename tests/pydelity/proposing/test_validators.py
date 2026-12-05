"""Tests for the domain schema's checks on a proposed or given schema.

Each check must find every problem of its kind, with the JSON Pointer of the schema
node it is about, and none in a well-formed schema. The well-formed schema has a
record type holding text that fits none of the record types inside it, an enum, and
an annotation pydelity does not use.
"""

# Standard Library
import copy

from collections.abc import Sequence
from typing import Any

# Package Library
from pydelity.assembling.schemas import DocumentContainer, DocumentFile, Outline, Unit
from pydelity.proposing.schemas import (
    BeforeFirstHeadingAnswer,
    MappingAnswer,
    PartAnswer,
    ProposalAnswer,
    SectionAnswer,
)
from pydelity.proposing.validators import (
    OTHER_TEXT_SCHEMA,
    check_enums,
    check_keys,
    check_keywords,
    check_other_text,
    check_parts,
    check_paths,
    check_printed_keys,
    check_reach,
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

# What an "x-key" can be, as the messages about a missing or malformed one say.
_KEY_FORMS = (
    "Give it the item fields that identify an object in the array, each in the items' "
    '"required", or "position" when the items are told apart by where they sit in the '
    "document"
)

# The printed texts the good schema's enum values appear in.
_PRINTED = ["Grade 3  TERM 1 overview", "Term 2", "A figure's printed caption"]

# What a key field of a proposed schema must be, as the messages about one say.
_PRINTED_KEY = (
    'Key by fields whose values the document prints, each with a "type" that does '
    'not include "null" and with "x-verbatim": true or an "enum", or use "x-key": '
    '"position" when no printed field tells the items apart'
)

# A schema with four record types: a cover object at the root, grades whose items
# name an entry of "$defs", the terms inside each grade, and notes keyed by position.
_RECORDS: dict[str, Any] = {
    "additionalProperties": False,
    "properties": {
        "cover": {
            "additionalProperties": False,
            "properties": {"title": {"type": "string", "x-verbatim": True}},
            "required": ["title"],
            "type": "object",
        },
        "grades": {
            "items": {"$ref": "#/$defs/grade"},
            "type": "array",
            "x-key": ["name"],
        },
        "notes": {
            "items": {
                "additionalProperties": False,
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
                "type": "object",
            },
            "type": "array",
            "x-key": "position",
        },
        "other_text": OTHER_TEXT_SCHEMA,
    },
    "required": ["cover", "grades", "notes", "other_text"],
    "type": "object",
    "$defs": {
        "grade": {
            "additionalProperties": False,
            "properties": {
                "name": {"type": "string", "x-verbatim": True},
                "terms": {
                    "items": {
                        "additionalProperties": False,
                        "properties": {"term": {"type": "string", "x-verbatim": True}},
                        "required": ["term"],
                        "type": "object",
                    },
                    "type": "array",
                    "x-key": ["term"],
                },
            },
            "required": ["name", "terms"],
            "type": "object",
        }
    },
}


def _answer(
    *sections: SectionAnswer,
    before: BeforeFirstHeadingAnswer | None = None,
    parts: Sequence[tuple[str, str]] = (),
) -> MappingAnswer:
    """Write an answer that says where a document's content goes.

    Parameters
    ----------
    *sections
        Its sections.
    before
        Its entry for the text before the first heading.
    parts
        The ID and path of each unit or box it gives a place of its own.

    Returns
    -------
    MappingAnswer
        The answer.
    """

    return MappingAnswer(
        before_first_heading=before,
        parts=[PartAnswer(id=part_id, path=path) for part_id, path in parts],
        sections=list(sections),
    )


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


def _document(*, cover: bool = False, sections: bool = True) -> DocumentFile:
    """Build the parts of a ``document.json`` the checks on answers read.

    The document has two boxes on its first page, the second inside the first, a
    body unit, a table, a unit of page furniture outside every section, and three
    headings, the third under the second.

    Parameters
    ----------
    cover
        Whether a body unit comes before the first heading.
    sections
        Whether the outline has the three sections. Without them, every unit is a
        body unit outside any section.

    Returns
    -------
    DocumentFile
        The document, built without validation.
    """

    units = [
        ("u-p0000-002", []),
        ("u-p0000-003", ["u-p0000-002"]),
        ("u-p0001-001", []),
        ("u-p0001-002", ["u-p0001-001"]),
        ("u-p0001-003", ["u-p0001-001"]),
        ("u-p0001-004", ["u-p0001-001", "u-p0001-003"]),
    ]
    if cover:
        units.insert(0, ("u-p0000-001", []))
    nodes = [
        {"parent": None, "unit": "u-p0000-002"},
        {"parent": None, "unit": "u-p0001-001"},
        {"parent": "u-p0001-001", "unit": "u-p0001-003"},
    ]
    return DocumentFile.model_construct(
        containers=[
            DocumentContainer.model_construct(container=None, id="c-p0000-c01"),
            DocumentContainer.model_construct(
                container="c-p0000-c01", id="c-p0000-c02"
            ),
        ],
        furniture=[Unit.model_construct(id="u-p0001-005", section_path=[])],
        outline=Outline(left_out=[], nodes=nodes if sections else [], unmatched=[]),
        units=[
            Unit.model_construct(id=unit_id, section_path=path if sections else [])
            for unit_id, path in units
        ],
    )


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


def test_before_first_heading_is_given_only_for_text_before_the_first_heading() -> None:
    """The entry is given when units come before the first heading, and null if not.

    A body unit outside every section, such as a cover, is text before the first
    heading, and so is every unit when the outline has no sections. Page furniture
    outside every section is not, so it needs no entry. A null entry for such text,
    an entry for text that is not there, and an entry with both a path and a reason
    or a blank reason each fail as ``sections``, naming the entry. The root's path
    is a place for it.
    """

    cover = _document(cover=True)
    flat = _document(sections=False)
    sections = (
        _section("u-p0000-002", "/properties/grades/items"),
        _section("u-p0001-001", "/properties/grades/items"),
        _section("u-p0001-003", "/properties/grades/items"),
    )
    to_root = BeforeFirstHeadingAnswer(path="", reason=None)

    def messages(answer: MappingAnswer, *, document: DocumentFile) -> list[str]:
        """Give the failures that name the entry."""

        failures = check_sections(answer, document=document)
        assert all(
            failure.details == {"before_first_heading": True} for failure in failures
        )
        return [failure.message for failure in failures]

    assert check_sections(_answer(*sections, before=to_root), document=cover) == []
    assert check_sections(_answer(*sections), document=_document()) == []
    assert check_sections(_answer(before=to_root), document=flat) == []
    assert messages(_answer(*sections), document=cover) == [
        "sections: before_first_heading is null, but the document has text before "
        "its first heading, such as u-p0000-001. Give the JSON Pointer of the schema "
        "node that text fills, or a reason to leave it out"
    ]
    assert messages(_answer(), document=flat) == [
        "sections: before_first_heading is null, but the document has text before "
        "its first heading, such as u-p0000-002. Give the JSON Pointer of the schema "
        "node that text fills, or a reason to leave it out"
    ]
    assert messages(_answer(*sections, before=to_root), document=_document()) == [
        "sections: before_first_heading is given, but the document has no text "
        "before its first heading. Set it to null"
    ]
    both = BeforeFirstHeadingAnswer(path="", reason="A cover.")
    blank = BeforeFirstHeadingAnswer(path=None, reason=" ")
    assert messages(_answer(*sections, before=both), document=cover) == [
        "sections: before_first_heading has both a path and a reason. Give the JSON "
        "Pointer of the schema node it fills, or a reason to leave it out, and set "
        "the other to null"
    ]
    assert messages(_answer(*sections, before=blank), document=cover) == [
        "sections: before_first_heading has a blank reason. Say why it is left out"
    ]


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


def test_keys_accepts_position_and_names_both_forms_for_a_missing_or_bad_key() -> None:
    """``"position"`` is a key, and a missing or malformed key names both forms.

    Any string but ``"position"``, an empty list and a list holding a number are
    malformed, and each fails once at the array.
    """

    def keyed(key: object) -> dict[str, Any]:
        """Copy the good schema with this ``x-key`` on its grades, or none."""

        schema = copy.deepcopy(_GOOD)
        if key is None:
            del schema["properties"]["grades"]["x-key"]
        else:
            schema["properties"]["grades"]["x-key"] = key
        return schema

    malformed = (
        'keys: at /properties/grades, "x-key" is neither "position" nor a non-empty '
        f"list of item field names. {_KEY_FORMS}"
    )

    assert check_keys(keyed("position")) == []
    for key in ("Position", "order", [], ["name", 1]):
        assert _paths_and_messages(check_keys(keyed(key))) == [
            ("/properties/grades", malformed)
        ]
    assert _paths_and_messages(check_keys(keyed(None))) == [
        (
            "/properties/grades",
            'keys: at /properties/grades, the array of objects has no "x-key". '
            f"{_KEY_FORMS}",
        )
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


def test_parts_finds_headings_unknown_ids_and_repeats() -> None:
    """Each part is a unit, a unit of page furniture or a box, given once.

    A body unit, a table, page furniture and a box inside another box pass. A
    section's heading unit, an ID the document does not have and a box given twice
    each fail, naming the part.
    """

    good = _answer(
        parts=[
            ("u-p0000-003", "/properties/grades/items"),
            ("u-p0001-002", "/properties/grades/items"),
            ("u-p0001-005", "/properties/other_text"),
            ("c-p0000-c02", "/properties/grades/items"),
        ]
    )
    bad = _answer(
        parts=[
            ("u-p0001-003", "/properties/grades/items"),
            ("u-p0009-009", "/properties/grades/items"),
            ("c-p0000-c02", "/properties/grades/items"),
            ("c-p0000-c02", "/properties/other_text"),
        ]
    )

    failures = check_parts(bad, document=_document())

    assert check_parts(good, document=_document()) == []
    assert [(failure.details, failure.message) for failure in failures] == [
        (
            {"part": "u-p0001-003"},
            "parts: parts[0] names u-p0001-003, the heading unit of a section. A "
            "heading goes with its section, so give the section its place in "
            "sections instead",
        ),
        (
            {"part": "u-p0009-009"},
            "parts: parts[1] names u-p0009-009, which is no unit or box of the "
            "document. Give only IDs of the units and boxes the document's lines list",
        ),
        (
            {"part": "c-p0000-c02"},
            "parts: c-p0000-c02 is given 2 times in parts. Give each unit or box once",
        ),
    ]


def test_paths_finds_entry_paths_that_name_no_schema_node() -> None:
    """Every entry's path must be the JSON Pointer of a node of the schema it maps.

    The entry for the text before the first heading, the sections and the parts are
    all checked, in that order. The root's pointer, the empty string, is a node, so
    content mapped to the root passes, and a section left out has no path to check.
    """

    answer = _answer(
        _section("u-p0000-002", "/properties/grades"),
        _section("u-p0001-001", "/properties/grade/items"),
        _section("u-p0001-003", None, "A list of contributors."),
        before=BeforeFirstHeadingAnswer(path="/properties/cover", reason=None),
        parts=[
            ("c-p0000-c02", "/properties/grades/items"),
            ("u-p0001-002", "/properties/grades/items/properties/nam"),
        ],
    )
    to_root = _answer(
        _section("u-p0000-002", ""),
        before=BeforeFirstHeadingAnswer(path="", reason=None),
        parts=[("u-p0001-002", "")],
    )

    failures = check_paths(answer, schema=_GOOD)

    hint = (
        'Give the JSON Pointer of a node, such as "/properties/<name>" or '
        '"/properties/<name>/items"'
    )
    assert check_paths(to_root, schema=_GOOD) == []
    assert [failure.details for failure in failures] == [
        {"before_first_heading": True, "path": "/properties/cover"},
        {"path": "/properties/grade/items", "section": "u-p0001-001"},
        {"part": "u-p0001-002", "path": "/properties/grades/items/properties/nam"},
    ]
    assert [failure.message for failure in failures] == [
        'paths: before_first_heading has the path "/properties/cover", which is not '
        f"a schema node. {hint}",
        'paths: sections[1] (u-p0001-001) has the path "/properties/grade/items", '
        f"which is not a schema node. {hint}",
        "paths: parts[1] (u-p0001-002) has the path "
        '"/properties/grades/items/properties/nam", which is not a schema node. '
        f"{hint}",
    ]


def test_printed_keys_finds_key_fields_that_need_not_hold_printed_text() -> None:
    """A key field is never null and is copied word for word or chosen from an enum.

    A key field whose ``type`` allows null, with no ``type``, or with ``null`` in an
    enum it reaches through ``$ref``, or with neither ``x-verbatim`` nor an enum,
    fails at its array, naming every problem. Arrays keyed by position, and keys
    the keys check already fails, are not checked.
    """

    def keyed(key: object, *, field: dict[str, Any]) -> dict[str, Any]:
        """Write an array of objects keyed by ``x-key``, with one ``number`` field."""

        return {
            "items": {
                "additionalProperties": False,
                "properties": {"number": field},
                "required": ["number"],
                "type": "object",
            },
            "type": "array",
            "x-key": key,
        }

    schema = copy.deepcopy(_GOOD)
    schema["$defs"] = {"term": {"enum": ["Term 1", None], "type": "string"}}
    schema["properties"] |= {
        "counted": keyed(["number"], field={"type": ["integer", "null"]}),
        "missing": keyed(["code"], field={"type": "integer"}),
        "placed": keyed("position", field={"type": "integer"}),
        "termed": keyed(["number"], field={"$ref": "#/$defs/term"}),
        "untyped": keyed(["number"], field={"x-verbatim": True}),
    }

    failures = check_printed_keys(schema)

    assert check_printed_keys(_GOOD) == []
    assert _paths_and_messages(failures) == [
        (
            "/properties/counted",
            'printed_keys: at /properties/counted, the key field "number" can be null '
            'by its "type" and has neither "x-verbatim": true nor an "enum". '
            f"{_PRINTED_KEY}",
        ),
        (
            "/properties/termed",
            'printed_keys: at /properties/termed, the key field "number" can be null '
            f'by its "enum". {_PRINTED_KEY}',
        ),
        (
            "/properties/untyped",
            'printed_keys: at /properties/untyped, the key field "number" has no '
            f'"type". {_PRINTED_KEY}',
        ),
    ]


def test_reach_finds_record_types_no_entry_reaches() -> None:
    """Every record type of a proposal is reached by some entry, of any kind.

    Entries at the root reach none of them. An entry inside a record type reaches it
    and the record types that hold it, an entry at an array reaches its items, and
    one inside a root object reaches that object.
    """

    def proposal(
        *sections: SectionAnswer,
        before: str | None = None,
        parts: Sequence[tuple[str, str]] = (),
    ) -> ProposalAnswer:
        """Write a proposal of the record types' schema with these entries."""

        mapping = _answer(
            *sections,
            before=None
            if before is None
            else BeforeFirstHeadingAnswer(path=before, reason=None),
            parts=parts,
        )
        return ProposalAnswer(domain_schema=_RECORDS, **mapping.model_dump())

    def unreached(answer: ProposalAnswer) -> list[str]:
        """Give the path of each record type no entry reaches, checking messages."""

        failures = check_reach(answer)
        for failure in failures:
            assert failure.message == (
                f"reach: the record type at {failure.details['path']} is reached by "
                "no entry. Map the section, the text before the first heading, or the "
                "unit or box whose content fills it to it or to a node inside it"
            )
        return [str(failure.details["path"]) for failure in failures]

    term = "/$defs/grade/properties/terms/items/properties/term"
    at_root = proposal(
        _section("u-p0000-002", ""), before="", parts=[("u-p0001-002", "")]
    )
    inside = proposal(
        _section("u-p0000-002", term), _section("u-p0001-001", None, "A list.")
    )
    everywhere = proposal(
        _section("u-p0000-002", "/properties/grades"),
        before="/properties/cover/properties/title",
        parts=[("u-p0001-002", "/properties/notes")],
    )

    assert unreached(at_root) == [
        "/properties/cover",
        "/properties/notes/items",
        "/$defs/grade",
        "/$defs/grade/properties/terms/items",
    ]
    assert unreached(inside) == ["/properties/cover", "/properties/notes/items"]
    assert unreached(everywhere) == []


def test_sections_finds_each_section_missing_repeated_unknown_or_unclear() -> None:
    """Every outline section is given once, with a path or a reason that is not blank.

    A section of no outline, a section with both or neither of a path and a reason,
    a blank reason, a repeated section and a missing one each fail, naming the
    section, and a well-formed answer passes.
    """

    good = _answer(
        _section("u-p0000-002", "/properties/grades/items"),
        _section("u-p0001-001", None, "A list of contributors."),
        _section("u-p0001-003", "/properties/other_text"),
    )
    bad = _answer(
        _section("u-p0000-002", "/properties/grades/items", "Also left out."),
        _section("u-p0000-002", None, None),
        _section("u-p0001-001", None, "  "),
        _section("u-p0009-001", "/properties/grades"),
    )

    failures = check_sections(bad, document=_document())

    assert check_sections(good, document=_document()) == []
    assert [(failure.details["section"], failure.message) for failure in failures] == [
        (
            "u-p0000-002",
            "sections: sections[0] (u-p0000-002) has both a path and a reason. Give "
            "the JSON Pointer of the schema node it fills, or a reason to leave it "
            "out, and set the other to null",
        ),
        (
            "u-p0000-002",
            "sections: sections[1] (u-p0000-002) has neither a path nor a reason. "
            "Give the JSON Pointer of the schema node it fills, or a reason to leave "
            "it out",
        ),
        (
            "u-p0001-001",
            "sections: sections[2] (u-p0001-001) has a blank reason. Say why it is "
            "left out",
        ),
        (
            "u-p0009-001",
            "sections: sections[3] names u-p0009-001, which is not a section of the "
            "outline. Give only the outline's sections",
        ),
        (
            "u-p0000-002",
            "sections: u-p0000-002 is given 2 times in sections. Give each section "
            "once",
        ),
        (
            "u-p0001-003",
            "sections: u-p0001-003 is not in sections. Give every section of the "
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
