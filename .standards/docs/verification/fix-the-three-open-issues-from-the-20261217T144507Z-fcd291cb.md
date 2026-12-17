<!-- STANDARDS
Artifact: VERIFICATION
Cycle: fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb
-->

# Verification Report

`Cycle`: `fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb` `Mode`:
`REVERIFY` `Status`: `BLOCKED` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

## Assessed Inputs

Reverification after recovery frame 1 (Decision 4, DEV-008). The bullets below
this one describe the first pass and stay as its history.

- Current inputs: scope `de9ecaf46325` (unchanged), architecture
  `b726f2c0e1f2` (Decision 4, build step 6, technical criterion for `AC-014`,
  `AC-030`, `AC-031`, `AC-024`), development plan `7e9524421932` (`COMPLETE`,
  DEV-001 to DEV-008 `DONE`, cadence `AFTER_IMPLEMENTATION`, `Current Increment`
  `NONE`), `.standards/CONTEXT.md` `e424dd34f19f` and
  `artifacts/decisions_and_backlog.md` `720c4bd84807` (both unchanged).
  Acceptance set unchanged.
- Implementation: `db90d62`. Since the first pass (`537863f`), DEV-008 changed
  `verifying/prompts.py` (`Roles.` paragraph), `verifying/validators.py`
  (`_join_role_problems` in `check_joins`), `assembling/chains.py`
  (`_piece_problem` skips a piece between two roles) and
  `verifying/verification.py` (`_INSTRUCTIONS_ALLOWANCE_CHARS` 22,000 to 29,000).
  The first pass's test changes are committed in `89f8cfc`. Tester's changes in
  this pass are uncommitted: 3 files under `tests/` (215 insertions, 9
  deletions, diff sha256 `98972e8e15e4`), listed under Scenario Budget.
- Reason: Developer's `RESUME` after the `ARCHITECTURE` correction. Same session
  limits as the first pass. Tester restores Suspended Assignment 1.

First pass:

- Scope `de9ecaf46325`, architecture `aaa5577653af`, development plan
  `1afe4f95dc1c` (`COMPLETE`, DEV-001 to DEV-007 `DONE`, cadence
  `AFTER_IMPLEMENTATION`, `Current Increment` `NONE`), `.standards/CONTEXT.md`
  `e424dd34f19f`, `artifacts/decisions_and_backlog.md` `720c4bd84807` (git blob
  hashes, first 12 characters). Current acceptance set: `AC-001` to `AC-011`,
  `AC-013`, `AC-014`, `AC-016` to `AC-024`, `AC-026` to `AC-032`. `AC-012`,
  `AC-015` and `AC-025` are retired.
- Implementation: `537863f`. Active change: `3df7b89` to `537863f` (14 source
  files under `src/pydelity/`). No change to `pyproject.toml`, `uv.lock`,
  `scripts/`, `examples/`, `justfile` or CI.
- Tests: Tester's uncommitted changes to 14 files under `tests/` (1584
  insertions, 8 deletions against `537863f`): the new required fields in the
  canned answers under `tests/fixtures/` and in hand-built answers, page items
  and verdicts, plus the new scenarios listed under Scenario Budget.
- Environment: macOS, Python 3.13.9 in `.venv` (editable install), pydantic
  2.14.4, pydantic-ai 2.81.0, PyMuPDF 2.1. Python 3.14.10 in a scratch
  environment synced from `uv.lock` (`uv sync --locked --python 3.14` with
  `UV_PROJECT_ENVIRONMENT` and `UV_CACHE_DIR` in the session scratchpad, since
  the sandbox blocks the default uv cache).
- Reason: initial full verification after Developer's forward handoff. Session
  metadata is not available. This assessment is rebuilt from the persisted
  records and the repository, in a conversation that holds no Developer
  implementation history.
