<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# Technical Design: notebook walkthrough and PyPI organization publishing

## Context

Scope:
`.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`.
Project context: `.standards/CONTEXT.md`. Design mode: feature.

- The public API in `src/pydelity/api.py` already has an async function for
  every step (`asurvey`, `aextract`, `averify_breaks`, `aassemble`,
  `atranslate`, `apropose_schema`, `aproject`) plus `aestimate`, which calls no
  model and needs no key. Each step function runs any earlier step it needs and
  reuses saved results whose inputs are unchanged. None of them pauses, and each
  writes ledger lines to `cost.jsonl`. Every step's default model is
  `anthropic:claude-opus-5-5` (`src/pydelity/providers/profiles.py`), so a run
  with default settings needs only `ANTHROPIC_API_KEY`.
- pydelity reads no settings from environment variables apart from the two API
  keys, and the provider SDKs read `ANTHROPIC_BASE_URL` and `OPENAI_BASE_URL`.
  The output folder defaults to `pydelity-output/<PDF stem>/` under the current
  folder.
- `tests/fixtures/mock_providers.py` is the stand-in server. The
  `mock_providers` fixture in `tests/conftest.py` starts it and sets both base
  URLs and a placeholder for both keys with `monkeypatch`. The `canned_answers`
  fixture gives a consistent set of answers for every step (survey, pages,
  breaks, assembly, schema proposal, projection) for
  `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`, the only PDF that has
  them. The stand-in writes translations itself.
- `scripts/smoke_installed_wheel.py` is the nearest analogue: one walk through
  every step against the stand-in, checked by its request log
  (`EXPECTED_REQUESTS`: one upload and 10 model requests with `translate_to`
  set).
- `just test` runs `pytest` over `tests/` in parallel. CI runs `just test` on
  Python 3.13 and 3.14, on Linux only. Nothing executes a notebook today and
  `uv.lock` has no Jupyter package.
- `release.yml` publishes with `pypa/gh-action-pypi-publish` in the `pypi`
  environment and names no PyPI account. PyPI identifies a GitHub trusted
  publisher by repository owner, repository name, workflow file name and
  environment. PyPI's docs do not say what happens to a project's publishers or
  collaborators when it moves into an organization (project context, **Known
  Unknowns**).
- No project reference exists under `.standards/project-references/`.

## Decision

1. **One notebook, `examples/walkthrough.ipynb`**, in nbformat 4. It calls the
   async step functions in pipeline order with top-level `await`, one section
   per step, and displays a short, readable summary of each result. All calls
   use pydelity's default models and one shared settings mapping that sets
   `translate_to` and nothing that would stop a step from producing output. It
   reads its PDF from one path variable that is relative to `examples/` and
   points at `../tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`. Before the
   first model call it shows `aestimate` for the whole walkthrough.
2. **A pytest test runs the notebook in a real Jupyter kernel** with `nbclient`.
   It lives in `tests/examples/test_walkthrough.py`, so `just test`, and so CI's
   "Lint and test", runs it with no change to the `justfile` or the workflows.
   The test starts the stand-in through the existing fixtures. The kernel
   inherits the test's environment, so its requests go to the stand-in. The test
   runs the kernel in a temporary copy of the repository layout, so the
   notebook's relative PDF path resolves and its output folder lands in a
   temporary folder, not in the working tree.
3. **The same test module checks the committed file**: no outputs, no execution
   counts, and a valid nbformat 4 notebook. This keeps AC-004 true after someone
   runs the notebook and commits it by mistake, with no new git hook.
4. **Dev dependencies**: `ipykernel`, `nbclient` and `nbformat`, as exact pins
   in the `dev` group, in alphabetical order. `jupyter-client` and the rest come
   in through `uv.lock`. Runtime dependencies do not change.
5. **The PyPI move needs no change to `release.yml`, `pyproject.toml` or the
   README.** Moving the project changes none of the four values that identify
   the trusted publisher, the upload goes to the project by name, and the
   environment URL `https://pypi.org/project/pydelity/` stays valid. Package
   metadata cannot name a PyPI organization. All the organization work is in
   `releases.md`, which Documenter owns.
