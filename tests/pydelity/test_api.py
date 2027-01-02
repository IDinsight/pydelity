"""Tests for the Python API: measure, estimate, survey, run, load and async forms.

Runs that call a model use the stand-in provider server. The 2-page scanned PDF has
no repeated lines, so one simple answer fits it.
"""

# Standard Library
import asyncio
import gc
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import warnings

from collections.abc import Callable
from pathlib import Path
from typing import Literal

# Third Party Library
import pydantic_ai
import pytest

# Package Library
import pydelity

from pydelity.errors import ConfigError, OutputError, PydelityWarning
from tests.fixtures.mock_providers import MockProviders, RequestSize

# Stop the child at a real rename, without unwinding the writer's cleanup.
_INTERRUPT_SAVE = '''
import os
import sys
from pathlib import Path

import pydelity

folder = Path("out").resolve()
index = folder / "current.json"
page = folder / "pages/0000.json"
pair = {folder / "domain.json", folder / "domain_coverage.json"}
when = sys.argv[2]


def stop(event: str, args: tuple[object, ...]) -> None:
    """Exit before a destination rename or before the next index commit."""

    if event != "os.rename":
        return
    destination = Path(str(args[1]))
    if when == "before_page" and destination == page:
        os._exit(73)
    if when == "after_page" and destination == index and page.exists():
        os._exit(73)
    if when == "before_pair" and destination in pair:
        os._exit(73)


sys.addaudithook(stop)
if when == "before_pair":
    pydelity.project(output_dir="out", pdf=sys.argv[1])
else:
    pydelity.extract(output_dir="out", pages="1", pdf=sys.argv[1])
'''

# The output files that only `run` writes.
_RUN_ONLY_FILES = ("report", "report.html", "run.json")

# The 2-page scanned test PDF, with no text layer.
_SCAN = "irs_form_1040a_1965_scan.pdf"

# Each sync API function that runs an event loop, with its async version's name.
_SYNC_FUNCTIONS = (
    (pydelity.estimate, "aestimate"),
    (pydelity.extract, "aextract"),
    (pydelity.measure, "ameasure"),
    (pydelity.run, "arun"),
    (pydelity.survey, "asurvey"),
)


def _interrupt_save(
    pdf: Path, *, when: Literal["before_page", "after_page", "before_pair"]
) -> dict[str, Path]:
    """Exit a child process during a page save or a domain repair.

    Parameters
    ----------
    pdf
        The two-page scan.
    when
        Stop before or after the page rename or before the first rename of the pair.

    Returns
    -------
    dict[str, Path]
        The recorded temporary path for each unfinished destination.
    """

    child = subprocess.run(  # noqa: S603 - fixed script in this interpreter
        args=[sys.executable, "-c", _INTERRUPT_SAVE, str(pdf), when],
        capture_output=True,
        check=False,
        text=True,
        timeout=120,
    )
    assert child.returncode == 73, child.stderr
    index = json.loads(Path("out/current.json").read_bytes())
    staged = {
        intent["file"]: Path("out") / name
        for name, intent in index["pending_writes"].items()
    }
    assert staged.keys().isdisjoint(index["outputs"])
    return staged


def _never_awaited(caught: list[warnings.WarningMessage]) -> list[str]:
    """Pick out "coroutine was never awaited" warnings.

    Parameters
    ----------
    caught
        Warnings recorded by `warnings.catch_warnings`.

    Returns
    -------
    list[str]
        The messages of the warnings about unawaited coroutines.
    """

    return [
        str(item.message) for item in caught if "never awaited" in str(item.message)
    ]


