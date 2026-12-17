<!-- STANDARDS
Artifact: VERIFICATION
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
-->

# Verification Report

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec`
`Mode`: `REVERIFY` `Status`: `COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `77ed595c720b` (unchanged since the first pass), architecture
  `bf2ca8bef541` (Architect's revision `4effed4` for
  `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-001` and `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-002`:
  near-black colors alike, and no style or fill hints on a page that is not
  mostly drawn), development plan `2b51e50adf5c` (`COMPLETE`, DEV-001 to DEV-022
  `DONE`, cadence `AFTER_IMPLEMENTATION`), implementation review
  `37a8986cd300` (`BLOCKED`, both findings open), `.standards/CONTEXT.md`
  `02d99ef5a6ef`, `artifacts/decisions_and_backlog.md` `ce4639cf9861` (git blob
  hashes, first 12 characters). Current acceptance set: `AC-002` to `AC-033`,
  `AC-035` to `AC-039`; `AC-001` and `AC-034` are retired. The acceptance set
  is unchanged.
- Implementation: `572ec7c`. Active change: every commit from `38f6d77` to
  `a5ad987`, then `bf90ed7` (F-1), then build step 12 (`e8bb06f`, `bdc9912`,
  `7ffd9d8`, `cbe0a23`), then build step 13: `8f054fb` (`styles.py`:
  `_NEAR_BLACK`, `colors_alike`) and `572ec7c` (`extracting/text_layer.py`:
  `_DRAWN`, `_mostly_drawn`, `PageText.measured`; `extracting/validators.py`:
  both style hints return nothing on a page that was not measured). No change
  to `pyproject.toml`, `uv.lock`, `scripts/`, `examples/`, `justfile` or CI
  since `bf90ed7`.
- Tests: Tester changes committed in `9aa7adb`, `f472467` and `8635d2a`.
  Uncommitted Tester changes in this reconciliation, by blob hash:
  `extracting/conftest.py` `858718f3a771`, `extracting/test_extraction.py`
  `4d36e153c829`, `extracting/test_text_layer.py` `207f2ecd8c70`,
  `extracting/test_validators.py` `e5acf90fa04f` (all under `tests/pydelity/`).
- Real runs, made by the user: `pydelity-output/imnci_styles_anthropic`,
  `imnci_styles_openai` and `imnci_styles_gemini` (AC-028, pages 8 and 27),
  made again on `cbe0a23` between 01:34 and 01:39 UTC on 2026-12-17, replacing
  the runs made before build step 12. Also `imnci_gemini` (AC-029, every step,
  94 pages), made before build step 12 and finished at 23:18 UTC on 2026-12-16
  after the user resumed it.
- Environment: macOS, Python 3.13.9 in `.venv` (editable install), pydantic
  2.14.4, pydantic-ai 2.81.0, google-genai 3.10.0, PyMuPDF 2.1 (MuPDF 1.28.6).
- Reason: rerun in recovery frame 1 (Architect's, from
  `REVIEWING_IMPLEMENTATION`, for
  `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-001`
  and `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-002`; `RerunThrough` `TESTING`, `ResumeAt`
  `REVIEWING_IMPLEMENTATION`). The return to Reviewer needs the full gate, so
  the purpose is `FULL`. No Tester assignment was suspended for this frame: the
  report was `COMPLETE` when Reviewer opened it. Session metadata is not
  available. This assessment is rebuilt from the persisted records and the
  repository, in a conversation that holds no Developer implementation history.
- Project references loaded: `NONE` (no `.standards/project-references/`).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Stand-in" means the mock provider
server in `tests/fixtures/mock_providers.py`; no test reaches a real provider.

