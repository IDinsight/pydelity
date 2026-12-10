<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# Development Plan

`Cycle`: `add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb`
`Mode`: `STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`IN_PROGRESS` `Verification Cadence`: `AFTER_IMPLEMENTATION`
`Current Increment`: `NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
- `Architecture`:
  `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
- `Request`: a runnable Jupyter notebook in `examples/` that walks through every
  pydelity step from Python, kept runnable by `just test` against the stand-in
  provider; release docs for the PyPI project moving into the IDinsight
  organization (Documenter's part); a live run by the user after the
  implementation review.

## Build Steps

### DEV-001 — Jupyter packages in the dev group

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-006, AC-007, AC-013`

**Goal**

Make a Jupyter kernel and notebook runner available in the locked development
environment, so the notebook can be run against the stand-in and Tester's
notebook test can start a kernel.

**Affected Area**

`pyproject.toml` `[dependency-groups] dev`, `uv.lock`, `.venv` (via
`uv sync --locked`).

**Expected Outcome**

- `ipykernel`, `nbclient` and `nbformat` are `==` pins at their latest stable
  releases that support Python 3.13 and 3.14, inserted in alphabetical order in
  the `dev` list. `jupyter-client`, `pyzmq`, IPython and the rest come in only
  through `uv.lock`.
- `[project] dependencies` and every other table are unchanged.
- `uv lock --check` passes, and
  `uv run python -c "import ipykernel, nbclient, nbformat"` works in the synced
  `.venv`.
- The lock resolves wheels for Linux, macOS and Windows on Python 3.13 and 3.14,
  since CI's wheel-install job runs `uv run --locked just build` on all three
  and so installs the `dev` group there.

**Self-Check**

From the repository root: `uv lock`, `uv sync --locked`, `uv lock --check`, the
import line above, `uv run jupyter kernelspec list` (the kernel `ipykernel`
installs into `.venv`), `git diff pyproject.toml` (only three added lines), the
hooks on the changed files (`uv run prek run --files pyproject.toml uv.lock`),
and `just test` (existing tests still pass with the new packages installed).
Downloads from PyPI need the user's go-ahead, which approving this plan gives.

Evidence, 2026-12-10, from the repository root on `tz6/examples` at `aaaf779`
plus the uncommitted DEV-001 changes (`pyproject.toml` SHA-256
`3c9ec936fe717f2fa2337b019d2ca0a4ddab45e34808643cbd25402b62d28a7f`, `uv.lock`
SHA-256 `500bf4bf159d436a0d500d86c2c0a3f21e408754676a1fa831c819f7341623bd`):

- PyPI JSON API on 2026-12-10: latest stable `ipykernel` 7.4.0
  (`requires_python >=3.11`), `nbclient` 0.11.0 (`>=3.10.0`), `nbformat` 5.11.1
  (`>=3.10`, classifiers through 3.14). Pinned as `==` in that order, between
  `interrogate` and `prek`.
- `git diff pyproject.toml`: three added lines in the `dev` list only.
- `uv lock`: added 30 packages (ipykernel, nbclient, nbformat and their
  dependencies, among them `jupyter-client` 8.10.0, `pyzmq` 27.3.0, `ipython`
  9.19.1, `tornado` 6.6.2, `debugpy` 1.8.22). `uv sync --locked` installed them.
  `uv lock --check`: "Resolved 124 packages", passed.
- Wheel coverage read from `uv.lock`: `psutil`, `pyzmq`, `rpds-py` and `tornado`
  have wheels for Linux x86_64, macOS arm64 and x86_64 and Windows amd64 on both
  cp313 and cp314; `debugpy` and `wcwidth` have pure wheels.
- `.venv/bin/python -c "import ipykernel, nbclient, nbformat, jupyter_client"`:
  versions 7.4.0, 0.11.0, 5.11.1, 8.10.0.
- `jupyter kernelspec list` (with `JUPYTER_DATA_DIR` in `$TMPDIR`): `python3` at
  `.venv/share/jupyter/kernels/python3`, `argv[0]` `python`.
- `uv run --locked prek run --files pyproject.toml uv.lock`: every applicable
  hook passed (check toml, detect private key, detect-secrets and the file
  fixers among them).
- `uv run --locked just test`: 550 passed, then 84 doctests passed (1 skipped),
  total coverage 95%; `coverage_badge.svg` unchanged; `git status` shows only
  `.standards/STATE.md`, `pyproject.toml`, `uv.lock` and this plan.

**Implementation Notes**

