<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Verification Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Mode`: `REVERIFY` `Status`:
`COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Reason: REVERIFY as the rerun through `TESTING` on recovery frame 2
  (implementation review `#F-006` and `#F-007`, from `REVIEWING_IMPLEMENTATION`,
  `RerunThrough` `TESTING`). The next state is `REVIEWING_IMPLEMENTATION`, so the
  purpose is `FULL`. Frame 1 (the final review's findings, `RerunThrough`
  `DOCUMENTING`) stays below it. This conversation began with the Tester
  invocation and holds no Developer history; the assessment is reconstructed from
  persisted files and the repository.
- Scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `482815d293b4`, unchanged since the last pass): AC-001 to AC-036, AC-038,
  AC-041 to AC-050; AC-037, AC-039 and AC-040 retired.
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `f3ab1cedc2d2`, changed from `a24954c946f8` by `e18ec52`): an array's
  items are told apart by key fields only when all its array nodes give the same
  `x-key` naming fields (**Walking an answer**); arrays merged at one location
  keep key fields only while every one that holds records has the same key
  fields (**Merge**); a new technical criterion for AC-010, AC-011 and AC-015.
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `09308c5c9549`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-017 `DONE`, with DEV-011's
  `#F-006` and frame 3 corrections and DEV-015's `#F-007` correction.
- Implementation review `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md`
  (blob `72d0a6034902`), findings `#F-006` and `#F-007` there. Context
  `.standards/CONTEXT.md` (blob `f1ed59cd42a7`, unchanged). User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`, unchanged).
- Source: branch `tz6/step6` at HEAD `55354b7`; `src/` and `scripts/` clean.
  Since the last Tester pass (`53d0b91` plus the Tester changes, committed as
  `47fd2e8`): `26c25cf` (`#F-006`), `e18ec52` (design), `36e5787` (array keys,
  the merge rule, `citations` on every array told apart by places), `55354b7`
  (`#F-007`). Changed source blobs: `projecting/merging.py` `209694eb7713`,
  `projecting/validators.py` `acec01d1577a`, `surveying/survey.py`
  `2b085c205850`, `surveying/schemas.py` `a48920fe80da`.