| AC | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-002 | `extracting/test_extraction.py::test_a_styled_answer_s_pieces_become_runs_and_its_fills_are_kept`; inspection of `extracting/prompts.py` and `extracting/schemas.py` | VERIFIED on `cbe0a23`: cell fill `#f4b6c2` and box fill `#ffff00` kept, lowercased; a `#FFFFFF` cell and a `#ffffff` box are stored as null. The on-mode fill rule and the `fill` descriptions of `AnswerTableCell` and `AnswerContainer` give null for white and the page's background, even inside a colored box. `document.json` and `domain.json` copy page-file fills (AC-009, AC-015). |
| AC-003 | Same extraction test (blank page, no text layer, styles on) | VERIFIED: runs and fills come from the model's answer; both style hints run with no differences. |
| AC-004 | Same test | VERIFIED: pink cell keeps its fill and a bold run over its second line (19 to 34). |
| AC-005 | Same test | VERIFIED: `* Refer URGENTLY to hospital` kept character for character; no style marks in any text. |
| AC-006 | `extracting/test_extraction.py::test_styles_and_fills_the_answer_misses_are_hints_only_with_the_setting_on[off]`, `[on]`; `extracting/test_validators.py::test_a_line_printed_in_several_cells_of_one_table_counts_for_none_of_them`, `::test_a_white_box_drawn_on_a_grey_box_has_no_fill`; `extracting/test_text_layer.py::test_a_thin_line_drawn_alone_under_text_underlines_it_without_pymupdf_s_mark`; real pages recomputed from the saved page files | VERIFIED on `cbe0a23`. Hints are found, never sent back, kept in the page file and listed as review issues. A line printed in every row of a chart counts for no cell in either hint; a white box on a grey box measures as no fill and the answer's `#FFFFFF` matches; a thin rectangle drawn alone under a text underlines it without PyMuPDF's mark, and one meeting a rule at its end does not. On IMNCI pages 8 and 27 the three `DEHYDRATION` lines and both `Fast breathing (≥60 bpm) and infant is` lines match no text, and F-2's and F-3's false hints are gone on all three providers. Over all 94 pages of `imnci_gemini`, the hints fall from 252 to 45. Two false hints remain (N-4, N-5). On `572ec7c` the real-page results above still hold: IMNCI's styled lines and fills are identical to `cbe0a23`'s on all 94 pages, and every IMNCI page with text is measured (sweep under Execution Evidence). |
| AC-006 / near-black colors (design, technical criterion on `gpf_reading`) | `colors_alike` doctests in `src/pydelity/styles.py` (existing coverage); Tester scratch sweep and `styles_differ` run on `gpf_reading` pages 16 and 17 | VERIFIED on `572ec7c`. Doctests: `#000000` and `#212721` alike, `#000000` and `#002434` not, `#fff2cc` and `#d9ead3` not. Sweep of 1,444 pages: 3,547 runs lose a near-black color on a page whose main color is near-black, every other run, line and fill is unchanged, and no near-black color run is left on such a page. Pages 16 and 17 lose every `#000000` run; with answers that give no color, `styles_differ` names a near-black color 17 and 5 times on `cbe0a23` and never on `572ec7c`. No kept test checks the rule through `read_page_text` (Scenario Budget). |
| AC-006 / mostly invisible text (design, technical criterion) | `extracting/test_validators.py::test_a_page_whose_text_is_written_invisibly_over_an_image_gets_no_style_hints`; Tester scratch run on IMNCI page 27 and an invisible-text copy of it; sweep | VERIFIED on `572ec7c`. In the test, a drawn page is measured, with its bold run and grey fill, and its scanned copy with invisible, unstyled text is not: no styled lines, no fills, and neither hint for an answer that gives the bold and the fill, though the text compares. Scratch run, with an answer built from page 27's own measurement (46 styled texts, 19 filled boxes): the born-digital page is measured and both hints give nothing; the copy, its text written in render mode 3 over the page image, gives 41 `styles_differ` and 19 `fills_differ` on `cbe0a23` and, on `572ec7c`, `measured` false, no styled lines, no fills and no hint. In the sweep, `measured` equals Tester's own count (more than half of the characters drawn) on every page. |
| AC-007 | AC-006 extraction test `[off]` and `[on]`; `verifying/test_validators.py::test_styled_pages_give_every_check_and_hint_the_results_unstyled_pages_give` | VERIFIED on `cbe0a23`: text hints identical in both modes; page-break checks and hints give equal results on styled and plain pages. |
| AC-008 | `assembling/test_assembly.py::test_styles_and_fills_stay_on_their_characters_through_joins_and_plain_versions`; `assembling/test_chains.py::test_a_styled_cell_that_goes_on_past_a_break_keeps_both_pages_runs_and_its_fill`, `::test_styled_text_joined_over_a_hyphen_keeps_its_runs_on_the_same_letters`, `::test_a_space_joined_between_two_bold_stretches_is_bold_with_them` | VERIFIED: runs on the same characters across a space join, `continuing_cells`, a removed hyphen with stripped spaces; an added separator is bold only between two bold stretches. |
| AC-009 | `test_assembly.py` test above | VERIFIED: cell fill and container fill kept in `document.json`. |
| AC-010 | Same test | VERIFIED: plain `Go to hospital NOW` has a bold run on `NOW`, inside its text; an unchanged plain version keeps the text's runs. |
| AC-011 | `translating/test_translation.py::test_styled_texts_keep_their_runs_through_translation_and_its_plain_versions` | VERIFIED: translation and translation-plain runs inside their texts; a French text is copied with its runs. |
| AC-012 | Same test; AC-037 test below | VERIFIED: bold and unstyled `Give ORS` are sent as two texts to the simplifier and the translator; both keys hash the text's runs. |
| AC-013 | `proposing/test_domain_schema.py::test_styles_and_fills_reach_the_proposal_and_its_enum_check_reads_only_text` | VERIFIED: the evidence pack shows cell fills and runs; the instructions' styles paragraph assumes no document type. |
| AC-014 | `projecting/test_projection.py::test_styled_texts_show_their_stretches_and_fills_and_copies_keep_their_runs` | VERIFIED: windows show `styles`, `fill` and `container_fill`. |
| AC-015 | Same test | VERIFIED: a cell copy keeps fill and run; a quote keeps the run at (10, 13) and the box fill; runs lie inside each string. |
| AC-016 | Same test | VERIFIED: a whole copy's plain version and translation keep their own runs. |
| AC-017 | Domain schema test above; projection test above | VERIFIED: `enums` and every projection check pass on the first answer for styled texts. |
| AC-018 | `providers/test_ledger_model.py::test_every_step_and_its_verifier_run_on_a_gemini_model_at_its_thinking_level` (3 rows), `::test_each_step_s_own_gemini_model_gets_only_that_step_s_requests`; `assembling/test_assembly.py::test_every_request_but_page_breaks_streams_with_room_for_the_longest_answer` (2 rows); scratch inspection of the Gemini rows' requests | VERIFIED against the stand-in on `cbe0a23`: every step and verifier, translation included, on each of the three Gemini models; a per-step Gemini model gets only that step's requests. The survey's, page extraction's, translation's, assembly's, the domain schema's and projection's requests, verifiers included, stream with 128,000 output tokens and a 3,600-second read timeout on Anthropic and OpenAI, and stream (`:streamGenerateContent`) with `maxOutputTokens` 128,000 on all three Gemini models; page-break requests are unstreamed with 32,000 and 600 seconds. The AC-028 runs made again show real streamed survey and page-extraction requests completing on all three providers. Real streamed translation requests are not shown (N-7). |
| AC-019 | AC-018's 3 Gemini rows; inspection of `_GOOGLE_THINKING_LEVELS` in `src/pydelity/providers/profiles.py` | VERIFIED: `thinkingConfig` equals `{"thinking_level": LOW, MEDIUM or HIGH}` with no `MINIMAL` and no budget; each effort covers each model. |
| AC-020 | `test_cli.py::test_a_missing_api_key_stops_after_saving_the_facts[google]`; `scripts/check_env_template.py` | VERIFIED: missing `GOOGLE_API_KEY` fails as for Anthropic; env-template check exit 0. |
| AC-021 | `providers/test_uploads.py` rows `[google]` for fallback, forgotten file (403) and reuse; `::test_the_pdf_is_uploaded_to_gemini_once_and_recorded_for_48_hours` | VERIFIED: one upload through the file API, recorded with a 48-hour expiry, reused, re-uploaded once after a 403, and sent inline when the upload fails. |
| AC-022 | `costs/test_budget.py` `max_cost` row `[google]`; `test_cli.py::test_a_gemini_model_s_steps_are_priced_in_their_estimate_lines`; AC-018 rows (ledger) | VERIFIED: estimate lines priced above zero with request counts, ledger lines priced, `max_cost` stops the request. |
| AC-023 | `test_context_window.py` long-PDF row `[google]` | VERIFIED: page-range and text fallbacks as for the other providers. |
| AC-024 | AC-018 rows | VERIFIED: every Gemini request uses prompted output (`responseMimeType: application/json`, no `responseJsonSchema` or `responseSchema`). |
| AC-025 | Scripted comparison of `_upright_zoom` (scratch, not kept); diff inspection of the Anthropic and OpenAI profiles | VERIFIED: 3136 cases, 0 differ; both profiles' image limits unchanged. Reused: step 12 does not touch `extracting/rendering.py` or the profiles. |
| AC-026 | `just build`; `scripts/smoke_installed_wheel.py` (the CI step's command), run on `bf90ed7` | VERIFIED, evidence reused: 19 of 19 checks passed, among them the `pydelity` command and the Python API with `google`, all to the stand-in. The AC asks that CI's smoke check runs a Gemini model against the stand-in. The script, its stand-in entry, the CI step, `pyproject.toml` and `uv.lock` are unchanged since that run. Step 12 changes only request settings and hint code, which the full suite verifies against the same stand-in. |
| AC-027 | AC-024 evidence | NOT TRIGGERED: no Gemini request carries a native answer schema. |
| AC-028 | User runs `imnci_styles_anthropic`, `imnci_styles_openai`, `imnci_styles_gemini`, made again on `cbe0a23`; Tester inspection of each `run.json`, `pages/0007.json` and `pages/0026.json` | VERIFIED: the user confirmed it on review of the runs made again. Each run `completed` with no error on its named model (`anthropic:claude-opus-5-5`, `openai:gpt-6.2-astra`, `google:gemini-4-neon`), styles on, survey and pages made with `max_output_tokens` 128,000. The only warning is `missing_page_files`, expected with `--pages`. On both pages and all three providers every classification row's cells carry the row's fill: pink `#f26c92` to `#fa7896` (drawn `#fb7998`), yellow `#ffff00`, green `#5bdf5b`, `#5cd65c`, `#5ce05c` and `#66cc52` (drawn `#5ede5e`). Header cells are null, and no page file holds `#ffffff`. The pre-referral treatments are bold on all three: page 8 `Give first dose IM Ampicillin and Gentamicin`, `Refer URGENTLY to hospital`, `Give Amoxicillin for 7 days`, `Give Amoxicillin for 5 days`; page 27 the severe-classification lines, `Treat dehydration before referral...`, `Give Vitamin A`, `Refer to hospital`, `Give Zinc for 10 days`, `Treat for 3 days with Ciprofloxacin`. |
| AC-029 | User run `imnci_gemini`; Tester inspection | VERIFIED: the user accepted the output as made, on review. `run.json` status `completed`, no warnings, model `google:gemini-4-neon`, styles on, `--translate-to fr`; all 264 ledger lines on `gemini-4-neon` (survey 1, extraction 94, page breaks 93, assembly 21, translation 40, schema 1, projection 14); all 94 page files made with styles on; `document.json` and `domain.json` hold runs and fills. The run predates build step 12, so its review list keeps the old hints and its outputs keep white fills (N-6). |
| AC-030 | None in this phase | PENDING later role: Documenter. Docs describe runs and fills in page files, `document.json` and `domain.json`; generated reference pages match the code. |
| AC-031 | None in this phase | PENDING later role: Documenter. Docs on naming a Gemini model, known models, the key; every provider list names Gemini. |
| AC-032 | None in this phase | PENDING later role: Documenter. `artifacts/decisions_and_backlog.md` updated as the AC states. |
| AC-033 | `test_a_styled_answer_s_pieces_become_runs_and_its_fills_are_kept`; `extracting/test_extraction.py::test_style_pieces_that_miss_their_text_or_a_color_not_in_hex_are_sent_back` | VERIFIED: every printed text keeps runs; pieces that do not join, or a color not in hex, are sent back. |
| AC-035 | `pipeline/test_runner.py::test_with_styles_off_no_request_or_output_holds_styles_or_fills` | VERIFIED on `cbe0a23`: with the setting off no request of any step holds a style or fill key or wording, the changed fill rule included; with it on they do. |
| AC-036 | Same test; AC-006 extraction test `[off]` | VERIFIED: off-mode outputs hold empty runs and null fills, no style hints and no style reads of the page. |
| AC-037 | `pipeline/test_runner.py::test_changing_styles_extracts_every_page_again_and_reruns_every_later_step[on]`, `[off]` | VERIFIED on `cbe0a23`: changing the setting either way extracts every page again and reruns every later step, reusing only the survey and the outline. |
| AC-038 | None in this phase | PENDING later role: Documenter. Docs say the setting is off by default, how to turn it on from the CLI, config file and Python, and that changing it extracts pages again. |
| AC-039 | `config/test_loading.py::test_styles_is_off_by_default_and_turns_on_from_a_file_or_a_keyword`; `test_cli.py::test_styles_turns_on_styles_and_fills_for_the_run[--styles, -st]` | VERIFIED: off by default; a file, a keyword or either CLI form turns it on; a keyword overrides the file; no field under `advanced.extraction`. |

## Scenario Budget

Every row below counts new or newly parameterized scenarios added in this
cycle, charged once to every source file whose changed behavior each one
verifies. Corrections of existing tests reuse their allocations. Only
`extracting/text_layer.py` and `extracting/validators.py` exceed five, each by
the one scenario the user added for build step 13 (below).

The reconciliation on `572ec7c` adds one scenario, with the user's increase.
Its one correction reuses existing allocations: the 11 `PageText(...)` built in tests
(`extracting/conftest.py`'s `no_page_text`, one in `test_extraction.py`, one
in `test_text_layer.py`, eight in `test_validators.py`) gain `measured=False`.
Each is used with styles off, where `read_page_text` reads no styled blocks and
gives `measured` false. The hint tests read their pages with `read_page_text`,
so they get `measured` from the page.

Build step 13 changes `styles.py`, `extracting/text_layer.py` and
`extracting/validators.py`, and each already had five allocations. No kept test
covered a page whose text is mostly invisible (the design's new `AC-006`
criterion). Tester asked for one more scenario charged to
`extracting/text_layer.py` and `extracting/validators.py`, and the user agreed
(2026-12-16, "Add the test"). The increase is for that one scenario in those
two files only. It is
`test_a_page_whose_text_is_written_invisibly_over_an_image_gets_no_style_hints`:
a page draws a grey box and bold text, and a copy writes the same text
invisibly over an image of it. The answer gives the bold and the fill.
`read_page_text` measures the drawn page and not the copy, and neither hint
finds anything on the copy. The near-black rule is covered by `colors_alike`'s
doctests (existing coverage) and its callers did not change, so no increase
was asked for it. The white-box test moved below the new one, to keep the
tests in alphabetical order; it is unchanged.

The reconciliation on `cbe0a23` added four scenarios: the chart line in several cells
(`extracting/validators.py`), the white box on a grey box
(`extracting/text_layer.py`, `extracting/validators.py`), and two in the
underline test, a lone rectangle and a rectangle meeting a rule
(`extracting/text_layer.py`). These corrections reuse existing allocations:

- The styled-answer extraction test gains a white cell and a white box. It is
  the same scenario, how an answer's fills are stored, under the changed rule.
- The streaming test, renamed from
  `test_assembly_requests_stream_with_room_for_the_longest_answer`, now expects
  the survey, page extraction and translation streamed at 128,000.
- The cut-off test now extracts pages before the run whose joiner's stream
  drops, since the survey's and extraction's requests stream too.
- The survey verifier's budget test sets the survey's `max_output_tokens` to
  32,000, so only the PDF's tokens decide its check.

`parse_fill` in `styles.py` is covered by its own doctests (existing coverage).

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `providers/profiles.py` | existing profile and rendering tests | 5: Gemini every step (3 rows); 48-hour upload; long-PDF fallback `[google]` | NONE |
| `providers/factory.py` | existing model tests; streaming test (corrected) | 4: Gemini every step (3 rows); each step's own Gemini model | NONE |
| `providers/uploads.py` | existing upload tests | 4: fallback, forgotten file and reuse `[google]`; 48-hour upload | NONE |
| `providers/schemas.py`, `errors.py` | existing missing-key test | 1 each: missing key `[google]` | NONE |
| `surveying/llm.py` | existing survey tests; streaming test (corrected) | 3: Gemini every step (3 rows) | NONE |
| `surveying/schemas.py` | existing survey tests | 3: Gemini every step (3 rows) | NONE |
| `config/loading.py` | existing loading tests | 3: missing key `[google]`; styles off by default; styles on from a file or keyword | NONE |
| `config/schemas.py`, `examples/config.*` | example-config test; streaming test (corrected) | 2 (schemas only): styles off by default; on from a file or keyword | NONE |
| `cli.py` | existing CLI tests | 3: `--styles`; `-st`; Gemini estimate lines | NONE |
| `costs/budget.py` | existing budget tests (one corrected) | 2: `max_cost` `[google]`; Gemini estimate lines | NONE |
| `costs/schemas.py` | existing ledger tests | 1: Gemini estimate lines (ledger price source) | NONE |
| `pipeline/runner.py` | existing runner tests | 3: setting off end to end; setting turned on between runs; setting turned off between runs | NONE |
| `styles.py` | `parse_fill` and `colors_alike` doctests | 5: page pieces to runs; assembly joins; continuing cell; hyphen join; bold separator | NONE |
| `extracting/extraction.py` | existing extraction tests | 4: styled answer (white stored as null since this reconciliation); hints `[off]`; hints `[on]`; bad pieces sent back | NONE |
| `extracting/validators.py` | existing validator tests | 5: bad pieces sent back; hints `[off]`; hints `[on]`; chart line in several cells; white box on a grey box | 1 (user, 2026-12-16, limit 6 for this file): invisible-text page gets neither hint |
| `extracting/text_layer.py` | existing text-layer tests | 5: hints `[off]` (no style reads); hints `[on]`; white box on a grey box; lone rectangle underlines; rectangle meeting a rule does not | 1 (user, 2026-12-16, limit 6 for this file): invisible-text page is not measured |
| `extracting/schemas.py`, `prompts.py`, `agents.py` | existing tests | 2 each: styled answer; setting off end to end | NONE |
| `extracting/llm.py` | existing tests; streaming test (corrected) | 2: styled answer; setting off end to end | NONE |
| `extracting/rendering.py` | existing rendering tests (`_fits` corrected) | 0: AC-025 checked by a scripted comparison outside the suite | NONE |
| `review.py` | existing review tests | 1: hints `[on]` listed as review issues | NONE |
| `verifying/prompts.py`, `schemas.py`, `llm.py` | existing verification tests | 1 each: setting off end to end | NONE |
| `verifying/validators.py` (unchanged boundary) | existing validator tests | 1: styled pages give the same check and hint results | NONE |
| `assembling/chains.py` | existing chain tests | 4: assembly joins; continuing cell; hyphen join; bold separator | NONE |
| `assembling/assembly.py` | existing assembly tests | 4: joins and plain versions; plain keys by runs (translation test); setting turned on between runs; setting turned off between runs | NONE |
| `assembling/llm.py` | existing assembly tests; streaming and cut-off tests (corrected) | 2: joins and plain versions; setting off end to end | NONE |
| `assembling/schemas.py`, `prompts.py`, `agents.py`, `validators.py` | existing assembly tests | 2 each: joins and plain versions; setting off end to end | NONE |
| `translating/translation.py` | existing translation tests | 3: styled translation; setting turned on between runs; setting turned off between runs | NONE |
| `translating/schemas.py`, `prompts.py`, `llm.py`, `agents.py`, `validators.py` | existing translation tests | 2 each: styled translation; setting off end to end | NONE |
| `projecting/merging.py`, `places.py`, `projection.py`, `prompts.py`, `schemas.py` | existing projection tests | 2 each: styled windows and strings; setting off end to end | NONE |
| `proposing/domain_schema.py`, `llm.py`, `prompts.py`, `schemas.py`, `validators.py` | existing proposal tests | 2 each: styled pack and enum check; setting off end to end | NONE |
| `scripts/smoke_installed_wheel.py` | the script's own checks | 0: run as is (AC-026) | NONE |
| `pyproject.toml`, `uv.lock` | full suite | 0 | NONE |

## Execution Evidence

### Current: reconciliation on `572ec7c`

All commands ran from the repository root on 2026-12-16, on `572ec7c` plus the
uncommitted Tester changes listed under Assessed Inputs.

- Before any test change,
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  exit 1, 583 passed, 10 failed, 28 errors. Every one is
  `PageText.__init__() missing 1 required positional argument: 'measured'`, as
  the plan's handoff says. Corrected as under Scenario Budget.
- After the correction, the same command: exit 0, 618 passed. After adding the
  invisible-text test: exit 0, 619 passed; in random order (`pytest-randomly`
  on), 619 passed. Doctests,
  `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  124 passed, 1 skipped (the new `colors_alike` cases among them).
- `.venv/bin/ruff check examples scripts src tests`: passed.
  `.venv/bin/ruff format --check examples scripts src tests`: 155 files already
  formatted. `.venv/bin/ty check examples scripts src tests`: passed.
  `.venv/bin/interrogate examples scripts src tests`: 100.0%.
  `.venv/bin/python scripts/check_env_template.py`: exit 0.
- Sweep (`sweep.py` and `compare.py` in the session scratchpad, not kept): every
  page of the 11 PDFs in `data/` and the 11 fixture PDFs, 1,444 pages, read with
  `read_page_text`, styles on and quality `good`, once with `PYTHONPATH` set to
  a `git archive cbe0a23 src` copy and once on `572ec7c`. No model requests.
  - 1,292 pages measured, 152 not. None of the 152 has a character that is not
    whitespace (the 1965 scan fixture has no text layer). `measured` equals
    Tester's own count, read with `TEXT_COLLECT_STYLES`, of whether more than
    half of the characters are marked filled or stroked, on every page.
  - Styled lines differ on 99 pages (gpf_math 28, gpf_reading 65, the W-9
    instructions and its rotated copy 3 each). Recoloring each near-black run
    on a near-black-main page to none and normalizing gives the new runs
    exactly. Runs that lost their color: `#212721` on `#000000` pages (gpf_math
    142, gpf_reading 3,010), `#000000` on `#212721` pages (gpf_reading 389),
    `#000000` on `#231f20` pages (W-9 instructions 3 and 3). No near-black color
    run remains on a near-black-main page. Fills are unchanged on every measured
    page. The only unmeasured page that had fills is a
    `caps_english_hl_grade_3_fs.pdf` page with no text (2 fills), which a real
    run gives quality `none` and never measured.
  - IMNCI: identical styled lines and fills on all 94 pages, so the hints
    recomputed on `cbe0a23` for pages 8 and 27 of the AC-028 runs, and those
    saved in their page files, are what `572ec7c` gives.
