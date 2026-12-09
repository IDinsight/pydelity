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
  (blob `482815d293b4`, changed from `f395c36de2b8`): AC-001 to AC-036, AC-038,
  AC-041 to AC-050; AC-037, AC-039 and AC-040 retired.
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `a24954c946f8`, changed by `3550fcb`): windows by record, unit nodes and
  keyed-record context; `required` left to the merge; markers in quotes;
  identifying places; combined lists; the fill; `window_uncited`; the
  context-window flag; survey in page ranges; text in place of PDF pages; chains
  in windows of pages; `PromptPair`.
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `2f420e374c33`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-017 `DONE`.
- Final review `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md`
  (blob `8a8aa1a5cbca`), findings `#F-001` to `#F-005` in that file, below
  called "the final review's findings".
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`, unchanged). User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`, unchanged).
- Source: branch `tz6/step6` at HEAD `53d0b91`; `src/` and `scripts/` clean.
  Since the last Tester assessment (`7dde2b1`), `ad963f1` to `53d0b91` change
  35 files under `src/pydelity/` (projecting, surveying, assembling, proposing,
  providers, translating, pipeline, report, `errors.py`, `review.py`,
  `utils/pdf.py`); `scripts/generate_reference_docs.py` last changed in the
  Documenter's `e7ac1c3`.
- Tests: uncommitted Tester changes, content blobs `tests/fixtures/mock_providers.py`
  `c118b41627ef`, `tests/pydelity/conftest.py` `6bfebcea0d93`, new
  `tests/pydelity/test_context_window.py` `6cb79e765552`,
  `projecting/test_projection.py` `d462c464fca1`, `pipeline/test_runner.py`
  `8ae6edc536b8`, `providers/test_ledger_model.py` `8c0865a58f73`,
  `report/test_html.py` `06d6e4a888c6`, `surveying/test_survey.py`
  `14b01738a7d5`, `test_cli.py` `70042bc3d4d8`, `verifying/test_verification.py`
  `fa0128980dfa`.
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local
  stand-in server; no provider call.
