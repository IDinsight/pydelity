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
  `BROWNFIELD`. Entered on a `FORWARD` handoff from `TESTING`; recovery and
  outstanding obligations inactive.
- Scope:
  `.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`,
  current set `AC-001` to `AC-015`, no retired IDs. Design:
  `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`.
  Context: `.standards/CONTEXT.md`. Both unchanged since commit `aaaf779`.
- Plan:
  `.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment: NONE`, DEV-001 and
  DEV-002 `DONE`). Verification report:
  `.standards/docs/verification/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  (`COMPLETE`, `FULL`, target `NONE`).
- Range: `main` (merge base `79d09b1`) to `tz6/examples` at `94f34c2`, clean
  tree. Project changes in the range: `examples/walkthrough.ipynb` (new, SHA-256
  `ba45158d…506c1`), `tests/examples/__init__.py` (empty),
  `tests/examples/test_walkthrough.py` (SHA-256 `245591bf…18d3eb`),
  `pyproject.toml` (`3c9ec936…8a7f`, three `dev` pins), `uv.lock`
  (`500bf4bf…23bd`), `.gitignore` (`e8843ab0…f801`, `.ipynb_checkpoints/`). All
  hashes equal the plan's and the verification report's. The rest of the range
  is the STANDARDS installation, skills and cycle records, excluded as workflow
  tooling. `ff75463..94f34c2` changes only `.standards/STATE.md` and the
  verification report, so Tester's evidence was taken on the same project
  content.
- Affected unchanged boundaries inspected: the public API in
  `src/pydelity/api.py` (signatures and return types of `aestimate` and the
  seven step functions, `load`), the models each display cell reads
  (`surveying/schemas.py` `Profile`, `Label`, `PageNumberingRange`;
  `extracting/schemas.py` `Item`, `FieldContent`, `Table`;
  `verifying/schemas.py` `BreakFile`, `BreakVerdict`, `ContinuingPiece`;
  `assembling/schemas.py` `DocumentFile`, `Unit`, `Text`, `Outline`,
  `OutlineNode`, `TranslationRecord`; `proposing/schemas.py` `SchemaNotesFile`,
  `SectionNote`; `projecting/schemas.py` `DomainFile`, `DomainObject`,
  `Citation`; `costs/schemas.py` `CostEstimate`, `StepEstimate`, `LedgerEntry`;
  `pipeline/schemas.py` `RunResult`), `pipeline/runner.py` `run_estimate`, the
  `pause` and `max_cost` settings in `config/schemas.py`, `tests/conftest.py`
  (`_no_provider_access`, `mock_providers`, `pdf_path`),
  `tests/fixtures/mock_providers.py` `environment()`,
  `tests/fixtures/pdfs/SOURCES.md`, the `justfile` test recipe and
  `.github/workflows/ci.yml`.
- Environment: macOS arm64, `.venv` Python 3.13, ipykernel 7.4.0, nbclient
  0.11.0, nbformat 5.11.1 from `uv.lock`.
- Project references loaded: `NONE` (no `.standards/project-references/`).
- Excluded: `AC-008` to `AC-012` and `AC-014` (Documenter's docs work, not
  started), `AC-015` (the user's live run, which follows this review).
- Session: this chat was opened with the Reviewer invocation and holds no
  scoping, design, context, implementation, test or documentation authoring
  history. The client gives no metadata to certify that. This review ran on
  Claude Opus 5.5; the records do not say which models produced the work, so
  whether a different model reviewed it is unknown.

## Contract and Evidence Assessment

| Obligation / criterion                                                                                | Assessed evidence                                                                                                 | Current disposition                                                                                                                                                                                                                                                                                                                                        |
| ----------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AC-001`                                                                                              | Cell-by-cell read; model and API inspection; Tester S2, S3, R1; Reviewer run of S1 to S3                          | Supported. One section per step in pipeline order, each calling its async function and printing a summary. Every attribute the cells read exists with the type the cell assumes; the nullable ones (`text`, `field`, `table`, `prompt`, `value`, `cost_usd`, `expected_usd`, `translation`, `path`, `reason`) are guarded. The V-1 cases are handled (R1). |
| `AC-001` / design: async calls in order, each section displays its result                             | S2 call-order test; S3 `silent` assertion                                                                         | Supported. No sync step function is called.                                                                                                                                                                                                                                                                                                                |
| `AC-002`                                                                                              | Cells 1, 4 to 9                                                                                                   | Supported. Install, `ANTHROPIC_API_KEY=[API_KEY]`, the committed PDF (public domain per `SOURCES.md`, 17 U.S.C. § 105), how to change `PDF`, and `aestimate` before `asurvey`.                                                                                                                                                                             |
| `AC-002` / design: `aestimate` first with the same settings, covering every step                      | Cell 9; `run_estimate` docstring; `pause` setting                                                                 | Supported. `SETTINGS` (`pause=False`, `translate_to="fr"`) is passed unchanged everywhere; the Markdown's account of how `pause` limits the estimate matches `run_estimate`.                                                                                                                                                                               |
| `AC-003`                                                                                              | S3 (Tester and Reviewer runs)                                                                                     | Supported. The committed file runs unchanged in a kernel against the stand-in.                                                                                                                                                                                                                                                                             |
| `AC-003`, `AC-006` / design: kernel on the test interpreter; one walk's requests; fails on error, log | S3 code read; Tester K1 to K5; Reviewer controlled failures C1, C2                                                | Supported. The kernelspec runs `sys.executable`; `allow_errors=False`; per-cell and startup timeouts; exact request-log assertion. C1 and C2 confirm a raising cell and extra requests fail the test.                                                                                                                                                      |
| `AC-004`                                                                                              | S1; Reviewer read with nbformat                                                                                   | Supported. nbformat 4.5, valid, 12 code cells with no outputs and null counts, empty cell metadata, notebook metadata only `kernelspec` and `language_info.name`.                                                                                                                                                                                          |
| `AC-005`                                                                                              | Reviewer `rg`; `detect-secrets`, `detect-private-key` in `prek run --all-files`                                   | Supported. Keys appear only as `[API_KEY]` and variable names in Markdown; no code reads, prints or stores a key; no process references; no `.secrets.baseline` entry for the notebook.                                                                                                                                                                    |
| `AC-006`                                                                                              | `pyproject.toml` `testpaths = ["tests"]`; `justfile` `test`; `ci.yml` "Lint and test" jobs; S3 in `just test` run | Supported. `_no_provider_access` and `mock_providers` replace both keys and base URLs before the kernel starts, and the kernel inherits that environment.                                                                                                                                                                                                  |
| `AC-007`                                                                                              | `git diff main -- pyproject.toml`; `uv lock --check`                                                              | Supported. Three `==` pins in `dev`, in alphabetical order; `[project] dependencies` unchanged.                                                                                                                                                                                                                                                            |
| `AC-008`, `AC-009`, `AC-010`, `AC-011`, `AC-012`, `AC-014`                                            | Design Decisions 5 and 6                                                                                          | Permitted later dependency: Documenter changes `releases.md`, the README and the docs site with their checks; final review verifies them.                                                                                                                                                                                                                  |
| `AC-013`                                                                                              | Reviewer runs of hooks, `just lint`, `just test`, `just build`, smoke test                                        | Supported on macOS, Python 3.13 (see Checks). Linux and Python 3.14 run in CI only.                                                                                                                                                                                                                                                                        |
| `AC-013` / design: no new recipe, workflow step, marker or setting; xdist, randomly; nothing left     | `git diff main` of `justfile`, `.github/`, `pyproject.toml`; `git status` after runs                              | Supported. S3 passed in `just test` under xdist and random order; tree clean afterwards.                                                                                                                                                                                                                                                                   |
| `AC-015`                                                                                              | Design `AC-015` coverage                                                                                          | Permitted later dependency: the user's live run after this review, recorded by Documenter in the documentation record, verified by final review. The code it runs is assessed above; no crash path on valid output was found beyond V-1, which is fixed.                                                                                                   |

