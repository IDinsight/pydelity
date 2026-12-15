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
  `BROWNFIELD`. This pass is a rerun under recovery frame 1 (`From`
  `REVIEWING_FINAL`, `Owner` `SCOPING`, `ResumeAt` `REVIEWING_FINAL`,
  `RerunThrough` `DOCUMENTING`), entered by `FORWARD` from `TESTING`. The frame
  holds final review
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/final-deliverable.md#F-001`
  and `#F-002` and the user's rework adding issues 24 to 27. No outstanding
  obligations, `BlockedOn: NONE`. `STATE.md` at entry: blob `542b8ecf882a`.
- Scope
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `ced38a81134f`, commit `367a468`): current acceptance set `AC-001` to
  `AC-049` without `AC-024` and `AC-025`, which are retired (replaced by
  `AC-046` and `AC-047`). New since the last pass: `AC-044` to `AC-049`. No
  other condition's wording changed. Technical design
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `56db3d07e1fb`, commit `6135156`): spelling-guide rules chosen by the
  guide lines sent, "Schema rules for table rows and text split by language",
  "Projection's answer format on OpenAI", Interfaces, technical criteria
  `AC-044` to `AC-047` and `AC-049`, build steps 12 to 14, Risks and
  Alternatives. Development plan
  `.standards/docs/development/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `9c29b2f74f26`, `Status: COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment: NONE`, `DEV-001` to `DEV-024` all `DONE`; `DEV-022` to
  `DEV-024` new, `DEV-017` reopened and done). Verification report
  `.standards/docs/verification/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `32ceb1c3e0fd`, `REVERIFY`, `Status: COMPLETE`,
  `Assessment Purpose: FULL`). Context `.standards/CONTEXT.md` (blob
  `3fb5c1416883`, unchanged). Documentation record (blob `dd80a2a0deea`) and
  final review report read for context only. This report before this pass: blob
  `45d7af681427`.
- Repository: `HEAD` `139eff8` on `tz6/issues-to-fix`, clean working tree. The
  cycle's comparison range stays `e36f414..HEAD`. Since the last pass
  (`88967d1`, which recorded the review of `e7cb408`): `extracting/prompts.py`,
  `extracting/extraction.py`, `extracting/llm.py` (`62599b9`, `DEV-022`),
  `proposing/prompts.py` (`e8e7eb5`, `DEV-023`), `providers/factory.py`,
  `projecting/agents.py` (`f88cb38`, `DEV-024`), the `_issue_place` docstring in
  `pipeline/runner.py` and the guides under `docs/` (`210159a`, Documenter),
  `artifacts/issues_to_fix.md`, and two test files (`139eff8`:
  `tests/pydelity/extracting/test_extraction.py` blob `dd1f8a0bb7ef`,
  `tests/pydelity/projecting/test_projection.py` blob `6b30ff72c0dc`, the blobs
  Tester recorded as uncommitted). `pyproject.toml`, `uv.lock`, `justfile`,
  `scripts/` and `examples/` are unchanged (`git diff --quiet`, exit 0).
- Environment: macOS (Darwin 27.2, arm64), Python 3.13.9 in the repository's
  `.venv` (synced from the unchanged `uv.lock`), pydantic-ai 2.69.0. Tools run
  from `.venv/bin/` directly.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent). User style `tony` loaded from
  `.standards/user-styles/reviewer/tony.md`.
- Inspected in this pass: the `62599b9`, `e8e7eb5` and `f88cb38` diffs in full;
  `_rules`, `_page_text`, `_SPELLING_GUIDE`, `_HINTS_WITH_GUIDE` and
  `_TEXT_FROM_IMAGE_WITH_GUIDE` (`extracting/prompts.py:244-505`); both callers
  of `extract_page` and `verify_page` (`extracting/llm.py:320`, `:386-392`) and
  `guide_lines` (`extracting/text_layer.py:227-255`); `request_sizes` and
  `_guide_chars` (`extracting/extraction.py:402-426`, `:1380-1430`) and where
  the context's `text_quality` comes from (`:1230`); every `structured_output`
  call in `src/pydelity`; pydantic-ai's `NativeOutput` and the Responses model's
  `_map_json_schema`; the proposal's "Table rows" and "Text printed more than
  once" paragraphs beside projection's `_TABLE_ROWS`
  (`proposing/prompts.py:510-547`, `projecting/prompts.py:193-201`); the new and
  corrected tests in `139eff8`.