- Reason: REVERIFY as the rerun through `TESTING` on recovery frame 1 (the
  final review's findings, from `REVIEWING_FINAL`, `RerunThrough`
  `DOCUMENTING`). The next state is `REVIEWING_IMPLEMENTATION`, so the purpose
  is `FULL`. This conversation began with the Tester invocation and holds no
  Developer history; the assessment is reconstructed from persisted files and
  the repository.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`; "long-PDF tests" means
`test_context_window.py`. Scenario names in quotes are listed in full under
**Scenario Budget**. Every test named below passed in `just test` on `53d0b91`
with the Tester changes (529 passed).

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 each placed unit fills its node (windows by record, unit nodes) | Placement test (updated); "record window"; "keyed-record context" | Verified. A part whose path the section's entry holds joins the section's window, so two windows are sent, not three; its line carries `node`, the others none. A window inside keyed records gets the headings of the records before and after it as context, and its answer may use their places. |
| AC-002 validation and the fill | "fill"; "nothing filled"; nullable record (updated) | Verified. Each record gets `null`, `[]` or an object of its own required empty values, listed with no citations; a required root array no entry places is `[]`; an integer with no empty value stays missing and is a `domain_invalid` issue per record. With every window `null`, the value is the root's empty value and validates. |
| AC-003 citations | Grades merge and failing-answer tests; nullable record; untyped records; open record; "fill" (empty objects cite nothing) | Verified. |
| AC-004 places check | Failing-answer test; open record; "keyed-record context" (context places pass) | Verified. |
| AC-005 verbatim, markers in quotes | "markers"; failing-answer and verifier tests; nullable record; two record kinds; untyped records; open record | Verified. A quote of the marker alone, one with its marker, one without, the entry's marker `3.1`, and the leading number `3.1` of the heading "3.1 GRADE R" all pass at the first request; a quote equal to its entry once the marker is dropped is `whole`. |
| AC-006 plain and translation | Grades merge test | Verified. |
| AC-007 pages | Grades merge test; nullable record; open record; "combined lists" | Verified. |
| AC-008 translation change | Grades merge test; `translating/test_translation.py::test_a_changed_target_language_replaces_the_translations_without_assembling` | Verified. |
| AC-009 IDs | Grades merge test; "identifying places" (`$n` numbering, earliest identifying place); two record kinds | Verified. |
| AC-010 merge, combined lists, conflicts | Grades merge test; null gives way; "combined lists"; "keyed-record context" | Verified. A later window's list after an earlier `[]`, lines from three windows and a heading copied by two windows give one list in reading order with no conflict; differing scalars still give `values_differ`. |
| AC-011 position keys by identifying places | "identifying places"; two record kinds | Verified. Rows of one answer sharing a label cell stay apart, the same heading item from two windows is one item, and two items citing only one shared cell stay apart. |
| AC-012 order | Grades merge test; "identifying places"; "combined lists" | Verified. |
| AC-013 coverage | Placement test; nullable record | Verified. |
| AC-014 retries and conflicts in coverage | Failing-answer and grades merge tests; null gives way | Verified. |
| AC-015 any schema, both providers | `test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged[Anthropic/OpenAI]`; projection tests; `proposing/test_domain_schema.py` | Verified. |
| AC-016 runs to the end; `window_uncited` | Placement test; unknown type (updated); "nothing filled"; `pipeline/test_runner.py`, `report/test_html.py`, `test_cli.py`, `verifying/test_verification.py` (updated); assembly and schema tests as before | Verified. A kept answer citing none of its window's units, a `null` answer included, is a `window_uncited` issue naming the window and its units, in `run.json`, the log and `report.html`; the run completes. |
| AC-017 stops | Refusal test; `test_cli.py::test_a_projection_answer_cut_off_ends_with_projection_s_error`; unknown type | Verified. |
| AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030 | Tests as in the previous pass (settings, verifier, pause, `schema_only`, estimate, `max_cost`, reuse, `project`/`aproject`, CLI, `run.json`, report); wheel smoke test | Verified on the final tree; the expectation updates above are the only changes. |
| AC-031 reference pages | `just lint` | Pending Documenter: `scripts/generate_reference_docs.py` raises `ValueError` in `projection_checks_page` on the rewritten `projecting/places.py` docstring (see Open Findings); the pages must describe the corrected rules and CI's changed-file check after `just lint` must pass. |
| AC-032 docs guide | None in this phase | Pending Documenter: the projection guide updated for the corrected rules, `just docs-build` passing. |
| AC-044 docs for requests too long | None in this phase | Pending Documenter: guides and reference pages say what a run does when a request passes the context window. |
| AC-033 mocked providers | All projection tests; canned scan answers; wheel smoke test | Verified. |
| AC-045 too-long tests on both providers | Long-PDF tests; `providers/test_ledger_model.py::test_a_request_the_provider_rejects_is_sent_once_and_raises_its_message` | Verified. The stand-in rejects a request by its PDF pages or images with each provider's 400 for a request longer than the context window. Covered kinds: survey and its verifier (ranges), outline and its verifier, proposal and its verifier, mapping and its verifier (as text), chain (windows); `pages_as_text`; reuse; `max_cost`; the text-too-long stop. A 400 that is not that error is not flagged. No network call: the autouse fixture blocks provider hosts. |
| AC-047 survey in page ranges | "long run" [Anthropic], [OpenAI]; "survey verifier ranges"; "one-page range" | Verified. Four pages in two ranges, each its own two-page PDF, each reviewed after it is kept; `pdf_survey.json` holds both ranges; the verifier alone too long reviews in ranges and keeps a passing correction; a one-page range too long stops with the provider error naming the page and its one-page PDF. |
| AC-048 text in place of PDF pages | "long run"; "mapping as text" | Verified. Outline, proposal, mapping and each verifier go again with the document's text and no PDF, and the run completes through projection. |
| AC-049 chain windows | "long run" | Verified. A four-page chain joins in windows of pages 0 to 2 and 2 to 3 (images 3 then 2), each reviewed; the joined text and pages are whole. |
| AC-041 review list names pages seen as text | "long run"; "mapping as text" | Verified. `pages_as_text` issues for outliner, assembly verifier, proposer, schema verifier, mapper and mapping verifier with pages `[0, 3]`, in `run.json` and `report.html`. |
| AC-042 text too long stops | "text too long" [outline], [domain schema] | Verified. `AssemblyError` / `SchemaError` naming the step, agent and model, and `run.json` failed with that message. |
| AC-043 `max_cost` and reuse | "range max_cost"; "long run" rerun | Verified. A range request is held to `max_cost` before it is sent; a rerun with unchanged inputs sends no model request. A range request's bound uses its own PDF's page count (inspection of `providers/ledger_model.py` `_upper_bound`). |
| AC-050 `PromptPair` | Inspection; request texts compared with `401eb30` | Verified. No `prompts.py` defines a class of `PromptPair`'s shape; `ChainPrompts`, `DecisionPrompts`, `BreakPrompts` keep multi-part user texts as the spec allows. Outline, mapping, plain-version and translation request texts are identical to `401eb30`'s apart from the upload ID; projector texts differ only by the designed rule changes. |
| AC-034 quality gates | `just test`, `just build`, wheel smoke test, `just lint-python`, `just lint-markdown`, `just lint-workflows`, `prek` | Verified for this phase except two pending items: `just lint` stops at `docs-reference` (Documenter, AC-031), and `prek`'s Prettier hook reflows the development plan (see Open Findings). `coverage_badge.svg` is unchanged after `just test`. |
| AC-035 neutrality | Inspection of `git diff 401eb30 53d0b91 -- src` | Verified. Added lines name no document type, language or writing direction; "3.1 GRADE R" and `rtl` appear only as docstring examples. |
| AC-036 no process terms | The same diff and the test diff searched for AC/DEV/F/D/DOC IDs, dates, role names, step numbers, "cycle", "STANDARDS" | Verified. No match. |
| AC-038 real runs | None in this phase | Pending the user: real runs reviewed at sign-off. |
| AC-046 Pulaar run | None in this phase | Pending the user: the real run reviewed at sign-off. |

## Scenario Budget

Allocations from earlier passes stand. This pass adds or replaces the
scenarios below: 1 to 7 in the projection tests, 8 to 13 in the long-PDF tests.

1. "Identifying places":
   `test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`
   (replaces the position-key test, whose expectations the identifying-places
   rule and the fill invalidated).
2. "Fill":
   `test_every_record_gets_the_empty_values_of_the_required_properties_no_answer_gave`.
3. "Combined lists":
   `test_lists_of_values_from_several_windows_are_combined_in_reading_order`.
4. "Markers": `test_a_quote_may_be_a_list_marker_or_a_leading_number_with_or_without_the_rest`.
5. "Record window": `test_a_unit_placed_inside_its_section_s_record_joins_the_section_s_window`.
6. "Keyed-record context":
   `test_a_window_inside_keyed_records_sees_the_records_around_it_and_gives_their_key`.
7. "Nothing filled":
   `test_windows_that_fill_nothing_are_listed_and_the_domain_is_the_root_s_empty_value`
   (replaces the "fills nothing" test, the same setup, whose `null` value and
   root `domain_invalid` the fill invalidated).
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

Expectation updates under existing allocations (no new scenario): placement
test (two windows), nullable record and unknown type (`window_uncited` /
second window's answer), `pipeline/test_runner.py`, `report/test_html.py`,
`test_cli.py` and `verifying/test_verification.py` (`window_uncited` in place
of `domain_invalid`), `surveying/test_survey.py` (`ranges=[]`), and the
ledger-model 400 test (also asserts the flag is off).

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 13: the 10 earlier (grades merge; citations with pages and whole/part strings; position keys, replaced by 1; coverage reasons; coverage verbatim retries; nullable record; two record kinds; untyped records; open record; null gives way); identifying places (1); fill (2); combined lists (3) | +8 (to 13): +5 approved 2026-12-08 for earlier scenarios; +3 approved 2026-12-08 for identifying places, the fill, combined lists |
| `projecting/validators.py` | none | 12: the 10 earlier (the null-value scenario now "nothing filled", 7); markers (4); keyed-record answer shape (6) | +7 (to 12): +5 earlier; +2 approved 2026-12-08 for markers in quotes and keyed-record shape |
| `projecting/places.py` | none | 7: the 4 earlier (placement precedence updated); markers in printed lines (4); record window (5); keyed-record context (6) | +2 (to 7), approved 2026-12-08 for those named scenarios |
| `projecting/projection.py` | none | 6: the 5 earlier; `window_uncited` (7) | +1 (to 6), approved 2026-12-08 |
| `projecting/prompts.py` | none | 5: the 4 earlier; unit node lines (5) | NONE |
| `assembling/llm.py` | existing assembly tests | 6: the 2 earlier; long run [Anthropic], [OpenAI] (8); text too long [outline], [domain schema] (10) | +1 (to 6), approved 2026-12-08 |
| `surveying/survey.py` | existing survey tests | 5: long run ×2 (8); one-page range (11); survey verifier ranges (12); range max_cost (13) | NONE |
| `providers/ledger_model.py` | existing ledger tests | 5: long run ×2 (8); one-page range (11); range max_cost (13); 400 not flagged | NONE |
| `proposing/llm.py` | existing domain schema tests | 4: long run ×2 (8); mapping as text (9); text too long [domain schema] (10) | NONE |
| `assembling/assembly.py`, `assembling/chains.py`, `assembling/prompts.py` | existing assembly tests | 3 each: long run ×2 (8); text too long [outline] (10) for `assembly.py`; long run ×2 for `chains.py` and `prompts.py` | NONE |
| `surveying/prompts.py`, `surveying/schemas.py`, `utils/pdf.py` | existing survey tests | at most 4 each, from 8, 11, 12 | NONE |
| `review.py`, `report/html.py` | existing report tests | `review.py` 3 (8, 9); `report/html.py` 4 (2 earlier; 8) | NONE |
| `errors.py` | existing error tests | 3: text too long ×2 (10); one-page range (11) | NONE |

Parameter rows count separately: "long run" and "text too long" are two rows
each. Charging: "mapping as text" is charged to `proposing/llm.py` and
`review.py`, not to `assembling/llm.py`, since it exercises the shared text
fallback already verified there and adds only the mapper's call site. The
pages_as_text review issues, the chain windows and the survey ranges in "long
run" are one behavior per row: a run whose requests are too long goes to the
end.

## Execution Evidence

All commands from `/Users/tzz/Projects/private/idi/pydelity` on `53d0b91` with
the Tester changes, 2026-12-08.

- Baseline before any Tester change: `.venv/bin/pytest --numprocesses auto -rfE
  --tb=line -q -p no:randomly`: exit 1, 506 passed, 10 failed, the ten the
  plan's completion note lists. Superseded by the runs below.
- `.venv/bin/pytest -q -p no:randomly -n auto`: 529 passed.
- `just test`: exit 0; 529 passed, doctests 84 passed and 1 skipped; coverage
  95% (15,265 statements); `coverage_badge.svg` unchanged.
- `just build`: exit 0; `twine check --strict` PASSED for the wheel and sdist.
  `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
  dist/pydelity-0.6.0-py3-none-any.whl`: 13 of 13 checks passed (CLI and
  Python API on both providers, all requests to the stand-in).
- `just lint`: exit 1 at `docs-reference`:
  `scripts/generate_reference_docs.py` line 1472, `ValueError: too many values
  to unpack (expected 3)` splitting `projecting/places.py`'s docstring.
  `just lint-python` (ruff, ruff format, ty, interrogate 100%),
  `just lint-markdown` and `just lint-workflows`: exit 0. `lint-markdown`
  reflowed `.standards/STATE.md` and the development plan (whitespace only);
  the plan was restored since it is the Developer's.
- `uv run --locked prek run --all-files --show-diff-on-failure`: exit 1. Every
  hook passed except Prettier (Markdown), which reflows only the development
  plan (whitespace); the plan was restored.
- Test validity: the seven new projection scenarios run with `src` from
  `401eb30` (`git archive`, `PYTHONPATH`) all fail on the rule each covers (no
  fill; `[]` kept for combined lists; rows sharing a label merged and the
  shared-cell items merged; marker quotes sent back; a third window for the
  part; no keyed-record context). Long-PDF scenarios assert behavior the old
  source does not have.
- AC-050: a stand-in run of the grades document with `translate_to` `fr`, its
  request texts saved and compared between `53d0b91` and `401eb30` `src`.
- The ten earlier failures were diagnosed against the spec: `window_uncited`
  for a `null` or uncited answer, the fill giving required properties, the
  window grouping rule, and `build_survey`'s new `ranges` argument. Test
  expectations were updated; none was an implementation defect.

## Open Findings and Dependencies

- `just lint` fails at `docs-reference`: the Documenter's
  `scripts/generate_reference_docs.py` (`projection_checks_page`) parses the
  `projecting/places.py` module docstring into three paragraphs, and the
  revised docstring has more. Owner: Documenter, with the projection reference
  pages (AC-031, AC-044). Required: the generator and pages updated, `just lint`
  and CI's changed-file check passing.
- `prek run --all-files` (CI's first lint step) fails only because Prettier
  reflows the development plan, committed unformatted in `53d0b91`. No text
  changes; `just lint` applies the same reflow. Owner: Developer (the plan);
  the reflow must be committed before CI can pass. The Reviewer decides whether
  to route it or let it go in with the Documenter's `just lint` output.
- AC-031, AC-032, AC-044: pending Documenter.
- AC-038, AC-046: pending the user's real runs.
- Resolved user question: the user approved (2026-12-08) the targeted scenario
  increases recorded under **Scenario Budget**.

## Resume or Handoff

Testing is complete. Hand off to an independent Reviewer for review kind
`IMPLEMENTATION` on recovery frame 1. The evidence is in this report, the test
changes listed under **Assessed Inputs**, and the logs of the commands above.
Pending downstream: AC-031, AC-032 and AC-044 (Documenter, with the generator
fix and the plan reflow for CI), AC-038 and AC-046 (the user).

History: the previous full pass on `7dde2b1` completed on 2026-12-08 and handed
off to Reviewer. The implementation review passed; the final review's findings
opened the current recovery frame 1.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`

Restored on 2026-12-08 after Developer's `RESUME` for that earlier frame 1
(`TESTING` to `DEVELOPING`, F-1) and completed. That frame was popped; the
current frame 1 is a different frame (the final review's findings).
