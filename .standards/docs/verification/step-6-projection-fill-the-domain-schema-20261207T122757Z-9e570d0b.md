<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Verification Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Mode`: `REVERIFY` `Status`:
`COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Reason: REVERIFY as a rerun through `TESTING` on recovery frame 1 (final
  review `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005` to `#F-008`, from `REVIEWING_FINAL`, owner `ARCHITECTING`,
  `RerunThrough` `DOCUMENTING`, `ResumeAt` `REVIEWING_FINAL`). The Architect's
  route reruns Developer, Tester, implementation Reviewer and Documenter, so the
  next state is a Reviewer state and the purpose is `FULL`. This conversation
  began with the Tester invocation and holds no Developer history; the
  assessment is reconstructed from persisted files and the repository.
- Scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `482815d293b4`, unchanged): AC-001 to AC-036, AC-038, AC-041 to AC-050;
  AC-037, AC-039 and AC-040 retired.
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `5768498b8ec7`; revised in `6885da5` and `04f71e5`): page furniture
  placed by its own entry or a box's is sent, one copy of repeated text per
  path; every window gets its pages' furniture as context; figure descriptions
  in window lines; keyed-record context through `$ref` and always for arrays
  told apart by key fields; `shape`'s way-down rule and records-only-the-window-
  gives rule; at a window's node only its entry's units identify an item,
  context headings only above it, furniture never. New technical acceptance
  criteria under AC-001, AC-002, AC-011, AC-013 and AC-016.
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `3e2e9436c82c`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-022 `DONE`.
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`), final-deliverable
  review (findings `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005` to `#F-008`, read as the defects being corrected),
  implementation review and documentation record: inputs only. User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`).
- Source: branch `tz6/step6` at HEAD `1a3570b`, `src/` clean. Since the last
  Tester pass (`b9d5751`), `src` changed only in `projecting/`: `places.py`
  `9320d5adfb31`, `merging.py` `7b38358a63f2`, `validators.py` `131d54ef2cbe`,
  `prompts.py` `da1d8042007d`, `projection.py` `4dea03d26a97` (DEV-020 in
  `98ef642`, DEV-021 in `eab2622`, DEV-022 in `1a3570b`). Docs changed in
  `0a7ac34` (Documenter, before frame 1).
- Tests: uncommitted Tester changes to
  `tests/pydelity/projecting/test_projection.py` (HEAD blob `ebe382e37407`,
  working blob `5ab1eed14968`) and `tests/pydelity/projecting/conftest.py`
  (HEAD blob `6dea2b59bd57`, working blob `c639dd936314`, which adds the
  `lessons_pdf` fixture); every other test file as committed.
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local stand-in
  server; no provider call.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`; "long-PDF tests" means
