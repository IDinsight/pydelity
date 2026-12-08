<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Verification Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Mode`: `VERIFY` `Status`:
`IN_PROGRESS` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `f395c36de2b8`), AC-001 to AC-037, no retired IDs.
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `5ffd42c34383`).
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `3e0156a52b3c`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`, DEV-001 to
  DEV-007.
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`). User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`).
- Source: branch `tz6/step6` at HEAD `e6eaec0` (commits `99507ec` to `e6eaec0`
  over `main`). The source tree has no uncommitted change. Changed source:
  `src/pydelity/projecting/*` (new), `pipeline/runner.py`, `pipeline/schemas.py`,
  `api.py`, `cli.py`, `costs/budget.py`, `config/schemas.py`,
  `report/html.py`, `assembling/llm.py`, `assembling/schemas.py`,
  `proposing/validators.py`, `providers/factory.py`, `providers/profiles.py`,
  `review.py`, `errors.py`, `schema_versions.py`, `__init__.py`.
- Tests (uncommitted, Tester-owned): `tests/fixtures/mock_providers.py` (a
  projection route keyed by the request's first line ``Projection window <id>.``,
  `projection_answers`, null answer by default), `tests/conftest.py`
  (`canned_answers` reads `tests/fixtures/projection_answers/`), new
  `tests/fixtures/projection_answers/irs_form_1040a_1965_scan.json`, new
  `tests/pydelity/projecting/` (`conftest.py` with `grades_pdf`,
  `test_projection.py`), and updates in `assembling/test_assembly.py`,
  `assembling/test_chains.py`, `assembling/test_reruns.py`,
  `costs/test_budget.py`, `extracting/test_extraction.py`,
  `pipeline/test_runner.py`, `proposing/test_domain_schema.py`,
  `report/test_html.py`, `test_cli.py`, `translating/test_translation.py`,
  `verifying/test_verification.py`.
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0.
  Every model request goes to the local stand-in server; no provider call.
- Reason: initial full verification after Developer's `FORWARD` handoff. Session
  metadata cannot show whether this chat holds Developer history; the
  assessment was reconstructed from persisted files and the repository.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 placement | Projection tests: `test_each_unit_goes_to_its_most_specific_entry_and_the_report_says_why_it_is_left` | Verified. Unit's own part over its box's, box's over its section's; left-out, unplaced and unknown-path content is not sent. |
