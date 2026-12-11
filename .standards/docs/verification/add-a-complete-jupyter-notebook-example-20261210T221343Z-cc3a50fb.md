<!-- STANDARDS
Artifact: VERIFICATION
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# Verification Report

`Cycle`: `add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb`
`Mode`: `VERIFY` `Status`: `IN_PROGRESS` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope:
  `.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`AC-001` to `AC-015`, no retired IDs). Design:
  `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`.
  Context: `.standards/CONTEXT.md`. Plan:
  `.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment: NONE`; DEV-001 and
  DEV-002 `DONE`).
- Source: branch `tz6/examples` at `d8fee1d`, clean tree at start.
  `examples/walkthrough.ipynb` SHA-256 `0fab2ea5…aba38` (26 cells, 12 code),
  `.gitignore` `e8843ab0…f801`, `pyproject.toml` `3c9ec936…8a7f`, `uv.lock`
  `500bf4bf…23bd`, equal to the plan's latest evidence. No change to `src/`,
  `justfile`, `.github/` or `.pre-commit-config.yaml` against `main`.
- Tests added by this assessment (uncommitted): `tests/examples/__init__.py`
  (empty) and `tests/examples/test_walkthrough.py` SHA-256 `245591bf…18d3eb`.
- Environment: macOS arm64, `.venv` Python 3.13.9, uv 0.13.8; ipykernel 7.4.0,
  nbclient 0.11.0, nbformat 5.11.1 from `uv.lock`. uv, prek and `just` ran
  outside the agent sandbox, which blocks `~/.cache/uv`; pytest on its own ran
  inside it. Python 3.14 and the Linux CI runners were not available here.
- Reason: first formal verification after the plan reached `COMPLETE` and
  recovery frame 1 (the user's wording rework) closed. No earlier report
  existed.
- Session: a Tester chat opened with this invocation; it holds no Developer
  authoring history. The client gives no session metadata to certify this.
- Project references loaded: `NONE` (no `.standards/project-references/`).
  Shipped reference loaded: `references/llm-api-testing.md` (the walkthrough
  calls provider APIs through pydelity).

## Acceptance Evidence

| AC / technical criterion                                                                                    | Tests or checks                                                                             | Disposition and evidence                                                                                                                                                                                         |
| ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AC-001`                                                                                                    | S2, S3; inspection of cells 10 to 23                                                        | **BLOCKED** by finding V-1. On `0fab2ea5`: S2 passed (calls in pipeline order, async only), S3 passed (each step cell printed its summary). Three display cells crash on output pydelity accepts (V-1).          |
| `AC-001` / design: each section calls its async step and displays the result                                | S2 `test_notebook_estimates_the_cost_then_calls_every_step_in_order`; S3 `silent` assertion | Passed on `0fab2ea5`; recheck after V-1.                                                                                                                                                                         |
| `AC-002`                                                                                                    | S2; inspection of cells 1, 4 to 9                                                           | Verified on `0fab2ea5`: install, `ANTHROPIC_API_KEY=[API_KEY]`, the committed public-domain PDF, how to change `PDF`, and `aestimate` with the shared settings before `asurvey`. Recheck after V-1.              |
| `AC-002` / design: `aestimate` first, same settings                                                         | S2; inspection of cell 9                                                                    | Passed on `0fab2ea5`.                                                                                                                                                                                            |
| `AC-003`                                                                                                    | S3 `test_notebook_runs_every_step_against_the_stand_in`                                     | Passed on `0fab2ea5`; superseded once V-1 changes the notebook.                                                                                                                                                  |
| `AC-003`, `AC-006` / design: kernel run on the test interpreter, one walk's requests                        | S3; controlled failure K1                                                                   | Passed: kernel `sys.executable` was `.venv/bin/python`, working folder the temporary `examples/`, request log one upload and 10 model requests.                                                                  |
| `AC-003`, `AC-006` / design: fails on a raising cell, a timeout or a different request log                  | Controlled failures K2 to K5                                                                | Verified: each altered copy failed S3 for its own reason (see Execution Evidence).                                                                                                                               |
| `AC-004`                                                                                                    | S1 `test_committed_notebook_is_valid_and_holds_no_outputs`; controlled failure K6           | Verified on `0fab2ea5`. Recheck after V-1.                                                                                                                                                                       |
| `AC-005`                                                                                                    | `rg` inspection; `detect-secrets` and `detect-private-key` hooks                            | Verified on `0fab2ea5`: keys appear only as `[API_KEY]` in Markdown; no install, prompt, `os.environ` or key code; no process references; no `.secrets.baseline` entry. Recheck after V-1.                       |
| `AC-006`                                                                                                    | S3 collected by `just test` (553 passed); `ci.yml` inspection                               | Verified: `just test` runs S3; CI's 3.13 and 3.14 jobs run `uv run --locked just test` and the "Lint and test" gate needs both. Kernel environment held only the placeholder keys and the stand-in's URLs (K1).  |
| `AC-007`                                                                                                    | `git diff main -- pyproject.toml`; `uv lock --check`                                        | Verified: three `==` pins in `dev` only; `[project] dependencies` unchanged; lock check resolved 124 packages.                                                                                                   |
| `AC-008` to `AC-012`, `AC-014`                                                                              | Later role                                                                                  | **PENDING** Documenter: `releases.md`, README and docs-site changes with their checks, then final review.                                                                                                        |
| `AC-013`                                                                                                    | `just test`; hooks on the new tests                                                         | Partial: `just test` and the hooks on `tests/examples/` passed. Not yet run on this content: `prek run --all-files`, `just lint`, `just build`, the wheel smoke test. Run after V-1, since the notebook changes. |
| `AC-013` / design: no new recipe, workflow step, marker or setting; xdist and randomly; nothing left behind | Inspection; `just test`                                                                     | Verified: no `justfile`, workflow or pytest-setting change; S3 passed under `--numprocesses auto` and random order; `git status` afterwards showed only the new test folder and this report.                     |
| `AC-015`                                                                                                    | Later role and the user                                                                     | **PENDING** the user's live run during Documenting, recorded by Documenter in the documentation record and verified by final review. V-1 is a risk to this run.                                                  |

