"""Tests for runs over time: reuse, reruns, damaged outputs, failures and safety.

Each test runs pydelity more than once on one output folder, against the stand-in
provider server, and checks what the later run reuses or redoes.
"""

# Standard Library
import json
import re

from collections.abc import Callable
from pathlib import Path

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.errors import OutputError, PydelityWarning, SurveyError
from pydelity.pipeline import runner
from tests.fixtures.mock_providers import MockProviders

# The 2-page scanned test PDF, with no text layer.
_SCAN = "irs_form_1040a_1965_scan.pdf"

# A style or fill key in a request body, such as ``"prompt_styles":`` or
# ``"container_fill":``, with its quotes escaped or not.
_STYLE_KEYS = re.compile(r'\\?"(?:[a-z_]+_)?(?:styles|fill)\\?":')

# Words that only instructions about text styles and colors use.
_STYLE_WORDS = re.compile(
    r"(?i)\b(?:colou?rs?|italics?|rrggbb|strikethrough|styled|underlined?)\b"
)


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


def _style_mentions(
    mock: MockProviders, *, end: int | None = None, start: int = 0
) -> set[str]:
    """Find the style and fill keys and words in the stand-in's model requests.

    Parameters
    ----------
    mock
        The stand-in server.
    end
        How many of its requests to look through, or ``None`` for all of them.
    start
        How many of its requests to skip.

    Returns
    -------
    set[str]
        Each style or fill key, without escapes, and each style word in lowercase.
    """

    found: set[str] = set()
    for request in mock.requests[start:end]:
        if request.route == "model":
            body = json.dumps(request.body, ensure_ascii=False)
            found |= {
                match[0].replace("\\", "") for match in _STYLE_KEYS.finditer(body)
            }
            found |= {match[0].lower() for match in _STYLE_WORDS.finditer(body)}
    return found


def _unstyled(value: object) -> bool:
    """Tell whether stored data holds no style run and no fill.

    Parameters
    ----------
    value
        Data loaded from an output file.

    Returns
    -------
    bool
        Whether every recorded ``styles`` setting is false, every style list is
        empty or a list of empty lists, and every fill is null.
    """

    if isinstance(value, list):
        return all(_unstyled(item) for item in value)
    if not isinstance(value, dict):
        return True
    for key, item in value.items():
        if key.endswith("styles"):
            empty = isinstance(item, list) and all(entry == [] for entry in item)
            if item is not False and not empty:
                return False
        elif key.endswith("fill"):
            if item is not None:
                return False
        elif not _unstyled(item):
            return False
    return True


def _with_survey(answers: dict[str, object], **fields: object) -> dict[str, object]:
    """Copy canned answers with some fields of the survey's answer replaced.

    Parameters
    ----------
    answers
        The canned answers of one test PDF.
    **fields
        The survey answer's fields to replace, with their new values.

    Returns
    -------
    dict[str, object]
        The same answers, with the changed survey answer.
    """

    surveys = answers["answers"]
    assert isinstance(surveys, list)
    return {**answers, "answers": [{**surveys[0], **fields}]}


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