- Earlier inspections (first and second pass, listed in this report's history at
  blob `45d7af681427`) cover the code for `AC-001` to `AC-043`. They still apply
  where the code they read did not change; see Contract and Evidence Assessment.
- Session visibility: this chat holds none of the authoring conversations the
  agent can see. Client session and model metadata are not available, so
  freshness and model independence are not certified.

## Contract and Evidence Assessment

Tester evidence is the verification report's Acceptance Evidence table, run on
`f88cb38` plus the test changes now committed unchanged in `139eff8`. Reviewer
diagnostics are under Checks and Results.

| Obligation / criterion                              | Assessed evidence                                                                                                                                                   | Current disposition                                                                               |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| AC-001 / probe agreement                            | Tester test; `_choose_text_numbers` read in the first pass                                                                                                          | Supported                                                                                         |
| AC-002, AC-003 / survey prompt                      | Tester inspection                                                                                                                                                   | Supported                                                                                         |
| AC-004, AC-005 / spelling guide                     | Tester tests (guided request test corrected for the new opening); `_SPELLING_GUIDE` and `_rules` read at `139eff8`                                                  | Supported                                                                                         |
| AC-044 / symbols the stored text lacks              | Tester test `test_a_page_s_rules_name_the_spelling_guide_only_when_it_sends_guide_lines`; `_SPELLING_GUIDE` read                                                    | Supported                                                                                         |
| AC-006 / guide setting                              | Tester tests; default `True` in `config/schemas.py:323`                                                                                                             | Supported                                                                                         |
| AC-045 / guide-off rules without lines              | Tester tests (unit and a full run on OpenAI); `_rules(guided=…)`, both callers and `guide_lines` read; `request_sizes` read                                         | Supported                                                                                         |
| AC-007, AC-008, AC-009, AC-010 / notation           | Tester tests and inspection; `_RULES_LAST` unchanged                                                                                                                | Supported                                                                                         |
| AC-011 / table rule                                 | Tester test; `_table_problems` read in the first pass                                                                                                               | Supported                                                                                         |
| AC-012 / dedupe                                     | Tester test; `read_lines` read in the first pass                                                                                                                    | Supported                                                                                         |
| AC-013, AC-015 / crop margin, hidden fields         | Tester tests                                                                                                                                                        | Supported                                                                                         |
| AC-014 / `text_outside_box`                         | Tester test; `check_text_outside_box` read in the first pass                                                                                                        | Supported                                                                                         |
| AC-016, AC-017, AC-018 / caption lists              | Tester tests; `_item`, `check_captions`, `link_captions` read in the first pass                                                                                     | Supported                                                                                         |
| AC-019, AC-020 / page breaks                        | Tester test and inspection                                                                                                                                          | Supported                                                                                         |
| AC-021, AC-022, AC-026, AC-027 / schema text        | Tester inspection; `DEV-023` changed no sentence of these rules (diff read)                                                                                         | Supported                                                                                         |
| AC-046 / schema table rows                          | Tester executed inspection of both prompt forms; "Table rows" read beside `_TABLE_ROWS`                                                                             | Supported                                                                                         |
| AC-047 / whole-text field                           | Tester executed inspection; "Text printed more than once" read                                                                                                      | Supported                                                                                         |
| AC-023 / `section_left_out`                         | Tester test                                                                                                                                                         | Supported                                                                                         |
| AC-028, AC-029 / merge order                        | Tester test; `_sorted`, `_combined` read in the first pass                                                                                                          | Supported                                                                                         |
| AC-030 / window-own `required`                      | Tester tests; second-pass reproducer and reads; projection validators unchanged since                                                                               | Supported                                                                                         |
| AC-031, AC-032 / projection prompt                  | Tester inspection; `_TABLE_ROWS` unchanged                                                                                                                          | Supported                                                                                         |
| AC-033, AC-034 / coverage                           | Tester test and doctest; second-pass reads; unchanged since                                                                                                         | Supported                                                                                         |
| AC-035 / `section_uncited`                          | Tester tests                                                                                                                                                        | Supported                                                                                         |
| AC-049 / projection output on OpenAI                | Tester test `test_projection_asks_openai_for_its_answers_with_strict_mode_off` (request bodies); `structured_output`, both agents, pydantic-ai's mapping read; scan | Supported                                                                                         |
| AC-036 / no regressions                             | Tester `just lint` and `just test` on `f88cb38` plus the tests; Reviewer reruns on `139eff8`                                                                        | Supported                                                                                         |
| AC-037 / user guides                                | None in this phase                                                                                                                                                  | Permitted later dependency: Documenter                                                            |
| AC-038 / keep a repeated answer                     | Tester tests; `RetryRule` and every step's output validator read in the first pass; `DEV-024` changed only the projection agents' `output_type`                     | Supported                                                                                         |
| AC-039 / strict failures                            | Tester tests; non-strict sites matched to the design's table in the first and second pass                                                                           | Supported                                                                                         |
| AC-040 / retry message                              | Tester tests; `failure_groups` read in the first pass                                                                                                               | Supported                                                                                         |
| AC-041 / marks                                      | Tester tests; `judge` and `mark_kept` read in the first pass                                                                                                        | Supported                                                                                         |
| AC-042 / verifier corrections                       | Tester tests; verifier paths read in the first pass                                                                                                                 | Supported                                                                                         |
| AC-043 / retry rule in the guides                   | None in this phase                                                                                                                                                  | Permitted later dependency: Documenter                                                            |
| AC-048 / changed rules in the guides                | None in this phase                                                                                                                                                  | Permitted later dependency: Documenter                                                            |
| Constraints: versions, compatibility, process words | `git diff 88967d1 HEAD -- src scripts docs examples` grepped; earlier grep of `e36f414..` in the first pass                                                         | Supported: no `PROMPT_VERSION`, `PROBE_VERSION` or `schema_version` change, no compatibility code |

