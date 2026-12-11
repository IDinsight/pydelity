<!-- STANDARDS
Artifact: REVIEW
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb`
`ReviewKind`: `IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entered on a `FORWARD` handoff from `TESTING` as the last rerun
  of recovery frame 1
  (`User added per-step option sections, multi-step and full runs to the notebook, and a command-line script.`;
  owner `SCOPING`, `ResumeAt` `DOCUMENTING`, `RerunThrough`
  `REVIEWING_IMPLEMENTATION`). Reviewer is a rerun state on this frame and does
  not own it. Outstanding obligations inactive, `BlockedOn` `NONE`.
- Scope:
  `.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (SHA-256 `f5298820…`, last changed at `531f0ac`). Current IDs: `AC-001` to
  `AC-015`, `AC-017` to `AC-028` and `AC-030`. Retired: `AC-016` (replaced by
  `AC-025`) and `AC-029` (replaced by `AC-030`), historical only. Design:
  `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`7964a250…`, `0436cfb`, decisions 1 to 14). Context: `.standards/CONTEXT.md`
  (`55a584d8…`, `051dcaa`, unchanged this cycle).
- Plan:
  `.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`66459e40…`, `f6a2d03`): `COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment: NONE`, DEV-001 to DEV-006 `DONE`. Verification report:
  `.standards/docs/verification/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`ce484165…`, `e0911b2`): `COMPLETE`, `REVERIFY`, `FULL`, target `NONE`. The
  full Developer and Tester gates hold for the current content (Full
  Verification Boundary).
- Range: `main` (merge base `79d09b1`) to `tz6/examples` at `e0911b2`, clean
  tree apart from this report. Project changes in the range, SHA-256:
  `examples/walkthrough.ipynb` `fda4dfe0…2f3d` (37 cells, 14 code, 7 options
  parts), `examples/walkthrough.py` `f04e5465…f2b7`,
  `tests/examples/test_walkthrough.py` `04be4741…608e`,
  `tests/examples/__init__.py` (empty), `justfile` `4ecf53a2…939a`,
  `.pre-commit-config.yaml` `5a8f9c24…20ba`, `pyproject.toml` `b83494a2…85bc`,
  `uv.lock` `500bf4bf…23bd`, `.gitignore` `e8843ab0…f801`. Each equals the
  plan's latest evidence and the verification report. The test file Tester
  recorded as uncommitted is committed at `e0911b2` with the same hash. The rest
  of the range is the STANDARDS installation, skills and cycle records, excluded
  as workflow tooling. No change to `src/` or `.github/`.
- Affected unchanged boundaries inspected: `src/pydelity/api.py` (return types
  of `aestimate`, the seven step functions, `arun` and `load`; `aassemble`'s
  `None` case), `src/pydelity/config/schemas.py` (every step config's fields,
  defaults, bounds and docstrings; `languages`, `plain_text`, `schema`,
  `translate_to`, `document_only`, `pause`; the default output folder
  `Path("pydelity-output").absolute() / pdf.stem`),
  `src/pydelity/surveying/survey.py` `_languages`,
  `src/pydelity/config/loading.py` `resolve_config` (no config file is read
  unless one is passed), `docs/src/content/docs/guides/reruns.md` (what each
  setting reruns), `src/pydelity/cli.py` (typer app settings), the Ruff and
  interrogate settings in `pyproject.toml`, `tests/conftest.py` fixtures and
  `tests/fixtures/mock_providers.py`.
- Environment: macOS arm64, `.venv` Python 3.13, ipykernel 7.4.0, nbclient
  0.11.0, nbformat 5.11.1, typer 0.29.2 from `uv.lock`.
- Project references loaded: `NONE` (no `.standards/project-references/`).
- User style `tony` (backwards compatibility): the changed files hold no
  aliases, fallbacks or compatibility code, and nothing in the contract asks for
  any.
- Excluded: `AC-008` to `AC-012`, `AC-014` and `AC-021` (Documenter's docs work,
  not started); `AC-015` and `AC-027` (the user's live runs, which follow this
  review).
- Session: this chat was opened with the Reviewer invocation and holds no
  scoping, design, context, implementation, test or documentation authoring
  history. The client gives no metadata to certify that. This review ran on
  Claude Opus 5.5; the records do not say which models produced the work, so
  whether a different model reviewed it is unknown.

## Contract and Evidence Assessment

