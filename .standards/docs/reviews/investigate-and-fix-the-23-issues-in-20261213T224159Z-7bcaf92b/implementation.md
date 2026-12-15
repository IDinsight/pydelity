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
  `SYNCHRONIZING`, `Owner` `SCOPING`, `ResumeAt` `SYNCHRONIZING`, `RerunThrough`
  `REVIEWING_FINAL`), entered by `FORWARD` from `TESTING`. The frame holds the
  user's rework from real runs: issue 25 updated (headings, titles and labels
  get no whole-text field) and issue 28 added (pages with no guide lines get no
  rule to write drawn symbols). No outstanding obligations, `BlockedOn: NONE`.
  `STATE.md` at entry: blob `d3e2971f34ae`.
- Scope
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `df258a2ff572`, commit `42d7564`): current acceptance set `AC-001` to
  `AC-053` without `AC-024`, `AC-025` and `AC-047`, which are retired (replaced
  by `AC-046`, `AC-047` and `AC-052`). New since the last pass: `AC-050` to
  `AC-053`. No other condition's wording changed. Technical design
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `f0d4ae79e2d1`, commit `8c52c1f`): new section "Symbols on every page",
  the spelling-guide section's symbol sentences, "Schema rules for table rows
  and text split by language" (`AC-052`), technical criteria `AC-044`, `AC-050`,
  `AC-051` and `AC-052`, `AC-053` with no architectural impact, build steps 15
  and 16, Risks and Alternatives. Development plan
  `.standards/docs/development/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `2041023b55e6`, `Status: COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment: NONE`, `DEV-001` to `DEV-026` all `DONE`; `DEV-025` and
  `DEV-026` new, `DEV-017` reopened and done, `DEV-023` now maps `AC-046` and
  `AC-052`). Verification report
  `.standards/docs/verification/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `2aa4f44467ee`, `REVERIFY`, `Status: COMPLETE`,
  `Assessment Purpose: FULL`). Context `.standards/CONTEXT.md` (blob
  `3fb5c1416883`, unchanged). Documentation record (blob `925409b37b7b`) and
  final review report (blob `f083297ebc8c`, `COMPLETE` before this frame) read
  for context only. This report before this pass: blob `9750fdb14a82`.
- Repository: `HEAD` `48ae3e7` on `tz6/issues-to-fix`, clean working tree. The
  cycle's comparison range stays `e36f414..HEAD`. Since the last pass
  (`e820786`, which recorded the review of `139eff8`):
  `src/pydelity/extracting/prompts.py` (blob `e8b29feac9ba`, `DEV-025`) and
  `src/pydelity/proposing/prompts.py` (blob `f061faf1142a`, `DEV-026`), both in
  `9d2c6d4`; `tests/pydelity/extracting/test_extraction.py` (blob
  `902719fa29a8`, `48ae3e7`, the blob Tester recorded as uncommitted); the
  guides under `docs/` (`1e372fd`, Documenter, before `DEV-025` and `DEV-026`);
  `artifacts/issues_to_fix.md` (`0ca12df`, `4fc3905`); and `.template.env`
  (`0ca12df`). `pyproject.toml`, `uv.lock`, `justfile`, `scripts/` and
  `examples/` are unchanged.
- Unrelated change kept apart: `0ca12df`, the user's commit, adds an empty
  `GOOGLE_API_KEY=` line to `.template.env`. pydelity reads only
  `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` (`config/loading.py:32-35`), so the
  line changes no behavior and is outside this cycle's contract. Left as is.
- Environment: macOS (Darwin 27.2, arm64), Python 3.13.9 in the repository's
  `.venv` (synced from the unchanged `uv.lock`), pydantic-ai 2.69.0. Tools run
  from `.venv/bin/` directly.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent). User style `tony` loaded from
  `.standards/user-styles/reviewer/tony.md`.
- Inspected in this pass: the `9d2c6d4` and `48ae3e7` diffs in full;
  `_RULES_LAST`, "The whole page", `_SPELLING_GUIDE`,
  `_TEXT_FROM_IMAGE_WITH_GUIDE` and `_rules` (`extracting/prompts.py:157-262`,
  `:498-530`); the "Text printed more than once" paragraph of
  `proposer_instructions` (`proposing/prompts.py:510-531`); issue 25's update
  and issue 28 in `artifacts/issues_to_fix.md`, against the fixes they propose;
  the guides' symbol and whole-text sentences, for the Documenter dependency.