- Tests: uncommitted Tester changes, content blobs
  `tests/pydelity/projecting/test_projection.py` `ebe382e37407` and
  `tests/pydelity/test_context_window.py` `a543ad22e015`; every other test file
  as committed in `47fd2e8`.
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local stand-in
  server; no provider call.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`; "long-PDF tests" means
`test_context_window.py`. Scenario names in quotes are listed under **Scenario
Budget**. Every test named below passed in `just test` on `55354b7` with the
Tester changes (534 passed).

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 each placed unit fills its node (windows by record, unit nodes) | Placement test; "record window"; "keyed-record context" | Verified (reused: code unchanged since the last pass, tests pass on HEAD). |
| AC-002 validation and the fill | "fill"; "nothing filled"; nullable record; "keys differ across answers" (a merged record no kind allows is a `domain_invalid` issue) | Verified. |
| AC-003 citations; objects' `schema_path` | Grades merge and failing-answer tests; nullable record; untyped records; open record; "fill"; two record kinds; "kind by required"; "citations without `x-key`" | Verified. Headings and paragraphs whose kinds differ only by `required` each get their own kind's `schema_path` in both windows (fails on `47fd2e8`, `#F-006`). A record above the window in an array told apart by places with no `x-key` that cites nothing fails `citations` and is sent back (fails on `26c25cf`). |
| AC-004 places check | Failing-answer test; open record; "keyed-record context" | Verified (reused). |
| AC-005 verbatim, markers in quotes | "markers"; failing-answer and verifier tests; nullable record; two record kinds; untyped records; open record | Verified (reused). |
| AC-006 plain and translation | Grades merge test | Verified (reused). |
| AC-007 pages | Grades merge test; nullable record; open record; "combined lists" | Verified (reused). |
| AC-008 translation change | Grades merge test; `translating/test_translation.py::test_a_changed_target_language_replaces_the_translations_without_assembling` | Verified (reused). |
| AC-009 IDs | Grades merge test; "identifying places"; two record kinds; "kinds key an array differently"; "keys differ across answers" | Verified. `$place` IDs where an array's kinds key it differently. |
| AC-010 merge, combined lists, conflicts; array-key criterion | Grades merge test; null gives way; "combined lists"; "keyed-record context"; "kinds key an array differently"; "keys differ across answers" | Verified. Within one answer, a plan that fits a lesson (steps keyed by `name`) and an activity (steps keyed by position) keeps two steps named "Grade" apart. Across answers, a lesson's step kept first and an activity's two steps are three items with `$place` IDs and no conflict. Both fail on `26c25cf` (merged by `name`). |
| AC-011 position keys by identifying places | "identifying places"; two record kinds; the two array-key scenarios | Verified. |
| AC-012 order | Grades merge test; "identifying places"; "combined lists"; "keys differ across answers" (reading order across windows) | Verified. |
| AC-013 coverage | Placement test; nullable record | Verified (reused). |
| AC-014 retries and conflicts in coverage | Failing-answer and grades merge tests; null gives way; the two array-key scenarios (`coverage.conflicts` empty) | Verified. |
| AC-015 any schema, both providers | `test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged[Anthropic/OpenAI]`; projection tests; `proposing/test_domain_schema.py`; "kind by required"; the two array-key scenarios | Verified. |
| AC-016 runs to the end; `window_uncited` | Placement test; unknown type; "nothing filled"; `pipeline/test_runner.py`, `report/test_html.py`, `test_cli.py`, `verifying/test_verification.py` | Verified (reused). |
| AC-017 stops | Refusal test; `test_cli.py::test_a_projection_answer_cut_off_ends_with_projection_s_error`; unknown type | Verified (reused). |
| AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028 | Tests as in earlier passes; wheel smoke test | Verified on the final tree (code unchanged since the last pass; the suite passes). |
| AC-029 `run.json` and `cost.jsonl` | Earlier tests; "range answer off its pages" | Verified. A survey range's region, rotation and writing-direction failures are on `run.json`'s review list (fails on `36e5787`, `#F-007`). |
| AC-030 `report.html` | `report/test_html.py`; "range answer off its pages" | Verified. The range failure is in `report.html`; objects' `schema_path` comes from `domain.json`, verified under AC-003. |
| AC-031 reference pages | `just lint` | Pending Documenter: `scripts/generate_reference_docs.py` raises `ValueError` in `projection_checks_page` on the `projecting/places.py` docstring (see Open Findings); the pages must describe the corrected rules, including the array keys and `citations` rule of `validators.py` and `merging.py`, and CI's changed-file check after `just lint` must pass. |
| AC-032 docs guide | None in this phase | Pending Documenter: the projection guide updated for the corrected rules, `just docs-build` passing. |
| AC-044 docs for requests too long | None in this phase | Pending Documenter: guides and reference pages say what a run does when a request passes the context window, including the range failures on the review list. |
| AC-033 mocked providers | All projection and long-PDF tests; canned scan answers; wheel smoke test | Verified. |
| AC-045 too-long tests on both providers | Long-PDF tests; `providers/test_ledger_model.py::test_a_request_the_provider_rejects_is_sent_once_and_raises_its_message` | Verified (reused), plus "range answer off its pages". |
| AC-047 survey in page ranges | "long run" [Anthropic], [OpenAI]; "survey verifier ranges"; "one-page range"; "range answer off its pages" | Verified. A second range's answer kept with a region, rotation and writing direction on pages 0 and 1 joins only its own pages: the first range's region on page 1 and its own region on page 2 are kept, pages 0 and 1 are not turned and stay `ltr`, the whole-PDF checks pass, and the three failures are in `issues`. Fails on `36e5787`. |
| AC-048 text in place of PDF pages | "long run"; "mapping as text" | Verified (reused). |
| AC-049 chain windows | "long run" | Verified (reused). |
| AC-041 review list names pages seen as text | "long run"; "mapping as text" | Verified (reused). |
| AC-042 text too long stops | "text too long" [outline], [domain schema] | Verified (reused). |
| AC-043 `max_cost` and reuse | "range max_cost"; "long run" rerun | Verified (reused). |
| AC-050 `PromptPair` | Inspection; request texts compared with `401eb30` in the last pass | Verified (reused: no `prompts.py` changed since). |
| AC-034 quality gates | `just test`, `just build`, wheel smoke test, `just lint-python`, `just lint-markdown`, `just lint-workflows`, `prek` | Verified for this phase except `just lint`, which stops at `docs-reference` (Documenter, AC-031). `prek run --all-files` passes. `coverage_badge.svg` is unchanged after `just test`. |
| AC-035 neutrality | Search of `git diff 47fd2e8 55354b7 -- src` added lines | Verified. No document type, language or writing direction named. |
| AC-036 no process terms | The same diff and the test diff searched for AC/DEV/F/D/DOC IDs, dates, role names, step numbers, "cycle", "STANDARDS", "recovery frame", "ported from" | Verified. No match. |
| AC-038 real runs | None in this phase | Pending the user: real runs reviewed at sign-off. |
| AC-046 Pulaar run | None in this phase | Pending the user: the real run reviewed at sign-off. |

## Scenario Budget

Allocations from earlier passes stand (scenarios 1 to 13 and the earlier ones
listed in the table). This pass adds 14 to 17 in the projection tests and 18 in
the long-PDF tests, with the user's approval (2026-12-09).