6. **Ownership**: Developer builds the notebook, the test and the dependencies
   (AC-001 to AC-007, AC-013). Documenter changes `releases.md`, the README and
   the docs site (AC-008 to AC-012, AC-014). The user's live run (AC-015) takes
   place during Documenting, and the documentation record holds its record.

## Acceptance Coverage

- `AC-001`: `examples/walkthrough.ipynb` with one section per step, in pipeline
  order. Each section calls that step's async function and displays what it
  returned (see **Interfaces and Contracts**).
- `AC-002`: The notebook's opening Markdown and cells, before the survey
  section: what to install, `ANTHROPIC_API_KEY` set as `[API_KEY]`, the
  committed PDF and how to change the path variable, and `aestimate` covering
  every step the notebook runs.
- `AC-003`: The kernel-based test in `tests/examples/test_walkthrough.py`. It
  runs the committed notebook unchanged in a temporary layout, with only the
  stand-in's environment variables.
- `AC-004`: The committed-file check in the same test module.
- `AC-005`: The notebook's content rules (**Interfaces and Contracts**), plus
  the existing `detect-secrets` and `detect-private-key` hooks, which scan
  `.ipynb` files.
- `AC-006`: The same test, collected by `just test` from `tests/`. The stand-in
  environment and the request-log check keep requests off real providers.
- `AC-007`: The `dev` group pins and the lock file. `[project] dependencies` is
  unchanged.
- `AC-008`, `AC-009`: No architectural impact. Documenter writes them in
  `docs/src/content/docs/contributing/releases.md` from the publisher values
  under **Interfaces and Contracts**.
- `AC-010`: No architectural impact. Documenter backs each claim with a
  `docs.pypi.org` page or the user's confirmation, recorded in the documentation
  record, and states nothing that neither settles. The unsettled facts are the
  ones listed under **Known Unknowns** in the project context.
- `AC-011`: Decision 5: `release.yml`, `pyproject.toml` and the README already
  agree with organization ownership and name no individual account, so they stay
  as they are. Documenter makes `releases.md` agree and keeps its publisher
  table equal to the values under **Interfaces and Contracts**.
- `AC-012`: No architectural impact. Documenter updates the README ("Settings"
  and "From Python") and the docs site (`guides/configuration.md`,
  `guides/python.md`) to name and link `examples/walkthrough.ipynb`.
- `AC-013`: Developer's changes keep every hook, `just lint`, `just test`,
  `just build` and the wheel smoke test passing. The notebook is outside `src/`,
  so the wheel and the smoke test do not change.
- `AC-014`: No architectural impact. Documenter's changes keep the hooks,
  `just lint` and `just docs-build` passing.
- `AC-015`: No architectural impact on the run itself, which the user performs
  during Documenting after the implementation review passes. The notebook's
  closing section shows what the walkthrough cost, to support the record.
  Documenter keeps the record (the PDFs, provider and model, each run's outcome
  and cost) in `.standards/docs/documentation/<Active Work.Id>.md`, where the
  final-deliverable review reads it. A failed cell routes to its owner as the
  scope describes.

## Components

- `examples/walkthrough.ipynb` (new): the user-facing walkthrough. It sits
  outside `src/`, so the wheel does not include it.
- `tests/examples/test_walkthrough.py` and `tests/examples/__init__.py` (new):
  the notebook's execution test and committed-file check. The folder mirrors
  `examples/`, as `tests/pydelity/` mirrors `src/pydelity/`.
- `tests/conftest.py` (existing): `mock_providers`, `canned_answers` and
  `pdf_path` fixtures, used as they are.
- `pyproject.toml` `[dependency-groups] dev` and `uv.lock`: the three new pins.
- `coverage_badge.svg`: rewritten by `just test` if coverage moves, and
  committed with the change, as CI requires.

## Interfaces and Contracts