Retired `AC-024` and `AC-025` are history only; `AC-046` and `AC-047` replace
them.

What each new row rests on:

- `AC-044`: the guide paragraph now holds "Write every symbol the image shows. A
  symbol the stored text lacks, such as a check box, an arrow or a star drawn as
  a graphic, is still written, with the character the image shows." It sits
  after the rule that the guide decides a symbol's character and before the
  notation rule, so `AC-005` (stored character, image decides the count) still
  holds. Tester's test finds the sentence once in each prompt's rules.
- `AC-045`: `_rules` now takes `guided`, which `extract_page` and `verify_page`
  set from `bool(guide)`. Both callers in `extracting/llm.py` pass
  `guide_lines(page_text, context=context)` from the same page, so the extractor
  and the verifier of one page always get the same form. No other part of the
  rules, the user message or the verifier's own paragraphs names the guide (grep
  of `extracting/prompts.py`). Tester shows both prompts equal the setting-off
  ones for a page rated `none` in a full OpenAI run and for a good page whose
  line sanitizes to nothing. `request_sizes` gives a page the guide's rules
  through a one-line stand-in only when `_guide_chars` counts its text, from the
  same `text.quality` the context gets (`extraction.py:1230`). A good page whose
  lines all sanitize away is still sized with the guide's rules and its measured
  text, so its estimate runs high; this rare case changes no request.
- `AC-046`, `AC-047`: prompt text only. The added sentence "A row whose only
  cell spans the whole table, such as a group label, stays one cell." appears
  word for word in projection's `_TABLE_ROWS`, after the repeat rule, and the
  closing sentence asks for "each of these rules, the full-width row included".
  The whole-text paragraph names "a table cell or a figure's text" and lines
  that alternate between languages. Both paragraphs are in the one string that
  `proposer_instructions` builds for both of its forms.
- `AC-049`: `structured_output` passes `strict` to `NativeOutput` unchanged and
  ignores it for prompted output. Only the projector's and the projection
  verifier's calls pass it (grep of every `structured_output(` call).
  pydantic-ai's Responses model writes `o.strict` into `text.format`, which is
  what Tester's test reads from the request bodies: `strict: false` for
  `WindowAnswer` and `WindowVerifierVerdict`, `true` for the other steps'
  answers.

