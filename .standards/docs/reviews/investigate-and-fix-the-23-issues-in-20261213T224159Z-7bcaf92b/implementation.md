<!-- STANDARDS
Artifact: REVIEW
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`ReviewKind`: `IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. This pass resumed after the `RESUME` from `TESTING` that closed
  recovery frame 1 (opened by F-001). Recovery inactive, no outstanding
  obligations, `BlockedOn: NONE`. `STATE.md` at entry: blob `c3d38073ff8a`.
- Scope
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `9ed5f961132e`, commit `82412a7`): current acceptance set `AC-001` to
  `AC-043`, none added or retired. Only `AC-030`'s wording changed since the
  first pass (blob `9ad8e7411186`). Technical design
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `2c38c0b971ea`, commit `0096800`): the `AC-030` and coverage sections,
  Interfaces, Technical Acceptance Criteria `AC-030` and `AC-034`, Risks and
  Alternatives changed. Development plan
  `.standards/docs/development/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `85b1badf1b44`, `Status: COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment: NONE`, `DEV-001` to `DEV-021` all `DONE`; DEV-013 and
  DEV-015 hold the recheck notes, no step reopened). Verification report
  `.standards/docs/verification/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `d35c89c79acd`, `REVERIFY`, `Status: COMPLETE`,
  `Assessment Purpose: FULL`). Context `.standards/CONTEXT.md` (blob
  `3fb5c1416883`, unchanged). This report before this pass: blob `564023fcd053`.
- Repository: `HEAD` `e7cb408` on `tz6/issues-to-fix`, clean working tree apart
  from this report and `STATE.md`. Comparison range for the cycle stays
  `e36f414..HEAD` (`e36f414` is the parent of the cycle's first commit and holds
  no `src/` change since `v0.7.1`). Since the first pass (`f719a2c`), nothing
  under `src/`, `scripts/`, `docs/`, `examples/`, `pyproject.toml`, `uv.lock` or
  `justfile` changed (`git diff --quiet f719a2c HEAD -- …`, exit 0). The only
  non-workflow change is one new test in
  `tests/pydelity/projecting/test_projection.py` (commit `e7cb408`, file blob
  `adddca1997ed`, the blob Tester recorded).
- Environment: macOS (Darwin 27.2, arm64), uv 0.13.8, Python 3.13.9 from
  `uv.lock`, `UV_CACHE_DIR=$TMPDIR/uv-cache`, `--offline`.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent). User style `tony` loaded from
  `.standards/user-styles/reviewer/tony.md`.
- Inspected in the first pass (still applicable, since no source changed):
  `utils/check_retries.py` in full; the output validators and their callers in
  `extracting`, `assembling` and `proposing`; every `strict=False` site in the
  seven `validators.py` files against the design's table;
  `extracting/text_layer.py`; the `extracting/extraction.py` diff;
  `_table_problems` and `check_captions`; the `joins` rule; `_left_out_issues`;
  `_sorted`, `_combined`, `_partly_cited`, `_uncited` and `coverage_sections`;
  `_section_uncited`; `link_captions`; the probe agreement rule;
  `check_text_outside_box` and `_PARENTHESIZED`; the `report/html.py` diff; the
  `surveying`, `verifying`, `translating` and `projecting` output validators;
  every `ReviewIssue` builder that sets `left_because=None`.
- Inspected in this pass against the corrected scope and design:
  `Window.shared_headings` and where `make_windows` sets it
  (`projecting/places.py:226-240`, `:871-883`); `run_projection_checks`'s own
  places (`projecting/validators.py:1931-1939`); `_held_in_window` (`:967`);
  `_required_problems` (`:1201-1265`); `_array_items` (`:443`); `walk_answer`
  (`:2034`); `comparison_words` and `_WORD_CATEGORIES`
  (`projecting/validators.py:121`, `:1763`); `MergedAnswers` and
  `coverage_sections` (`projecting/merging.py:1762-1808`); `_FILLING`
  (`projecting/prompts.py:135-146`); the design's strictness table; the new
  test.
- Session visibility: this chat holds none of the authoring conversations the
  agent can see. Client session and model metadata are not available, so
  freshness and model independence are not certified.

## Contract and Evidence Assessment

Tester evidence is the verification report's Acceptance Evidence table, rerun on
`a071edd` plus the new test, which is now committed unchanged in `e7cb408`.
Reviewer diagnostics are under Checks and Results.

| Obligation / criterion                                       | Assessed evidence                                                                                                                                      | Current disposition                                                                               |
| ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| AC-001 / probe agreement                                     | Tester test; `_choose_text_numbers` read (`_MIN_AGREEING_PAGES = 2`)                                                                                   | Supported                                                                                         |
| AC-002, AC-003 / survey prompt                               | Tester inspection                                                                                                                                      | Supported                                                                                         |
| AC-004, AC-005, AC-006 / spelling guide                      | Tester tests; `guide_lines`, `_guide_line`, estimate (`_guide_chars` uses the same quality the context does)                                           | Supported                                                                                         |
| AC-007, AC-008, AC-009, AC-010 / notation                    | Tester tests and inspection                                                                                                                            | Supported                                                                                         |
| AC-011 / table rule                                          | Tester test; `_table_problems` read                                                                                                                    | Supported                                                                                         |
| AC-012 / dedupe                                              | Tester test; `read_lines` compares exact text and grid box per page                                                                                    | Supported                                                                                         |
| AC-013, AC-015 / crop margin, hidden fields                  | Tester tests; `_crop_box` and `page_context` diff read                                                                                                 | Supported                                                                                         |
| AC-014 / `text_outside_box`                                  | Tester test; `check_text_outside_box` read                                                                                                             | Supported                                                                                         |
| AC-016, AC-017, AC-018 / caption lists                       | Tester tests; `_item`, `check_captions`, `link_captions` read                                                                                          | Supported                                                                                         |
| AC-019, AC-020 / page breaks                                 | Tester test and inspection; `_marked_entry_problem` read                                                                                               | Supported                                                                                         |
| AC-021, AC-022, AC-024, AC-025, AC-026, AC-027 / schema text | Tester inspection                                                                                                                                      | Supported                                                                                         |
| AC-023 / `section_left_out`                                  | Tester test; `_left_out_issues` read                                                                                                                   | Supported                                                                                         |
| AC-028, AC-029 / merge order                                 | Tester test; `_sorted`, `_combined` read                                                                                                               | Supported                                                                                         |
| AC-030 / window-own `required` (corrected)                   | Tester tests, including the new root and fixed-location test; Reviewer reproducer; code and prompt read against the corrected scope and design         | Supported. F-001 and F-002 resolved                                                               |
| AC-031, AC-032 / projection prompt                           | Tester inspection                                                                                                                                      | Supported                                                                                         |
| AC-033, AC-034 / coverage (corrected design)                 | Tester test and `comparison_words` doctest; `MergedAnswers`, `coverage_sections`, `comparison_words` read against the corrected Coverage section       | Supported. F-002 resolved                                                                         |
| AC-035 / `section_uncited`                                   | Tester tests; `_section_uncited` read                                                                                                                  | Supported                                                                                         |
| AC-036 / no regressions                                      | Tester `just lint` and `just test` on `a071edd` plus the new test; Reviewer reruns on `e7cb408`                                                        | Supported                                                                                         |
| AC-037 / user guides                                         | None in this phase                                                                                                                                     | Permitted later dependency: Documenter                                                            |
| AC-038 / keep a repeated answer                              | Tester tests; `RetryRule.judge` and `decide` read; every step's output validator read                                                                  | Supported                                                                                         |
| AC-039 / strict failures                                     | Tester tests; every non-strict site matched to the design's table (hint differences aside), the projection row now naming the narrowed window-own rule | Supported                                                                                         |
| AC-040 / retry message                                       | Tester tests; `failure_groups` read                                                                                                                    | Supported                                                                                         |
| AC-041 / marks                                               | Tester tests; `judge` marks and `mark_kept` read                                                                                                       | Supported                                                                                         |
| AC-042 / verifier corrections                                | Tester tests; extraction verifier, assembly's shared verifier and `_verification` (applies a correction only when it passes)                           | Supported                                                                                         |
| AC-043 / retry rule in the guides                            | None in this phase                                                                                                                                     | Permitted later dependency: Documenter                                                            |
| Constraints: versions, compatibility, process words          | `git diff e36f414 HEAD` grepped in the first pass; no source change since                                                                              | Supported: no `PROMPT_VERSION`, `PROBE_VERSION` or `schema_version` change, no compatibility code |

Evidence kept from the first pass: every row other than `AC-030`, `AC-033`,
`AC-034`, `AC-036` and `AC-039` rests on reads of source that has not changed
since `f719a2c` and on Tester results that the reruns below repeat with the same
outcome. The scope and design changes touch only `AC-030`, `AC-033` and
`AC-034`, so those reads still apply.

## Checks and Results

All from the repository root on `e7cb408` with a clean tree, 2026-12-14. Each
`uv run` used `--locked --offline`.

- `pytest --numprocesses auto -q -p no:cacheprovider`: 581 passed, exit 0.
  Doctests `pytest -q -p no:cacheprovider --doctest-modules src`: 100 passed, 1
  skipped, exit 0. Coverage and the badge were not written (Tester's `just test`
  run covers those).
- `ruff check examples scripts src tests` (no `--fix`): "All checks passed!".
  `ruff format --check examples scripts src tests`: 154 files already formatted.
  `ty check`: "All checks passed!". `interrogate --generate-badge "$TMPDIR"`:
  passed, 100.0%, badge written outside the repository. A bare
  `ruff format --check` with no paths also reads Markdown outside the project's
  lint paths (framework skill references under `.agents/` and `.claude/`, and
  `docs/src/content/docs/guides/verifiers.md`, last changed in `47addd5` before
  this cycle) and lists 17 of them. `justfile` runs ruff on
  `examples scripts src tests` only, so this is not a result for this change.
- `node .standards/bin/check.mjs`: "STANDARDS check passed.", exit 0, at entry
  and before handoff.
- `AC-030` reproducer,
  `/private/tmp/claude-501/s/925857932522/scratchpad/ac030_recheck.py`, run with
  `.venv/bin/python -I`. `walk_answer` on an answer whose root and
  fixed-location object `meta` each lack a required string, holding one array
  item that lacks the required string `label` and the required nullable `note`,
  with own places `["p1"]`:
  - array with `x-key: "position"`, item citing only `p1`: one problem at
    `/entries/0` for `label`, `strict=False`. None for `note`, the root's
    `title` or `meta`'s `name`.
  - the same item also citing `h1` (a shared heading, so not an own place): no
    problem.
  - the same item citing nothing: no problem.
  - array with `x-key: ["code"]`: no problem.
  - `own_places=None` (the merge's walks): no problem.
- Superseded: the first pass's runs on `f719a2c` (580 passed) and its `AC-030`
  reproducer, which showed the root and a keyed item not sent back against the
  old wording. Replaced by the runs above.

## Findings

### F-001 — AC-030 says records that the code exempts are sent back

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `SCOPER` `FailureType`: `SCOPING`

- **Reference:** scope (blob `9ad8e7411186`), `AC-030`; implementation
  `src/pydelity/projecting/validators.py:1252` (`_required_problems`) and
  `src/pydelity/projecting/validators.py:1931` (`run_projection_checks`) at
  `f719a2c`; user decision recorded in the development plan, DEV-013
  Implementation Notes.
- **Failure case:** a window answer holds a record whose citations all lie in
  the window's own units and that lacks a required string, when the record is
  the root or another object at a fixed location, or an item of an array keyed
  by fields. `AC-030`'s first sentence said such a record is sent back. The code
  passes it. The user chose this during development because those records carry
  on into other windows (by location or by key), so the code matched the second
  sentence ("a record that carries on into another window still passes") and
  contradicted the first.
- **Impact:** the acceptance condition was self-contradictory for these records,
  and the contract did not state what was built.
- **Evidence:** first-pass reproducer; DEV-013 notes; verification report row
  `AC-030` at blob `1b7c50ceacb2`.
- **Smallest correction:** Scoper states in `AC-030` which records the rule
  covers, matching the user's recorded choice.
- **Reassessment:** resolved. `AC-030` in scope blob `9ed5f961132e` (commit
  `82412a7`) now covers only an item of an array told apart by places whose
  places all lie in the window's own units, none a heading another window holds
  in its context. It names the records that pass without the field: an item
  citing such a heading, the root, a fixed-location object and an item of an
  array keyed by fields. Scoper kept the identifier. The obligation is the same
  one the code was built to, now stated without the contradiction, so keeping it
  is sound. The code at `e7cb408` (unchanged since `f719a2c`) matches it: the
  reproducer above gives one non-strict failure for the own-places item and none
  for the four exempt records, and Tester's new test shows the root and a
  fixed-location object are not sent back through a full projection run.

### F-002 — The technical design describes rules the user replaced during development

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** technical design (blob `0164047f9eb3`), sections "Projection
  `shape` and `required` (`AC-030`)", "Coverage (`AC-033` to `AC-035`)",
  "Interfaces and Contracts" (`walk_answer`, `MergedAnswers`), the strictness
  table's projection row, and Technical Acceptance Criteria `AC-030`;
  implementation `src/pydelity/projecting/validators.py:1252`, `:1763`
  (`comparison_words`), `:1931`; `src/pydelity/projecting/places.py:226-240`
  (`Window.shared_headings`), `:883`; `src/pydelity/projecting/merging.py:1762`
  (`MergedAnswers`).
- **Failure case:** the design said the window-own rule checks every record
  whose citations all lie in `window.units`, compared coverage words in
  `comparison_form` with punctuation, and kept `MergedAnswers.cited`. The code
  checks only items of arrays told apart by places, leaves out shared headings
  through `Window.shared_headings`, compares letters, marks and numbers only,
  and replaces `cited` with `covering` and `texts`.
- **Impact:** the design did not match the shipped behavior in three places.
- **Evidence:** first-pass reproducer; DEV-013 and DEV-015 Implementation Notes.
- **Smallest correction:** Architect records the three decisions in the design,
  with the Technical Acceptance Criteria and strictness table to match.
- **Reassessment:** resolved. Design blob `2c38c0b971ea` (commit `0096800`)
  records all three. Checked against the code at `e7cb408`:
  - Window-own rule: `Window.shared_headings` holds the window's units that some
    window's context holds, furniture left out, in reading order
    (`places.py:871-883`). `run_projection_checks` passes as own places every
    place whose unit (`within[0]`, or the place itself) is in `window.units` and
    not in `shared_headings` (`validators.py:1931-1939`). `_required_problems`
    checks only items with `item.by_places` that cite at least one place, all
    own (`_held_in_window`), fails only properties with no empty value, and
    marks each failure `strict=False` with the message the design describes. The
    root, fixed-location objects and keyed items are checked for key fields
    only. `walk_answer(value, *, own_places=None, schema)` matches the
    Interfaces entry. `_FILLING` asks such an item for every required field and
    names no shared heading, as the design now says on purpose. The design's
    parenthesis "`x-key` `"position"`" names the usual case; `_array_items` also
    treats an array with no or mixed `x-key` as told apart by places, the same
    rule the merge uses, which the scope's wording ("told apart by the places
    they cite") covers.
  - Word rule: `comparison_words` normalizes to NFC, drops each line's leading
    whitespace and one list marker, splits at whitespace and keeps characters of
    categories `L`, `M` and `N` (`_WORD_CATEGORIES = frozenset("LMN")`), leaving
    out a word with none. This matches the Coverage section.
  - `MergedAnswers` has `covering: frozenset[str]` and
    `texts: list[tuple[str, tuple[str, ...]]]` and no `cited`.
    `coverage_sections` takes `covering`, `markers`, `placements`, `places`,
    `texts` and `windows`, as the Interfaces entry lists.
  - The strictness table's projection row ("a required property under the
    window-own rule") and Technical Acceptance Criteria `AC-030` and `AC-034`
    match the code and the tests Tester cites.

## Questions, Limitations, and Later Dependencies

- `AC-037`, `AC-043`: permitted later dependencies on Documenter. Required
  evidence: the user guides describe the spelling-guide setting, multi-part
  captions, notation and ruby, partly cited places, the new hints and review
  issue (`AC-037`), and when a sent-back answer is kept, which failures stay
  strict, and the `model_kept` mark (`AC-043`).
- Developer edited two Documenter-owned guides (`guides/outputs.md`,
  `guides/projection.md`) to keep them true after the behavior changed. They
  read as accurate against the code inspected. Not a finding: Documenter owns
  them in its phase and should adopt or revise them under `AC-037`.
- The first pass noted that `_FILLING` asks a little more than the check
  enforces (it does not leave out shared headings). The corrected design now
  states this on purpose, and it never causes a wrong send-back. Closed.
- Not run by Reviewer: the wheel build, `scripts/smoke_installed_wheel.py` and
  Python 3.14, which CI runs. Tester recorded the same limit. Not material for
  this gate: no packaging, dependency or entry-point file changed in the cycle's
  range outside `src/` code already covered by the suite.
- Inspection is targeted at the changed logic and its callers, not every changed
  line of the cycle's 5,135 added lines. The rest rests on Tester evidence and
  the diagnostics above. Not material: each current AC has a direct test or
  inspection of the text it names, and no defect was found in the code read.
- No blocking user question.

## Progress and Conclusion

- First pass (on `f719a2c`): entry checks, inputs and range, Tester evidence,
  diagnostics, the inspections listed above, and the first `AC-030` reproducer.
  Raised F-001 (Scoper) and F-002 (Architect); routed F-001 to `SCOPING` as
  recovery frame 1.
- Recovery: Scoper corrected `AC-030` (`82412a7`), Architect recorded the three
  decisions (`0096800`), Developer rechecked DEV-013 and DEV-015 with no code
  change (`a071edd`), and Tester reverified in full with one new test
  (`e7cb408`), closing frame 1 with a `RESUME` to this state.
- This pass: compared every input with the first pass's identities. Only the
  scope, design, plan, verification report and one test file changed. No source
  changed, so the first pass's code reads and the evidence for unchanged ACs
  still apply. Rechecked F-001 and F-002 against the corrections and the code,
  reran the suite, doctests, lint, types and docstring coverage, and ran a new
  reproducer. Both findings are resolved. No new finding.
- Full Verification Boundary: the plan is `COMPLETE` with all 21 steps `DONE`
  and `Current Increment: NONE`, and the verification report is `COMPLETE` with
  `Assessment Purpose: FULL` for the current source and tests.
- Gate: passes. No open finding or material gap. Every current AC has a
  disposition: `AC-037` and `AC-043` are permitted later dependencies on
  Documenter, and every other AC is supported. Next: forward handoff to
  `DOCUMENTING` under `FULL_DELIVERABLE`.
- Summary: the work can move on to documentation. The two documents that
  describe the projection rules now match what the code does, the code did not
  change, and the tests and checks all pass. What remains is the user guides
  (`AC-037`, `AC-043`), which Documenter writes next, then final review and
  synchronization.