- Project references loaded: `NONE` (no `.standards/project-references/`).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Gemini end-to-end" is
`assembling/test_assembly.py::test_caption_links_and_level_changes_run_end_to_end_on_a_gemini_model`.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | `extracting/test_extraction.py::test_both_page_prompts_say_how_to_label_section_titles_and_cross_page_captions` | VERIFIED: both page prompts hold the heading rule and the kept caption rule; the Captions paragraph names no direction; only the verifier's review list holds the section-title check. |
| AC-003 | `assembling/test_assembly.py::test_both_outline_forms_keep_a_section_title_that_names_its_table`; existing outline check tests (`test_an_outline_lists_unmatched_contents_entries_and_left_out_headings`) | VERIFIED: the PDF and text forms both carry the `Left out.` rule that keeps such a heading as a node; `check_headings` is unchanged and accepts heading nodes. |
| AC-004 | Existing `assembling/test_chains.py::test_each_unit_s_section_path_lists_its_headings_with_their_text`, `projecting/test_projection.py::test_a_unit_placed_inside_its_section_s_record_joins_the_section_s_window`, `proposing/test_domain_schema.py::test_a_box_part_sits_in_the_section_of_the_first_unit_it_holds` | VERIFIED by reuse: no code change; a table after a heading node gets that node as its section, and both later steps place units by `section_path`. The real-document outcome is AC-021. |
| AC-005 | `extracting/test_validators.py::test_captions_check_needs_each_caption_to_name_an_item_or_a_neighboring_page`; the prompt test above | VERIFIED: a caption with only `caption_of_page`, or with both fields, passes; a non-caption setting it fails strictly; the rule is in both page prompts. |
| AC-006 | Gemini end-to-end | VERIFIED: a caption ending page 1, flagged `after`, is linked by the decision to the chart opening page 2; its unit's `caption_of` names the chart's unit. |
| AC-007 | `assembling/test_chains.py::test_a_caption_opening_a_page_links_to_the_figure_ending_the_page_before`; `report/test_html.py::test_report_shows_caption_links_and_level_changes_across_breaks` | VERIFIED: a source line opening page 2 is linked to the chart ending page 1. |
| AC-008 | `verifying/test_prompts.py::test_the_verdict_rules_say_how_captions_link_and_nested_lists_keep_their_depth`; `verifying/test_validators.py::test_caption_links_in_either_direction_pass_every_check`, `::test_a_caption_link_that_breaks_a_rule_fails_the_caption_links_check` (11 rows); Gemini end-to-end | VERIFIED: the judge, verifier and decision model get the rule with no direction words; each of the 9 strict and 2 non-strict rules fails as designed and consistent links pass; `compare_verdicts` reports a link difference when neither verdict continues (the Gemini run gets a decision for it). |
| AC-009 | `test_a_caption_opening_a_page_links_to_the_figure_ending_the_page_before`; `test_a_caption_link_naming_page_furniture_is_skipped_with_an_issue`; the verdict rule in the prompt test | VERIFIED: a link changes no unit's pieces, joins, order or `section_path`; only linked items are named; a link to page furniture is skipped with `verdict_not_applied`. |
| AC-010 | `test_a_caption_opening_a_page_links_to_the_figure_ending_the_page_before` | VERIFIED: the domain schema's and projection's requests show `"caption_of"` on the caption's line in the same form as an on-page link. |
| AC-011 | `assembling/test_chains.py::test_a_sub_list_that_runs_over_two_breaks_keeps_its_depth_on_each_page`; Gemini end-to-end; report test | VERIFIED: the lead-in entry and its sub-list are one list unit, the sub-list one level below. |
| AC-027 | `test_a_sub_list_under_a_nested_entry_goes_back_out_to_each_outer_list`; `test_a_nested_list_carried_on_by_a_new_entry_keeps_its_depth_after_the_break` | VERIFIED: entries after a sub-list go back to the parent's list or one further out, with no issue. |
| AC-013 | `test_a_sub_list_that_runs_over_two_breaks_keeps_its_depth_on_each_page`; `test_a_nested_entry_cut_by_the_break_keeps_its_depth_after_the_break`; Gemini end-to-end | VERIFIED: shifted entries keep their page file's marker and text. |
| AC-028 | `test_a_sub_list_that_runs_over_two_breaks_keeps_its_depth_on_each_page` | VERIFIED: the sub-list keeps level 1 on the third page, and a list nested there sits at level 2 (shifts composed in break order). |
| AC-029 | `test_a_nested_list_carried_on_by_a_new_entry_keeps_its_depth_after_the_break`; `test_a_nested_entry_cut_by_the_break_keeps_its_depth_after_the_break` | VERIFIED for `new_entry` and `continue_entry`. |
| AC-014, AC-030, AC-031, AC-024 / Decision 4 role rule | `verifying/test_prompts.py::test_the_verdict_rules_keep_each_piece_between_items_of_one_role`; `assembling/test_chains.py::test_a_list_under_a_heading_that_ends_the_page_stays_out_of_the_heading`; `verifying/test_validators.py::test_a_title_cut_by_the_break_joins_two_headings_and_passes_every_check`; existing `verifying/test_validators.py::test_a_piece_that_ends_in_page_furniture_fails_the_furniture_check` | VERIFIED: the judge, verifier (same request) and decision model get the `Roles.` paragraph, which names no document type, language, printed word or page side, and item lines give each role. On the stand-in with `check_retries` 0, a `new_entry` from a heading ending page 1 to the bullets opening page 2 fails only `joins`, strictly, naming both items and roles; assembly lists it once as `verdict_not_applied` (`pieces[0]`); the heading stays a heading unit and outline node, and the bullets stay a list of their own at levels 0 in its section. `continue_text` between two headings passes every check. A piece from page furniture still fails only `furniture`. Caption links are unaffected (AC-008 tests, rerun). |
| AC-014, AC-030 | The verifying prompt test above; `verifying/test_validators.py::test_a_level_change_outside_its_limits_fails_the_joins_check` (5 rows) | VERIFIED: the rules reach every model that decides a verdict; `level_change` missing on `new_entry` or set elsewhere fails strictly, above 1 strictly, below the earlier end's depth non-strictly, and the same value passes when the earlier item opens its page. |
| AC-031 | Existing `assembling/test_chains.py::test_a_list_continues_an_entry_and_starts_a_new_one_across_a_break` (now with `level_change` 0); existing `verifying/test_validators.py::test_a_lead_in_joined_into_a_numbered_entry_fails_the_joins_check` | VERIFIED by reuse: page levels stay as they are, and a lead-in still does not carry on into an entry with its own marker. |
| AC-016 | Gemini end-to-end; `providers/test_ledger_model.py::test_every_step_and_its_verifier_run_on_a_gemini_model_at_its_thinking_level`; OpenAI: `extracting/test_extraction.py::test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions`, `verifying/test_verification.py::test_the_step_s_instructions_reach_only_its_requests_and_rerun_only_it`, `assembling/test_assembly.py::test_every_request_but_page_breaks_streams_with_room_for_the_longest_answer`; Anthropic: every other test; schema inspection | VERIFIED: every changed request runs on each provider with the new fields. Inspection: `caption_of_page`, `caption_links`, `CaptionLink` and `level_change` have no pattern, bound or default, are required, and `OpenAIJsonSchemaTransformer(strict=True)` finds both answer schemas strict-compatible. The stand-in does not check request schemas, so this rests on the inspection. |
| AC-017 | `report/test_html.py::test_report_shows_caption_links_and_level_changes_across_breaks` | VERIFIED: the flagged item's line, the break card's caption link and box labels, `Level change`, the cross-break link in the same form as an on-page one, and shifted entry levels. |
| AC-018 | `just test` and `just lint` commands under Execution Evidence | VERIFIED on 3.13 and 3.14; coverage 95%, `coverage_badge.svg` current (95%, unchanged). |
| AC-019 | User's runs `20261217T193659Z-0c13a2e7` and `20261217T205823Z-c2e1d659`, `run.json`, `cost.jsonl` | VERIFIED: the output folder holds a `completed` run of all 146 pages with the earlier run's settings, no warnings and no unpriced requests; it records $60.30 (earlier $57.53). The first invocation ran survey to assembly and stopped in the schema step; the second reused those steps and ran schema and projection. |
| AC-020 | `document.json` outline, Tester inspection | VERIFIED: Annex I to III (106 to 108) and Annex VI, VI and VIII (123 to 125) are top-level nodes, the same level as Annex IV; "ii. Development Expenditure" (113) is under Annex IV and "Development Expenditure" (118) under Annex V; the contents entries for Annex I to III are no longer unmatched (earlier: unmatched as captions). |
| AC-021 | `document.json`, `schema_notes.json`, `domain.json`, Tester inspection; the user's review | VERIFIED: in `document.json` the tables at 106, 107 and 108 sit under their own annex and the table at 118 under "Development Expenditure" (earlier under "4.5 Adherence to Fiscal Responsibilities" and "i. Recurrent Expenditure"); in `schema_notes.json` Annex I to III map to `/properties/chapters/items`, like Annex IV to VIII, and "Development Expenditure" (118) to a subsection of Annex V, like Annex IV's sub-titles, so their tables go with their own annex or sub-title (earlier, Annex I to III were not sections and their tables went with 4.5). in `domain.json` each of Annex I to III is a chapter holding its own table, "4.5 Adherence to Fiscal Responsibilities" holds no table (earlier it ended with all three), and Annex V's "i. Recurrent Expenditure" and "Development Expenditure" hold one table each (earlier both under "i. Recurrent Expenditure"). The user confirmed the placements on review. |
| AC-022 | `document.json`, Tester inspection | VERIFIED: caption `u-p0017-005` ("Figure 2: East Africa Growth Projections") has `caption_of` `["u-p0018-001"]`, the chart that opens index 18 (earlier no link, role `other`). |
| AC-023 | `document.json`, Tester inspection | VERIFIED: list unit `u-p0009-008` holds entry 10 (index 9) at level 0 and i. to iv. (index 10) at level 1. |
| AC-019 to AC-024 after Decision 4 | A new acceptance run with `db90d62` in `pydelity-output/machakos_county_2026_cfsp_fixes2/` | BLOCKED on the user's run: the user chose to reuse the survey and page files of `machakos_county_2026_cfsp_fixes` (2026-12-17). Tester seeded the new folder with them. The run made on `537863f` stays the evidence for AC-019 to AC-023 until the new run replaces it. |
| AC-024 | The user's review; Tester comparison under Open Findings | BLOCKED: on review the user counts only the break 74-75 regression as worse and accepts every other change listed under Open Findings. The regression went to Architect and is corrected by Decision 4 and DEV-008; AC-024 needs the new run and the user's acceptance of it. |
| AC-032 | `just docs-reference` output | PENDING (Documenter): the generator already writes `caption_of_page`, `caption_links`, `level_change` and the `caption_links` check into 9 reference pages; Documenter must commit them and update the guides. |
| AC-026 | `artifacts/decisions_and_backlog.md` | PENDING (Documenter): remove the three open issues, record the lasting decisions, list postponed work. |