- `near_black_hints.py` (scratchpad, not kept): `gpf_reading` pages 16 and 17,
  one answer text per stored line with its own text, box and bold, italic,
  underline and strikethrough, and no color. On `cbe0a23`, `styles_differ`
  names a near-black color 17 and 5 times (for example `"expressions" is
  #000000 in the text layer but the main text color in the answer`). On
  `572ec7c`, never. Page 16 keeps 6 differences for its blue, red and white
  stretches, which the answer leaves uncolored; page 17 has none.
- `ocr_hints.py` (scratchpad, not kept): IMNCI page 27 and a copy, the page
  rendered at 150 dpi with every span written over it in render mode 3
  (Helvetica). The answer is built from page 27's own measurement (101 texts,
  46 with styles, colors included, and 19 filled boxes). Both the copy and the
  page compare as `compared`.
  - `cbe0a23`: page 27 gives 0 and 0 differences; the copy 41 `styles_differ`
    and 19 `fills_differ`.
  - `572ec7c`: page 27 `measured` true, 101 styled lines, 32 fills, 0 and 0;
    the copy `measured` false, 0 styled lines, 0 fills, 0 and 0.
- Test validity of the invisible-text test, with `PYTHONPATH` set to scratch
  copies of `572ec7c`'s `src` (no source file in the repository changed). With
  `_mostly_drawn` always true, the test fails at `assert not scan.measured`, and
  the scan then gives 1 `styles_differ` and 1 `fills_differ` for the test's
  answer, as the pre-fix code measured every page. With the `measured` guard
  removed from both hints, it fails at `fills_differ`: `container 'c0' has the
  fill #b2b2b2 in the answer but no drawn fill`.