1. "Identifying places":
   `test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`.
2. "Fill":
   `test_every_record_gets_the_empty_values_of_the_required_properties_no_answer_gave`.
3. "Combined lists":
   `test_lists_of_values_from_several_windows_are_combined_in_reading_order`.
4. "Markers": `test_a_quote_may_be_a_list_marker_or_a_leading_number_with_or_without_the_rest`.
5. "Record window": `test_a_unit_placed_inside_its_section_s_record_joins_the_section_s_window`.
6. "Keyed-record context":
   `test_a_window_inside_keyed_records_sees_the_records_around_it_and_gives_their_key`.
7. "Nothing filled":
   `test_windows_that_fill_nothing_are_listed_and_the_domain_is_the_root_s_empty_value`.
8. "Long run" [Anthropic], [OpenAI]:
   `test_a_pdf_too_long_for_one_request_runs_to_the_end_and_a_rerun_asks_nothing`.
9. "Mapping as text":
   `test_a_mapping_too_long_with_the_pdf_is_asked_and_reviewed_with_the_text`.
10. "Text too long" [outline], [domain schema]:
    `test_a_document_whose_text_is_too_long_stops_the_run_naming_the_step`.
11. "One-page range":
    `test_a_survey_whose_one_page_range_is_too_long_stops_with_the_provider_error`.
12. "Survey verifier ranges":
    `test_the_survey_s_verifier_reviews_the_answer_in_page_ranges_when_it_is_too_long`.
13. "Range max_cost": `test_a_page_range_is_held_to_max_cost_before_it_is_sent`.
14. "Kind by required":
    `test_a_record_under_any_of_is_labeled_with_the_kind_whose_required_fields_it_has`.
15. "Kinds key an array differently":
    `test_steps_of_a_record_whose_kinds_key_them_differently_are_told_apart_by_places`.
16. "Keys differ across answers":
    `test_steps_keyed_by_name_in_one_window_and_by_position_in_another_are_kept_apart`.
17. "Citations without `x-key`":
    `test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place`.
18. "Range answer off its pages":
    `test_a_range_answer_with_pages_outside_its_range_joins_only_its_own_pages`.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 16: the 10 earlier (grades merge; citations with pages and whole/part strings; position keys, replaced by 1; coverage reasons; coverage verbatim retries; nullable record; two record kinds; untyped records; open record; null gives way); 1; 2; 3; 14; 15; 16 | +11 (to 16): +5 approved 2026-12-08 for earlier scenarios; +3 approved 2026-12-08 for 1, 2, 3; +3 approved 2026-12-09 for 14, 15, 16 |