## Scenario Budget

| Source file                             | Reused coverage                           | Active-change allocations                                                                                                                                  | User additions |
| --------------------------------------- | ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- |
| `examples/walkthrough.ipynb`            | NONE                                      | 3 of 5: S1 committed file valid with no outputs or execution counts; S2 call order; S3 run against the stand-in (requests, printed results, output folder) | NONE           |
| `pyproject.toml`, `uv.lock` (dev group) | Existing suite runs with the new packages | 1 of 5: S3 (needs ipykernel and nbclient)                                                                                                                  | NONE           |
| `.gitignore`                            | NONE                                      | 0; inspection only                                                                                                                                         | NONE           |

Controlled failures K1 to K6 ran altered scratch copies against S1 to S3. They
are evidence of test validity, not new scenarios, and nothing was committed.

## Execution Evidence

All from the repository root on `d8fee1d` plus the uncommitted tests, on
2026-12-10.

- `.venv/bin/python -m pytest tests/examples -p no:randomly -q`: 3 passed in 4.3
  s (sandboxed, Jupyter folders in the test's temporary folder).
- Controlled failures, a scratch runner in the Tester session's scratch folder
  (not committed): it points the test module's notebook path at an altered copy
  and runs one test.
  - K1, a first cell printing `sys.executable`, the working folder and the four
    provider variables, then `SystemExit`: S3 failed as intended and showed
    `.venv/bin/python`, `<tmp>/repository/examples`, both keys
    `mock-provider-placeholder` and both base URLs on `127.0.0.1`.
  - K2, `raise ValueError` added to the extraction cell: S3 failed with
    `CellExecutionError`.
  - K3, translation called with `translate_to` `de`: S3 failed on the request
    log.
  - K4, `time.sleep(30)` in the survey cell with the cell timeout set to 3 s: S3
    failed with `CellTimeoutError`.
  - K5, the projection cell reduced to its call: S3 failed, naming cell
    `71ef61e5` as printing nothing.
  - K6, outputs and an execution count on the estimate cell: S1 failed, naming
    cell `873a1b92`.
  - The page-break section removed: S3 passed (later steps run verification
    themselves), S2 failed at index 3. S2 is needed for that case.
- `uv run --locked just test` (outside the sandbox): exit 0; tests 553 passed
  (seed 2026822932), doctests 84 passed and 1 skipped, coverage 95%;
  `coverage_badge.svg` unchanged; `git status` showed only `tests/examples/` and
  this report.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` and `interrogate` on
  `tests/examples`: passed. `uv run --locked prek run --files` on both new
  files: every applicable hook passed.
- `uv lock --check`: resolved 124 packages.
  `uv run --locked prek run --files examples/walkthrough.ipynb`:
  `detect-secrets` and `detect-private-key` passed.
- Reproducer for V-1, a scratch script in the Tester session's scratch folder
  (not committed): see Open Findings.
- Not run: `prek run --all-files`, `just lint`, `just build`, the smoke test
  (after V-1); Python 3.14 and Linux (CI only).
- Developer self-checks in the plan were read as claims, not reused as evidence.

## Open Findings and Dependencies

- **V-1** (`IMPLEMENTATION`, Developer; affects `AC-001`, `AC-003`, `AC-015`).
  Three display cells in `examples/walkthrough.ipynb` crash on output that
  pydelity's own models accept and its own code handles, so a user's run on
  another PDF can fail after paying for the steps.
  - Assembly cell (`f31b582e`): `units[node.unit]` raises `KeyError` when an
    outline node names no unit. Assembly keeps an outline that still fails its
    checks (`assembling/assembly.py` docstring), and `Unit.section_path_text`
    documents "an ID that names no unit".
  - Same cell: `heading.text.text` raises `AttributeError` when the heading unit
    has no text. `Unit.text` is `None` for kinds other than text, code and
    formula, a heading label may allow any kind (`Label.kinds`), and
    `assembling/chains.py` `_heading_text` falls back to the label for this
    case.
  - Domain schema cell (`184ac76a`): `section.heading_path[-1]` raises
    `IndexError` when the path is empty. `SectionNote.heading_path` is empty
    "for an ID that is no section of the outline", and the schema step keeps an
    answer that still fails its checks (`proposing/agents.py`).
  - Reproduction, no paid request: with `MockProviders` and the scan's canned
    answers (as the `canned_answers` fixture reads them), run
    `pydelity.aassemble` and `pydelity.apropose_schema` in a temporary folder,
    dump the result, then (a) set the first outline node's `unit` to a field
    unit's ID (`u-p0000-003`, `text` null), (b) set it to `u-p0009-999`, (c) set
    `sections[0].heading_path` to `[]`; validate each with `DocumentFile` or
    `SchemaNotesFile`, and run the committed cell's lines after its `await` line
    with that value bound. Results: (a)
    `AttributeError: 'NoneType' object has no attribute 'text'`, (b)
    `KeyError: 'u-p0009-999'`, (c) `IndexError: list index out of range`. The
    unchanged document runs cleanly.
  - Required correction: the cells display these documented states without
    raising, for example with the heading's `section_path_text` or the label for
    a heading with no text, and a fallback for an unknown unit or an empty path.
    Developer owns the approach.
- Non-blocking observation for Developer: the estimate section's Markdown (cell
  `ca87908d`) reads "does not call a model, require an API key, or writes
  anything"; "writes" should be "write", and it calls `aestimate` "This step",
  though the estimate is not one of the steps. The user wrote some of this text,
  so changes go through them.
- Later-role dependencies: `AC-008` to `AC-012` and `AC-014` (Documenter, then
  final review); `AC-015` (the user's live run, recorded by Documenter, verified
  by final review).

## Resume or Handoff

Routed V-1 to Developer as an `IMPLEMENTATION` failure (recovery frame 1).

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`:
`Notebook display cells crash on valid pydelity output: an outline heading with no text or no unit, and an empty section heading path.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`d8fee1d; examples/walkthrough.ipynb 0fab2ea5; tests/examples/test_walkthrough.py 245591bf (uncommitted)`
`Next Action`:
`Reconcile the corrected notebook (REVERIFY): rerun the V-1 reproduction and S1 to S3, recheck AC-001, AC-002, AC-004 and AC-005 on the new content, then run prek --all-files, just lint, just test, just build and the smoke test for AC-013 before the full gate.`

On resume, the tests in `tests/examples/` are Tester-owned and uncommitted; keep
them with the corrected notebook.
