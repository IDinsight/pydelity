<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Verification Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Mode`: `REVERIFY` `Status`:
`COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `f395c36de2b8`, unchanged), AC-001 to AC-037, no retired IDs.
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `5ffd42c34383`, unchanged).
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `c62c04e948a3`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-007 `DONE`. Changed from
  `3e0156a52b3c` only by the F-1 correction notes.
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`, unchanged). User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`, unchanged).
- Source: branch `tz6/step6` at HEAD `83d46b9` (commits `99507ec` to `83d46b9`
  over `main`). Since the first assessment (`e6eaec0`), the only source change
  is `83d46b9`: `validate_value` in `src/pydelity/projecting/validators.py` no
  longer returns early for `None`. Its one caller is `merge_answers`
  (`projecting/merging.py`). The source tree has no uncommitted change.
- Tests: the first assessment's Tester changes are committed in `8b1fbe8`,
  unchanged since. Uncommitted Tester changes from this reconciliation:
  `tests/pydelity/verifying/test_verification.py` (four page-break tests compare
  only the run's `page_breaks` issues) and `scripts/smoke_installed_wheel.py`
  (the wheel smoke test expects projection's 2 window requests).
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local
  stand-in server; no provider call.
- Reason: REVERIFY after Developer's `RESUME` (F-1 fixed, recovery frame 1
  popped). Restores Suspended Assignment 1 (`FULL`, target `NONE`). Session
  metadata cannot show whether this chat holds Developer history; the
  assessment was reconstructed from persisted files and the repository.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`. Every test below ran again on HEAD `83d46b9`
in `just test` (510 passed). Dispositions carried from the first assessment
rest on that rerun, not on the earlier result.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 placement | Projection tests: `test_each_unit_goes_to_its_most_specific_entry_and_the_report_says_why_it_is_left` | Verified. Unit's own part over its box's, box's over its section's; left-out, unplaced and unknown-path content is not sent. |
| AC-002 validation | Projection tests: `test_items_keyed_by_position_are_told_apart_by_the_places_they_cite` (missing required field gives `domain_invalid`, file still written); `test_a_window_that_fills_nothing_leaves_an_invalid_domain_on_the_review_list` (F-1 reproducer) | Verified. A value that fails validation is listed. With F-1 fixed, a `null` value under an object root gives one `domain_invalid` issue at pointer `""` and `domain.json` is still written. The reproducer failed on `e6eaec0` and passes on `83d46b9`. |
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
| AC-027 Python API | `test_project_fills_the_schema_without_pausing_and_load_drops_a_stale_domain`; `pipeline/test_runner.py`; wheel smoke test (Python API runs projection from the installed wheel on both providers) | Verified. `project` and `aproject` run or reuse earlier steps without pausing; `load` drops a domain made from other notes. |
| AC-028 CLI | `test_cli.py` six-run test, cut-off test, pages test; wheel smoke test (`pydelity --yes --no-pause` from the installed wheel) | Verified. Summary names outputs; errors shown; missing-page-files warning names projection. |
| AC-029 run.json and cost.jsonl | `pipeline/test_runner.py` run.json test | Verified. Projection step outputs, review issue, ledger agents and window targets. |
| AC-030 report | `report/test_html.py::test_report_shows_projection_s_domain_coverage_and_review_issues`, `test_a_page_no_verifier_reviewed_says_so_in_the_report` | Verified. |
| AC-031 reference pages | `just lint` regeneration (see Execution Evidence) | Pending Documenter: update `scripts/generate_reference_docs.py` for projection's pages, regenerate and commit the reference pages so CI's "Fail if the lint recipes changed or added any file" step passes. Today the regenerated pages differ from the committed ones in 10 files and no projection page is generated. |
| AC-032 docs guide | None in this phase | Pending Documenter: add the guide, sidebar entry, README and docs updates and pass `just docs-build`. |
| AC-033 mocked providers | All projection tests; `irs_form_1040a_1965_scan` canned answers; wheel smoke test (stand-in only, exact request list) | Verified. Anthropic and OpenAI, projector and verifier requests; autouse fixture blocks provider access. |
| AC-034 quality gates | `just lint`, `just test`, `just build`; CI's wheel smoke test | Verified for this phase. All three exit 0 on `83d46b9` with the Tester changes; `coverage_badge.svg` is unchanged after `just test`. The CI step after `just lint` that fails on changed reference pages depends on Documenter's AC-031 pages. |
| AC-035 neutrality | Inspection of `src/pydelity/projecting/*.py` | Verified. No document type, language or direction assumed; the verifier prompt's `/grades/0/name` is only an example pointer. The F-1 change adds no prompt text or default. |
| AC-036 no process terms | `git diff main...HEAD -- src scripts` searched for AC/DEV/F IDs, dates, role names and step numbers | Verified. No match, including the F-1 docstring and the smoke test changes. |
| AC-037 real runs | None in this phase | Pending the user: real runs reviewed at sign-off, with estimates and spend reported. |

## Scenario Budget

Scenarios added or materially expanded for this cycle. Status-only updates of
existing tests to the new step list are free. This reconciliation adds no
scenario. Its two test changes update existing scenarios for the new step and
use no allocation:

- Four page-break tests in `verifying/test_verification.py` now compare the
  run's `page_breaks` issues with the break file's issues, since the
  stand-in's null projection answers add a root `domain_invalid` issue. The box
  test's review-count log line now includes `domain_invalid 1`.
- `scripts/smoke_installed_wheel.py` expects 11 model requests (projection's 2
  windows added) and names projection in its docstring, comments and help text.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 5: grades merge (IDs, order, conflict); citations with pages and whole/part strings; position keys; coverage reasons; coverage verbatim retries | NONE |
| `projecting/validators.py` | none | 5: failing answer sent back; failing answer kept and listed; null value (F-1 reproducer, now passing); missing required field; recursion/anyOf schema [Anthropic row] | NONE |
| `projecting/places.py` | none | 4: placement precedence; coverage reasons; mapping with a repeated section and unknown path; `chain_split` run reaches projection | NONE |
| `projecting/prompts.py` | none | 3: instructions only in projection; recursion/anyOf schema [Anthropic], [OpenAI] | NONE |
| `projecting/projection.py` | none | 5: translation change re-merges; resume asks only the missing window; instructions change and `overwrite`; verifier correction kept or dropped; rerun reuses `domain.json` (`test_runner`) | NONE |
| `projecting/llm.py` | none | 5: projection streams with its limits (`test_assembly`); CLI verify; refusal; OpenAI with effort and verifier; verifier correction sent back | NONE |
| `projecting/agents.py` | none | 3: settings test; verifier test; recursion/anyOf [OpenAI] | NONE |
| `pipeline/runner.py` | existing pipeline tests; wheel smoke test (updated request count) | 5: run.json and ledger (`test_runner`); CLI pause then fill (`test_cli`); `schema_only`; `max_cost`; page change asks the affected window (`test_reruns`) | NONE |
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
`83d46b9` with the uncommitted Tester changes above, on 2026-12-08. The `just`
recipes and the smoke test ran outside the agent's sandbox, because `uv` and
`prek` write to `~/.cache`; inside it they stop with "Operation not permitted".

- `.venv/bin/pytest --numprocesses auto -rfE --tb=short -q` before the Tester
  changes: 506 passed, 4 failed. The 4 were the page-break tests in
  `verifying/test_verification.py` whose run review lists gained
  `domain_invalid: at the root, expected an object, got null` from the
  stand-in's null projection answers. The F-1 reproducer passed.
- `just lint`: exit 0. Reference pages regenerated (18), Markdown formatted,
  `check.mjs` passed, markdownlint passed, ruff check and format, `ty check` and
  interrogate (100%) passed, zizmor (offline) no findings. It left 10 reference
  pages under `docs/src/content/docs/reference/` changed and no new page; the
  diff was saved to
  `/private/tmp/claude-501/s/962878586200/scratchpad/reference-pages-after-lint.diff`
  and the pages were restored, since they are Documenter's (AC-031).
- `just test`: exit 0. 510 passed (random order, `--exitfirst`), then doctests
  70 passed, 1 skipped. Total coverage 95%; `projecting/` files 89% to 99%.
  `coverage_badge.svg` unchanged.
- `just build`: exit 0. Built `dist/pydelity-0.6.0.tar.gz` and
  `dist/pydelity-0.6.0-py3-none-any.whl`; `twine check --strict` passed; the
  description length check passed.
- `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
  dist/pydelity-0.6.0-py3-none-any.whl` (CI's wheel job) before the smoke test
  update: exit 1, 9 of 13 checks passed. Every run completed, but each sent one
  upload and 11 model requests where the script expected 9. After the update:
  exit 0, 13 of 13 passed on Anthropic and OpenAI, CLI and Python API.
- After the smoke test update: `.venv/bin/ruff format --check scripts`,
  `ruff check scripts`, `ty check scripts`, `interrogate scripts`: pass.
- `uv run --locked prek run --all-files --show-diff-on-failure` (CI's hook
  run), after the report was written: exit 0, all 18 hooks passed, no file
  changed.
- Test validity: the F-1 reproducer failed on `e6eaec0` (no issue) and passes on
  `83d46b9`. The narrowed page-break assertions still fail when the break's
  issues are missing from the run's review list.
- Superseded: every 2026-12-07 result on `e6eaec0` is replaced by the runs above.
- Not run: CI's Python 3.14 test job (no Python 3.14 here) and
  `just docs-build` (AC-032, Documenter).

## Open Findings and Dependencies

- F-1 (AC-002): resolved by `83d46b9` and verified above.
- AC-031: pending Documenter. Required evidence: projection's reference pages
  generated by `scripts/generate_reference_docs.py`, every regenerated page
  committed, and CI's changed-file check after `just lint` passing.
- AC-032: pending Documenter. Required evidence: the projection guide in the
  sidebar, README and docs updates, and `just docs-build` passing.
- AC-037: pending the user's real runs at sign-off, with estimates and spend
  reported.

## Resume or Handoff

Full verification is complete for this phase. Every current AC has passing
evidence above except AC-031 and AC-032 (pending Documenter) and AC-037 (the
user's real runs at sign-off). Hand off to Reviewer, review kind
`IMPLEMENTATION`, in a fresh chat. Inputs for review: this report, the plan,
HEAD `83d46b9`, and the uncommitted Tester changes in
`tests/pydelity/verifying/test_verification.py` and
`scripts/smoke_installed_wheel.py`.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`

Restored on 2026-12-08 after Developer's `RESUME` and completed as recorded
above.