## Scenario Budget

Allocations hold across sessions. The new required fields added to canned and
hand-built answers reuse existing allocations (corrections of tests for the
replaced answer contract). The changed message expected for a caption that names
nothing is a correction of an existing scenario.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `verifying/prompts.py` (DEV-008) | see the row below | 1 more, 3 in all: `Roles.` rule for the judge, verifier and decision model | none |
| `assembling/prompts.py` (DEV-008) | see the row below | 1 more, 5 in all: the same scenario through `arbiter_instructions` | none |
| `verifying/validators.py` (DEV-008) | furniture-only test (reused) | 2 more, 20 in all: a piece between two roles fails `joins` strictly (cross-file, below); `continue_text` between two headings passes every check | raised to 20 for these 2 scenarios only (user, 2026-12-17, "Raise both") |
| `assembling/chains.py` (DEV-008) | none | 1 more, 10 in all: Machakos 74-75 shape on the stand-in, `check_retries` 0: strict `joins` failure in the break file, `verdict_not_applied`, heading unit kept as a node, list at page levels under it | raised to 10 for this scenario only (user, 2026-12-17, "Raise both") |
| `verifying/verification.py` (DEV-008) | estimate tests | 0: the allowance is checked by measurement | none |
| `extracting/prompts.py` | page-request tests | 2: heading and kept caption rules; `caption_of_page` rule in direction-free wording | none |
| `extracting/validators.py` | existing captions rows | 3: only `caption_of_page` passes; both fields pass; a non-caption setting it fails strictly | none |
| `extracting/extraction.py` | OpenAI page tests | 1: Gemini end-to-end (page file keeps the flag) | none |
| `extracting/schemas.py` | none | 1: Gemini end-to-end | none |
| `verifying/prompts.py` | none | 2: caption-link rule; nested-list and `level_change` rule | none |
| `verifying/schemas.py` | none | 1: Gemini end-to-end | none |
| `verifying/validators.py` | joins and lead-in tests | 18: Gemini end-to-end; links both ways pass; 11 rule rows; 5 `level_change` rows | raised to 18 for these scenarios only (user, 2026-12-17, "Raise both") |
| `verifying/verification.py` | no-content break test; OpenAI judge test | 0 | none |
| `review.py` | every break file's check list | 1: furniture link kept with its failure (`caption_links` check name) | none |
| `assembling/chains.py` | AC-004 and AC-031 tests above | 9: Gemini end-to-end; figure then caption; furniture link skipped; sub-list over two breaks; nested `new_entry`; nested `continue_entry`; back out to each outer list; 2 rows not applied (`level_change` 2, below level 0) | raised to 9 for these scenarios only (user, 2026-12-17, "Raise both") |
| `assembling/assembly.py` | OpenAI assembly tests | 1: Gemini end-to-end | none |
| `assembling/prompts.py` | none | 4: the 2 verdict-rule scenarios through `arbiter_instructions`; outline `Left out.` rule in both forms; chain request carries `level_change` (Gemini end-to-end) | none |
| `assembling/schemas.py` | docstrings only | 0 | none |
| `report/html.py` | break-card and unit-card tests | 1: report from a folder with a link and shifted entries | none |