- Reused without rerun, each with a reason: the AC-025 scripted comparison
  (`extracting/rendering.py` and the profiles are unchanged); the AC-026 build
  and smoke run on `bf90ed7` (the script, stand-in, CI step, `pyproject.toml`
  and `uv.lock` are unchanged, and step 13 changes only hint code that the full
  suite runs); the AC-028 and AC-029 real runs and their inspection (IMNCI's
  measurement is identical on every page, as above). The cbe0a23 Gemini
  streaming check is reused: step 13 does not touch request code.

### Superseded: reconciliation on `cbe0a23`

Superseded for the suite, doctests and static checks, because step 13 changed
three source files. Its real-page and streaming results are reused as stated
above. All commands ran from the repository root on 2026-12-16, on `cbe0a23`
plus the then-uncommitted Tester changes, since committed in `8635d2a`.

- Before any test change,
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  exit 1, 610 passed, 5 failed: the streaming test (2 rows), the cut-off test
  (2 rows) and the survey verifier's budget test, each asserting the limits
  DEV-020 changed. Corrected as under Scenario Budget.
- After the test changes, the same command: exit 0, 618 passed. In random order
  (`pytest-randomly` on): 618 passed.
- Doctests, `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  124 passed, 1 skipped.
- `.venv/bin/ruff check examples scripts src tests`: all checks passed.
  `.venv/bin/ruff format --check examples scripts src tests`: 155 files already
  formatted. `.venv/bin/ty check examples scripts src tests`: all checks passed.
  `.venv/bin/interrogate examples scripts src tests`: 100.0% (passed).
  `.venv/bin/python scripts/check_env_template.py`: exit 0.
- Test validity: with `PYTHONPATH` set to a `git archive bf90ed7 src` copy in
  the session scratchpad (no source file changed), the four new or extended
  scenarios and the streaming test fail. The white cell is stored as `#ffffff`.
  The chart test names rows 2 and 3 with the pink fill, and its `styles_differ`
  half, run alone, gives F-2's false `DEHYDRATION` difference. The white box
  measures only grey. The lone rectangle gives no underline. The streaming
  test sees the survey, extraction and translation unstreamed at 32,000. On
  `cbe0a23`, with a scratch plugin that makes `text_layer._alone` always true,
  the underline test fails on the rectangle that meets a rule. So its second
  case catches the "drawn lines alone" rule the design rejected.