def test_a_new_survey_with_other_continuation_notes_hides_the_old_page_break(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A saved page break judged with other continuation notes is not loaded.

    New survey instructions give a survey whose only change is its continuation
    notes. Extracting the pages again reuses both page files, but loading the folder
    leaves out the saved page break, which was judged with the old notes. The next
    run asks about the page break again and extracts no page.
    """

    answers = canned_answers(_SCAN)
    mock_providers(**answers)
    first = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)
    notes = ["Item 12 on the back page follows item 11 on the front page."]
    mock = mock_providers(**_with_survey(answers, continuation_notes=notes))
    advanced = {"survey": {"instructions": "Check the continuation again."}}

    pydelity.extract(pdf_path(_SCAN), advanced=advanced, output_dir="out")
    extracted = pydelity.load("out")
    sent = len(mock.requests)
    resumed = pydelity.run(
        pdf_path(_SCAN), advanced=advanced, output_dir="out", pause=False
    )

    assert len(first.breaks) == 1
    assert extracted.survey is not None
    assert extracted.survey.profile.continuation_notes == notes
    assert extracted.pages == first.pages
    assert extracted.breaks == []
    model = [request for request in mock.requests[sent:] if request.route == "model"]
    assert not any(request.agent == "extractor" for request in model)
    assert [request.break_index for request in model if request.agent is None] == [0]
    assert len(resumed.breaks) == 1
    assert pydelity.load("out") == resumed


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


def test_a_run_stopped_after_a_survey_that_turns_the_pages_hides_the_old_results(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
) -> None:
    """A run stopped after a survey that turns the pages hides the old pages' results.

    The first run reads both pages upright. New survey instructions then give a
    survey that turns both pages, and the run stops while it prepares the page
    prompts. Loading the folder gives the new survey with no page, page break,
    document, schema notes, domain or coverage. The next run reads both pages again,
    turned, and asks about the page break again.
    """

    answers = canned_answers(_SCAN)
    mock_providers(**answers)
    pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)
    turned = [{"degrees": 90, "first_page_index": 0, "last_page_index": 1}]
    mock = mock_providers(**_with_survey(answers, rotation=turned))
    advanced = {"survey": {"instructions": "Check the page orientation again."}}

    async def stop(**_: object) -> None:
        """Stop the run as Ctrl+C would, before any page prompt is ready."""

        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(runner, "prepare_prompts", stop)
        with pytest.raises(KeyboardInterrupt):
            pydelity.run(
                pdf_path(_SCAN), advanced=advanced, output_dir="out", pause=False
            )
    stopped = pydelity.load("out")
    sent = len(mock.requests)
    resumed = pydelity.run(
        pdf_path(_SCAN), advanced=advanced, output_dir="out", pause=False
    )

    assert stopped.record is not None
    assert stopped.record.status == "interrupted"
    assert stopped.survey is not None
    assert [part.degrees for part in stopped.survey.profile.rotation] == [90]
    assert (stopped.pages, stopped.breaks) == ([], [])
    assert (stopped.document, stopped.schema_notes) == (None, None)
    assert (stopped.domain, stopped.domain_coverage) == (None, None)
    model = [request for request in mock.requests[sent:] if request.route == "model"]
    pages = [request.page_index for request in model if request.agent == "extractor"]
    assert sorted(index for index in pages if index is not None) == [0, 1]
    assert [request.break_index for request in model if request.agent is None] == [0]
    assert [page.rotation for page in resumed.pages] == [90, 90]
    assert pydelity.load("out") == resumed


def test_a_run_that_fails_after_a_new_language_hides_the_previous_results(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
) -> None:
    """A run that fails after a new language is chosen hides the previous results.

    The first run translates into French. The second asks for Spanish, reuses the
    survey and fails while it prepares the page prompts. Loading the folder gives
    the failed Spanish run with only the survey: no page, page break, document,
    schema notes, domain or coverage. The next run asks only for the Spanish
    translation and its plain version, and its result matches the loaded folder.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False, translate_to="fr")

    async def fail(**_: object) -> None:
        """Fail before any page prompt is ready."""

        raise RuntimeError("page preparation")

    before = _model_requests(mock)
    with monkeypatch.context() as patch:
        patch.setattr(runner, "prepare_prompts", fail)
        with pytest.raises(RuntimeError, match="page preparation"):
            pydelity.run(
                pdf_path(_SCAN), output_dir="out", pause=False, translate_to="es"
            )
    failed = pydelity.load("out")
    after_failure = _model_requests(mock)
    sent = len(mock.requests)
    resumed = pydelity.run(
        pdf_path(_SCAN), output_dir="out", pause=False, translate_to="es"
    )

    assert after_failure == before
    assert failed.record is not None
    assert failed.record.status == "failed"
    assert failed.record.settings["translate_to"] == "es"
    assert [(step.name, step.status) for step in failed.record.steps] == [
        ("survey", "reused")
    ]
    assert failed.survey is not None
    assert (failed.pages, failed.breaks) == ([], [])
    assert (failed.document, failed.schema_notes) == (None, None)
    assert (failed.domain, failed.domain_coverage) == (None, None)
    model = [request for request in mock.requests[sent:] if request.route == "model"]
    assert sorted(str(request.agent) for request in model) == [
        "simplifier",
        "translator",
    ]
    assert resumed.document is not None
    assert resumed.document.translation is not None
    assert resumed.document.translation.language == "es"
    assert pydelity.load("out") == resumed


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


