<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Verification Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Mode`: `REVERIFY` `Status`:
`COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Reason: REVERIFY as the rerun through `TESTING` on recovery frame 1 (the
  user's rework before final review, from `REVIEWING_FINAL`, owner
  `DEVELOPING`, `RerunThrough` `TESTING`, `ResumeAt` `REVIEWING_FINAL`). The
  next state is a Reviewer state, so the purpose is `FULL`. This conversation
  began with the Tester invocation and holds no Developer history; the
  assessment is reconstructed from persisted files and the repository.
- Request: `Active Work.Request`, whose last sentence asks that the errors that
  stop a run on a request too long for the context window name a setting the
  user can set (`model` or `advanced.<step>.model`) in place of `survey_model`,
  `assembly_model` or `schema_model`, and that `pyproject.toml`'s description
  name projection within 512 characters. The scope's AC-042 and AC-032 wording
  is unchanged; the rework is assessed under them, and under AC-047 and AC-049
  for the survey's and the chain's stops, as DEV-018 maps it.
- Scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `482815d293b4`, unchanged): AC-001 to AC-036, AC-038, AC-041 to AC-050;
  AC-037, AC-039 and AC-040 retired.
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `f3ab1cedc2d2`, unchanged).
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `3c8ba2684f7d`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-019 `DONE`.
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`), implementation review
  (blob `321e0fb45eb2`, `COMPLETE`), documentation record (blob
  `cd0521e01f72`, `COMPLETE`), user style `.standards/user-styles/tester/tony.md`
  (blob `445769c80e26`): unchanged or read as inputs only.
- Source: branch `tz6/step6` at HEAD `f2e9f39`; `src/`, `scripts/` and
  `pyproject.toml` clean. Since the last Tester pass (committed as `1f5f866`):
  `34428ce` (implementation review), `bcfe424` and `924efbd` (Documenter: docs,
  `scripts/generate_reference_docs.py` `e9e2ddafaed7`, and the `target`
  docstring in `costs/schemas.py` `4d7dda493af4`, prose only), `bcf4aa9`
  (DEV-018: `assembling/llm.py` `07c089e8a6a5`, `surveying/survey.py`
  `21df36abfcdb`), `f2e9f39` (DEV-019: `pyproject.toml` `5335b4999496`).
- Tests: uncommitted Tester change to `tests/pydelity/test_context_window.py`
  (blob `5ae2f33c8ae5`); every other test file as committed in `1f5f866`.
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local stand-in
  server; no provider call.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`; "long-PDF tests" means
