<!-- STANDARDS
Artifact: VERIFICATION
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# Verification Report

`Cycle`: `add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb`
`Mode`: `REVERIFY` `Status`: `COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope:
  `.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`AC-001` to `AC-015`, no retired IDs; unchanged since the first pass).
  Design:
  `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (unchanged). Context: `.standards/CONTEXT.md` (unchanged). Plan:
  `.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment: NONE`; DEV-001 and
  DEV-002 `DONE`, with the V-1 correction evidence under DEV-002).
- Source: branch `tz6/examples` at `ff75463`, clean tree.
  `examples/walkthrough.ipynb` SHA-256 `ba45158d…506c1` (26 cells, 12 code),
  equal to the plan's latest evidence. Changed since the first pass (`0fab2ea5`,
  at `d8fee1d`): the assembly cell `f31b582e`, the domain schema cell `184ac76a`
  and the estimate Markdown `ca87908d`, nothing else (`git diff a3e6b64 HEAD`).
  Unchanged since the first pass: `.gitignore` `e8843ab0…f801`, `pyproject.toml`
  `3c9ec936…8a7f`, `uv.lock` `500bf4bf…23bd`. No change to `src/`, `justfile`,
  `.github/` or `.pre-commit-config.yaml` against `main`.
- Tests: `tests/examples/__init__.py` (empty) and
  `tests/examples/test_walkthrough.py` SHA-256 `245591bf…18d3eb`, committed at
  `a3e6b64`, unchanged since the first pass.
- Environment: macOS arm64, `.venv` Python 3.13.9, uv 0.13.8; ipykernel 7.4.0,
  nbclient 0.11.0, nbformat 5.11.1 from `uv.lock`. uv, prek and `just` ran
  outside the agent sandbox, which blocks `~/.cache/uv`; pytest on its own ran
  inside it. Python 3.14 and the Linux CI runners were not available here.
- Reason: REVERIFY after Developer corrected finding V-1 (recovery frame 1,
  popped by Developer, `RESUME` to `TESTING`). This restores Suspended
  Assignment 1, a full assessment.
- Session: a Tester chat opened with this invocation; it holds no Developer
  authoring history. The client gives no session metadata to certify this.
- Project references loaded: `NONE` (no `.standards/project-references/`).
  Shipped reference loaded: `references/llm-api-testing.md` (the walkthrough
  calls provider APIs through pydelity).

## Acceptance Evidence

| AC / technical criterion                                                                                    | Tests or checks                                                                             | Disposition and evidence                                                                                                                                                                                                           |
| ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AC-001`                                                                                                    | S2, S3; V-1 reproducer R1; inspection of cells 10 to 23                                     | **Verified** on `ba45158d`: S2 and S3 passed, and R1 showed the assembly and schema cells display every V-1 state without an error. Cells other than the three changed ones are unchanged, so their first-pass inspection holds.   |
| `AC-001` / design: each section calls its async step and displays the result                                | S2 `test_notebook_estimates_the_cost_then_calls_every_step_in_order`; S3 `silent` assertion | **Verified** on `ba45158d`: calls in pipeline order, async only; every pydelity cell printed its summary.                                                                                                                          |
| `AC-002`                                                                                                    | S2; inspection of cells 1, 4 to 9                                                           | **Verified** on `ba45158d`: install, `ANTHROPIC_API_KEY=[API_KEY]`, the committed public-domain PDF, how to change `PDF`, and `aestimate` with the shared settings before `asurvey`. The estimate Markdown's grammar fix keeps it. |
| `AC-002` / design: `aestimate` first, same settings                                                         | S2; inspection of cell 9                                                                    | **Verified** on `ba45158d`; cell 9 unchanged.                                                                                                                                                                                      |
| `AC-003`                                                                                                    | S3 `test_notebook_runs_every_step_against_the_stand_in`                                     | **Verified** on `ba45158d`: every cell ran without an error in a kernel against the stand-in.                                                                                                                                      |
| `AC-003`, `AC-006` / design: kernel run on the test interpreter, one walk's requests                        | S3; controlled failure K1 (first pass)                                                      | **Verified**: S3 passed on `ba45158d` with one upload and 10 model requests. K1's result reused: the test and its harness are unchanged.                                                                                           |
| `AC-003`, `AC-006` / design: fails on a raising cell, a timeout or a different request log                  | Controlled failures K2 to K5 (first pass)                                                   | **Verified**, reused: the test is unchanged, and K2 to K5 altered copies of the notebook rather than relying on its content.                                                                                                       |
| `AC-004`                                                                                                    | S1 `test_committed_notebook_is_valid_and_holds_no_outputs`; K6 (first pass)                 | **Verified** on `ba45158d`: S1 passed. K6 reused (test unchanged).                                                                                                                                                                 |
| `AC-005`                                                                                                    | `rg` inspection; `detect-secrets` and `detect-private-key` in `prek run --all-files`        | **Verified** on `ba45158d`: keys appear only as `[API_KEY]` in Markdown; no install, prompt, `os.environ` or key code; no process references, `V-1` included; no `.secrets.baseline` entry; both hooks passed.                     |
| `AC-006`                                                                                                    | S3 collected by `just test` (553 passed); `ci.yml` inspection (first pass)                  | **Verified**: `just test` ran S3 on `ba45158d`. The CI inspection holds, since `.github/` is unchanged.                                                                                                                            |
| `AC-007`                                                                                                    | `git diff main -- pyproject.toml`; `uv lock --check`                                        | **Verified**: three `==` pins in `dev` only; `[project] dependencies` unchanged; lock check resolved 124 packages.                                                                                                                 |
| `AC-008`, `AC-009`, `AC-010`, `AC-011`, `AC-012`, `AC-014`                                                  | Later role                                                                                  | **PENDING** Documenter: `releases.md`, README and docs-site changes with their checks, then final review.                                                                                                                          |
| `AC-013`                                                                                                    | `prek run --all-files`, `just lint`, `just test`, `just build`, smoke test                  | **Verified** on `ff75463`: all five exited 0 (see Execution Evidence).                                                                                                                                                             |
| `AC-013` / design: no new recipe, workflow step, marker or setting; xdist and randomly; nothing left behind | Inspection; `just test`                                                                     | **Verified**: no `justfile`, workflow or pytest-setting change; S3 passed under `--numprocesses auto` and random order; `git status` afterwards was clean.                                                                         |
| `AC-015`                                                                                                    | Later role and the user                                                                     | **PENDING** the user's live run during Documenting, recorded by Documenter in the documentation record and verified by final review. V-1, the known risk to this run, is fixed.                                                    |