**Notebook content.**

- Order: an introduction; setup (install, API key, PDF, settings); the cost
  estimate; the survey; page extraction; page-break verification; assembly;
  translation; the domain schema; projection; what the walkthrough cost.
  Headings name each step and do not number it.
- Installation and the key are described in Markdown only. No code cell installs
  packages, prompts for input, or reads, prints or stores a key. Markdown shows
  a key only as `[API_KEY]`.
- The PDF path is one variable in one cell. Changing that cell is the only edit
  needed to run another PDF (AC-015).
- One settings mapping is passed unchanged to `aestimate` and to every step
  call. It sets `translate_to` (a BCP-47 tag) and `pause=False`, so the estimate
  covers every step. It sets nothing that keeps a step from producing output: no
  `pages`, `document_only` or `schema_only`, and no `model`, so the defaults
  apply and only `ANTHROPIC_API_KEY` is needed. Markdown may say how to pass
  `model=` for OpenAI, without a code cell that changes it.
- Each step section ends by displaying a short summary of that step's return
  value, not the full JSON. Calls use the async functions only, since the sync
  versions raise `RuntimeError` in Jupyter.
- The closing section shows the walkthrough's total cost from the output
  folder's ledger, through `pydelity.load(...).ledger` or a second `aestimate`
  (`spent_usd`).
- Metadata: `kernelspec` name `python3` and `language_info` name `python`, with
  no machine-specific values. No cell outputs and every `execution_count`
  `null`.
- Plain American English, with no development-process references (scope
  constraints).

**Test harness.**

- Stand-in: `mock_providers(**canned_answers("irs_form_1040a_1965_scan.pdf"))`.
  The test process's environment then holds only the stand-in's base URLs and
  the placeholder keys, which overwrite any real ones.
- Layout: a temporary folder holding `examples/` (the kernel's working folder)
  and `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` copied from the
  repository. The notebook is read from `examples/walkthrough.ipynb` and run as
  read, with no edits, parameters or injected cells.
- Kernel: an ipykernel kernel on the test session's own interpreter
  (`sys.executable`, the locked `.venv`), so a `python3` kernelspec elsewhere on
  the machine cannot replace it. Its environment is the test process's
  environment.
- Execution: `nbclient` with errors not allowed, and bounded per-cell and
  kernel-startup timeouts. The run's outputs stay in memory and are never
  written back to the committed file.
- Pass condition: every cell runs without an error, and the stand-in's request
  log shows one walk through every step: one upload and each step's model
  requests once, as in `scripts/smoke_installed_wheel.py`.

**Release values** (for Documenter, from `release.yml` and `git remote -v`):
owner `IDinsight`, repository `pydelity`, workflow `release.yml`, environment
`pypi`. The project URL is `https://pypi.org/project/pydelity/` and the
organization URL is `https://pypi.org/org/IDinsight/`.

## Data and Control Flow

Test run: the fixtures start the stand-in and set the environment, then the test
builds the temporary layout and starts the kernel. The kernel runs the cells top
to bottom. `aestimate` reads the PDF and calls no model. `asurvey` uploads the
PDF and asks the stand-in. Each later step call finds the earlier results in
`examples/pydelity-output/irs_form_1040a_1965_scan/` under the temporary folder,
reuses them, and sends only its own step's requests. The closing cell reads the
ledger. The test then checks the request log, shuts the kernel down, and the
fixtures stop the stand-in.

User run: the same cells, with the user's environment (a real
`ANTHROPIC_API_KEY`, no base URLs) and the user's PDF path. Outputs go to
`examples/pydelity-output/<stem>/`, which git ignores. Cell outputs stay in the
user's working copy and are not committed.

## Technical Acceptance Criteria

- `AC-001`: The notebook's code calls `asurvey`, `aextract`, `averify_breaks`,
  `aassemble`, `atranslate`, `apropose_schema` and `aproject` in that order,
  each in its own section, and each section displays that call's result.
