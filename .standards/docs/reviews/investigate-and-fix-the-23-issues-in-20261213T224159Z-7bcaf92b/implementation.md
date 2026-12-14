<!-- STANDARDS
Artifact: REVIEW
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`ReviewKind`: `IMPLEMENTATION` `Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry handoff `FORWARD` from `TESTING`; recovery inactive at
  entry; no outstanding obligations; `BlockedOn: NONE`.
- Scope
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `9ad8e7411186`): current acceptance set `AC-001` to `AC-043`, none
  retired. Technical design
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `0164047f9eb3`). Development plan
  `.standards/docs/development/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `b533fa66f638`, `Status: COMPLETE`, `DEV-001` to `DEV-021`).
  Verification report
  `.standards/docs/verification/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `1b7c50ceacb2`, `Status: COMPLETE`, `Assessment Purpose: FULL`). Context
  `.standards/CONTEXT.md` (blob `3fb5c1416883`). `STATE.md` at entry: blob
  `bcef453b3cd5`.
- Repository: `HEAD` `f719a2c` on `tz6/issues-to-fix`, clean working tree apart
  from this report. Comparison range `e36f414..f719a2c`: `e36f414` is the parent
  of the cycle's first commit (`a3f7531`) and holds no `src/` change since
  `v0.7.1` (`c6cb169`, equal to `main`). The range changes 86 files outside
  `.standards/`: 62 under `src/` (one new,
  `src/pydelity/utils/check_retries.py`), `scripts/generate_reference_docs.py`,
  `examples/config.json` and `examples/config.yaml`, 18 pages under `docs/` (16
  generated reference pages and the hand-written guides `guides/outputs.md` and
  `guides/projection.md`), and 16 test files, one new
  (`tests/pydelity/utils/test_check_retries.py`).
- Environment: macOS (Darwin 27.2, arm64), Python and tools from `uv.lock`
  (`pydantic-ai-slim` 2.69.0), `UV_CACHE_DIR=$TMPDIR/uv-cache`, `--offline`.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent). User style `tony` loaded from
  `.standards/user-styles/reviewer/tony.md`.
- Inspected directly: `utils/check_retries.py` in full; the output validators
  and their callers in `extracting`, `assembling` (including the shared verifier
  and `_verification`) and `proposing`; every `strict=False` site in the seven
  `validators.py` files against the design's table; `extracting/text_layer.py`
  (`read_lines`, `_guide_line`, `guide_lines`); the `extracting/extraction.py`
  diff (crop margin, guide estimate, `caption_of` mapping, form-field filter);
  `_table_problems` and `check_captions`; the `joins` rule in
  `verifying/validators.py`; `_left_out_issues` in `proposing/domain_schema.py`;
  `_sorted`, `_combined`, `_partly_cited`, `_uncited` and `coverage_sections` in
  `projecting/merging.py`; `_section_uncited` in `projecting/projection.py`; the
  window-own `required` rule in `projecting/validators.py` and
  `Window.shared_headings` in `projecting/places.py`; `link_captions`; the probe
  agreement rule; the prompt lines that changed about what the checks report;
  the two guide diffs; `check_text_outside_box` and `_PARENTHESIZED`; the
  `report/html.py` diff; the `surveying`, `verifying`, `translating` and
  `projecting` output validators (projection records sent-back failures
  unmarked, and the survey's upload rerun starts a new run, so the rule
  restarts); and every `ReviewIssue` builder, matching each that sets
  `left_because=None` to a non-check source (verifier problems, outline entries,
  coverage, merge conflicts, `section_left_out`, `section_uncited`).
- Three read-only helper reviews started for parts of this inspection stopped on
  a usage limit before reporting; nothing from them is relied on. Inspection is
  targeted at the changed logic and its callers, not every changed line of the
  5,135 added; the rest rests on Tester evidence and the diagnostics below.
- Session visibility: this chat holds none of the authoring conversations the
  agent can see; client session and model metadata are not available, so
  freshness and model independence are not certified.

## Contract and Evidence Assessment

Tester evidence is the verification report's Acceptance Evidence table, rerun on
`a16f797`; `f719a2c` changes only `.standards/` files, so it applies to the
assessed source. Reviewer diagnostics are listed under Checks and Results.

| Obligation / criterion                              | Assessed evidence                                                                                                            | Current disposition                                                                                                 |
| --------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| AC-001 / probe agreement                            | Tester test; `_choose_text_numbers` read (`_MIN_AGREEING_PAGES = 2`)                                                         | Supported                                                                                                           |
| AC-002, AC-003 / survey prompt                      | Tester inspection                                                                                                            | Supported                                                                                                           |
| AC-004, AC-005, AC-006 / spelling guide             | Tester tests; `guide_lines`, `_guide_line`, estimate (`_guide_chars` uses the same quality the context does)                 | Supported                                                                                                           |
| AC-007, AC-008, AC-009, AC-010 / notation           | Tester tests and inspection                                                                                                  | Supported                                                                                                           |
| AC-011 / table rule                                 | Tester test; `_table_problems` read                                                                                          | Supported                                                                                                           |
| AC-012 / dedupe                                     | Tester test; `read_lines` compares exact text and grid box per page                                                          | Supported                                                                                                           |
| AC-013, AC-015 / crop margin, hidden fields         | Tester tests; `_crop_box` and `page_context` diff read                                                                       | Supported                                                                                                           |
| AC-014 / `text_outside_box`                         | Tester test; `check_text_outside_box` read                                                                                   | Supported                                                                                                           |
| AC-016, AC-017, AC-018 / caption lists              | Tester tests; `_item`, `check_captions`, `link_captions` read                                                                | Supported                                                                                                           |
| AC-019, AC-020 / page breaks                        | Tester test and inspection; `_marked_entry_problem` read                                                                     | Supported                                                                                                           |
| AC-021, AC-022, AC-024 to AC-027 / schema text      | Tester inspection                                                                                                            | Supported                                                                                                           |
| AC-023 / `section_left_out`                         | Tester test; `_left_out_issues` read                                                                                         | Supported                                                                                                           |
| AC-028, AC-029 / merge order                        | Tester test; `_sorted`, `_combined` read                                                                                     | Supported                                                                                                           |
| AC-030 / window-own `required`                      | Tester tests; Reviewer reproducer (Checks and Results)                                                                       | Finding F-001 (scope wording contradicts the user-chosen behavior); design part in F-002                            |
| AC-031, AC-032 / projection prompt                  | Tester inspection                                                                                                            | Supported                                                                                                           |
| AC-033, AC-034 / coverage                           | Tester test; `coverage_sections`, `_uncited`, `_partly_cited` read                                                           | Behavior supported against the scope; the design's word rule and `MergedAnswers` shape do not match the code: F-002 |
| AC-035 / `section_uncited`                          | Tester tests; `_section_uncited` read                                                                                        | Supported                                                                                                           |
| AC-036 / no regressions                             | Tester `just lint` and `just test`; Reviewer reruns of the suite, doctests, ruff, ty and interrogate                         | Supported                                                                                                           |
| AC-037 / user guides                                | None in this phase                                                                                                           | Permitted later dependency: Documenter                                                                              |
| AC-038 / keep a repeated answer                     | Tester tests; `RetryRule.judge` and `decide` read; every step's output validator read                                        | Supported                                                                                                           |
| AC-039 / strict failures                            | Tester tests; every non-strict site matched to the design's table (hint differences aside)                                   | Supported                                                                                                           |
| AC-040 / retry message                              | Tester tests; `failure_groups` read                                                                                          | Supported                                                                                                           |
| AC-041 / marks                                      | Tester tests; `judge` marks and `mark_kept` read                                                                             | Supported                                                                                                           |
| AC-042 / verifier corrections                       | Tester tests; extraction verifier, assembly's shared verifier and `_verification` (applies a correction only when it passes) | Supported                                                                                                           |
| AC-043 / retry rule in the guides                   | None in this phase                                                                                                           | Permitted later dependency: Documenter                                                                              |
| Constraints: versions, compatibility, process words | `git diff e36f414 HEAD` grepped                                                                                              | Supported: no `PROMPT_VERSION`, `PROBE_VERSION` or `schema_version` change, no compatibility code, no process words |

## Checks and Results

All from the repository root on `f719a2c` with a clean tree, 2026-12-14.

- `uv run --locked --offline pytest --numprocesses auto -q -p no:cacheprovider`:
  580 passed, exit 0. Doctests
  `pytest -q -p no:cacheprovider --doctest-modules src`: 100 passed, 1 skipped,
  exit 0. Coverage and the badge were not written (Tester's `just test` run
  covers those).
- `ruff check` (no `--fix`): "All checks passed!", exit 0.
  `ruff format --check`: 154 files already formatted, exit 0. `ty check`: "All
  checks passed!", exit 0. `interrogate --generate-badge "$TMPDIR"`: passed,
  100.0%, badge written outside the repository. `git status --short` afterward:
  only this report.
- `node .standards/bin/check.mjs`: "STANDARDS check passed.", exit 0.
- AC-030 reproducer, `$TMPDIR/ac030_repro.py` run with `.venv/bin/python -I`:
  `walk_answer` on a root object citing `p1` and lacking its required string
  `title`, holding one array item citing `p1` and lacking its required string
  `label`, with `own_places=["p1"]`. With the array keyed by `x-key: ["code"]`:
  no problem. With `x-key: "position"`: one `shape` problem at `/entries/0` for
  `label`. The root's missing `title` gives no problem either way.
- `git diff e36f414 HEAD -- src scripts docs examples`, added lines grepped for
  compatibility words, version constants and process words: none found.

## Findings

### F-001 — AC-030 says records that the code exempts are sent back

`Severity`: `P2` `Status`: `OPEN` `Owner`: `SCOPER` `FailureType`: `SCOPING`

- **Reference:** scope (blob `9ad8e7411186`), `AC-030`; implementation
  `src/pydelity/projecting/validators.py:1252` (`_required_problems`) and
  `src/pydelity/projecting/validators.py:1931` (`run_projection_checks`) at
  `f719a2c`; user decision recorded in the development plan, DEV-013
  Implementation Notes.
- **Failure case:** a window answer holds a record whose citations all lie in
  the window's own units and that lacks a required string, when the record is
  the root or another object at a fixed location, or an item of an array keyed
  by fields. `AC-030`'s first sentence says such a record is sent back. The code
  passes it (reproducer above). The user chose this during development because
  those records do carry on into other windows (by location or by key), so the
  code matches the second sentence ("a record that carries on into another
  window still passes") and contradicts the first.
- **Impact:** the acceptance condition is self-contradictory for these records,
  and the contract no longer states what was built. Tester marked `AC-030`
  verified against the plan's note, not the scope's wording. Documenter, final
  review and synchronization would assess against a condition the code does not
  meet as written.
- **Evidence:** reproducer result; DEV-013 notes ("The user chose to apply the
  rule only to items of arrays told apart by places, and to leave out of the
  window's own places the heading units another window holds in its context");
  verification report row `AC-030` ("Applies to arrays told apart by places
  only, the user's choice recorded in the plan").
- **Smallest correction:** Scoper states in `AC-030` which records the rule
  covers, matching the user's recorded choice (items of arrays told apart by
  places, whose citations all lie in the window's units other than headings a
  later window holds in its context), and decides whether that keeps or replaces
  the identifier. No code change is implied by this finding.
- **Reassessment:** pending.

### F-002 — The technical design describes rules the user replaced during development

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** technical design (blob `0164047f9eb3`), sections "Projection
  `shape` and `required` (`AC-030`)", "Coverage (`AC-033` to `AC-035`)",
  "Interfaces and Contracts" (`walk_answer`, `MergedAnswers`), the strictness
  table's projection row, and Technical Acceptance Criteria `AC-030`;
  implementation `src/pydelity/projecting/validators.py:1252`, `:1763`
  (`comparison_words`), `:1931`; `src/pydelity/projecting/places.py:226-240`
  (`Window.shared_headings`), `:883`; `src/pydelity/projecting/merging.py:1762`
  (`MergedAnswers`).
- **Failure case:** the design says the window-own rule checks every record
  whose citations all lie in `window.units`; the code checks only items of
  arrays told apart by places and leaves out heading units another window holds
  in its context, through a field the design does not name. The design compares
  a place's words in `comparison_form`, punctuation included, so "Rhodes," cited
  as "Rhodes" would list as `partly_cited`; the code compares letters, marks and
  numbers only and lists nothing. The design says `MergedAnswers` keeps `cited`;
  the code replaces it with `covering` and `texts`.
- **Impact:** the authoritative design no longer matches the shipped behavior in
  three places. Later roles and maintainers reading it would expect the rejected
  behavior, and the guides (`guides/projection.md`) already describe the code,
  so the artifacts disagree with each other.
- **Evidence:** reproducer result; DEV-013 and DEV-015 Implementation Notes
  record each change as the user's choice or a Developer choice ("not kept
  beside them as the design's Interfaces section says"). The Developer skill
  routes "a design disproved by implementation reality" to Architect; none was
  routed.
- **Smallest correction:** Architect records the three decisions in the design:
  the narrowed window-own rule with `Window.shared_headings`, the
  letters-marks-and-numbers word rule, and the `MergedAnswers` fields, with the
  Technical Acceptance Criteria and strictness table to match. No code change is
  implied by this finding.
- **Reassessment:** pending.

## Questions, Limitations, and Later Dependencies

- `AC-037`, `AC-043`: permitted later dependencies on Documenter. Required
  evidence: the user guides describe the spelling-guide setting, multi-part
  captions, notation and ruby, partly cited places, the new hints and review
  issue (`AC-037`), and when a sent-back answer is kept, which failures stay
  strict, and the `model_kept` mark (`AC-043`).
- Developer edited two Documenter-owned guides (`guides/outputs.md`,
  `guides/projection.md`) to keep them true after the behavior changed. The
  edits read as accurate against the code inspected. Not a finding: Documenter
  owns them in its phase and should adopt or revise them under `AC-037`.
- The projection prompt's new `_FILLING` sentence says the rule covers an item
  "when every place it cites is in the window's units and none is in its
  context"; the code also leaves out headings a later window holds in its
  context. The prompt asks for more than the check enforces, so no answer is
  wrongly sent back. Owners correcting F-001 and F-002 may want the wording to
  match.
- No blocking user question.

## Progress and Conclusion

- Done: entry checks, inputs and range, Tester's evidence read, lint and test
  diagnostics rerun, the areas listed under Assessed Inputs inspected, and the
  AC-030 reproducer. No defect found in the code itself.
- Routed: `FAILURE` to `SCOPING` for F-001, recovery frame 1 with `ResumeAt`
  `REVIEWING_IMPLEMENTATION`. F-002 stays open for Architect.
- Next on resume: compare the scope, design, plan and verification report with
  the identities above; recheck F-001 and F-002 against the corrections and any
  reruns their owners chose; reconcile every current AC again, including any new
  or retired identifier; recheck that the source under `src/` is unchanged from
  `f719a2c` or assess what changed; then apply the gate.
- Gate: does not pass. F-001 and F-002 are open. Routed to Scoper first, as the
  earliest owner; Scoper's correction to `AC-030` is expected to need an
  Architect rerun, during which F-002 can be corrected.
- Summary: the code works and the tests pass, but two documents that define what
  the code should do were not updated when the user changed two projection rules
  during development. Scoper fixes the wording of `AC-030`; Architect fixes the
  design. No code change is needed for these findings.