- Earlier inspections (first to third pass, kept in this report's history at
  blobs `45d7af681427` and `9750fdb14a82`) cover the code for `AC-001` to
  `AC-049`. They still apply where the code they read did not change; see
  Contract and Evidence Assessment.
- Session visibility: this chat holds none of the authoring conversations the
  agent can see. Client session and model metadata are not available, so
  freshness and model independence are not certified.

## Contract and Evidence Assessment

Tester evidence is the verification report's Acceptance Evidence table, run on
`9d2c6d4` plus the test change now committed unchanged in `48ae3e7`. Reviewer
diagnostics are under Checks and Results.

| Obligation / criterion                              | Assessed evidence                                                                                                                          | Current disposition                                                                               |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| AC-001 / probe agreement                            | Tester test; `_choose_text_numbers` read in the first pass                                                                                 | Supported                                                                                         |
| AC-002, AC-003 / survey prompt                      | Tester inspection                                                                                                                          | Supported                                                                                         |
| AC-004, AC-005 / spelling guide                     | Tester tests and inspection; `_SPELLING_GUIDE` read at `48ae3e7`: `DEV-025` removed one sentence and kept the guide's character rule       | Supported                                                                                         |
| AC-044 / symbols the stored text lacks              | Tester test (corrected); Reviewer script: guided rules hold the guide's sentence once and the Text paragraph's symbol sentence once        | Supported                                                                                         |
| AC-050 / symbols on every page                      | Tester test (new) and corrected test; Reviewer script on guided, rated-`none` and setting-off pages, extractor and verifier                | Supported                                                                                         |
| AC-051 / a field's prompt keeps its symbols         | Tester executed inspection; Reviewer script: field line holds the sentence once, before "A choice field lists its options", on all six     | Supported                                                                                         |
| AC-006 / guide setting                              | Tester tests; default `True` in `config/schemas.py:323`                                                                                    | Supported                                                                                         |
| AC-045 / guide-off rules without lines              | Tester tests; Reviewer script: a rated-`none` page's prompts equal the setting-off ones and name no guide; `_rules` unchanged              | Supported                                                                                         |
| AC-007, AC-008, AC-009, AC-010 / notation           | Tester tests and inspection; Notation paragraph unchanged                                                                                  | Supported                                                                                         |
| AC-011 / table rule                                 | Tester test; `_table_problems` read in the first pass                                                                                      | Supported                                                                                         |
| AC-012 / dedupe                                     | Tester test; `read_lines` read in the first pass                                                                                           | Supported                                                                                         |
| AC-013, AC-015 / crop margin, hidden fields         | Tester tests                                                                                                                               | Supported                                                                                         |
| AC-014 / `text_outside_box`                         | Tester test; `check_text_outside_box` read in the first pass                                                                               | Supported                                                                                         |
| AC-016, AC-017, AC-018 / caption lists              | Tester tests; `_item`, `check_captions`, `link_captions` read in the first pass                                                            | Supported                                                                                         |
| AC-019, AC-020 / page breaks                        | Tester test and inspection                                                                                                                 | Supported                                                                                         |
| AC-021, AC-022, AC-026, AC-027 / schema text        | Tester inspection; `DEV-026` changed only the whole-text sentence (diff read)                                                              | Supported                                                                                         |
| AC-046 / schema table rows                          | Tester executed inspection; Reviewer script: the full-width sentence once in both schema forms                                             | Supported                                                                                         |
| AC-052 / whole-text field                           | Tester executed inspection; Reviewer script: the sentence naming a heading, a title, a label, a table cell and a figure's text, both forms | Supported                                                                                         |
| AC-023 / `section_left_out`                         | Tester test                                                                                                                                | Supported                                                                                         |
| AC-028, AC-029 / merge order                        | Tester test; `_sorted`, `_combined` read in the first pass                                                                                 | Supported                                                                                         |
| AC-030 / window-own `required`                      | Tester tests; second-pass reproducer and reads; projection validators unchanged since                                                      | Supported                                                                                         |
| AC-031, AC-032 / projection prompt                  | Tester inspection; `_TABLE_ROWS` unchanged                                                                                                 | Supported                                                                                         |
| AC-033, AC-034 / coverage                           | Tester test and doctest; second-pass reads; unchanged since                                                                                | Supported                                                                                         |
| AC-035 / `section_uncited`                          | Tester tests                                                                                                                               | Supported                                                                                         |
| AC-049 / projection output on OpenAI                | Tester test (request bodies); third-pass reads of `structured_output`, both agents and pydantic-ai's mapping; unchanged since              | Supported                                                                                         |
| AC-036 / no regressions                             | Tester `just lint` and `just test` on `9d2c6d4` plus the test change; Reviewer reruns on `48ae3e7`                                         | Supported                                                                                         |
| AC-037 / user guides                                | None in this phase                                                                                                                         | Permitted later dependency: Documenter                                                            |
| AC-038 / keep a repeated answer                     | Tester tests; `RetryRule` and every step's output validator read in the first pass; unchanged since                                        | Supported                                                                                         |
| AC-039 / strict failures                            | Tester tests; non-strict sites matched to the design's table in the first and second pass                                                  | Supported                                                                                         |
| AC-040 / retry message                              | Tester tests; `failure_groups` read in the first pass                                                                                      | Supported                                                                                         |
| AC-041 / marks                                      | Tester tests; `judge` and `mark_kept` read in the first pass                                                                               | Supported                                                                                         |
| AC-042 / verifier corrections                       | Tester tests; verifier paths read in the first pass                                                                                        | Supported                                                                                         |
| AC-043 / retry rule in the guides                   | None in this phase                                                                                                                         | Permitted later dependency: Documenter                                                            |
| AC-048 / changed rules in the guides                | None in this phase                                                                                                                         | Permitted later dependency: Documenter                                                            |
| AC-053 / symbol rules in the guides                 | None in this phase                                                                                                                         | Permitted later dependency: Documenter                                                            |
| Constraints: versions, compatibility, process words | `git diff 139eff8 HEAD -U0 -- src scripts docs examples` added lines grepped                                                               | Supported: no `PROMPT_VERSION`, `PROBE_VERSION` or `schema_version` change, no compatibility code |