| AC-002 validation | Projection tests: `test_items_keyed_by_position_are_told_apart_by_the_places_they_cite` (missing required field gives `domain_invalid`, file still written); `test_a_window_that_fills_nothing_leaves_an_invalid_domain_on_the_review_list` | Defect F-1. A value that fails validation is listed. When no answer fills anything, `value` is `null` and no issue is listed, though the schema needs an object. |
| AC-003 citations | Projection tests: `test_answers_for_one_grade_merge_into_one_object_in_reading_order`, `test_a_failing_answer_is_sent_back_and_kept_with_its_failures_listed` | Verified. Objects and verbatim strings carry citations; the `citations` check runs on each answer. |
| AC-004 places check | Projection tests: `test_a_failing_answer_is_sent_back_and_kept_with_its_failures_listed` | Verified. A missing place is sent back and passes on retry; a place outside the window is kept after 3 attempts and listed. |
| AC-005 verbatim | Same test; `test_the_verifier_s_correction_is_kept_only_when_it_passes_every_check` | Verified. A changed quote is sent back with the cited text; part quotes compare with their places only. |
| AC-006 plain and translation | Projection tests: `test_answers_for_one_grade_merge_into_one_object_in_reading_order` | Verified. Whole copy has `plain`, `translation`; a part quote has `null` for both. |
| AC-007 pages | Same test | Verified. Each citation and conflict value has its pages. |
| AC-008 translation change | Same test (second run, `fr` to `de`); `translating/test_translation.py::test_a_changed_target_language_replaces_the_translations_without_assembling` | Verified. Copies take the new translation with no projector request. |
| AC-009 IDs | Projection tests: grades merge and position tests | Verified. Key-path IDs such as `["grades",{"grade":"Grade 3"}]` and `{"$place":…}`. |
| AC-010 merge and conflicts | Grades merge test | Verified. One object per key; earliest window's value kept; `values_differ` names object, field and each value with window and citations. |
| AC-011 position keys | Projection tests: `test_items_keyed_by_position_are_told_apart_by_the_places_they_cite` | Verified. Two windows citing the "Grades" heading give one item; other places stay apart. |
| AC-012 order | Grades merge and position tests | Verified. Items follow reading order, not answer order. |
| AC-013 coverage | Placement test | Verified. Sections list `uncited`, `left_out` with reason, `not_placed` and `unknown_path`. |
| AC-014 retries and conflicts in coverage | Failing-answer test, grades merge test | Verified. `verbatim_retries` and `conflicts` are listed. |
| AC-015 any schema, both providers | Projection tests: `test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged[Anthropic/OpenAI]`; position-key test; `proposing/test_domain_schema.py` user-schema test on OpenAI mapping | Verified. `$ref` recursion and `anyOf` beside `type` reach the model as written on both providers, no issue, schema file unchanged, no proposal file written. Sources: proposed (canned scan), user (grades tests), edited (`test_an_edit_is_kept_and_mapped_after_a_refused_overwrite`). |
| AC-016 imperfect inputs | Placement test (section given twice, unknown path); `assembling/test_assembly.py::test_a_chain_answer_that_keeps_using_a_reference_twice_stays_split` (`chain_split`, projection completed); `assembling/test_chains.py::test_a_verdict_naming_a_missing_item_is_skipped_and_listed_and_the_run_completes`; `test_cli.py::test_no_plain_text_makes_no_plain_versions_and_leaves_them_out_of_the_estimate`; `proposing/test_domain_schema.py::test_a_user_schema_set_or_removed_reruns_only_the_domain_schema` (user schema keyed by unprinted fields, unreached record types, no `other_text`) | Verified. Each run completes with `domain.json` and the coverage report. |
| AC-017 stops | Projection tests: `test_a_refused_window_stops_the_run_and_the_next_run_asks_only_for_it`; `test_cli.py::test_a_projection_answer_cut_off_ends_with_projection_s_error` | Verified. Refusal raises `ProjectionError`; output limit ends the CLI with exit 1 and the settings to change. |
| AC-018 fresh notes | `assembling/test_reruns.py::test_a_page_made_again_rejoins_only_the_chains_holding_its_items` | Verified. A changed page re-proposes the schema, then asks the affected window. |
| AC-019 model and effort | Projection tests: `test_projection_settings_reach_only_its_requests_and_a_change_asks_again`; `costs/test_budget.py` later-steps estimate; `test_cli.py` six-run test (default `anthropic:claude-opus-5-5`); inspection of `ProjectionConfig` defaults | Verified. `advanced.projection.model` and `effort` apply to projection only; default effort `high` by inspection. |
| AC-020 verifier | `test_cli.py::test_verify_adds_a_verifier_request_for_each_step_and_to_the_estimate`; projection settings test; `test_the_verifier_s_correction_is_kept_only_when_it_passes_every_check` | Verified. `--verify` and `advanced.projection.verify` turn it on; a passing correction is kept, a failing one is sent back then dropped and its problem listed. |
| AC-021 instructions | Projection settings test | Verified. Instructions reach every projector and verifier request and no other. |
| AC-022 pause | `test_cli.py` six-run test; `translating/test_translation.py` pause tests | Verified. New proposal pauses before projection; reused notes go on. |
| AC-023 schema only | `test_cli.py::test_schema_only_ends_the_run_once_the_domain_schema_is_made` (`-so`); projection tests: `test_a_projection_that_could_pass_max_cost_needs_allowing` (config mapping); `test_project_fills_the_schema_without_pausing_and_load_drops_a_stale_domain` (`schema_only` setting) | Verified. Run ends at the domain schema; no projection request or file. |
| AC-024 estimate | `costs/test_budget.py` (later steps, reusable, translation estimates); `test_cli.py` six-run and verify tests | Verified. Counted when projection runs, left out before a pause or with `schema_only`, verifier priced only when on. |
| AC-025 max_cost | `test_a_projection_that_could_pass_max_cost_needs_allowing`; `test_cli.py` max_cost question tests | Verified. Python raises `BudgetExceededError` and sends nothing; allowed run fills both windows. |
| AC-026 reuse | Refusal test (resume asks only the missing window); projection settings test (instructions change, `overwrite`); `pipeline/test_runner.py` rerun test; `proposing/test_domain_schema.py::test_turning_the_verifier_on_later_reviews_the_saved_mapping_and_keeps_its_fix` (only the changed window asked, by replay) | Verified. |
| AC-027 Python API | `test_project_fills_the_schema_without_pausing_and_load_drops_a_stale_domain`; `pipeline/test_runner.py` | Verified. `project` and `aproject` run or reuse earlier steps without pausing; `load` drops a domain made from other notes. |
| AC-028 CLI | `test_cli.py` six-run test, cut-off test, pages test | Verified. Summary names outputs; errors shown; missing-page-files warning names projection. |
| AC-029 run.json and cost.jsonl | `pipeline/test_runner.py` run.json test | Verified. Projection step outputs, review issue, ledger agents and window targets. |
| AC-030 report | `report/test_html.py::test_report_shows_projection_s_domain_coverage_and_review_issues`, `test_a_page_no_verifier_reviewed_says_so_in_the_report` | Verified. |
| AC-031 reference pages | None in this phase | Pending: Documenter must regenerate reference pages and pass CI's stale-page check. |
| AC-032 docs guide | None in this phase | Pending: Documenter must add the guide, README and docs updates and pass `just docs-build`. |
| AC-033 mocked providers | All projection tests; `irs_form_1040a_1965_scan` canned answers | Verified. Anthropic and OpenAI, projector and verifier requests; autouse fixture blocks provider access. |
| AC-034 quality gates | See Execution Evidence | Not yet satisfied: `just test` fails on the F-1 reproducer. Lint parts pass; `just lint` and `just build` to rerun after F-1. |
| AC-035 neutrality | Inspection of `src/pydelity/projecting/*.py` | Verified. No document type, language or direction assumed; the verifier prompt's `/grades/0/name` is only an example pointer. |
| AC-036 no process terms | `git diff main...HEAD -- src` searched for AC/DEV/F IDs, dates, role names and step numbers | Verified. No match. |
| AC-037 real runs | None in this phase | Pending: the user reviews real runs at sign-off, with estimates and spend reported. |

