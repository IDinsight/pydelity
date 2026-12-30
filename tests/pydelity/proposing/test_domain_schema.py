"""Tests for the domain schema step: its requests, retries, providers and sources.

Each test runs pydelity against the stand-in provider server and checks the domain
schema's requests and the notes it writes. The scanned test PDF's canned proposal
maps both sections of its outline to record types of its schema.
"""

# Standard Library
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
from pydelity.errors import (
    BudgetExceededError,
    ConfigError,
    ProviderError,
    PydelityWarning,
    SchemaError,
)
from pydelity.proposing import domain_schema
from pydelity.proposing.prompts import (
    evidence_pack,
    mapper_instructions,
    proposer_instructions,
)
from pydelity.proposing.schemas import BeforeFirstHeadingAnswer, PartNote
from pydelity.proposing.validators import OTHER_TEXT_SCHEMA
from tests.fixtures.mock_providers import REFUSAL, MockProviders, RecordedRequest

# The 2-page scanned test PDF, with no text layer.
_SCAN = "irs_form_1040a_1965_scan.pdf"

# A mapping of the scanned PDF's outline to the user's schema, with the table under its
# second heading given a place of its own.
_MAPPING: dict[str, Any] = {
    "before_first_heading": None,
    "parts": [{"id": "u-p0001-006", "path": "/properties/lines/items"}],
    "sections": [
        {"path": "/properties/lines/items", "reason": None, "unit": "u-p0000-001"},
        {"path": None, "reason": "No dependents here.", "unit": "u-p0001-005"},
    ],
}

# A ``schema_proposed.json`` the user broke, with a syntax error at line 3, column 17.
_NOT_JSON = '{\n  "type": "object",\n  "properties": ,\n}\n'

# The OpenAI model the tests choose for the domain schema.
_OPENAI = "openai:gpt-6.2-astra"

# The proposal's rules for text printed more than once and for headings of lists and
# tables, in the order the proposer's instructions give them, between the rule on
# text to copy and the one on other text.
_PROPOSAL_RULES = (
    "Text to copy.",
    "Text printed more than once. When the document prints the same content in more "
    "than one language, give each language its own field for every text it prints in "
    "that language",
    "This holds for every field, list and record, not only for titles, so that no "
    "field holds the text of two languages.",
    "When the same value is printed in more than one place, say in the field's "
    "description which printed place fills it and whether a printed label before or "
    "around the value is part of the value.",
    "A value printed in more than one place keeps a field in each record type it "
    "belongs to",
    "Headings of lists and tables. Give each heading printed above a list or table a "
    "field of its own on the object that holds the list or table, outside the list's "
    "or table's items, so that no item has to hold the heading.",
    'Make it a string with "x-verbatim": true.',
    "A heading that already fills a field outside the items, such as the title of the "
    "record that holds the list or table, gets no second field.",
    "A heading whose section prints text of its own before its list, table or "
    "subsections, such as an introduction, titles a record of its own. It stays that "
    "record's title and gets no field on the object that holds the list or table.",
    "Other text.",
)

# A user's schema with an enum value the scanned PDF does not print, no place for
# text that fits no record type, an annotation pydelity does not use, an array keyed by
# a number the document need not print, and one keyed by position.
_USER_SCHEMA = {
    "additionalProperties": False,
    "properties": {
        "amounts": {
            "items": {
                "additionalProperties": False,
                "properties": {"cents": {"type": "integer"}},
                "required": ["cents"],
                "type": "object",
            },
            "type": "array",
            "x-key": ["cents"],
        },
        "lines": {
            "items": {
                "additionalProperties": False,
                "properties": {
                    "number": {"type": "string", "x-verbatim": True},
                    "status": {"enum": ["Never printed"], "type": "string"},
                },
                "required": ["number", "status"],
                "type": "object",
            },
            "type": "array",
            "x-key": ["number"],
            "x-source": "the tax office",
        },
        "signatures": {
            "items": {
                "additionalProperties": False,
                "properties": {"name": {"type": "string"}},
                "required": ["name"],
                "type": "object",
            },
            "type": "array",
            "x-key": "position",
        },
    },
    "required": ["amounts", "lines", "signatures"],
    "type": "object",
}


def _edit_proposed() -> bytes:
    """Edit ``out/schema_proposed.json`` as a user would, changing its description.

    Returns
    -------
    bytes
        The edited file's bytes.
    """

    path = Path("out/schema_proposed.json")
    schema = json.loads(path.read_text(encoding="utf-8"))
    schema["description"] = "The form's lines, as I want them."
    path.write_text(json.dumps(schema, indent=2), encoding="utf-8")
    return path.read_bytes()


def _holds_in_order(text: str, *, parts: tuple[str, ...]) -> bool:
    """Tell whether a text holds each part once, in the order given.

    Parameters
    ----------
    text
        The text to search.
    parts
        The parts, in the order they must appear.

    Returns
    -------
    bool
        Whether each part appears exactly once and each after the one before it.
    """

    if any(text.count(part) != 1 for part in parts):
        return False
    starts = [text.index(part) for part in parts]
    return starts == sorted(starts)


def _model_agents(mock: MockProviders, *, since: int = 0) -> list[str | None]:
    """List the agents of the model requests the stand-in received.

    Projection's requests and their reviews are left out, since these tests are about
    the steps before it.

    Parameters
    ----------
    mock
        The stand-in server.
    since
        How many of its requests to skip first.

    Returns
    -------
    list[str | None]
        Each model request's agent, in order.
    """

    return [
        request.agent
        for request in mock.requests[since:]
        if request.route == "model"
        and "projector" not in {request.agent, request.reviews}
    ]


def _pack_lines(text: str) -> list[dict[str, object]]:
    """Read the JSON lines of an evidence pack's text.

    Parameters
    ----------
    text
        The pack's text.

    Returns
    -------
    list[dict[str, object]]
        Each line that holds a JSON object, in order.
    """

    return [json.loads(line) for line in text.splitlines() if line.startswith("{")]


def _page_changed_later(answers: dict[str, object]) -> dict[str, object]:
    """Make page 2's heading read differently when the page is extracted again.

    Parameters
    ----------
    answers
        The scanned PDF's canned answers.

    Returns
    -------
    dict[str, object]
        The answers, with page 2's extraction answer first as canned, then with its
        heading's text changed.
    """

    pages = copy.deepcopy(answers["page_answers"])
    assert isinstance(pages, dict)
    first = pages[1]["extractor"]
    changed = copy.deepcopy(first)
    for item in changed["items"]:
        if item["ref"] == "h1":
            item["text"] += " (CONTINUED)"
    pages[1] = pages[1] | {"extractor": [first, changed]}
    return answers | {"page_answers": pages}


def _record(field: str) -> dict[str, object]:
    """Write an array of objects keyed by one printed field.

    Parameters
    ----------
    field
        The name of the items' one field, a string copied word for word.

    Returns
    -------
    dict[str, object]
        The array's schema.
    """

    return {
        "items": {
            "additionalProperties": False,
            "properties": {field: {"type": "string", "x-verbatim": True}},
            "required": [field],
            "type": "object",
        },
        "type": "array",
        "x-key": [field],
    }


def _schema_requests(mock: MockProviders) -> list[RecordedRequest]:
    """List the domain schema's model requests, its verifier's included.

    Parameters
    ----------
    mock
        The stand-in server.

    Returns
    -------
    list[RecordedRequest]
        The requests of the proposer, the mapper and the verifier reviewing either.
    """

    agents = {"mapper", "proposer"}
    return [
        request
        for request in mock.requests
        if request.agent in agents or request.reviews in agents
    ]


def _shortening_verdict(proposal: dict[str, Any]) -> dict[str, object]:
    """Write a verifier's verdict that shortens a proposal's description.

    Parameters
    ----------
    proposal
        The proposal answer the verifier reviews.

    Returns
    -------
    dict[str, object]
        A verdict that fails the proposal and corrects its description.
    """

    corrected = copy.deepcopy(proposal)
    corrected["domain_schema"]["description"] = "An income tax return form."
    return {
        "corrected": corrected,
        "passed": False,
        "problems": [{"description": "The description is too long.", "ref": None}],
    }