| Obligation / criterion                                                              | Assessed evidence                                                                         | Current disposition                                                                                                                                                                                                                                                                                                                                                                                     |
| ----------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AC-001`                                                                            | Cell-by-cell read; Tester S2, S3; Reviewer run of `tests/examples`                        | Supported. One section per step in pipeline order, each calling its async function and printing a summary. Every step cell is unchanged since the V-1 fix that the earlier review assessed.                                                                                                                                                                                                             |
| `AC-002`                                                                            | Cells 0 to 9; Tester S3 request log                                                       | Supported. Install, `ANTHROPIC_API_KEY=[API_KEY]`, the committed public-domain PDF and how to change `PDF`, then `aestimate` with `SETTINGS` before `asurvey`. The `arun` calls reuse the walk and send nothing, so the estimate still covers what the notebook spends.                                                                                                                                 |
| `AC-003`, `AC-006`                                                                  | Tester S3 and K1 to K5 (S3's code unchanged); Reviewer run                                | Supported. The committed notebook runs unchanged in a kernel against the stand-in, the two `arun` cells included; extra requests or a raising cell fail the test.                                                                                                                                                                                                                                       |
| `AC-004`                                                                            | Tester S1; Reviewer read with `json`                                                      | Supported. nbformat 4.5, no outputs or execution counts, metadata only `kernelspec` and `language_info.name`.                                                                                                                                                                                                                                                                                           |
| `AC-005`, `AC-024`                                                                  | Reviewer `rg`; `detect-secrets` and `detect-private-key` in `prek run --all-files`        | Supported. No key, process reference or British spelling in either file; keys appear only as `[API_KEY]` and variable names; no code reads, prints or stores a key; no `.secrets.baseline` entry for either file. The script's typer app sets `pretty_exceptions_show_locals=False`, and a run on a missing PDF printed no locals panel.                                                                |
| `AC-007`                                                                            | `git diff main -- pyproject.toml`; `uv lock --check`                                      | Supported. The three `dev` pins as before, plus `[tool.ty.src]`; `[project] dependencies` unchanged; the script needs only typer, already a runtime dependency.                                                                                                                                                                                                                                         |
| `AC-008`, `AC-009`, `AC-010`, `AC-011`, `AC-012`, `AC-014`, `AC-021`                | Design decisions 5 and 6                                                                  | Permitted later dependency: Documenter changes `releases.md`, the README and the docs site with their checks; final review verifies them.                                                                                                                                                                                                                                                               |
| `AC-013`                                                                            | Reviewer runs of hooks, `just lint`, `just test`, `just build`, smoke test                | Supported on macOS, Python 3.13 (see Checks). Linux and Python 3.14 run in CI only.                                                                                                                                                                                                                                                                                                                     |
| `AC-013` / design: no new recipe, workflow step, marker or setting; xdist, randomly | `git diff main` of `justfile`, `.github/`, `pyproject.toml`; `git status` after runs      | Supported. The tests passed in `just test` under xdist and random order; nothing left in the tree, `coverage_badge.svg` unchanged.                                                                                                                                                                                                                                                                      |
| `AC-015`, `AC-027`                                                                  | Design coverage for both                                                                  | Permitted later dependency: the user's live runs of the notebook and the script, recorded by Documenter in the documentation record, verified by final review. The code they run is assessed here, with no crash path found on valid output.                                                                                                                                                            |
| `AC-017`                                                                            | Cells 31 and 32; Reviewer probe run; Tester D1                                            | Supported. `arun(PDF, document_only=True, pause=False)` with no `translate_to`. The probe printed `Run status: completed`, the survey through assembly `reused` and no later step, and the document's 31 units. The Markdown names how to stop after translation, the domain schema and each earlier step, matching `document_only`'s and `schema_only`'s docstrings.                                   |
| `AC-018`                                                                            | Cells 33 and 34; Reviewer probe run; Tester D1                                            | Supported. `arun(PDF, **SETTINGS)`, which has `pause=False` and no `max_cost`, `allow_over_max_cost` or `config`; pydelity reads no config file unless given one. The probe printed `completed`, all seven steps `reused`, the document translated into `fr`, 14 domain objects and the `run.json` and `report.html` paths.                                                                             |
| `AC-017`, `AC-018` / design: both `arun` calls send no request                      | Tester S3; Reviewer probe                                                                 | Supported. The notebook run stayed at 11 requests with both cells run.                                                                                                                                                                                                                                                                                                                                  |
| `AC-019`                                                                            | Tester S4 and O1 to O10; Reviewer probes on altered copies                                | Supported. Every one of the 42 `python` blocks in the options parts holds a `pydelity.` call, so none escapes the check. The probes made S4 fail on `concurrent_pages` 64 (out of range), `request_timeout_seconds` `"slow"` (wrong type) and `neighbour_pages` (unknown setting). It runs under `just test` and sends no request.                                                                      |
| `AC-020`, `AC-023`                                                                  | Tester S6, S7 and R1 to R6; Reviewer run and probe                                        | Supported. The committed script, with no argument and the stand-in's environment, exits 0, prints output under all 11 headings and sends one walk's requests; a PDF given on the command line is used. The test fails on a non-zero exit, extra requests, an empty section, an ignored argument and a timeout.                                                                                          |
| `AC-022`                                                                            | Script read; Tester S5 and P1 to P5; `-h` run                                             | Supported. One async `_walk` makes the notebook's 11 calls in order with the same keywords and an identical `SETTINGS` literal (S5); it prints the estimate, each step and the closing cost table; the default PDF is found from the script's folder; the docstring says how to run it, which key to set and how to use another PDF. The typer app matches design decision 14.                          |
| `AC-025`                                                                            | Read of all seven options parts against `schemas.py`, `survey.py` and `reruns.md`; S4; C1 | Supported. Each step section ends with one `<details>` Markdown cell after its code cell, calling only its step's function. Each covers the model, `effort`, `instructions`, the verifier, the step's own settings, and `check_retries`, concurrency, `request_timeout_seconds` and `max_output_tokens` where the step has them. Defaults, bounds and rerun claims match the code and the reruns guide. |
| `AC-026`                                                                            | Script docstring                                                                          | Supported. It says `walkthrough.ipynb` explains each step and shows the other options each step takes.                                                                                                                                                                                                                                                                                                  |
| `AC-028`                                                                            | `justfile`, hook and `pyproject.toml` diffs; Reviewer `just lint`; Tester L1              | Supported. `lint-python` and the four hooks pass `examples` to Ruff, ty and interrogate; no per-file ignore reaches `examples/`; the script holds no suppression comment. `just lint` exited 0 with ty and interrogate (100%) passing, and changed no file.                                                                                                                                             |
| `AC-030`                                                                            | Same run; `[tool.ty.src]`; Tester L1 and `ty -vv`                                         | Supported. Ruff checks and formats the notebook's code cells under the project configuration and changed nothing; `exclude = ["examples/*.ipynb"]` keeps ty off it; interrogate reads `.py` files only.                                                                                                                                                                                                 |
| `AC-028`, `AC-030` / design: hooks cover the same folders and types                 | `.pre-commit-config.yaml` diff; Reviewer `prek run --all-files`                           | Supported. `ruff-check` and `ruff-format` take `types_or: [jupyter, python]` and `examples`; `ty` and `interrogate` add `examples` and keep `types: [python]`; all 18 hooks passed.                                                                                                                                                                                                                     |

Developer self-checks and Tester's results were read as claims and rechecked
where this table says so. Tester's formal evidence for the supported rows
stands; Reviewer runs and probes are diagnostics.

## Checks and Results

All from the repository root on `tz6/examples` at `e0911b2`, tree clean apart
from this report, 2026-12-11.

- `node .standards/bin/check.mjs` at the start: 13 problems, all in this report,
  which was `COMPLETE` from before the scope revision and did not account for
  the new IDs. Reopened as `IN_PROGRESS` and rewritten here.
- `shasum -a 256` of the nine project files: equal to the recorded identities.
- `.venv/bin/python -m pytest tests/examples -p no:cacheprovider -q` (sandboxed,
  random order on): 7 passed.
- Reviewer probes, scratch modules in the Reviewer session's scratchpad (not
  committed, no paid request), run with
  `.venv/bin/python -m pytest -p tests.conftest -p no:randomly -p no:cacheprovider -c pyproject.toml --rootdir . <scratch module> -q -s`:
  - `test_reviewer_probes.py`: 4 passed. Every `python` block in the options
    parts (42) holds a `pydelity.` call. S4, pointed at altered notebook copies,
    failed on `concurrent_pages` 64 (`32 (got 64)`), `request_timeout_seconds`
    `"slow"` and `neighbour_pages` (`not a setting pydelity knows`). A first
    attempt replaced text in the raw JSON, where quotes are escaped, so it never
    altered the copy; it was rewritten to edit cell sources, and the run above
    is the corrected one.
  - `test_reviewer_arun_output.py`: 1 passed. The notebook run in a kernel
    against the stand-in, then the script from a fresh folder. Both `arun`
    sections printed what the AC-017 and AC-018 rows say, in the notebook and in
    the script; 11 requests for the notebook and 11 more for the script.
- From `$TMPDIR` with both keys unset and the base URLs pointed at a closed
  local port: `walkthrough.py -h` exit 0 with the usage, the summary line, the
  `pdf` argument and no path; `walkthrough.py missing.pdf` exit 1 with
  `ConfigError: 1 invalid setting: - pdf: no such file: missing.pdf`, no locals
  panel and no `pydelity-output/` written.
- `rg -i` over the notebook and the script for `AC-`, `DEV-`, `V-1`, `cycle`,
  `KGForEd`, key patterns, `step N`, `standards`, `stand-in`, `mock`, British
  spellings, suppression comments, `assert`, `argparse` and key access: no
  matches. `rg` of `tests/examples` for `standards`, `.claude` and `.agents`: no
  matches. No `.secrets.baseline` entry for either file.
- Outside the agent sandbox, which blocks `~/.cache/uv`
  (`Operation not permitted` from `uv run` inside it):
  - `uv run --locked just lint`: exit 0. Ruff all passed and 152 files left
    unchanged, ty passed, interrogate 100%, zizmor no findings.
  - `uv run --locked prek run --all-files`: exit 0, 18 hooks passed.
  - `uv run --locked just test`: exit 0; 557 passed (seed 1007973394), 84
    doctests passed and 1 skipped, coverage 95%.
  - `uv run --locked just build`: exit 0; `twine check` passed for the wheel and
    sdist; neither holds an `examples/` or `.ipynb` file.
  - `.venv/bin/python scripts/smoke_installed_wheel.py`: exit 0, 13 of 13.
  - `uv lock --check`: resolved 124 packages.
  - `git status --short` after each: only this report.
- Not run: Linux and Python 3.14 (CI only); how notebook viewers draw the
  `<details>` parts (nothing here renders Markdown).
- Superseded: every result in the earlier version of this report, taken at
  `94f34c2` on the notebook before the options parts, the one-call runs, the
  script and the lint changes.

## Findings

**No material findings.**

## Questions, Limitations, and Later Dependencies

- Linux and Python 3.14 were not run here. Not material for this gate: the
  notebook, the script and their tests use no platform-specific code, the lock
  holds wheels for the compiled dependencies on both versions and all three
  platforms (plan, DEV-001), and CI's "Lint and test" jobs run the hooks,
  `just lint` and `just test` on both versions before the branch can merge.
- `<details>` rendering was not checked. Not material: the scope asks that the
  part stays collapsed until expanded, which is how the HTML element behaves,
  and the Markdown never runs in any viewer.
- For the user's live runs (`AC-015`, `AC-027`):
  - Use PDFs with two or more pages. A one-page PDF has no page breaks, so the
    page-break cell and the script's page-break section print nothing, though
    they finish without an error.
  - `examples/pydelity-output/irs_form_1040a_1965_scan/` already holds results
    from the user's run on 2026-12-10 (ignored by git). A notebook run from
    `examples/` on that PDF reuses them and sends no new requests.
  - `AC-027` asks for a script run with no saved results for those PDFs, so run
    the script from a folder with no `pydelity-output/<PDF name>/` for them, not
    from `examples/` after the notebook ran there on the same PDF.
- Permitted later dependencies:
  - `AC-008`, `AC-009`, `AC-010`, `AC-011`, `AC-012`, `AC-014`, `AC-021`: owner
    Documenter; required evidence is the changed `releases.md`, README and docs
    pages, naming and linking the notebook and the script, with passing hooks,
    `just lint` and `just docs-build`, assessed by final review.
  - `AC-015`, `AC-027`: owner the user, with Documenter keeping the record;
    required evidence is the record naming the PDFs, provider and model, each
    run's outcome and cost, with no outputs committed, assessed by final review.
- No blocking user question.

## Progress and Conclusion

- Inspection of every project change in the range, the affected API, settings,
  test fixtures and lint configuration is complete. Every current AC has a
  disposition; retired `AC-016` and `AC-029` are history only.
- The implementation review gate passes. The notebook's options parts and
  one-call runs, the script, the new tests and the lint coverage do what the
  scope and design ask; the formal evidence supports the claims; the repository
  checks pass. The open items are the docs work and the user's live runs, which
  belong to Documenting.
- Recovery: this review is `RerunThrough` for frame 1, so the frame pops and the
  workflow resumes at `DOCUMENTING` under `FULL_DELIVERABLE`. The user may now
  make the live runs of the notebook and the script (`AC-015`, `AC-027`), which
  Documenter records.