DEV-008 made the hand-built kept verdict of
`verifying/test_validators.py::test_a_box_only_the_verifier_records_is_listed_after_the_kept_boxes`
join a heading to body text, which Decision 4 forbids. Its page helper
`_box_pages` now gives `p0005-001` as body text. That corrects the test for the
replaced contract and uses no allocation; no other test uses `p0005-001`.

The report test repeats the chains scenarios for a figure-then-caption link and
a sub-list after a lead-in in a report setting, so it uses no further
`chains.py` allocation.

## Execution Evidence

Reverification, 2026-12-17, repository root, on `db90d62` plus Tester's
uncommitted test changes:

- Before any test change,
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  648 passed, 1 failed
  (`test_a_box_only_the_verifier_records_is_listed_after_the_kept_boxes`, as
  DEV-008 recorded). After the correction, `tests/pydelity/verifying/test_validators.py`:
  62 passed. The new prompt scenario, `tests/pydelity/verifying/test_prompts.py`:
  3 passed.
- `just test` on 3.13, run as its commands as in the first pass: 652 passed;
  doctests 125 passed, 1 skipped; coverage 95%; `write_coverage_badge.py` exit
  0, `coverage_badge.svg` unchanged.
- `just test` on 3.14.10 (`/private/tmp/claude-501/venv314`, editable install
  of this tree, `COVERAGE_FILE` in the scratchpad): 652 passed; 125 passed, 1
  skipped; coverage 95%.