Retired `AC-024`, `AC-025` and `AC-047` are history only; `AC-046` and `AC-052`
replace them.

What each new or changed row rests on:

- `AC-050`: the Text paragraph of `_RULES_LAST` now ends "Write every symbol the
  image shows, with the character the image shows, such as a check box, an
  arrow, a pointer or a star drawn as a graphic." `_rules` puts `_RULES_LAST` in
  every request's rules, guided or not, and the extractor and the verifier both
  build their rules through `_rules`, so a scan, a page with unreadable stored
  text and a page with the setting off all get it. "The whole page" still says
  "Ignore drawn lines and rules". The sentence appears once in every message.
- `AC-051`: the field line of the Content paragraph now holds "The prompt keeps
  the symbols printed with it, such as a pointer to the entry space." before "A
  choice field lists its options." Prompt text, in the same `_RULES_LAST`.
- `AC-044`: `_SPELLING_GUIDE` lost only "Write every symbol the image shows."
  and keeps "A symbol the stored text lacks, such as a check box, an arrow or a
  star drawn as a graphic, is still written, with the character the image
  shows." The rules a guided request gets therefore still say both things
  `AC-044` asks: the Text paragraph says every symbol is written, and the guide
  paragraph says a symbol the stored text lacks is still written. This is how
  the design's technical criterion reads `AC-044` after the move.
- `AC-045`: the guide-off rules gain the two new sentences and still name no
  guide. A page rated `none` with the setting on gets prompts equal to the
  setting-off ones, for both models.
- `AC-052`: the whole-text sentence now names "a heading, a title, a label, a
  table cell or a figure's text". No other sentence of the paragraph changed,
  and the one string serves both forms of `proposer_instructions`.