`test_context_window.py`. Scenario names in quotes are listed under **Scenario
Budget**. Every test named below passed in `just test` on `f2e9f39` with the
Tester change (535 passed).

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 each placed unit fills its node (windows by record, unit nodes) | Placement test; "record window"; "keyed-record context" | Verified (reused: projection code unchanged since the last pass, tests pass on HEAD). |
| AC-002 validation and the fill | "fill"; "nothing filled"; nullable record; "keys differ across answers" | Verified (reused). |
| AC-003 citations; objects' `schema_path` | Grades merge and failing-answer tests; nullable record; untyped records; open record; "fill"; two record kinds; "kind by required"; "citations without `x-key`" | Verified (reused). |
| AC-004 places check | Failing-answer test; open record; "keyed-record context" | Verified (reused). |
| AC-005 verbatim, markers in quotes | "markers"; failing-answer and verifier tests; nullable record; two record kinds; untyped records; open record | Verified (reused). |
| AC-006 plain and translation | Grades merge test | Verified (reused). |
| AC-007 pages | Grades merge test; nullable record; open record; "combined lists" | Verified (reused). |
| AC-008 translation change | Grades merge test; `translating/test_translation.py::test_a_changed_target_language_replaces_the_translations_without_assembling` | Verified (reused). |
| AC-009 IDs | Grades merge test; "identifying places"; two record kinds; "kinds key an array differently"; "keys differ across answers" | Verified (reused). |
| AC-010 merge, combined lists, conflicts; array-key criterion | Grades merge test; null gives way; "combined lists"; "keyed-record context"; "kinds key an array differently"; "keys differ across answers" | Verified (reused). |
| AC-011 position keys by identifying places | "identifying places"; two record kinds; the two array-key scenarios | Verified (reused). |
| AC-012 order | Grades merge test; "identifying places"; "combined lists"; "keys differ across answers" | Verified (reused). |
| AC-013 coverage | Placement test; nullable record | Verified (reused). |
| AC-014 retries and conflicts in coverage | Failing-answer and grades merge tests; null gives way; the two array-key scenarios | Verified (reused). |
| AC-015 any schema, both providers | `test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged[Anthropic/OpenAI]`; projection tests; `proposing/test_domain_schema.py`; "kind by required"; the two array-key scenarios | Verified (reused). |
| AC-016 runs to the end; `window_uncited` | Placement test; unknown type; "nothing filled"; `pipeline/test_runner.py`, `report/test_html.py`, `test_cli.py`, `verifying/test_verification.py` | Verified (reused). |
| AC-017 stops | Refusal test; `test_cli.py::test_a_projection_answer_cut_off_ends_with_projection_s_error`; unknown type | Verified (reused). |
| AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028 | Tests as in earlier passes; wheel smoke test | Verified on the final tree (their code unchanged since the last pass; the suite and the smoke test pass). |
| AC-029 `run.json` and `cost.jsonl` | Earlier tests; "range answer off its pages" | Verified (reused). The `target` docstring change in `costs/schemas.py` is prose only. |
| AC-030 `report.html` | `report/test_html.py`; "range answer off its pages" | Verified (reused). |
| AC-031 reference pages | `just lint` | Documenter's evidence in the documentation record (`COMPLETE`). Here `just lint` passes and leaves every generated page unchanged, so CI's changed-file check passes on this tree. Pending final review (Reviewer) for the pages' content. |
| AC-032 docs guide; package description | `just build`; wheel `METADATA` | Guide, sidebar, README and `just docs-build`: Documenter's evidence, pending final review (Reviewer). Description (DEV-019): 269 characters, at most 512; names filling the domain schema with the PDF's content; `twine check --strict` passed and the build's 512-character check passed; the wheel's `Summary` holds it. |
| AC-044 docs for requests too long | None in this phase | Documenter's evidence, pending final review (Reviewer). |
| AC-033 mocked providers | All projection and long-PDF tests; canned scan answers; wheel smoke test | Verified. |
| AC-045 too-long tests on both providers | Long-PDF tests; `providers/test_ledger_model.py::test_a_request_the_provider_rejects_is_sent_once_and_raises_its_message` | Verified, plus "two-page window" for the chain's stop. |
| AC-047 survey in page ranges; one-page stop names `model` | "long run"; "survey verifier ranges"; "one-page range"; "range answer off its pages" | Verified. "One-page range" now asserts the message ends `One page is the smallest range the survey can send. Set model to a model with a larger context window.` (fails on `924efbd`, which says `survey_model`). The survey has no model setting of its own (`Config.survey_model` reads `model`), so `model` is the setting that chooses it. The verifier's one-page stop (`_raise_unless_cut`) calls the same `_cannot_cut`; not run, same message by inspection. |
| AC-048 text in place of PDF pages | "long run"; "mapping as text" | Verified (reused). |
| AC-049 chain windows; two-page stop names `advanced.assembly.model` | "long run"; "two-page window" | Verified. Every joiner request rejected: the four-page chain is cut to the window of page indexes 0 to 1, which stops the run with a `ProviderError` (`context_window_exceeded`) whose message names the chain and window and ends `Two pages are the smallest window of a chain's pages. Set advanced.assembly.model to a model with a larger context window.`; `run.json` is `failed` with it; no `document.json`. Fails on `924efbd` (`assembly_model`). This stop had no test before this pass. |
| AC-041 review list names pages seen as text | "long run"; "mapping as text" | Verified (reused). |
| AC-042 text too long stops; names `advanced.<step>.model` | "text too long" [outline], [domain schema] | Verified. Both now assert the whole message, ending `Set advanced.assembly.model ...` or `Set advanced.schema.model to a model with a larger context window.` Both fail on `924efbd`. `advanced.assembly` and `advanced.schema` are `AdvancedConfig` sections with a `model` that `Config.assembly_model` and `Config.schema_model` read first. |
| AC-043 `max_cost` and reuse | "range max_cost"; "long run" rerun | Verified (reused). |
| AC-050 `PromptPair` | Inspection in an earlier pass | Verified (reused: no `prompts.py` changed since). |
| AC-034 quality gates | `just lint`, `just test`, `just build`, wheel smoke test, `prek` | Verified. All pass on this tree; `coverage_badge.svg` and `interrogate_badge.svg` unchanged after `just test` and `just lint`. |
| AC-035 neutrality | Added lines of `git diff 1f5f866 f2e9f39 -- src pyproject.toml` | Verified. The new sentences name settings only. |
| AC-036 no process terms | The same diff and the test diff searched for AC/DEV/F/DOC IDs, dates, role names, step numbers, "cycle", "STANDARDS", "recovery", "ported" | Verified. No match. |
| AC-038 real runs | None in this phase | Pending the user: real runs reviewed at sign-off. |
| AC-046 Pulaar run | None in this phase | Pending the user: the real run reviewed at sign-off. |

