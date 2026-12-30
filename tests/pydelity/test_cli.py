"""Tests for the ``pydelity`` command: options, questions, exit codes and output.

The command runs in-process with Typer's test runner, against the stand-in provider
server. Questions on the terminal are answered through the runner's input.
"""

# Standard Library
import hashlib
import html
import json
import re

from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

# Third Party Library
import click
import pytest
import typer

from typer.testing import Result

# Package Library
import pydelity

from pydelity.assembling.chains import unit_texts
from pydelity.costs.pricing import GENAI_PRICES_SOURCE
from pydelity.errors import ExitCode
from tests.fixtures.mock_providers import OUTPUT_LIMIT, MockProviders

# The question asked before spending, when max_cost is not in the way.
_CONFIRM = "Go ahead with the model requests?"

# The question asked when the run could go over max_cost.
_OVER = "Go ahead, even though this run could go over max_cost?"

# The notice a run without permission to recover concealed content logs and reports.
_RECOVERY_OFF = (
    "Recovery of intentionally concealed content is off. Some steps still send the "
    "original PDF to their providers. pydelity neither identifies redactions nor "
    "sanitizes the PDF."
)

# How the notice of a run with permission to recover concealed content starts.
_RECOVERY_ON = "Recovery of intentionally concealed content is on."

# The 2-page scanned test PDF, with no text layer.
_SCAN = "irs_form_1040a_1965_scan.pdf"

# A model ID that genai-prices does not know, so its requests are unpriced.
_UNPRICED_MODEL = "anthropic:claude-not-a-real-model-1"


def _log_line(log: str, start: str) -> str:
    """Pick out the one log line that holds some text, from that text to its end.

    Parameters
    ----------
    log
        The command's log output.
    start
        The text the line holds, such as ``"Survey cost estimate: "``.

    Returns
    -------
    str
        The line from ``start`` to its end, without the time and level before it.
    """

    (line,) = [line for line in log.splitlines() if start in line]
    return line[line.index(start) :]


def _pdf_digest(path: Path) -> str:
    """Give a PDF's SHA-256 digest, which a grant to recover its content names.

    Parameters
    ----------
    path
        The PDF.

    Returns
    -------
    str
        The digest as 64 lowercase hexadecimal digits.
    """

    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record(folder: str = "out") -> pydelity.RunRecord:
    """Read the run record an output folder holds.

    Parameters
    ----------
    folder
        The output folder.

    Returns
    -------
    pydelity.RunRecord
        Its ``run.json``.
    """

    record = pydelity.load(folder).record
    assert record is not None
    return record


def _sent(mock: MockProviders) -> list[str]:
    """List the routes of the requests the stand-in received.

    Parameters
    ----------
    mock
        The stand-in server.

    Returns
    -------
    list[str]
        ``upload`` or ``model`` for each request, in order.
    """

    return [str(request.route) for request in mock.requests]


def test_a_config_grant_for_another_pdf_stops_before_any_request(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
    tmp_path: Path,
) -> None:
    """A config file granting recovery for a different PDF cannot enable it.

    The grant names the digest of another fixture, so the run stops as invalid
    input, sends nothing and writes no ``recovered`` folder.
    """

    mock = mock_providers(answers=[survey_answer()])
    config_file = tmp_path / "pydelity.yaml"
    other = _pdf_digest(pdf_path("irs_form_w9.pdf"))
    config_file.write_text(f"recover_obscured: '{other}'\n", encoding="utf-8")

    result = run_cli(
        [str(pdf_path(_SCAN)), "--config", str(config_file), "-y", "-d", "out"]
    )

    assert result.exit_code == ExitCode.INVALID_INPUT, result.output
    assert "recover_obscured must match the SHA-256 of the selected PDF" in (
        result.stderr
    )
    assert _sent(mock) == []
    assert not Path("out/recovered").exists()


