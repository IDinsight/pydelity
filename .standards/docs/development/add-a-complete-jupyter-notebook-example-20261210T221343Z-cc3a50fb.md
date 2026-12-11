<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# Development Plan

`Cycle`: `add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb`
`Mode`: `STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`COMPLETE` `Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`:
`NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
- `Architecture`:
  `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
- `Request`: a runnable Jupyter notebook in `examples/` that walks through every
  pydelity step from Python, with a collapsed options part for each step and two
  one-call runs (the survey through assembly, and every step); a command-line
  script in `examples/` that makes the same calls; `just lint` and the hooks
  covering `examples/`, with ty skipping the notebook; all kept runnable by
  `just test` against the stand-in provider; release docs for the PyPI project
  moving into the IDinsight organization (Documenter's part); live runs of the
  notebook and the script by the user after the implementation review.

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

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`:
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

Evidence, 2026-12-10, from the repository root on `tz6/examples` at `42ecb6f`
(DEV-001 committed) plus the uncommitted DEV-002 changes
(`examples/walkthrough.ipynb` SHA-256
`34b08e018fcb455c0d47696842e4b1328131120d99821246a66b779ec11d4836`, `.gitignore`
SHA-256 `e8843ab08ac748812383f73de899a0a8f163b5555bb9486e7512ec9a6563f801`):

- Stand-in run (scratch runner, not committed). It copied the notebook to
  `<tmp>/examples/` and the PDF to `<tmp>/tests/fixtures/pdfs/`, started
  `MockProviders` with the IRS PDF's survey, page, break, assembly, schema and
  projection answers (as the `canned_answers` fixture reads them), put the
  stand-in's `environment()` in the process environment, pointed `JUPYTER_PATH`,
  `JUPYTER_DATA_DIR`, `JUPYTER_RUNTIME_DIR` and `IPYTHONDIR` at the temporary
  folder, and ran the notebook with
  `nbclient.NotebookClient(allow_errors=False, kernel_name=<a kernelspec whose argv is .venv's python -m ipykernel_launcher>, resources={"metadata": {"path": "<tmp>/examples"}}, startup_timeout=60, timeout=120)`.
  Every cell ran without an error. The request log was one upload and 10 model
  requests, each with status 200, equal to `EXPECTED_REQUESTS`. The output
  folder was `<tmp>/examples/pydelity-output/irs_form_1040a_1965_scan/`, and the
  temporary folder was removed afterwards.
- What the cells showed on the stand-in: the estimate's seven steps on
  `anthropic:claude-opus-5-5` (likely total $1.4036, spent $0.0000); the
  survey's language `en`, five labels, "no printed numbers" for pages 1 to 2 and
  one continuation note; 20 items on page 1 and 11 on page 2 (fields with their
  prompts and `(blank)` values, the dependents table as "a table with 3 rows");
  the one break, "content continues: False", with its reason; 31 units from 2
  pages and a two-heading outline; five texts with their `[fr]` translations;
  `schema_source` `proposed`, the schema's first 30 lines and the two sections'
  schema paths; the domain's first 30 lines and the first five objects'
  citations; a cost table of 10 requests by step, total $0.2400 (the stand-in's
  token counts).
- Committed file, read with nbformat 5.11.1: `nbformat.validate` passed;
  nbformat 4.5; 25 cells, 12 of them code; every code cell's `outputs` empty and
  `execution_count` null; every cell's metadata empty; notebook metadata only
  `kernelspec` (`python3`, `Python 3`, `python`) and `language_info` (`python`).
- `rg -i` over the notebook for `step [0-9]`, `AC-[0-9]`, `DEV-[0-9]`, `sk-`,
  `cycle`, `standards` and `decided`: no matches. The key variables appear only
  in Markdown as `ANTHROPIC_API_KEY=[API_KEY]`, `"[API_KEY]"` and names.
- `.venv/bin/ruff check examples/walkthrough.ipynb`: only I001, which asks for
  the repository's `# Standard Library` and `# Package Library` import-section
  comments. The notebook leaves them out, as the docs' user-facing snippets do;
  Ruff is not configured for `examples/`. `ruff format --check`: already
  formatted. No code line is over 88 characters.
- `uv run --locked prek run --all-files` (with the notebook marked intent-to-add
  so the hooks saw it, then unmarked): every hook passed, `detect-secrets`,
  `detect-private-key`, `check-added-large-files` (16,461 bytes) and the file
  fixers included.
- `uv run --locked just lint`: passed (Ruff, ty, interrogate 100%, zizmor no
  findings; no file changed).
- `uv run --locked just test`: 550 passed, 84 doctests passed (1 skipped),
  coverage 95%; `coverage_badge.svg` unchanged.
- `uv run --locked just build`: wheel and sdist built, `twine check --strict`
  passed. Neither holds an `.ipynb` file.
- `.venv/bin/python scripts/smoke_installed_wheel.py`: 13 of 13 checks passed.
- `git status --short` afterwards: `.gitignore`, `.standards/STATE.md`, this
  plan and `examples/walkthrough.ipynb` (untracked); nothing else, and no
  `pydelity-output/` in `examples/`.

Evidence after the recovery frame 1 wording edits, 2026-12-10, from the
repository root on `tz6/examples` at `183aa49` (the first version of the
notebook committed) plus the uncommitted edits (`examples/walkthrough.ipynb`
SHA-256 `0fab2ea5da492d38ddf22feeac36a1d7819faa9b0dddb772b2744b7ae11aba38`,
21,292 bytes; `.gitignore` unchanged at SHA-256
`e8843ab08ac748812383f73de899a0a8f163b5555bb9486e7512ec9a6563f801`):

- What changed since `183aa49`: the Markdown throughout (an opening paragraph on
  what pydelity does; the steps as a numbered list whose names link to their
  sections; clearer text on why the notebook uses the async functions and why
  the sync ones raise `RuntimeError` in Jupyter; what `pause` does and how it
  changes the estimate; each step section rewritten to name its function, what
  it saves and returns, and what its cell prints), a new
  `### Imports and helpers` Markdown cell before the imports cell, and backticks
  around `pydelity` in one comment of the cost cell. No other code changed. 26
  cells, 12 of them code.
- Before the checks, the outputs, execution counts and metadata Jupyter wrote
  when the user ran cells were removed: notebook metadata is again only
  `kernelspec` (`python3`, `Python 3`, `python`) and `language_info` (`python`).
