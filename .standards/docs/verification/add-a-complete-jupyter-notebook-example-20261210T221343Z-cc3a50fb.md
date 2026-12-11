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
  at `531f0ac`. Current IDs: `AC-001` to `AC-015`, `AC-017` to `AC-028` and
  `AC-030`. Retired: `AC-016` (replaced by `AC-025`) and `AC-029` (replaced by
  `AC-030`). Design:
  `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  at `0436cfb` (decisions 1 to 14, **Test harness**). Context:
  `.standards/CONTEXT.md`, unchanged. Plan:
  `.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment: NONE`; DEV-001 to
  DEV-006 `DONE`).
- Source: branch `tz6/examples` at `f6a2d03`, every implementation change
  committed. SHA-256, each equal to the plan's latest evidence:
  `examples/walkthrough.ipynb` `fda4dfe0…2f3d` (37 cells, 14 code, 7 options
  parts), `examples/walkthrough.py` `f04e5465…b7`, `justfile` `4ecf53a2…939a`,
  `.pre-commit-config.yaml` `5a8f9c24…20ba`, `pyproject.toml` `b83494a2…85bc`,
  `uv.lock` `500bf4bf…23bd` and `.gitignore` `e8843ab0…f801` (both unchanged
  since the first pass). Since the last verified notebook (`ba45158d`, at
  `ff75463`): the settings code cell was re-created (`89db06db` to `b00dfd00`,
  same `SETTINGS` literal), the imports cell gained the isort headings, two
  `arun` cells were added, and Markdown changed; every step's code cell is
  unchanged. No change to `src/` or `.github/` against `main`.
- Tests: `tests/examples/test_walkthrough.py` SHA-256 `04be4741…608e` (528
  lines), uncommitted Tester change on top of `f6a2d03`;
  `tests/examples/__init__.py` unchanged.
- Environment: macOS arm64, `.venv` Python 3.13.9, uv 0.13.8; ipykernel 7.4.0,
  nbclient 0.11.0, nbformat 5.11.1, typer 0.29.2 from `uv.lock`. uv, prek and
  `just` ran outside the agent sandbox, which blocks `~/.cache/uv`; pytest,
  Ruff, ty and interrogate on their own ran inside it. Python 3.14 and the Linux
  CI runners were not available here.
- Reason: REVERIFY in recovery frame 1
  (`User added per-step option sections, multi-step and full runs to the notebook, and a command-line script.`),
  after Developer's `FORWARD` from `DEVELOPING` with the plan `COMPLETE`. The
  scope and design changed, so the whole acceptance set is reconciled. Tester is
  a rerun state on this frame (`RerunThrough: REVIEWING_IMPLEMENTATION`) and
  owns no frame; no Tester assignment was suspended.
- Session: a Tester chat opened with this invocation; it holds no Developer
  authoring history. The client gives no session metadata to certify this.
- Project references loaded: `NONE` (no `.standards/project-references/`).
  Shipped reference loaded: `references/llm-api-testing.md` (the walkthrough
  calls provider APIs through pydelity; every check here uses the stand-in).

## Acceptance Evidence

| AC / technical criterion                                                                   | Tests or checks                                                                            | Disposition and evidence                                                                                                                                                                                                                                                                                                                                                                       |
| ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AC-001`                                                                                   | S2, S3; inspection of cells 10 to 30                                                       | **Verified** on `fda4dfe0`: S2 and S3 passed. One section per step in pipeline order, each calling its async function and printing a summary. The step cells are the ones verified at `ba45158d`, V-1 fix included.                                                                                                                                                                            |
| `AC-002`                                                                                   | S2; inspection of cells 1 to 9                                                             | **Verified**: install, `ANTHROPIC_API_KEY=[API_KEY]`, the committed public-domain PDF, how to change `PDF`, and `aestimate` with `SETTINGS` before `asurvey`. The `arun` calls reuse the walk and send nothing (S3's request log), so the estimate covers what the notebook spends.                                                                                                            |
| `AC-003`                                                                                   | S3 `test_notebook_runs_every_step_against_the_stand_in`                                    | **Verified** on `fda4dfe0`: every cell, the two `arun` cells included, ran without an error in a kernel against the stand-in.                                                                                                                                                                                                                                                                  |
| `AC-003`, `AC-006` / design: fails on a raising cell, a timeout or a different request log | Controlled failures K1 to K5 (first pass)                                                  | **Verified**, reused: S3's test code is unchanged, and K1 to K5 altered scratch copies of the notebook rather than relying on its content.                                                                                                                                                                                                                                                     |
| `AC-004`                                                                                   | S1 `test_committed_notebook_is_valid_and_holds_no_outputs`; K6 (first pass)                | **Verified** on `fda4dfe0`: S1 passed. K6 reused (test unchanged).                                                                                                                                                                                                                                                                                                                             |
| `AC-005`                                                                                   | `rg` search; `detect-secrets` and `detect-private-key` in `prek run --all-files`           | **Verified** on `fda4dfe0`: keys appear only as `[API_KEY]` and variable names in Markdown; no process reference, key-like string, `os.environ`, `getenv`, `input(` or `getpass`; both hooks passed.                                                                                                                                                                                           |
| `AC-006`                                                                                   | S3 collected by `just test` (557 passed); `.github/` unchanged                             | **Verified**: `just test` ran S3 on `fda4dfe0`; CI's "Lint and test" runs `just test`, and its workflow is unchanged.                                                                                                                                                                                                                                                                          |
| `AC-007`                                                                                   | `git diff main -- pyproject.toml`; `uv lock --check`                                       | **Verified**: three `==` pins in `dev` only, plus the `[tool.ty.src]` table; `[project] dependencies` unchanged; lock check resolved 124 packages. The script needs only typer, a runtime dependency already.                                                                                                                                                                                  |
| `AC-008`, `AC-009`, `AC-010`, `AC-011`, `AC-012`, `AC-014`, `AC-021`                       | Later role                                                                                 | **PENDING** Documenter: `releases.md`, README and docs-site changes (the notebook and now the script) with their checks, then final review.                                                                                                                                                                                                                                                    |
| `AC-013`                                                                                   | `prek run --all-files`, `just lint`, `just test`, `just build`, smoke test                 | **Verified** on `f6a2d03` plus the updated test: all five exited 0 (see Execution Evidence).                                                                                                                                                                                                                                                                                                   |
| `AC-013` / design: no new recipe, workflow step, marker or setting; xdist and randomly     | Inspection; `just test`                                                                    | **Verified**: the tests add no recipe, workflow step, marker or pytest setting; they passed under `--numprocesses auto` and random order; `git status` afterwards showed only the test file and this report.                                                                                                                                                                                   |
| `AC-015`, `AC-027`                                                                         | Later role and the user                                                                    | **PENDING** the user's live runs of the notebook (`AC-015`) and the script (`AC-027`) during Documenting, recorded by Documenter in the documentation record and verified by final review.                                                                                                                                                                                                     |
| `AC-017`                                                                                   | Inspection of cells 31 and 32; scratch run D1; S2, S3                                      | **Verified**: `arun(PDF, document_only=True, pause=False)` with no `translate_to`, after projection. D1 printed `Run status: completed`, then `survey`, `extraction`, `page_breaks` and `assembly`, each `reused`, and no later step. The Markdown names how to stop after translation, the domain schema, or each earlier step.                                                               |
| `AC-018`                                                                                   | Inspection of cells 33 and 34; scratch run D1; S2, S3                                      | **Verified**: `arun(PDF, **SETTINGS)` with `pause=False` and no `max_cost`, `allow_over_max_cost` or `config`. D1 printed `Run status: completed` with all seven steps `reused`, the document (`translated into fr`), the domain (14 objects) and the `run.json` and `report.html` paths.                                                                                                      |
| `AC-017`, `AC-018` / design: both `arun` calls send no request                             | S3                                                                                         | **Verified**: S3's request log stayed one upload and 10 model requests with both `arun` cells run.                                                                                                                                                                                                                                                                                             |
| `AC-019`                                                                                   | S4 `test_notebook_options_are_accepted_by_pydelity`; controlled failures O1 to O10         | **Verified**: S4 passed on `fda4dfe0` (7 parts in pipeline order, every example call accepted). O1 to O10 show it fails on a misspelled or invalid setting, another step's function, a rejected argument, unpacked settings, a non-literal value, a missing or empty part, and a function pydelity drops. It runs under `just test` and sends no request.                                      |
| `AC-020`                                                                                   | S6, S7 `test_script_runs_every_step_against_the_stand_in`; controlled failures R1 to R6    | **Verified**: both rows passed under `just test`; R1 to R6 show the test fails on a non-zero exit, extra requests, a call that prints nothing, an ignored PDF argument and a timeout. The subprocess inherits the stand-in's base URLs and placeholder keys.                                                                                                                                   |
| `AC-022`                                                                                   | S5 `test_script_makes_the_notebook_calls_with_the_same_settings`; P1 to P5; S7; inspection | **Verified** on `f04e5465`: S5 passed (same 11 calls, keywords and `SETTINGS`); P1 to P5 show it fails on a changed keyword, changed settings, swapped or missing calls, and a notebook-only change. S7 ran the script on a PDF given on the command line. The output carries the estimate and the closing cost table; the docstring says how to run it, which key and how to use another PDF. |
| `AC-023`                                                                                   | S6                                                                                         | **Verified**: the committed script, with no argument and only the stand-in's environment, exited 0, printed output under all 11 headings and sent one walk's requests.                                                                                                                                                                                                                         |
| `AC-024`                                                                                   | `rg` search; the two hooks named for `AC-005`; `-h` run                                    | **Verified** on `f04e5465`: no credential or process reference; it reads no key itself; typer's `pretty_exceptions_show_locals` is off, so tracebacks hide local variables; both hooks passed. `-h` shows the usage, the summary and the `pdf` argument with no path.                                                                                                                          |
| `AC-025`                                                                                   | Scratch coverage read C1; inspection; S4                                                   | **Verified**: each of the seven step sections ends with one `<details>` Markdown cell with a `<summary>` naming the step, right after the step's code cell and before the next heading. C1: every field of each step's `advanced` settings has an example, plus `model`, `verify` and the step's own settings; every default and range stated matches `schemas.py`.                            |
| `AC-026`                                                                                   | Inspection                                                                                 | **Verified**: the module docstring says `walkthrough.ipynb` explains each step and shows the other options each step takes.                                                                                                                                                                                                                                                                    |
| `AC-028`                                                                                   | `just lint`; `ruff --show-files`, `ty -vv`, `interrogate -vv`; Ruff stdin negative L1      | **Verified**: `lint-python` and the four hooks name `examples`; Ruff, ty and interrogate (100%) read `walkthrough.py`; no per-file ignore reaches `examples/` and the files hold no suppression comment; `just lint` exited 0 and changed nothing. L1: a planted unused import is reported.                                                                                                    |
| `AC-030`                                                                                   | Same run; ty `-vv`; L1                                                                     | **Verified**: Ruff reads the notebook's code cells and changed nothing; ty logs the notebook as excluded by `src.exclude`; interrogate reads `.py` files only. L1: a planted unused import in a code cell is reported.                                                                                                                                                                         |
| `AC-028`, `AC-030` / design: hooks cover the same folders and types                        | `.pre-commit-config.yaml` diff; `prek run --all-files`                                     | **Verified**: `ruff-check` and `ruff-format` take `types_or: [jupyter, python]` and `examples`; `ty` and `interrogate` add `examples`; every code hook passed.                                                                                                                                                                                                                                 |

Retired `AC-016` and `AC-029` are not current obligations; their content lives
on in `AC-025` and `AC-030` above.

## Scenario Budget

| Source file                             | Reused coverage                           | Active-change allocations                                                                                                                                                         | User additions |
| --------------------------------------- | ----------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- |
| `examples/walkthrough.ipynb`            | NONE                                      | 5 of 5: S1 committed file valid with no outputs; S2 call order (expectation updated for `arun`, same scenario); S3 run against the stand-in; S4 options check; S5 parity (shared) | NONE           |
| `examples/walkthrough.py`               | NONE                                      | 3 of 5: S5 parity (shared with the notebook); S6 run with no argument; S7 run on a PDF given on the command line (a parameter row)                                                | NONE           |
| `pyproject.toml`, `uv.lock` (dev group) | Existing suite runs with the new packages | 1 of 5: S3 (needs ipykernel and nbclient). `[tool.ty.src]`: inspection and tool runs only                                                                                         | NONE           |
| `justfile`, `.pre-commit-config.yaml`   | NONE                                      | 0; inspection and tool runs only                                                                                                                                                  | NONE           |
| `.gitignore`                            | NONE                                      | 0; inspection only                                                                                                                                                                | NONE           |

The notebook's allowance is used up. The `arun` cells' printed outcome
(`AC-017`, `AC-018`) is established by scratch run D1 and inspection, not by a
committed assertion; S3 still runs both cells and checks that they print and
send no request. The controlled failures (K1 to K6, O1 to O10, P1 to P5, R1 to
R6, L1) and runs D1 and C1 are scratch evidence, not committed scenarios.

## Execution Evidence

From the repository root on `f6a2d03` plus the uncommitted test change, on
2026-12-11.

- `.venv/bin/python -m pytest tests/examples -p no:randomly -p no:cacheprovider -q`
  (sandboxed): before the test change, 2 passed and 1 failed (S2,
  `'arun' != 'load'`, the expected failure). After it, 7 passed in 11.2 s: S1 to
  S5, S6 (the script with no argument) and S7 (the script given a PDF).
- Scratch module `test_controlled_failures.py` in the Tester session's
  scratchpad (not committed, no paid request), run with
  `.venv/bin/python -m pytest -p tests.conftest -p no:randomly -p no:cacheprovider -c pyproject.toml --rootdir . <scratch>/test_controlled_failures.py -q -s`:
  23 passed. Each case points the test module's `_NOTEBOOK` or `_SCRIPT` at an
  altered copy and expects the test to fail:
  - O1 to O7, S4 on notebook copies: `efort` (`not a setting pydelity knows`),
    `pages="0"` (`pages are numbered from 1`), `effort: "extreme"`, `aextract`
    in assembly's part, `pdf="x.pdf"` beside `PDF` (`multiple values`),
    `**SETTINGS` (`unpacks a mapping`), `verify=VERIFY` (`malformed node`). O8
    the translation part removed (part list differs); O9 an empty part
    (`show no call`); O10 `pydelity.aproject` deleted (`AttributeError`).
  - S2 on a copy without the second `arun`: fails.
  - P1 to P4, S5 on script copies: `pause=True` in the first `arun`,
    `"translate_to": "de"`, `aproject` in place of `atranslate`, the
    `averify_breaks` call removed. P5 a notebook copy with `pages="1"` added to
    `aextract`. Each fails.
  - R1 to R6, S6 or S7 on script copies in a scratch layout with the PDF: a
    `RuntimeError` after the survey (exit 1); `translate_to="de"` on the first
    `arun` (exit 0, 2 extra model requests, request-log assertion); the
    page-break printing removed (an empty section); the argument ignored (no
    `pydelity-output/another/`); `output_folder=` on the second `arun` (exit 1,
    unknown setting); `_SCRIPT_TIMEOUT_SECONDS = 0.5` (`TimeoutExpired`).
  - D1: the committed notebook run as S3 runs it, then the committed script. The
    `arun` cells printed `Run status: completed`; the first listed `survey`,
    `extraction`, `page_breaks`, `assembly` `reused`; the second all seven steps
    `reused`, 31 units translated into `fr`, 14 domain objects, and the
    `run.json` and `report.html` paths; both `This run cost: $0.0000`. 11
    requests in all. `run.json` status `completed` with seven steps. The script
    exited 0 with the 11 headings from `Estimate the cost` to
    `What the walkthrough cost` and the same `arun` output.
- C1, a scratch read of the committed notebook against
  `pydelity.config.schemas`: for each options part, the settings its examples
  pass, top level and under `advanced.<step>`, against the step config's fields
  (none missing), and the defaults and bounds of `check_retries`, concurrency,
  `request_timeout_seconds`, `max_output_tokens`, `neighbor_pages`, `effort` and
  `keep_page_furniture` against the text (all match).
- `rg -i` over both files for `AC-[0-9]`, `DEV-[0-9]`, `V-1`, `cycle`,
  `KGForEd`, `sk-ant`, `sk-` with eight key characters, `step [0-9]`,
  `standards`, `stand-in`, `mock`, British spellings, `noqa`, `type: ignore`,
  `ty: ignore`, `assert`, `argparse`, `os.environ`, `getenv`, `getpass` and
  `input(`: no matches.
- From `$TMPDIR`: `walkthrough.py -h` exited 0 with
  `Usage: walkthrough.py [OPTIONS] [pdf]`, the summary line, the `pdf` argument
  with no path, and `--help -h` as the only option.
- Lint coverage: `ruff check --show-files examples` lists the notebook and the
  script; `ty check examples -vv` logs the notebook as excluded by `src.exclude`
  and checks the script; `interrogate -vv examples` covers `walkthrough.py` at
  100%. L1: an unused import planted in a stdin copy of each file, checked with
  `--stdin-filename examples/walkthrough.py` and `examples/walkthrough.ipynb`,
  gave 2 findings each.
- Outside the sandbox:
  - `uv run --locked prek run --all-files`: every hook passed, `ruff check`,
    `ruff format`, `ty`, `interrogate`, `detect-secrets`, `detect-private-key`
    and `zizmor` included, except Prettier on this report's interim edit, which
    it rewrapped. This report was then rewritten and formatted.
  - `uv run --locked just lint`: exit 0; Ruff all passed and 152 files left
    unchanged, ty passed, interrogate 100%, zizmor no findings. `git status`
    afterwards: only this report and the test file.
  - `uv run --locked just test`: exit 0; 557 passed (seed 3878434531), doctests
    84 passed and 1 skipped, coverage 95%; `coverage_badge.svg` unchanged.
  - `uv run --locked just build`: exit 0, `twine check` passed for the wheel and
    the sdist; neither holds an `examples/` file.
  - `.venv/bin/python scripts/smoke_installed_wheel.py`: 13 of 13 checks passed.
  - `uv lock --check`: resolved 124 packages.
- Reused from earlier passes, with reasons: K1 to K6 (S1's and S3's test code is
  unchanged, and each altered a scratch copy); the V-1 reproducer R1 of the
  previous pass (every step cell is unchanged since `ba45158d`).
- Superseded: every result on `ba45158d` and `ff75463` for S1 to S3, the hooks,
  the `rg` search and the repository checks, rerun above.
- Not run: Python 3.14 and Linux (CI only); how notebook viewers draw the
  `<details>` parts (nothing here renders Markdown). The script's doctest
  examples in `_require` and `_usd` are not collected, since `just test` runs
  doctests on `src/` only; no AC asks for them.
- Developer self-checks in the plan were read as claims, not reused as evidence.

## Open Findings and Dependencies

- No open defect. V-1 stays resolved: the step cells are unchanged since the
  fix.
- Later-role dependencies: `AC-008` to `AC-012`, `AC-014` and `AC-021`
  (Documenter, then final review); `AC-015` and `AC-027` (the user's live runs
  of the notebook and the script, recorded by Documenter, verified by final
  review).
- No uncovered obligation or blocking user question.

## Resume or Handoff

Full verification is complete for recovery frame 1's Tester rerun. Handed off to
Reviewer for an `IMPLEMENTATION` review, the frame's `RerunThrough`. Reviewer
can rebuild the assessment from the scope, design, plan, this report and commits
`dd98130` to `f6a2d03`, plus the Tester change to
`tests/examples/test_walkthrough.py` (uncommitted unless the user commits it).
The new checks are S4 (options), S5 (parity) and S6 and S7 (the script run).
Acceptance still pending downstream: `AC-008` to `AC-012`, `AC-014` and `AC-021`
(Documenter), `AC-015` and `AC-027` (the user's live runs after this review,
recorded by Documenter).

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`:
`Notebook display cells crash on valid pydelity output: an outline heading with no text or no unit, and an empty section heading path.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`d8fee1d; examples/walkthrough.ipynb 0fab2ea5; tests/examples/test_walkthrough.py 245591bf (uncommitted)`
`Next Action`:
`Reconcile the corrected notebook (REVERIFY): rerun the V-1 reproduction and S1 to S3, recheck AC-001, AC-002, AC-004 and AC-005 on the new content, then run prek --all-files, just lint, just test, just build and the smoke test for AC-013 before the full gate.`

History: that frame was popped on 2026-12-10, and this assignment was restored
and completed on `ff75463`. The current frame 1 suspended no Tester assignment.
