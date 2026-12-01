<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
-->

# Verification Report

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`Mode`: `VERIFY` `Status`: `BLOCKED` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/<id>.md` (SHA-256 `41773f28d32f413a`), design
  `.standards/docs/specs/<id>.md` (`25b312a5ef078cbf`), plan
  `.standards/docs/development/<id>.md` (`159f6241b5b0269b`, `COMPLETE`,
  `AFTER_IMPLEMENTATION`, `Current Increment: NONE`, DEV-001 to DEV-013 `DONE`),
  context `.standards/CONTEXT.md` (`9556cdc82e3ca38a`). Current acceptance set:
  `AC-001`–`AC-015`, `AC-017`–`AC-022`, `AC-024`–`AC-028`, `AC-030`, `AC-031`,
  `AC-039`–`AC-054`, `AC-056`–`AC-059`, `AC-064`–`AC-082`, `AC-085`, `AC-087`,
  `AC-089`, `AC-091`–`AC-097`, less the retired IDs the scope lists.
- Implementation: `5e2cb18`..`990f502` on `tz6/step4`. `src/`, `scripts/`,
  `examples/`, `docs/`, `pyproject.toml` and `uv.lock` are unchanged from
  `990f502`. The dirty tree holds only Tester work under `tests/`: SHA-256
  `5eaaeca14f7899b3` of `git diff HEAD -- tests` followed by the untracked test
  files in sorted order (`tests/fixtures/assembly_answers/`,
  `tests/pydelity/assembling/` with `conftest.py`, `test_assembly.py`,
  `test_chains.py` and `test_reruns.py`, and `tests/pydelity/translating/`).
- Environment: macOS arm64; `.venv` CPython 3.13; CPython 3.14.10 in
  `$TMPDIR/venv-py314` from `uv.lock`.
- Reason: initial full verification after Developer's `FORWARD` handoff.
- Session: this Tester conversation holds no Developer implementation history.
  The client gives no session metadata, so freshness is not machine-certified.
- Purpose `FULL`, target `NONE`.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist). Shipped reference loaded: `references/llm-api-testing.md`.

## Acceptance Evidence

Scenario IDs refer to Scenario Budget. "EE n" refers to Execution Evidence.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 | X01; `pipeline/test_runner.py` rerun and `run.json` tests; P01 | Verified. The CLI's fourth run and `run()` record `assembly` after `page_breaks` and write `document.json`. |
| AC-002 | P02; CLI `--pages` test; page-break narrowed-pages tests; P03 | Verified for narrowed pages: no assembly request, no `document.json`. Assembly reads pages through the same `current_pages` page-break verification uses, whose other-PDF, older-survey and other-settings rules the reused page-break tests cover (inspection of `runner._current_page_files`). |
| AC-003 | CLI `--pages` test, P02, page-break narrowed-pages tests | Verified. The run completes with one `missing_page_files` warning naming the pages and both steps. |
| AC-004 | A15 | Verified. A one-page PDF is assembled with no break verdict and no break request. |
| AC-005 | X01; `verifying/test_verification.py` pause test; CLI `-np` tests | Verified. |
| AC-006 | P01, P02 | Verified. |
| AC-007 | P03, P01 | Verified. |
| AC-008 | A27; default-model ledger lines in X01 and the estimate tests | Verified. |
| AC-009 | A25 | Verified. |
| AC-010 | reused `config/test_loading.py` example-file test | Verified. Both files hold every field, the new ones included, at its default. |
| AC-011 | J01, J02 | Verified. |
| AC-012 | every assembling test (the atom check runs before each write); J02, J03, A13, A14 | Verified, flow units, left-out repeats and page furniture included. |
| AC-013 | J01 (pieces and boxes in points), J03 (cell sources), J04 (entry sources) | Verified. |
| AC-014 | A13, A14 | Verified. Furniture stays in `furniture` by default and enters the flow with `keep_page_furniture`. |
| AC-015 | J04 | Verified. Entry IDs are the unit's ID and the entry's place (`u-p0000-001.2`); the joined entry's sources name both page entries. |
| AC-078 | J02, J03, J07, A19 | Verified, including tables of different widths lined up by the answer's spans. |
| AC-079 | J01, `test_runner.py` rerun test | Verified. |
| AC-017 | A23, A24 | Verified. Chain and decision images are upright for rotated pages; a right-to-left document follows the page files' order. |
| AC-018 | J12 | Verified. A verdict naming a missing item is not applied, `verdict_not_applied` is listed, and the run completes. |
| AC-019 | inspection (EE 9) | Verified by inspection. |
| AC-020 | J01, J05, A04 | Verified. |
| AC-021 | J01, J05 | Verified. |
| AC-095 | J01–J04 | Verified. Every chain answer is references only, and the units' text is the page files' text joined by code. |
| AC-022 | J01 (`dehyphenate`, trimmed whitespace), J02 (`append_rows`), J03 (`repeat`, `newline` cell joins), J04 (`continue_entry`, `new_entry`), J11 (`no_space`) | Verified. Controls EE 6. |
| AC-080 | J02, J06 | Verified. Repeated header rows and items are left out and recorded; a continuation marker stays as printed and is recorded with its unit. |
| AC-024 | J07, J08, J09 | Verified. |
| AC-025 | J10 | Verified. |
| AC-026 | A01, A02, A03 | Verified. Control EE 6. |
| AC-027 | A04, A05, H02 | Verified. |
| AC-028 | A06, J02 | Verified. |
| AC-081 | A08, A09 | Verified. |
| AC-030 | A07 | Verified. Control EE 6. |
| AC-031 | J13 | Verified. |
| AC-097 | J13 | Verified, including a heading with no text named by its label. |
| AC-082 | A06 | Verified. |
| AC-089 | A10, A11 | Verified. Joined text, cells and furniture get one plain version each; a null answer gives a copy. |
| AC-096 | inspection (EE 9) | Verified by inspection. |
| AC-087 | A11 | Verified. Control EE 6. |
| AC-092 | C01, C02, B01, A12 | Verified. Off sends no plain-version request and keeps what `document.json` holds; on again asks only for texts without one. |
| AC-093 | T14; no translator request in every run without `translate_to` | Verified. |
| AC-085 | T01, T12, T13 | Verified. |
| AC-039 | T02 | Verified. |
| AC-040 | T05 | Verified. |
| AC-041 | T08 | Verified. |
| AC-042 | T09 | Verified. |
| AC-043 | T11 | Verified. |
| AC-044 | T10 | Verified. |
| AC-091 | T01, T15 | Verified. |
| AC-045 | `report/test_html.py` no-verifier test; H01; ledgers in X01 | Verified. |
| AC-046 | X02, G01 | Verified. |
| AC-047 | X02, A19, A20, A21, A28 | Verified for chains, decisions, the outline and plain versions: corrections used only when they pass every check, problems without a correction listed. |
| AC-048 | T06, T07 | Verified. |
| AC-049 | A02, A06, T05, T07, X01 | Verified in `document.json`, `run.json` and the CLI summary. |
| AC-050 | A01, A05, A11, T05 | Verified. No retry message cites a hint, and a decision differing from a hint is kept with no second request. |
| AC-051 | J01, A27, X02, `test_runner.py` ledger test, T01 | Verified. |
| AC-052 | X03, T14, B01, A26, X01 | Verified. |
| AC-053 | A26 | Verified for the question before the first assembly request. Concurrent requests share the run's `SpendGuard`, whose concurrent checks the reused extraction tests cover (inspection of `assembly.py`). |
| AC-054 | `test_runner.py` rerun test; A16 | Verified. An unchanged rerun asks nothing; a changed page re-joins only the chains holding its items. |
| AC-094 | T03, T04 | Verified. |
| AC-056 | A22 | Verified. A verifier turned on later reviews the kept answers with no new assembly-model request. |
| AC-057 | A17, A18 | Verified. A failed chain request keeps the answers already saved, and a damaged `document.json` is made again from them with a warning. |
| AC-058 | A17 | Verified. A chain request answered with HTTP 400 stops the run as `failed` naming the chain; the next run asks only for that chain. |
| AC-059 | H01, H02, H03, `report/test_html.py` no-verifier test | Verified. |
| AC-064 | every scenario above | Verified for every case it names, with the targeted increase in Scenario Budget. |
| AC-065 | EE 2, EE 3, inspection of `.github/workflows/ci.yml` | Verified locally on 3.13 and 3.14, and CI runs both. That the two checks still gate merges to `main` is a branch-protection setting this checkout cannot show; Reviewer to confirm on the pull request. |
| AC-066 | EE 7 | Failed: `scripts/smoke_installed_wheel.py` passes 3 of 13 checks. Routed to Developer as `IMPLEMENTATION`; see Open Findings. |
| AC-067 | EE 7, EE 8 | Verified: the wheel installs into a fresh environment and imports (EE 7's first checks), and `twine check` passes the wheel and sdist. |
| AC-068 | inspection of `pyproject.toml` | Verified for the package description. README part pending Documenter. |
| AC-069 | inspection of `.release-please-manifest.json` (`0.4.0`) and `pyproject.toml` (`0.4.0`) | Verified by inspection as for 0.4.0. Pending release after sign-off and merge. |
| AC-070 | none | Pending Documenter. |
| AC-071 | EE 4 | Verified for the generated reference pages (current after regeneration and formatting). Guide coverage pending Documenter. |
| AC-072–AC-074 | none | Pending Documenter. |
| AC-075–AC-077 | none | Pending User: real runs reviewed and accepted. |

## Scenario Budget

Default ceiling: five new or materially expanded scenarios per active-change
source file, charged to each file whose new behavior a scenario materially
verifies. Corrections of tests broken by replaced contracts (the four-step run,
the `missing_page_files` wording, the stand-in's new routes and canned outline)
keep their scenarios' existing allocations and are listed in EE 1.

User addition (asked 2026-12-01 and approved by the user): a targeted increase
for the cases `AC-064` names or that are an AC's only evidence, limited to
`assembling/chains.py` 13, `assembling/assembly.py` 15 and `assembling/llm.py`
8. No other area was increased.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `assembling/chains.py` | none | J01–J13 (13) | Increase to 13 approved by the user |
| `assembling/assembly.py` | none | A02, A03, A04, A06, A09, A10, A12–A18, A22, A24 (15) | Increase to 15 approved by the user |
| `assembling/llm.py` | none | A04, A05, A08, A19, A20, A21, A23, A28 (8) | Increase to 8 approved by the user |
| `assembling/validators.py` | none | A01, A02, A06, A07, A11 (5) | none |
| `assembling/agents.py` | none | A01, A02, A07, A11 (4) | none |
| `assembling/prompts.py` | none | A04, A10, A25 (3) | none |
| `translating/translation.py` | none | T01–T04, T15 (5) | none |
| `translating/validators.py`, `translating/agents.py` | none | T05 (1 each) | none |
| `translating/llm.py` | none | T06, T07 (2) | none |
| `translating/prompts.py` | none | T01, T10 (2) | none |
| `pipeline/runner.py` | 0.4.0 runner tests | X01, A15, A17, A26, T08 (5) | none |
| `costs/budget.py` | 0.4.0 estimate tests | X03, A26, T14, B01 (4) | none |
| `api.py` | 0.4.0 API tests | T09, P01, P02, P03 (4) | none |
| `cli.py` | 0.4.0 CLI tests | T12, T13, C01, C02 (4) | none |
| `config/schemas.py` | example-file test | X02, A27, T11, G01 (two rows) (5) | none |
| `report/html.py` | 0.4.0 report tests | H01, H02, H03 (3) | none |
| `verifying/validators.py` | 0.4.0 hint tests | A05 (1) | none |
| `providers/ledger_model.py` | 0.4.0 ledger tests | J01 (1) | none |
| `providers/uploads.py` | 0.4.0 upload tests | A08 (1) | none |
| `utils/answers.py` | none | A16, A17 (2) | none |
| Other changed modules | reused suites | none | none |

Test paths below are under `tests/pydelity/`. "…" repeats the file above.

| ID | Scenario | Test | State |
| --- | --- | --- | --- |
| J01 | Sentence across a break: one unit, `dehyphenate`, pieces and boxes, one joiner request and its ledger line | `assembling/test_chains.py::test_a_sentence_across_a_break_joins_into_one_unit_with_both_pieces` | Done |
| J02 | Table across three pages: repeated header rows and titles left out and recorded | `…::test_a_table_across_three_pages_leaves_out_repeated_headers_and_titles` | Done |
| J03 | Split row: `repeat` and `newline` cell joins | `…::test_a_split_row_merges_cell_by_cell_with_repeat_and_newline_joins` | Done |
| J04 | List across breaks: `continue_entry`, `new_entry`, entry IDs and sources | `…::test_a_list_continues_an_entry_and_starts_a_new_one_across_a_break` | Done |
| J05 | `no_content` break ends the chain | `…::test_a_no_content_break_ends_the_chain_around_an_empty_page` | Done |
| J06 | Continuation marker kept as printed and recorded with its unit | `…::test_a_continuation_marker_stays_as_printed_and_is_recorded_with_its_unit` | Done |
| J07 | Tables of different widths lined up by the answer's spans | `…::test_a_table_with_fewer_columns_on_a_later_page_lines_up_by_the_answer_s_spans` | Done |
| J08 | Box given in two forms joined into one table | `…::test_a_box_given_as_a_table_and_a_container_joins_into_one_table` | Done |
| J09 | Figure after a table linked in a cell | `…::test_a_figure_after_a_table_is_shown_in_a_cell_and_stays_its_own_unit` | Done |
| J10 | Container across a break becomes one document container | `…::test_a_container_across_a_break_becomes_one_container_holding_every_item` | Done |
| J11 | Chinese text joined with `no_space` | `…::test_chinese_text_across_a_break_joins_with_no_space` | Done |
| J12 | Verdict naming a missing item: `verdict_not_applied`, run completes | `…::test_a_verdict_naming_a_missing_item_is_skipped_and_listed_and_the_run_completes` | Done |
| J13 | `section_path` and `section_path_text`, a heading without text named by its label | `…::test_each_unit_s_section_path_lists_its_headings_with_their_text` | Done |
| A01 | Reference outside the chain fails only `references`, is sent back, then kept | `assembling/test_assembly.py::test_a_chain_answer_naming_nothing_is_sent_back_with_its_failure` | Done |
| A02 | Reference used twice on every attempt: chain split, `chain_split` listed | `…::test_a_chain_answer_that_keeps_using_a_reference_twice_stays_split` | Done |
| A03 | Model says it cannot join: split with no retry | `…::test_a_chain_the_model_cannot_join_stays_split_without_a_retry` | Done |
| A04 | Differing judgments: one arbiter request with both judgments and both images, decision recorded and followed | `…::test_a_break_whose_judgments_differ_is_decided_by_one_request` | Done |
| A05 | Decision differing from a start-marker hint: kept, not sent back, hint listed once by page-break verification | `…::test_a_decision_that_differs_from_a_hint_is_kept_and_never_sent_back` | Done |
| A06 | Outline's unmatched contents entry and left-out heading kept and listed | `…::test_an_outline_lists_unmatched_contents_entries_and_left_out_headings` | Done |
| A07 | Outline failing `tree` sent back, final kept and listed | `…::test_an_outline_that_is_not_a_tree_is_sent_back_then_kept_and_listed` | Done |
| A08 | Outline request carries the PDF, headings, contents units and bookmarks | `…::test_the_outline_request_carries_the_pdf_headings_contents_and_bookmarks` | Done |
| A09 | No headings: no outline request, empty outline | `…::test_a_document_with_no_headings_gets_an_empty_outline_without_a_request` | Done |
| A10 | Plain versions of joined text, cells and furniture; null gives a copy | `…::test_every_text_gets_one_plain_version_and_a_null_answer_gives_a_copy` | Done |
| A11 | Plain-version answer missing a text: sent back, then listed | `…::test_a_plain_version_answer_missing_a_text_is_sent_back_then_listed` | Done |
| A12 | `plain_text` off, on, off, on: requests only for texts without a plain version | `…::test_turning_plain_text_off_and_on_asks_only_for_texts_without_one` | Done |
| A13 | Furniture outside the flow by default | `…::test_page_furniture_stays_outside_the_reading_flow_by_default` | Done |
| A14 | Furniture in the flow with `keep_page_furniture` | `…::test_keep_page_furniture_places_page_furniture_in_the_reading_flow` | Done |
| A15 | One-page PDF | `…::test_a_one_page_pdf_is_assembled_without_page_breaks` | Done |
| A16 | Rerun after one page is made again re-joins only its chains | `assembling/test_reruns.py::test_a_page_made_again_rejoins_only_the_chains_holding_its_items` | Done |
| A17 | Failed chain request stops the run; next run asks only for what is missing | `…::test_a_failed_chain_request_stops_the_run_and_the_next_run_asks_only_for_it` | Done |
| A18 | Damaged `document.json` made again with a warning and no request | `…::test_a_damaged_document_is_made_again_from_the_saved_answers` | Done |
| A19 | Verifier correction passing every check is used | `assembling/test_assembly.py::test_a_verifier_correction_that_passes_every_check_is_used` | Done |
| A20 | Verifier correction failing a check is not used and is listed | `…::test_a_verifier_correction_failing_a_check_is_not_used_and_is_listed` | Done |
| A21 | Verifier problems without a correction listed, answer kept | `…::test_a_verifier_problem_without_a_correction_is_listed_and_the_answer_kept` | Done |
| A22 | Verifier turned on later reviews kept answers only | `assembling/test_reruns.py::test_turning_the_verifier_on_later_reviews_the_kept_answers_only` | Done |
| A23 | Rotated pages: joiner and arbiter images upright | `assembling/test_assembly.py::test_rotated_pages_are_shown_upright_to_the_joiner_and_the_arbiter` | Done |
| A24 | Right-to-left document in the page files' order | `…::test_a_right_to_left_document_follows_its_page_files_reading_order` | Done |
| A25 | Assembly's instructions only in assembly's requests | `…::test_assembly_instructions_reach_only_assembly_requests` | Done |
| A26 | `max_cost` question before the first assembly request; no stops | `…::test_a_max_cost_question_comes_before_the_first_assembly_request` | Done |
| A27 | `advanced.assembly.model` and `effort` | `…::test_the_assembly_model_and_effort_settings_choose_its_model` | Done |
| A28 | A decision reviewed by assembly's verifier; its correction is used | `…::test_a_decision_the_verifier_corrects_links_the_chain_its_correction_gives` | Done |
| T01 | Translation on: every text, joined text once, plain versions | `translating/test_translation.py::test_translation_on_translates_every_text_once_with_plain_versions` | Done |
| T02 | Text already in the target language copied, not sent | `…::test_a_text_already_in_the_target_language_is_copied_not_sent` | Done |
| T03 | Off keeps translations, on again reuses them | `…::test_translation_off_keeps_the_translations_and_on_again_reuses_them` | Done |
| T04 | Changed target replaces translations with no assembly request | `…::test_a_changed_target_language_replaces_the_translations_without_assembling` | Done |
| T05 | Translation answer missing a text: sent back, kept, listed | `…::test_a_translation_answer_missing_a_text_is_sent_back_then_kept_and_listed` | Done |
| T06 | Translation verifier correction used | `…::test_a_translation_verifier_correction_that_passes_the_check_is_used` | Done |
| T07 | Translation verifier problem listed | `…::test_a_translation_verifier_problem_without_a_correction_is_listed` | Done |
| T08 | Pause after assembly before translation | `…::test_a_run_pauses_after_assembly_before_translation` | Done |
| T09 | `translate()`/`atranslate()` never pause and reuse | `…::test_translate_runs_every_step_without_pausing_and_then_reuses_the_document` | Done |
| T10 | Translation's instructions only in its requests | `…::test_translation_instructions_reach_only_translation_s_requests` | Done |
| T11 | `advanced.translation.model` and `effort` | `…::test_translation_s_model_setting_chooses_its_model_and_effort` | Done |
| T12, T13 | `--translate-to`, `-t` | `test_cli.py::test_translate_to_translates_the_document_after_assembly` (two rows) | Done |
| T14 | Estimate adds translation only with `translate_to`, its verifier only when on | `costs/test_budget.py::test_the_estimate_adds_translation_only_with_translate_to_and_its_verifier_when_on` | Done |
| T15 | A translation left without a plain version is listed | `translating/test_translation.py::test_a_translation_left_without_a_plain_version_is_listed` | Done |
| H01 | Report: outline, units, joins, plain versions, verifier outcomes | `report/test_html.py::test_report_shows_the_document_with_its_outline_joins_plain_versions_and_verifier` | Done |
| H02 | Report: decision with reason, issue links to units | `…::test_a_decision_at_a_break_is_shown_with_its_reason_and_issues_link_to_units` | Done |
| H03 | Report: translations | `…::test_report_shows_each_unit_s_translations` | Done |
| P01 | `aassemble()` runs earlier steps, `assemble()` reuses | `test_api.py::test_aassemble_runs_the_earlier_steps_first_and_assemble_reuses_the_document` | Done |
| P02 | `assemble()` with some pages warns and assembles nothing | `…::test_assemble_with_only_some_pages_warns_and_assembles_nothing` | Done |
| P03 | `load()` returns the document only while it matches | `…::test_load_returns_the_document_only_while_its_page_files_match` | Done |
| C01, C02 | `--no-plain-text`, `-npt` | `test_cli.py::test_no_plain_text_makes_no_plain_versions_and_leaves_them_out_of_the_estimate` (two rows) | Done |
| B01 | Estimate with `plain_text` off | `costs/test_budget.py::test_the_estimate_leaves_plain_versions_out_with_plain_text_off` | Done |
| G01 | Per-step `verify` overrides (two rows) | `config/test_loading.py::test_assembly_s_and_translation_s_verifiers_follow_verify_unless_set_alone` | Done |
| X01 | Fourth CLI run assembles after the pause and lists its issue (expanded) | `test_cli.py::test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment` | Done |
| X02 | `--verify` adds assembly's verifier requests (expanded) | `test_cli.py::test_verify_adds_a_verifier_request_for_each_step_and_to_the_estimate` | Done |
| X03 | Estimate rows for assembly with and without its verifier (expanded) | `costs/test_budget.py::test_the_estimate_covers_the_later_steps_and_their_verifiers_only_when_they_run` | Done |

## Execution Evidence

All commands ran from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-01
against the inputs in Assessed Inputs.

1. Baseline at `990f502`, before any test change:
   `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q` gave 259
   passed, 33 failed: the stand-in had no route for assembly's requests, and
   tests expected 0.4.0's three-step run. Corrected to the new contract, in the
   tests' existing scenarios: the step lists and summaries now include
   `assembly`, the run pauses after page-break verification, the
   `missing_page_files` message names both steps, the stand-in answers chains,
   decisions, the outline, plain versions, translations and their verifiers,
   and the 1965 scan has a canned outline. Two report tests now run step by step
   to page-break verification (`_run_through_page_breaks`), and one supplies an
   outline answer.
2. Python 3.13 on the final test tree (`5eaaeca14f7899b3`):
   `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q` gave 359
   passed, 0 failed, 0 skipped. Doctests:
   `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src` gave 46
   passed, 1 skipped. Supersedes the earlier 337-test run, which predated T15
   and the scenarios under the user's increase.
3. Python 3.14.10 on the same tree: `UV_PROJECT_ENVIRONMENT=$TMPDIR/venv-py314
   uv run --locked --python 3.14 pytest --numprocesses auto -p no:cacheprovider
   -q` gave 359 passed (exit 0); doctests 46 passed, 1 skipped.
4. Lint on the same tree: `.venv/bin/ruff check scripts src tests`,
   `.venv/bin/ruff format --check scripts src tests` (124 files formatted),
   `.venv/bin/ty check scripts src tests` and
   `.venv/bin/interrogate scripts src tests` (100%) all pass. Earlier this
   session, `python scripts/generate_reference_docs.py`, then
   `uv run --locked prek exec prettier-markdown -- node scripts/format_markdown.mjs`,
   left no change under `docs/`. That result still holds because `src/`,
   `scripts/` and `docs/` have not changed since.
5. Stability: the new and changed suites (`tests/pydelity/assembling`,
   `tests/pydelity/translating`, `test_cli.py`, `report`, `test_api.py`) passed
   118 of 118 five times in a row with `--numprocesses auto`, and
   `test_reruns.py` passed 10 of 10 parallel runs alone. One run of
   `tests/pydelity/assembling` while it was being written had one failure. That
   run overlapped another writer adding tests to the same folder (the folder's
   test count changed from 32 to 41 between runs), and the failure did not
   recur in any later run, so it is attributed to the files changing mid-run,
   not to the tests.
6. Negative controls, scratch pytest plugins outside the repository, each
   patching one behavior for one run of the named test (selected by
   `NEGATIVE_CONTROL` or `CONTROL`). Each test fails under its control and
   passes without it:
   - `$TMPDIR/negctl/negative_controls.py`: `dehyphenate` as a space fails J01;
     `newline` cell join as a space fails J03; no `references` check fails A01;
     no `tree` check fails A07; no `plain_versions` check fails A11; a failing
     correction marked applied fails A20. Two first-draft controls passed, which
     showed A01's first answer failing two checks and J03's control patching an
     unused path; A01 was tightened so only `references` fails, and J03's
     control replaced.
   - `$TMPDIR/negctl_chains/`: markers left without their unit fails J06; every
     column span forced to 1 fails J07; no box links fails J08; no offered
     figures fails J09; no container links fails J10; `no_space` as a space
     fails J11; no piece problem detected fails J12 (`KeyError`); no outline
     ancestors, and separately no label fallback for a heading without text,
     each fail J13.
   - `$TMPDIR/negctl_assembly/`: a null plain-version answer given no copy fails
     A10; held plain versions dropped fails A12; `keep_page_furniture` forced on
     fails A13 and forced off fails A14; assembly skipped for one page fails A15;
     verifier issues dropped fails A21; assembly's page images not turned fails
     A23; units re-sorted by box position fails A24; the arbiter's answer kept
     over the verifier's correction fails A28.
   - `$TMPDIR/negctl_reruns/`: saved chain answers not loaded fails A16 and A17;
     answers not saved fails A17; a damaged document rebuilt without a warning
     fails A18; kept answers with no review not sent to the verifier fails A22.
   - The translation scenarios' controls (scratch plugin in this session's
     scratchpad, `CONTROL` variable) fail T02, T03, T05, T06, T07, T08, T10 and
     T11.
7. Wheel smoke test: `uv build --out-dir $TMPDIR/smoke-dist`, then
   `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
   $TMPDIR/smoke-dist/pydelity-0.4.0-py3-none-any.whl`: exit 1, "3 of 13 checks
   passed". The wheel installs and imports; every run then fails on
   `No outliner answer for outline (mock provider)` (HTTP 400), because the
   script gives the stand-in no outline answer and still expects 0.4.0's four
   model requests (`EXPECTED_REQUESTS = [("upload", 200)] + [("model", 200)] * 4`).
   `scripts/` and `src/` are unchanged since, so this result stands.
8. `uvx --from twine twine check` on the built wheel and sdist: passed.
9. Inspection: `assembling/` and `translating/` prompts, defaults and code name
   no document type or domain, hold no language word lists, and assume no
   writing direction (`AC-019`); `simplifier_instructions` states the aim
   generally, with no particular mark, notation or example (`AC-096`); assembly
   does no hint comparison of its own, sends the survey's hints to the arbiter
   and outliner as context, and lists hint differences only through page-break
   verification, as the design's Review issues section lists (`AC-050`). The
   new test files hold no workflow identifiers (searched for AC/DEV IDs,
   scenario IDs, step numbers, cycle words and dates).

## Open Findings and Dependencies

- `IMPLEMENTATION` (Developer), `AC-066`, routed 2026-12-01:
  `scripts/smoke_installed_wheel.py` runs only through page-break verification
  and expects four model requests (EE 7). DEV-012 records this as a known
  limitation waiting on the stand-in's routes; those routes and the 1965 scan's
  canned answers now exist. Required correction: run every step through
  assembly and translation with the stand-in (`--translate-to` on the CLI run,
  `translate_to` in the Python run); give the stand-in the outline answer from
  `tests/fixtures/assembly_answers/irs_form_1040a_1965_scan.json`, read with
  `read_assembly_answers` from `tests/fixtures/mock_providers.py` (plain
  versions and translations are answered by default, as that module's
  docstring describes); check in `_LOAD_CHECK` that `document.json` loads with
  units and translations; and list the new requests in `EXPECTED_REQUESTS`.
  Reproducer: EE 7. If the stand-in or its answer files lack something the
  script needs, that is Tester's to add.
- `AC-065`: Reviewer to confirm that "Lint and test" and "TruffleHog secret
  scan" still gate merges to `main`.
- Pending Documenter: `AC-068` (README), `AC-070`, `AC-071` (guides),
  `AC-072`–`AC-074`. Pending User: `AC-075`–`AC-077`. Pending release:
  `AC-069`.

## Resume or Handoff

Every current AC except `AC-066` has its Testing evidence or a recorded
later-role dependency. The full gate waits only on the smoke-script correction,
routed to Developer.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `scripts/smoke_installed_wheel.py passes 3 of 13 checks on the built wheel: it gives the stand-in no outline answer and still expects 0.4.0's four model requests, so the installed-wheel smoke test does not run assembly and translation (AC-066).`
`Purpose`: `FULL` `Target`: `NONE`
`Assessed Inputs`: `scope 41773f28d32f413a, design 25b312a5ef078cbf, plan 159f6241b5b0269b, context 9556cdc82e3ca38a; src, scripts, docs, pyproject.toml and uv.lock at 990f502; tests dirty tree 5eaaeca14f7899b3`
`Next Action`: `On RESUME, reconcile what Developer changed (scripts/smoke_installed_wheel.py and anything else, with its content identities); build the wheel and run the smoke script again (EE 7) and twine check (EE 8); rerun EE 2–4 if src, scripts, tests or docs changed; mark AC-066; then, with no other gap, set the report COMPLETE and hand off to Reviewer (IMPLEMENTATION).`