| `projecting/validators.py` | none | 15: the 10 earlier (the null-value scenario now 7); 4; 6; 14; 15; 17 | +10 (to 15): +5 earlier; +2 approved 2026-12-08 for 4 and 6; +3 approved 2026-12-09 for 14, 15, 17 |
| `projecting/places.py` | none | 7: the 4 earlier; 4; 5; 6 | +2 (to 7), approved 2026-12-08 |
| `projecting/projection.py` | none | 6: the 5 earlier; 7 | +1 (to 6), approved 2026-12-08 |
| `projecting/prompts.py` | none | 5: the 4 earlier; unit node lines (5) | NONE |
| `assembling/llm.py` | existing assembly tests | 6: the 2 earlier; 8 ×2; 10 ×2 | +1 (to 6), approved 2026-12-08 |
| `surveying/survey.py` | existing survey tests | 6: 8 ×2; 11; 12; 13; 18 | +1 (to 6), approved 2026-12-09 for 18 |
| `providers/ledger_model.py` | existing ledger tests | 5: 8 ×2; 11; 13; 400 not flagged | NONE |
| `proposing/llm.py` | existing domain schema tests | 4: 8 ×2; 9; 10 [domain schema] | NONE |
| `assembling/assembly.py`, `assembling/chains.py`, `assembling/prompts.py` | existing assembly tests | 3 each: 8 ×2; 10 [outline] for `assembly.py`; 8 ×2 for `chains.py` and `prompts.py` | NONE |
| `surveying/prompts.py`, `surveying/schemas.py`, `utils/pdf.py` | existing survey tests | at most 4 each, from 8, 11, 12 (`schemas.py`'s change in `55354b7` is field docs only) | NONE |
| `review.py`, `report/html.py` | existing report tests | `review.py` 3 (8, 9); `report/html.py` 4 (2 earlier; 8) | NONE |
| `errors.py` | existing error tests | 3: 10 ×2; 11 | NONE |

Parameter rows count separately: "long run" and "text too long" are two rows
each. Charging: 14 and 15 are charged to `merging.py` and `validators.py`
(`validate_value`'s walk and `_array_items`, the merge's objects and items); 16
to `merging.py` only (`_merged_rule`; each answer's walk picks one kind); 17 to
`validators.py` only (`citations`); 18 to `surveying/survey.py` only. 18 does
not count against `report/html.py` or `review.py`, which did not change: its
`run.json` and `report.html` assertions check that the survey's issues reach
them.

## Execution Evidence

All commands from `/Users/tzz/Projects/private/idi/pydelity` on `55354b7` with
the Tester changes, 2026-12-09.

- Baseline before any Tester change: `.venv/bin/pytest --numprocesses auto -q -p
  no:randomly tests`: 529 passed.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: 534 passed.
- `just test` (outside the sandbox, which blocks uv's cache in `~/.cache/uv`):
  exit 0; 534 passed, doctests 87 passed and 1 skipped; coverage 95% (15,297
  statements); `coverage_badge.svg` unchanged.
- `just build` (outside the sandbox): exit 0; `twine check --strict` PASSED for
  the wheel and sdist. `.venv/bin/python scripts/smoke_installed_wheel.py
  --wheel dist/pydelity-0.6.0-py3-none-any.whl`: 13 of 13 checks passed.
- `just lint-python` (ruff, ruff format, ty, interrogate 100%), `just
  lint-markdown` (with the STANDARDS check) and `just lint-workflows` (zizmor, no
  findings): exit 0; no file changed apart from this report's formatting.
- `uv run --locked prek run --all-files --show-diff-on-failure`: exit 0, every
  hook passed. The development plan's earlier reflow problem is gone.
- `just lint`: exit 1 at `docs-reference`:
  `scripts/generate_reference_docs.py` line 1472, `ValueError: too many values
  to unpack (expected 3)` in `projection_checks_page`. Unchanged from the last
  pass.
- Test validity, each new scenario run with `src` from an earlier commit
  (`git archive <commit> src`, `PYTHONPATH`, the same tests):
  - `47fd2e8` (before every frame 2 correction): 14, 15, 16 and 17 fail (14:
    paragraphs labeled `/$defs/heading`; 15 and 16: steps merged into one by
    `name`; 17: no `citations` failure, one request).
  - `26c25cf` (`#F-006` corrected): 14 passes; 15, 16 and 17 fail as above.
  - `36e5787` (array keys corrected): 14 to 17 pass; 18 fails (range 2-3's
    region on page 0 joined). 18 with its region, rotation and direction
    assertions removed still fails there: `issues` is empty.
  - One test mistake fixed before these runs: 18 expected the failure message
    without the check's name and a colon before it.
- Still-valid evidence reused: the earlier passes' results for every AC marked
  "reused" above. Their code did not change in `47fd2e8..55354b7`, apart from the
  four files assessed here, and their tests pass on HEAD. Developer's self-checks
  and scratch scripts were read as claims only.

## Open Findings and Dependencies

- `just lint` fails at `docs-reference`: the Documenter's
  `scripts/generate_reference_docs.py` (`projection_checks_page`) parses the
  `projecting/places.py` module docstring into three paragraphs, and the revised
  docstring has more. Owner: Documenter, with the projection reference pages
  (AC-031, AC-044). Required: the generator and pages updated, `just lint` and
  CI's changed-file check passing.
- AC-031, AC-032, AC-044: pending Documenter.
- AC-038, AC-046: pending the user's real runs.
- Resolved user questions: the targeted scenario increases approved on
  2026-12-08 and on 2026-12-09 (all five proposed for frame 2), recorded under
  **Scenario Budget**.

## Resume or Handoff

Testing is complete. On recovery frame 2's rerun boundary (`RerunThrough`
`TESTING`), resume an independent Reviewer for review kind `IMPLEMENTATION`.
The evidence is in this report and the test changes listed under **Assessed
Inputs**. For the review's next action: scenarios 14 to 18 cover `#F-006`, the
frame 3 array-key rule within and across answers, `citations` on arrays with no
`x-key`, and `#F-007`. Pending downstream: AC-031, AC-032 and AC-044
(Documenter, with the generator fix), AC-038 and AC-046 (the user). Frame 1
stays active with `RerunThrough` `DOCUMENTING`.

History: the pass on `53d0b91` completed on 2026-12-08 and handed off to
Reviewer under frame 1. The implementation review's third pass found `#F-006`
and `#F-007`, which opened frame 2. The pass before that, on `7dde2b1`, also
completed on 2026-12-08.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`

Restored on 2026-12-08 after Developer's `RESUME` for that earlier frame 1
(`TESTING` to `DEVELOPING`, F-1) and completed. That frame was popped; the
current frame 1 is a different frame (the final review's findings).