- The agent sandbox on the authoring machine blocks writes to `~/.cache/uv`,
  `~/Library/Jupyter` and the IPython folder under the home folder. `uv`, `prek`
  and `just test` ran outside the sandbox, and Jupyter commands inside it need
  `JUPYTER_DATA_DIR` (and for a kernel, `JUPYTER_RUNTIME_DIR`) pointed at a
  temporary folder. CI has no such restriction.
- The `python3` kernelspec that ipykernel installs runs `python` from `PATH`,
  not `.venv`'s interpreter by path. The design's test harness starts the kernel
  on `sys.executable`, which avoids depending on `PATH`.

---

### DEV-002 — The walkthrough notebook

`Status`: `PENDING` `Depends On`: `DEV-001` `Acceptance`:
`AC-001, AC-002, AC-003, AC-004, AC-005, AC-013`

**Goal**

Write `examples/walkthrough.ipynb`, which runs every pydelity step through the
async Python API in pipeline order with top-level `await` and shows a short
summary of each step's result.

**Affected Area**

`examples/walkthrough.ipynb` (new). `.gitignore` gains one line,
`.ipynb_checkpoints/`, so opening the notebook in Jupyter leaves no untracked
checkpoint folder in `examples/` (supports AC-004 and AC-015's "outputs are not
committed").

**Expected Outcome**

- nbformat 4, `kernelspec` name `python3`, `language_info` name `python`, no
  machine-specific metadata, no outputs, every `execution_count` `null`.
- Sections in this order, headings naming each step without numbers: an
  introduction; setup (Markdown on installing `pydelity` and Jupyter on Python
  3.13 or later, setting `ANTHROPIC_API_KEY` shown as `[API_KEY]`, the committed
  public-domain PDF and how to use another, how to pass `model=` for OpenAI);
  one cell with the PDF path variable
  (`../tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`); one cell with the
  shared settings mapping (`translate_to` and `pause=False`, nothing else); the
  cost estimate (`aestimate`, its total and each step's line); the survey
  (`asurvey`); page extraction (`aextract`); page-break verification
  (`averify_breaks`); assembly (`aassemble`); translation (`atranslate`); the
  domain schema (`apropose_schema`); projection (`aproject`); what the
  walkthrough cost (from `pydelity.load(...).ledger`, by step and in total).
- Every step call passes the same PDF and settings mapping, and each section
  ends by printing a few readable lines about its result, not the full JSON.
- No code cell installs packages, prompts, or reads, prints or stores a key. The
  text is plain American English with no development-process references.
- Run unchanged against the stand-in, every cell finishes without an error and
  the stand-in receives one walk's requests: one upload and 10 model requests,
  as `EXPECTED_REQUESTS` in `scripts/smoke_installed_wheel.py` lists.

**Self-Check**

- A scratch runner outside the repository (in the session scratchpad, never
  committed) starts `MockProviders` with the IRS PDF's canned answers, copies
  `examples/walkthrough.ipynb` and the PDF into a temporary layout that mirrors
  the repository, runs the notebook with `nbclient` on an ipykernel kernel using
  `.venv`'s interpreter and the stand-in's environment, and fails on any cell
  error or a request log other than one upload and 10 model requests. It sends
  no request to a real provider and costs nothing.
- A read of the committed file: `nbformat.validate` passes, no code cell has
  outputs, every `execution_count` is `null`.
- `rg` over the notebook for `step [0-9]`, `AC-`, `DEV-`, `sk-` and key-like
  strings finds nothing.
- Repository checks for this work's changes: `uv run prek run --all-files`,
  `just lint`, `just test`, `just build`, then
  `python scripts/smoke_installed_wheel.py`. `git status` shows no new files
  outside the planned ones.

**Implementation Notes**

Write the notebook through `nbformat.v4` from a scratch script, so its JSON
layout is what nbformat writes, then strip outputs. Look up the survey, page,
break, document, notes and domain fields to print from the result models in
`src/pydelity/*/schemas.py` and `docs/src/content/docs/guides/python.md`.

---

## Plan Notes

- `tests/examples/__init__.py` and `tests/examples/test_walkthrough.py` are
  Tester-owned. The design's Decision 6 lists them under Developer, but the
  protocol gives tests, fixtures and test-only helpers to Tester, and Developer
  does not create formal tests. Tester builds them from the design's **Test
  harness** contract (AC-003, AC-004, AC-006). DEV-001 supplies the packages
  that test needs. Developer runs the notebook against the stand-in only as an
  uncommitted self-check. Any `coverage_badge.svg` change from that test is
  Tester's to commit with it.
- `releases.md`, the README and the docs site (AC-008 to AC-012, AC-014) are
  Documenter's, and the live run (AC-015) is the user's during Documenting.
- Project references loaded: `NONE` (no `.standards/project-references/`).