Developer self-checks in the plan and Tester's results were read as claims and
rechecked where this table says so. Tester's formal evidence for `AC-001` to
`AC-007` and `AC-013` stands; Reviewer runs are diagnostics.

## Checks and Results

All from the repository root on `tz6/examples` at `94f34c2`, clean tree,
2026-12-10.

- `node .standards/bin/check.mjs`: "STANDARDS check passed."
- `shasum -a 256` of the six project files: equal to the recorded identities.
- `.venv/bin/python -m pytest tests/examples -p no:cacheprovider -q` (sandboxed,
  random order on): 3 passed.
- Controlled failures, a scratch file in the Reviewer session's scratch folder
  (not committed, no paid request), run with
  `.venv/bin/python -m pytest -p tests.conftest -p no:randomly -p no:cacheprovider -c pyproject.toml --rootdir . <scratch>/test_controlled_failures.py`.
  Each case writes an altered copy of the notebook, points the committed S3
  function at it and expects it to fail: C1 appends `raise ValueError` to the
  projection code cell, and S3 raises `CellExecutionError`; C2 adds
  `overwrite=True` to the extraction call, and S3 fails its request-log
  assertion. 2 passed. A first attempt matched a Markdown cell instead of the
  code cell and did not alter the run; that scratch bug was fixed and the run
  above is the corrected one.