- `AC-002`: `aestimate` runs before the first cell that calls a model, with the
  same settings as the step calls, and its displayed figure covers every step
  the notebook runs.
- `AC-003`, `AC-006`: Running the committed notebook in an ipykernel kernel on
  the test interpreter, in the temporary layout and with the stand-in's
  environment, finishes every cell without an error. The stand-in receives one
  walk's requests: each step's requests once, none repeated by a later step's
  call.
- `AC-003`, `AC-006`: The test fails when any cell raises, when a cell runs past
  its timeout, or when the request log differs from one walk.
- `AC-004`: A test reads the committed file and fails when any code cell has
  outputs or a non-null `execution_count`, or when nbformat 4 validation fails.
- `AC-005`: No code cell installs, prompts for or prints anything secret.
  `detect-secrets` passes with the notebook added and without a new baseline
  entry for it.
- `AC-006`: The kernel's environment holds the stand-in's base URLs and the
  placeholder keys only, and no real key.
- `AC-007`: `ipykernel`, `nbclient` and `nbformat` appear as `==` pins in the
  `dev` group only. `[project] dependencies` is byte-for-byte unchanged.
- `AC-013`: The notebook test adds no just recipe, workflow step, pytest marker
  or setting. It passes under `pytest-xdist` and `pytest-randomly`, and leaves
  nothing behind in the working tree.

## Build Plan

1. `MODIFY` `pyproject.toml` and `uv.lock`: add the three `dev` pins in
   alphabetical order and lock them.
2. `CREATE` `examples/walkthrough.ipynb`: write and run it against the stand-in
   until every cell passes, then strip its outputs and execution counts.
3. `CREATE` `tests/examples/__init__.py` and
   `tests/examples/test_walkthrough.py`: the execution test and the
   committed-file check, built on the existing fixtures.
4. Run every hook, `just lint`, `just test`, `just build` and the smoke test.
   `MODIFY` `coverage_badge.svg` if `just test` rewrites it.
5. Documenting (Documenter, not Developer): `releases.md`, the README and the
   docs site. The user's live run takes place in this phase.

Steps 1 to 3 form one change, since the test needs both the notebook and the
dependencies.

## Risks and Follow-up

- Nothing stops working. No setting, function, output or file format changes.
- The kernel adds a few seconds to `just test`. If CI time becomes a problem,
  the test can move to a recipe of its own later. That needs no change now.
- Coverage's `patch = ["subprocess"]` setting may measure the kernel process,
  which can move the coverage figure and so `coverage_badge.svg`. Developer
  commits whatever badge `just test` writes.
- Links to the notebook on `main` can point at code newer than the latest PyPI
  release. Documenter decides how the README and docs link to it, as they do for
  `examples/config.*` today.
- The stand-in has answers for one PDF only, so `just test` proves the notebook
  runs on that PDF and its canned answers. The user's live run (AC-015) covers
  real PDFs and real models.
- Whether the trusted publisher survives the move is unknown. AC-009 covers it
  with a check-and-re-add instruction instead of a claim.

## Alternatives

- **Execute the code cells in-process with `exec`** and top-level await compiled
  in: lighter, but not a real Jupyter kernel, so IPython's `await`, display and
  running event loop would not be exercised. Rejected.
- **`nbmake` or `papermill`**: `nbmake` makes notebooks pytest items but gives
  no clean way to start the stand-in with its answers and set the working
  folder. `papermill` adds parameter injection, which AC-003 forbids. Rejected
  for `nbclient` in a plain test.
- **Strip outputs with an `nbstripout` git hook**: it adds a hook dependency and
  rewrites files on commit. A read-only test of the committed file is enough.
- **Lint the notebook with Ruff**: Ruff can check `.ipynb` files, but the lint
  recipe, the hooks and the test paths cover only `scripts`, `src` and `tests`.
  The scope does not ask for it. It can be added later.
- **Read the PDF path from an environment variable**: it would let the test
  avoid the temporary layout, but it adds code users must read past. Copying the
  PDF into a temporary layout keeps the notebook plain.