- Gemini streaming (scratch copy of the Gemini every-step test, removed after
  the run): on `gemini-4-carbon`, `gemini-4-hydrogen` and `gemini-4-neon`, the
  surveyor, both extractors, the simplifier, translator, outliner, proposer,
  projector and 9 verifier requests are streamed with `maxOutputTokens`
  128,000. The 2 page-break requests are unstreamed with 32,000.
- Real-page hints, recomputed with no model requests (`page_hints.py` and
  `all_hints.py` in the session scratchpad, not kept). Each page's answer is
  rebuilt from its page file, with runs back to pieces, boxes back to the grid
  and IDs as refs. The page's text layer is read from `data/imnci.pdf` with
  `read_page_text`, then both hints run.
  - Anthropic: page 8 keeps one `styles_differ`, the two bold superscripts `ᵃ`
    after `37.5°C` and `35.5°C` (true). Page 27 has none. F-3's white Ask and
    Look box gives none.
  - OpenAI: page 8 has none. Page 27 has one false `styles_differ` (N-4).
  - Gemini: page 8 has none. Page 27 has one `fills_differ`, box `p0026-c03`
    with no fill in the answer against drawn `#b2b2b2`. It is true: the
    Classify DIARRHOEA column is printed grey (rendered at 60 dpi), and the
    answer's `#ffffff` now reads as no fill.
  - On both pages and all three providers, the `DEHYDRATION` and
    `Fast breathing (≥60 bpm) and infant is` lines match no answer text.
  - `imnci_gemini`, all 94 pages: 51 `styles_differ` and 201 `fills_differ`
    saved, 20 and 25 recomputed. Spot checks against rendered pages: page 15's
    `IMMUNIZATION SCHEDULE` is not underlined, though the answer underlines it
    (true). Page 82's frame is white inside, though the answer gives
    `#f2f2f2` (true). Page 53's underline difference is false (N-5).
