"""Tests for the walkthrough notebook and script in ``examples/``.

One test runs the committed notebook from top to bottom in a Jupyter kernel against
the stand-in provider server, as a user would run it, and another runs the committed
script in a process of its own against the same server. The others read the
committed files without running them.
"""

# Standard Library
import ast
import inspect
import json
import re
import shutil
import subprocess
import sys

from collections.abc import Callable
from pathlib import Path

# Third Party Library
import nbformat
import pytest

from nbclient import NotebookClient
from nbformat import NotebookNode

# Package Library
import pydelity

from pydelity import ConfigError
from pydelity.config.loading import resolve_config
from tests.fixtures.mock_providers import MockProviders

# The most seconds one cell may run before the test fails.
_CELL_TIMEOUT_SECONDS = 120

# The pydelity functions the notebook and the script call, in order: the cost
# estimate, every step in pipeline order, `arun` for the survey through assembly and
# then for every step, then `load` for what the walkthrough cost.
_EXPECTED_CALLS = [
    "aestimate",
    "asurvey",
    "aextract",
    "averify_breaks",
    "aassemble",
    "atranslate",
    "apropose_schema",
    "aproject",
    "arun",
    "arun",
    "load",
]

# The requests one walk through every step sends the stand-in, as (route, status): the
# survey's upload and its model request, an extractor request for each of the PDF's 2
# pages, a judge request for its 1 page break, assembly's outline request and 1 batch
# of plain versions, translation's 1 batch and 1 batch of the translations' plain
# versions, the domain schema's proposal, then projection's request for its 1 window.
# A step that reuses what an earlier call saved sends nothing, so the two `arun` calls
# send nothing.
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

# A fenced Python example in a Markdown cell, without its fences.
_PYTHON_EXAMPLE = re.compile(r"^```python\n(.*?)^```", re.DOTALL | re.MULTILINE)

# The script as committed, beside the notebook.
_SCRIPT = _NOTEBOOK.with_suffix(".py")

# The heading line the script prints before each call's output, such as
# `== Assembly ==`.
_SCRIPT_HEADING = re.compile(r"^== .+ ==$", re.MULTILINE)

# The most seconds the script may run before the test fails.
_SCRIPT_TIMEOUT_SECONDS = 300

# The step functions in pipeline order, the calls between the estimate and `arun`.
# Each has a section in the notebook, which ends with a Markdown part that shows the
# step's other options.
_STEP_FUNCTIONS = _EXPECTED_CALLS[1:8]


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


def _keywords(call: ast.Call) -> dict[str, str]:
    """Show a call's keyword arguments by name, each value as `ast.dump` shows it.

    Parameters
    ----------
    call
        The call.

    Returns
    -------
    dict[str, str]
        Each keyword's value, with ``**`` for an unpacked mapping.
    """

    return {keyword.arg or "**": ast.dump(keyword.value) for keyword in call.keywords}


def _literal_keywords(call: ast.Call) -> dict[str, object]:
    """Read an example call's keyword arguments as the Python literals it shows.

    Parameters
    ----------
    call
        The example call.

    Returns
    -------
    dict[str, object]
        Each keyword's value.

    Raises
    ------
    ValueError
        If the call passes anything but ``PDF`` as its only positional argument,
        unpacks a mapping, or passes a value that is not a Python literal.
    """

    if [ast.unparse(argument) for argument in call.args] != ["PDF"]:
        raise ValueError("passes something other than PDF as its only positional")
    if any(keyword.arg is None for keyword in call.keywords):
        raise ValueError("unpacks a mapping, so its values are not shown")
    return {
        str(keyword.arg): ast.literal_eval(keyword.value) for keyword in call.keywords
    }


def _option_problems(
    *, call: ast.Call, name: str, pdf: Path, section: str, tmp_path: Path
) -> list[str]:
    """Check one example call from an options part as pydelity checks a call.

    The call must name its section's step function, pass ``PDF`` as its only
    positional argument and a Python literal for each keyword, and bind to the
    function's signature. Its settings, the keywords that are not named parameters,
    must then pass `resolve_config` with the walkthrough's PDF. A ``schema`` it names
    gets a placeholder file in the current folder first, since the check needs the
    file to exist.

    Parameters
    ----------
    call
        The example call.
    name
        The pydelity function it calls.
    pdf
        The walkthrough's PDF, passed in place of ``PDF``.
    section
        The step function of the section the options part belongs to.
    tmp_path
        The test's temporary folder, which is the current folder.

    Returns
    -------
    list[str]
        What pydelity would reject in the call, or nothing when it accepts it.
    """

    shown = ast.unparse(call)
    if name != section:
        return [f"{shown}: calls {name} in the options for {section}"]
    try:
        keywords = _literal_keywords(call)
    except ValueError as error:
        return [f"{shown}: {error}"]

    function = getattr(pydelity, name)
    parameters = inspect.signature(function).parameters
    try:
        inspect.signature(function).bind(pdf, **keywords)
    except TypeError as error:
        return [f"{shown}: {error}"]
    settings = {key: value for key, value in keywords.items() if key not in parameters}
    schema = settings.get("schema")
    if isinstance(schema, str):
        (tmp_path / schema).write_text("{}", encoding="utf-8")
    try:
        resolve_config(pdf=pdf, settings=settings)
    except ConfigError as error:
        return [f"{shown}: {error}"]
    return []


def _pydelity_calls(tree: ast.AST) -> list[tuple[str, ast.Call]]:
    """List the code's calls to pydelity functions in the order they appear.

    Parameters
    ----------
    tree
        The parsed code.

    Returns
    -------
    list[tuple[str, ast.Call]]
        Each call's function name and the call.
    """

    found: list[tuple[int, int, str, ast.Call]] = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "pydelity"
        ):
            found.append((node.lineno, node.col_offset, node.func.attr, node))
    found.sort(key=lambda entry: entry[:2])
    return [(name, call) for _, _, name, call in found]