`test_context_window.py`. Scenario names in quotes are listed under **Scenario
Budget**. Results are from the full suite on `1a3570b` with the Tester changes
(542 passed). N1 to N9 are the new scenarios under **Scenario Budget**.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 each placed unit fills its node (windows by record, unit nodes) | Placement test; "record window"; "keyed-record context" | Verified for the reading flow (tests pass on HEAD). |
| AC-001 page furniture in windows and context (design criterion) | N1; N2 | Verified. Furniture its own entries place is sent once per whitespace-free text per path, as `artifact` lines; footers that only a section's entry would place are not sent; each window's context gives the furniture on its pages that is not one of its units (N1). A page tab is in its page's windows' context (N2). Both fail on `b9d5751` source. |
| AC-001 way down above the window's node fails `shape` (design criterion) | "Keyed-record context" (key field above the node passes); "citations without `x-key`" (a record that gives only its citations passes); IRS 1040A fixture's `{"dependents": []}` in the CLI, runner and report tests (an empty array passes) | Verified. Failing case: N4 (a subject above the note's node is sent back at `/grades/0/subject` with the way-down message, and the key field `grade` is not named); fails on `b9d5751` source. |
| AC-002 validation and the fill | "fill"; "nothing filled"; nullable record; "keys differ across answers" | Verified (reused). |
| AC-002 records only the window gives; figure descriptions in lines (design criterion) | "Kind by required" (an `anyOf` paragraph that has one kind's required fields passes); "fill" and "keyed-record context" (missing required properties on items told apart by key fields are not sent back) | Verified. N3: an illustration only its window gives is sent back naming its missing `description` and not its nullable `caption`, which the fill sets to `null`; the figure's line gives its description; fails on `b9d5751` source. N9: no send-back in a window cut into chunks. |
| AC-003 citations; objects' `schema_path` | Grades merge and failing-answer tests; nullable record; untyped records; open record; "fill"; two record kinds; "kind by required"; "citations without `x-key`" | Verified (reused). |
| AC-004 places check | Failing-answer test; open record; "keyed-record context" | Verified, page furniture included: N2 (a week copied from a page tab in the window's context passes every check and cites the tab with page 0); fails on `b9d5751` source. |
| AC-005 verbatim, markers in quotes | "markers"; failing-answer and verifier tests; nullable record; two record kinds; untyped records; open record | Verified (reused). |
| AC-006 plain and translation | Grades merge test | Verified (reused). |
| AC-007 pages | Grades merge test; nullable record; open record; "combined lists" | Verified (reused). |
| AC-008 translation change | Grades merge test; `translating/test_translation.py::test_a_changed_target_language_replaces_the_translations_without_assembling` | Verified (reused). |
| AC-009 IDs | Grades merge test; "identifying places"; two record kinds; "kinds key an array differently"; "keys differ across answers" | Verified. "Identifying places" now asserts `$n` IDs for two items with one earliest own place. |
| AC-010 merge, combined lists, conflicts; array-key criterion | Grades merge test; null gives way; "combined lists"; "keyed-record context"; "kinds key an array differently"; "keys differ across answers" | Verified (reused). |
| AC-011 identifying places; at the node only the window's own units | "Identifying places" (replaced: an item at its window's node citing a context heading stays apart) | Verified. Stay-apart at the node: "identifying places", which fails on `b9d5751` source. Join above the node through the cited context heading: N5. Records of two windows that cite only a page tab stay apart from each other and from their lesson: N6. A later chunk's record joins the first chunk's by the section heading: N9. |
| AC-012 order | Grades merge test; "identifying places"; "combined lists"; "keys differ across answers" | Verified, page furniture included: the furniture's window comes first in `domain.answers` (N1), and lessons that cite a page tab sort before the content of its page (N6). |
| AC-013 coverage | Placement test; nullable record | Verified, page furniture included: N1's coverage lists only the uncited heading, not the uncited copy of the header or the footers. |
| AC-014 retries and conflicts in coverage | Failing-answer and grades merge tests; null gives way; the two array-key scenarios | Verified (reused). |
| AC-015 any schema, both providers | `test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged[Anthropic/OpenAI]`; projection tests; `proposing/test_domain_schema.py`; "kind by required"; the two array-key scenarios | Verified (reused). |
| AC-016 runs to the end; `window_uncited`; keyed-record context | Placement test; unknown type; "nothing filled"; "keyed-record context"; `pipeline/test_runner.py`, `report/test_html.py`, `test_cli.py`, `verifying/test_verification.py` | Verified, including keyed-record context through `$ref` for a part inside a `$defs` record (N7) and always for an array told apart by key fields (N8). N7 and N8 fail on `b9d5751` source. |
| AC-017 stops | Refusal test; `test_cli.py::test_a_projection_answer_cut_off_ends_with_projection_s_error`; unknown type | Verified (reused). |
| AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028 | Tests as in earlier passes | Verified on HEAD (their code unchanged since the last pass; the suite passes). |
| AC-029 `run.json` and `cost.jsonl` | Earlier tests; "range answer off its pages" | Verified (reused). |
| AC-030 `report.html` | `report/test_html.py`; "range answer off its pages" | Verified (reused). |
| AC-031 reference pages | `just lint` (passes) | Pending Documenter's rerun on this frame (the docstrings of `places.py`, `merging.py`, `validators.py` and `prompts.py` changed), then final review. |
| AC-032 docs guide; package description | Earlier `just build` | Guide: pending Documenter's rerun (design **Docs**), then final review. Description unchanged since the last pass. |
| AC-044 docs for requests too long | None in this phase | Pending Documenter and final review (unchanged). |
| AC-033 mocked providers | All projection and long-PDF tests | Verified. |
| AC-045 too-long tests on both providers | Long-PDF tests | Verified (reused). |
| AC-047, AC-048, AC-049, AC-041, AC-042, AC-043 | Long-PDF tests | Verified (reused: survey, assembly, chains and domain schema code unchanged since the last pass). |
| AC-050 `PromptPair` | Inspection in an earlier pass | Verified by inspection on `1a3570b`: `window_request` returns `PromptPair`, and `git diff b9d5751 HEAD -- src` changes no request builder in any `prompts.py` (only instruction texts and a unit line's content in `projecting/prompts.py`). |
| AC-034 quality gates | `just lint`, `just test`, `just build`, `prek` | Verified: each exits 0 on the final test revision (**Execution Evidence**). |
| AC-035 neutrality | Added lines of `git diff b9d5751 HEAD -- src` | Verified: no document type, language or writing direction outside doctest examples (`_defs_items` and `_holding_items` use a `lessons` schema as example data); the prompt text names only generic page furniture (running headers, footers, page tabs, page numbers). |
| AC-036 no process terms | The same diff and the test diff | Verified: no plan, acceptance or finding IDs, role or cycle terms, step numbers or decision notes in the added lines. |
| AC-038 real runs | None in this phase | Pending the user: real runs on the fixed code, reviewed at sign-off. |
| AC-046 Pulaar run | None in this phase | Pending the user. |

## Scenario Budget

Allocations from earlier passes stand (scenarios 1 to 19 and the earlier ones
in the table). This pass replaces three tests whose rules the design replaced,
within their allocations:

- 1, "identifying places": the notes window's item for the "Grades" heading, at
  its node, cites the heading from its context and now stays apart from the
  table window's item (two items with `$n` IDs). Same setup; the expected
  outcome is the new contract's. Old evidence is invalid because a context
  heading no longer identifies an item at its window's node.
- Two record kinds (an earlier `merging.py` allocation): the notes window no
  longer gives the "Grades" heading, which the old test relied on joining. The
  test keeps its purpose: both windows' items of two kinds, in reading order,
  each with its kind's schema path.
- 17, "citations without `x-key`": the notes answers no longer give the grade's
  `grade` above the window's node, which the way-down rule fails. The first
  answer still lacks a citation and is sent back for it; the second cites the
  note's line and passes. The note's grade stays its own record and lacks
  `grade` (`domain_invalid`), as the design's **Risks** says for a record above
  the node that cites the window's own units.

Every source file this revision changed was at its approved limit. On
2026-12-09 the user approved the targeted increase for these new scenarios for
DEV-020 to DEV-022:

| # | Scenario | Criterion | Files charged |
| --- | --- | --- | --- |
| N1 | Page furniture in requests: furniture its own entry places is sent once per printed text per node and fills it; furniture its section's entry would place is not sent; furniture on a window's pages is in its context as `artifact` lines; no furniture in coverage; furniture sorts at the start of its page | AC-001, AC-012, AC-013 | `places.py`, `prompts.py`, `projection.py` |
| N2 | A field takes its value from a page tab in the window's context; the copy passes `places` and cites the tab with its page | AC-004, AC-001 | `places.py` |
| N3 | A figure's line gives its description; an illustration (array told apart by places) that lacks its required description is sent back, a missing nullable required property is not; the second answer passes | AC-002 | `validators.py`, `prompts.py` |
| N4 | A string above the window's node is sent back at its own pointer with the way-down message | AC-001 | `validators.py` |
| N5 | A record above a nested window's node joins its record through the context heading it cites | AC-011 | `merging.py` |
| N6 | Two nested windows' records above their node that cite only a page tab stay apart | AC-011 | `merging.py` |
| N7 | A part placed inside a `$defs` record gets the nearest records' headings through `$ref` | AC-016, AC-001 | `places.py` |
| N8 | A section placed at the items of an array told apart by key fields gets its neighbors' headings | AC-016, AC-001 | `places.py` |
| N9 | A window cut into chunks: its record's missing required field is not sent back, and the later chunk's record joins the first chunk's by the section heading | AC-002, AC-011 | `validators.py`, `merging.py` |

N1 to N8 cover the design's new technical acceptance criteria. N9 covers a
regression risk of DEV-021 and DEV-022 (no test cuts a window into chunks).
The tests are in `projecting/test_projection.py`; the lessons tests use the
new `lessons_pdf` fixture in `projecting/conftest.py`:

- N1: `test_furniture_placed_by_its_own_entry_is_sent_once_and_is_context_on_its_pages`
- N2 and N6: `test_a_value_copied_from_a_page_tab_cites_it_and_records_citing_a_tab_stay_apart`
- N3: `test_an_illustration_only_its_window_gives_is_sent_back_for_its_description`
- N4: `test_a_value_above_the_window_s_node_is_sent_back_with_the_way_down`
- N5 and N7: `test_a_record_above_a_nested_window_joins_its_record_through_the_heading_it_cites`
- N8: `test_a_section_before_its_keyed_record_s_heading_gets_it_as_context_and_joins_it`
- N9: `test_records_of_a_window_cut_into_chunks_are_not_sent_back_and_join_by_its_heading`

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 19: the 10 earlier (grades merge; citations with pages and whole/part strings; position keys, replaced by 1; coverage reasons; coverage verbatim retries; nullable record; two record kinds; untyped records; open record; null gives way); 1; 2; 3; 14; 15; 16; N5; N6; N9 | +14 (to 19): +5 approved 2026-12-08 for earlier scenarios; +3 approved 2026-12-08 for 1, 2, 3; +3 approved 2026-12-09 for 14, 15, 16; +3 approved 2026-12-09 for N5, N6, N9 |
| `projecting/validators.py` | none | 18: the 10 earlier (the null-value scenario now 7); 4; 6; 14; 15; 17; N3; N4; N9 | +13 (to 18): +5 earlier; +2 approved 2026-12-08 for 4 and 6; +3 approved 2026-12-09 for 14, 15, 17; +3 approved 2026-12-09 for N3, N4, N9 |
| `projecting/places.py` | none | 11: the 4 earlier; 4; 5; 6; N1; N2; N7; N8 | +6 (to 11): +2 approved 2026-12-08; +4 approved 2026-12-09 for N1, N2, N7, N8 |
| `projecting/projection.py` | none | 7: the 5 earlier; 7; N1 | +2 (to 7): +1 approved 2026-12-08; +1 approved 2026-12-09 for N1 |
| `projecting/prompts.py` | none | 7: the 4 earlier; unit node lines (5); N1; N3 | +2 (to 7), approved 2026-12-09 for N1, N3 |
| `assembling/llm.py` | existing assembly tests | 7: the 2 earlier; 8 ×2; 10 ×2; 19 | +2 (to 7): +1 approved 2026-12-08; +1 approved 2026-12-09 for 19 |
| `surveying/survey.py` | existing survey tests | 6: 8 ×2; 11; 12; 13; 18 | +1 (to 6), approved 2026-12-09 for 18 |
| `providers/ledger_model.py` | existing ledger tests | 5: 8 ×2; 11; 13; 400 not flagged | NONE |
| `proposing/llm.py` | existing domain schema tests | 4: 8 ×2; 9; 10 [domain schema] | NONE |
| `assembling/assembly.py`, `assembling/chains.py`, `assembling/prompts.py` | existing assembly tests | 3 each: 8 ×2; 10 [outline] for `assembly.py`; 8 ×2 for `chains.py` and `prompts.py` | NONE |
| `surveying/prompts.py`, `surveying/schemas.py`, `utils/pdf.py` | existing survey tests | at most 4 each, from 8, 11, 12 | NONE |
| `review.py`, `report/html.py` | existing report tests | `review.py` 3 (8, 9); `report/html.py` 4 (2 earlier; 8) | NONE |
| `errors.py` | existing error tests | 3: 10 ×2; 11 | NONE |
| `pyproject.toml` (description) | `just build` checks | none | NONE |

Scenario names 1 to 19 are as in the earlier pass: 1 "identifying places"
(`test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`),
2 "fill", 3 "combined lists", 4 "markers", 5 "record window", 6 "keyed-record
context", 7 "nothing filled", 8 "long run", 9 "mapping as text", 10 "text too
long", 11 "one-page range", 12 "survey verifier ranges", 13 "range max_cost",
14 "kind by required", 15 "kinds key an array differently", 16 "keys differ
across answers", 17 "citations without `x-key`"
(`test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place`),
18 "range answer off its pages", 19 "two-page window".

## Execution Evidence

All commands from `/Users/tzz/Projects/private/idi/pydelity` on `1a3570b`,
2026-12-09.

- `node .standards/bin/check.mjs` before any change: passed.
- Baseline before any Tester change: `.venv/bin/pytest --numprocesses auto -q -p
  no:randomly tests`: 532 passed, 3 failed (the three tests listed under
  **Scenario Budget**, each on a rule the design replaced, as the development
  plan's DEV-021 and DEV-022 evidence says).
- After the Tester change: the three tests pass; the full suite as above: 535
  passed.
- Test validity: the three tests with `src` from `b9d5751` (before DEV-020;
  `git archive`, `PYTHONPATH`): "identifying places" fails (the two "Grades"
  items join into one), the other two pass, as their assertions do not depend
  on the replaced rules.
- After the nine new scenarios (seven test functions): the full suite as above:
  542 passed.
- Test validity of the new tests, with `src` from `b9d5751` as above: six fail.
  N1 asks no furniture window. N2 and N6, and N5 and N7, lack the page tab and
  the `$ref` lesson headings in context, so answers are sent back for `places`.
  N3 and N4 are not sent back. N8 lacks the next order's heading in context. N9
  passes there, as it guards what DEV-021 and DEV-022 could break, not a new
  rule.
- Quality gates, on the final test revision, outside the session's command
  sandbox (uv's cache):
  - `just lint`: exit 0, after `ruff format` of the new tests and two shorter
    test names (line length). Prettier leaves three STANDARDS records
    unformatted with a warning, this report among them.
  - `just test`: exit 0. 542 passed; the docstring examples 90 passed, 1
    skipped; coverage 95%.
  - `just build`: exit 0. `twine check --strict` passed for the wheel and the
    sdist, and the description length check passed.
  - `uv run --locked prek run --all-files --show-diff-on-failure`: exit 0, every
    hook passed.
- Searches on the added lines of `git diff b9d5751 HEAD -- src` and of `git diff
  HEAD -- tests`: process terms (plan, acceptance and finding IDs, role and
  cycle names, step numbers, decision notes): none. Document types, languages
  and writing directions in `src`: only doctest example data.
- `node .standards/bin/check.mjs` after this report: passed.
- Still-valid evidence reused: the earlier passes' results for every AC marked
  "reused". `b9d5751..1a3570b` changes `src` only in `projecting/`; every other
  module's tests pass on HEAD. Developer's self-checks and scratch runs on the
  real runs' saved outputs were read as claims only.

## Open Findings and Dependencies

- No unresolved implementation, upstream or verification defect.
- AC-031, AC-032 (guide), AC-044: pending Documenter's rerun on this frame,
  then final review.
- AC-038, AC-046: pending the user's real runs on the fixed code.

## Resume or Handoff

Next action: none for Tester. Hand off forward to implementation Reviewer
(`REVIEWING_IMPLEMENTATION`), keeping frame 1, whose route reruns Documenter
and then resumes final review.

History: the pass on `1a3570b` completed on 2026-12-09. The pass on `f2e9f39`
completed on 2026-12-09 and resumed final review
(the user's rework frame). The passes on `55354b7`, `53d0b91` and `7dde2b1`
completed earlier.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`

Restored on 2026-12-08 after Developer's `RESUME` for that earlier frame 1
(`TESTING` to `DEVELOPING`, F-1) and completed. That frame was popped; the
current frame 1 is a different frame (final review `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005` to `#F-008`).