## Scenario Budget

Scenarios added or materially expanded for this cycle. Status-only updates of
existing tests to the new step list are free.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 5: grades merge (IDs, order, conflict); citations with pages and whole/part strings; position keys; coverage reasons; coverage verbatim retries | NONE |
| `projecting/validators.py` | none | 5: failing answer sent back; failing answer kept and listed; null value (F-1 reproducer); missing required field; recursion/anyOf schema [Anthropic row] | NONE |
| `projecting/places.py` | none | 4: placement precedence; coverage reasons; mapping with a repeated section and unknown path; `chain_split` run reaches projection | NONE |
| `projecting/prompts.py` | none | 3: instructions only in projection; recursion/anyOf schema [Anthropic], [OpenAI] | NONE |
| `projecting/projection.py` | none | 5: translation change re-merges; resume asks only the missing window; instructions change and `overwrite`; verifier correction kept or dropped; rerun reuses `domain.json` (`test_runner`) | NONE |
| `projecting/llm.py` | none | 5: projection streams with its limits (`test_assembly`); CLI verify; refusal; OpenAI with effort and verifier; verifier correction sent back | NONE |
| `projecting/agents.py` | none | 3: settings test; verifier test; recursion/anyOf [OpenAI] | NONE |
| `pipeline/runner.py` | existing pipeline tests | 5: run.json and ledger (`test_runner`); CLI pause then fill (`test_cli`); `schema_only`; `max_cost`; page change asks the affected window (`test_reruns`) | NONE |
| `cli.py` | existing CLI tests | 4: six runs; verify; cut-off error; `-so` | NONE |
| `api.py` | existing API tests | 3: `project`; `aproject`; stale `load` | NONE |
| `costs/budget.py` | existing budget tests | 3: later-steps estimate; reusable estimate; `max_cost` | NONE |
| `report/html.py` | existing report tests | 2: no-verifier counts; projection section | NONE |
| `config/schemas.py` | existing config tests | 2: projection settings; `schema_only` | NONE |
| `assembling/llm.py` | existing assembly tests | 2: refusal; output limit (CLI) | NONE |