- AC-029 outputs inspected with scratch scripts: `imnci_gemini`'s `run.json`,
  `cost.jsonl`, page-file contexts, `document.json` and `domain.json`.
- AC-028 runs made again by the user on `cbe0a23` (2026-12-17, the commands
  under Resume or Handoff). Tester inspected them with scratch scripts
  (`dump_tables.py` and `page_hints.py` in the session scratchpad, not kept).
  - Run costs were $1.78 (Anthropic), $3.54 (OpenAI) and $1.22 (Gemini). Every
    new ledger line is on the named model. The largest single answer was
    21,485 output tokens (Gemini page extraction).
  - Review lists: Anthropic has 3 `text_outside_box` and 1 `styles_differ`.
    The `styles_differ` is the two `ᵃ` superscripts, which are bold on the
    page and not in this answer (true). OpenAI has 3 `text_outside_box`, 1
    `page_number_differs` (page 14, from the survey), 1 `fills_differ` (N-8)
    and 1 `styles_differ` (N-4 again). Gemini has 4 `text_outside_box` only.
  - Each saved style and fill hint equals the one recomputed from the page
    file on `cbe0a23`. On every run the `DEHYDRATION` and
    `Fast breathing (≥60 bpm) and infant is` lines match no answer text.
- Reused without rerun: the AC-025 scripted comparison (step 12 does not touch
  its inputs); the AC-026 build and smoke run on `bf90ed7` (reason under
  Acceptance Evidence).