Evidence kept from earlier passes: every row whose code did not change since
`e7cb408` rests on reads from the first and second pass and on Tester results
that the reruns below repeat with the same outcome. The changes since touch only
the guide rules, the estimate's prompt sizes, two schema prompt paragraphs,
projection's output request and a docstring, none of which those rows depend on
apart from `AC-004` and `AC-005`, which were read again.

## Checks and Results

All from the repository root on `139eff8` with a clean tree, 2026-12-15.

- `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 584 passed,
  exit 0. `.venv/bin/pytest -q -p no:cacheprovider --doctest-modules src`: 100
  passed, 1 skipped, exit 0. Coverage and the badge were not written (Tester's
  `just test` run covers those).
- `.venv/bin/ruff check --no-fix examples scripts src tests`: "All checks
  passed!". `ruff format --check` on the same paths: 154 files already
  formatted. `ty check`: "All checks passed!".
  `interrogate --generate-badge "$TMPDIR" examples scripts src tests`: passed,
  100.0%, badge written outside the repository. `git status --short` afterward:
  empty.
- `node .standards/bin/check.mjs` at entry: 6 problems, all in this report
  (`COMPLETE` without `AC-044` to `AC-049`). Fixed by this pass; result before
  handoff under Progress and Conclusion.
- Strict-mode scan, `/tmp/claude-501/strict_scan.py`, run with
  `.venv/bin/python -I`. For each of the 13 answer types given to
  `structured_output`, it runs pydantic-ai's `OpenAIJsonSchemaTransformer` with
  `strict=None` and lists sub-schemas that accept any JSON (`{}`). Only
  `WindowAnswer` and `WindowVerifierVerdict` are both counted as fitting strict
  mode and hold such a value; those are the two agents that now pass
  `strict=False`. `ProposalAnswer` holds one too but is already counted as not
  fitting, so its request goes with strict off, as `AC-049` says of the schema
  step. Every other type has no free-form value. So no other agent has issue
  27's cause.
- Grep of `git diff 88967d1 HEAD -- src scripts docs examples` for added
  `PROMPT_VERSION`, `PROBE_VERSION`, `schema_version`, step or acceptance IDs,
  `STANDARDS`, the issues file, "backward", "legacy", "deprecat" and "alias": no
  match.
- Not run by Reviewer: `just lint` as a recipe (its pieces above cover the
  Python checks; Tester's run covers reference pages, markdownlint and zizmor),
  the wheel build, `scripts/smoke_installed_wheel.py` and Python 3.14, which CI
  runs. No request to a provider, as the scope requires.
- Superseded: the second pass's runs on `e7cb408` (581 passed; lint clean),
  replaced by the runs above. The second pass's `AC-030` reproducer still holds,
  since the projection validators and places have not changed.

## Findings

No material findings in this pass. The two findings below are from earlier
passes and stay resolved.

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
- **Reassessment:** resolved in the second pass. `AC-030` in scope blob
  `9ed5f961132e` (commit `82412a7`) covers only an item of an array told apart
  by places whose places all lie in the window's own units, none a heading
  another window holds in its context, and names the records that pass without
  the field. The code (unchanged since `f719a2c`) matches it: the second pass's
  reproducer gave one non-strict failure for the own-places item and none for
  the four exempt records. `AC-030`'s wording is unchanged in the current scope
  (blob `ced38a81134f`) and the projection validators are unchanged since, so
  the resolution stands.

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
- **Reassessment:** resolved in the second pass against design blob
  `2c38c0b971ea` (commit `0096800`), checked against the code at `e7cb408`: the
  window-own rule, the word rule and the `MergedAnswers` fields all matched. The
  current design (blob `56db3d07e1fb`) keeps those sections unchanged, and the
  code they describe is unchanged since, so the resolution stands.

## Questions, Limitations, and Later Dependencies

- `AC-037`, `AC-043`, `AC-048`: permitted later dependencies on Documenter,
  which this frame reruns next. Required evidence: the guides describe the
  spelling-guide setting, multi-part captions, notation and ruby, partly cited
  places, the new hints and review issue (`AC-037`); when a sent-back answer is
  kept, which failures stay strict, and the `model_kept` mark (`AC-043`); and
  the rules as changed for issues 24 to 26: a symbol the stored text lacks is
  written, a page with no guide lines gets the guide-off rules, both steps keep
  a full-width row as one cell, and a whole-text field for any text split by
  language (`AC-048`). The guides Documenter wrote in `210159a` predate issues
  24 to 26, and final review found that `domain-schema.md` and `projection.md`
  state both of the old row rules.
- Final review's
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/final-deliverable.md#F-001`
  and `#F-002` stay with final review, which owns their status when the frame
  resumes there. For that review: the code now states one full-width row rule in
  both prompts (`AC-046`), and the guide's rules write a symbol the stored text
  lacks and reach only pages that send guide lines (`AC-044`, `AC-045`). Whether
  the model now keeps the symbols, and whether OpenAI accepts the non-strict
  request, is shown only by the user's own runs, which the scope places outside
  acceptance.