## Scenario Budget

Allocations from earlier passes stand (scenarios 1 to 18 and the earlier ones
listed in the table). This pass adds 19 to the long-PDF tests, with the user's
approval (2026-12-09), and extends the assertions of 10 and 11 to the whole
stop message: the same setup and outcome, so no new allocation.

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
19. "Two-page window":
    `test_a_chain_whose_two_page_window_is_too_long_stops_with_the_provider_error`.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 16: the 10 earlier (grades merge; citations with pages and whole/part strings; position keys, replaced by 1; coverage reasons; coverage verbatim retries; nullable record; two record kinds; untyped records; open record; null gives way); 1; 2; 3; 14; 15; 16 | +11 (to 16): +5 approved 2026-12-08 for earlier scenarios; +3 approved 2026-12-08 for 1, 2, 3; +3 approved 2026-12-09 for 14, 15, 16 |
| `projecting/validators.py` | none | 15: the 10 earlier (the null-value scenario now 7); 4; 6; 14; 15; 17 | +10 (to 15): +5 earlier; +2 approved 2026-12-08 for 4 and 6; +3 approved 2026-12-09 for 14, 15, 17 |
| `projecting/places.py` | none | 7: the 4 earlier; 4; 5; 6 | +2 (to 7), approved 2026-12-08 |
| `projecting/projection.py` | none | 6: the 5 earlier; 7 | +1 (to 6), approved 2026-12-08 |
| `projecting/prompts.py` | none | 5: the 4 earlier; unit node lines (5) | NONE |
| `assembling/llm.py` | existing assembly tests | 7: the 2 earlier; 8 ×2; 10 ×2; 19 | +2 (to 7): +1 approved 2026-12-08; +1 approved 2026-12-09 for 19 |
| `surveying/survey.py` | existing survey tests | 6: 8 ×2; 11; 12; 13; 18 | +1 (to 6), approved 2026-12-09 for 18 |
| `providers/ledger_model.py` | existing ledger tests | 5: 8 ×2; 11; 13; 400 not flagged | NONE |
| `proposing/llm.py` | existing domain schema tests | 4: 8 ×2; 9; 10 [domain schema] | NONE |
| `assembling/assembly.py`, `assembling/chains.py`, `assembling/prompts.py` | existing assembly tests | 3 each: 8 ×2; 10 [outline] for `assembly.py`; 8 ×2 for `chains.py` and `prompts.py` | NONE |
| `surveying/prompts.py`, `surveying/schemas.py`, `utils/pdf.py` | existing survey tests | at most 4 each, from 8, 11, 12 | NONE |
| `review.py`, `report/html.py` | existing report tests | `review.py` 3 (8, 9); `report/html.py` 4 (2 earlier; 8) | NONE |
| `errors.py` | existing error tests | 3: 10 ×2; 11 | NONE |
| `pyproject.toml` (description) | `just build` checks | none: checked by the build's length check, `twine check --strict` and the wheel's `Summary` | NONE |

Parameter rows count separately: "long run" and "text too long" are two rows
each. Charging: 19 is charged to `assembling/llm.py` only (`_cut_in_two`,
`_cannot_cut`); the chain windows it runs through are 8's behavior. Its
`run.json` assertion checks that the error reaches the run record, which did
not change.

## Execution Evidence