def test_damaged_outputs_are_replaced_and_an_unknown_temp_file_is_left_alone(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Corrupt facts and survey files are regenerated with a warning each.

    A file that only looks like a leftover of an interrupted write could be the
    user's, so its name alone does not get it deleted.
    """

    mock = mock_providers(answers=[survey_answer()])
    pydelity.run(pdf_path(_SCAN), output_dir="out")
    Path("out/pdf_facts.json").write_text("{", encoding="utf-8")
    Path("out/pdf_survey.json").write_text('{"schema_version": "1.0"}', "utf-8")
    leftover = Path("out/pdf_survey.json.tmp-0123456789abcdef")
    leftover.write_text("partial", encoding="utf-8")

    with pytest.warns(PydelityWarning, match="again"):
        result = pydelity.run(pdf_path(_SCAN), output_dir="out")

    assert leftover.read_text(encoding="utf-8") == "partial"
    assert _model_requests(mock) == 2
    assert result.record is not None
    damaged = [w.details for w in result.record.warnings if w.code == "damaged_output"]
    assert {str(details["file"]) for details in damaged} == {
        "pdf_facts.json",
        "pdf_survey.json",
    }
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


@pytest.mark.parametrize(
    ("before", "after"), [(False, True), (True, False)], ids=["on", "off"]
)
def test_changing_styles_extracts_every_page_again_and_reruns_every_later_step(
    after: bool,
    before: bool,
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A page file or answer made with the other ``styles`` setting is not reused.

    The second run, with ``styles`` turned on or off, reuses the survey, the outline
    and the break's verdict, whose requests stay the same because these pages have
    no styles. It sends every other request again: each page, the plain versions,
    the translation and its plain versions, the proposal and the projection window.
    Each page file's fingerprint changes, and every record of the setting says which
    setting made it.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    first = pydelity.run(
        pdf_path(_SCAN), output_dir="out", pause=False, styles=before, translate_to="fr"
    )
    sent = len(mock.requests)

    second = pydelity.run(
        pdf_path(_SCAN), output_dir="out", pause=False, styles=after, translate_to="fr"
    )

    assert sorted(
        str(request.agent)
        for request in mock.requests[sent:]
        if request.route == "model"
    ) == [
        "extractor",
        "extractor",
        "projector",
        "proposer",
        "simplifier",
        "simplifier",
        "translator",
    ]
    assert second.record is not None
    assert [(step.name, step.status) for step in second.record.steps] == [
        ("survey", "reused"),
        ("extraction", "completed"),
        ("page_breaks", "completed"),
        ("assembly", "completed"),
        ("translation", "completed"),
        ("schema", "completed"),
        ("projection", "completed"),
    ]
    assert all(
        (old.fingerprint != new.fingerprint)
        and (old.inputs.context.styles, new.inputs.context.styles) == (before, after)
        for old, new in zip(first.pages, second.pages, strict=True)
    )
    assert first.document is not None
    assert first.document.translation is not None
    assert first.document.translation.inputs is not None
    assert second.document is not None
    assert second.document.translation is not None
    assert second.document.translation.inputs is not None
    assert (
        first.document.assembly.inputs.styles,
        first.document.translation.inputs.styles,
        second.document.assembly.inputs.styles,
        second.document.translation.inputs.styles,
    ) == (before, before, after, after)
    assert first.schema_notes is not None
    assert second.schema_notes is not None
    assert (first.schema_notes.inputs.styles, second.schema_notes.inputs.styles) == (
        before,
        after,
    )
    for pattern in (
        "assembly/plain-*.json",
        "projection/window-*.json",
        "schema/proposal-*.json",
        "translation/plain-*.json",
        "translation/translation-*.json",
    ):
        recorded = sorted(
            json.loads(path.read_text(encoding="utf-8"))["inputs"]["styles"]
            for path in Path("out").glob(pattern)
        )
        assert recorded == [False, True], pattern


def test_with_styles_off_no_request_or_output_holds_styles_or_fills(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_verdict: Callable[..., dict],
) -> None:
    """With ``styles`` off, by default, nothing asks for or keeps styles or fills.

    A run of every step with every verifier and a translation sends no request with
    a style or fill key, in what it sends or in an answer schema, and no instruction
    about styles or colors. Every page file, ``document.json`` and ``domain.json``
    holds only empty style lists and null fills, and no page file has a style or
    fill hint. The same run with ``styles`` on, in another folder, sends them.
    """

    mock = mock_providers(**canned_answers(_SCAN), survey_verdicts=[survey_verdict()])

    off = pydelity.run(
        pdf_path(_SCAN), output_dir="out", pause=False, translate_to="fr", verify=True
    )
    sent = len(mock.requests)
    pydelity.run(
        pdf_path(_SCAN),
        output_dir="on",
        pause=False,
        styles=True,
        translate_to="fr",
        verify=True,
    )

    assert off.record is not None
    assert off.record.status == "completed"
    assert _style_mentions(mock, end=sent) == set()
    assert {'"styles":', '"prompt_styles":', '"fill":', "rrggbb", "underline"} <= (
        _style_mentions(mock, start=sent)
    )
    stored = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in [
            *sorted(Path("out/pages").glob("*.json")),
            Path("out/document.json"),
            Path("out/domain.json"),
        ]
    ]
    assert all(_unstyled(data) for data in stored)
    assert not {"fills_differ", "styles_differ"} & {
        hint.name for page in off.pages for hint in page.hints
    }