- Stand-in run, same scratch runner and settings as above: every cell ran
  without an error; one upload and 10 model requests, each with status 200,
  equal to `EXPECTED_REQUESTS`. The cells showed the same results as before (20
  and 11 items, one break with "content continues: False", 31 units and a
  two-heading outline, five `[fr]` translations, `schema_source` `proposed`, the
  domain's citations, 10 requests totaling $0.2400).
- Committed-file read with nbformat 5.11.1: `nbformat.validate` passed; every
  code cell's `outputs` empty and `execution_count` null; each of the seven
  intro links (`#The-survey` through `#Projection`) matches a heading in the
  notebook; the four docs-site links resolve to `guides/configuration.md`,
  `guides/costs.md`, `guides/python.md` and `reference/python-api.md` under
  `docs/src/content/docs/`.
- `rg -i` over the notebook for `AC-[0-9]`, `DEV-[0-9]`, `cycle`, `KGForEd`,
  `sk-ant`, `sk-` followed by eight key characters, `step [0-9]`, `standards`,
  `stand-in`, `mock` and British spellings (`behaviour`, `serialis`,
  `cancelled`, `colour`, `organis`): no matches.
- `uv run --locked prek run --files examples/walkthrough.ipynb .gitignore pyproject.toml uv.lock`:
  every applicable hook passed (`check-added-large-files`, `detect-private-key`,
  `detect-secrets`, the file fixers and `check toml` among them).
- `uv run --locked just lint`: passed (Ruff, ty, interrogate 100%, zizmor no
  findings; no file changed).
- `uv run --locked just test`: the test suite passed and 84 doctests passed (1
  skipped), coverage 95%; `coverage_badge.svg` unchanged.
- `uv run --locked just build`: wheel and sdist built, `twine check --strict`
  passed; neither holds an `.ipynb` file.
- `.venv/bin/python scripts/smoke_installed_wheel.py`: 13 of 13 checks passed.
- `git status --short` afterwards: `.standards/STATE.md`, this plan and
  `examples/walkthrough.ipynb`; nothing else, and no `pydelity-output/` in
  `examples/`. The prettier line-wrapping in `STATE.md` and this plan, made
  outside this session, changes no field values.

Evidence after the recovery frame 1 correction of
`.standards/docs/verification/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
finding V-1, 2026-12-10, from the repository root on `tz6/examples` at `a3e6b64`
(the edited notebook and Tester's notebook test committed) plus the uncommitted
correction (`examples/walkthrough.ipynb` SHA-256
`ba45158da32de36224799f70788f62966cfd40e8ccf2ff300ec8db507c1506c1`, 22,109
bytes; `.gitignore` unchanged at SHA-256
`e8843ab08ac748812383f73de899a0a8f163b5555bb9486e7512ec9a6563f801`):

- What changed since `a3e6b64`, in three cells and nothing else:
  - Assembly cell (`f31b582e`): the outline's unit lookup holds `document.units`
    and `document.furniture`; a node whose unit is in neither prints
    `<unit ID>: names no unit` at the top level and the loop goes on; a
    heading's line shows its text, or its label when the unit has no text or
    only blank text (`textwrap.shorten(title, 70) or heading.label`), the same
    fallback `assembling/chains.py` `_heading_text` uses for section paths. The
    indent is unchanged (`len(heading.section_path_text) + 1`; a heading's own
    `section_path_text` holds only the headings above it).
  - Domain schema cell (`184ac76a`): a section's shown heading is the last entry
    of `heading_path`, or the section's `unit` ID when the path is empty or its
    last entry is blank.
  - Estimate Markdown (`ca87908d`): "This step does not call a model, require an
    API key, or writes anything." became "It does not call a model, require an
    API key, or write anything.", with the user's approval in this session.
    Tester raised it as a non-blocking observation.
  - Edits made with `nbformat.read(..., as_version=NO_CONVERT)` and
    `nbformat.write`, which round-trips the committed file byte for byte.
- V-1 reproduction, a scratch script in the Developer session's scratchpad (not
  committed, no paid request): `MockProviders` with the IRS scan's canned
  answers, `aassemble` and `apropose_schema` with `pause=False` in a temporary
  folder, then each display cell's lines after its `await` line run on the
  result and on altered copies validated with `DocumentFile` or
  `SchemaNotesFile`. On the committed cells at `a3e6b64`: (a) first outline
  node's unit set to the field unit `u-p0000-003`
  `AttributeError: 'NoneType' object has no attribute 'text'`, (b) set to
  `u-p0009-999` `KeyError: 'u-p0009-999'`, (c) `sections[0].heading_path` set to
  `[]` `IndexError: list index out of range`, and also the first heading unit
  moved from `units` to `furniture` `KeyError: 'u-p0000-001'`. On the corrected
  cells all eight cases ran without an error: (a) prints `Form item`, (b)
  `u-p0009-999: names no unit`, (c) `u-p0000-001: /properties/lines/items`, the
  furniture heading prints its text, a blank heading text prints `Heading`, a
  heading path of `[""]` prints the unit ID, and the unchanged document and
  notes print the same lines as before.
- `.venv/bin/python -m pytest tests/examples -p no:randomly -p no:cacheprovider -q`
  (sandboxed): 3 passed. This runs Tester's committed S1 (valid file, no
  outputs), S2 (call order) and S3 (the notebook in a kernel against the
  stand-in, one upload and 10 model requests, every pydelity cell printing).
- Committed-file read with nbformat 5.11.1: `nbformat.validate` passed; nbformat
  4.5; 26 cells, 12 code; no code cell has outputs or an `execution_count`;
  every cell's metadata empty; notebook metadata only `kernelspec` (`python3`,
  `Python 3`, `python`) and `language_info` (`python`); longest code line 87
  characters.
- `rg -i` over the notebook for `AC-[0-9]`, `DEV-[0-9]`, `cycle`, `KGForEd`,
  `sk-ant`, `sk-` followed by eight key characters, `step [0-9]`, `standards`,
  `stand-in`, `mock`, `V-1` and British spellings (`behaviour`, `serialis`,
  `cancelled`, `colour`, `organis`): no matches.
- `uv run --locked prek run --files examples/walkthrough.ipynb`: every
  applicable hook passed (`check-added-large-files`, `detect-private-key`,
  `detect-secrets` and the file fixers among them).
- `uv run --locked just lint`: passed (Ruff, ty, interrogate 100%, zizmor no
  findings).
- `uv run --locked just test`: 553 passed (seed 148431744), 84 doctests passed
  (1 skipped), coverage 95%.
- `uv run --locked just build`: wheel and sdist built, `twine check --strict`
  passed; neither holds an `.ipynb` file.
- `.venv/bin/python scripts/smoke_installed_wheel.py`: 13 of 13 checks passed.
- `git status --short` afterwards: this plan and `examples/walkthrough.ipynb`;
  no badge change and no `pydelity-output/` in `examples/`.
- uv, prek and `just` ran outside the agent sandbox, which blocks `~/.cache/uv`.
  Python 3.14 and Linux were not run here (CI only).

**Implementation Notes**

- The notebook was written with `nbformat.v4.new_notebook` from a scratch
  script, so its JSON layout is nbformat's (one-space indent, cell IDs, a final
  newline). Edits to it should keep outputs and execution counts empty.
- Two small helpers in the imports cell, `show_json` (the first 30 lines of a
  value as JSON) and `usd` (a dollar amount to four places, or "no price"), keep
  the step cells short. The cost section sums `cost_usd` by step with a
  `defaultdict(Decimal)` and a `Counter`, counting a request with no price as 0.
- The closing section reads `Path("pydelity-output") / PDF.stem`, pydelity's
  default output folder under the working folder, which Jupyter sets to the
  notebook's folder.
- Each step cell prints a fixed number of lines (the first items, units, texts
  or objects, and 30 lines of JSON), so a long PDF's output stays short.
- The introduction's step list links to each section by its heading text
  (Jupyter's anchors are the heading with spaces turned into hyphens), so
  renaming a section heading means updating its link too.

---

### DEV-003 — The one-call runs in the notebook

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`:
`AC-001, AC-002, AC-005, AC-013, AC-017, AC-018`

**Goal**

Add two sections after projection that each run several steps with one `arun`
call in the walk's output folder, and bring the notebook's prose in line with a
notebook that now calls a function that can pause.

**Affected Area**

`examples/walkthrough.ipynb`: two new Markdown-and-code sections between
projection and "What the walkthrough cost", the settings Markdown (cell
`4f4a5e0c`, which says the notebook's functions never pause) and the
introduction's last paragraphs where they describe what the notebook runs.

**Expected Outcome**

- A "survey through assembly" section: Markdown saying what `arun` does, that
  `pause=False` and `document_only=True` without `translate_to` end the run
  after assembly, how to stop after another step (`document_only=True` with
  `translate_to` for translation, `schema_only=True` for the domain schema, and
  `asurvey`, `aextract` or `averify_breaks` for their own step), and that here
  the call reuses what the walk saved, sends no request and adds no cost, while
  on a new PDF or output folder it runs each step. Its code cell calls
  `await pydelity.arun(PDF, pause=False, document_only=True)` and prints the
  run's status, each step's name and status, and a short summary of the
  document.
- An "every step" section: Markdown saying the call runs every step from the
  survey through translation to projection, without pausing and with no
  `max_cost`, and reuses the walk's results here. Its code cell calls
  `await pydelity.arun(PDF, **SETTINGS)` and prints the run's status, each
  step's name and status, a short summary of the document and the domain, and
  where `run.json` and `report.html` are.
- The settings Markdown and the introduction no longer say the notebook never
  calls a function that pauses. `SETTINGS`, the estimate and the step sections
  stay as they are, so the estimate still covers what the notebook spends.
- Headings name each run without numbers. Outputs and execution counts stay
  empty, and the metadata stays `kernelspec` and `language_info` only.

**Self-Check**

- The scratch stand-in runner from DEV-002 (session scratchpad, not committed):
  every cell finishes without an error; the request log stays one upload and 10
  model requests (`EXPECTED_REQUESTS`); both `arun` records show `completed`,
  the first with steps from the survey through assembly and the second through
  projection, reused and not rerun.
- A read of the committed file with nbformat: `validate` passes, no outputs, no
  execution counts, intro links still match their headings.
- `rg -i` for development-process words, step numbers, key-like strings and
  British spellings, as in DEV-002: no matches.
- `uv run --locked prek run --files examples/walkthrough.ipynb`, `just lint` (on
  the folders it covers today) and `just test`. The existing notebook test's
  call-order check expects no `arun` call, so it fails until Tester updates it,
  as the design's Build Plan says. Record that failure and nothing else.

How the user sees it: open `examples/walkthrough.ipynb` in Jupyter and read the
two new sections. Running them after the walk on the IRS PDF sends no request
and costs nothing, and on the stand-in the whole notebook costs nothing.

Evidence, 2026-12-11, from the repository root on `tz6/examples` at `c64d765`
plus the uncommitted DEV-003 changes (`examples/walkthrough.ipynb` SHA-256
`29a97413c1d102f07422af9d0a8fd1ec59ebb05f26c2621c0e27c20e5101416f`, 26,323
bytes; `.gitignore` unchanged at SHA-256
`e8843ab08ac748812383f73de899a0a8f163b5555bb9486e7512ec9a6563f801`):

- What changed since `c64d765`, made with `nbformat.read(..., NO_CONVERT)` and
  `nbformat.write` from a scratch script (session scratchpad, not committed):
  - Introduction (`ff95852a`): a paragraph after the step list linking
    `#The-survey-through-assembly-with-one-call`, `#Every-step-with-one-call`
    and `#What-the-walkthrough-cost`.
  - Settings Markdown (`4f4a5e0c`): "The step functions this notebook calls
    never pause" became "The step functions never pause, because each one runs
    only up to its own step. The notebook's two `arun` calls near the end set
    `pause=False`, so the notebook never stops partway."
  - Four new cells between projection (`71ef61e5`) and "What the walkthrough
    cost" (`41dde60f`): Markdown `8ef4ecbd` and code `9deb4dca` ("The survey
    through assembly with one call",
    `await pydelity.arun(PDF, document_only=True, pause=False)`), Markdown
    `1f49d660` and code `09bcac36` ("Every step with one call",
    `await pydelity.arun(PDF, **SETTINGS)`, linking the costs guide). The first
    section's Markdown names how to stop after translation, the domain schema,
    or the survey, page extraction or page-break verification.
  - 30 cells, 14 code. `SETTINGS`, the estimate and every step cell unchanged.
- Stand-in run, a scratch pytest module (session scratchpad, not committed) run
  as `.venv/bin/python -m pytest -p tests.conftest <module> -s -p no:randomly`:
  `mock_providers(**canned_answers("irs_form_1040a_1965_scan.pdf"))`, the
  notebook copied into `<tmp>/repo/examples/` next to the PDF in
  `<tmp>/repo/tests/fixtures/pdfs/`, Jupyter and IPython folders in `<tmp>`, a
  kernelspec running `sys.executable -m ipykernel_launcher`, and
  `nbclient.NotebookClient(allow_errors=False, startup_timeout=60, timeout=120)`.
  Passed: every cell ran without an error; the request log was one upload and 10
  model requests, each 200 (`EXPECTED_REQUESTS`); the repository's own ignored
  `examples/pydelity-output/` (from the user's run on 2026-12-10) was left
  unchanged. What the new cells printed:
  - Survey through assembly: `Run status: completed`; `survey`, `extraction`,
    `page_breaks` and `assembly` each `reused` and no later step listed;
    `This run cost: $0.0000`; `Document: 31 units from 2 pages`.
  - Every step: `Run status: completed`; the seven steps from `survey` to
    `projection` each `reused`; `This run cost: $0.0000`;
    `Document: 31 units, translated into fr`;
    `Domain: 14 objects with citations`; the `run.json` and `report.html` paths
    under `<tmp>/repo/examples/pydelity-output/irs_form_1040a_1965_scan/`.
  - The other cells printed what they did before (the estimate's likely total
    $1.4036; 20 and 11 items; one break; 31 units; five `[fr]` texts; the schema
    and domain; 10 requests totaling $0.2400).
- Committed-file read with nbformat 5.11.1: `nbformat.validate` passed; nbformat
  4.5; no code cell has outputs or an `execution_count`; every cell's metadata
  empty; notebook metadata only `kernelspec` (`python3`, `Python 3`, `python`)
  and `language_info` (`python`); all 10 intro links match a heading; longest
  code line 87 characters.
- `rg -i` over the notebook for `AC-[0-9]`, `DEV-[0-9]`, `cycle`, `KGForEd`,
  `sk-ant`, `sk-` followed by eight key characters, `step [0-9]`, `standards`,
  `stand-in`, `mock`, `V-1` and British spellings (`behaviour`, `serialis`,
  `cancelled`, `colour`, `organis`): no matches.
- `uv run --locked prek run --files examples/walkthrough.ipynb`: every
  applicable hook passed (`check-added-large-files`, `detect-private-key`,
  `detect-secrets` and the file fixers among them).
- `uv run --locked just lint`: passed (Ruff, ty, interrogate 100%, zizmor no
  findings; no file changed). It does not cover `examples/` until DEV-006.
- `KEEP_GOING=1 uv run --locked just test` (seed 2434685813): 552 passed and 1
  failed, then 84 doctests passed (1 skipped). The failure is
  `tests/examples/test_walkthrough.py::test_notebook_estimates_the_cost_then_calls_every_step_in_order`,
  `At index 8 diff: 'arun' != 'load'`, the expected call-order failure until
  Tester adds the two `arun` calls. The kernel-run test passed with the new
  cells. `coverage_badge.svg` unchanged.
- `git status --short` afterwards: this plan and `examples/walkthrough.ipynb`
  only.
- uv, prek and `just` ran outside the agent sandbox, which blocks `~/.cache/uv`.
  Python 3.14 and Linux were not run here (CI only).
- After this evidence, the user edited the notebook (SHA-256
  `2333cb7094db77219fcc01911c52e112d0c12c59b9a1606c4d12f69e3793c751`): the title
  became "A walkthrough of pydelity", the settings Markdown says the step
  functions "do not pause", and the settings Markdown and code cells were
  re-created as `12bea5412feb6f39` and `98331d5eb7a959f3` with the same
  `SETTINGS` literal. Outputs, execution counts and metadata stayed empty.
  DEV-004's checks rerun the stand-in run on the edited file.

---

### DEV-004 — An options part for each step

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`: `AC-005, AC-013, AC-025`

**Goal**

End each of the seven step sections with a Markdown cell holding a collapsed
`<details>` block that shows the step's other main options, with what each does
and an example call.

**Affected Area**

`examples/walkthrough.ipynb`: seven new Markdown cells, one after each step's
code cell. Content from `Config`, `AdvancedConfig` and the step configs in
`src/pydelity/config/schemas.py`, read and not changed.

**Expected Outcome**

- Each cell's source starts with `<details>`, has a `<summary>` naming the step,
  blank lines around the Markdown inside, and ends with `</details>`. No code
  cell belongs to it.
- Each covers its step's model (top-level `model` for the survey,
  `advanced.<step>.model` for the others), `effort`, `instructions`, the
  verifier (top-level `verify` and `advanced.<step>.verify`), the settings
  particular to it (`languages` for the survey; `pages` and `neighbor_pages` for
  page extraction; `keep_page_furniture` and `plain_text` for assembly;
  `translate_to` for translation; `schema` for the domain schema), and
  `check_retries`, its concurrency setting, `request_timeout_seconds` and
  `max_output_tokens` where it has them. Each option gets a sentence or two
  drawn from the setting's docstring and how to pass it.
- Examples are fenced `python` blocks of
  `await pydelity.<the section's function>(PDF, ...)` calls: `PDF` the only
  positional argument, every keyword value a Python literal, no `**SETTINGS`, a
  `schema` value a file path such as `my_schema.json`.
- Plain American English, no development-process references, no outputs or
  execution counts.

**Self-Check**

- A scratch options check (session scratchpad, not committed) that does what the
  design's **Test harness** options check describes: for each `<details>` cell,
  parse its `python` blocks with top-level `await` allowed, check each call
  names its section's step function, bind the arguments to its signature and
  pass the remaining keywords to
  `resolve_config(pdf=<fixture PDF>, settings=...)` in a temporary folder with a
  placeholder schema file. Every call passes, and a deliberately misspelled
  setting fails.
- A scratch coverage read: each part names every setting listed above for its
  step (compared against the step config's fields).
- The committed-file read and the `rg` search as in DEV-003; the stand-in run
  still passes (Markdown only, so no change in requests).
- `uv run --locked prek run --files examples/walkthrough.ipynb`.

How the user sees it: open the notebook in JupyterLab, VS Code or on GitHub and
expand each step's options part. Nothing in it runs, so it costs nothing.

Evidence, 2026-12-11, from the repository root on `tz6/examples` at `c64d765`
with DEV-003 and the user's edits staged, plus the uncommitted DEV-004 changes
(`examples/walkthrough.ipynb` SHA-256
`4cffb43e146b2c40f00abd5664991da752b15b1cb1ff1c10b276fb321833ea84`, 56,957
bytes):

- What changed since the staged notebook (`2333cb70…c751`), made with
  `nbformat.read(..., NO_CONVERT)` and `nbformat.write` from a scratch script
  (session scratchpad, not committed):
  - Seven Markdown cells, one right after each step's code cell: `1eb6ca4f` (the
    survey), `046c1980` (page extraction), `0d78630f` (page-break verification),
    `f3aa9048` (assembly), `9e9102d9` (translation), `8ef42b3d` (the domain
    schema), `a45a061d` (projection). Each starts with
    `<details>\n<summary>More options for <step></summary>` and ends with
    `</details>`, with blank lines around the Markdown inside. Each says how to
    pass the options and links
    `https://idinsight.github.io/pydelity/guides/reruns/` for what a changed
    setting makes the step ask again. The text is drawn from the settings'
    docstrings in `src/pydelity/config/schemas.py` and the reruns, verifiers and
    translation guides.
  - The user's two re-created settings cells had 16-hex-digit IDs, which
    `detect-secrets` flags as `Hex High Entropy String` (lines 178 and 210 of
    the file). They are now `fd51ac50` (Markdown) and `b00dfd00` (code), like
    every other cell's 8-character ID, with their content unchanged. nbformat
    also wrote their keys in its usual order.
  - 37 cells, 14 code. No code cell changed.
- Scratch options check (session scratchpad, not committed), the design's **Test
  harness** options check run by hand: for each `<details>` cell, its `python`
  blocks parsed with `ast.PyCF_ALLOW_TOP_LEVEL_AWAIT`; each
  `pydelity.<name>(...)` call checked to name its section's function, to pass
  `PDF` as its only positional argument and literal keyword values, to bind to
  `inspect.signature`, and its `**settings` passed to
  `resolve_config(pdf=<fixture PDF>, settings=...)` in a temporary folder with a
  placeholder `my_schema.json`. Result: 7 parts in pipeline order, 55 calls, no
  problem. Coverage: each part has an example for, and names, every setting
  listed under **Expected Outcome** for its step (survey 8, page extraction 10,
  page-break verification 8, assembly 10, translation 9, domain schema 8,
  projection 8). Negative runs on scratch copies: `advanced.<step>.efort`
  (`not a setting pydelity knows`), `pages="0"` (`pages are numbered from 1`),
  `effort: "extreme"` (`Input should be 'low', 'medium' or 'high'`),
  `atranslate_doc` (`pydelity has no atranslate_doc`) and a missing `languages`
  example each failed it.
- Stand-in run, the DEV-003 scratch pytest module on the final file: passed;
  every cell ran without an error; one upload and 10 model requests, each 200.
- Committed-file read with nbformat 5.11.1: `nbformat.validate` passed; nbformat
  4.5; no outputs or execution counts; every cell's metadata empty and every
  cell ID 8 characters; notebook metadata only `kernelspec` and `language_info`;
  all 10 intro links match a heading; every options part directly follows a code
  cell; longest code-cell line 87 characters, longest options-part line 80.
- `rg -i` for `AC-[0-9]`, `DEV-[0-9]`, `cycle`, `KGForEd`, `sk-ant`, `sk-`
  followed by eight key characters, `step [0-9]`, `standards`, `stand-in`,
  `mock`, `V-1` and British spellings (`behaviour`, `serialis`, `cancelled`,
  `colour`, `organis`, `labelled`, `licence`, `neighbour`): no matches.
- `uv run --locked prek run --files examples/walkthrough.ipynb`: every
  applicable hook passed, `detect-secrets` included after the ID change.
- `.venv/bin/python -m pytest tests/examples -p no:randomly -p no:cacheprovider`:
  2 passed and 1 failed, the expected call-order failure from DEV-003.
- Not checked here: how JupyterLab, VS Code and GitHub draw the `<details>`
  blocks. Nothing in this session renders Markdown.
- After this evidence, the user reworded the assembly part's
  `keep_page_furniture` sentence and made other Markdown-only changes; no code
  cell changed. Saving in Jupyter had added machine-specific notebook metadata
  (`display_name` `Python 3 (ipykernel)`, `language_info` with `version`
  `3.13.9` and the IPython lexer fields), which Developer reset at the start of
  DEV-005 to `kernelspec` (`python3`, `Python 3`, `python`) and `language_info`
  (`python`) only. Notebook SHA-256 after the reset
  `71ed36ec39dfdc57d7ad7fc80f57190d4ca38e7f83f5a23cbf9a8bef26589143`; the
  scratch options check still passed on the edited file (7 parts, 55 calls).

---

### DEV-005 — The command-line script

`Status`: `DONE` `Depends On`: `DEV-003, DEV-004` `Acceptance`:
`AC-005, AC-013, AC-022, AC-023, AC-024, AC-026`

**Goal**

Write `examples/walkthrough.py`, which makes the notebook code cells' pydelity
calls in the same order with the same `SETTINGS` and prints each result, run as
`python walkthrough.py [PDF]`.

**Affected Area**

`examples/walkthrough.py` (new).

**Expected Outcome**

- A module docstring that says what the script does, how to run it, that it
  needs `ANTHROPIC_API_KEY` (shown as `[API_KEY]`), how to run it on another
  PDF, and that `walkthrough.ipynb` holds the explanations and each step's
  options.
- A typer command line built as `src/pydelity/cli.py` builds its app (design
  decision 14): a module-level `typer.Typer` with `add_completion=False`, `-h`
  and `--help`, and `pretty_exceptions_show_locals=False` under a comment on
  why. One sync command function, `@app.command(help=...)` with the docstring's
  summary line, takes one optional positional PDF path declared as
  `Annotated[Path, typer.Argument(help=..., show_default=False)]`, whose help
  names the 1965 IRS form in the pydelity repository as the default and shows no
  path. With no argument, the PDF is
  `../tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` resolved from the
  script's folder. The script calls `app()` under `if __name__ == "__main__":`.
- One async function, run by the command with `asyncio.run`, holding every
  pydelity call in walk order: `aestimate`, the seven step functions, `arun`
  twice (the same arguments as the notebook) and `load`, each under a heading
  line that names it, with a short summary of its result, the estimate's figures
  and the closing cost table included. The closing cost reads
  `pydelity-output/<PDF stem>` under the current folder.
- `SETTINGS: dict[str, Any]` with the same literal as the notebook. Results
  typed `X | None` that it displays are checked for `None` with an error that
  names what is missing. No `assert`, `# noqa`, `# type: ignore` or
  `# ty: ignore`. It imports pydelity, typer and the standard library, catches
  no pydelity error, and reads no key.
- NumPy docstrings on its functions (interrogate counts them in DEV-006),
  private helpers before public ones, keyword arguments in alphabetical order.

**Self-Check**

- A scratch runner (session scratchpad, not committed) that starts the stand-in
  with the IRS PDF's canned answers, puts its environment in a subprocess, and
  runs `.venv/bin/python examples/walkthrough.py` with no arguments from a
  temporary working folder: exit status 0, output under every heading, a request
  log of one upload and 10 model requests. A second run given the PDF path
  explicitly behaves the same.
- A scratch parity check: the script's pydelity calls (function and keyword
  arguments, in order) and its `SETTINGS` literal equal the notebook code
  cells'.
- `.venv/bin/python examples/walkthrough.py --help` and `-h` print the usage,
  the PDF argument and the summary line, with no machine-specific path.
- `ruff check`, `ruff format --check`, `ty check` and `interrogate` run on
  `examples/walkthrough.py` directly: no finding.
- `rg -i` for development-process words, step numbers, key-like strings and
  British spellings: no matches.
  `uv run --locked prek run --files examples/walkthrough.py` passes,
  `detect-secrets` included.

How the user sees it: `python examples/walkthrough.py --help` costs nothing. A
run with a real `ANTHROPIC_API_KEY` sends real requests, about $1.40 on the IRS
PDF by the estimate; the user's live run comes after the implementation review.

Evidence, 2026-12-11, from the repository root on `tz6/examples` at `0436cfb`
(design decision 14 and the typer script contract), with this plan, the
notebook's metadata reset (described under DEV-004) and the new script
uncommitted. `examples/walkthrough.py` SHA-256
`f04e546591c76ea72f7d159bdb596938ebdc6ae0b7733fc67441cf90ea15f2b7` (473 lines,
14,589 bytes); `examples/walkthrough.ipynb` SHA-256
`71ed36ec39dfdc57d7ad7fc80f57190d4ca38e7f83f5a23cbf9a8bef26589143`. This
replaces the evidence for the earlier `argparse` version (SHA-256
`315a04fa79e39c14574f3fc823e1702bf23816dc34bea893e52ebe66111cc72c`), whose
display code and pydelity calls the typer version keeps unchanged.

- What the script holds: the module docstring (what it does, the install line,
  `export ANTHROPIC_API_KEY=[API_KEY]`, `python walkthrough.py`, the default
  PDF, `python walkthrough.py path/to/document.pdf`, where results go, and that
  `walkthrough.ipynb` explains each step and shows its other options);
  `_DEFAULT_PDF`;
  `SETTINGS: dict[str, Any] = {"pause": False, "translate_to": "fr"}`;
  `app = typer.Typer(add_completion=False, context_settings={"help_option_names": ["-h", "--help"]}, pretty_exceptions_show_locals=False)`
  under the comment
  `# Hide local variables in tracebacks because they can hold API keys.`, as in
  `src/pydelity/cli.py`; private helpers in alphabetical order (`_heading`, the
  `_print_*` display functions, `_require`, `_show_json`, `_usd`, `_walk`), each
  with a NumPy docstring; `async def _walk(pdf)` holding every pydelity call in
  walk order; the command
  `@app.command(help="Run every pydelity step on a PDF and print what each step produces.")`
  `def main(pdf: Annotated[Path, typer.Argument(help=..., show_default=False)] = _DEFAULT_PDF)`,
  which only runs `asyncio.run(_walk(pdf))`; and `app()` under
  `if __name__ == "__main__":`. Imports: the standard library, `typer` under
  `# Third Party Library`, and `pydelity` with its types from the top level.
  `_require` raises `RuntimeError("pydelity returned no <what>")` for the
  `X | None` results it displays. It catches no pydelity error and reads no key.
- Scratch stand-in run (session scratchpad, not committed), a pytest module run
  as `.venv/bin/python -m pytest -p tests.conftest <module> -p no:randomly`:
  `mock_providers(**canned_answers("irs_form_1040a_1965_scan.pdf"))`, then
  `subprocess.run([sys.executable, "examples/walkthrough.py"], cwd=<tmp>, timeout=300)`,
  once with no argument and once given the fixture PDF's path. 2 passed: exit
  status 0; the 11 headings in order (`Estimate the cost` through
  `What the walkthrough cost`), each followed by output; one upload and 10 model
  requests, each 200; `domain.json` under
  `<tmp>/pydelity-output/irs_form_1040a_1965_scan/`.
- Scratch parity check (session scratchpad, not committed): the notebook code
  cells' and the script's `pydelity.<name>(...)` calls, read with `ast` in file
  order, are equal in function and keyword arguments (`aestimate`, the seven
  steps, `arun` twice, `load`), and the two `SETTINGS` literals are equal. It
  failed on scratch copies with `pause=True` in the first `arun` and with
  `"translate_to": "de"` when run on the `argparse` version; the check's code is
  unchanged.
- `.venv/bin/python examples/walkthrough.py --help`, and `-h` from `examples/`:
  exit 0, `Usage: walkthrough.py [OPTIONS] [pdf]`, the summary line, the `pdf`
  argument with
  `The PDF to run on. By default, the 1965 IRS form in the pydelity repository.`
  and no path, and `--help -h` as the only option (no completion options).
  `walkthrough.py a.pdf b.pdf`: exit 2 with typer's usage error
  `Got unexpected extra argument(s) (b.pdf)`.
- From `$TMPDIR`, with `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` unset,
  `walkthrough.py missing.pdf`: exit 1, typer's traceback ending in
  `ConfigError: 1 invalid setting: - pdf: no such file: missing.pdf`, with no
  local-variables panel (`grep -c locals` 0), no request and no
  `pydelity-output/` written.
- On the script directly: `.venv/bin/ruff check` and `ruff format --check`
  passed (the repository's Ruff configuration, isort headings included);
  `.venv/bin/ty check` passed with no suppression; `.venv/bin/interrogate` 100%.
  `interrogate_badge.svg` unchanged.
- `rg -i` over the script for `AC-[0-9]`, `DEV-[0-9]`, `cycle`, `KGForEd`,
  `sk-ant`, `sk-` followed by eight key characters, `step [0-9]`, `standards`,
  `stand-in`, `mock`, `V-1`, British spellings, `noqa`, `type: ignore`,
  `ty: ignore`, `assert` and `argparse`: no matches.
- `uv run --locked prek run --files examples/walkthrough.py examples/walkthrough.ipynb`:
  every applicable hook passed, `detect-secrets` and `detect-private-key`
  included. The Ruff, ty and interrogate hooks do not cover `examples/` until
  DEV-006.
- Limitations: `uv`, `prek` and `just` ran outside the agent sandbox, which
  blocks their cache folders. Python 3.14 and Linux were not run. A live run
  with a real key is the user's, after the implementation review.

---

### DEV-006 — `just lint` and the hooks cover `examples/`

`Status`: `DONE` `Depends On`: `DEV-005` `Acceptance`: `AC-013, AC-028, AC-030`

**Goal**

Make `just lint` and the four Python hooks run Ruff, ty and interrogate on
`examples/`, with ty skipping the notebook, and commit the notebook and the
script as Ruff leaves them.

**Affected Area**

`justfile` (`lint-python`), `.pre-commit-config.yaml` (`ruff-check`,
`ruff-format`, `ty`, `interrogate`), `pyproject.toml` (new `[tool.ty.src]`
between `[tool.setuptools.packages.find]` and `[tool.uv]`),
`examples/walkthrough.ipynb` (import-block headings and any other Ruff fix or
format), `examples/walkthrough.py` if Ruff changes it.

**Expected Outcome**

- `lint-python` runs `ruff check --fix`, `ruff format`, `ty check` and
  `interrogate` on `examples scripts src tests`, and its comment stays accurate.
- `ruff-check` and `ruff-format` take `files: ^(examples|scripts|src|tests)/`
  and `types_or: [jupyter, python]`. `ty` and `interrogate` add `examples` to
  their entries and `files`, keep `types: [python]`, and their comment names
  `examples/`.
- `[tool.ty.src]` with `exclude = ["examples/*.ipynb"]` and a comment that Ruff
  lints and formats the walkthrough notebook but ty does not check it. No Ruff
  or interrogate setting changes.
- The notebook's imports cell has the project's isort headings, and Ruff's check
  and format leave both files unchanged. The notebook keeps no outputs or
  execution counts.

**Self-Check**

- `uv run --locked just lint`, then `git status --short` and `git diff --stat`:
  a second `just lint` changes nothing, and ty reports the script checked and
  the notebook skipped.
- `uv run --locked prek run --all-files`: every hook passes.
- `uv run --locked just test`, `uv run --locked just build` and
  `.venv/bin/python scripts/smoke_installed_wheel.py`. The call-order failure
  from DEV-003 is the only expected test failure; any other failure is a defect.
- The stand-in runs of the notebook and the script, and the committed-file read,
  repeated on the final files. How the user sees it: `just lint` now lists
  `examples` in its Ruff, ty and interrogate lines and passes; no model request.

Evidence, 2026-12-11, from the repository root on `tz6/examples` at `74bf2cb`
(DEV-005 committed) with the DEV-006 changes uncommitted. SHA-256: `justfile`
`4ecf53a26927807bebd53f92c2882d700fc186fc17e26637004fcacfd3bb939a`,
`.pre-commit-config.yaml`
`5a8f9c242ed88385e693bf1557b79bada1d080ee0c6861f7724a09ae422420ba`,
`pyproject.toml`
`b83494a2bfe6a7ea7c787852088d83aecbebdb1759ae980269d14e8093e685bc`,
`examples/walkthrough.ipynb`
`fda4dfe0e2ded76ab5c844f72d657fcc437bcac53373eb3bc45b9e5a0a352f3d`,
`examples/walkthrough.py`
`f04e546591c76ea72f7d159bdb596938ebdc6ae0b7733fc67441cf90ea15f2b7` (unchanged
from DEV-005).

- What changed: `lint-python` passes `examples scripts src tests` to all four
  tools; its comment is unchanged and still accurate. In
  `.pre-commit-config.yaml`, `ruff-check` and `ruff-format` take
  `types_or: [jupyter, python]` and `files: ^(examples|scripts|src|tests)/`;
  `ty` and `interrogate` add `examples` to their entries and `files` and keep
  `types: [python]`; their comment now names `examples/`. `pyproject.toml` has
  `[tool.ty.src]` with `exclude = ["examples/*.ipynb"]` under the comment
  `# Ruff lints and formats the walkthrough notebook, but ty does not check it.`,
  between `[tool.setuptools.packages.find]` and `[tool.uv]`. No Ruff or
  interrogate setting changed. Ruff's first run added `# Standard Library` and
  `# Package Library` to the notebook's imports cell
  (`Found 1 error (1 fixed)`), the notebook's only change.
- `uv run --locked just lint`: exit 0, with
  `ruff check --fix examples scripts src tests` (all checks passed),
  `ruff format ...` (152 files left unchanged), `ty check ...` (all checks
  passed) and `interrogate ...` (100%). Run three times in all; a hash of
  `git diff` and `git status --porcelain` was identical before and after the
  last run. `interrogate_badge.svg` and the generated reference pages unchanged.
- `.venv/bin/ty check examples -vv`: "Ignoring file `examples/walkthrough.ipynb`
  because it is excluded by a default or `src.exclude` pattern", then checks
  `examples/walkthrough.py` only. With `--exclude '!examples/*.ipynb'` ty
  reports 43 diagnostics in the notebook, so the exclude is what keeps it out.
- `uv run --locked prek run --all-files`: exit 0, every hook passed,
  `ruff check`, `ruff format`, `ty`, `interrogate`, `detect-secrets` and
  `zizmor` included. `prek run --files examples/walkthrough.ipynb` runs both
  Ruff hooks and skips `ty` and `interrogate` (no files to check);
  `--files examples/walkthrough.py` runs all four.
- `KEEP_GOING=1 uv run --locked just test` (seed 2062283408): 552 passed and 1
  failed,
  `tests/examples/test_walkthrough.py::test_notebook_estimates_the_cost_then_calls_every_step_in_order`
  with `At index 8 diff: 'arun' != 'load'`, the expected call-order failure that
  Tester's update resolves. Doctests: 84 passed, 1 skipped. `coverage_badge.svg`
  unchanged.
- `uv run --locked just build`: exit 0, `twine check` passed for the wheel and
  the sdist. `.venv/bin/python scripts/smoke_installed_wheel.py`: 13 of 13
  checks passed.
- Scratch stand-in runs (session scratchpad, not committed), with
  `JUPYTER_DATA_DIR`, `JUPYTER_RUNTIME_DIR` and `IPYTHONDIR` in `$TMPDIR`: the
  notebook in an nbclient kernel and the script with and without a PDF argument,
  3 passed, each one upload and 10 model requests, and the user's ignored
  `examples/pydelity-output/` untouched. The options check: 7 parts, 55 example
  calls. The parity check: calls and `SETTINGS` equal.
- Committed-file read of the notebook: valid nbformat 4.5, 37 cells (14 code),
  no outputs or execution counts, every cell ID 8 characters, metadata
  `kernelspec` `Python 3`/`python`/`python3` and `language_info`
  `{"name": "python"}`.
- Limitations: `uv`, `prek` and `just` ran outside the agent sandbox, which
  blocks their cache folders. Python 3.14 and Linux (CI's other targets) were
  not run. `<details>` rendering in notebook viewers was not checked.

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
- For Tester: the notebook test is Tester's
  `tests/examples/test_walkthrough.py`. On the authoring machine's agent
  sandbox, a kernel needs `JUPYTER_DATA_DIR`, `JUPYTER_RUNTIME_DIR` and
  `IPYTHONDIR` pointed at writable temporary folders, and `uv`, `prek` and
  `just` need the user's cache folders; CI has neither limit. The `python3`
  kernelspec in `.venv` runs `python` from `PATH`. The kernel logs an
  `IPKernelApp` warning about TCP without encryption to its own standard error,
  not to a cell output. The notebook's Markdown links to the docs site's
  `guides/python/`, `reference/python-api/`, `guides/configuration/` and
  `guides/costs/` pages, which exist in `docs/src/content/docs/`.
- Recovery frame 1
  (`User rework: wording changes to examples/walkthrough.ipynb, including clearer async text.`):
  the user asked, during `TESTING` and before Tester had started (no
  verification report existed), to make wording changes to the notebook
  themselves and to have Developer apply clearer text about the async and sync
  functions. DEV-002 is reopened for that correction; its intent is unchanged,
  so no new approval is needed. The DEV-002 evidence above is for the notebook
  at commit `183aa49` and must be rerun on the edited notebook. When the user's
  edits are done: restore the metadata Jupyter adds on save
  (`kernelspec.display_name` `Python 3`, `language_info` holding only `name`),
  keep outputs and execution counts empty, rerun the stand-in run, the
  committed-file read, the `rg` search and the hooks, record the new evidence,
  mark DEV-002 `DONE` and the plan `COMPLETE`, pop the frame and resume
  `TESTING`. Done on 2026-12-10 after the user said their edits were finished:
  the evidence is under DEV-002. No other work needs a rerun, because Tester had
  not started and no other role's work depends on the notebook's text.
- Recovery frame 1
  (`Notebook display cells crash on valid pydelity output: an outline heading with no text or no unit, and an empty section heading path.`):
  Tester's finding V-1 in
  `.standards/docs/verification/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`.
  This is a new frame that reuses number 1 after the earlier one was popped. No
  Developer assignment was interrupted, since the plan was `COMPLETE` when
  Tester routed it. DEV-002 was reopened for the correction; its intent is
  unchanged, so no new approval was needed. Done on 2026-12-10: the display
  cells now handle an outline node that names no unit, a heading with no text, a
  heading in page furniture and an empty section heading path, and the evidence
  is under DEV-002. Tester's notebook test is now committed at `a3e6b64` as
  `tests/examples/test_walkthrough.py`. No rerun of other work is needed before
  `TESTING`, because no state lies between `DEVELOPING` and `TESTING` and
  Tester's suspended full assessment reconciles the corrected notebook on
  resume. The frame is popped and `TESTING` resumed.
- Recovery frame 1
  (`User added per-step option sections, multi-step and full runs to the notebook, and a command-line script.`):
  a third frame with number 1, pushed from `DOCUMENTING` to `SCOPING` after the
  implementation review passed. Scoper added AC-017 to AC-028 and AC-030
  (retiring AC-016 and AC-029), Architect revised the design, and Developer is
  the first rerun, with `RerunThrough` `REVIEWING_IMPLEMENTATION`. No Developer
  assignment was interrupted, since the plan was `COMPLETE`, so there is no
  suspended assignment. DEV-001 and DEV-002 stay `DONE`: the pins, the step
  sections and their evidence still hold, and the new work adds to them. DEV-003
  to DEV-006 follow the design's Build Plan steps 1 to 5 and need the user's
  approval. Tester then updates `tests/examples/test_walkthrough.py` (the
  expected calls with `arun`, the options check, the script run and the parity
  check) and Reviewer reassesses the implementation before Documenting resumes.
- Recovery frame 2
  (`User asked the script to parse its command line with typer, as pydelity's own CLI does, instead of argparse.`):
  pushed from `DEVELOPING` to `ARCHITECTING` on 2026-12-11, after DEV-005 was
  recorded `DONE` and before DEV-006 started. The design names `argparse` for
  the script and says it imports only pydelity and the standard library, so the
  change is the Architect's. typer is already one of pydelity's runtime
  dependencies, so the scope's "an environment where pydelity is installed"
  still holds. DEV-005 is reopened. Its evidence above is for the `argparse`
  script and must be rerun once the script uses typer. DEV-001 to DEV-004 are
  unaffected. DEV-006 has not started.

- Recovery frame 2 resumed on 2026-12-11. Architect revised the design at
  `0436cfb` (decision 14 and the script contract), popped the frame and resumed
  `DEVELOPING` with no rerun before it. Suspended Assignment 1 below is
  restored. Reconciliation: DEV-005's expected outcome now names the typer
  command line instead of `argparse`, and pydelity, typer and the standard
  library as its imports. The outcome a user sees is the same (one optional PDF
  argument, help, the same calls and output), and the change is the one the user
  asked for in the words "for DEV-005, we should use typer to manage CLI
  options, similar to how the codebase does it. continue with DEV-005.", so it
  needed no new approval. DEV-001 to DEV-004 and DEV-006 are unaffected. DEV-005
  is `DONE` again with the evidence above.

- Full completion, 2026-12-11: DEV-001 to DEV-006 are `DONE` and the plan is
  `COMPLETE`, so recovery frame 1's Developer rerun is finished and the work
  goes to Tester for full verification, the next rerun before
  `REVIEWING_IMPLEMENTATION`. Tester's update to
  `tests/examples/test_walkthrough.py` covers the design's **Test harness**:
  `arun` twice in the expected calls (the current failure), the options check,
  the script run against the stand-in and the parity check. The script now uses
  typer (design decision 14): `--help` and `-h`, one optional `pdf` argument,
  and errors end with typer's traceback without local variables.

### Suspended Assignment 1

`Recovery Frame`: `2` `Recovery Reason`:
`User asked the script to parse its command line with typer, as pydelity's own CLI does, instead of argparse.`
`Purpose`: `DEVELOPMENT` `Target`: `NONE` `Assessed Inputs`:
`design and scope at c64d765; examples/walkthrough.ipynb SHA-256 71ed36ec39dfdc57d7ad7fc80f57190d4ca38e7f83f5a23cbf9a8bef26589143; examples/walkthrough.py SHA-256 315a04fa79e39c14574f3fc823e1702bf23816dc34bea893e52ebe66111cc72c`
`Next Action`:
`Reconcile the revised design, change DEV-005's script to parse its command line with typer as the design says, rerun DEV-005's checks and record them, then pause for the user's go-ahead on DEV-006.`
