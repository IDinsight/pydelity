<!-- STANDARDS
Artifact: REVIEW
Cycle: step-5-domain-schema-20261203T231102Z-c1240117
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-5-domain-schema-20261203T231102Z-c1240117` `ReviewKind`:
`IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry for this pass: `Handoff.Kind: FORWARD` from `TESTING`.
  Recovery frame 1 is active (`From` `REVIEWING_FINAL`, `Owner` `SCOPING`,
  `FailureType` `SCOPING`, the user's rework of 2026-12-05 after the final
  review's pass at `7b63b8c`: coverage from `just test` and the final review's
  L13 and L14 doc fixes, `ResumeAt` `REVIEWING_FINAL`, `RerunThrough`
  `DOCUMENTING`). This review is a rerun on its route and does not own it. No
  outstanding obligations, `BlockedOn: NONE`, `BaselineReconciliation` and
  `PendingVerificationCadence` `NONE`.
- This pass's inputs, at `ad26278`, clean tree apart from this report. Since the
  last pass (`613d0a3`): `b24185b` (this report), `c27c3d0` (Documenter's docs,
  README and docstrings), `7b63b8c` (the handoff notes trimmed), `88dc0c9` and
  `2b74146` (final review, and the route to Scoper), `afa182f` (scope),
  `7ab43e3` and `934a8ba` (design), `4b5a33b` (DEV-014), `b0d3e40` (plan),
  `ad26278` (verification report). By SHA-256 (first 16 hex digits): scope
  `543729780c1c5b9e`, design `1cd25f4b54d2c0fd`, context `448c1eaa06ef8cf9`
  (unchanged), plan `96eaa3c0d0f0e52a` (`COMPLETE`, DEV-001 to DEV-014 `DONE`,
  cadence `AFTER_IMPLEMENTATION`, `Current Increment: NONE`), verification
  report `53e993a9050b301b` (`REVERIFY`, `COMPLETE`, `FULL`, target `NONE`).
  DEV-014's files: `justfile` `30cbcfe681615b70`, `.github/workflows/ci.yml`
  `00ca2c63f5809f26`, `pyproject.toml` `c698b7ffc055eed4`, `uv.lock`
  `a03a058ce589ed0f`, `scripts/write_coverage_badge.py` `ad351a816a8d443e`,
  `coverage_badge.svg` `df3129a6b5e02102`. Each matches the plan and the
  verification report.
- In `src/`, `c27c3d0` changed docstrings and comments only, in `api.py`,
  `assembling/schemas.py`, `config/schemas.py`, `costs/budget.py`,
  `proposing/schemas.py` and `review.py` (syntax trees compared with docstrings
  removed, below). No test or fixture changed. `ad26278` changed only `STATE.md`
  and the verification report against `b0d3e40`, so Tester's assessed source is
  the current source.
- The rework: `AC-075` to `AC-080` are new (scope section 12 and the docs
  bullets), with no ID retired. Current acceptance set: `AC-001` to `AC-011`,
  `AC-013` to `AC-019`, `AC-023`, `AC-025`, `AC-027` to `AC-031`, `AC-033`,
  `AC-034`, `AC-036` to `AC-040`, `AC-042` to `AC-065`, `AC-067` to `AC-080`.
  Retired, unchanged: `AC-012`, `AC-020`, `AC-021`, `AC-022`, `AC-024`,
  `AC-026`, `AC-032`, `AC-035`, `AC-041`, `AC-066`.
- Design read for this pass: decision 24, **Test coverage**, the `AC-075` to
  `AC-080` coverage and criteria, **Build Plan** step 6, the two risks about
  coverage and the seven rejected alternatives about it.
- Inspected in depth this pass: the `test` recipe in both modes;
  `[tool.coverage.*]` and the `dev` group; `uv.lock`'s diff;
  `scripts/write_coverage_badge.py`; `coverage_badge.svg`; `ci.yml`'s
  `lint-and-test`, `test-py314` and `gate`; the `clean` recipe and
  `.gitignore`'s coverage entries; `tests/pydelity/test_package.py`, the only
  test that starts a child Python; how `coverage` 7.17.3 measures child
  processes (`coverage/patch.py`, `a1_coverage.pth`) and names files
  (`files.abs_file` resolves symlinks with `os.path.realpath` on every system);
  a search of `src/` for platform branches; DEV-014's record; the verification
  report's rows and evidence for `AC-075` to `AC-080`.
- Not inspected line by line this pass: the docs Documenter changed in `c27c3d0`
  and `7b63b8c`, which the final review assessed and which Documenter revisits
  next on this frame's rerun.