def _read_notebook() -> NotebookNode:
    """Read the committed notebook as it is, without converting its format.

    Returns
    -------
    NotebookNode
        The notebook.
    """

    return nbformat.read(_NOTEBOOK, as_version=nbformat.NO_CONVERT)


def _settings_values(tree: ast.AST) -> list[object]:
    """List the values the code assigns to ``SETTINGS``, with or without a type hint.

    Parameters
    ----------
    tree
        The parsed code.

    Returns
    -------
    list[object]
        Each assigned value, read as a Python literal.
    """

    values: list[object] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        else:
            continue
        if any(
            isinstance(target, ast.Name) and target.id == "SETTINGS"
            for target in targets
        ):
            values.append(ast.literal_eval(value))
    return values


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

    After projection, `pydelity.arun` runs the survey through assembly and then every
    step, before `pydelity.load` reads what the walkthrough cost. No cell calls a
    step's sync version, which raises `RuntimeError` in Jupyter.
    """

    notebook = _read_notebook()

    calls = [
        name
        for cell in notebook.cells
        if cell.cell_type == "code"
        for name in _PYDELITY_CALL.findall(cell.source)
    ]

    assert calls == _EXPECTED_CALLS


def test_notebook_options_are_accepted_by_pydelity(
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
    tmp_path: Path,
) -> None:
    """Pydelity accepts every example call in the notebook's options parts.

    Each step's section ends with a Markdown part that shows the step's other options
    as example calls of the step's function, which the notebook shows and does not
    run. There is one part for each step, in pipeline order, and each shows at least
    one call. pydelity accepts each call's function, arguments, settings and values,
    as its own settings check reads them before any work. No step runs, so no request
    is sent.
    """

    monkeypatch.chdir(tmp_path)
    pdf = pdf_path(_PDF_NAME)
    parts: list[str] = []
    problems: list[str] = []
    section = ""
    for cell in _read_notebook().cells:
        if cell.cell_type == "code":
            section = next(iter(_PYDELITY_CALL.findall(cell.source)), section)
        elif "<details>" in cell.source:
            parts.append(section)
            calls = [
                call
                for example in _PYTHON_EXAMPLE.findall(cell.source)
                for call in _pydelity_calls(ast.parse(example))
            ]
            if not calls:
                problems.append(f"the options for {section} show no call")
            for name, call in calls:
                problems += _option_problems(
                    call=call, name=name, pdf=pdf, section=section, tmp_path=tmp_path
                )

    assert parts == _STEP_FUNCTIONS
    assert problems == []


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


def test_script_makes_the_notebook_calls_with_the_same_settings() -> None:
    """The script makes the notebook's pydelity calls, with the same settings.

    Read without running either file, the script calls the same pydelity functions as
    the notebook's code cells, in the same order and with the same keyword arguments,
    and both assign the same ``SETTINGS`` mapping. Positional arguments are left out,
    since the notebook names its PDF ``PDF`` and the script takes it from the command
    line.
    """

    code_cells = [
        cell.source for cell in _read_notebook().cells if cell.cell_type == "code"
    ]
    notebook = ast.parse("\n".join(code_cells))
    script = ast.parse(_SCRIPT.read_text(encoding="utf-8"))

    notebook_calls = [
        (name, _keywords(call)) for name, call in _pydelity_calls(notebook)
    ]
    script_calls = [(name, _keywords(call)) for name, call in _pydelity_calls(script)]
    assert [name for name, _ in notebook_calls] == _EXPECTED_CALLS
    assert script_calls == notebook_calls
    assert _settings_values(script) == _settings_values(notebook) != []


@pytest.mark.parametrize(
    "pdf_name",
    [None, "another.pdf"],
    ids=["the notebook's PDF by default", "a PDF given on the command line"],
)
def test_script_runs_every_step_against_the_stand_in(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_name: str | None,
    pdf_path: Callable[[str], Path],
    tmp_path: Path,
) -> None:
    """The committed script runs without an error and walks every step once.

    It runs from the repository on this test's Python, in a process of its own, from a
    temporary working folder. Its environment holds the stand-in's base URLs and
    placeholder keys, so no request can reach a real provider. With no argument it
    runs on the notebook's PDF, and given another PDF's path it runs on that PDF. It
    exits with status 0, prints output under a heading for each pydelity call, sends
    the stand-in one walk's requests, and saves the step results in the working
    folder's ``pydelity-output/``, named after the PDF.
    """

    mock = mock_providers(**canned_answers(_PDF_NAME))
    work = tmp_path / "work"
    work.mkdir()
    arguments: list[str] = []
    stem = Path(_PDF_NAME).stem
    if pdf_name is not None:
        shutil.copy(pdf_path(_PDF_NAME), work / pdf_name)
        arguments = [pdf_name]
        stem = Path(pdf_name).stem

    done = subprocess.run(  # noqa: S603 - runs this interpreter on the committed script
        [sys.executable, str(_SCRIPT), *arguments],
        capture_output=True,
        check=False,
        cwd=work,
        text=True,
        timeout=_SCRIPT_TIMEOUT_SECONDS,
    )

    seen = [(request.route, request.status) for request in mock.requests]
    outputs = _SCRIPT_HEADING.split(done.stdout)[1:]
    assert done.returncode == 0, done.stderr
    assert seen == _EXPECTED_REQUESTS
    assert len(outputs) == len(_EXPECTED_CALLS)
    assert [output for output in outputs if not output.strip()] == []
    assert (work / "pydelity-output" / stem / "domain.json").is_file()
