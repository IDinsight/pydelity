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
  (blob `3d5cc8cd714c`, changed from `5ffd42c34383` by `4b422ec`). New or
  revised: the object node rule under **Answer form**, **Walking an answer**,
  the merge's record, array and `null` rules, and technical criteria for AC-002,
  AC-003/AC-015, AC-004, AC-010/AC-011 and AC-017.
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `a8c84a100398`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-008 `DONE`.
- Implementation review `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md`
  (blob `6610356883df`), five open findings, below called "the review's
  findings":
  `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-001`
  (nullable record), `#F-002` (array of `anyOf` records), `#F-003` (untyped
  object nodes), `#F-004` (open choices), `#F-005` (unknown type name), each in
  that file.
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`, unchanged). User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`, unchanged).
- Source: branch `tz6/step6` at HEAD `7dde2b1`, no uncommitted source change.
  Since the last assessment (`83d46b9`, Tester changes committed in `11331f8`),
  the only source change is `7dde2b1` (DEV-008): `projecting/validators.py` (one
  walk for the checks, the merge and validation), `projecting/merging.py`
  (records wherever they sit, arrays holding records merged item by item, `null`
  giving way), `projecting/prompts.py` (`object_node`), `projecting/schemas.py`
  (`DomainObject.schema_path` may be `null`), `report/html.py` (`-` for no
  schema node).
- Tests: uncommitted Tester change to
  `tests/pydelity/projecting/test_projection.py` (six scenarios, the `_COPIED`
  constant, and the `_answer_form` and `_mapping` helpers). No other test
  changed.
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local
  stand-in server; no provider call.
