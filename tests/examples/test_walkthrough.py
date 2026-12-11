"""Tests for the walkthrough notebook in ``examples/``.

One test runs the committed notebook from top to bottom in a Jupyter kernel against
the stand-in provider server, as a user would run it. The others read the committed
file without running it.
"""

# Standard Library
import json
import re
import shutil
import sys

from collections.abc import Callable
from pathlib import Path

# Third Party Library
import nbformat
import pytest

from nbclient import NotebookClient
from nbformat import NotebookNode

# Package Library
from tests.fixtures.mock_providers import MockProviders

# The most seconds one cell may run before the test fails.
_CELL_TIMEOUT_SECONDS = 120

# The pydelity functions the notebook calls, in order: the cost estimate, every step
# in pipeline order, then `load` for what the walkthrough cost.
_EXPECTED_CALLS = [
    "aestimate",
    "asurvey",
    "aextract",
    "averify_breaks",
    "aassemble",
    "atranslate",
    "apropose_schema",
    "aproject",
    "load",
]

# The requests one walk through every step sends the stand-in, as (route, status): the
# survey's upload and its model request, an extractor request for each of the PDF's 2
# pages, a judge request for its 1 page break, assembly's outline request and 1 batch
# of plain versions, translation's 1 batch and 1 batch of the translations' plain
# versions, the domain schema's proposal, then projection's request for its 1 window.
# A step that reuses what an earlier cell saved sends nothing.
_EXPECTED_REQUESTS = [("upload", 200)] + [("model", 200)] * 10

# The name of the kernel the test writes. No other kernel on the machine has it, so
# none can replace it.
_KERNEL_NAME = "pydelity-walkthrough-test"

# The most seconds the kernel may take to start.
_KERNEL_STARTUP_SECONDS = 60

# The notebook as committed, in the repository's examples/ folder.
_NOTEBOOK = Path(__file__).absolute().parents[2] / "examples" / "walkthrough.ipynb"

# The PDF the notebook runs on. The notebook finds it at
# ../tests/fixtures/pdfs/ from examples/.
_PDF_NAME = "irs_form_1040a_1965_scan.pdf"

# A call to a pydelity function in a code cell, such as `pydelity.asurvey(`.
_PYDELITY_CALL = re.compile(r"\bpydelity\.(\w+)\(")


def _install_kernel(*, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Write a kernel that runs on this test's Python, and keep Jupyter's files apart.

    The kernel runs ipykernel on `sys.executable`, so the notebook imports the
    pydelity this test session tests. Jupyter's and IPython's config, data and runtime
    folders move into the temporary folder, so no user setting or startup file
    changes the run, and the kernel writes nothing outside the temporary folder.

    Parameters
    ----------
    monkeypatch
        Sets the folders' environment variables for this test only.
    tmp_path
        The test's temporary folder.
    """

    folder = tmp_path / "jupyter"
    spec_dir = folder / "kernels" / _KERNEL_NAME
    spec_dir.mkdir(parents=True)
    spec = {
        "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "pydelity walkthrough test",
        "language": "python",
    }
    (spec_dir / "kernel.json").write_text(json.dumps(spec), encoding="utf-8")

    monkeypatch.setenv("IPYTHONDIR", str(folder / "ipython"))
    monkeypatch.setenv("JUPYTER_CONFIG_DIR", str(folder / "config"))
    monkeypatch.setenv("JUPYTER_DATA_DIR", str(folder / "data"))
    monkeypatch.setenv("JUPYTER_PATH", str(folder))
    monkeypatch.setenv("JUPYTER_RUNTIME_DIR", str(folder / "runtime"))


def _read_notebook() -> NotebookNode:
    """Read the committed notebook as it is, without converting its format.

    Returns
    -------
    NotebookNode
        The notebook.
    """

    return nbformat.read(_NOTEBOOK, as_version=nbformat.NO_CONVERT)


def _stdout(cell: NotebookNode) -> str:
    """Join what a code cell printed to standard output when it ran.

    Parameters
    ----------
    cell
        The code cell, after the run.

    Returns
    -------
    str
        The printed text, or an empty string when the cell printed nothing.
    """

    return "".join(
        output.text
        for output in cell.outputs
        if output.output_type == "stream" and output.name == "stdout"
    )


def test_committed_notebook_is_valid_and_holds_no_outputs() -> None:
    """The committed notebook is a valid nbformat 4 notebook that was never run.

    No code cell holds outputs or an execution count, so the file shows no results
    from a run on someone's machine.
    """

    notebook = _read_notebook()
    code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]

    nbformat.validate(notebook)
    assert notebook.nbformat == 4
    assert code_cells
    assert [cell.id for cell in code_cells if cell.outputs] == []
    assert [cell.id for cell in code_cells if cell.execution_count is not None] == []


def test_notebook_estimates_the_cost_then_calls_every_step_in_order() -> None:
    """The code cells call the estimate, then each step's async function in order.

    Projection comes last, before `pydelity.load` reads what the walkthrough cost. No
    cell calls a step's sync version, which raises `RuntimeError` in Jupyter.
    """

    notebook = _read_notebook()

    calls = [
        name
        for cell in notebook.cells
        if cell.cell_type == "code"
        for name in _PYDELITY_CALL.findall(cell.source)
    ]

    assert calls == _EXPECTED_CALLS


def test_notebook_runs_every_step_against_the_stand_in(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
    tmp_path: Path,
) -> None:
    """The committed notebook runs without an error and walks every step once.

    It runs unchanged in a Jupyter kernel, from an ``examples/`` folder next to a
    ``tests/fixtures/pdfs/`` folder that holds its PDF, as in the repository. The
    kernel gets the stand-in's base URLs and placeholder keys, so no request can
    reach a real provider. The stand-in receives one walk's requests, each cell that
    calls pydelity prints its results, and the step results land in the temporary
    folder's ``examples/pydelity-output/``.
    """

    mock = mock_providers(**canned_answers(_PDF_NAME))
    layout = tmp_path / "repository"
    examples = layout / "examples"
    examples.mkdir(parents=True)
    pdf_folder = layout / "tests" / "fixtures" / "pdfs"
    pdf_folder.mkdir(parents=True)
    shutil.copy(pdf_path(_PDF_NAME), pdf_folder / _PDF_NAME)
    _install_kernel(monkeypatch=monkeypatch, tmp_path=tmp_path)
    notebook = _read_notebook()
    client = NotebookClient(
        allow_errors=False,
        kernel_name=_KERNEL_NAME,
        nb=notebook,
        resources={"metadata": {"path": str(examples)}},
        startup_timeout=_KERNEL_STARTUP_SECONDS,
        timeout=_CELL_TIMEOUT_SECONDS,
    )

    client.execute()

    seen = [(request.route, request.status) for request in mock.requests]
    silent = [
        cell.id
        for cell in notebook.cells
        if cell.cell_type == "code"
        and _PYDELITY_CALL.search(cell.source)
        and not _stdout(cell).strip()
    ]
    output_dir = examples / "pydelity-output" / Path(_PDF_NAME).stem
    assert seen == _EXPECTED_REQUESTS
    assert silent == []
    assert (output_dir / "document.json").is_file()
    assert (output_dir / "domain.json").is_file()
