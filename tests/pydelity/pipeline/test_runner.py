"""Tests for runs over time: reuse, reruns, damaged outputs, failures and safety.

Each test runs pydelity more than once on one output folder, against the stand-in
provider server, and checks what the later run reuses or redoes.
"""

# Standard Library
import json

from collections.abc import Callable
from pathlib import Path

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.errors import OutputError, PydelityWarning, SurveyError
from tests.fixtures.mock_providers import MockProviders

# The 2-page scanned test PDF, with no text layer.
_SCAN = "irs_form_1040a_1965_scan.pdf"


def _model_requests(mock: MockProviders) -> int:
    """Count the model requests the stand-in received.

    Parameters
    ----------
    mock
        The stand-in server.

    Returns
    -------
    int
        How many model requests it received.
    """

    return sum(1 for request in mock.requests if request.route == "model")


def test_a_failed_survey_saves_no_survey_and_its_spend_counts_next_time(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A survey that fails leaves valid files, no ``pdf_survey.json`` and its spend.

    The next run surveys again, and the folder's total includes the failed run's
    requests.
    """

    mock_providers(
        answers=[survey_answer(languages=[]), "not an answer", survey_answer()]
    )
    advanced = {"survey": {"check_retries": 1}}

    with pytest.raises(SurveyError):
        pydelity.run(pdf_path(_SCAN), advanced=advanced, output_dir="out")

    failed = pydelity.load("out")
    assert failed.record is not None
    assert failed.record.status == "failed"
    assert failed.survey is None
    assert failed.facts is not None
    assert len(failed.ledger) == 2
    assert Path("out/report.html").is_file()

    retried = pydelity.run(pdf_path(_SCAN), advanced=advanced, output_dir="out")

    assert retried.record is not None
    assert retried.record.status == "paused"
    assert len(retried.ledger) == 3
    cost = retried.record.cost
    assert cost.output_folder_usd == sum(
        entry.cost_usd for entry in retried.ledger if entry.cost_usd is not None
    )
    assert cost.run_usd < cost.output_folder_usd


def test_a_folder_holding_another_pdfs_results_gives_a_warning(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Running a second PDF into a folder warns that it holds the first PDF's files."""

    mock_providers(answers=[survey_answer()])
    pydelity.run(pdf_path(_SCAN), output_dir="out")

    with pytest.warns(PydelityWarning, match="for another PDF"):
        result = pydelity.run(pdf_path("irs_pub1_arabic.pdf"), output_dir="out")

    assert result.record is not None
    (warning,) = result.record.warnings
    assert warning.code == "other_pdf_in_folder"
    assert warning.step is None
    files = warning.details["files"]
    assert isinstance(files, dict)
    assert set(files) == {"run.json", "pdf_facts.json"}


def test_a_ledger_whose_lines_name_no_agent_is_damaged_and_stops_the_run(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A ``cost.jsonl`` line with no agent does not validate.

    Such a line before the last one makes the next run raise `OutputError` naming
    it, before any request.
    """

    mock = mock_providers(answers=[survey_answer(languages=[]), survey_answer()])
    advanced = {"survey": {"check_retries": 1}}
    pydelity.run(pdf_path(_SCAN), advanced=advanced, output_dir="out")
    ledger = Path("out/cost.jsonl")
    lines = [json.loads(line) for line in ledger.read_text("utf-8").splitlines()]
    assert [line["agent"] for line in lines] == ["surveyor", "surveyor"]
    ledger.write_text(
        "".join(json.dumps(line | {"agent": None}) + "\n" for line in lines), "utf-8"
    )
    before = len(mock.requests)

    with pytest.raises(OutputError, match=r"cost\.jsonl: line 1 is damaged"):
        pydelity.run(
            pdf_path(_SCAN), advanced=advanced, output_dir="out", overwrite=True
        )

    assert len(mock.requests) == before


def test_a_new_probe_version_measures_again_and_reruns_the_survey(
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Saved facts from another probe version are measured again; the survey reruns."""

    mock = mock_providers(answers=[survey_answer()])
    first = pydelity.run(pdf_path(_SCAN), output_dir="out")
    monkeypatch.setattr("pydelity.surveying.facts.PROBE_VERSION", 2)

    second = pydelity.run(pdf_path(_SCAN), output_dir="out")

    assert first.facts is not None
    assert second.facts is not None
    assert second.facts.fingerprint != first.facts.fingerprint
    assert second.facts.probe_version == 2
    assert _model_requests(mock) == 2
    assert second.survey is not None
    assert second.survey.inputs.facts_fingerprint == second.facts.fingerprint


def test_a_rerun_with_unchanged_inputs_reuses_everything(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A rerun whose inputs match measures nothing and sends nothing.

    The survey, every page file, every verdict file, ``document.json``, the domain
    schema's notes and ``domain.json`` are reused. Settings outside their inputs, such
    as ``max_cost``, the provider retries, the request timeouts and how many pages,
    breaks, assembly or projection requests run at once, may change without a rerun.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    first = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)
    requests_after_first = _model_requests(mock)

    second = pydelity.run(
        pdf_path(_SCAN),
        advanced={
            "assembly": {"concurrent_requests": 1, "request_timeout_seconds": 60},
            "extraction": {"concurrent_pages": 1, "request_timeout_seconds": 60},
            "page_breaks": {"concurrent_breaks": 1, "request_timeout_seconds": 60},
            "projection": {"concurrent_requests": 1, "request_timeout_seconds": 60},
            "provider_retries": 5,
            "survey": {"request_timeout_seconds": 60},
        },
        max_cost="50",
        output_dir="out",
    )

    # The survey, two pages, one break, the outline, plain versions, the proposal and
    # one projection request for the form's one window.
    assert requests_after_first == 8
    assert _model_requests(mock) == requests_after_first
    assert first.facts is not None
    assert second.facts is not None
    assert second.facts.measured_at == first.facts.measured_at
    assert second.survey == first.survey
    assert second.pages == first.pages
    assert len(first.breaks) == 1
    assert second.breaks == first.breaks
    assert first.document is not None
    assert second.document == first.document
    assert second.record is not None
    (
        survey_step,
        extraction_step,
        breaks_step,
        assembly_step,
        schema_step,
        projection_step,
    ) = second.record.steps
    assert (
        survey_step.status,
        survey_step.requests,
        survey_step.pdf_transport,
    ) == ("reused", 0, None)
    assert survey_step.outputs == ["pdf_facts.json", "pdf_survey.json"]
    assert (extraction_step.status, extraction_step.requests) == ("reused", 0)
    assert extraction_step.pages is not None
    assert extraction_step.pages.model_dump() == {
        "extracted": 0,
        "reused": 2,
        "selected": 2,
    }
    assert (breaks_step.name, breaks_step.status, breaks_step.requests) == (
        "page_breaks",
        "reused",
        0,
    )
    assert breaks_step.breaks is not None
    assert breaks_step.breaks.model_dump() == {"judged": 0, "reused": 1, "total": 1}
    assert breaks_step.outputs == ["page_breaks/"]
    assert (assembly_step.name, assembly_step.status, assembly_step.requests) == (
        "assembly",
        "reused",
        0,
    )
    assert (schema_step.name, schema_step.status, schema_step.requests) == (
        "schema",
        "reused",
        0,
    )
    assert second.schema_notes is not None
    assert second.schema_notes == first.schema_notes
    assert (
        projection_step.name,
        projection_step.status,
        projection_step.requests,
    ) == ("projection", "reused", 0)
    assert first.domain is not None
    assert second.domain == first.domain
    assert second.domain_coverage == first.domain_coverage
    assert second.record.cost.run_usd == 0


def test_a_survey_saved_without_its_verification_is_damaged_and_made_again(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A ``pdf_survey.json`` with no ``verification`` field is surveyed again.

    The run warns that the file is damaged and writes a new survey that says no
    verifier ran.
    """

    mock = mock_providers(answers=[survey_answer()])
    pydelity.run(pdf_path(_SCAN), output_dir="out")
    path = Path("out/pdf_survey.json")
    saved = json.loads(path.read_text("utf-8"))
    del saved["verification"]
    path.write_text(json.dumps(saved), "utf-8")

    with pytest.warns(PydelityWarning, match="running the survey again"):
        result = pydelity.run(pdf_path(_SCAN), output_dir="out")

    assert _model_requests(mock) == 2
    assert result.record is not None
    damaged = [w.details for w in result.record.warnings if w.code == "damaged_output"]
    assert damaged == [{"file": "pdf_survey.json"}]
    assert json.loads(path.read_text("utf-8"))["verification"] is None


@pytest.mark.parametrize(
    "change",
    [
        {"advanced": {"survey": {"instructions": "Stamps are content."}}},
        {"languages": ["en"]},
        {"model": "openai:gpt-6.2-astra"},
        {"advanced": {"survey": {"effort": "low"}}},
        {"overwrite": True},
    ],
    ids=["instructions", "languages", "model", "survey-setting", "overwrite"],
)
def test_changing_a_survey_input_or_overwrite_reruns_the_survey(
    change: dict[str, object],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A changed survey input, or ``overwrite``, sends a new request."""

    mock = mock_providers(answers=[survey_answer()])
    pydelity.run(pdf_path(_SCAN), output_dir="out")

    rerun = pydelity.run(pdf_path(_SCAN), config=change, output_dir="out")

    assert _model_requests(mock) == 2
    assert rerun.record is not None
    assert rerun.record.steps[0].status == "completed"


def test_damaged_outputs_and_leftover_temp_files_are_replaced(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Corrupt facts and survey files are regenerated with a warning each.

    A temporary file left by an interrupted write is removed.
    """

    mock = mock_providers(answers=[survey_answer()])
    pydelity.run(pdf_path(_SCAN), output_dir="out")
    Path("out/pdf_facts.json").write_text("{", encoding="utf-8")
    Path("out/pdf_survey.json").write_text('{"schema_version": "1.0"}', "utf-8")
    leftover = Path("out/pdf_survey.json.tmp-0123456789abcdef")
    leftover.write_text("partial", encoding="utf-8")

    with pytest.warns(PydelityWarning, match="again"):
        result = pydelity.run(pdf_path(_SCAN), output_dir="out")

    assert not leftover.exists()
    assert _model_requests(mock) == 2
    assert result.record is not None
    damaged = [w.details for w in result.record.warnings if w.code == "damaged_output"]
    assert damaged == [{"file": "pdf_facts.json"}, {"file": "pdf_survey.json"}]
    assert pydelity.load("out") == result


def test_no_output_file_holds_the_api_key(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
) -> None:
    """The provider's API key appears in no file of the output folder.

    The run goes through the survey and page extraction, so the page files and the
    report's extracted pages are checked too.
    """

    mock_providers(**canned_answers(_SCAN))
    secret = "sk-test-not-a-real-key"  # noqa: S105  # pragma: allowlist secret
    monkeypatch.setenv("ANTHROPIC_API_KEY", secret)

    result = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)

    assert result.record is not None
    assert result.record.status == "completed"
    assert sorted(path.name for path in Path("out/pages").iterdir()) == [
        "0000.json",
        "0001.json",
    ]
    for path in Path("out").rglob("*"):
        if path.is_file():
            assert secret.encode() not in path.read_bytes(), path


def test_run_json_records_each_step_its_pages_cost_and_review_issues(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """``run.json`` holds a record per step, its pages, its cost and its issues.

    With page extraction's verifier on, a verifier problem about an item is a review
    issue naming the step, the page and the item's ID. Each page request and
    page-break request is a ledger line with its page and agent (a break's earlier
    page), each of assembly's requests a line with its agent, each projection request
    a line with its agent and window, and a warning issued during page extraction
    names that step. Projection lists its outputs and its issues after the domain
    schema's: an answer that cites none of its window's units, then one issue for
    each section whose places it does not cite.
    """

    answers = canned_answers(_SCAN)
    answers["projection_answers"] = {
        "section:u-p0000-001": {"value": {"dependents": []}}
    }
    page_answers = answers["page_answers"]
    assert isinstance(page_answers, dict)
    problem = {
        "category": "field",
        "description": "The first box is ticked on the page.",
        "item_ref": "f1",
    }
    page_answers[1] = page_answers[1] | {
        "verifier": {"corrected": None, "passed": False, "problems": [problem]}
    }
    mock_providers(**answers)

    advanced = {"extraction": {"verify": True}}
    first = pydelity.run(
        pdf_path(_SCAN), advanced=advanced, output_dir="out", pause=False
    )

    assert first.record is not None
    issue, left_out, uncited, *sections = first.record.review
    assert (issue.step, issue.check, issue.page_index, issue.item_id) == (
        "extraction",
        "verifier",
        1,
        "p0001-001",
    )
    # The canned outline leaves the form's tax year out, which assembly reports.
    assert (left_out.step, left_out.check) == ("assembly", "heading_left_out")
    # The answer gives only the dependents' empty table and cites no unit.
    assert (uncited.step, uncited.check, uncited.details["window"]) == (
        "projection",
        "window_uncited",
        "section:u-p0000-001",
    )
    title = "1040A U.S. Individual Income Tax Return (Less than $10,000 total income)"
    assert [
        (section.step, section.check, section.details["heading_path"])
        for section in sections
    ] == [
        ("projection", "section_uncited", [title]),
        (
            "projection",
            "section_uncited",
            [title, "14. DEPENDENTS OTHER THAN THOSE CLAIMED IN ITEM 13."],
        ),
    ]
    assert issue.message == "verifier: The first box is ticked on the page."
    # Pages run at the same time, so their ledger lines can come in any order.
    assert sorted(
        (entry.step, entry.page_index, entry.agent) for entry in first.ledger[1:5]
    ) == [
        ("extraction", 0, "extractor"),
        ("extraction", 0, "verifier"),
        ("extraction", 1, "extractor"),
        ("extraction", 1, "verifier"),
    ]
    assert [
        (entry.step, entry.page_index, entry.agent) for entry in first.ledger[5:6]
    ] == [("page_breaks", 0, "judge")]
    assert sorted(
        (entry.step, entry.agent, entry.target) for entry in first.ledger[6:]
    ) == [
        ("assembly", "outliner", None),
        ("assembly", "simplifier", "batch 1"),
        ("projection", "projector", "section:u-p0000-001"),
        ("schema", "proposer", None),
    ]
    cost = first.record.cost
    assert set(cost.by_step) == {
        "survey",
        "extraction",
        "page_breaks",
        "assembly",
        "schema",
        "projection",
    }
    assert sum(cost.by_step.values()) == cost.run_usd
    assert [step.cost_usd for step in first.record.steps] == [
        cost.by_step["survey"],
        cost.by_step["extraction"],
        cost.by_step["page_breaks"],
        cost.by_step["assembly"],
        cost.by_step["schema"],
        cost.by_step["projection"],
    ]
    extraction = first.record.steps[1]
    assert extraction.outputs == ["pages/", "figures/"]
    assert extraction.pdf_transport is None
    assert first.record.steps[2].outputs == ["page_breaks/"]
    assert first.record.steps[3].outputs == ["assembly/", "document.json"]
    assert first.record.steps[4].outputs == [
        "schema/",
        "schema_proposed.json",
        "schema_notes.json",
    ]
    assert first.record.steps[5].outputs == [
        "projection/",
        "domain.json",
        "domain_coverage.json",
    ]
    Path("out/pages/0000.json").write_text("{", encoding="utf-8")

    with pytest.warns(PydelityWarning, match="extracting page 1"):
        second = pydelity.run(pdf_path(_SCAN), advanced=advanced, output_dir="out")

    assert second.record is not None
    (warning,) = second.record.warnings
    assert (warning.code, warning.step) == ("damaged_output", "extraction")
    (
        survey_step,
        extraction_step,
        breaks_step,
        assembly_step,
        schema_step,
        projection_step,
    ) = second.record.steps
    assert survey_step.status == "reused"
    assert extraction_step.pages is not None
    assert extraction_step.pages.model_dump() == {
        "extracted": 1,
        "reused": 1,
        "selected": 2,
    }
    # Page 1 was extracted again, so the run pauses before page-break verification.
    assert second.record.status == "paused"
    assert (breaks_step.status, breaks_step.breaks) == ("skipped", None)
    assert assembly_step.status == "skipped"
    assert schema_step.status == "skipped"
    assert projection_step.status == "skipped"
    # Assembly did not run, so the issue from the earlier document.json is not listed.
    assert second.record.review == [issue]