## Scenario Budget

| Source file                             | Reused coverage                           | Active-change allocations                                                                                                                                  | User additions |
| --------------------------------------- | ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- |
| `examples/walkthrough.ipynb`            | NONE                                      | 3 of 5: S1 committed file valid with no outputs or execution counts; S2 call order; S3 run against the stand-in (requests, printed results, output folder) | NONE           |
| `pyproject.toml`, `uv.lock` (dev group) | Existing suite runs with the new packages | 1 of 5: S3 (needs ipykernel and nbclient)                                                                                                                  | NONE           |
| `.gitignore`                            | NONE                                      | 0; inspection only                                                                                                                                         | NONE           |

Allocations are unchanged by this pass. The V-1 reproducer R1 and the controlled
failures K1 to K6 are scratch evidence, not committed scenarios. R1 was not
added to the suite: it runs a cell's lines on altered models, which ties a test
to the notebook's internal code layout, and S3 already runs every cell as users
do.

## Execution Evidence

From the repository root on `ff75463` (clean tree), on 2026-12-10.

- `.venv/bin/python -m pytest tests/examples -p no:randomly -p no:cacheprovider -q`
  (sandboxed): 3 passed in 4.1 s. `--collect-only` lists S1, S2 and S3.
- V-1 reproducer R1, a scratch pytest file in the Tester session's scratch
  folder (not committed, no paid request), run with
  `.venv/bin/python -m pytest -p tests.conftest -p no:randomly -c pyproject.toml --rootdir . <scratch>/test_v1_reproduction.py`.
  It starts the stand-in with the scan's canned answers, runs `aassemble` and
  `apropose_schema` with `pause=False` in a temporary folder, runs the
  notebook's imports cell, then runs each display cell's lines after its `await`
  line on the result and on copies validated with `DocumentFile` or
  `SchemaNotesFile`.
  - On the committed cells (`ba45158d`): 1 passed. All ten cases ran without an
    error: unchanged document (same outline and units as the first pass); (a)
    first outline node set to a field unit with no text prints `Form item`; (b)
    set to `u-p0009-999` prints `u-p0009-999: names no unit`; (d) heading moved
    to `furniture` prints its text; (e) heading text `"   "` prints `Heading`;
    (g) heading with no text and an empty label prints a blank line; unchanged
    notes; (c) `heading_path` `[]` and (f) `[""]` print `u-p0000-001`; (h)
    `path` and `reason` null print `left out, None`.
  - Controlled failure, the same file run on the notebook at `a3e6b64` (before
    the fix): 1 failed, with (a) and (g)
    `AttributeError: 'NoneType' object has no attribute 'text'`, (b)
    `KeyError: 'u-p0009-999'`, (d) `KeyError: 'u-p0000-001'` and (c)
    `IndexError: list index out of range`. R1 detects the V-1 defect.