- Reason: REVERIFY as the rerun through `TESTING` on recovery frame 1 (design
  rules for object nodes and `anyOf`, from `REVIEWING_IMPLEMENTATION`), whose
  `ResumeAt` is `REVIEWING_IMPLEMENTATION`. The return to Reviewer needs the full
  Tester gate, so the purpose is `FULL`. Session metadata cannot show whether
  this chat holds Developer history; the assessment was reconstructed from
  persisted files and the repository.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`. The six scenarios added in this pass are named
"nullable record", "two record kinds", "untyped records", "open record",
"unknown type" and "null gives way" below (full names under **Scenario
Budget**). Every test named below ran on HEAD `7dde2b1` with the Tester change,
in `just test` (516 passed).

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 placement | Projection tests: `test_each_unit_goes_to_its_most_specific_entry_and_the_report_says_why_it_is_left` | Verified. |
| AC-002 validation | Position-key test (missing required field); `test_a_window_that_fills_nothing_leaves_an_invalid_domain_on_the_review_list`; nullable record | Verified. A record under `anyOf` that fits no choice (an `enum` miss) gives one `shape` failure and one `domain_invalid` issue, both at `/grade/level`, and `domain.json` is written. |
| AC-003 citations | Grades merge and failing-answer tests; nullable record; untyped records; open record | Verified. Records under `anyOf`, untyped object nodes and untyped choices take the citation property in the answer form; `domain.json` records each with its citations; `value` holds no citation property or copy form. |
| AC-004 places check | Failing-answer test; open record | Verified. A copy of a missing place under the second open choice fails `places`, is sent back naming the place, and the retry passes. |
| AC-005 verbatim | Failing-answer and verifier tests; nullable record; two record kinds; untyped records; open record | Verified. Copies and quotes resolve under `$ref` with `null`, under `anyOf` items, under untyped nodes and under every fitting open choice. |
| AC-006 plain and translation | Grades merge test | Verified. |
| AC-007 pages | Grades merge test; nullable record; open record (citations with pages) | Verified. |
| AC-008 translation change | Grades merge test; `translating/test_translation.py::test_a_changed_target_language_replaces_the_translations_without_assembling` | Verified. |
| AC-009 IDs | Grades merge and position tests; two record kinds (`{"$place":…}` IDs for `anyOf` items) | Verified. |
| AC-010 merge and conflicts | Grades merge test; null gives way | Verified. A `null` and a value at one place keep the value, in both window orders, with no conflict; differing non-null values still give `values_differ` (grades test). |
| AC-011 position keys | Position-key test; two record kinds | Verified. Records of an array whose items are `anyOf` of two record kinds merge by shared places across windows and stay apart otherwise. |
| AC-012 order | Grades merge and position tests; two record kinds | Verified. |
| AC-013 coverage | Placement test; nullable record | Verified. Places cited inside a record under `anyOf` are not listed as uncited. |
| AC-014 retries and conflicts in coverage | Failing-answer and grades merge tests; null gives way (no conflict) | Verified. |
| AC-015 any schema, both providers | `test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged[Anthropic/OpenAI]`; position-key test; `proposing/test_domain_schema.py` user-schema test; nullable record; two record kinds; untyped records; open record; unknown type | Verified. Recursion and `anyOf` beside `type` on both providers; nullable records, records of several kinds, untyped object nodes and choices, and open choices on the default provider. The answer form reaches the model as prompt text, the same for both providers. Proposed, user and edited sources as before; unknown type uses a proposed schema. |
| AC-016 imperfect inputs | Placement test; `assembling/test_assembly.py::test_a_chain_answer_that_keeps_using_a_reference_twice_stays_split`; `assembling/test_chains.py::test_a_verdict_naming_a_missing_item_is_skipped_and_listed_and_the_run_completes`; `test_cli.py::test_no_plain_text_makes_no_plain_versions_and_leaves_them_out_of_the_estimate`; `proposing/test_domain_schema.py::test_a_user_schema_set_or_removed_reruns_only_the_domain_schema`; unknown type | Verified. A kept proposal failing `keywords` with `"type": "date"` is filled, and the run completes with no projection issue. |
| AC-017 stops | Refusal test; `test_cli.py::test_a_projection_answer_cut_off_ends_with_projection_s_error`; unknown type; crash probe (diagnosis, see Execution Evidence) | Verified. Refusal and cut-off stop the run with projection's error; an unknown type name raises nothing. |
| AC-018 fresh notes | `assembling/test_reruns.py::test_a_page_made_again_rejoins_only_the_chains_holding_its_items` | Verified. |
| AC-019 model and effort | Settings test; `costs/test_budget.py`; `test_cli.py` six-run test; inspection of `ProjectionConfig` | Verified. |
| AC-020 verifier | `test_cli.py::test_verify_adds_a_verifier_request_for_each_step_and_to_the_estimate`; settings and verifier tests | Verified. |
| AC-021 instructions | Settings test | Verified. |
| AC-022 pause | `test_cli.py` six-run test; `translating/test_translation.py` pause tests | Verified. |
| AC-023 schema only | `test_cli.py::test_schema_only_ends_the_run_once_the_domain_schema_is_made`; max_cost and `project` tests | Verified. |
| AC-024 estimate | `costs/test_budget.py`; `test_cli.py` six-run and verify tests | Verified. |
| AC-025 max_cost | `test_a_projection_that_could_pass_max_cost_needs_allowing`; `test_cli.py` max_cost tests | Verified. |
| AC-026 reuse | Refusal test; settings test; `pipeline/test_runner.py` rerun test; `proposing/test_domain_schema.py::test_turning_the_verifier_on_later_reviews_the_saved_mapping_and_keeps_its_fix` | Verified. |
| AC-027 Python API | `test_project_fills_the_schema_without_pausing_and_load_drops_a_stale_domain`; `pipeline/test_runner.py`; wheel smoke test | Verified, including the installed wheel on both providers. |
| AC-028 CLI | `test_cli.py` six-run, cut-off and pages tests; wheel smoke test | Verified. |
| AC-029 run.json and cost.jsonl | `pipeline/test_runner.py` run.json test | Verified. |
| AC-030 report | `report/test_html.py::test_report_shows_projection_s_domain_coverage_and_review_issues`, `test_a_page_no_verifier_reviewed_says_so_in_the_report`; open record | Verified. The open-record run writes `report.html` with an object whose `schema_path` is `null`; coverage shows that branch of `_objects_table` ran. The `-` it shows is checked by inspection of `report/html.py` only. |
| AC-031 reference pages | `just lint` regeneration | Pending Documenter: projection's reference pages generated by `scripts/generate_reference_docs.py`, every regenerated page committed (the `DomainObject.schema_path` change included), and CI's changed-file check after `just lint` passing. Today the regenerated pages differ from the committed ones in 10 files and no projection page is generated. |
| AC-032 docs guide | None in this phase | Pending Documenter: the guide, sidebar entry, README and docs updates, and `just docs-build` passing. |
| AC-033 mocked providers | All projection tests; canned scan answers; wheel smoke test | Verified. Anthropic and OpenAI, projector and verifier requests; the autouse fixture blocks provider access. |
| AC-034 quality gates | `just lint`, `just test`, `just build`; wheel smoke test; `prek` | Verified for this phase. All exit 0 on `7dde2b1` with the Tester change; `coverage_badge.svg` is unchanged after `just test`. CI's changed-file check after `just lint` depends on Documenter's AC-031 pages. |
| AC-035 neutrality | Inspection of `src/pydelity/projecting/*.py` and the `7dde2b1` diff | Verified. The added lines name no document type, language or writing direction. |
| AC-036 no process terms | `git diff 11331f8 HEAD -- src scripts` and the test diff searched for AC/DEV/F/D/DOC IDs, dates, role names, step numbers, "cycle", "the user's choice" and "ported from" | Verified. No match. |
| AC-037 real runs | None in this phase | Pending the user: real runs reviewed at sign-off, with estimates and spend reported. |

## Scenario Budget

Scenarios added or materially expanded for this cycle. Allocations from earlier
passes stand; none was invalidated by `7dde2b1`, since every earlier scenario
still holds under the revised design and passes on HEAD. This pass adds six
scenarios, all in `projecting/test_projection.py`:

1. Nullable record:
   `test_a_nullable_record_with_a_wrong_value_is_resolved_and_listed_where_it_fails`.
2. Two record kinds:
   `test_items_of_two_record_kinds_from_both_windows_are_merged_in_reading_order`.
3. Untyped records:
   `test_records_without_an_object_type_get_citations_and_their_copies_resolve`.
4. Open record: `test_every_property_of_an_open_record_is_checked_and_resolved`.
5. Unknown type:
   `test_a_kept_proposal_with_an_unknown_type_name_is_filled_without_an_error`.
6. Null gives way:
   `test_a_null_from_one_window_gives_way_to_a_value_from_the_other`.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 10: grades merge (IDs, order, conflict); citations with pages and whole/part strings; position keys; coverage reasons; coverage verbatim retries; nullable record; two record kinds; untyped records; open record; null gives way | +5 (to 10), approved by the user on 2026-12-08 for scenarios 1, 2, 3, 4 and 6 |
| `projecting/validators.py` | none | 10: failing answer sent back; failing answer kept and listed; null value (earlier F-1 reproducer); missing required field; recursion/anyOf schema [Anthropic row]; nullable record; two record kinds; untyped records; open record; unknown type | +5 (to 10), approved by the user on 2026-12-08 for scenarios 1 to 5 |
| `projecting/places.py` | none | 4: placement precedence; coverage reasons; mapping with a repeated section and unknown path; `chain_split` run reaches projection | NONE |
| `projecting/prompts.py` | none | 4: instructions only in projection; recursion/anyOf schema [Anthropic], [OpenAI]; untyped records (answer form) | NONE |
| `projecting/projection.py` | none | 5: translation change re-merges; resume asks only the missing window; instructions change and `overwrite`; verifier correction kept or dropped; rerun reuses `domain.json` (`test_runner`) | NONE |
| `projecting/llm.py` | none | 5: projection streams with its limits (`test_assembly`); CLI verify; refusal; OpenAI with effort and verifier; verifier correction sent back | NONE |
| `projecting/agents.py` | none | 3: settings test; verifier test; recursion/anyOf [OpenAI] | NONE |
| `projecting/schemas.py` | existing projection tests load `DomainFile` | 1: open record (`schema_path` `null` loads) | NONE |
| `pipeline/runner.py` | existing pipeline tests; wheel smoke test | 5: run.json and ledger; CLI pause then fill; `schema_only`; `max_cost`; page change asks the affected window | NONE |
| `cli.py` | existing CLI tests | 4: six runs; verify; cut-off error; `-so` | NONE |
| `api.py` | existing API tests | 3: `project`; `aproject`; stale `load` | NONE |
| `costs/budget.py` | existing budget tests | 3: later-steps estimate; reusable estimate; `max_cost` | NONE |
| `report/html.py` | existing report tests; open record runs the `null` schema path branch | 2: no-verifier counts; projection section | NONE |
| `config/schemas.py` | existing config tests | 2: projection settings; `schema_only` | NONE |
| `assembling/llm.py` | existing assembly tests | 2: refusal; output limit (CLI) | NONE |

Parameter rows: the recursion/anyOf test has two rows (Anthropic, OpenAI),
charged to `prompts.py` twice, `validators.py` for the Anthropic row and
`agents.py` for the OpenAI row, since the rows differ only by provider. The
open-record scenario's record under a property no choice names is part of the
same behavior (every property of an open record is walked and read), not a
separate scenario.

## Execution Evidence

All commands ran from `/Users/tzz/Projects/private/idi/pydelity` on HEAD
`7dde2b1` with the uncommitted Tester change, on 2026-12-08. The `just`
recipes, the smoke test and `prek` ran outside the agent's sandbox, because
`uv` and `prek` write to `~/.cache`.

- `.venv/bin/pytest --numprocesses auto -rfE --tb=short -q` before the Tester
  change: exit 0, 510 passed.
- `.venv/bin/pytest -q -p no:randomly tests/pydelity/projecting/test_projection.py`
  after the change: 18 passed.
- Test validity: the same file run against the source of `11331f8` (extracted
  with `git archive` to
  `/private/tmp/claude-501/s/928909859827/scratchpad/before/src` and put first
  on `PYTHONPATH`; `pydelity.__file__` confirmed): 12 passed, the 6 new
  scenarios failed, each on its own defect. Nullable record: `value` held
  `$cites` and copy forms. Two record kinds: the second window's note was lost.
  Untyped records: the answer form gave no `$cites` to the untyped nodes. Open
  record: no retry, since `places` passed a missing place. Unknown type:
  `KeyError: 'date'` in `validators.py`. Null gives way: the notes stayed
  `null`.
- `ruff format`, `ruff check`, `ty check` and `interrogate` on the test file:
  pass (one reformat applied).
- `just lint`: exit 0. Reference pages regenerated, Markdown formatted,
  `check.mjs` passed, markdownlint, ruff check and format, `ty check`,
  interrogate (100%) and zizmor (offline, no findings) passed. It left the same
  10 reference pages under `docs/src/content/docs/reference/` changed as on
  `83d46b9` and no new page; the diff was saved to
  `/private/tmp/claude-501/s/928909859827/scratchpad/reference-pages-after-lint.diff`
  and the pages were restored, since they are Documenter's (AC-031).
- `just test`: exit 0. 516 passed (random order, `--exitfirst`), then doctests
  72 passed, 1 skipped. Total coverage 95%; `projecting/` files 90% to 100%.
  `coverage_badge.svg` unchanged.
- `just build`: exit 0. Built `dist/pydelity-0.6.0.tar.gz` and
  `dist/pydelity-0.6.0-py3-none-any.whl`; `twine check --strict` passed; the
  description length check passed.
- `.venv/bin/python scripts/smoke_installed_wheel.py --wheel dist/pydelity-0.6.0-py3-none-any.whl`
  (CI's wheel job): exit 0, 13 of 13 passed on Anthropic and OpenAI, CLI and
  Python API, each with one upload and 11 model requests to the stand-in.
- `uv run --locked prek run --all-files --show-diff-on-failure` (CI's hook
  run), after this report was written: see **Resume or Handoff** for the
  result.
- Diagnosis (supporting, not formal evidence): the review's failure cases
  rebuilt in `/private/tmp/claude-501/s/928909859827/scratchpad/repro.py`
  give the revised design's results; the crash probe
  `/private/tmp/claude-501/s/928909859827/scratchpad/probe.py` put 32 odd
  keyword values (unknown or non-string types, non-list `required`, `anyOf` as
  an object or of non-objects, missing or remote `$ref`, `$ref` to the root,
  schemas `true`/`false`/`5`, and others) at three places of a schema, with
  three window paths and 13 answers, through `answer_form`,
  `run_projection_checks`, `validate_value` and every pair of answers in
  `merge_answers`. Nothing raised. Its only reports were `$cites` in `value`
  where the schema names a `$cites` property itself, so the citation property
  is `$cites2`, as the design says.
- Superseded: every result on `83d46b9`/`11331f8` is replaced by the runs above.
- Not run: CI's Python 3.14 test job (no Python 3.14 here) and
  `just docs-build` (AC-032, Documenter).

## Open Findings and Dependencies

- The review's findings: the corrections in `7dde2b1` are verified by the six
  new scenarios, each failing on `11331f8` and passing on `7dde2b1`.
  Reassessment of each finding is Reviewer's.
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
user's real runs at sign-off). `prek` passed after this report was written (exit
0, all 18 hooks, no file changed). This pass is the rerun boundary of recovery
frame 1 (`RerunThrough` `TESTING`), so the frame is popped and the workflow
resumes at Reviewer, review kind `IMPLEMENTATION`, in a fresh chat. Inputs for
review: this report, the plan, the revised design, HEAD `7dde2b1`, and the
uncommitted Tester change in `tests/pydelity/projecting/test_projection.py`.

History: the previous full pass on `83d46b9` completed on 2026-12-08 and handed
off to Reviewer, whose findings opened the current recovery frame 1.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`

Restored on 2026-12-08 after Developer's `RESUME` for that earlier frame 1
(`TESTING` to `DEVELOPING`, F-1) and completed. That frame was popped; the
current frame 1 is a different frame (the review's findings).