- Outside the agent sandbox, which blocks `~/.cache/uv`:
  - `uv run --locked just lint`: exit 0 (Ruff, ty, interrogate, zizmor with no
    findings).
  - `uv run --locked just test`: exit 0; 553 passed, 84 doctests passed and 1
    skipped, coverage 95%.
  - `uv run --locked prek run --all-files`: exit 0, 18 hooks passed.
  - `uv run --locked just build`: exit 0; `twine check --strict` passed for the
    wheel and sdist; neither holds an `.ipynb` file.
  - `.venv/bin/python scripts/smoke_installed_wheel.py`: exit 0, 13 of 13.
  - `uv lock --check`: resolved 124 packages.
  - `git status --short` afterwards: clean.
- `rg -i` over the notebook for process references (`AC-`, `DEV-`, `V-1`,
  `cycle`, `standards`, `stand-in`, `mock`, `step N`), key patterns (`sk-ant`,
  `sk-` with eight key characters), key access (`os.environ`, `getenv`,
  `input(`, `getpass`) and British spellings: no matches. `rg` of the notebook
  and `tests/examples` for `standards`, `.claude` and `.agents`: no matches.
- Not run: Linux and Python 3.14 (CI only); the branch has no upstream, so no CI
  run exists yet. `gh run list` could not reach GitHub from this machine.

## Findings

**No material findings.**

## Questions, Limitations, and Later Dependencies

- Linux and Python 3.14 were not run here. Not material for this gate: the
  notebook and its test use no platform-specific code, the lock holds cp313 and
  cp314 wheels for Linux, macOS and Windows for the new compiled dependencies
  (plan, DEV-001), and CI's "Lint and test" jobs run `just test` on both
  versions when the branch is pushed, before it can merge.
- For the user's live run (`AC-015`): on a one-page PDF the page-break cell
  prints nothing, because such a PDF has no breaks. The cell still finishes
  without an error. Not a defect; a PDF with two or more pages shows every
  step's output.
- Permitted later dependencies:
  - `AC-008`, `AC-009`, `AC-010`, `AC-011`, `AC-012`, `AC-014`: owner
    Documenter; required evidence is the changed `releases.md`, README and docs
    pages with their sources and passing hooks, `just lint` and
    `just docs-build`, assessed by final review.
  - `AC-015`: owner the user, with Documenter keeping the record; required
    evidence is the record naming the PDFs, provider and model, each run's
    outcome and cost, with no outputs committed, assessed by final review.
- No blocking user question.

## Progress and Conclusion

- Inspection of every project change in the range, the affected API and models,
  the test harness and its fixtures is complete; every current AC has a
  disposition.
- The implementation review gate passes. The notebook and its test do what the
  scope and design ask, the formal evidence supports the claims, and the
  repository checks pass. The open items are the docs work and the user's live
  run, which belong to later phases.
- Next: Documenter, under `FULL_DELIVERABLE`. The user may now make the live run
  (`AC-015`), which Documenter records.