def test_a_coverage_repair_stages_both_files_before_replacing_either(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """An interrupted repair hides both results and keeps the window answers."""

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    original = pydelity.project(output_dir="out", pdf=pdf)
    assert original is not None
    sent = len(mock.requests)
    coverage = Path("out/domain_coverage.json")
    coverage.unlink()

    staged = _interrupt_save(pdf, when="before_pair")
    interrupted = pydelity.load("out")
    assert (interrupted.domain, interrupted.domain_coverage) == (None, None)
    assert not coverage.exists()
    present = {name for name, path in staged.items() if path.is_file()}

    resumed = pydelity.project(output_dir="out", pdf=pdf)
    loaded = pydelity.load("out")
    assert len(mock.requests) == sent
    assert loaded.domain == resumed == original
    assert loaded.domain_coverage is not None
    assert present == {"domain.json", "domain_coverage.json"}


def test_a_pending_write_without_its_destination_cannot_delete_a_file(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A matching digest cannot make a bare temporary suffix a staging path."""

    mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    staged = _interrupt_save(pdf, when="before_page")["pages/0000.json"]
    data = staged.read_bytes()
    other = Path("out") / staged.suffix
    other.write_bytes(data)

    # Drop the destination from the pending name, keeping its recorded digest.
    index = Path("out/current.json")
    saved = json.loads(index.read_bytes())
    pending = saved["pending_writes"]
    pending[other.name] = pending.pop(staged.relative_to("out").as_posix())
    index.write_text(data=json.dumps(saved), encoding="utf-8")
    before = index.read_bytes()

    try:
        with pytest.raises(OutputError, match=r"current\.json"):
            pydelity.measure(output_dir="out", pdf=pdf)
    finally:
        assert other.is_file()
        assert other.read_bytes() == data
        assert staged.read_bytes() == data
        assert index.read_bytes() == before


def test_a_recovered_run_leaves_an_ordinary_page_save_pending(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """Opening the child must leave the ordinary folder's staged page alone."""

    mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    staged = _interrupt_save(pdf, when="before_page")["pages/0000.json"]
    data = staged.read_bytes()
    index = Path("out/current.json")
    pending = json.loads(index.read_bytes())["pending_writes"]

    # Stop at the new survey. No page in the child needs to be drawn.
    result = pydelity.run(
        output_dir="out", overwrite=True, pause=True, pdf=pdf, recover_obscured=True
    )

    assert result.record is not None
    assert result.record.status == "paused"
    assert result.output_dir.parent.name == "recovered"
    assert staged.is_file()
    assert staged.read_bytes() == data
    assert json.loads(index.read_bytes())["pending_writes"] == pending


def test_a_recovery_setting_that_is_not_a_boolean_stops_the_call(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A digest passed straight to a call is refused before any request.

    A call's own ``recover_obscured`` is a yes or no for the PDF it opens. Only a
    config names a PDF by its digest.
    """

    mock = mock_providers(answers=[survey_answer()])
    pdf = pdf_path(_SCAN)
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()

    with pytest.raises(ConfigError, match="recover_obscured must be a boolean"):
        pydelity.extract(pdf, output_dir="out", recover_obscured=digest)  # ty: ignore[invalid-argument-type]

    assert mock.requests == []


def test_aassemble_runs_the_earlier_steps_first_and_assemble_reuses_the_document(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`aassemble` runs every earlier step in one call, never pausing, and assembles.

    It surveys the new PDF, extracts its pages and verifies its page break before it
    assembles, and writes no run record or report, like `survey`. `assemble` then
    reuses every output and sends nothing, and `load` reads the same document.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    awaited = asyncio.run(pydelity.aassemble(pdf_path(_SCAN), output_dir="out"))

    assert isinstance(awaited, pydelity.DocumentFile)
    assert sorted(
        str(request.agent) for request in mock.requests if request.route == "model"
    ) == ["None", "extractor", "extractor", "outliner", "simplifier", "surveyor"]
    names = {path.name for path in Path("out").iterdir()}
    assert {"assembly", "document.json", "page_breaks", "pages"} <= names
    assert not names & set(_RUN_ONLY_FILES)
    requests = len(mock.requests)

    synced = pydelity.assemble(pdf_path(_SCAN), output_dir="out")

    assert len(mock.requests) == requests
    assert synced == awaited
    assert pydelity.load("out").document == awaited


def test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """``recover_obscured=True`` keeps page files apart, and ``False`` denies a grant.

    The authorized call writes its page files under ``recovered`` in a folder named
    by the PDF's digest. A second call passes a config that grants recovery for
    this PDF along with ``recover_obscured=False``, so it writes its own page files
    in the output folder, each recording recovery as off.
    """

    mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()

    granted = asyncio.run(
        pydelity.aextract(pdf, output_dir="out", recover_obscured=True)
    )
    denied = asyncio.run(
        pydelity.aextract(
            pdf,
            config={"output_dir": "out", "recover_obscured": digest},
            recover_obscured=False,
        )
    )

    assert {page.inputs.recover_obscured for page in granted} == {True}
    assert (Path("out/recovered") / digest / "pages").is_dir()
    assert {page.inputs.recover_obscured for page in denied} == {False}
    assert [page.page_index for page in pydelity.load("out").pages] == [0, 1]


def test_aextract_runs_the_survey_first_and_load_reads_the_page_files(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`aextract` surveys a new PDF, never pauses, and returns its page files.

    It writes no run record or report, like `survey`. `extract` then reuses the
    survey and the page files, and `load` reads the page files back in page order.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    awaited = asyncio.run(pydelity.aextract(pdf_path(_SCAN), output_dir="out"))

    names = sorted(path.name for path in Path("out").iterdir())
    assert names == [
        "cost.jsonl",
        "cost_state.json",
        "current.json",
        "figures",
        "pages",
        "pdf_facts.json",
        "pdf_survey.json",
        "uploads.json",
    ]
    assert [page.page_index for page in awaited] == [0, 1]
    requests = len(mock.requests)

    synced = pydelity.extract(pdf_path(_SCAN), output_dir="out")

    assert len(mock.requests) == requests
    assert synced == awaited
    loaded = pydelity.load("out")
    assert loaded.pages == awaited
    assert loaded.record is None
    assert isinstance(loaded.pages[0], pydelity.PageFile)


def test_an_installed_page_survives_a_stop_before_the_index_commit(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """Inspection hides an unfinished save and resuming keeps the paid page."""

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    staged = _interrupt_save(pdf, when="after_page")["pages/0000.json"]
    page = Path("out/pages/0000.json")
    data = page.read_bytes()
    index = Path("out/current.json")
    pending = index.read_bytes()
    sent = len(mock.requests)
    assert not staged.exists()
    assert [r.agent for r in mock.requests if r.route == "model"] == [
        "surveyor",
        "extractor",
    ]

    assert pydelity.load("out").pages == []
    plan = pydelity.estimate(output_dir="out", pages="1", pdf=pdf)
    assert next(step for step in plan.steps if step.name == "extraction").reused
    assert index.read_bytes() == pending

    resumed = pydelity.extract(output_dir="out", pages="1", pdf=pdf)
    assert len(mock.requests) == sent
    assert [result.page_index for result in resumed] == [0]
    assert page.read_bytes() == data
    assert pydelity.load("out").pages == resumed
    assert json.loads(index.read_bytes())["pending_writes"] == {}


def test_apropose_schema_runs_every_earlier_step_without_pausing_and_reuses_it(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`apropose_schema` runs every step in one call, never pausing, and proposes.

    Assembly asks for an outline, where `run` would pause by default, and the call
    goes on to the proposal. It writes no run record or report, like `survey`.
    `propose_schema` then reuses every output and sends nothing, and `load` reads the
    same notes.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    awaited = asyncio.run(pydelity.apropose_schema(pdf_path(_SCAN), output_dir="out"))

    assert isinstance(awaited, pydelity.SchemaNotesFile)
    agents = [str(request.agent) for request in mock.requests if request.route]
    assert "outliner" in agents
    assert agents[-1] == "proposer"
    names = {path.name for path in Path("out").iterdir()}
    assert {"document.json", "schema", "schema_notes.json"} <= names
    assert "schema_proposed.json" in names
    assert not names & set(_RUN_ONLY_FILES)
    requests = len(mock.requests)

    synced = pydelity.propose_schema(pdf_path(_SCAN), output_dir="out")

    assert len(mock.requests) == requests
    assert synced == awaited
    assert pydelity.load("out").schema_notes == awaited


def test_assemble_with_only_some_pages_warns_and_assembles_nothing(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """With ``pages`` leaving page 1 without a page file, nothing is assembled.

    `assemble` surveys the PDF and extracts page 2, then warns which page has no
    page file and returns ``None``, with no page-break or assembly request and no
    ``document.json``.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    with pytest.warns(PydelityWarning, match="page 1 has none") as caught:
        document = pydelity.assemble(pdf_path(_SCAN), output_dir="out", pages=2)

    assert document is None
    assert any("assemble the document" in str(item.message) for item in caught)
    assert [
        (request.agent, request.page_index)
        for request in mock.requests
        if request.route == "model"
    ] == [("surveyor", None), ("extractor", 1)]
    assert not Path("out/document.json").exists()


def test_async_estimate_gives_what_estimate_gives_and_raises_alike(
    pdf_path: Callable[[str], Path],
) -> None:
    """`aestimate` returns the same estimate as `estimate`, and the same error.

    Both cover page extraction with its verifier when the run goes on with the
    verifier on.
    """

    synced = pydelity.estimate(pdf_path(_SCAN), max_cost="1", pause=False, verify=True)
    with pytest.raises(ConfigError) as sync_error:
        pydelity.estimate(pdf_path(_SCAN), languages=["zz"])

    awaited = asyncio.run(
        pydelity.aestimate(pdf_path(_SCAN), max_cost="1", pause=False, verify=True)
    )
    with pytest.raises(ConfigError) as async_error:
        asyncio.run(pydelity.aestimate(pdf_path(_SCAN), languages=["zz"]))

    assert awaited == synced
    assert (awaited.steps[1].name, awaited.steps[1].verifier) == ("extraction", True)
    assert str(async_error.value) == str(sync_error.value)


def test_async_measure_gives_what_measure_gives(
    pdf_path: Callable[[str], Path],
) -> None:
    """`ameasure`, awaited in a running loop, returns the same facts as `measure`."""

    synced = pydelity.measure(pdf_path(_SCAN), output_dir="sync")

    awaited = asyncio.run(pydelity.ameasure(pdf_path(_SCAN), output_dir="async"))

    assert awaited.model_dump(exclude={"measured_at"}) == synced.model_dump(
        exclude={"measured_at"}
    )


def test_async_run_gives_what_run_gives_with_the_same_warnings(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`arun` ends like `run` and issues the same `PydelityWarning`.

    Both run the survey and page extraction without a pause and give the same
    pages.
    """

    mock_providers(**canned_answers(_SCAN))
    with pytest.warns(PydelityWarning) as sync_warnings:
        synced = pydelity.run(
            pdf_path(_SCAN),
            allow_over_max_cost=True,
            max_cost="0.0001",
            output_dir="s",
            pause=False,
        )

    with pytest.warns(PydelityWarning) as async_warnings:
        awaited = asyncio.run(
            pydelity.arun(
                pdf_path(_SCAN),
                allow_over_max_cost=True,
                max_cost="0.0001",
                output_dir="a",
                pause=False,
            )
        )

    assert awaited.record is not None
    assert synced.record is not None
    assert awaited.record.status == synced.record.status == "completed"
    assert awaited.survey == synced.survey
    assert [page.items for page in awaited.pages] == [
        page.items for page in synced.pages
    ]
    assert [w.code for w in awaited.record.warnings] == ["max_cost_exceeded"]
    assert [w.code for w in synced.record.warnings] == ["max_cost_exceeded"]
    assert [str(w.message) for w in async_warnings] == [
        str(w.message) for w in sync_warnings
    ]


def test_async_survey_gives_what_survey_gives(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """`asurvey` returns the same survey as `survey` for the same answer."""

    mock_providers(answers=[survey_answer()])
    synced = pydelity.survey(pdf_path(_SCAN), output_dir="sync")

    awaited = asyncio.run(pydelity.asurvey(pdf_path(_SCAN), output_dir="async"))

    assert awaited == synced


def test_cancelling_arun_records_an_interrupted_run_with_valid_files(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Cancelling `arun` mid-request records ``interrupted``; every file still loads."""

    mock = mock_providers(answers=[survey_answer()], delay_seconds=5)

    async def run_then_cancel() -> None:
        """Start a run, cancel it while its model request waits, and await it."""

        task = asyncio.create_task(pydelity.arun(pdf_path(_SCAN), output_dir="out"))
        assert await asyncio.to_thread(mock.wait_for_model_request, 10)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(run_then_cancel())

    loaded = pydelity.load("out")
    assert loaded.record is not None
    assert (loaded.record.status, loaded.record.steps[0].status) == (
        "interrupted",
        "stopped",
    )
    assert loaded.facts is not None
    assert loaded.survey is None
    assert loaded.ledger == []
    assert not list(Path("out").glob("*.tmp-*"))


def test_event_loop_stays_responsive_while_measuring(
    pdf_path: Callable[[str], Path],
) -> None:
    """The loop keeps running other tasks while `ameasure` measures the PDF.

    Measuring runs off the loop, so the longest wait between two turns of a ticking
    task is a fraction of the measurement. Measuring on the loop would make that
    wait as long as the whole measurement.
    """

    async def measure_and_tick() -> tuple[float, float, int]:
        """Measure the PDF while a task records the waits between its turns."""

        waits: list[float] = []
        done = asyncio.Event()

        async def tick() -> None:
            """Record how long each turn waits, until the measurement ends."""

            last = time.perf_counter()
            while not done.is_set():
                await asyncio.sleep(0.001)
                now = time.perf_counter()
                waits.append(now - last)
                last = now

        ticker = asyncio.create_task(tick())
        await asyncio.sleep(0)
        started = time.perf_counter()
        await pydelity.ameasure(
            pdf_path("irs_w9_instructions.pdf"), output_dir="out", overwrite=True
        )
        measuring = time.perf_counter() - started
        done.set()
        await ticker
        return measuring, max(waits), len(waits)

    measuring, longest_wait, turns = asyncio.run(measure_and_tick())

    assert turns >= 3
    assert longest_wait < 0.6 * measuring


def test_load_leaves_out_the_page_files_of_another_pdf(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`load` returns only the page files made from the PDF in ``pdf_facts.json``.

    Two page files from another PDF are left out, even the one naming a figure image
    that is missing. A page file of the folder's own PDF changed by hand to name a
    missing figure image no longer matches what extraction wrote, so it is left out
    too instead of raising.
    """

    mock_providers(**canned_answers(_SCAN))
    pydelity.extract(pdf_path(_SCAN), output_dir="out")
    own = json.loads(Path("out/pages/0000.json").read_text("utf-8"))
    figure = {
        "cell": None,
        "crop": "figures/p0003-001.png",
        "description": "A seal.",
        "description_language": "en",
        "styles": [],
        "text": None,
    }
    for index, with_figure in ((3, True), (4, False)):
        other = json.loads(json.dumps(own))
        other["inputs"]["pdf_sha256"] = "0" * 64
        other["page_index"] = index
        if with_figure:
            other["items"][0] |= {"figure": figure, "kind": "figure"}
        Path(f"out/pages/{index:04d}.json").write_text(json.dumps(other), "utf-8")

    loaded = pydelity.load("out")

    assert [page.page_index for page in loaded.pages] == [0, 1]
    own["items"][0] |= {"figure": figure, "kind": "figure"}
    Path("out/pages/0000.json").write_text(json.dumps(own), "utf-8")
    assert [page.page_index for page in pydelity.load("out").pages] == [1]


@pytest.mark.parametrize(
    ("name", "damage"),
    [
        ("domain.json", b"\xffprivate text"),
        ("domain_coverage.json", b'{"sections":"private text"}'),
    ],
)
def test_load_names_a_malformed_projection_file_and_project_repairs_it_locally(
    canned_answers: Callable[[str], dict[str, object]],
    damage: bytes,
    mock_providers: Callable[..., MockProviders],
    name: str,
    pdf_path: Callable[[str], Path],
) -> None:
    """Loading names the damage. Projection repairs the pair without a request."""

    mock = mock_providers(**canned_answers(_SCAN))
    pdf = pdf_path(_SCAN)
    original = pydelity.run(output_dir="out", pause=False, pdf=pdf)
    assert original.domain is not None
    assert original.domain_coverage is not None
    sent = len(mock.requests)
    folder = Path("out")
    damaged = folder / name
    damaged.write_bytes(damage)
    if name == "domain_coverage.json":
        (folder / "domain.json").unlink()

    def contents() -> dict[Path, bytes]:
        """Read every remaining file, including the index and spending history."""

        return {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}

    before = contents()
    with pytest.raises(OutputError) as error:
        pydelity.load(folder)
    assert name in str(error.value)
    assert "private text" not in str(error.value)
    assert contents() == before

    with pytest.warns(PydelityWarning):
        rebuilt = pydelity.project(output_dir=folder, pdf=pdf)
    loaded = pydelity.load(folder)
    assert len(mock.requests) == sent
    assert loaded.domain == rebuilt
    assert rebuilt is not None
    assert rebuilt == original.domain.model_copy(
        update={"projected_at": rebuilt.projected_at}
    )
    assert loaded.domain_coverage == original.domain_coverage


def test_load_of_a_copied_folder_gives_the_results_of_the_original(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A copy of an output folder loads the same results, without the original.

    After a run, the folder is copied and the original is deleted. `load` returns
    everything the run returned, apart from the folder's own path.
    """

    mock_providers(**canned_answers(_SCAN))
    result = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)
    assert result.domain is not None

    shutil.copytree("out", "copied")
    shutil.rmtree("out")

    copied = pydelity.load("copied")
    assert copied == result.model_copy(update={"output_dir": copied.output_dir})


def test_load_of_a_damaged_file_raises_naming_it(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """`load` raises `OutputError` naming a file that is not valid JSON."""

    mock_providers(answers=[survey_answer()])
    pydelity.run(pdf_path(_SCAN), output_dir="out")
    Path("out/pdf_survey.json").write_text('{"schema_version": "1.0", ', "utf-8")

    with pytest.raises(OutputError, match=r"pdf_survey\.json"):
        pydelity.load("out")


def test_load_of_a_damaged_page_file_raises_naming_it(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`load` raises `OutputError` naming a page file that does not validate."""

    mock_providers(**canned_answers(_SCAN))
    pydelity.extract(pdf_path(_SCAN), output_dir="out")
    Path("out/pages/0001.json").write_text('{"page_index": 1}', "utf-8")

    with pytest.raises(OutputError, match=r"0001\.json"):
        pydelity.load("out")


def test_load_of_a_folder_without_facts_gives_no_pages(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """Without ``pdf_facts.json`` the folder's PDF is unknown, so no page is loaded.

    The survey made from those facts is not loaded either. The ledger still loads.
    """

    mock_providers(**canned_answers(_SCAN))
    extracted = pydelity.extract(pdf_path(_SCAN), output_dir="out")
    assert len(extracted) == 2
    Path("out/pdf_facts.json").unlink()

    loaded = pydelity.load("out")

    assert (loaded.facts, loaded.pages, loaded.survey) == (None, [], None)
    assert len(loaded.ledger) == 3


def test_load_of_a_measured_folder_gives_only_the_facts(
    pdf_path: Callable[[str], Path],
) -> None:
    """A folder that only `measure` wrote loads, with every other part empty."""

    facts = pydelity.measure(pdf_path(_SCAN), output_dir="out")

    loaded = pydelity.load("out")

    assert loaded.facts == facts
    assert (loaded.record, loaded.survey, loaded.ledger) == (None, None, [])


def test_load_of_a_missing_folder_raises(tmp_path: Path) -> None:
    """`load` of a folder that does not exist raises `OutputError` naming it."""

    with pytest.raises(OutputError, match="does not exist"):
        pydelity.load(tmp_path / "nowhere")


def test_load_reads_back_what_run_returned_and_costs_add_up(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """`load` of a run's folder equals the run's result, with no key or network.

    Each response is one ledger line; a run's cost is its own lines, and the
    folder's total counts every run.
    """

    mock_providers(answers=[survey_answer()])
    first = pydelity.run(pdf_path(_SCAN), output_dir="out")
    second = pydelity.run(pdf_path(_SCAN), output_dir="out", overwrite=True)

    loaded = pydelity.load("out")

    assert loaded == second
    assert len(loaded.ledger) == 2
    assert second.record is not None
    assert first.record is not None
    own = [line for line in loaded.ledger if line.run_id == second.record.run_id]
    assert len(own) == 1
    cost = second.record.cost
    assert cost.run_usd == own[0].cost_usd
    assert cost.by_step == {"survey": own[0].cost_usd}
    assert cost.output_folder_usd == sum(
        line.cost_usd for line in loaded.ledger if line.cost_usd is not None
    )
    assert first.record.cost.output_folder_usd == first.record.cost.run_usd
    assert second.record.steps[0].requests == 1


def test_load_rejects_a_non_json_number_in_the_domain_value(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A bare NaN is invalid JSON even where the schema allows arbitrary values."""

    mock = mock_providers(**canned_answers(_SCAN))
    pydelity.project(output_dir="out", pdf=pdf_path(_SCAN))
    sent = len(mock.requests)
    path = Path("out/domain.json")
    domain = json.loads(path.read_bytes())
    domain["value"] = {"amount": float("nan")}
    malformed = json.dumps(domain, allow_nan=True).encode()
    assert b'"amount": NaN' in malformed
    path.write_bytes(malformed)

    with pytest.raises(OutputError, match=r"domain\.json"):
        pydelity.load("out")
    assert path.read_bytes() == malformed
    assert len(mock.requests) == sent


def test_load_returns_the_document_only_while_its_page_files_match(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`load` gives ``document.json`` only while the page files it was made from match.

    After a run, it reads back the document the run returned. Once a page file it
    was made from has changed by hand, neither that page file nor the document is
    returned, since neither matches what the run wrote.
    """

    mock_providers(**canned_answers(_SCAN))
    result = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)

    assert result.document is not None
    assert pydelity.load("out").document == result.document

    path = Path("out/pages/0001.json")
    page = json.loads(path.read_text("utf-8"))
    text_item = next(item for item in page["items"] if item["text"] is not None)
    text_item["text"] = f"{text_item['text']} Changed."
    path.write_text(json.dumps(page), "utf-8")

    changed = pydelity.load("out")

    assert [page.page_index for page in changed.pages] == [0]
    assert changed.document is None


def test_load_works_inside_a_running_loop(pdf_path: Callable[[str], Path]) -> None:
    """`load` is sync only and needs no event loop, so it works inside one."""

    facts = pydelity.measure(pdf_path(_SCAN), output_dir="out")

    async def load_in_loop() -> pydelity.RunResult:
        """Load the folder while this coroutine's loop is running."""

        return pydelity.load("out")

    assert asyncio.run(load_in_loop()).facts == facts


def test_measure_saves_the_facts_with_no_key_and_reuses_them(
    log_messages: list[tuple[str, str]],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
) -> None:
    """`measure` needs no API key or provider and writes ``pdf_facts.json`` only.

    It returns the saved facts and logs the text layer's quality. The log leaves out
    the running lines, which quote the PDF. A second call reuses the facts.
    """

    monkeypatch.delenv("ANTHROPIC_API_KEY")
    monkeypatch.delenv("OPENAI_API_KEY")

    first = pydelity.measure(
        pdf_path("caps_english_hl_pages_28_35.pdf"), output_dir="out"
    )
    second = pydelity.measure(
        pdf_path("caps_english_hl_pages_28_35.pdf"), output_dir="out"
    )

    saved = json.loads(Path("out/pdf_facts.json").read_text(encoding="utf-8"))
    assert sorted(path.name for path in Path("out").iterdir()) == [
        "current.json",
        "pdf_facts.json",
    ]
    assert first == pydelity.PdfFacts.model_validate(saved)
    assert second == first
    info = [text for level, text in log_messages if level == "INFO"]
    assert info.count("  Every page has a text layer.") == 2
    quoted = max((line.text for line in first.facts.repeated_lines), key=len)
    assert not [text for _, text in log_messages if quoted in text]
    assert (
        info.count(
            "Facts reused from " + str(Path("out").absolute() / "pdf_facts.json")
        )
        == 1
    )


def test_pages_past_the_pdf_stop_every_function_before_any_request(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A page number past the PDF's last page raises `ConfigError` naming ``pages``.

    `run`, `extract` and `estimate` all stop before writing anything or sending any
    request.
    """

    mock = mock_providers(answers=[survey_answer()])

    for function in (pydelity.run, pydelity.extract, pydelity.estimate):
        with pytest.raises(ConfigError) as raised:
            function(pdf_path(_SCAN), output_dir="out", pages="1,3-4")
        message = str(raised.value)
        assert "pages" in message
        assert "2 pages" in message

    assert mock.requests == []
    assert not Path("out").exists()


def test_propose_schema_maps_a_user_schema_and_proposes_nothing(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """With ``schema`` set, `propose_schema` maps the outline to it and proposes none.

    It sends one mapping request after the earlier steps and no proposal request,
    writes no ``schema_proposed.json``, and returns notes on the user's schema.
    """

    user_schema = {
        "additionalProperties": False,
        "properties": {"lines": {"type": "string"}},
        "required": ["lines"],
        "type": "object",
    }
    Path("mine.json").write_text(json.dumps(user_schema), encoding="utf-8")
    mock = mock_providers(**canned_answers(_SCAN))

    notes = pydelity.propose_schema(
        pdf_path(_SCAN), output_dir="out", schema="mine.json"
    )

    assert notes is not None
    agents = [request.agent for request in mock.requests if request.route == "model"]
    assert (agents[-1], agents.count("mapper"), agents.count("proposer")) == (
        "mapper",
        1,
        0,
    )
    assert (notes.schema_source, notes.domain_schema) == ("user", user_schema)
    assert not Path("out/schema_proposed.json").exists()


def test_propose_schema_with_only_some_pages_warns_and_proposes_nothing(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """With ``pages`` leaving page 1 without a page file, nothing is proposed.

    `propose_schema` surveys the PDF and extracts page 2, then warns which page has
    no page file and returns ``None``, with no later request and no domain schema
    file.
    """

    mock = mock_providers(**canned_answers(_SCAN))

    with pytest.warns(PydelityWarning, match="page 1 has none") as caught:
        notes = pydelity.propose_schema(pdf_path(_SCAN), output_dir="out", pages=2)

    assert notes is None
    assert any("make the domain schema" in str(item.message) for item in caught)
    assert [
        (request.agent, request.page_index)
        for request in mock.requests
        if request.route == "model"
    ] == [("surveyor", None), ("extractor", 1)]
    names = {path.name for path in Path("out").iterdir()}
    assert not names & {"schema", "schema_notes.json", "schema_proposed.json"}


def test_propose_schema_with_overwrite_replaces_a_proposed_schema_that_is_not_json(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """`propose_schema` with ``overwrite`` replaces a broken ``schema_proposed.json``.

    Without ``overwrite`` it stops before any request. With ``overwrite`` it never
    pauses, so it redoes every step from the survey and writes a new proposal in
    place of the file.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pydelity.propose_schema(pdf_path(_SCAN), output_dir="out")
    path = Path("out/schema_proposed.json")
    path.write_text("{", encoding="utf-8")
    sent = len(mock.requests)

    with pytest.raises(ConfigError, match=r"schema_proposed\.json"):
        pydelity.propose_schema(pdf_path(_SCAN), output_dir="out")

    assert len(mock.requests) == sent

    notes = pydelity.propose_schema(pdf_path(_SCAN), output_dir="out", overwrite=True)

    agents = [
        request.agent for request in mock.requests[sent:] if request.route == "model"
    ]
    assert (agents[0], agents[-1]) == ("surveyor", "proposer")
    assert notes is not None
    assert notes.schema_source == "proposed"
    assert json.loads(path.read_text(encoding="utf-8")) == notes.domain_schema


def test_run_continues_from_a_copied_folder_without_new_requests(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A run on a copy of a finished folder reuses all of its answers.

    After a run, the folder is copied and the original is deleted. Running the same
    PDF with the copy sends no request and gives the same results.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    first = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)
    assert first.domain is not None
    sent = len(mock.requests)

    shutil.copytree("out", "copied")
    shutil.rmtree("out")

    second = pydelity.run(pdf_path(_SCAN), output_dir="copied", pause=False)
    assert len(mock.requests) == sent
    assert second.document == first.document
    assert second.domain == first.domain


def test_run_continues_when_only_the_times_and_permissions_of_its_files_change(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """New times and permissions on a run's files neither stop it nor cost a request.

    Backup and sync programs change them while a run works. Here the PDF, the settings
    file and the saved files change at every model request. The run completes with as
    many requests as an undisturbed run, and running again sends none.
    """

    def disturb(_: RequestSize) -> bool:
        """Change the files' times and permissions, and accept the request."""

        for name in (
            "in.pdf",
            "config.yaml",
            "out/pdf_facts.json",
            "out/cost.jsonl",
            "out/pages/0000.json",
        ):
            path = Path(name)

            if path.exists():
                path.chmod(0o600)
                os.utime(path, (disturbed[0], disturbed[0]))

        disturbed[0] += 1
        return False

    disturbed = [1_000_000_000]
    shutil.copy(pdf_path(_SCAN), "in.pdf")
    Path("config.yaml").write_text("pause: false\n", "utf-8")

    mock = mock_providers(**canned_answers(_SCAN))
    pydelity.run("in.pdf", config="config.yaml", output_dir="undisturbed")
    expected = len(mock.requests)

    mock = mock_providers(**canned_answers(_SCAN), too_long=disturb)
    result = pydelity.run("in.pdf", config="config.yaml", output_dir="out")
    assert result.domain is not None
    assert disturbed[0] > 1_000_000_000
    assert len(mock.requests) == expected

    pydelity.run("in.pdf", config="config.yaml", output_dir="out")
    assert len(mock.requests) == expected


def test_survey_writes_the_step_outputs_but_no_run_record_or_report(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """`survey` saves only its results and the index of current outputs.

    Its results are the facts, the survey, the ledger with its checkpoint and the
    upload record.
    """

    mock_providers(answers=[survey_answer()])

    survey = pydelity.survey(pdf_path(_SCAN), output_dir="out")

    names = sorted(path.name for path in Path("out").iterdir())
    assert names == [
        "cost.jsonl",
        "cost_state.json",
        "current.json",
        "pdf_facts.json",
        "pdf_survey.json",
        "uploads.json",
    ]
    assert not set(_RUN_ONLY_FILES) & set(names)
    assert pydelity.load("out").survey == survey


@pytest.mark.parametrize(
    ("function", "async_name"), _SYNC_FUNCTIONS, ids=[a for _, a in _SYNC_FUNCTIONS]
)
def test_sync_function_in_a_running_loop_raises_and_writes_nothing(
    async_name: str, function: Callable[..., object], pdf_path: Callable[[str], Path]
) -> None:
    """A sync function called inside an event loop names the async one to await.

    It writes nothing and leaves no unawaited coroutine behind.
    """

    async def call_in_loop() -> None:
        """Call the sync function while this coroutine's loop is running."""

        with pytest.raises(RuntimeError) as raised:
            function(pdf_path(_SCAN), output_dir="out")
        assert f"await pydelity.{async_name}(...)" in str(raised.value)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        asyncio.run(call_in_loop())
        gc.collect()

    assert not Path("out").exists()
    assert _never_awaited(caught) == []


def test_the_python_api_turns_off_pydantic_ai_s_first_run_banner(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
) -> None:
    """A run from Python turns PydanticAI's first-run banner off, as the CLI does.

    PydanticAI never shows the banner under pytest, so the test checks the flag
    that turns it off rather than the printed output.
    """

    monkeypatch.setattr(pydantic_ai, "BANNER_ENABLED", True)
    mock_providers(**canned_answers(_SCAN))

    pydelity.extract(pdf_path(_SCAN), output_dir="out")

    assert pydantic_ai.BANNER_ENABLED is False


def test_two_async_surveys_on_different_folders_run_in_one_loop(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Two `asurvey` calls gathered in one loop both finish, each in its folder.

    Each model request waits 2 seconds at the stand-in, longer than either PDF's
    local checks take, so the two requests overlap only if the surveys run at the
    same time.
    """

    mock = mock_providers(answers=[survey_answer()], delay_seconds=2.0)

    async def both() -> list[pydelity.PdfSurvey]:
        """Run two surveys at the same time."""

        surveys = await asyncio.gather(
            pydelity.asurvey(pdf_path(_SCAN), output_dir="one"),
            pydelity.asurvey(pdf_path("irs_pub1_arabic.pdf"), output_dir="two"),
        )
        return list(surveys)

    one, two = asyncio.run(both())

    assert one.inputs.pdf_name == _SCAN
    assert two.inputs.pdf_name == "irs_pub1_arabic.pdf"
    assert [len(pydelity.load(f).ledger) for f in ("one", "two")] == [1, 1]
    assert sum(1 for request in mock.requests if request.route == "model") == 2
    assert mock.max_in_flight == 2