- `just lint-python` on 3.13 and 3.14 (check mode): `ruff check` passed; `ruff
  format --check` first found the new prompt test unformatted, Tester ran `ruff
  format` on it, then 155 files formatted; `ty check` passed; `interrogate`
  100%.
- `just docs-reference` and `lint-markdown`'s prettier step (`PREK_HOME`
  `/private/tmp/claude-501/prek`; prek fetched its hook from github.com): both
  exit 0; 9 Documenter-owned reference pages change (122 insertions, 54
  deletions), now with `page-break-checks.md` giving the role rule
  ("Both ends of every piece have the same role"). Tester restored them with
  `git checkout -- docs` for AC-032. `prek run markdownlint-cli2 --all-files`:
  passed. `zizmor --persona=auditor .`: no findings.
- Test validity: 6 mutations on a scratch copy of `src` loaded through
  `PYTHONPATH` (import path checked), each caught by its target test and no
  other: role check not called, a role failure that is not strict, and
  assembly applying a two-role piece (the chains scenario); a furniture end
  also failing `joins` (furniture test); headings never joining (heading
  test); no `Roles.` paragraph (prompt test).
- Instructions allowance (Tester measurement, scratch script): page-break
  instructions with no user instructions plus the verdict format, on the 46
  local surveys under `pydelity-output/` that load (7 do not): largest 28,618
  (`mobayes`), then 27,946 and 27,648; verdict format 9,864. The new
  `_INSTRUCTIONS_ALLOWANCE_CHARS`, 29,000, is above every one, and its comment
  gives the largest. Estimate tests pass in the runs above.

First pass. All commands ran in the repository root on 2026-12-17, on `537863f` plus the
test changes above.