All commands from `/Users/tzz/Projects/private/idi/pydelity` on `f2e9f39` with
the Tester change, 2026-12-09. `just` recipes and the wheel smoke test ran
outside the sandbox, which blocks uv's cache in `~/.cache/uv` and breaks pip's
certificate check through its proxy.

- `node .standards/bin/check.mjs` before any change: passed.
- Baseline before any Tester change: `.venv/bin/pytest --numprocesses auto -q -p
  no:randomly tests --cov=pydelity --cov-report=term-missing:skip-covered`: 534
  passed. `assembling/llm.py` lines 428 and 500 (`_cannot_cut` and its call in
  `_cut_in_two`) were not run by any test.
- `.venv/bin/pytest -q -p no:randomly tests/pydelity/test_context_window.py`:
  10 passed. With `--cov` for `assembling/llm.py` and `surveying/survey.py`,
  lines 428, 500 and 1484 to 1488 and survey line 225 are run; survey line 888
  (the verifier's one-page stop) is not.
- Test validity: the same module with `src` from `924efbd` (before DEV-018;
  `git archive`, `PYTHONPATH`): 4 failed (10 [outline], 10 [domain schema], 11,
  19, each on the `survey_model`, `assembly_model` or `schema_model` sentence),
  6 passed.
- One test mistake fixed before these runs: 19 first expected the request
  description without the page (`page 1 (index 0)`) that the ledger adds.
- `just lint`: exit 0 (docs-reference, prettier, markdownlint, STANDARDS check,
  ruff, ruff format, ty, interrogate 100%, zizmor no findings); no file changed
  apart from this report and the test file.
- `just test`: exit 0; 535 passed, doctests 87 passed and 1 skipped; coverage
  95% (15,297 statements); `coverage_badge.svg` unchanged.
- `just build`: exit 0; `twine check --strict` PASSED for the wheel and sdist;
  the 512-character description check passed. The wheel's `METADATA` `Summary`
  is the new description; `tomllib` gives 269 characters.
  `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
  dist/pydelity-0.6.0-py3-none-any.whl`: 13 of 13 checks passed.
- `uv run --locked prek run --all-files --show-diff-on-failure`: exit 0, every
  hook passed.
- Still-valid evidence reused: the earlier passes' results for every AC marked
  "reused". `1f5f866..f2e9f39` changes in `src` only the three messages, a
  docstring in `costs/schemas.py`, and the description in `pyproject.toml`; the
  generator and docs changes are Documenter's; every test passes on HEAD.
  Developer's self-checks and scratch runs were read as claims only.

## Open Findings and Dependencies

- AC-031, AC-032 (guide, sidebar, README), AC-044: Documenter's evidence is
  complete; pending final review (Reviewer).
- AC-038, AC-046: pending the user's real runs.
- Note for final review, not a defect here: only the three messages that named
  `Config` properties changed, as the rework's wording ("in place of
  `survey_model`, `assembly_model` or `schema_model`") and DEV-018 read it. A
  too-long chain verifier request, and requests that are not split (page
  extraction, page-break verification, projection, translation), still stop
  with the provider's error and name no setting.
- Resolved user questions: the targeted scenario increases approved on
  2026-12-08 and 2026-12-09, including 19 in this pass, recorded under
  **Scenario Budget**.

## Resume or Handoff

Testing is complete. This pass is recovery frame 1's rerun boundary
(`RerunThrough` `TESTING`), so the frame is popped and the workflow resumes at
`REVIEWING_FINAL`: an independent Reviewer, review kind `FINAL_DELIVERABLE`.
The evidence is in this report and the test change listed under **Assessed
Inputs**. For the review: scenarios 10, 11 and 19 assert the three stop
messages in full, with the setting each names; the description is checked under
AC-032. Pending: final review of AC-031, AC-032 and AC-044; AC-038 and AC-046
with the user.

History: the pass on `55354b7` completed on 2026-12-09 and handed off to
Reviewer under an earlier frame 2; the implementation review then passed and
documentation completed. The passes on `53d0b91` and `7dde2b1` completed on
2026-12-08.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`

Restored on 2026-12-08 after Developer's `RESUME` for that earlier frame 1
(`TESTING` to `DEVELOPING`, F-1) and completed. That frame was popped; the
current frame 1 is a different frame (the user's rework before final review).