### Superseded: reconciliation on `bf90ed7`

Superseded because step 12 changed eleven source files. On `bf90ed7` plus the
AC-037 parameterization: full suite 615 passed in fixed and random order;
doctests 123 passed, 1 skipped; ruff, ty and interrogate passed;
`check_env_template.py` exit 0; the AC-037 rows passed and failed with the
pre-fix keys; `just build` and the smoke script passed 19 of 19 (still used for
AC-026). The Anthropic AC-028 run gave 10 review issues, from which F-2 and F-3
were found.

### Superseded: first pass on `a5ad987`

Baseline before test changes: 95 failed, 466 passed, 28 errors, every failure a
test of a replaced contract. After corrections: 613 passed, 1 failed (F-1).
Reproducer and plugin checks as recorded at the time; superseded by the later
runs.

## Open Findings and Dependencies

- Review findings `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-001` and
  `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-002`: corrected by build step 13 and verified on `572ec7c` (AC-006 rows
  above). Reviewer owns closing them.
- F-2 and F-3: RESOLVED and verified on `cbe0a23` (AC-006 evidence above). The
  findings, as routed: F-2, a stored line counted for every cell or text that
  held its text. F-3, white was never a fill, so a white box on a colored box
  always differed.
- F-1: RESOLVED and verified on `bf90ed7`, kept for history. Plain-version and
  translation keys ignored the styles setting.
- N-1 (no action): the outline answer is reused when the setting changes, as the
  design's list of changed inputs records allow.
- N-2 (limitation for Reviewer): `pydelity.run()` returns page files whose
  verifier verdict is a `TextOnlyVerifierVerdict`, while `pydelity.load()` gives
  a `VerifierVerdict`; equal data, unequal pydantic `==`.
- N-3 (limitation for Reviewer): google-genai writes `thinking_level` and inline
  `mime_type` in snake case; Google accepted them in the AC-029 run.
- N-4 (limitation for Reviewer): `imnci_styles_openai` page 27 says
  `"DIARRHOEA" (the figure) is italic in the answer but not in the text layer`.
  The figure's text holds `DIARRHOEA` twice. The bold stored line is aligned
  with its first copy, `Classify DIARRHOEA`, which is bold italic. The design
  keeps the alignment as built.
- N-5 (limitation for Reviewer): `imnci_gemini` page 53 says `months` and
  `times per` are underlined in the text layer but not in entry 10 of item
  `p0052-010`. The underlined header line `in months & times per day` spans two
  header cells, neither of which holds half its runs. The entry shares half its
  words, so it matches. The measurement is right, and the matched text is
  wrong. The design keeps the matcher's share rule.