def test_a_default_run_says_recovery_is_off_and_keeps_results_in_the_folder(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """Without permission, the log and the report both say recovery is off.

    The notice also says some steps still send the original PDF and that pydelity
    neither identifies redactions nor sanitizes the PDF. The results stay in the
    output folder, with no ``recovered`` folder, and every page file records that
    recovery was off.
    """

    mock_providers(**canned_answers(_SCAN))

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-do", "-np"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert _RECOVERY_OFF in " ".join(result.stderr.split())
    report = Path("out/report.html").read_text(encoding="utf-8")
    assert html.escape(_RECOVERY_OFF, quote=True) in report
    assert not Path("out/recovered").exists()
    pages = pydelity.load("out").pages
    assert pages
    assert {page.inputs.recover_obscured for page in pages} == {False}


def test_a_failing_user_schema_stops_the_run_before_any_request(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``-s`` with a schema failing ``keys`` and ``verbatim`` stops before any request.

    The command exits with an error that names the file and each problem, and the
    file is left as it is.
    """

    schema = {
        "properties": {
            "count": {"type": "integer", "x-verbatim": True},
            "lines": {
                "items": {
                    "properties": {"number": {"type": "string"}},
                    "type": "object",
                },
                "type": "array",
            },
        },
        "type": "object",
    }
    path = Path("bad.json")
    path.write_text(json.dumps(schema), encoding="utf-8")
    written = (path.read_bytes(), path.stat().st_mtime_ns)
    mock = mock_providers(**canned_answers(_SCAN))

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-s", str(path)])

    assert result.exit_code == ExitCode.INVALID_INPUT, result.output
    assert mock.requests == []
    assert f"The domain schema in {path.absolute()} cannot be used:" in result.stderr
    assert "2 validation problems. Failed checks: keys, verbatim." in result.stderr
    assert "/properties/" not in result.stderr
    assert (path.read_bytes(), path.stat().st_mtime_ns) == written


def test_a_final_proposal_failing_a_check_is_kept_and_its_issue_listed(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """A proposal failing ``keys`` on every attempt is kept, and the run goes on.

    It is asked again within the check retries, then kept as
    ``schema_proposed.json``. Its failure is a review issue that names the step, the
    check and the schema path in ``run.json`` and the report. The summary gives only
    the step and the check.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    unkeyed = json.loads(json.dumps(proposal))
    del unkeyed["domain_schema"]["properties"]["lines"]["x-key"]
    mock = mock_providers(**answers | {"proposal_answers": [unkeyed] * 3})

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-np"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert [request.agent for request in mock.requests].count("proposer") == 3
    record = _record()
    assert record.status == "completed"
    (issue,) = [issue for issue in record.review if issue.step == "schema"]
    assert (issue.check, issue.details) == ("keys", {"path": "/properties/lines"})
    assert issue.message.startswith("keys: at /properties/lines, ")
    saved = json.loads(Path("out/schema_proposed.json").read_text(encoding="utf-8"))
    assert saved == unkeyed["domain_schema"]
    notes = pydelity.load("out").schema_notes
    assert notes is not None
    assert {(check.name, check.attempts, check.passed) for check in notes.checks} >= {
        ("keys", 3, False),
        ("paths", 3, True),
    }
    assert (
        "schema completed (proposed schema; 2 sections mapped, 0 left out; 0 units and "
        "boxes placed on their own; 1 issue)" in (result.stderr)
    )
    assert _log_line(result.stderr, "  schema, ") == "  schema, keys"
    assert issue.message not in result.stderr
    report = Path("out/report.html").read_text(encoding="utf-8")
    assert '<code dir="ltr">/properties/lines</code>' in report


def test_a_gemini_model_s_steps_are_priced_in_their_estimate_lines(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """Each step's estimate line prices its requests to a Gemini model.

    With every step on ``google:gemini-4-neon``, priced by ``genai-prices``, each
    estimate line gives a cost above zero and names the model with its request
    count, and the ledger prices every request.
    """

    mock_providers(**canned_answers(_SCAN))

    result = run_cli(
        [str(pdf_path(_SCAN)), "-y", "-d", "out", "-np", "-m", "google:gemini-4-neon"]
    )

    assert result.exit_code == ExitCode.COMPLETED, result.output
    for step, requests in [
        ("Survey", "3 planned requests to google:gemini-4-neon, conditional"),
        ("Extraction", "2 pages, up to 6 requests to google:gemini-4-neon"),
        (
            "Page-break verification",
            "1 break, up to 3 requests to google:gemini-4-neon",
        ),
        ("Assembly", "9 planned requests to google:gemini-4-neon, conditional"),
        ("Domain schema", "3 planned requests to google:gemini-4-neon, conditional"),
        ("Projection", "3 planned requests to google:gemini-4-neon, conditional"),
    ]:
        line = _log_line(result.stderr, f"{step} cost estimate: ")
        found = re.fullmatch(
            rf"{step} cost estimate: about \$([\d,]+\.\d{{2}}) "
            rf"\({re.escape(requests)}\)",
            line,
        )
        assert found is not None, line
        assert Decimal(found.group(1).replace(",", "")) > 0, line
    ledger = pydelity.load("out").ledger
    assert ledger
    assert all(
        (line.provider, line.price_source) == ("google", GENAI_PRICES_SOURCE)
        for line in ledger
    )


@pytest.mark.parametrize(
    ("options", "variable"),
    [([], "ANTHROPIC_API_KEY"), (["-m", "google:gemini-4-neon"], "GOOGLE_API_KEY")],
    ids=["anthropic", "google"],
)
def test_a_missing_api_key_stops_after_saving_the_facts(
    monkeypatch: pytest.MonkeyPatch,
    options: list[str],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    variable: str,
) -> None:
    """Without the provider's key the run ends with exit code 2; the facts stay."""

    monkeypatch.delenv(variable)

    result = run_cli([str(pdf_path(_SCAN)), "-d", "out", "-y", *options])

    assert result.exit_code == ExitCode.INVALID_INPUT, result.output
    assert f"{variable} is not set" in result.stderr
    loaded = pydelity.load("out")
    assert loaded.facts is not None
    assert loaded.record is not None
    assert loaded.record.status == "failed"


def test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment(  # noqa: PLR0915 - six runs in a row
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``pydelity <pdf> --yes`` with no config file surveys, pauses and says so.

    The output goes to the default folder, named after the PDF. The run stops after
    the new survey and tells how to go on. The same command again reuses the survey,
    extracts the pages with no verifier, which its estimate leaves out too, and
    pauses after the new page files. A third run reuses both, verifies the page
    break with its estimate before the request, and pauses after the new verdict
    files. A fourth run reuses all three, assembles the document, lists its
    review issue in the summary and pauses after the new document. A fifth run
    reuses all four, proposes the domain schema with its estimate before the request
    and pauses after the new proposal. A sixth run reuses all five, fills the domain
    schema with its estimate before the request, and names projection's outputs in
    the summary, with an issue for each section that has places the answer does not
    cite. Each step's estimate line gives its expected cost and its request count,
    and the next line gives the output folder's spend.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    result = run_cli([str(pdf_path(_SCAN)), "--yes"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert _sent(mock) == ["upload", "model"]
    folder = Path("pydelity-output") / Path(_SCAN).stem
    record = _record(str(folder))
    assert record.status == "paused"
    assert [(step.name, step.status) for step in record.steps] == [
        ("survey", "completed"),
        ("extraction", "skipped"),
        ("page_breaks", "skipped"),
        ("assembly", "skipped"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert re.fullmatch(
        r"Survey cost estimate: about \$[\d,]+\.\d{2} "
        r"\(3 planned requests to anthropic:claude-opus-5-5, conditional\)",
        _log_line(result.stderr, "Survey cost estimate: "),
    )
    assert "Extraction cost estimate" not in result.stderr
    assert (
        "Run paused: survey completed, extraction skipped, page_breaks skipped, "
        "assembly skipped, schema skipped, projection skipped; cost $0.02 this run "
        "(survey $0.02), $0.02 in the output folder; 0 review issues" in result.stderr
    )
    assert "Paused after the new survey." in result.stderr
    assert "run pydelity again to extract the pages" in result.stderr
    assert "--no-pause" in result.stderr
    assert "pdf_facts.json, pdf_survey.json, report.html" in result.stderr

    resumed = run_cli([str(pdf_path(_SCAN)), "--yes"])

    assert resumed.exit_code == ExitCode.COMPLETED, resumed.output
    assert _sent(mock) == ["upload"] + ["model"] * 3
    assert all(line.agent != "verifier" for line in pydelity.load(folder).ledger)
    record = _record(str(folder))
    assert record.status == "paused"
    assert [(step.name, step.status) for step in record.steps] == [
        ("survey", "reused"),
        ("extraction", "completed"),
        ("page_breaks", "skipped"),
        ("assembly", "skipped"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert re.fullmatch(
        r"Extraction cost estimate: about \$[\d,]+\.\d{2} "
        r"\(2 pages, up to 6 requests to anthropic:claude-opus-5-5\)",
        _log_line(resumed.stderr, "Extraction cost estimate: "),
    )
    assert _log_line(resumed.stderr, "Spent so far") == (
        "Spent so far in this output folder: $0.02; max_cost: not set"
    )
    assert "Page-break verification cost estimate" not in resumed.stderr
    assert "Paused after page extraction wrote new page files." in resumed.stderr
    assert "run pydelity again to verify the page breaks" in resumed.stderr

    judged = run_cli([str(pdf_path(_SCAN)), "--yes"])

    assert judged.exit_code == ExitCode.COMPLETED, judged.output
    assert [
        request.break_index for request in mock.requests if request.route == "model"
    ][-1] == 0
    assert [
        (line.step, line.page_index, line.agent)
        for line in pydelity.load(folder).ledger
    ][-1] == ("page_breaks", 0, "judge")
    assert _sent(mock) == ["upload"] + ["model"] * 4
    record = _record(str(folder))
    assert record.status == "paused"
    assert [(step.name, step.status) for step in record.steps] == [
        ("survey", "reused"),
        ("extraction", "reused"),
        ("page_breaks", "completed"),
        ("assembly", "skipped"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert re.fullmatch(
        r"Page-break verification cost estimate: about \$[\d,]+\.\d{2} "
        r"\(1 break, up to 3 requests to anthropic:claude-opus-5-5\)",
        _log_line(judged.stderr, "Page-break verification cost estimate: "),
    )
    assert "page_breaks completed (1 break: 1 judged, 0 reused)" in judged.stderr
    assert "Assembly cost estimate" not in judged.stderr
    assert (
        "Paused after page-break verification wrote new verdict files." in judged.stderr
    )
    assert "run pydelity again to assemble the document" in judged.stderr

    assembled = run_cli([str(pdf_path(_SCAN)), "--yes"])

    assert assembled.exit_code == ExitCode.COMPLETED, assembled.output
    # The outline and the plain versions are asked for at the same time.
    assert sorted(str(request.agent) for request in mock.requests[-2:]) == [
        "outliner",
        "simplifier",
    ]
    assert _sent(mock) == ["upload"] + ["model"] * 6
    record = _record(str(folder))
    assert record.status == "paused"
    assert [(step.name, step.status) for step in record.steps] == [
        ("survey", "reused"),
        ("extraction", "reused"),
        ("page_breaks", "reused"),
        ("assembly", "completed"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert re.fullmatch(
        r"Assembly cost estimate: about \$[\d,]+\.\d{2} "
        r"\(6 planned requests to anthropic:claude-opus-5-5, conditional\)",
        _log_line(assembled.stderr, "Assembly cost estimate: "),
    )
    assert "assembly completed (31 units in the reading flow" in assembled.stderr
    assert "document.json" in assembled.stderr
    assert "Review issues by check: heading_left_out 1" in assembled.stderr
    assert "  assembly, page 1, heading_left_out\n" in assembled.stderr
    assert (
        "Paused after assembly wrote a new document. Check document.json and "
        "report.html, then run pydelity again to make the domain schema"
        in assembled.stderr
    )
    assert (folder / "document.json").is_file()
    assert not (folder / "schema_notes.json").exists()

    schemed = run_cli([str(pdf_path(_SCAN)), "--yes"])

    assert schemed.exit_code == ExitCode.COMPLETED, schemed.output
    assert [request.agent for request in mock.requests[7:]] == ["proposer"]
    record = _record(str(folder))
    assert record.status == "paused"
    assert [(step.name, step.status) for step in record.steps][-3:] == [
        ("assembly", "reused"),
        ("schema", "completed"),
        ("projection", "skipped"),
    ]
    assert re.fullmatch(
        r"Domain schema cost estimate: about \$[\d,]+\.\d{2} "
        r"\(3 planned requests to anthropic:claude-opus-5-5, conditional\)",
        _log_line(schemed.stderr, "Domain schema cost estimate: "),
    )
    assert (
        "schema completed (proposed schema; 2 sections mapped, 0 left out; 0 units and "
        "boxes placed on their own; 0 issues)" in schemed.stderr
    )
    assert "Projection cost estimate" not in schemed.stderr
    assert (
        "Paused after the domain schema wrote a new proposal. Check "
        "schema_proposed.json, schema_notes.json and report.html, then run pydelity "
        "again to fill the domain schema" in schemed.stderr
    )
    assert (folder / "schema_proposed.json").is_file()
    assert (folder / "schema_notes.json").is_file()
    assert not (folder / "domain.json").exists()

    projected = run_cli([str(pdf_path(_SCAN)), "--yes"])

    assert projected.exit_code == ExitCode.COMPLETED, projected.output
    assert [request.agent for request in mock.requests[8:]] == ["projector"]
    record = _record(str(folder))
    assert record.status == "completed"
    assert [(step.name, step.status) for step in record.steps][-2:] == [
        ("schema", "reused"),
        ("projection", "completed"),
    ]
    assert re.fullmatch(
        r"Projection cost estimate: about \$[\d,]+\.\d{2} "
        r"\(up to 3 requests to anthropic:claude-opus-5-5\)",
        _log_line(projected.stderr, "Projection cost estimate: "),
    )
    assert (
        "projection completed (1 window, 1 asked, 0 reused; 14 objects; 25 uncited "
        "places; 2 issues)" in projected.stderr
    )
    assert "domain.json, domain_coverage.json" in projected.stderr
    assert "projection: window_uncited" not in projected.stderr
    assert (
        "Review issues by check: heading_left_out 1, section_uncited 2"
        in projected.stderr
    )
    assert "Paused" not in projected.stderr


def test_a_pdf_the_provider_rejects_ends_with_the_status_and_not_its_message(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """A provider rejecting the PDF ends the run with exit code 1 and the status.

    The provider's own message could quote the PDF, so the log leaves it out.
    """

    mock = mock_providers(answers=[survey_answer()])
    rejection = "The PDF has more pages than this model accepts."
    mock.add_fault(message=rejection, route="model", status=400, times=None)

    result = run_cli([str(pdf_path(_SCAN)), "-d", "out", "-y"])

    assert result.exit_code == ExitCode.FAILED, result.output
    assert (
        "anthropic:claude-opus-5-5: The request failed with HTTP 400 (Bad Request). "
        f"The request carried {_SCAN} (2 pages, 85,909 bytes)." in result.stderr
    )
    assert rejection not in result.output + result.stderr
    assert _record().status == "failed"


def test_a_projection_answer_cut_off_ends_with_projection_s_error(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """A window's answer that uses all its output tokens ends the run with exit code 1.

    The error names the window and the settings to change, and no ``domain.json`` is
    written.
    """

    answers = canned_answers(_SCAN)
    mock_providers(
        **answers | {"projection_answers": {"section:u-p0000-001": OUTPUT_LIMIT}}
    )

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-np"])

    assert result.exit_code == ExitCode.FAILED, result.output
    assert "section:u-p0000-001" in result.stderr
    assert "the model used all 128,000 output tokens" in result.stderr
    assert "Raise advanced.projection.max_output_tokens" in result.stderr
    assert _record().status == "failed"
    assert not Path("out/domain.json").exists()


def test_a_request_that_would_go_over_max_cost_asks_before_it_is_sent(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
    tmp_path: Path,
) -> None:
    """When real usage beats the estimate, the next request's check asks again.

    At one dollar per million tokens, a ``max_cost`` of $1 is above the run's
    expected cost and above the first request's highest possible cost. The first
    answer fails a check and its 5,000,000 input tokens cost $5, so the check before
    the retry fails; answering no stops before the retry is sent.
    """

    mock = mock_providers(
        answers=[survey_answer(languages=[]), survey_answer()],
        input_tokens=5_000_000,
    )
    config_file = tmp_path / "settings.yaml"
    config_file.write_text(
        "advanced:\n"
        "  models:\n"
        "    anthropic:claude-opus-5-5:\n"
        "      input_usd_per_mtok: 1\n"
        "      output_usd_per_mtok: 1\n"
        "  survey:\n"
        "    check_retries: 1\n"
    )

    result = run_cli(
        [str(pdf_path(_SCAN)), "-c", str(config_file), "-d", "out", "-mc", "1"],
        input="y\nn\n",
        terminal=True,
    )

    assert result.exit_code == ExitCode.STOPPED, result.output
    assert result.output.index(_CONFIRM) < result.output.index(_OVER)
    assert _sent(mock) == ["upload", "model"]
    record = _record()
    assert record.status == "stopped"
    (warning,) = record.warnings
    assert (warning.details["check"], warning.details["allowed"]) == ("request", False)


def test_a_run_without_permission_never_reuses_recovered_results(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """A run with recovery off pays for its own answers after an authorized run.

    The first run, with ``-ro``, keeps its results under ``recovered``. The second,
    without it, reuses only the survey and its upload, which both runs make under
    the same visible-only rules. It sends every later request again, in any order,
    writes its results in the output folder and records recovery as off on every
    page.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    run_cli([str(pdf), "-y", "-d", "out", "-do", "-np", "-ro"])
    first = [(request.route, request.agent) for request in mock.requests]

    result = run_cli([str(pdf), "-y", "-d", "out", "-do", "-np"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    second = [(request.route, request.agent) for request in mock.requests][len(first) :]
    assert sorted(second, key=str) == sorted(first[2:], key=str)
    assert first[:2] == [("upload", None), ("model", "surveyor")]
    pages = pydelity.load("out").pages
    assert pages
    assert {page.inputs.recover_obscured for page in pages} == {False}
    assert pydelity.load("out").document is not None
    assert (Path("out/recovered") / _pdf_digest(pdf) / "document.json").exists()


@pytest.mark.parametrize(
    ("edited", "selection"),
    [(True, ["-c", "pages.yaml"]), (False, ["-p", "1"])],
    ids=["rejected_edit", "unknown_origin"],
)
def test_a_schema_error_with_pages_selected_says_a_new_proposal_needs_all_pages(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    canned_answers: Callable[[str], dict[str, object]],
    edited: bool,
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    selection: list[str],
) -> None:
    """With pages selected, a schema error says how to clear them before overwriting.

    ``schema_proposed.json`` is a broken edit or a file that no saved run wrote, and
    page 1 is selected in a config file or with ``-p``. The run stops before any
    request. The error says to copy the file, then that a new proposal needs all
    pages and how to clear the selection, and only then names
    ``--overwrite --no-pause``. A run that follows it surveys the PDF once, extracts
    both pages and replaces the file.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    mock = mock_providers(**answers)
    pdf = str(pdf_path(_SCAN))
    Path("pages.yaml").write_text('pages: "1"\n', encoding="utf-8")
    path = Path("out/schema_proposed.json")

    if edited:
        run_cli([pdf, "-y", "-d", "out", "--no-pause"])
        path.write_text("{", encoding="utf-8")
    else:
        path.parent.mkdir()
        path.write_text('{"type": "object", "properties": {}}', encoding="utf-8")

    placed = path.read_bytes()
    sent = len(mock.requests)

    stopped = run_cli([pdf, "-y", "-d", "out", *selection])

    assert stopped.exit_code == ExitCode.INVALID_INPUT, stopped.output
    before, command, _ = stopped.stderr.partition("--overwrite --no-pause")
    assert command
    copying, needs, clearing = before.partition(
        "A new proposal with overwrite requires all pages."
    )
    assert needs
    assert "Copy schema_proposed.json outside the output folder" in copying
    assert "Omit --pages (-p) and remove pages from your config file" in clearing
    assert len(mock.requests) == sent
    assert path.read_bytes() == placed

    replaced = run_cli([pdf, "-y", "-d", "out", "--overwrite", "--no-pause"])

    assert replaced.exit_code == ExitCode.COMPLETED, replaced.output
    agents = [
        request.agent for request in mock.requests[sent:] if request.route == "model"
    ]
    assert (agents.count("surveyor"), agents.count("extractor")) == (1, 2)
    assert json.loads(path.read_text(encoding="utf-8")) == proposal["domain_schema"]


def test_an_unpriced_model_s_estimate_line_gives_only_its_request_count(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """For a model with no known price, the estimate line gives no cost.

    The line says that no price is known and gives the step's planned requests.
    Without a terminal or ``--yes`` the run then stops with nothing sent.
    """

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli([str(pdf_path(_SCAN)), "-d", "out", "-m", _UNPRICED_MODEL])

    assert result.exit_code == ExitCode.STOPPED, result.output
    assert _log_line(result.stderr, "Survey cost estimate: ") == (
        "Survey cost estimate: unknown, no price is known "
        f"(3 planned requests to {_UNPRICED_MODEL}, conditional)"
    )
    assert mock.requests == []


def test_answering_no_at_the_terminal_stops_before_spending(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """After the estimate, answering no stops the run with exit code 3."""

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli([str(pdf_path(_SCAN)), "-d", "out"], input="n\n", terminal=True)

    assert result.exit_code == ExitCode.STOPPED, result.output
    assert _CONFIRM in result.output
    assert mock.requests == []
    assert _record().status == "stopped"


def test_answering_yes_at_the_terminal_runs_the_survey(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """After the estimate, answering yes runs the survey."""

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli([str(pdf_path(_SCAN)), "-d", "out"], input="y\n", terminal=True)

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert result.output.count(_CONFIRM) == 1
    assert _sent(mock) == ["upload", "model"]


def test_ctrl_c_at_the_question_records_an_interrupted_run(
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """Ctrl+C while the command waits for an answer exits with 130.

    ``run.json`` says the run was interrupted, and every file in the folder loads.
    """

    def interrupted(*args: object, **kwargs: object) -> bool:
        """Stand in for a question that the user answers with Ctrl+C."""

        raise KeyboardInterrupt

    mock = mock_providers(answers=[survey_answer()])
    monkeypatch.setattr(typer, "confirm", interrupted)

    result = run_cli([str(pdf_path(_SCAN)), "-d", "out"], terminal=True)

    assert result.exit_code == ExitCode.INTERRUPTED, result.output
    assert mock.requests == []
    assert _record().status == "interrupted"
    assert not list(Path("out").glob("*.tmp-*"))


def test_document_only_ends_the_run_once_the_document_is_written(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``-do`` ends the run after assembly, with no domain schema request or file.

    The estimate leaves the domain schema out, and the run's last step is assembly.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-do", "-np"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert "proposer" not in [request.agent for request in mock.requests]
    record = _record()
    assert record.status == "completed"
    assert [step.name for step in record.steps][-1] == "assembly"
    assert "Domain schema cost estimate" not in result.stderr
    assert "Assembly cost estimate" in result.stderr
    names = {path.name for path in Path("out").iterdir()}
    assert "document.json" in names
    assert not names & {"schema", "schema_notes.json", "schema_proposed.json"}


def test_schema_only_ends_the_run_once_the_domain_schema_is_made(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``-so`` ends the run after the domain schema, with no projection request or file.

    The estimate leaves projection out, and the run's last step is the domain schema.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-so", "-np"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert "projector" not in [request.agent for request in mock.requests]
    record = _record()
    assert record.status == "completed"
    assert [step.name for step in record.steps][-1] == "schema"
    assert "Projection cost estimate" not in result.stderr
    assert "Domain schema cost estimate" in result.stderr
    names = {path.name for path in Path("out").iterdir()}
    assert "schema_notes.json" in names
    assert not names & {"domain.json", "domain_coverage.json", "projection"}


def test_invalid_options_are_all_named_and_nothing_runs(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """Invalid options end with exit code 2, naming each, before anything is written."""

    mock = mock_providers(answers=[survey_answer()])

    options = [
        "-y",
        "-d",
        "out",
        "-m",
        "gemini:pro",
        "-mc",
        "-1",
        "-l",
        "en",
        "-l",
        "zz",
        "-p",
        "1,4-2",
    ]

    result = run_cli([str(pdf_path(_SCAN)), *options])

    assert result.exit_code == ExitCode.INVALID_INPUT, result.output
    assert "4 invalid settings:" in result.stderr
    for setting in ("- languages[1]:", "- max_cost:", "- model:", "- pages:"):
        assert setting in result.stderr
    assert mock.requests == []
    assert not Path("out").exists()


@pytest.mark.parametrize("option", ["--no-plain-text", "-npt"])
def test_no_plain_text_makes_no_plain_versions_and_leaves_them_out_of_the_estimate(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    option: str,
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``--no-plain-text`` and ``-npt`` turn plain versions off for the run.

    Assembly sends no plain-version request, and its estimate counts only the
    outline's and the chain's requests, where plain versions would add three more.
    The summary names no plain versions, and no text of ``document.json`` has one.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-np", option])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    agents = [request.agent for request in mock.requests if request.route == "model"]
    assert agents[-3:] == ["outliner", "proposer", "projector"]
    assert "simplifier" not in agents
    assert _log_line(result.stderr, "Assembly cost estimate: about $").endswith(
        " (6 planned requests to anthropic:claude-opus-5-5, conditional)"
    )
    assert "plain version" not in result.stderr
    document = pydelity.load("out").document
    assert document is not None
    assert not document.assembly.inputs.plain_text
    texts = [text for unit in document.units for text in unit_texts(unit)]
    assert texts
    assert all(text.plain is None for text in texts)


def test_no_recover_obscured_wins_over_a_config_grant(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    tmp_path: Path,
) -> None:
    """``-nro`` denies recovery that the config file grants for this PDF.

    The config names the PDF's own digest. With ``-nro`` the run logs that recovery
    is off and keeps its results in the output folder.
    """

    mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    config_file = tmp_path / "pydelity.yaml"
    config_file.write_text(
        f"recover_obscured: '{_pdf_digest(pdf)}'\n", encoding="utf-8"
    )

    options = ["-y", "-d", "out", "-do", "-np", "-nro"]
    result = run_cli([str(pdf), "--config", str(config_file), *options])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert _RECOVERY_OFF in " ".join(result.stderr.split())
    assert not Path("out/recovered").exists()
    assert Path("out/document.json").exists()


def test_over_max_cost_and_a_no_stops_with_nothing_sent(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """Answering no to the ``max_cost`` question stops before any upload or request."""

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli(
        [str(pdf_path(_SCAN)), "-d", "out", "-mc", "0.0001"], input="n\n", terminal=True
    )

    assert result.exit_code == ExitCode.STOPPED, result.output
    assert mock.requests == []
    record = _record()
    assert record.status == "stopped"
    assert record.warnings[0].details["allowed"] is False


def test_over_max_cost_warns_then_a_yes_completes_with_one_question(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """A run that could go over ``max_cost`` warns, asks once, and a yes completes."""

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli(
        [str(pdf_path(_SCAN)), "-d", "out", "--max-cost", "0.0001"],
        input="y\n",
        terminal=True,
    )

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert "over max_cost $0.0001" in result.stderr
    assert "plus what this run may still spend makes $" in result.stderr
    assert result.output.count(_OVER) == 1
    assert _CONFIRM not in result.output
    assert _sent(mock) == ["upload", "model"]
    (warning,) = _record().warnings
    assert warning.code == "max_cost_exceeded"
    assert (warning.details["check"], warning.details["allowed"]) == ("plan", True)


def test_over_max_cost_with_yes_completes_without_asking(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """``--yes`` goes over ``max_cost`` after the warning, with no question."""

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli(
        [str(pdf_path(_SCAN)), "-d", "out", "--max-cost", "0.0001", "--yes"],
        terminal=True,
    )

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert "could go over max_cost" in result.stderr
    assert _OVER not in result.output
    assert _sent(mock) == ["upload", "model"]


def test_over_max_cost_without_a_terminal_or_yes_stops(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """Over ``max_cost`` with no terminal and no ``--yes``, the run stops resumably.

    The error says what ``--yes`` would accept. With ``overwrite`` off, the summary
    says to run again.
    """

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli([str(pdf_path(_SCAN)), "-d", "out", "--max-cost", "0.0001"])

    assert result.exit_code == ExitCode.STOPPED, result.output
    assert mock.requests == []
    assert _record().status == "stopped"
    assert (
        "Only pass --yes if you accept the full plan, including repeated work and "
        "spending over max_cost." in result.stderr
    )
    assert "Run pydelity again to continue with overwrite off." in result.stderr
    assert "paid work starts again" not in result.stderr


def test_overwrite_with_no_pause_replaces_a_proposed_schema_that_is_not_json(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """The error for a broken ``schema_proposed.json`` gives options that replace it.

    A run stops before any request with exit code 2. It says to copy the file first,
    then names ``--overwrite --no-pause``. A run with those options redoes every step
    and writes a new proposal in place of the file, then fills it.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    mock = mock_providers(**answers)
    pdf = str(pdf_path(_SCAN))
    run_cli([pdf, "-y", "-d", "out", "--no-pause"])
    path = Path("out/schema_proposed.json")
    path.write_text("{", encoding="utf-8")
    sent = len(mock.requests)

    stopped = run_cli([pdf, "-y", "-d", "out"])

    assert stopped.exit_code == ExitCode.INVALID_INPUT, stopped.output
    assert "This run left your edit unchanged." in stopped.stderr
    before, command, _ = stopped.stderr.partition("(--overwrite --no-pause)")
    assert command
    assert "Copy schema_proposed.json outside the output folder" in before
    assert len(mock.requests) == sent

    replaced = run_cli([pdf, "-y", "-d", "out", "--overwrite", "--no-pause"])

    assert replaced.exit_code == ExitCode.COMPLETED, replaced.output
    agents = [
        request.agent for request in mock.requests[sent:] if request.route == "model"
    ]
    assert (agents[0], agents[-2:]) == ("surveyor", ["proposer", "projector"])
    assert json.loads(path.read_text(encoding="utf-8")) == proposal["domain_schema"]


def test_pages_and_no_pause_extract_only_those_pages_in_one_run(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``-p 2 -np`` surveys the PDF and extracts only page 2 in the same run.

    The estimate before spending covers the survey and page extraction. Page 1 has
    no page file, so page-break verification, assembly, the domain schema and
    projection make no request, are skipped with a warning naming page 1 and each of
    them, and the run still completes. The summary
    gives each step's status, page counts and cost, and lists the page's review issue
    with its step, its page numbered from 1 and its item.
    """

    answers = canned_answers(_SCAN)
    page_answers = answers["page_answers"]
    assert isinstance(page_answers, dict)
    flawed = json.loads(json.dumps(page_answers[1]["extractor"]))
    flawed["items"][0]["label"] = "Not a label"
    mock = mock_providers(
        answers=answers["answers"], page_answers={1: {"extractor": flawed}}
    )

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-p", "2", "-np"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    agents = [(r.page_index, r.agent) for r in mock.requests if r.route == "model"]
    assert agents == [(None, "surveyor")] + [(1, "extractor")] * 3
    record = _record()
    assert record.status == "completed"
    assert [(step.name, step.status) for step in record.steps] == [
        ("survey", "completed"),
        ("extraction", "completed"),
        ("page_breaks", "skipped"),
        ("assembly", "skipped"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    (warning,) = record.warnings
    assert (warning.code, warning.step, warning.details) == (
        "missing_page_files",
        "page_breaks",
        {"page_indexes": [0]},
    )
    assert warning.message == (
        "Page-break verification, assembly, the domain schema and projection need a "
        "current page file for every page, and page 1 has none. Run pydelity again "
        "without --pages (pages in the config file), or with pages that include it, "
        "to verify the page breaks, assemble the document, make the domain schema and "
        "fill it."
    )
    assert "Paused" not in result.stderr
    assert "Extraction cost estimate: about $" in result.stderr
    assert "(1 page, up to 3 requests to anthropic:claude-opus-5-5)" in result.stderr
    assert "Page-break verification cost estimate" not in result.stderr
    assert (
        "Run completed: survey completed, extraction completed (1 page selected: 1 "
        "extracted, 0 reused), page_breaks skipped, assembly skipped, schema "
        "skipped, projection skipped; cost $0.10 this run (survey $0.02, extraction "
        "$0.07)"
    ) in result.stderr
    assert _log_line(result.stderr, "  extraction, ") == "  extraction, page 2, labels"
    assert "Not a label" not in result.stderr
    assert [path.name for path in Path("out/pages").iterdir()] == ["0001.json"]


def test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``-ro`` grants recovery for this PDF and keeps its results apart.

    The log says recovery is on. The results go under ``recovered`` in a folder
    named by the PDF's SHA-256 digest, and none reach the output folder itself.
    Loading them needs that digest, and every page file records the permission.
    """

    mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)

    result = run_cli([str(pdf), "-y", "-d", "out", "-do", "-np", "-ro"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    assert _RECOVERY_ON in " ".join(result.stderr.split())
    digest = _pdf_digest(pdf)
    assert (Path("out/recovered") / digest / "document.json").exists()
    assert not Path("out/document.json").exists()
    pages = pydelity.load("out", recover_obscured=digest).pages
    assert pages
    assert {page.inputs.recover_obscured for page in pages} == {True}


@pytest.mark.parametrize("option", ["--styles", "-st"])
def test_styles_turns_on_styles_and_fills_for_the_run(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    option: str,
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``--styles`` and ``-st`` turn styles and fills on for the run.

    Each page request asks for the text's styles, each page file and
    ``document.json`` record the setting as on, and so does ``run.json``.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-np", option])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    extractor_bodies = [
        json.dumps(request.body)
        for request in mock.requests
        if request.agent == "extractor"
    ]
    assert len(extractor_bodies) == 2
    assert all("prompt_styles" in body for body in extractor_bodies)
    pages = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(Path("out/pages").glob("*.json"))
    ]
    assert [page["inputs"]["context"]["styles"] for page in pages] == [True, True]
    document = json.loads(Path("out/document.json").read_text(encoding="utf-8"))
    assert document["assembly"]["inputs"]["styles"] is True
    record = json.loads(Path("out/run.json").read_text(encoding="utf-8"))
    assert record["settings"]["styles"] is True


def test_temporary_failures_past_the_retries_end_with_the_status_and_retry_count(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
    tmp_path: Path,
) -> None:
    """A request failing more times than the retry setting ends with exit code 1.

    The log gives the status and the retries, and leaves out the provider's message.
    """

    mock = mock_providers(answers=[survey_answer()])
    mock.add_fault(
        message="Overloaded right now.", route="model", status=529, times=None
    )
    config_file = tmp_path / "settings.yaml"
    config_file.write_text("advanced:\n  provider_retries: 1\n")

    result = run_cli([str(pdf_path(_SCAN)), "-c", str(config_file), "-d", "out", "-y"])

    assert result.exit_code == ExitCode.FAILED, result.output
    assert _sent(mock) == ["upload", "model", "model"]
    assert "The request failed with HTTP 529." in result.stderr
    assert "Overloaded right now." not in result.output + result.stderr
    assert "It still failed after 1 retry (advanced.provider_retries)." in result.stderr


def test_the_pdf_argument_wins_over_the_config_file(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
    tmp_path: Path,
) -> None:
    """A PDF given on the command line replaces the config file's ``pdf``."""

    mock_providers(answers=[survey_answer()])
    config_file = tmp_path / "settings.json"
    config_file.write_text(
        json.dumps({"output_dir": "from-file", "pdf": str(pdf_path("irs_form_w9.pdf"))})
    )

    result = run_cli([str(pdf_path(_SCAN)), "-c", str(config_file), "-y"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    record = _record(str(tmp_path / "from-file"))
    assert Path(record.pdf.path) == pdf_path(_SCAN)


@pytest.mark.parametrize("option", ["-i", "--instructions"])
def test_the_removed_instructions_option_is_an_unknown_option(
    mock_providers: Callable[..., MockProviders],
    option: str,
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """Instructions have no option, so either spelling is a usage error, exit 2.

    The message is compared without its colors, which the error panel has when
    the environment asks for them, as on CI.
    """

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", option, "Read it."])

    output = click.unstyle(result.output)
    assert result.exit_code == ExitCode.INVALID_INPUT, output
    assert f"No such option: {option}" in output
    assert mock.requests == []
    assert not Path("out").exists()


@pytest.mark.parametrize("option", ["--translate-to", "-t"])
def test_translate_to_translates_the_document_after_assembly(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    option: str,
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
) -> None:
    """``--translate-to`` and ``-t`` turn translation on into the language they name.

    The estimate before spending adds translation, the translation request names
    the language, the run records a translation step between assembly and the
    domain schema, which projection follows, the summary counts the texts translated
    into it, and every text of ``document.json`` holds its translation.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-np", option, "fr"])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    (request,) = [request for request in mock.requests if request.agent == "translator"]
    assert request.target == "batch 1"
    assert "Translation into fr, batch 1 of 1." in json.dumps(request.body)
    assert [(step.name, step.status) for step in _record().steps][-4:] == [
        ("assembly", "completed"),
        ("translation", "completed"),
        ("schema", "completed"),
        ("projection", "completed"),
    ]
    assert "Translation cost estimate: about $" in result.stderr
    assert (
        "translation completed (36 texts into fr: 36 sent, 0 reused, 0 already in "
        "it; 36 plain versions made)" in result.stderr
    )
    document = pydelity.load("out").document
    assert document is not None
    assert document.translation is not None
    assert document.translation.language == "fr"
    texts = [text for unit in document.units for text in unit_texts(unit)]
    assert texts
    assert all(text.translation == f"[fr] {text.text}" for text in texts)


@pytest.mark.parametrize("option", ["--verify", "-vf"])
def test_verify_adds_a_verifier_request_for_each_step_and_to_the_estimate(  # noqa: PLR0913, PLR0917 - fixtures
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    option: str,
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_verdict: Callable[..., dict],
) -> None:
    """``--verify`` and ``-vf`` turn every step's verifier on.

    The survey, each page, the break, each of assembly's answers, the domain
    schema's proposal and each projection window's answer get a verifier request
    after their own, the estimate before spending names each step's verifier and
    counts its requests, and the ledger names each agent. The survey and the page
    files hold the verifiers' reviews, the verdict file holds the verifier's second
    judgment, which matches the first, ``document.json`` says that assembly's answers
    were reviewed, the domain schema's notes say that its proposal was, and
    ``domain.json`` that every window's answer was.
    """

    mock = mock_providers(**canned_answers(_SCAN), survey_verdicts=[survey_verdict()])

    result = run_cli([str(pdf_path(_SCAN)), "-y", "-d", "out", "-np", option])

    assert result.exit_code == ExitCode.COMPLETED, result.output
    agents = [
        (r.page_index, r.break_index, r.agent)
        for r in mock.requests
        if r.route == "model"
    ]
    # Pages run at the same time, so their requests can come in any order.
    assert agents[:2] == [(None, None, "surveyor"), (None, None, "verifier")]
    assert sorted(agents[2:6], key=str) == [
        (0, None, "extractor"),
        (0, None, "verifier"),
        (1, None, "extractor"),
        (1, None, "verifier"),
    ]
    assert agents[6:8] == [(None, 0, None), (None, 0, None)]
    assert len(agents) == 16
    # The outline and the plain versions can run at the same time.
    assert sorted(f"{r.agent} {r.reviews}" for r in mock.requests[-8:-4]) == [
        "outliner None",
        "simplifier None",
        "verifier outliner",
        "verifier simplifier",
    ]
    assert [f"{r.agent} {r.reviews}" for r in mock.requests[-4:-2]] == [
        "proposer None",
        "verifier proposer",
    ]
    assert [f"{r.agent} {r.reviews} {r.target}" for r in mock.requests[-2:]] == [
        "projector None section:u-p0000-001",
        "verifier projector section:u-p0000-001",
    ]
    assert "Extraction with its verifier cost estimate: about $" in result.stderr
    assert "(2 pages, up to 12 requests to anthropic:claude-opus-5-5)" in result.stderr
    assert (
        "Page-break verification with its verifier cost estimate: about $"
        in result.stderr
    )
    assert "(1 break, up to 6 requests to anthropic:claude-opus-5-5)" in result.stderr
    assert _log_line(
        result.stderr, "Assembly with its verifier cost estimate: about $"
    ).endswith(" (18 planned requests to anthropic:claude-opus-5-5, conditional)")
    assert "Domain schema with its verifier cost estimate: about $" in result.stderr
    assert "Projection with its verifier cost estimate: about $" in result.stderr
    assert "2 answers reviewed by the verifier" in result.stderr
    assert "(1 window, 1 asked, 0 reused, 1 reviewed by the verifier" in result.stderr
    loaded = pydelity.load("out")
    assert [(line.step, line.agent) for line in loaded.ledger[:2]] == [
        ("survey", "surveyor"),
        ("survey", "verifier"),
    ]
    assert [
        (line.step, line.page_index, line.agent) for line in loaded.ledger[6:8]
    ] == [
        ("page_breaks", 0, "judge"),
        ("page_breaks", 0, "verifier"),
    ]
    assert sorted((line.step, line.agent) for line in loaded.ledger[8:]) == [
        ("assembly", "outliner"),
        ("assembly", "simplifier"),
        ("assembly", "verifier"),
        ("assembly", "verifier"),
        ("projection", "projector"),
        ("projection", "verifier"),
        ("schema", "proposer"),
        ("schema", "verifier"),
    ]
    assert loaded.survey is not None
    assert loaded.survey.verification is not None
    assert all(page.verification is not None for page in loaded.pages)
    (verdict,) = loaded.breaks
    assert verdict.verification is not None
    assert verdict.verification.differences == []
    assert loaded.document is not None
    assert loaded.document.assembly.verified
    assert all(
        answer.verification is not None and answer.verification.passed
        for answer in loaded.document.assembly.answers
    )
    assert loaded.schema_notes is not None
    assert loaded.schema_notes.verified
    assert loaded.domain is not None
    assert loaded.domain.verified
    assert [
        (answer.target, answer.verification is not None)
        for answer in loaded.domain.answers
    ] == [("section:u-p0000-001", True)]


def test_verify_counts_the_survey_s_verifier_in_the_estimate_and_the_question(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """With ``--verify``, the estimate and the ``max_cost`` question count the verifier.

    ``max_cost`` lies between the survey's expected cost without its verifier and
    with it. The estimate line names the survey's verifier and counts its requests,
    the run asks once, and answering no sends nothing.
    """

    without = pydelity.estimate(pdf_path(_SCAN), output_dir="out")
    with_verifier = pydelity.estimate(pdf_path(_SCAN), output_dir="out", verify=True)
    assert without.expected_usd is not None
    assert with_verifier.expected_usd is not None
    max_cost = (without.expected_usd + with_verifier.expected_usd) / 2
    mock = mock_providers(answers=[survey_answer()])

    result = run_cli(
        [str(pdf_path(_SCAN)), "-d", "out", "-mc", f"{max_cost}", "--verify"],
        input="n\n",
        terminal=True,
    )

    assert result.exit_code == ExitCode.STOPPED, result.output
    assert "Survey with its verifier cost estimate: about $" in result.stderr
    assert (
        "(6 planned requests to anthropic:claude-opus-5-5, conditional)"
        in result.stderr
    )
    assert result.output.count(_OVER) == 1
    assert mock.requests == []


def test_without_a_terminal_or_yes_it_stops_before_spending(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    run_cli: Callable[..., Result],
    survey_answer: Callable[..., dict],
) -> None:
    """Without a terminal or ``--yes`` the command stops with exit code 3.

    Nothing is sent and the run is recorded as stopped. The facts were saved and
    their summary logged before the estimate and the attempt to ask.
    """

    mock = mock_providers(answers=[survey_answer()])

    result = run_cli([str(pdf_path(_SCAN)), "-d", "out", "--verbose"])

    assert result.exit_code == ExitCode.STOPPED, result.output
    log = result.stderr
    saved = log.index("Facts measured and saved to ")
    summary = log.index("No text layer on pages 0-1.")
    assert saved < summary < log.index("Survey cost estimate") < log.index("pass --yes")
    assert mock.requests == []
    assert pydelity.load("out").facts is not None
    assert _record().status == "stopped"