- The estimate's guide sizing in `request_sizes` has no test, as Tester records.
  Not material: it is a design detail of the cost estimate, not an acceptance
  condition, and the code read matches the design.
- With the setting on, a page rated `none` now sends the same requests as with
  it off, but the setting is still part of its fingerprint (`AC-006`), so
  turning the setting off reruns such pages with unchanged requests. Not
  material: `AC-006` puts the setting in the fingerprint, and a rerun costs only
  money the user chose to spend by changing a setting.
- Not run by Reviewer: the wheel build, `scripts/smoke_installed_wheel.py` and
  Python 3.14, which CI runs. Tester and Developer record the same limit. Not
  material: no packaging, dependency or entry-point file changed.
- Inspection is targeted at the changed logic and its callers. The rest rests on
  Tester evidence and the diagnostics above. Not material: each current AC has a
  direct test or an inspection of the text it names, and no defect was found in
  the code read.
- No blocking user question.

## Progress and Conclusion

- First pass (on `f719a2c`): raised F-001 (Scoper) and F-002 (Architect); routed
  F-001 to `SCOPING` as recovery frame 1, which closed with a `RESUME` here.
- Second pass (on `e7cb408`): resolved F-001 and F-002, no new finding, gate
  passed, forward handoff to `DOCUMENTING` (`88967d1`). Documentation and final
  review followed; final review opened the current frame 1 for its F-001 and
  F-002, and the user added issues 24 to 27.
- Recovery so far: Scoper added `AC-044` to `AC-049` and retired `AC-024` and
  `AC-025` (`367a468`), Architect added build steps 12 to 14 (`6135156`),
  Developer built `DEV-022` to `DEV-024` and reran `DEV-017` (`62599b9`,
  `e8e7eb5`, `f88cb38`), and Tester reverified in full with three new tests and
  one corrected test (`139eff8`).
- This pass: compared every input with the second pass's identities; reconciled
  the whole current acceptance set, including the six new and two retired IDs;
  read the three code commits and their callers; checked the OpenAI request
  mapping in pydantic-ai and scanned every agent's answer type for issue 27's
  cause; reran the suite, doctests, ruff, `ty` and interrogate. No new finding.
- Full Verification Boundary: the plan is `COMPLETE` with all 24 steps `DONE`
  and `Current Increment: NONE`, and the verification report is `COMPLETE` with
  `Assessment Purpose: FULL` for `139eff8`'s source and tests.
- `node .standards/bin/check.mjs` before handoff: "STANDARDS check passed.",
  exit 0.
- Gate: passes. No open finding or material gap. Every current AC has a
  disposition: `AC-037`, `AC-043` and `AC-048` are permitted later dependencies
  on Documenter, and every other AC is supported. Next: forward handoff to
  `DOCUMENTING`, which is this frame's `RerunThrough`; the frame stays on the
  stack and returns to `REVIEWING_FINAL` after Documenter.
- Summary: the work can move on to documentation. The code for issues 24 to 27
  does what the scope asks: the spelling guide tells the model to keep printed
  symbols the stored text lacks and is left out of pages that send no guide
  lines, the schema prompt gives the same rule for a full-width table row as
  projection, figure text split by language gets a whole-text field, and
  projection asks OpenAI for its answers with strict mode off. The tests and
  checks all pass. Not checked here: real runs on the issue PDFs, which are the
  user's to make, and the guides, which Documenter updates next.