- `rg -i` over the notebook for `AC-[0-9]`, `DEV-[0-9]`, `V-1`, `cycle`,
  `KGForEd`, `sk-ant`, `sk-` with eight key characters, `step [0-9]`,
  `standards`, `stand-in`, `mock` and British spellings: no matches. `API_KEY`,
  `pip install` and key names appear only in setup Markdown; `os.environ`,
  `getenv`, `input(` and `getpass` appear nowhere.
- Outside the sandbox (uv needs `~/.cache/uv`):
  - `uv run --locked prek run --all-files`: exit 0, 18 hooks passed
    (`detect-secrets`, `detect-private-key`, `check-added-large-files` and
    markdownlint among them).
  - `uv run --locked just lint`: exit 0; Ruff, ty, interrogate 100%, zizmor no
    findings.
  - `uv run --locked just test`: exit 0; tests 553 passed (seed 1402579712),
    doctests 84 passed and 1 skipped, coverage 95%.
  - `uv run --locked just build`: exit 0; wheel and sdist built,
    `twine check --strict` passed. Neither holds an `.ipynb` file.
  - `.venv/bin/python scripts/smoke_installed_wheel.py`: exit 0, 13 of 13 checks
    passed.
  - `uv lock --check`: resolved 124 packages.
  - `git status --short` afterwards: clean (no badge change, no
    `pydelity-output/` in `examples/`).
- Reused first-pass results, with reasons: K1 to K6 (the test and its harness
  are unchanged, and each altered a scratch copy of the notebook); the `ci.yml`
  inspection for `AC-006` (`.github/` unchanged).
- Superseded: every first-pass result on `0fab2ea5` for S1 to S3, `just test`,
  the hooks and the `rg` search, rerun above on `ba45158d`.
- Not run: Python 3.14 and Linux (CI only). CI's "Lint and test" runs S3 there
  when the branch is pushed.
- Developer self-checks in the plan were read as claims, not reused as evidence.

## Open Findings and Dependencies

- V-1 (`IMPLEMENTATION`, Developer): **resolved** at `ff75463`. The assembly
  cell handles an outline node that names no unit, a heading with no text or
  only blank text, and a heading in page furniture. The domain schema cell
  handles an empty or blank heading path. Evidence: R1 above.
- The first pass's non-blocking wording observation on the estimate Markdown
  (`ca87908d`) is resolved: it now reads "It does not call a model, require an
  API key, or write anything."
- Later-role dependencies: `AC-008` to `AC-012` and `AC-014` (Documenter, then
  final review); `AC-015` (the user's live run, recorded by Documenter, verified
  by final review).
- No unresolved defect, uncovered obligation or blocking user question.

## Resume or Handoff

Full verification is complete. Handed off to Reviewer for an `IMPLEMENTATION`
review. Reviewer can rebuild the assessment from the scope, design, plan, this
report and commits `42ecb6f` to `ff75463`; the notebook test is
`tests/examples/test_walkthrough.py`. Acceptance still pending downstream:
`AC-008` to `AC-012` and `AC-014` (Documenter), and `AC-015` (the user's live
run after the implementation review, recorded by Documenter).

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`:
`Notebook display cells crash on valid pydelity output: an outline heading with no text or no unit, and an empty section heading path.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`d8fee1d; examples/walkthrough.ipynb 0fab2ea5; tests/examples/test_walkthrough.py 245591bf (uncommitted)`
`Next Action`:
`Reconcile the corrected notebook (REVERIFY): rerun the V-1 reproduction and S1 to S3, recheck AC-001, AC-002, AC-004 and AC-005 on the new content, then run prek --all-files, just lint, just test, just build and the smoke test for AC-013 before the full gate.`

Restored on the `RESUME` to `TESTING` and completed in this pass on `ff75463`.