def _stop_first_proposal(
    stop: str, *, mock: MockProviders, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Stop the next proposal request with a provider error or Ctrl+C.

    Proposal requests after it are sent as usual.

    Parameters
    ----------
    stop
        ``provider error`` to make the provider reject the request, or
        ``interruption`` to press Ctrl+C as it is sent.
    mock
        The stand-in server.
    monkeypatch
        The test's monkeypatch, to wrap the proposal request.
    """

    ask_proposer = domain_schema.ask_proposer
    stopped: list[str] = []

    async def stop_once(*args: Any, **kwargs: Any) -> object:  # noqa: ANN401 - the request's arguments
        """Stop the first call, then send each later proposal request as usual."""

        if not stopped:
            stopped.append(stop)
            if stop == "interruption":
                raise KeyboardInterrupt
            mock.add_fault(
                message="The request is not valid.", route="model", status=400
            )
        return await ask_proposer(*args, **kwargs)

    monkeypatch.setattr(domain_schema, "ask_proposer", stop_once)


def _undo_correction(proposal: dict[str, Any]) -> tuple[bytes, int]:
    """Put the model's schema back in ``out/schema_proposed.json`` as a user would.

    The file must hold the verifier's kept correction first. The model's schema is
    written with another indent than pydelity's, so a file pydelity writes again has
    other bytes.

    Parameters
    ----------
    proposal
        The proposal answer whose schema the verifier corrected.

    Returns
    -------
    tuple[bytes, int]
        The file's bytes and modification time after the undo.
    """

    path = Path("out/schema_proposed.json")
    corrected = _shortening_verdict(proposal)["corrected"]
    assert isinstance(corrected, dict)
    assert json.loads(path.read_text(encoding="utf-8")) == corrected["domain_schema"]
    path.write_text(json.dumps(proposal["domain_schema"], indent=4), encoding="utf-8")
    return path.read_bytes(), path.stat().st_mtime_ns


def _unit_ref(unit_id: str) -> str:
    """Write the report's link to a unit's card.

    Parameters
    ----------
    unit_id
        The unit's ID.

    Returns
    -------
    str
        The link's HTML.
    """

    return f'<a class="ref" href="#unit-{unit_id}">{unit_id}</a>'


def _write_user_schema() -> Path:
    """Write the user's schema to ``my_schema.json``.

    Returns
    -------
    Path
        The file.
    """

    path = Path("my_schema.json")
    path.write_text(json.dumps(_USER_SCHEMA, indent=2), encoding="utf-8")
    return path


def test_a_box_part_sits_in_the_section_of_the_first_unit_it_holds(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A box in parts gets the heading path of the first unit of the reading flow in it.

    A box that opens with a section's heading sits in that section, whether the
    heading is at the top level or under another. A box whose first unit comes
    before the first heading has an empty path, and a box that holds no unit has
    none. The report shows each place, with "Before the first heading" only for the
    empty path.
    """

    page = page_answer(
        page_item(container="b1", text="Annual plan"),
        page_item(container="b2", label="Heading", role="heading", text="Grade 3"),
        page_item(container="b2", text="Learners read every day."),
        page_item(container="b3", label="Heading", role="heading", text="Term 1"),
        page_item(container="b3", text="Read a story aloud."),
    )
    page["containers"] = [
        {"box": [50, 50, 950, 200], "container": None, "label": "Cover", "ref": "b1"},
        {"box": [50, 250, 950, 850], "container": None, "label": "Grade", "ref": "b2"},
        {"box": [60, 500, 940, 800], "container": "b2", "label": "Term", "ref": "b3"},
        {"box": [50, 900, 950, 950], "container": None, "label": "Logo", "ref": "b4"},
    ]
    outline = {
        "left_out": [],
        "nodes": [
            {"parent": None, "unit": "u-p0000-002"},
            {"parent": "u-p0000-002", "unit": "u-p0000-004"},
        ],
        "unmatched": [],
    }
    boxes = ["c-p0000-c01", "c-p0000-c02", "c-p0000-c03", "c-p0000-c04"]
    proposal = {
        "before_first_heading": {"path": "/properties/other_text", "reason": None},
        "domain_schema": {
            "additionalProperties": False,
            "properties": {
                "grades": _record("name"),
                "other_text": OTHER_TEXT_SCHEMA,
                "terms": _record("term"),
            },
            "required": ["grades", "other_text", "terms"],
            "type": "object",
        },
        "parts": [{"id": box, "path": "/properties/other_text"} for box in boxes],
        "sections": [
            {"path": "/properties/grades/items", "reason": None, "unit": "u-p0000-002"},
            {"path": "/properties/terms/items", "reason": None, "unit": "u-p0000-004"},
        ],
    }

    assemble_pdf([page], outline_answers=[outline], proposal_answers=[proposal])

    notes = pydelity.load("out").schema_notes
    assert notes is not None
    assert [check.name for check in notes.checks if not check.passed] == []
    places = [[], ["Grade 3"], ["Grade 3", "Term 1"], None]
    assert notes.parts == [
        PartNote(heading_path=place, id=box, pages=[0], path="/properties/other_text")
        for box, place in zip(boxes, places, strict=True)
    ]
    saved = json.loads(Path("out/schema_notes.json").read_text(encoding="utf-8"))
    assert saved["parts"][3]["heading_path"] is None
    html = Path("out/report.html").read_text(encoding="utf-8")
    start = html.index('id="domain-schema-title"')
    section = html[start : html.index("</section>", start)]
    wheres = ["Before the first heading", "Grade 3", "Grade 3 / Term 1", "-"]
    for box, where in zip(boxes, wheres, strict=True):
        assert (
            f"<tr><td>{where}</td><td><code>{box}</code></td>"
            '<td><code dir="ltr">/properties/other_text</code></td></tr>'
        ) in section


def test_a_correction_saved_before_its_schema_is_written_is_used_on_resume(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
) -> None:
    """A run stopped before writing the verifier's correction leaves it for the next.

    The first run proposes a schema with the verifier off. The next run turns the
    verifier on, which shortens the proposal's description. Ctrl+C stops that run
    after the reviewed answer is saved and before ``schema_proposed.json`` holds the
    correction. The file still holds the first proposal as pydelity wrote it, so it
    is not the user's edit. The run after it uses the saved correction with no
    request and writes it to the file.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    verdict = _shortening_verdict(proposal)
    corrected = verdict["corrected"]
    assert isinstance(corrected, dict)
    mock = mock_providers(**answers, answer_verdicts={"proposer": verdict})
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False, schema_only=True)
    path = Path("out/schema_proposed.json")
    assert json.loads(path.read_text(encoding="utf-8")) == proposal["domain_schema"]
    advanced = {"schema": {"verify": True}}

    def stop(*args: object, **kwargs: object) -> None:
        """Press Ctrl+C instead of writing ``schema_proposed.json``."""

        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(domain_schema, "_write_proposed", stop)
        with pytest.raises(KeyboardInterrupt):
            pydelity.run(
                pdf, advanced=advanced, output_dir="out", pause=False, schema_only=True
            )

    assert _model_agents(mock)[-1] == "verifier"
    assert json.loads(path.read_text(encoding="utf-8")) == proposal["domain_schema"]
    sent = len(mock.requests)

    resumed = pydelity.run(
        pdf, advanced=advanced, output_dir="out", pause=False, schema_only=True
    )

    assert len(mock.requests) == sent
    assert resumed.schema_notes is not None
    assert resumed.schema_notes.schema_source == "proposed"
    assert resumed.schema_notes.domain_schema == corrected["domain_schema"]
    assert json.loads(path.read_text(encoding="utf-8")) == corrected["domain_schema"]


def test_a_failed_schema_request_stops_with_the_provider_s_error_and_keeps_the_rest(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A proposal request the provider rejects stops the run with `ProviderError`.

    The step writes no file, ``document.json`` is left as it was, and the next run
    reuses every earlier step and, before projection, asks only for the proposal.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, document_only=True, output_dir="out", pause=False)
    document = Path("out/document.json").read_bytes()
    mock.add_fault(message="The request is not valid.", route="model", status=400)

    with pytest.raises(ProviderError, match=r"HTTP 400 \(Bad Request\)") as raised:
        pydelity.run(pdf, output_dir="out", pause=False)
    assert "The request is not valid." not in str(raised.value)

    names = {path.name for path in Path("out").iterdir()}
    assert not names & {"schema_notes.json", "schema_proposed.json"}
    assert not list(Path("out").glob("schema/*.json"))
    assert Path("out/document.json").read_bytes() == document
    record = pydelity.load("out").record
    assert record is not None
    assert record.status == "failed"
    sent = len(mock.requests)

    retried = pydelity.run(pdf, output_dir="out", pause=False)

    assert _model_agents(mock, since=sent) == ["proposer"]
    assert retried.schema_notes is not None


def test_a_kept_correction_left_as_it_is_is_reused_with_no_request(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A ``schema_proposed.json`` holding the verifier's kept correction is pydelity's.

    The verifier shortens the proposal's description, the correction is kept, and
    the report's domain schema section says the verifier corrected the answer. A
    rerun with the same inputs takes the file for pydelity's proposal, sends no
    request, and leaves the correction in the file.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    verdict = _shortening_verdict(proposal)
    corrected = verdict["corrected"]
    assert isinstance(corrected, dict)
    mock = mock_providers(**answers, answer_verdicts={"proposer": verdict})
    pdf = pdf_path(_SCAN)
    advanced = {"schema": {"verify": True}}
    pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    assert json.loads(path.read_text(encoding="utf-8")) == corrected["domain_schema"]
    html = Path("out/report.html").read_text(encoding="utf-8")
    start = html.index('id="domain-schema-title"')
    assert (
        "<dt>Verifier</dt><dd>1 of 1 answers reviewed: 0 passed, 1 corrected, 0 "
        "listed for review</dd>"
    ) in html[start : html.index("</section>", start)]
    sent = len(mock.requests)

    again = pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)

    assert len(mock.requests) == sent
    assert again.schema_notes is not None
    assert again.schema_notes.schema_source == "proposed"
    assert again.schema_notes.domain_schema == corrected["domain_schema"]
    assert json.loads(path.read_text(encoding="utf-8")) == corrected["domain_schema"]


def test_a_mapping_failing_a_check_goes_back_and_is_kept_with_its_issue(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A mapping failing ``sections``, ``parts`` and ``paths`` is asked again, and kept.

    The second request names every failure of the first. The last mapping still
    leaves a section out, so it is kept with a review issue naming that section,
    and the run completes.
    """

    unknown_path = {
        "before_first_heading": None,
        "parts": [{"id": "u-p0000-001", "path": "/properties/lines/items"}],
        "sections": [
            {"path": "/properties/nope", "reason": None, "unit": "u-p0000-001"}
        ],
    }
    one_section = {
        "before_first_heading": None,
        "parts": [],
        "sections": [
            {"path": "/properties/lines/items", "reason": None, "unit": "u-p0000-001"}
        ],
    }
    mock = mock_providers(
        **canned_answers(_SCAN), mapping_answers=[unknown_path, one_section]
    )

    result = pydelity.run(
        pdf_path(_SCAN),
        advanced={"schema": {"check_retries": 1}},
        output_dir="out",
        pause=False,
        schema=_write_user_schema(),
    )

    first, retried = _schema_requests(mock)
    assert (first.agent, retried.agent) == ("mapper", "mapper")
    sent_back = "\n".join(retried.texts)
    assert "paths: sections[0] (u-p0000-001)" in sent_back
    assert "parts: parts[0] names u-p0000-001, the heading unit" in sent_back
    assert "sections: u-p0001-005 is not in sections" in sent_back
    notes = result.schema_notes
    assert notes is not None
    assert [(note.unit, note.path) for note in notes.sections] == [
        ("u-p0000-001", "/properties/lines/items")
    ]
    assert {(check.name, check.attempts, check.passed) for check in notes.checks} == {
        ("sections", 2, False),
        ("parts", 2, True),
        ("paths", 2, True),
    }
    assert result.record is not None
    assert result.record.status == "completed"
    (issue,) = [issue for issue in result.record.review if issue.step == "schema"]
    assert (issue.check, issue.details) == ("sections", {"section": "u-p0001-005"})
    assert notes.issues == [issue]


@pytest.mark.parametrize("supplied", [True, False], ids=["user-schema", "no-change"])
def test_a_pause_after_translation_shows_saved_notes_only_for_the_same_schema(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    supplied: bool,
) -> None:
    """Notes saved for the proposal are hidden at a pause once the user's schema is set.

    The first run proposes a schema. The next run asks for French with the pause on,
    so it pauses after translation, before the domain schema. Translations leave the
    evidence pack as it was. With the user's schema given, `load` shows no notes, and
    the run after the pause maps the user's schema. With nothing else changed, `load`
    shows the saved notes, and the run after the pause reuses them with no request.
    """

    mock = mock_providers(**canned_answers(_SCAN), mapping_answers=[_MAPPING])
    pdf = pdf_path(_SCAN)
    first = pydelity.run(pdf, output_dir="out", pause=False)
    schema = _write_user_schema() if supplied else None

    paused = pydelity.run(pdf, output_dir="out", schema=schema, translate_to="fr")

    assert paused.record is not None
    assert [(step.name, step.status) for step in paused.record.steps][-3:] == [
        ("translation", "completed"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    loaded = pydelity.load("out")
    assert loaded.domain is None
    assert loaded.schema_notes == (None if supplied else first.schema_notes)
    sent = len(mock.requests)

    resumed = pydelity.run(
        pdf, output_dir="out", pause=False, schema=schema, translate_to="fr"
    )

    assert _model_agents(mock, since=sent) == (["mapper"] if supplied else [])
    assert resumed.schema_notes is not None
    assert resumed.schema_notes.schema_source == ("user" if supplied else "proposed")


def test_a_proposal_failing_a_check_goes_back_with_its_failures_and_passes(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A proposal failing ``keys`` is asked again, naming the failure, and kept.

    The second proposal passes every check, so the notes list no issue and record
    two attempts for each check. With no instructions set for the step, neither
    request carries any.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    unkeyed = copy.deepcopy(proposal)
    del unkeyed["domain_schema"]["properties"]["lines"]["x-key"]
    mock = mock_providers(**answers | {"proposal_answers": [unkeyed, proposal]})

    result = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)

    first, retried = _schema_requests(mock)
    assert not any("keys: at /properties/lines" in text for text in first.texts)
    assert any("keys: at /properties/lines" in text for text in retried.texts)
    assert not any(
        "The user's instructions for this PDF" in text
        for request in (first, retried)
        for text in request.texts
    )
    notes = result.schema_notes
    assert notes is not None
    assert notes.issues == []
    assert {(check.name, check.attempts, check.passed) for check in notes.checks} == {
        (name, 2, True)
        for name in (
            "keywords",
            "keys",
            "printed_keys",
            "verbatim",
            "enums",
            "other_text",
            "sections",
            "parts",
            "paths",
            "reach",
        )
    }
    saved = json.loads(Path("out/schema_proposed.json").read_text(encoding="utf-8"))
    assert saved == proposal["domain_schema"]


def test_a_proposal_left_by_another_pdf_is_proposed_again_and_not_mapped_as_an_edit(  # noqa: PLR0913, PLR0917 - fixtures
    blank_pdf: Callable[..., Path],
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A new PDF in the folder gets its own proposal, not the last PDF's schema.

    The scanned PDF's run proposes a schema. A one-page PDF then runs in the same
    folder, with ``schema_proposed.json`` left as pydelity wrote it. The new PDF's
    schema comes from a new proposal and differs from the scanned PDF's. No mapping
    request is sent, since nobody edited the file.
    """

    mock_providers(**canned_answers(_SCAN))
    first = pydelity.run(
        pdf_path(_SCAN), output_dir="out", pause=False, schema_only=True
    )
    assert first.schema_notes is not None
    assert first.schema_notes.schema_source == "proposed"
    mock = mock_providers(
        answers=[survey_answer()],
        page_answers={0: {"extractor": page_answer(page_item(text="Another PDF"))}},
    )

    with pytest.warns(PydelityWarning, match="for another PDF"):
        second = pydelity.run(
            blank_pdf(1), output_dir="out", pause=False, schema_only=True
        )

    agents = [agent for agent in _model_agents(mock) if agent in {"mapper", "proposer"}]
    assert agents == ["proposer"]
    assert second.schema_notes is not None
    assert second.schema_notes.schema_source == "proposed"
    assert second.schema_notes.domain_schema != first.schema_notes.domain_schema


def test_a_proposal_maps_the_cover_and_places_a_unit_and_a_box_inside_a_box(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """The pack lists the boxes, and the proposal places the cover, a unit and a box.

    The cover comes before the first heading, and a table sits in a box inside
    another box. The pack lists each box with the box it sits in. The notes keep
    the cover's place and each part with its heading path and pages, and a part
    naming no unit or box is kept with a review issue, since no retry is allowed.
    The report shows each entry and the issue.
    """

    page = page_answer(
        page_item(text="Annual plan"),
        page_item(label="Heading", role="heading", text="Grade 3"),
        page_item(text="Learners read every day."),
        page_item("table", container="b2", table=table([["Term"], ["Term 1"]])),
    )
    page["containers"] = [
        {"box": [50, 50, 950, 950], "container": None, "label": "Plan", "ref": "b1"},
        {"box": [60, 60, 940, 940], "container": "b1", "label": "Grid", "ref": "b2"},
    ]
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-002"}],
        "unmatched": [],
    }
    proposal = {
        "before_first_heading": {"path": "/properties/cover", "reason": None},
        "domain_schema": {
            "additionalProperties": False,
            "properties": {
                "cover": {
                    "additionalProperties": False,
                    "properties": {"title": {"type": "string", "x-verbatim": True}},
                    "required": ["title"],
                    "type": "object",
                },
                "grades": _record("name"),
                "other_text": OTHER_TEXT_SCHEMA,
                "terms": _record("term"),
            },
            "required": ["cover", "grades", "other_text", "terms"],
            "type": "object",
        },
        "parts": [
            {"id": "u-p0000-003", "path": "/properties/other_text"},
            {"id": "c-p0000-c02", "path": "/properties/terms/items"},
            {"id": "u-p0009-001", "path": "/properties/other_text"},
        ],
        "sections": [
            {"path": "/properties/grades/items", "reason": None, "unit": "u-p0000-002"}
        ],
    }

    mock, document = assemble_pdf(
        [page],
        outline_answers=[outline],
        proposal_answers=[proposal],
        run={"advanced": {"schema": {"check_retries": 0}}},
    )

    (request,) = _schema_requests(mock)
    pack = evidence_pack(document)
    assert any(pack.text in text for text in request.texts)
    boxes = pack.text.split("The document's boxes, one per line:\n")[1]
    boxes = boxes.split("\nThe document's units in reading order")[0]
    assert _pack_lines(boxes) == [
        {"id": "c-p0000-c01", "parent": None, "label": "Plan", "pages": [0]},
        {"id": "c-p0000-c02", "parent": "c-p0000-c01", "label": "Grid", "pages": [0]},
    ]
    notes = pydelity.load("out").schema_notes
    assert notes is not None
    assert notes.before_first_heading == BeforeFirstHeadingAnswer(
        path="/properties/cover", reason=None
    )
    assert notes.parts == [
        PartNote(
            heading_path=["Grade 3"],
            id="u-p0000-003",
            pages=[0],
            path="/properties/other_text",
        ),
        PartNote(
            heading_path=["Grade 3"],
            id="c-p0000-c02",
            pages=[0],
            path="/properties/terms/items",
        ),
        PartNote(
            heading_path=None, id="u-p0009-001", pages=[], path="/properties/other_text"
        ),
    ]
    failed = {check.name for check in notes.checks if not check.passed}
    assert failed == {"parts"}
    (issue,) = notes.issues
    assert (issue.check, issue.details) == ("parts", {"part": "u-p0009-001"})
    html = Path("out/report.html").read_text(encoding="utf-8")
    start = html.index('id="domain-schema-title"')
    section = html[start : html.index("</section>", start)]
    assert "<dt>Before the first heading</dt><dd>mapped</dd>" in section
    assert "<dt>Units and boxes</dt><dd>3 placed on their own</dd>" in section
    for row in (
        ("Before the first heading", "-", "/properties/cover"),
        ("Grade 3", _unit_ref("u-p0000-003"), "/properties/other_text"),
        ("Grade 3", "<code>c-p0000-c02</code>", "/properties/terms/items"),
        ("-", _unit_ref("u-p0009-001"), "/properties/other_text"),
    ):
        where, part, path = row
        assert (
            f'<tr><td>{where}</td><td>{part}</td><td><code dir="ltr">{path}</code>'
            "</td></tr>"
        ) in section
    start = html.index('id="review-title"')
    review = html[start : html.index("</section>", start)]
    assert f"<tr><td>parts</td><td>{_unit_ref('u-p0009-001')}</td>" in review


def test_a_proposed_schema_of_unknown_origin_stops_the_run_and_is_left_as_it_is(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A ``schema_proposed.json`` that no saved run wrote stops the run before asking.

    The file is valid, but the output folder has no record of the run that made it.
    The error says to copy the file before it names ``--overwrite``, which would
    replace it. It says nothing about pages, since none are selected. The file is left
    as it is.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    path = Path("out/schema_proposed.json")
    path.parent.mkdir()
    path.write_text(json.dumps({"type": "object", "properties": {}}), encoding="utf-8")
    placed = (path.read_bytes(), path.stat().st_mtime_ns)

    with pytest.raises(ConfigError, match="Cannot confirm that") as raised:
        pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)

    before, command, _ = str(raised.value).partition("--overwrite --no-pause")
    assert command
    assert "Copy schema_proposed.json outside the output folder" in before
    assert "requires all pages" not in before
    assert not mock.requests
    assert (path.read_bytes(), path.stat().st_mtime_ns) == placed


def test_a_proposed_schema_that_is_not_json_stops_the_run_and_is_left_as_it_is(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """An edit that breaks ``schema_proposed.json`` stops the next run before asking.

    The error names the file, the line and column where the JSON breaks, and the
    ways on, the last being ``overwrite`` with the pause off. Before them it says to
    copy the file, since ``overwrite`` replaces it. The file is left as it is. A run
    with ``document_only`` does not read it, and ``overwrite`` with the pause off
    replaces it with a new proposal.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    path.write_text(_NOT_JSON, encoding="utf-8")
    broken = (path.read_bytes(), path.stat().st_mtime_ns)
    sent = len(mock.requests)

    with pytest.raises(ConfigError) as raised:
        pydelity.run(pdf, output_dir="out", pause=False)

    message = str(raised.value)
    assert f"The domain schema in {path.absolute()} cannot be used:" in message
    assert "- not valid JSON at line 3, column 17: " in message
    assert message.endswith(
        "This run left your edit unchanged. Copy schema_proposed.json outside the "
        "output folder before using overwrite. With overwrite on and no schema "
        "supplied, pydelity replaces any edits when it writes the new proposal, even "
        "if a later step fails. To go on, fix the file, delete it to drop your edit, "
        "or rerun with overwrite and the pause off (--overwrite --no-pause), which "
        "redoes every step."
    )
    assert len(mock.requests) == sent
    assert (path.read_bytes(), path.stat().st_mtime_ns) == broken

    pydelity.run(pdf, document_only=True, output_dir="out", pause=False)

    assert len(mock.requests) == sent
    assert path.read_bytes() == broken[0]

    replaced = pydelity.run(pdf, output_dir="out", overwrite=True, pause=False)

    assert _model_agents(mock, since=sent)[-1] == "proposer"
    assert replaced.schema_notes is not None
    assert json.loads(path.read_text(encoding="utf-8")) == (
        replaced.schema_notes.domain_schema
    )


def test_a_refused_proposal_stops_the_run_with_a_schema_error(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A refusal from the proposer stops the run with `SchemaError` naming the step.

    The run is recorded as failed, and the document it wrote stays for the next
    run.
    """

    mock_providers(**canned_answers(_SCAN) | {"proposal_answers": [REFUSAL]})

    with pytest.raises(SchemaError) as raised:
        pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)

    assert "Domain schema" in str(raised.value)
    assert "proposer" in str(raised.value)
    loaded = pydelity.load("out")
    assert loaded.record is not None
    assert loaded.record.status == "failed"
    assert loaded.document is not None
    assert loaded.schema_notes is None


def test_a_schema_request_that_could_pass_max_cost_needs_allowing(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A proposal that could take the folder over ``max_cost`` is not sent unasked.

    Without ``allow_over_max_cost`` the run warns, raises `BudgetExceededError` and
    sends nothing. With it, the run warns and makes the proposal.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    first = pydelity.run(pdf, document_only=True, output_dir="out", pause=False)
    assert first.record is not None
    max_cost = str(Decimal(first.record.cost.output_folder_usd) + Decimal("0.05"))
    sent = len(mock.requests)

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        pydelity.run(pdf, max_cost=max_cost, output_dir="out", pause=False)

    assert len(mock.requests) == sent

    with pytest.warns(PydelityWarning, match="could go over max_cost"):
        allowed = pydelity.run(
            pdf,
            allow_over_max_cost=True,
            max_cost=max_cost,
            output_dir="out",
            pause=False,
        )

    assert _model_agents(mock, since=sent) == ["proposer"]
    assert allowed.schema_notes is not None


def test_a_user_schema_for_a_document_with_no_units_needs_no_request(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
) -> None:
    """A document with no units and no sections has nothing to map to a user schema.

    No request is made, the notes hold no entry and no answer, and the report says
    that no verifier ran and that there is nothing to map.
    """

    outline = {"left_out": [], "nodes": [], "unmatched": []}
    schema = _write_user_schema()

    mock, document = assemble_pdf(
        [page_answer()], outline_answers=[outline], run={"schema": str(schema)}
    )

    assert (document.units, document.outline.nodes) == ([], [])
    assert "mapper" not in _model_agents(mock)
    assert "proposer" not in _model_agents(mock)
    notes = pydelity.load("out").schema_notes
    assert notes is not None
    assert (notes.schema_source, notes.answer) == ("user", None)
    assert (notes.before_first_heading, notes.parts, notes.sections) == (None, [], [])
    html = Path("out/report.html").read_text(encoding="utf-8")
    start = html.index('id="domain-schema-title"')
    section = html[start : html.index("</section>", start)]
    assert "<dt>Verifier</dt><dd>no verifier ran</dd>" in section
    assert "<p>The document has no sections and no text to map.</p>" in section
    assert "Model answer" not in section


def test_a_user_schema_set_or_removed_reruns_only_the_domain_schema(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """Setting a user schema maps the outline to it, and removing it reuses the rest.

    The user's schema has an enum value the document does not print, no place for
    text that fits no record type, an annotation pydelity does not use, a key the
    document need not print, a key by position, and record types no entry reaches.
    It is used as it is, with no check issue, and its file is never written. The
    mapping leaves out the dependents' section, so the review list gets one issue
    naming its heading, its page and the mapping's reason. Apart from projection's,
    only one mapping request goes to OpenAI, with the PDF and the schema, and every
    earlier step is reused. Without the setting, the saved proposal is used again
    with no request.
    """

    mock = mock_providers(**canned_answers(_SCAN), mapping_answers=[_MAPPING])
    pdf = pdf_path(_SCAN)
    advanced = {"schema": {"model": _OPENAI}}
    first = pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)
    proposed = Path("out/schema_proposed.json").read_bytes()
    user_file = _write_user_schema()
    written = (user_file.read_bytes(), user_file.stat().st_mtime_ns)
    sent = len(mock.requests)

    mapped = pydelity.run(
        pdf, advanced=advanced, output_dir="out", schema=user_file, pause=False
    )

    (request,) = [
        request
        for request in mock.requests[sent:]
        if request.route and request.agent != "projector"
    ]
    assert (request.agent, request.target, request.provider) == (
        "mapper",
        "mapping",
        "openai",
    )
    assert request.file_ids
    assert any("Never printed" in text for text in request.texts)
    assert mapped.record is not None
    assert [(step.name, step.status) for step in mapped.record.steps] == [
        ("survey", "reused"),
        ("extraction", "reused"),
        ("page_breaks", "reused"),
        ("assembly", "reused"),
        ("schema", "completed"),
        ("projection", "completed"),
    ]
    notes = mapped.schema_notes
    assert notes is not None
    assert (notes.schema_source, notes.schema_file) == (
        "user",
        str(user_file.absolute()),
    )
    assert notes.domain_schema == _USER_SCHEMA
    dependents = [
        "1040A U.S. Individual Income Tax Return (Less than $10,000 total income)",
        "14. DEPENDENTS OTHER THAN THOSE CLAIMED IN ITEM 13.",
    ]
    assert [
        (issue.check, issue.step, issue.page_index, issue.details, issue.message)
        for issue in notes.issues
    ] == [
        (
            "section_left_out",
            "schema",
            1,
            {
                "heading_path": dependents,
                "pages": [1],
                "reason": "No dependents here.",
                "unit": "u-p0001-005",
            },
            f"section_left_out: the schema leaves out the section '{dependents[0]} > "
            f"{dependents[1]}' on page 2, with reason 'No dependents here.'",
        )
    ]
    assert [issue for issue in mapped.record.review if issue.step == "schema"] == (
        notes.issues
    )
    assert [(note.unit, note.path, note.reason) for note in notes.sections] == [
        ("u-p0000-001", "/properties/lines/items", None),
        ("u-p0001-005", None, "No dependents here."),
    ]
    assert [(part.id, part.path) for part in notes.parts] == [
        ("u-p0001-006", "/properties/lines/items")
    ]
    assert [check.name for check in notes.checks] == ["sections", "parts", "paths"]
    assert (user_file.read_bytes(), user_file.stat().st_mtime_ns) == written
    assert Path("out/schema_proposed.json").read_bytes() == proposed
    sent = len(mock.requests)

    removed = pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)

    assert len(mock.requests) == sent
    assert removed.record is not None
    assert [step.status for step in removed.record.steps[:4]] == ["reused"] * 4
    assert removed.schema_notes is not None
    assert removed.schema_notes.schema_source == "proposed"
    assert first.schema_notes is not None
    assert removed.schema_notes.sections == first.schema_notes.sections


def test_an_edit_is_kept_and_mapped_after_a_refused_overwrite(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """An ``overwrite`` run that fails keeps the user's edit for the next run to map.

    The proposer refuses the new proposal. The edited ``schema_proposed.json`` keeps
    its bytes and modification time, and the next run maps the outline to it.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    mock = mock_providers(
        **answers | {"proposal_answers": [proposal, REFUSAL]},
        mapping_answers=[_MAPPING],
    )
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    edited = (_edit_proposed(), path.stat().st_mtime_ns)

    with pytest.raises(SchemaError):
        pydelity.run(pdf, output_dir="out", overwrite=True, pause=False)

    assert (path.read_bytes(), path.stat().st_mtime_ns) == edited
    sent = len(mock.requests)

    mapped = pydelity.run(pdf, output_dir="out", pause=False)

    assert _model_agents(mock, since=sent) == ["mapper"]
    assert mapped.schema_notes is not None
    assert mapped.schema_notes.schema_source == "edited"
    assert path.read_bytes() == edited[0]


def test_an_edited_proposal_is_mapped_again_and_kept_after_the_document_changes(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """An edited ``schema_proposed.json`` becomes the user's schema and is kept.

    The next run maps the outline to it with no proposal. Once page 2 is extracted
    again with other text, the outline is mapped to it again, and the file is never
    written.
    """

    mock = mock_providers(
        **_page_changed_later(canned_answers(_SCAN)), mapping_answers=[_MAPPING]
    )
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    edited = _edit_proposed()
    sent = len(mock.requests)

    mapped = pydelity.run(pdf, output_dir="out", pause=False)

    assert _model_agents(mock, since=sent) == ["mapper"]
    assert mapped.schema_notes is not None
    assert (mapped.schema_notes.schema_source, mapped.schema_notes.schema_file) == (
        "edited",
        "schema_proposed.json",
    )
    assert mapped.schema_notes.domain_schema == json.loads(edited)
    Path("out/pages/0001.json").unlink()
    sent = len(mock.requests)

    changed = pydelity.run(pdf, output_dir="out", pause=False)

    agents = _model_agents(mock, since=sent)
    assert (agents[-1], agents.count("mapper"), agents.count("proposer")) == (
        "mapper",
        1,
        0,
    )
    assert changed.schema_notes is not None
    assert changed.schema_notes.schema_source == "edited"
    assert changed.schema_notes.inputs != mapped.schema_notes.inputs
    assert path.read_bytes() == edited


def test_an_outline_with_no_sections_still_gets_a_schema_and_notes(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> None:
    """A document without headings has all its text placed as text before a heading.

    The proposal gives that text a place and the notes list no section. With a
    user's schema, one mapping request says where that text goes.
    """

    outline = {"left_out": [], "nodes": [], "unmatched": []}

    mock, document = assemble_pdf(
        [page_answer(page_item(text="Only one sentence."))], outline_answers=[outline]
    )

    assert document.outline.nodes == []
    assert _model_agents(mock).count("proposer") == 1
    proposed = pydelity.load("out").schema_notes
    assert proposed is not None
    assert proposed.sections == []
    assert proposed.before_first_heading is not None
    assert proposed.before_first_heading.path == "/properties/other_text"
    assert "other_text" in proposed.domain_schema["properties"]  # ty: ignore[unsupported-operator]
    sent = len(mock.requests)

    user = pydelity.run(
        Path("blank.pdf"), output_dir="out", pause=False, schema=_write_user_schema()
    )

    assert _model_agents(mock, since=sent) == ["mapper"]
    notes = user.schema_notes
    assert notes is not None
    assert (notes.schema_source, notes.sections) == ("user", [])
    assert notes.before_first_heading is not None
    assert notes.before_first_heading.reason == "Left out by the mock provider."
    assert notes.answer is not None
    assert notes.issues == []


@pytest.mark.parametrize(
    ("stop", "raised"),
    [
        ("interruption", KeyboardInterrupt),
        ("provider error", ProviderError),
        ("refusal", SchemaError),
    ],
    ids=["interruption", "provider-error", "refusal"],
)
def test_an_overwrite_stopped_during_its_proposal_leaves_no_file_of_pydelity_s(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
    raised: type[BaseException],
    stop: str,
) -> None:
    """An ``overwrite`` run stopped during its proposal request removes pydelity's file.

    ``schema_proposed.json`` held pydelity's proposal. After the stopped run it is
    gone and ``schema/`` is empty, so the next run proposes again instead of taking
    the old file for the user's edit.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    if stop == "refusal":
        answers |= {"proposal_answers": [proposal, REFUSAL, proposal]}
    mock = mock_providers(**answers)
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    if stop != "refusal":
        _stop_first_proposal(stop, mock=mock, monkeypatch=monkeypatch)

    with pytest.raises(raised):
        pydelity.run(pdf, output_dir="out", overwrite=True, pause=False)

    assert not Path("out/schema_proposed.json").exists()
    assert not list(Path("out/schema").glob("*.json"))
    sent = len(mock.requests)

    proposed = pydelity.run(pdf, output_dir="out", pause=False)

    assert _model_agents(mock, since=sent) == ["proposer"]
    assert proposed.schema_notes is not None
    assert proposed.schema_notes.schema_source == "proposed"
    saved = json.loads(Path("out/schema_proposed.json").read_text(encoding="utf-8"))
    assert saved == proposal["domain_schema"]


def test_an_overwrite_with_the_pause_on_keeps_a_proposed_schema_that_is_not_json(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """An ``overwrite`` run with the pause on leaves a broken ``schema_proposed.json``.

    The run redoes the survey and pauses before the domain schema. The file keeps its
    bytes and modification time, and the next run without ``overwrite`` stops before
    any request with the error that names ``--overwrite --no-pause``.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    path.write_text(_NOT_JSON, encoding="utf-8")
    broken = (path.read_bytes(), path.stat().st_mtime_ns)
    sent = len(mock.requests)

    paused = pydelity.run(pdf, output_dir="out", overwrite=True)

    assert paused.record is not None
    assert paused.record.status == "paused"
    assert [(step.name, step.status) for step in paused.record.steps][-2:] == [
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert paused.schema_notes is None
    assert _model_agents(mock, since=sent) == ["surveyor"]
    assert (path.read_bytes(), path.stat().st_mtime_ns) == broken
    sent = len(mock.requests)

    with pytest.raises(ConfigError, match=r"\(--overwrite --no-pause\)"):
        pydelity.run(pdf, output_dir="out")

    assert len(mock.requests) == sent
    assert (path.read_bytes(), path.stat().st_mtime_ns) == broken


def test_an_overwrite_with_the_pause_on_keeps_an_edit_for_the_next_run_to_map(
    canned_answers: Callable[[str], dict[str, object]],
    log_messages: list[tuple[str, str]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """An ``overwrite`` run with the pause on leaves the user's edit to be mapped.

    The run redoes the survey and pauses before the domain schema. It says to turn
    ``overwrite`` off before the next run. The edited ``schema_proposed.json`` keeps
    its bytes and modification time, and the next run without ``overwrite`` maps the
    outline to it instead of proposing.
    """

    mock = mock_providers(**canned_answers(_SCAN), mapping_answers=[_MAPPING])
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    edited = (_edit_proposed(), path.stat().st_mtime_ns)
    sent = len(mock.requests)

    paused = pydelity.run(pdf, output_dir="out", overwrite=True)

    assert paused.record is not None
    assert paused.record.status == "paused"
    assert paused.schema_notes is None
    assert _model_agents(mock, since=sent) == ["surveyor"]
    assert (path.read_bytes(), path.stat().st_mtime_ns) == edited
    (advice,) = [
        message for _, message in log_messages if message.startswith("Paused after")
    ]
    assert "With overwrite on, paid work starts again at the survey" in advice
    assert advice.endswith("Then run pydelity again to extract the pages.")
    sent = len(mock.requests)

    mapped = pydelity.run(pdf, output_dir="out")

    assert _model_agents(mock, since=sent) == ["mapper"]
    assert mapped.schema_notes is not None
    assert mapped.schema_notes.schema_source == "edited"
    assert mapped.schema_notes.domain_schema == json.loads(edited[0])
    assert (path.read_bytes(), path.stat().st_mtime_ns) == edited


def test_an_undone_correction_is_kept_and_mapped_after_a_refused_overwrite(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """An ``overwrite`` run that fails keeps the user's undo of the verifier's fix.

    The user puts the model's schema back over the kept correction, and the proposer
    refuses the ``overwrite`` run's new proposal. The file keeps its bytes and
    modification time, and the next run maps the outline to it.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    mock = mock_providers(
        **answers | {"proposal_answers": [proposal, REFUSAL]},
        answer_verdicts={"proposer": _shortening_verdict(proposal)},
        mapping_answers=[_MAPPING],
    )
    pdf = pdf_path(_SCAN)
    advanced = {"schema": {"verify": True}}
    pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    undone = _undo_correction(proposal)

    with pytest.raises(SchemaError):
        pydelity.run(
            pdf, advanced=advanced, output_dir="out", overwrite=True, pause=False
        )

    assert (path.read_bytes(), path.stat().st_mtime_ns) == undone
    sent = len(mock.requests)

    mapped = pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)

    assert _model_agents(mock, since=sent) == ["mapper", "verifier"]
    assert mapped.schema_notes is not None
    assert mapped.schema_notes.schema_source == "edited"
    assert path.read_bytes() == undone[0]


def test_changing_the_step_s_effort_asks_for_a_new_proposal(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A new ``advanced.schema.effort`` proposes again and reuses every earlier step."""

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    sent = len(mock.requests)

    changed = pydelity.run(
        pdf, advanced={"schema": {"effort": "low"}}, output_dir="out", pause=False
    )

    assert _model_agents(mock, since=sent) == ["proposer"]
    assert changed.record is not None
    assert [(step.name, step.status) for step in changed.record.steps] == [
        ("survey", "reused"),
        ("extraction", "reused"),
        ("page_breaks", "reused"),
        ("assembly", "reused"),
        ("schema", "completed"),
        ("projection", "completed"),
    ]


def test_damaged_notes_are_warned_and_written_again_without_a_request(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A ``schema_notes.json`` that does not read is warned and made again.

    The saved proposal is used, so no request is made, and the new notes match the
    first run's.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    first = pydelity.run(pdf, output_dir="out", pause=False)
    Path("out/schema_notes.json").write_text("{not json", encoding="utf-8")
    sent = len(mock.requests)

    with pytest.warns(PydelityWarning, match=r"schema_notes\.json"):
        again = pydelity.run(pdf, output_dir="out", pause=False)

    assert len(mock.requests) == sent
    assert again.record is not None
    assert [(warning.code, warning.details) for warning in again.record.warnings] == [
        ("damaged_output", {"file": "schema_notes.json"})
    ]
    assert first.schema_notes is not None
    assert again.schema_notes is not None
    assert again.schema_notes.sections == first.schema_notes.sections
    assert pydelity.load("out").schema_notes == again.schema_notes


def test_load_leaves_out_notes_made_from_another_document(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`load` returns the notes only while they were made from its document.

    After page 2 is extracted again with other text and the document is made again
    with ``document_only``, the notes on disk are from the old document, so `load`
    leaves them out.
    """

    mock_providers(**_page_changed_later(canned_answers(_SCAN)))
    pdf = pdf_path(_SCAN)
    first = pydelity.run(pdf, output_dir="out", pause=False)
    assert pydelity.load("out").schema_notes == first.schema_notes
    Path("out/pages/0001.json").unlink()

    second = pydelity.run(pdf, document_only=True, output_dir="out", pause=False)

    loaded = pydelity.load("out")
    assert second.document is not None
    assert loaded.document == second.document != first.document
    assert Path("out/schema_notes.json").is_file()
    assert loaded.schema_notes is None


def test_overwrite_replaces_an_edited_proposal_with_a_new_one(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """``overwrite`` proposes afresh, replacing the user's edit and saved answers."""

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    mock = mock_providers(**answers)
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    _edit_proposed()
    sent = len(mock.requests)

    replaced = pydelity.run(pdf, output_dir="out", overwrite=True, pause=False)

    assert _model_agents(mock, since=sent)[-1] == "proposer"
    assert replaced.schema_notes is not None
    assert replaced.schema_notes.schema_source == "proposed"
    saved = json.loads(Path("out/schema_proposed.json").read_text(encoding="utf-8"))
    assert saved == proposal["domain_schema"]
    assert len(list(Path("out/schema").glob("proposal-*.json"))) == 1


@pytest.mark.parametrize(
    ("agent", "edit", "source"),
    [("proposer", False, "proposed"), ("mapper", True, "edited")],
    ids=["proposal", "edit"],
)
def test_overwrite_with_a_user_schema_removes_only_pydelity_s_proposal(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    agent: str,
    canned_answers: Callable[[str], dict[str, object]],
    edit: bool,
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    source: str,
) -> None:
    """``overwrite`` with ``schema`` set removes pydelity's proposal and keeps an edit.

    The run maps the outline to the user's schema. The next run without ``schema``
    proposes again when ``schema_proposed.json`` was pydelity's, and maps the user's
    edit, its bytes unchanged, when it was edited.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    mock = mock_providers(**answers, mapping_answers=[_MAPPING])
    pdf = pdf_path(_SCAN)
    pydelity.run(pdf, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    edited = _edit_proposed() if edit else None

    mapped = pydelity.run(
        pdf, output_dir="out", overwrite=True, pause=False, schema=_write_user_schema()
    )

    assert mapped.schema_notes is not None
    assert mapped.schema_notes.schema_source == "user"
    assert (path.read_bytes() if path.exists() else None) == edited
    sent = len(mock.requests)

    later = pydelity.run(pdf, output_dir="out", pause=False)

    assert _model_agents(mock, since=sent) == [agent]
    assert later.schema_notes is not None
    assert later.schema_notes.schema_source == source
    expected = json.loads(edited) if edited else proposal["domain_schema"]
    assert json.loads(path.read_text(encoding="utf-8")) == expected


def test_styles_and_fills_reach_the_proposal_and_its_enum_check_reads_only_text(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """With ``styles`` on, the evidence pack shows styles and fills, and checks pass.

    A table's pink cell and its bold red ``URGENT`` reach the proposer in the pack,
    and its instructions say a field may hold what a style or fill means. A
    proposal with a field for the fill and an enum of the styled word passes every
    check on its first answer.
    """

    grid: dict[str, Any] = table(
        [["Sign", "Action"], ["Chest indrawing", "Refer URGENT"]]
    )
    grid["rows"][1][0]["fill"] = "#F4B6C2"
    grid["rows"][1][1]["styles"] = [
        style_piece("Refer "),
        style_piece("URGENT", bold=True, color="#C00000"),
    ]
    page = page_answer(
        page_item(label="Heading", role="heading", text="Danger signs"),
        page_item("table", table=grid),
    )
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-001"}],
        "unmatched": [],
    }
    signs: dict[str, Any] = _record("sign")
    signs["items"]["properties"] |= {
        "row_color": {
            "description": "The fill printed behind the sign's cell, as #rrggbb.",
            "type": "string",
        },
        "urgency": {"enum": ["URGENT"], "type": "string"},
    }
    proposal = {
        "before_first_heading": None,
        "domain_schema": {
            "additionalProperties": False,
            "properties": {"other_text": OTHER_TEXT_SCHEMA, "signs": signs},
            "required": ["other_text", "signs"],
            "type": "object",
        },
        "parts": [],
        "sections": [
            {"path": "/properties/signs/items", "reason": None, "unit": "u-p0000-001"}
        ],
    }

    mock, _ = assemble_pdf(
        [page],
        outline_answers=[outline],
        proposal_answers=[proposal],
        run={"schema_only": True, "styles": True},
    )

    (request,) = [r for r in mock.requests if r.agent == "proposer"]
    assert any(
        "Styles and fills. The styles and fills the lines give are printed too." in text
        for text in request.texts
    )
    lines: list[dict[str, Any]] = [
        line
        for text in request.texts
        for line in _pack_lines(text)
        if line.get("unit") == "u-p0000-002"
    ]
    (line,) = lines
    cells = [cell for row in line["rows"] for cell in row]
    assert cells[2]["fill"] == "#f4b6c2"
    assert cells[3]["styles"] == [{"text": "URGENT", "bold": True, "color": "#c00000"}]
    notes = pydelity.load("out").schema_notes
    assert notes is not None
    assert "enums" in {check.name for check in notes.checks}
    assert all(check.passed and check.attempts == 1 for check in notes.checks)


def test_the_instructions_leave_furniture_out_of_the_text_before_any_heading() -> None:
    """The proposer's and mapper's instructions count no page furniture there.

    The text before the first heading is the units of the reading flow with no
    section that are not a section's heading. Page furniture, such as a logo above
    the first heading, never goes with that text and needs an entry of its own or its
    box's. The verifiers' instructions quote these.
    """

    for instructions in (
        proposer_instructions(None, styles=False),
        mapper_instructions(None, styles=False),
    ):
        assert (
            "The units in reading order that have no section and are not a section's "
            "heading are the text before the first heading"
        ) in instructions
        assert "Page furniture is never part of it." in instructions
        assert (
            "set before_first_heading to null, even when some page furniture has no "
            "section"
        ) in instructions
        assert (
            "Page furniture outside the reading flow needs its own entry or a box "
            "entry."
        ) in instructions
        assert "unit lines with no section" not in instructions


def test_the_proposal_and_its_verifier_ask_for_a_field_per_language_and_per_heading(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """The proposer's and its verifier's requests carry both proposal rules.

    With no instructions of the user's, the proposer's request asks for a field per
    language for text printed in more than one language, for a description that
    names the printed place of a value printed in more than one place, and for a
    field outside a list's or table's items for the heading printed above it, after
    the rule on text to copy and before the one on other text. The verifier's
    request holds the same rules, as it checks the proposal against them.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    pydelity.run(
        pdf_path(_SCAN),
        advanced={"schema": {"verify": True}},
        output_dir="out",
        pause=False,
    )

    schema = _schema_requests(mock)
    assert [(request.agent, request.reviews) for request in schema] == [
        ("proposer", None),
        ("verifier", "proposer"),
    ]
    for request in schema:
        (instructions,) = (
            text for text in request.texts if text.count("Text to copy.") == 1
        )
        assert _holds_in_order(instructions, parts=_PROPOSAL_RULES)


def test_the_proposal_and_its_verifier_run_on_openai(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """With an OpenAI model and the step's verifier on, both requests go to OpenAI.

    Both carry the PDF and the step's effort. The verifier passes the proposal, so
    the notes say it was verified, and the ledger records each request under the
    step with its agent and provider.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    result = pydelity.run(
        pdf_path(_SCAN),
        advanced={"schema": {"effort": "low", "model": _OPENAI, "verify": True}},
        output_dir="out",
        pause=False,
    )

    assert [
        (request.agent, request.reviews, request.provider)
        for request in _schema_requests(mock)
    ] == [("proposer", None, "openai"), ("verifier", "proposer", "openai")]
    assert all(request.file_ids for request in _schema_requests(mock))
    assert all(
        '"effort": "low"' in json.dumps(request.body)
        for request in _schema_requests(mock)
    )
    assert result.schema_notes is not None
    assert result.schema_notes.verified
    assert sorted(
        (entry.agent, entry.provider)
        for entry in result.ledger
        if entry.step == "schema"
    ) == [("proposer", "openai"), ("verifier", "openai")]


def test_the_proposal_request_carries_the_printed_document_and_the_survey_s_upload(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    table: Callable[..., dict[str, object]],
) -> None:
    """The proposal request holds the evidence pack and names the survey's upload.

    The pack lists the outline, every unit in reading order with its content as
    printed, a table cell by cell and a figure with its description and its printed
    text, then the page furniture outside the reading flow. It holds no plain
    version or translation, and a figure's description is not printed text.
    """

    figure = {
        "cell": None,
        "description": "A drawing of a sun.",
        "description_language": "en",
        "text": "Sunny days",
    }
    furniture = {"label": "Page furniture", "role": "artifact"}
    pages = [
        page_answer(
            page_item(label="Heading", role="heading", text="Grade 3"),
            page_item("table", table=table([["Term", "Topic"], ["Term 1", "Phonics"]])),
            page_item("figure", figure=figure, label="Figure"),
            page_item(text="Page 1", **furniture),
        ),
        page_answer(
            page_item(text="The details of term 1."),
            page_item(text="Page 2", **furniture),
        ),
    ]
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-001"}],
        "unmatched": [],
    }

    mock, document = assemble_pdf(
        pages,
        outline_answers=[outline],
        plain_texts={"The details of term 1.": "Plain details."},
        run={"translate_to": "fr"},
    )

    pack = evidence_pack(document)
    (request,) = _schema_requests(mock)
    assert any(pack.text in text for text in request.texts)
    lines = _pack_lines(pack.text)
    assert lines[0] == {"heading": "Grade 3", "parent": None, "section": "u-p0000-001"}
    units = {line["unit"]: line for line in lines[1:]}
    assert [(line["unit"], line["kind"]) for line in lines[1:]] == [
        ("u-p0000-001", "text"),
        ("u-p0000-002", "table"),
        ("u-p0000-003", "figure"),
        ("u-p0001-001", "text"),
        ("u-p0000-004", "text"),
        ("u-p0001-002", "text"),
    ]
    assert [
        [cell["text"] for cell in row]
        for row in units["u-p0000-002"]["rows"]  # ty: ignore[not-iterable]
    ] == [["Term", "Topic"], ["Term 1", "Phonics"]]
    assert (units["u-p0000-003"]["description"], units["u-p0000-003"]["text"]) == (
        "A drawing of a sun.",
        "Sunny days",
    )
    assert units["u-p0001-001"]["section"] == "u-p0000-001"
    assert (units["u-p0000-004"]["text"], units["u-p0001-002"]["text"]) == (
        "Page 1",
        "Page 2",
    )
    assert "Plain details." not in pack.text
    assert "[fr]" not in pack.text
    assert {"Sunny days", "Term 1", "Page 2"} <= set(pack.printed)
    assert "A drawing of a sun." not in pack.printed
    (survey,) = [request for request in mock.requests if request.agent == "surveyor"]
    assert request.file_ids == survey.file_ids != []
    assert [request.route for request in mock.requests].count("upload") == 1


def test_the_proposer_s_text_form_holds_both_rules_and_the_mapper_s_holds_neither() -> (
    None
):
    """The text form of the proposer's instructions has both rules, the mapper none.

    When a PDF is too long for one request, the proposal and its verifier get the
    text form of the instructions, which holds both rules in the same place. The
    mapper fits a user's schema, which is never changed, so neither form of its
    instructions asks for a field per language or for a heading's field.
    """

    assert _holds_in_order(
        proposer_instructions(None, as_text=True, styles=False),
        parts=_PROPOSAL_RULES,
    )
    for instructions in (
        mapper_instructions(None, styles=False),
        mapper_instructions(None, as_text=True, styles=False),
    ):
        assert not any(rule in instructions for rule in _PROPOSAL_RULES[1:-1])


def test_the_proposal_s_reviewer_gets_the_instructions_once_and_the_answer_last(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """The user's instructions appear once per request, and the answer comes last.

    The proposer and its verifier each get the step's instructions once. The
    verifier's message holds the document's text before the answer to review.
    """

    mine = "Name each record type after a printed heading."
    mock = mock_providers(**canned_answers(_SCAN))

    result = pydelity.run(
        pdf_path(_SCAN),
        advanced={"schema": {"instructions": mine, "verify": True}},
        output_dir="out",
        pause=False,
    )

    proposal, review = ("\n".join(r.texts) for r in _schema_requests(mock))
    assert (proposal.count(mine), review.count(mine)) == (1, 1)
    assert result.document is not None
    pack = evidence_pack(result.document).text
    assert "The answer to review:" not in proposal
    assert review.index(pack) < review.index("The answer to review:")


def test_the_step_s_instructions_reach_only_its_proposer_and_verifier(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """The domain schema's instructions go to its requests, and no other step's do.

    Assembly's instructions reach no domain schema request, and the domain schema's
    reach no request of an earlier step.
    """

    mine = "Name each record type after a printed heading."
    theirs = "Headings are printed in bold."
    mock = mock_providers(**canned_answers(_SCAN))

    pydelity.run(
        pdf_path(_SCAN),
        advanced={
            "assembly": {"instructions": theirs},
            "schema": {"instructions": mine, "verify": True},
        },
        output_dir="out",
        pause=False,
    )

    schema = _schema_requests(mock)
    others = [
        request
        for request in mock.requests
        if request.route == "model" and request not in schema
    ]
    assert [(request.agent, request.reviews) for request in schema] == [
        ("proposer", None),
        ("verifier", "proposer"),
    ]
    assert all(any(mine in text for text in request.texts) for request in schema)
    assert not any(theirs in text for request in schema for text in request.texts)
    assert any(theirs in text for request in others for text in request.texts)
    assert not any(mine in text for request in others for text in request.texts)


def test_turning_the_verifier_on_later_reviews_the_saved_mapping_and_keeps_its_fix(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """The verifier turned on later reviews the saved mapping, asking for no new one.

    Its first correction names a path the schema lacks, so it is sent back. The
    second correction passes the checks and is kept, with no review issue.
    """

    def verdict(path: str) -> dict[str, object]:
        """Write a verdict that maps page 2's section to this path."""

        corrected = copy.deepcopy(_MAPPING)
        corrected["sections"][1] |= {"path": path, "reason": None}
        return {
            "corrected": corrected,
            "passed": False,
            "problems": [
                {"description": "The dependents are lines.", "ref": "u-p0001-005"}
            ],
        }

    mock = mock_providers(
        **canned_answers(_SCAN),
        answer_verdicts={
            "mapper": [verdict("/properties/missing"), verdict("/properties/lines")]
        },
        mapping_answers=[_MAPPING],
    )
    pdf = pdf_path(_SCAN)
    user_file = _write_user_schema()
    pydelity.run(pdf, output_dir="out", pause=False, schema=user_file)
    sent = len(mock.requests)

    reviewed = pydelity.run(
        pdf,
        advanced={"schema": {"verify": True}},
        output_dir="out",
        pause=False,
        schema=user_file,
    )

    later = [request for request in _schema_requests(mock) if request.reviews]
    assert _model_agents(mock, since=sent) == ["verifier", "verifier"]
    assert [request.reviews for request in later] == ["mapper", "mapper"]
    assert any("/properties/missing" in text for text in later[1].texts)
    notes = reviewed.schema_notes
    assert notes is not None
    assert notes.verified
    assert [(note.unit, note.path) for note in notes.sections] == [
        ("u-p0000-001", "/properties/lines/items"),
        ("u-p0001-005", "/properties/lines"),
    ]
    assert notes.issues == []


def test_undoing_the_verifier_s_correction_by_hand_is_mapped_as_the_user_s_edit(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """Putting the model's schema back over the verifier's kept correction is an edit.

    The verifier shortens the proposal's description, and the correction is kept in
    ``schema_proposed.json``. The user puts the model's schema back by hand. The next
    run maps the outline to it with no proposal and leaves the file as it is, and the
    run after that reuses the mapping.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    mock = mock_providers(
        **answers,
        answer_verdicts={"proposer": _shortening_verdict(proposal)},
        mapping_answers=[_MAPPING],
    )
    pdf = pdf_path(_SCAN)
    advanced = {"schema": {"verify": True}}
    pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)
    path = Path("out/schema_proposed.json")
    undone = _undo_correction(proposal)
    sent = len(mock.requests)

    mapped = pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)

    assert _model_agents(mock, since=sent) == ["mapper", "verifier"]
    assert mapped.schema_notes is not None
    assert mapped.schema_notes.schema_source == "edited"
    assert mapped.schema_notes.domain_schema == proposal["domain_schema"]
    assert (path.read_bytes(), path.stat().st_mtime_ns) == undone
    sent = len(mock.requests)

    again = pydelity.run(pdf, advanced=advanced, output_dir="out", pause=False)

    assert len(mock.requests) == sent
    assert again.schema_notes is not None
    assert again.schema_notes.schema_source == "edited"
    assert (path.read_bytes(), path.stat().st_mtime_ns) == undone