Parameter rows: the recursion/anyOf test has two rows (Anthropic, OpenAI),
charged to `prompts.py` twice, `validators.py` for the Anthropic row and
`agents.py` for the OpenAI row, since the rows differ only by provider.

## Execution Evidence

All commands ran from `/Users/tzz/Projects/private/idi/pydelity` on HEAD
`e6eaec0` with the dirty test tree above, on 2026-12-07.

- Baseline before Tester changes: `.venv/bin/pytest -q -p no:randomly tests`
  gave 170 failed, 325 passed. The failures were existing tests that did not
  expect projection after the domain schema.
- `.venv/bin/pytest -q -p no:randomly tests --tb=line` after updating the
  existing tests and the stand-in: 495 passed, 0 failed.
- New tests: `.venv/bin/pytest -q -p no:randomly tests/pydelity/projecting`:
  11 passed, 1 failed (F-1 reproducer, `domain_invalid` issue missing).
  CLI and report additions passed.
- `.venv/bin/pytest --numprocesses auto -rfE --tb=short --cov --cov-report=`
  (random order, as `just test` runs it without `--exitfirst`): 509 passed,
  1 failed (F-1 reproducer only), 70 warnings (library deprecation warnings).
- `.venv/bin/pytest --doctest-modules src --cov --cov-append
  --cov-report=term --no-cov-on-fail`: 70 passed, 1 skipped. Total coverage
  95%; `projecting/` files 89% to 99%.
- `.venv/bin/ruff check tests` and `ruff check scripts src`: pass.
  `ruff format --check scripts src tests`: pass. `.venv/bin/ty check scripts src
  tests`: pass. `.venv/bin/interrogate scripts src tests`: 100%, pass.
- Not run: `just lint` (it regenerates Documenter-owned reference pages and runs
  markdown and workflow linters), `just build`, `just docs-build`. Rerun after
  F-1 is fixed.

## Open Findings and Dependencies

- F-1 (IMPLEMENTATION, Developer, AC-002): when no window answer fills anything,
  `merge_answers` gives `value` `None` and `validate_value`
  (`src/pydelity/projecting/validators.py`) returns no problem for `None`, so
  `domain.json` has `value: null` and no `domain_invalid` issue, although the
  schema's root needs an object. The spec's **Merge** section validates the
  merged value and lists each failure. Reproducer:
  `tests/pydelity/projecting/test_projection.py::test_a_window_that_fills_nothing_leaves_an_invalid_domain_on_the_review_list`.
  Required correction: validate the `null` value like any other value, so it
  gives a `domain_invalid` issue at the root. Expect existing stand-in tests
  whose windows all answer `null` to gain this issue; Tester updates those
  tests on resume.
- AC-031, AC-032: pending Documenter.
- AC-037: pending the user's real runs before sign-off.
- AC-034: pending the F-1 fix, then `just lint`, `just test`, `just build`.

## Resume or Handoff

F-1 is routed to Developer as an `IMPLEMENTATION` failure (`TESTING ->
DEVELOPING`, recovery frame 1, `ResumeAt: TESTING`). Every other current AC has
evidence or a later-role dependency above. The Developer fix needs no test
change from Developer; Tester reruns the reproducer and updates affected tests
on resume.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`