- The changes match the fixes `artifacts/issues_to_fix.md` proposes for issue
  25's update and issue 28, the optional field-prompt sentence included, which
  the scope took up as `AC-051`.

Evidence kept from earlier passes: every row whose code did not change since
`139eff8` rests on earlier reads and on Tester results that the reruns below
repeat with the same outcome. The changes since touch three paragraphs of page
extraction's rules and one sentence of the schema prompt. Of the earlier rows,
only `AC-004`, `AC-005`, `AC-044`, `AC-045` and `AC-046` share that text, and
each was checked again.

## Checks and Results

All from the repository root on `48ae3e7` with a clean tree, 2026-12-15.

- `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 585 passed, 71
  warnings, exit 0.
  `.venv/bin/pytest -q -p no:cacheprovider --doctest-modules src`: 100 passed, 1
  skipped, exit 0. Coverage and the badge were not written (Tester's `just test`
  run covers those).
- `.venv/bin/ruff check --no-fix examples scripts src tests`: "All checks
  passed!". `ruff format --check` on the same paths: 154 files already
  formatted. `ty check`: "All checks passed!".
  `interrogate --generate-badge "$TMPDIR" examples scripts src tests`: passed,
  100.0%, badge written outside the repository. `git status --short` afterward:
  empty.
- Prompt script,
  `/private/tmp/claude-501/s/578279669267/scratchpad/inspect_rules.py`, run with
  `.venv/bin/python -I`. It builds the extractor's and the verifier's system
  messages for a guided page (guide line "Total due"), a page rated `none` with
  the setting on, and a page with the setting off, using the test suite's
  default page context, and both forms of `proposer_instructions(None)`.
  Results: in all six page messages the Text paragraph holds the `AC-050`
  sentence, "Write every symbol the image shows" appears once, the field line
  holds the `AC-051` sentence once before "A choice field", and "Ignore drawn
  lines and rules" stays. The guide's `AC-044` sentence appears once in the two
  guided messages and in no other. Only the guided messages name the spelling
  guide, and the rated-`none` messages equal the setting-off ones. Both schema
  forms hold the `AC-052` sentence and the full-width row sentence once each.
- `node .standards/bin/check.mjs` at entry: 4 problems, all in this report
  (`COMPLETE` without `AC-050` to `AC-053`). Fixed by this pass; result before
  handoff under Progress and Conclusion.
- Grep of added lines in
  `git diff 139eff8 HEAD -U0 -- src scripts docs examples` for `PROMPT_VERSION`,
  `PROBE_VERSION`, `schema_version`, step, acceptance and finding IDs,
  `STANDARDS`, the issues file, "backward", "legacy", "deprecat" and "alias": no
  match.
- Not run by Reviewer: `just lint` as a recipe (its pieces above cover the
  Python checks; Tester's run covers reference pages, markdownlint and zizmor),
  the wheel build, `scripts/smoke_installed_wheel.py` and Python 3.14, which CI
  runs. No request to a provider, as the scope requires.
- Superseded: the third pass's runs on `139eff8` (584 passed; lint clean),
  replaced by the runs above. The third pass's strict-mode scan still holds,
  since no answer type and no `structured_output` call changed.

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
  (blob `df258a2ff572`) and the projection validators are unchanged since, so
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
  current design (blob `f0d4ae79e2d1`) keeps those sections unchanged, and the
  code they describe is unchanged since, so the resolution stands.

## Questions, Limitations, and Later Dependencies

- `AC-037`, `AC-043`, `AC-048`, `AC-053`: permitted later dependencies on
  Documenter, which this frame reruns next. Required evidence: the guides
  describe the spelling-guide setting, multi-part captions, notation and ruby,
  partly cited places, the new hints and review issue (`AC-037`); when a
  sent-back answer is kept, which failures stay strict, and the `model_kept`
  mark (`AC-043`); the rules as changed for issues 24 to 26 (`AC-048`); and that
  extraction writes every symbol the image shows on every page, with or without
  the spelling guide, and that a field's prompt keeps its printed symbols
  (`AC-053`). The guides last changed in `1e372fd`, before `DEV-025` and
  `DEV-026`. `docs/src/content/docs/guides/page-extraction.md:266` states the
  every-symbol rule in the spelling-guide part, and
  `docs/src/content/docs/guides/domain-schema.md:161-162` gives only a table
  cell and a figure's text as examples of the whole-text field.
- On a guided page the Text paragraph says to write a symbol "with the character
  the image shows", while the guide paragraph says the guide decides which
  symbol each character is (`AC-005`). Not a finding: the scope sets both
  wordings, the guide paragraph comes last and is the narrower rule, and the
  guided "Text from the image" paragraph hands the characters of the page's text
  to it. Whether a model weighs them that way shows only in real runs, which the
  scope leaves to the user.
- Whether models now keep drawn pointers on scans (issue 28) and give headings
  and titles a whole-text field (issue 25) depends on the model. The prompt text
  is verified here; issue 28's check runs each form twice because results vary
  from run to run. These real runs are the user's to make.
- The estimate's guide sizing in `request_sizes` has no test, as Tester records.
  Not material: it is a design detail of the cost estimate, not an acceptance
  condition, and `DEV-025` changed only the text it measures.
- Not run by Reviewer: the wheel build, `scripts/smoke_installed_wheel.py` and
  Python 3.14, which CI runs. Not material: no packaging, dependency or
  entry-point file changed.
- Inspection is targeted at the changed text and its callers. The rest rests on
  Tester evidence and the diagnostics above. Not material: each current AC has a
  direct test or an inspection of the text it names, and no defect was found in
  the code read.
- No blocking user question.

## Progress and Conclusion

- First pass (on `f719a2c`): raised F-001 (Scoper) and F-002 (Architect); routed
  F-001 to `SCOPING` as an earlier recovery frame 1, which closed with a
  `RESUME` here.
- Second pass (on `e7cb408`): resolved F-001 and F-002, no new finding, gate
  passed, forward handoff to `DOCUMENTING` (`88967d1`).
- Third pass (on `139eff8`, under a frame 1 opened by final review for issues 24
  to 27): no new finding, gate passed, forward handoff to `DOCUMENTING`
  (`e820786`). Documentation and final review followed, final review passed, and
  the cycle reached `SYNCHRONIZING`.
- Current frame 1: the user's rework for issue 25's update and issue 28. Scoper
  added `AC-050` to `AC-053` and retired `AC-047` for `AC-052` (`42d7564`),
  Architect added build steps 15 and 16 (`8c52c1f`), Developer built `DEV-025`
  and `DEV-026` and reran `DEV-017` (`9d2c6d4`), and Tester reverified in full
  with one new and one corrected test (`48ae3e7`).
- This pass: compared every input with the third pass's identities; reconciled
  the whole current acceptance set, including the four new IDs and the retired
  `AC-047`; read both code changes and how `_rules` places them; built the
  prompts for guided, unguided and setting-off pages and both schema forms;
  reran the suite, doctests, ruff, `ty` and interrogate. No new finding.
- Full Verification Boundary: the plan is `COMPLETE` with all 26 steps `DONE`
  and `Current Increment: NONE`, and the verification report is `COMPLETE` with
  `Assessment Purpose: FULL` for `48ae3e7`'s source and tests.
- `node .standards/bin/check.mjs` before handoff: "STANDARDS check passed.",
  exit 0.
- Gate: passes. No open finding or material gap. Every current AC has a
  disposition: `AC-037`, `AC-043`, `AC-048` and `AC-053` are permitted later
  dependencies on Documenter, and every other AC is supported. Next: forward
  handoff to `DOCUMENTING`, which this frame's rerun reaches before its
  `RerunThrough` (`REVIEWING_FINAL`); the frame stays on the stack and returns
  to `SYNCHRONIZING` after final review.
- Summary: the work can move on to documentation. Every page now gets the rule
  to write symbols drawn as graphics, scans included, and a form field's prompt
  keeps its printed symbols, such as a pointer. The spelling guide keeps only
  its sentence on symbols the stored text lacks, so the rule is stated once. The
  schema prompt now names headings, titles and labels for the whole-text field.
  Tests and checks all pass. Not checked here: real runs on the issue PDFs,
  which are the user's to make, and the guides, which Documenter updates next.