- N-6 (for the user's AC-029 review and for Reviewer): `imnci_gemini` was made
  before step 12, and the design keeps it as made. Its review list has 51
  `styles_differ` and 201 `fills_differ` from the old rules, against 20 and 25
  under the current ones. `document.json` and `domain.json` hold 44 and 261
  `#ffffff` fills, which current code stores as null. Its last translation
  batch fit the 32,000 limit it ran with.
- N-7 (limitation for Reviewer): the survey's, page extraction's and
  translation's streamed requests are shown only against the stand-in. Real
  streamed requests are shown on `gemini-4-neon` for assembly, the domain
  schema (with the uploaded PDF) and projection in `imnci_gemini`, through the
  same `ignore_events` handler. The AC-028 runs made again on `cbe0a23` show
  the survey's and page extraction's streamed requests completing on all three
  providers. Translation's are still shown only against the stand-in.
- N-8 (limitation for Reviewer): the AC-028 OpenAI run's page 8 says container
  `c4` has no fill in the answer but a drawn fill of `#b2b2b2`. The box holds
  `and if local infection`, printed in a white arrow on the grey box. The page
  draws the arrow as two white shapes, a rectangle and a five-sided head, which
  cover 38% and 40% of the answer's box. Neither covers half alone, so the
  smallest shape covering half is the grey box, and the hint is false. The
  design measures a box's fill from the smallest single shape that covers half
  of it, and the code follows that rule.
- Later-role dependencies: AC-030, AC-031, AC-032 and AC-038, owner Documenter,
  evidence as listed under Acceptance Evidence.

## Resume or Handoff

Full verification is complete on `572ec7c` plus the uncommitted Tester changes
under Assessed Inputs. This was the rerun for recovery frame 1 (Architect's,
for the review's two findings above), whose `RerunThrough` is `TESTING`, so
Tester's gate closes the frame and the cycle resumes at
`REVIEWING_IMPLEMENTATION`.

Build step 13 is verified: near-black text colors are alike (`gpf_reading`
pages 16 and 17 lose every near-black color run and every `styles_differ` that
named one), and a page whose text is mostly invisible is not measured and gets
neither style hint (kept test and scratch run on IMNCI page 27). The sweep of
1,444 pages shows no other change in styled lines or fills. IMNCI's
measurement is identical on all 94 pages, so the AC-028 and AC-029 real-run
evidence still applies, and no real run was needed. Developer's claims for
DEV-021 and DEV-022 match Tester's own counts (3,547 runs, 1,292 pages measured
and 152 not). Every current acceptance condition is VERIFIED, NOT TRIGGERED
(AC-027) or PENDING Documenter (AC-030, AC-031, AC-032, AC-038). No
implementation, upstream or verification defect is unresolved, no required
check is unrun, failing or flaky, and no user question is open.

Handoff: Reviewer, review kind `IMPLEMENTATION`, resuming its review of
`.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md`.
The reference pages under `docs/src/content/docs/reference/` are not
regenerated in this cycle; the plan's notes leave `just docs-reference` to
Documenter (AC-030). N-2 to N-8 under Open Findings still stand as
limitations.

The rest of this section is the conclusion of the reconciliation on `cbe0a23`,
kept for history.

Full verification was complete on `cbe0a23` plus the then-uncommitted Tester
changes. Recovery frame 1 (Architect's, for F-2 and F-3) was closed, and
Suspended Assignment 2 was restored and reconciled: architecture
`9544bff418f1`, plan `e8aa32910a08`, decision log `ce4639cf9861` and
implementation `cbe0a23`.

Every current acceptance condition is VERIFIED, NOT TRIGGERED (AC-027) or
PENDING a later role. AC-030, AC-031, AC-032 and AC-038 are pending
Documenter, with the evidence still required listed under Acceptance Evidence.
Developer's claims for DEV-001 to DEV-020 and the `COMPLETE` plan were checked
against the repository and the contract. No implementation, upstream or
verification defect is unresolved, and no required check is unrun, failing or
flaky.

On review, the user confirmed AC-028 from the runs made again on `cbe0a23`
(2026-12-17 UTC; commands below) and accepted AC-029's `imnci_gemini` output
as made. Tester first proposed keeping the earlier AC-028 runs, and the user
chose to make them again. The three runs cost $6.54:

- `pydelity data/imnci.pdf --pages 8,27 --styles --no-pause --model anthropic:claude-opus-5-5 --output-dir pydelity-output/imnci_styles_anthropic`
- `pydelity data/imnci.pdf --pages 8,27 --styles --no-pause --model openai:gpt-6.2-astra --output-dir pydelity-output/imnci_styles_openai`
- `pydelity data/imnci.pdf --pages 8,27 --styles --no-pause --model google:gemini-4-neon --output-dir pydelity-output/imnci_styles_gemini`

Handoff: Reviewer, review kind `IMPLEMENTATION`. Evidence is in this report,
the test changes in `tests/pydelity/` (Assessed Inputs), and the real runs
under `pydelity-output/` (`imnci_styles_anthropic`, `imnci_styles_openai`,
`imnci_styles_gemini`, `imnci_gemini`). N-2 to N-8 under Open Findings are
limitations for Reviewer to weigh. N-4, N-5 and N-8 are false hints that
follow the design's rules as written. N-6 records that `imnci_gemini`
predates build step 12, and N-7 the real streamed requests shown so far.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`:
`Plain-version and translation keys ignore the styles setting, so answers made with the other setting are reused (AC-037).`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`scope 77ed595c720b, spec 7ecd572f96dd, plan 8994bfaae2dc, CONTEXT 02d99ef5a6ef, decisions_and_backlog 0a74ab2ad202, implementation a5ad987, Tester test changes in 26 files under tests/`
`Next Action`: `Reconcile the fix: rerun the reproducer and the full suite, lint, ty, interrogate and doctests; then ask the user for permission to run the AC-026 smoke script (pip install from PyPI) and for the go-ahead, models and PDF for the AC-028 and AC-029 real runs, persisting that question in BlockedOn.`

### Suspended Assignment 2

`Recovery Frame`: `1` `Recovery Reason`:
`Style and fill hints flag correct cells, stretches and white boxes on IMNCI pages 8 and 27: a line counts for every cell or text that holds its text, and white is never a fill (AC-006).`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`scope 77ed595c720b, spec 7ecd572f96dd, plan 4059a47b850b, CONTEXT 02d99ef5a6ef, decisions_and_backlog 0a74ab2ad202, implementation bf90ed7, tests 9aa7adb plus the uncommitted AC-037 parameterization in tests/pydelity/pipeline/test_runner.py, real run pydelity-output/imnci_styles_anthropic`
`Next Action`: `Reconcile the F-2 and F-3 correction: rerun the suite, doctests, ruff, ty and interrogate; check the corrected hints on pages 8 and 27 of the Anthropic run (and the OpenAI and Gemini runs once made), recomputing them from the saved answers or having the user rerun as the correction requires; review the AC-028 runs with the user; then have the user make the AC-029 run, re-set Active Work.BlockedOn for the user's actions, and apply the full gate.`