- Before any test change, on `537863f`,
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  388 failed. After the canned answers gained the new fields: 311 failed. After
  the hand-built data gained them: 1 failed (the captions check's old message).
  Superseded by the runs below.
- `just test` on 3.13, run as its commands (the `uv run` wrapper cannot take
  the uv cache lock in the sandbox): `.venv/bin/python -m pytest --exitfirst
  --numprocesses auto --cov --cov-report=` (random order by pytest-randomly):
  649 passed; `.venv/bin/python -m pytest --exitfirst --doctest-modules src
  --cov --cov-append --cov-report=term-missing --no-cov-on-fail`: 125 passed, 1
  skipped, total coverage 95%; `.venv/bin/python
  scripts/write_coverage_badge.py`: exit 0, `coverage_badge.svg` unchanged
  (95%).
- `just test` on 3.14, the same commands with the scratch environment's
  `python` and `COVERAGE_FILE` in the scratchpad: 649 passed; 125 passed, 1
  skipped; coverage 95%.
- `just lint-python` on 3.13 and 3.14 (`ruff check`, `ruff format --check`, `ty
  check`, `interrogate` over `examples scripts src tests`): all pass,
  interrogate 100%.
- `just docs-reference` then `lint-markdown`'s prettier step (`prek exec
  prettier-markdown -- node scripts/format_markdown.mjs`, `PREK_HOME` in the
  scratchpad): both exit 0; 9 Documenter-owned reference pages change (116
  insertions, 50 deletions) to describe the new fields. Tester restored them
  with `git checkout -- docs` and left them for AC-032.
  `prek run markdownlint-cli2 --all-files`: passed. `zizmor --persona=auditor
  .`: no findings.
- Test validity: 12 mutations, each applied to a scratch copy of `src` loaded
  through `PYTHONPATH` (application code untouched), each caught by its target
  tests: links ignored by `link_captions`; `level_change` ignored; shifts not
  composed across breaks; `continue_entry` keeping page levels; `level_change`
  2 applied; a shift below 0 applied; a furniture link passing the check; a
  `level_change` above 1 passing `joins`; caption links not compared;
  `caption_of_page` on a body item passing; the report dropping the level
  change; the report dropping the page flag. One gap found and closed: the
  back-out test passed with `level_change` ignored, because the skipped shift
  left the same page levels. The four list-depth tests now also assert no
  issues, and the mutation fails all four of its targets.
- Schema inspection (scratch script): `PageAnswer` and `BreakVerdict` JSON
  schemas, before and after OpenAI's strict transform, contain no `pattern`,
  bound, length, `format` or `default` keyword, and list the new fields as
  required.

Limits: the stand-in provider does not validate request schemas; the
`Unit.caption_of` order when one caption names both on-page and cross-page items
(own page first) is checked by reading `link_captions`, not by a test.

## Open Findings and Dependencies

- Reverification, 2026-12-17: the user raised the budget for the role-rule
  scenarios and chose to reuse the survey and page files for the new run.
  Tester made `pydelity-output/machakos_county_2026_cfsp_fixes2/` (git-ignored)
  with `pdf_facts.json`, `pdf_survey.json`, `pages/` (146 files, identical to
  the source) and `figures/` copied from
  `pydelity-output/machakos_county_2026_cfsp_fixes/`. Page and survey
  fingerprints cover their inputs, not the output folder, and survey and page
  extraction code are unchanged since `537863f`, so the run reuses them and
  judges every break again. Blocking user action (matches
  `Active Work.BlockedOn`): run
  `uv run pydelity data/machakos_county_2026_cfsp.pdf -d pydelity-output/machakos_county_2026_cfsp_fixes2 -np`
  on `db90d62` (the earlier run's settings with this folder), about $40 from
  page breaks on, then review it for AC-024. Tester then inspects break 74-75
  and the outputs against the earlier runs for AC-019 to AC-024.
- Acceptance run for AC-019 to AC-024: the user chose to make it now, before
  the implementation review, rather than rework the scope. The user's run
  `20261217T193659Z-0c13a2e7` writes to
  `pydelity-output/machakos_county_2026_cfsp_fixes/` on `537863f` (`src/`
  clean). Its settings match the earlier run's (`20261217T041953Z-15282b04`)
  except `output_dir`. It spends the user's Anthropic key (the earlier run cost
  $57.53). AC-024 is the user's own review of that run.
- Survey check (Tester inspection, 2026-12-17): this cycle changes no survey
  code. `pdf_facts.json` matches the earlier run apart from `measured_at`, and
  `pdf_survey.json` has the same fingerprint, facts, checks, hints, label
  names and roles, and no issues. The rest differs in the model's wording.
  The `toc` label no longer allows `table`, but the earlier run extracted the
  contents pages (indexes 2 to 4) as lists, as this run does. The heading label
  still names annex titles, and a new continuation note says Figure 2's caption
  ends page 17 and its chart opens page 18. Survey cost $1.22 (earlier
  $1.23).
- Page extraction check (Tester inspection of all 146 page files against the
  earlier run, 2026-12-17): no page issues in either run; checks went back once
  on 5 pages (earlier 6), all passed; extraction cost $18.77 (earlier $18.41).
  - Titles: exactly four lines moved from caption to heading, the titles of
    Annex I to III (indexes 106 to 108) and Annex V's "Development Expenditure"
    (118). Annex IV, VI and VIII titles and the sub-titles at 111, 113 and 114
    stay headings.
  - Figure 2: its title, the last line of index 17 (earlier `other`), is a
    caption with `caption_of_page` `after`, and break 17-18 links it to
    `p0018-001`. The source lines under the continued Tables 6 and 8
    (`p0082-002`, `p0085-002`) also carry `before` and name their own page's
    table part. Break verification declined both links, leaving one kept
    non-strict `caption_links` issue on each break. The design expects this
    (retry cost, model has the final say), and each caption still names its
    own page's part of the joined table.
  - Entry 10: this run gives numbered paragraphs 1 to 10 (indexes 7 to 9) as
    body text, not a numbered list as before, like the document's other
    numbered paragraphs (198 as text, 9 numbered list entries, earlier 188
    and 19). The sub-list on index 10 is still a list at level 0. Break 9-10
    is `new_entry` from paragraph 10 (`p0009-008`) with `level_change` 1.
    Whether assembly makes the one list unit AC-023 names is checked in
    `document.json`.
  - Other label changes for AC-024: on index 1, "REPUBLIC OF KENYA" and
    "COUNTY GOVERNMENT OF MACHAKOS" became headings and "PAPER- 2026" reads
    "PAPER~ 2026"; on index 34, the theme line under "CHAPTER THREE" became a
    heading. The outline in `document.json` shows whether these add nodes.
    Every other heading difference is whitespace.
- Page-break check (Tester inspection of all 145 break files against the
  earlier run, 2026-12-17): every verdict is the model's, none verified; 88
  continue (earlier 86); page-break cost $11.86 for 149 requests (earlier
  $11.44 for 145). Three breaks went back once: 81-82 and 84-85 kept the
  `caption_links` issue noted under page extraction, and 130-131 passed on the
  second try. Only two breaks changed `continues` or their joins:
  - 9-10: `new_entry` from paragraph 10 to the sub-list, `level_change` 1
    (earlier, no join). `document.json` holds `u-p0009-008`, one list unit with
    entry 10 at level 0 and i. to iv. at level 1, which meets AC-023. Entry 10
    has no marker and keeps "10." in its text, since it came from a text item.
  - 74-75 (regression): `new_entry` with `level_change` 1 from the heading
    "i) Industrial Deepening and Special Economic Zone (SEZ) Development"
    (`p0074-010`) to the bullet list that opens index 75 (earlier, no join:
    "a new bulleted list under that heading"). Assembly made the heading the
    first entry of list unit `u-p0074-010`, so the bullets' `section_path` no
    longer ends at that heading, while the sibling headings ii) to v) on index
    75 stay headings. The `new_entry` rule lets a piece end in any text item,
    the new `Nested lists.` rule asks for a sub-list under "an entry that ends
    the earlier page with a lead-in", and neither the rules, the `joins` check
    nor assembly keep a heading out. The design does not settle whether a
    heading may end a `new_entry`. Owner: Architect (`ARCHITECTURE`), routed
    on 2026-12-17 after the user's review.
  - Break 17-18 holds the cycle's one caption link (Figure 2). Break 2-3, in
    the contents, keeps its `new_entry` and gains `level_change` 1, which shifts
    no level, since "1.0" already sits at level 1 on its page.
- `document.json` check (Tester inspection against the earlier run,
  2026-12-17): 561 units (earlier 557); 139 outline nodes (earlier 150); no
  node shared by both runs changed depth. Issues: 22 `heading_left_out`
  (earlier 5) and 23 `contents_unmatched` (earlier 26, the three annex entries
  now matched; the rest are the lists of tables and figures, as before).
  - Nodes added: the four annex titles and sub-title above, and the cover
    letter's "RE: 2026 COUNTY FISCAL STRATEGY PAPER (CFSP)" (index 0, top
    level; earlier a left-out heading), so the cover letter and the title page
    now sit under it (earlier no section).
  - Nodes lost: the 15 "Vision" and "Mission" labels of the sector sections
    (indexes 35 to 72), which the outline now leaves out as labels, so the
    units that sat under them (earlier up to 15 per sector) now sit under
    their sector heading; and "i) Industrial Deepening and Special Economic
    Zone (SEZ) Development" (index 74), lost to the break 74-75 regression.
  - The title page lines that became headings and the theme line on index 34
    are left out of the outline, so they add no nodes.
- `schema_notes.json` check (Tester inspection against the earlier run,
  2026-12-17): no issues; every check passed on the first try (earlier, all
  10 went back once). 139 sections, one per outline node: 12 chapter items
  (earlier 8) and 119 subsections (earlier 134). Schema cost $3.49 for the
  answer that was kept (earlier $3.97). The proposed schema differs in the
  model's design, which the user may judge for AC-024:
  - The cover letter and the title page get their own properties
    (`cover_letter`, `cover_page`; earlier both in `front_matter`). The
    title-page units under the "RE: ..." section go to `cover_page` through
    `parts`.
  - The vision, mission and core principles before the contents are
    `front_matter` (earlier `corporate_statements`). The sectors' "Vision" and
    "Mission" labels are `subheading` blocks inside their sector section,
    matching the outline.
  - Annex VIII is a chapter item with the generic section and block shape.
    Earlier it had its own property, `public_participation_issues`, with
    typed column headers and rows. `$defs` no longer has `table` or `figure`.
- `domain.json` check (Tester inspection against the earlier run,
  2026-12-17): no issues (earlier one `section_uncited`), no coverage gaps or
  conflicts, no verbatim retries, every check passed on the first try. 22
  projection answers (earlier 18); projection cost $10.13 (earlier $12.18).
  - Entry 10's list holds "10." at level 0 and i. to iv. at level 1 (earlier
    entry 10 alone, its sub-list in a separate list).
  - Figure 2's caption and chart are one figure block with its source note,
    as in the earlier run, which put them together by chance.
  - Break 74-75 regression carries through: under "Strategic Priorities for FY
    2026/2027 and the Medium Term" (sector 3.1.8), "i) ..." and its bullets are
    one list in the section's content, while ii) to vii) are subsections, as
    all seven were in the earlier run.
  - The sectors' "Vision" and "Mission" labels are 16 `subheading` blocks; the
    Annex VIII table is a generic table block (449 rows, as before).
  - Annex VI: Sector Composition's `other_text` holds "122", the printed page
    number of index 123, which page extraction labeled page furniture. The
    projection model added it; projection is unchanged in this cycle.
- Run spend by step: survey $1.22, extraction $18.77, page breaks $11.86,
  assembly $11.69, schema $6.63, projection $10.13. The schema proposer
  request of the first invocation, started at 19:57 UTC, returned nothing for
  about an hour and was logged at $3.14 with 5 output tokens when that
  invocation stopped at 20:58 UTC. The second invocation's took 3 minutes. The
  schema step is unchanged in this cycle; the repeated request accounts for
  most of the difference from the earlier run.
- First pass, resolved by the user's review below: the user's review of
  the run for AC-024, and the user's confirmation of the table sections in
  `schema_notes.json` and `domain.json` for AC-021.
- Later-role dependencies: AC-032 and AC-026, owner Documenter, evidence as in
  the table above.
- Upstream defect found in the acceptance run: break 74-75, owner Architect
  (see above), routed as an `ARCHITECTURE` failure. No implementation defect
  found.
- User review (2026-12-17): the annex table placements are right (AC-021).
  Only the break 74-75 regression is worse; the user accepts the other changes
  above (the "Vision" and "Mission" labels left out of the outline, the cover
  letter's "RE: ..." section, the cover letter and cover page properties, Annex
  VIII's generic shape, the title-page and theme headings left out, and "122"
  in Annex VI's `other_text`).

## Resume or Handoff

Recovery frame 1 is closed and Suspended Assignment 1 (`FULL`, target `NONE`)
is restored. Decision 4's tests, the full checks on 3.13 and 3.14 and the
allowance measurement are done (Execution Evidence). Next action: after the
user's run in `pydelity-output/machakos_county_2026_cfsp_fixes2/`, check that
it completed and reused the survey and page files, inspect break 74-75, the
outline under sector 3.1.8, and AC-020 to AC-023 in the new outputs, compare
with `machakos_county_2026_cfsp_fixes` for AC-024, get the user's acceptance,
then apply the full gate and hand off to Reviewer (IMPLEMENTATION).

Earlier: Tester's assessment was suspended for an `ARCHITECTURE` correction. Every
current condition is VERIFIED except AC-024 (blocked on the correction, a new
run and the user's acceptance) and AC-032 and AC-026 (pending Documenter).

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Machakos acceptance run: at break 74-75 a heading ended a new_entry piece, so assembly made it a list entry and it lost its section; the design does not settle whether a heading may end a new_entry.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`implementation 537863f; Tester test changes on top of it, diff sha256 4ba79ef98346; scope de9ecaf46325, architecture aaa5577653af, plan 1afe4f95dc1c (git blob hashes); acceptance run pydelity-output/machakos_county_2026_cfsp_fixes (runs 20261217T193659Z-0c13a2e7 and 20261217T205823Z-c2e1d659)`
`Next Action`: `On RESUME, reconcile the changed design, plan and source, rerun the checks under Execution Evidence on Python 3.13 and 3.14 with tests for the correction within budget, inspect the new run's break 74-75 and the outputs it changes for AC-019 to AC-024, get the user's acceptance for AC-024, then apply the full gate and hand off to Reviewer (IMPLEMENTATION).`