- Earlier passes' inputs, kept for history: up to `ddccf51` (first build and the
  final review's [F-003](final-deliverable.md#F-003)), `1839201` (the user's
  rework of 2026-12-04, Q-1, Q-2, the final review's
  [F-004](final-deliverable.md#F-004), [F-005](final-deliverable.md#F-005) and
  its estimate note), `613d0a3` (this report's F-004 and L7). Their identities
  are in this report as committed at `b24185b`. Real-run folders read as
  evidence, with no model request: `pydelity-output/real-0.6.0/default/*` (11
  documents) and `pydelity-output/real-0.6.0/second/caps_english_hl_grade_3_fs`.
- Environment: macOS (Darwin 25.6.0), Python 3.13.9 in `.venv`, `coverage`
  7.17.3, `pytest-cov` 7.1.0, uv with Python 3.14.10 installed but no 3.14
  wheels cached.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- User style `tony`: DEV-014 removes `omit` outright and adds no alias, fallback
  or setting kept for older runs. Nothing to report under the style.
- Session: this conversation started as Reviewer and holds no authoring history
  of the artifacts under review. Reviewer model: Claude Opus 5.5. The models
  that wrote the artifacts are not recorded, so whether this one differs is
  unknown.

## Contract and Evidence Assessment

Tester's results are formal evidence. Developer self-checks are not counted.
Reviewer probes are diagnostics (**Checks and Results**). The rows for `AC-001`
to `AC-074` keep the last pass's reasoning: since `613d0a3`, `src/` changed only
in docstrings and comments and no test changed, and the suite and the docstring
examples pass again at `ad26278`. This pass added the rows `AC-075` to `AC-080`
and changed `AC-042`, `AC-043` and the Documenter rows.

| Obligation / criterion                         | Assessed evidence                                                                                                                                     | Current disposition                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| AC-001, AC-002, AC-003, AC-004                 | Verification report; earlier passes' inspection                                                                                                       | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-005, AC-006                                 | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-007, AC-008, AC-009                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-010                                         | Verification report (cover and box test); `evidence_pack`, `_box_line` inspected; probe 11                                                            | Supported. The pack lists every box of `containers` with its container, label and pages, nested boxes included, and still no plain versions, translations, places on the page or sources.                                                                                                                                                                                                                                                                    |
| AC-058                                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-011                                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-072                                         | Verification report; `_key_problems`, `check_keys`, `POSITION_KEY`, the "Keys" instructions inspected                                                 | Supported. `"position"` passes on any array of objects. Any other string, an empty list or a list holding a non-string fails once, and both messages name the two forms. A field list keeps the required-property rule.                                                                                                                                                                                                                                      |
| AC-073                                         | Verification report; `check_printed_keys`, `_printed_key_problems` inspected; probe 10                                                                | Supported. On proposals only, each listed key field, after `$ref`, fails for no `type`, a `null` type, a `null` in its enum, or neither `x-verbatim: true` nor an enum. Probe 10 finds the real runs' `sequence`, `row_number`, `slide_number` and description keys. The design's risk about enums of numbers stands as written.                                                                                                                             |
| AC-013, AC-014, AC-015, AC-016                 | Verification report; earlier passes                                                                                                                   | Supported. Limitation L1 (AC-016) unchanged.                                                                                                                                                                                                                                                                                                                                                                                                                 |
| AC-017, AC-018                                 | Verification report (ten checks in order, final failure kept)                                                                                         | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-019                                         | `grep` of `src/pydelity/proposing/`; rendered instructions at `613d0a3`                                                                               | Supported. The instructions name no document type, language or writing direction. Limitation L2 unchanged.                                                                                                                                                                                                                                                                                                                                                   |
| AC-062                                         | Verification report (box place test, cover and box test); `_part_notes`, `heading_paths`, `section_paths`, `PartNote` inspected; probes 11, 12 and 14 | Supported. The notes hold `sections`, `before_first_heading` and `parts` with heading paths and pages. A part's heading path follows decision 11 on all 417 boxes of the 11 real documents (probe 14). F-004 resolved, L7 settled by the user's rework. L9 is a non-material edge.                                                                                                                                                                           |
| AC-063                                         | Verification report; `check_sections`, `_before_first_heading_failures`, `check_parts`, `check_paths` inspected; probes 11 and 15                     | Supported. `_before_first_heading` matches decision 11 on all 11 real documents, and the instructions define the text as the check counts it (F-004 resolved).                                                                                                                                                                                                                                                                                               |
| AC-064                                         | Verification report; `asks_answer`, `_before_first_heading` inspected                                                                                 | Supported. With no outline sections every unit of the reading flow is the text before the first heading, and a mapping is asked for whenever the reading flow has units.                                                                                                                                                                                                                                                                                     |
| AC-065                                         | Verification report; `_links`, `_linked`, `_record_types`, `check_reach` inspected; probe 10                                                          | Supported. Reach follows `$ref` both ways, the root reaches none, and on the real proposals it finds exactly the record types the final review's Q-1 named. Not run on mappings.                                                                                                                                                                                                                                                                             |
| AC-023                                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-074                                         | Verification report; `check_user_schema` inspected                                                                                                    | Supported. Either `x-key` form passes. `printed_keys`, `enums`, `other_text` and `reach` are not run on user or edited schemas.                                                                                                                                                                                                                                                                                                                              |
| AC-025                                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-067                                         | Verification report; `ask_mapper`, `mapper_instructions`, `verifier_instructions` inspected                                                           | Supported. One mapper request gives the three kinds of entry, checked by `sections`, `parts` and `paths`, and the mapper's and its verifier's instructions carry the corrected definition (F-004 resolved).                                                                                                                                                                                                                                                  |
| AC-027, AC-028, AC-029, AC-030                 | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-031, AC-060, AC-061                         | Verification report; `_proposed_schemas`, `resolve_schema_source`, `_remove_unedited_proposed`, `_EDITED_WAYS_ON` unchanged since `087c63b`           | Supported. F-001 and F-002 stay resolved. Limitations L4 and L6 unchanged.                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-033, AC-034, AC-059                         | Verification report                                                                                                                                   | Supported. The verifiers check corrections with the same `document`-based checks.                                                                                                                                                                                                                                                                                                                                                                            |
| AC-036                                         | Verification report; `_failure`, `_issues`, `_schema_summary` inspected                                                                               | Supported. Details carry `section`, `part`, `before_first_heading` and `path` where they apply.                                                                                                                                                                                                                                                                                                                                                              |
| AC-037, AC-039, AC-040                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| AC-038                                         | Verification report; `costs/budget.py` (docstring and comment changes only)                                                                           | Supported. Limitation L5 unchanged.                                                                                                                                                                                                                                                                                                                                                                                                                          |
| AC-070                                         | `estimate_schema`'s docstring                                                                                                                         | Supported. It says the estimate "can come out lower or higher than what the step pays".                                                                                                                                                                                                                                                                                                                                                                      |
| AC-068                                         | Verification report (report test, cover and box test, box place test); `_schema_section`, `_schema_entry`, `_schema_place` inspected; probe 13        | Supported. Every entry shows with its path as code or its reason, the root as "the root" and no empty cell. A part's place reads "Before the first heading" only for `[]`, the heading path for a box that opens with a heading, and "-" for `null`.                                                                                                                                                                                                         |
| AC-069                                         | Verification report; the "Verifier" fact and `_answers_verifier` inspected                                                                            | Supported. "no verifier ran" without an answer record or review, otherwise reviewed, passed, corrected and listed counts.                                                                                                                                                                                                                                                                                                                                    |
| AC-042                                         | Verification report; 495 tests and 61 examples pass in this pass's `just test`                                                                        | Supported. Tester's mutation and before-fix evidence from `d639806` still applies: no code under `src/` and no test changed since.                                                                                                                                                                                                                                                                                                                           |
| AC-043                                         | Verification report                                                                                                                                   | Permitted later dependency: CI on Python 3.13 and 3.14 with the required checks, on the pull request (Synchronizer). `test-py314` now runs `just test` with coverage, which no local run has tried on 3.14 (L10).                                                                                                                                                                                                                                            |
| AC-044, AC-045                                 | Verification report (smoke 13 of 13 on macOS; build and `twine check --strict`)                                                                       | AC-045 supported for the 0.5.1-numbered build. AC-044 on Linux and Windows: permitted later dependency, CI's smoke job (Synchronizer).                                                                                                                                                                                                                                                                                                                       |
| AC-046, AC-047                                 | `pyproject.toml`                                                                                                                                      | Permitted later dependency: README (Documenter) and the 0.6.0 release.                                                                                                                                                                                                                                                                                                                                                                                       |
| AC-048, AC-049, AC-050, AC-051, AC-052, AC-053 | Tester's generator run at `b0d3e40` (no change under `docs/`)                                                                                         | Permitted later dependency: Documenter's docs from `c27c3d0` and `7b63b8c`, which Documenter revisits on this frame's rerun and the final review reassesses. AC-050's generated pages match the code they are made from.                                                                                                                                                                                                                                     |
| AC-071                                         | None                                                                                                                                                  | Permitted later dependency: Documenter's estimate wording in the docs.                                                                                                                                                                                                                                                                                                                                                                                       |
| AC-075, AC-076                                 | None (no implementation part)                                                                                                                         | Permitted later dependency: Documenter's wording fixes in the docs (AC-075) and `artifacts/next_cycle_inputs.md` (AC-076), on this frame's rerun. The design fixes the facts they state (decisions 8, 12 and 21, **Evidence pack**, the summary line).                                                                                                                                                                                                       |
| AC-077                                         | Verification report (AC-077 row and evidence); this pass's `just test` runs and failure probes                                                        | Supported. When both sessions pass, in either mode, one report prints after the examples: 83 rows for the 83 files under `src/pydelity/`, none twice, `__init__.py` and `__main__.py` included, with `Stmts`, `Miss`, `Branch`, `BrPart`, `Cover` and `Missing`, then `TOTAL 12620 426 3270 344 95%`. With a test or an example made to fail, in each mode, no report prints, the badge is untouched and the run fails. No coverage minimum is set anywhere. |
| AC-078                                         | Verification report (AC-078 row); this pass's runs and the script in a scratch copy                                                                   | Supported for the badge: each passing run writes `coverage_badge.svg` with the report's total in the committed bytes, also when run from `/`. Missing or empty data exits 1 and leaves the badge. Permitted later dependency: the README badge beside the docstring badge (Documenter).                                                                                                                                                                      |
| AC-079                                         | Verification report (AC-079 row); `ci.yml` inspected; the step's script run in a scratch clone                                                        | Supported locally: an unchanged badge passes, a changed, untracked or deleted badge fails with the error, other untracked files do not count. The step follows "Run the tests" in `lint-and-test` (Python 3.13); `test-py314` has no badge check; `gate` still needs all three jobs. Permitted later dependency: the workflow's run on GitHub on the pull request (Synchronizer).                                                                            |
| AC-080                                         | None (no implementation part)                                                                                                                         | Permitted later dependency: Documenter's contributing page.                                                                                                                                                                                                                                                                                                                                                                                                  |
| AC-054, AC-055, AC-056, AC-057                 | None for the corrected code                                                                                                                           | Permitted later dependency: the user's real runs on the corrected code.                                                                                                                                                                                                                                                                                                                                                                                      |

Retired `AC-012`, `AC-020`, `AC-021`, `AC-022`, `AC-024`, `AC-026`, `AC-032`,
`AC-035`, `AC-041` and `AC-066` are history only.

Against decision 24 and **Test coverage**, DEV-014 is built as designed: the
tests session runs with `--cov --cov-report=`, the docstring session with
`--cov --cov-append --cov-report=term-missing --no-cov-on-fail` (or
`--cov-report=` with `KEEP_GOING=1` after a failed tests session), the badge
script runs only after both pass, and the default mode lost its `exec`.
`[tool.coverage.run]` gained `patch = ["subprocess"]` and lost `omit`, keys in
alphabetical order. `coverage==7.17.3` sits first in the `dev` group, in
alphabetical order. The badge is 104 by 20, label box 61 wide on `#555`, value
box 43 wide on `#007ec6` (`100%` measures about 33 pixels), with `<title>` and
`aria-label`. `CI`'s opening comment names the check. The scope's non-goals
hold: no minimum, one combined figure, no HTML report, no hosted service, no new
test written to raise the figure.

## Checks and Results

This pass, all from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-05 at
`ad26278`, clean tree apart from this report, macOS (Darwin 25.6.0), Python
3.13.9. Commands that use `uv` ran outside the sandbox, which blocks uv's cache.
Logs are in the session scratchpad (`rv_*.log`).

- `just test`: exit 0, 47 seconds. 495 passed, 70 warnings, then 61 examples
  passed, 1 skipped, 5 warnings. One `coverage: platform` header and one report
  after the examples, 83 module rows matching the 83 files under
  `src/pydelity/`, no row twice, then `TOTAL 12620 426 3270 344 95%`.
  `coverage_badge.svg` kept its committed bytes (`df3129a6b5e02102`) and
  `git status` stayed clean. The only data file left is `.coverage`. The 5
  example warnings are pymupdf's SWIG `DeprecationWarning`s, which the same
  session prints without coverage too.
- `KEEP_GOING=1 just test`: exit 0, one report with the same `TOTAL` row, badge
  unchanged, `.cache/test-errors` holds the two summary lines.
  `coverage report --format=total --precision=4` on the data: `94.9025`.
- Failure probes, with a plugin of my own (`scratchpad/rvplugin/rv_fail.py`,
  loaded through `PYTHONPATH` and `PYTEST_ADDOPTS="-p rv_fail"`) that raises in
  `pytest_runtest_call` for node IDs containing `RV_FAIL`, the badge set to
  `sentinel` before each run, no test or source edited:
  - A test failing, default mode: exit 2, no report, no `TOTAL`, badge still
    `sentinel`.
  - Examples in `report/html.py` failing, default mode (the tests session
    passed): exit 1, no report, badge still `sentinel`.
  - A test failing, `KEEP_GOING=1`: exit 1, the examples still ran and passed,
    no report, badge still `sentinel`.
  - Examples failing, `KEEP_GOING=1`: exit 1, no report, badge still `sentinel`,
    `.cache/test-errors` lists the 7 failed examples and the summary line.
  - The badge was then restored with `git checkout`.
- `scripts/write_coverage_badge.py` in a scratch copy with the repo's
  `pyproject.toml`: no `.coverage` and an empty `.coverage` each print
  `Cannot write coverage_badge.svg: No data to report.`, exit 1 and leave the
  badge as `sentinel`. With the repo's data, run from `/`, it exits 0, prints
  nothing and writes the committed bytes. `_badge_svg` for 0, 7, 95 and 100
  parses as XML, 104 wide, `aria-label` `coverage: NN%`, one final newline and
  no trailing space.
- CI's badge step, read from `ci.yml` with PyYAML and run with
  `bash --noprofile --norc -eo pipefail` in a scratch clone: unchanged badge
  exit 0; a changed figure, an untracked badge (removed from the index) and a
  deleted badge each print the `::error file=coverage_badge.svg::` line and exit
  1; an untracked file `x` and an ignored `.coverage` exit 0. `lint-and-test`'s
  steps end with "Run the tests" then this step; `test-py314` has only checkout,
  uv and the tests; `gate` needs `lint-and-test`, `test-py314` and `wheel`.
- `UV_OFFLINE=1 UV_PYTHON=3.14 uv run --locked just test` in a scratch clone:
  not run to the end. uv stopped before the tests because `pydantic-core`'s 3.14
  wheel is not in the cache, and I did not download packages (L10).
- Syntax trees of every Python file changed between `613d0a3` and `ad26278`,
  compared with docstrings removed (`scratchpad/rv_ast_compare.py`): the six
  files under `src/` changed in docstrings only. The diffs of
  `proposing/schemas.py`, `assembling/schemas.py`, `config/schemas.py`,
  `costs/budget.py` and `review.py` read: wording about the mapping of the
  document and the issue details. None of these feeds a model request.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `interrogate scripts src tests`: passed, badge
  unchanged. `uv lock --check`: passed. `uv run --locked prek run --files` on
  DEV-014's six files: every hook passed, `check toml`, `check yaml`,
  `fix end of files`, `trim trailing whitespace` and zizmor among them, and the
  tree stayed clean.
- `node .standards/bin/check.mjs`: before this pass, 6 problems, all this
  report's `COMPLETE` status not accounting for `AC-075` to `AC-080`; after this
  pass's update, none.
- Not run: CI on GitHub (Python 3.13 on Linux, 3.14, the wheel jobs, the badge
  step), any real model request.

Earlier passes, summarized; their full records are in this report as committed
at `b24185b`:

- At `613d0a3`: suite 495 passed, doctests 61 passed and 1 skipped, lint, `ty`
  and interrogate passed. Probe 14 (`scratchpad/probe_l7.py`): all 417 boxes of
  the 11 real documents get the heading path decision 11 gives. Probe 15: the
  units the corrected wording describes equal `_before_first_heading`'s list on
  all 11 documents. Superseded for the suite and lint by this pass's runs.
- At `1839201`: probe 10 (`run_proposal_checks` over the 12 real proposals),
  probe 11 (the text before the first heading and boxes opening with a top-level
  heading), probe 12 (`_part_notes`, superseded by probe 14) and probe 13
  (`_schema_place` on hand-made issues). The reference generator matched the
  committed pages. The formatter script reformats every tracked Markdown file,
  so this review does not run it again.
- Up to `ddccf51`: probes 1 to 9, which found F-001 and F-002 and checked their
  fixes. They still describe code nothing has changed since.

## Findings

No material findings in this pass. The findings below are from earlier passes
and stay resolved.

### F-004 — The instructions count page furniture as text before the first heading, which the check rejects

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/proposing/prompts.py` (`cf18bea5355adafe`),
  `_ENTRIES`, the paragraph "The text before the first heading. The unit lines
  with no section that are not a section's heading are the text before the first
  heading ..." and, in the next paragraph, "Page furniture follows the same
  rule." The proposer's and mapper's instructions both carry `_ENTRIES`, and the
  verifier's carry theirs. Against: design decision 11 (the text before the
  first heading is "every unit of the reading flow (`units`) whose
  `section_path` is empty"), **Accepted schemas** `sections`, the rejected
  alternative "Counting `before_first_heading` from page furniture too", and
  `_before_first_heading` in `proposing/validators.py` (`fd79de5152c21a10`),
  which counts only `document.units`. `AC-062`, `AC-063`, `AC-067`.
- **Failure case:** `irs_pub1_arabic.pdf` and `irs_pub1_chinese_simplified.pdf`
  (real-run folders, probe 11). The reading flow starts with the first heading,
  so the check requires `before_first_heading: null`. The pack's furniture
  section holds
  `{"unit": "u-p0000-001", "kind": "figure", "role": "artifact", ...}` with no
  `section`. By the instructions' definition that line is text before the first
  heading, so they tell the model to give the entry. A model that does gets
  `sections: before_first_heading is given, but the document has no text before its first heading. Set it to null`.
  The same holds for any document with a logo, running header or page number
  above its first heading and no other text there, and for a mapping and a
  verifier's correction.
- **Impact:** The instructions and the check the answer is held to disagree. A
  model following the instructions pays for a retry (`check_retries`, 2 by
  default). If it keeps the entry through the retries, the kept answer carries a
  `sections` issue on the review list and an entry that decision 21 would use to
  place page furniture. A verifier that reviews against the instructions can add
  the entry as a correction, which the check then rejects and lists. Two of the
  11 real test documents, among them the right-to-left one `AC-054` names, have
  this shape.
- **Evidence:** the rendered `proposer_instructions(None)` text; the Arabic and
  Chinese packs (probe 11); `_before_first_heading`. No test can show what a
  model does with the text, and none checks that the instructions exclude
  furniture: the stand-in computes its entries from the document, not the
  instructions.
- **Smallest correction:** Developer words the instructions as decision 11
  defines the text: only the lines of the units in reading order with no
  `section` that are not a section's heading, never the page furniture lines,
  and says what page furniture with no section does (it goes where
  `before_first_heading` puts it when there is one, else nowhere), so no
  sentence tells the model to give the entry for furniture alone. The design's
  **Requests** bullet says "unit lines" loosely; decision 11 and the rejected
  alternative settle the meaning, so no design change is needed unless Developer
  judges otherwise. Tester then covers it, for example by a check of the
  rendered instructions, as the scenario budget allows.
- **Reassessment:** Resolved at `1f75ef0` and still resolved at `613d0a3` and
  `ad26278` (`proposing/prompts.py` `61c611570eaf44e0`, unchanged since).
  `_ENTRIES` defines the text before the first heading as "the units in reading
  order that have no section and are not a section's heading", says "Page
  furniture is never part of it", asks for `null` "even when some page furniture
  has no section", and sends furniture with no section where
  `before_first_heading` puts it, or nowhere when it is `null`. That is decision
  11, the rejected alternative and `_before_first_heading` as written. Probe 15
  shows the wording asks for `null` on `irs_pub1_arabic` and
  `irs_pub1_chinese_simplified`, and on all 11 real documents asks for the entry
  exactly where the check requires it.
  `test_the_instructions_leave_furniture_out_of_the_text_before_any_heading`
  fails on `fde8a44`'s `prompts.py` (Tester's run) and passes now. What a model
  does with the wording is for the real runs (`AC-054` to `AC-057`).

### F-001 — An `overwrite` that empties `schema/` makes pydelity's own proposal count as the user's edit

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design decision 2 (an unedited `schema_proposed.json` is
  recognized only by comparison with the proposals saved in `schema/`), the
  **Data and Control Flow** step `overwrite -> clear schema/` and the AC-060
  technical criterion (`overwrite` clears `schema/`), at `cebfbb2d91a9e42b`.
  Implemented as designed in `src/pydelity/proposing/domain_schema.py`
  (`f5f1cac0cb3920ae`): `make_schema` lines 987-989 clear `schema/` before the
  request, and `resolve_schema_source` lines 1165-1181 with `_proposed_schemas`
  lines 443-472 call any `schema_proposed.json` matching no saved proposal
  `edited`. AC-027, AC-031, AC-060.
- **Failure case:** (a) A folder holds an unedited proposal. An `overwrite` run
  empties `schema/` and then fails before the new proposal is saved: a refusal,
  no usable answer, a provider error, a timeout, or Ctrl+C during the long
  streamed proposal. `schema_proposed.json` still holds the old proposal. (b) An
  `overwrite` run with `schema` set succeeds: it empties `schema/` and, by
  decision 2, leaves `schema_proposed.json` as it is. In both cases the next run
  without `schema` finds no saved proposal matching `schema_proposed.json` and
  treats pydelity's own file as the user's edit.
- **Impact:** The next run pays for a mapping request against the old schema,
  even though `overwrite` may have rebuilt `document.json`. From then on the old
  proposal is kept as the user's schema, reported as "edited by you", and never
  proposed again when the inputs change, against AC-031. Removing `schema` after
  (b) does not go back to a proposal, against AC-027. When the old proposal was
  a kept proposal failing `keywords`, `keys` or `verbatim` (AC-017 keeps such
  proposals), every run that includes the step stops with `ConfigError` telling
  the user to fix "your" edit, until they delete the file or run `overwrite`
  again, which redoes every paid step.
- **Evidence:** Reviewer probes 1 to 3 of the first pass reproduced each case at
  `76f5ad6`. The design's risks named deleting `schema/` by hand but not
  `overwrite` doing it. No test covered these sequences.
- **Smallest correction:** The design decides how `overwrite` and edit detection
  work together, so that neither a failed or interrupted `overwrite` nor an
  `overwrite` with `schema` set leaves pydelity's own `schema_proposed.json`
  counted as the user's edit, while a real edit is still kept as decision 2 and
  AC-031 require. Developer then implements it and Tester covers cases (a) and
  (b).
- **Reassessment:** Resolved at `d860748` and still resolved at `ad26278`.
  `overwrite` removes `schema_proposed.json`, when it is a proposal pydelity
  saved, just before it empties `schema/`, with or without `schema`, and keeps a
  file that does not read cleanly or holds any other schema. Nothing since has
  changed `make_schema`'s removal, `_remove_unedited_proposed`,
  `_proposed_schemas` or `resolve_schema_source`, and Tester's cases for them
  pass in this pass's run.

### F-002 — Undoing the verifier's correction by hand is not kept as the user's edit

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design decision 2, rule "`schema_proposed.json` is a proposal
  pydelity saved" ("the model's schema, or the verifier's correction when the
  step kept it. Both count"), and the AC-031 technical criterion ("not when it
  holds the model's schema of an answer whose kept schema is the verifier's
  correction"), at `a481846a49ec1f33`. Implemented as designed in
  `src/pydelity/proposing/domain_schema.py` (`817b3d3f6495d3e2`):
  `_proposed_schemas` lines 448-482 hash both `answer.domain_schema` and
  `kept.domain_schema` (line 476); `resolve_schema_source` line 1212 and
  `_remove_unedited_proposed` line 502 use that set. Codified by
  `tests/pydelity/proposing/test_domain_schema.py::test_a_proposed_file_holding_the_model_s_schema_counts_as_pydelity_s`
  (line 363). AC-031, with AC-059's verifier.
- **Failure case:** With the verifier on, it corrects a proposal and its
  correction is kept (AC-059), so `schema_proposed.json` holds the correction.
  The user disagrees with the correction and undoes it by hand. When the
  correction was small, such as a shortened description, an added annotation or
  a renamed property, undoing it gives JSON equal to the model's schema apart
  from spacing and key order. The next run takes the file for pydelity's
  (`proposed`), finds the notes not current because the file differs from the
  kept schema, and writes the correction over the user's file with no request
  (probe 4). Once `document.json` changes, a new proposal replaces it (probe 5).
  An `overwrite` run removes it as pydelity's, so one that fails or has `schema`
  set loses the edit too.
- **Impact:** The user's edit is replaced without a warning, and they are told
  nothing: `run.json` and the report record the source as `proposed`, not as
  edited by the user. Each time they undo the correction again, the next run
  puts it back. This is against AC-031 ("never replaces it") and the design's
  own statement that an edit stays until a new proposal replaces it.
- **Evidence:** probes 4 and 5 at `d860748` reproduced it; the same probes on
  the source of `76f5ad6` kept the file and mapped it as `edited`, so the
  regression came from `10903cd`. The test at line 363 wrote the model's schema
  into the file by hand, which is the user's undo, and asserted it is replaced.
  The case decision 2 added this rule for, "a run stopped after the verifier's
  correction was saved but before the file was written again", needs the
  verifier turned on after a run without it and then a stop between two
  synchronous writes. Neither the design's risks nor its alternatives weighed
  the user's undo.
- **Smallest correction:** The design decides how a `schema_proposed.json` that
  holds a saved proposal's model schema is told apart from the user undoing the
  verifier's correction, so that the undo is kept and mapped as an edit under
  AC-031, including through `overwrite`'s removal. Developer then implements it,
  and Tester replaces the test at line 363 and covers the undo.
- **Reassessment:** Resolved at `9a68c51` and still resolved at `ad26278`.
  Design decision 2 counts only each saved proposal's kept schema as pydelity's.
  `_proposed_schemas` hashes only `answer_file.kept.domain_schema`, which
  nothing since has changed. Tester's three cases for it pass in this pass's
  run.

## Questions, Limitations, and Later Dependencies

- L1 (non-material), AC-016: the accepted subset allows `$ref` to `#` and
  `$defs` entries that refer to themselves, and `anyOf` beside `type`, which
  Anthropic's native structured output does not accept. pydelity sends Anthropic
  prompted output, and sending a domain schema as a native output schema is
  projection's work. Unchanged.
- L2 (non-material), AC-019: the instructions' example pointer
  `/properties/grades/items`, in `_ENTRIES`. It names no document type, language
  or writing direction. Unchanged.
- L3 (non-material): the parts of `report/html.py` and the reference generator
  the 2026-12-04 rework did not change were checked through Tester's tests and
  the generator rerun, not line by line.
- L4 (non-material), AC-031: setting `schema_proposed.json` back by hand to an
  earlier saved proposal is taken for pydelity's file, as the design's risks
  say. Unchanged.
- L5 (non-material), AC-038: `has_saved_translations`'s `overwrite` branch is
  not reachable with `pause` on, and `_remove_unedited_proposed`'s return for a
  missing file is run by no test. Unchanged.
- L6 (non-material), AC-061: the edited file's error is shared by the CLI and
  Python. Unchanged.
- L7, settled by the user's rework of 2026-12-05: a box that opens with a
  section's heading gets that heading's own path (design decision 11, DEV-013,
  probe 14). The original text is in this report as committed at `1839201`.
- L8 (non-material), AC-068: the review column's lines for a verifier `ref` and
  for an issue about the text before the first heading are run by no test. Probe
  13 shows them rendering as designed.
- L9 (non-material), AC-062 and AC-068: a part that names a section's heading
  unit gets that unit's `section_path_text`, which is `[]` for a top-level
  heading, so its row would read "Before the first heading". Only a kept answer
  that fails `parts` can hold such an entry, since `check_parts` rejects it and
  a kept failure lists the issue. Projection reads `id` and `path`, not the
  heading path.
- L10 (non-material), AC-043 and AC-079: no local run has tried `just test` on
  Python 3.14, which `test-py314` now runs with coverage measuring child
  processes, or on Linux, where `lint-and-test` checks the badge. The 3.14 run
  needs package downloads, which this review did not make. It does not block
  this gate: both are CI runs on the pull request that Synchronizer reconciles
  before sign-off, the design names both risks, `src/` has no platform branch,
  coverage resolves the editable install's symlinks with `os.path.realpath` on
  every system, and the figure (94.90%) is 0.4 points from a rounding edge,
  about 64 of 15,890 lines and branches. If CI's figure differs, the badge step
  fails "Lint and test", so the problem cannot pass unseen.
- L11 (non-material): `scripts/write_coverage_badge.py`'s `_badge_svg` docstring
  says "grey", where the project writes American English ("gray"). One word in a
  script docstring, with no effect on behavior. Documenter may fix it on its
  rerun, since docstrings are within its boundary.
- L12 (non-material): nothing automated checks that a failing `just test` prints
  no report and leaves the badge as it was. Tester's and this pass's failure
  probes show it in both modes, and the scope asks for no test of the recipe.
- Permitted later dependencies, each under its AC: AC-043, AC-044 on Linux and
  Windows, and AC-079's run on GitHub (CI on the pull request; Synchronizer
  reconciles); AC-046, AC-048 to AC-053, AC-071, AC-075, AC-076, AC-078's README
  badge and AC-080 (Documenter, on this frame's rerun); AC-047 (the 0.6.0
  release after sign-off); AC-054 to AC-057 (the user's real runs on the
  corrected code).
- No blocking user question.

## Progress and Conclusion

- First pass, at `76f5ad6`: F-001 routed to Architect. Second pass, at
  `d860748`: F-001 resolved, F-002 routed to Architect. Third pass, at
  `9a68c51`: F-002 resolved, gate passed. Fourth pass, at `ddccf51`: the rerun
  for [F-003](final-deliverable.md#F-003) of the final review passed. Fifth
  pass, at `1839201`, for the user's rework of 2026-12-04: F-004 routed to
  Developer. Sixth pass, at `613d0a3`: F-004 resolved and L7's fix checked, gate
  passed.
- Seventh pass, this one, at `ad26278`, on frame 1's rerun for the coverage
  request: changed inputs reconciled (scope, design, plan, verification report,
  DEV-014's six files, docstring-only changes in six `src/` modules; context
  unchanged). The new `AC-075` to `AC-080` accounted for, and every earlier row
  rechecked against the unchanged code. Full Verification Boundary checked: the
  plan is `COMPLETE` with DEV-001 to DEV-014 `DONE` and
  `Current Increment: NONE`, and the verification report is `COMPLETE` with
  `Assessment Purpose: FULL` for source identical to the current source. DEV-014
  checked against decision 24 and **Test coverage**, with `just test` in both
  modes, failure probes in both modes, the badge script alone, CI's badge step
  in a scratch clone, lint, `ty`, interrogate, the hooks and the lock.
- Gate: passed. No open finding, no material gap and no user question. The
  remaining items are the permitted later dependencies above, each under its AC.
  `COMPLETE` here is this gate only, not the cycle.
- Next: frame 1's rerun continues to `DOCUMENTING` (its `RerunThrough`).
  Documenter fixes the five wording slips (`AC-075`), the handoff notes
  (`AC-076`), adds the README badge (`AC-078`) and the contributing page's
  coverage text (`AC-080`), then frame 1 is popped and the final review resumes.
- Plain-language summary: the work can move on to the docs. `just test` now
  shows how much of pydelity the tests and the docstring examples run, as one
  table and one total (95%), and writes a small badge picture with that total.
  When any test fails it shows no figure and leaves the badge alone, so a broken
  run never gives a wrong number. CI fails a pull request whose committed badge
  is out of date. I ran all of this myself, including runs made to fail on
  purpose, and all 495 tests and 61 examples pass. Not yet checked: the CI runs
  on GitHub (Linux, Python 3.14, Windows), which happen on the pull request. One
  word in the badge script's description uses British spelling ("grey"), which
  the docs pass can fix.
