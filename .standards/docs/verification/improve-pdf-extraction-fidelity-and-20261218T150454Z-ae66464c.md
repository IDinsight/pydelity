<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`REVERIFY` `Status`: `COMPLETE` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035. Spec `.standards/docs/specs/<cycle>.md` (`f147feb7a3ce38f1`).
  Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`). Tester style
  `.standards/user-styles/tester/tony.md` (`e64ef290173c7c32`). All four are
  unchanged since the first pass.
- Development plan `.standards/docs/development/<cycle>.md`
  (`815a7605a8fb7821`): 18 steps `DONE`, `COMPLETE`, `AFTER_IMPLEMENTATION`.
  Only its recovery notes changed, adding the F-5 notes.
- Source: branch `tz6/evals` at `6777a44`, no uncommitted change. Since the
  first pass, `70510b5` changed `utils/visibility.py` (F-2, F-3), `4c83c57`
  changed `projecting/merging.py`, `projecting/projection.py` and
  `projecting/prompts.py` (F-1, F-4), and `6777a44` changed only
  `extracting/replay.py` (F-5, SHA-256 prefix `664d60adeae5dab1`). No version
  constant changed.
- Tests: this pass's changes are committed at `30e6af8` (`test_chains.py`,
  `test_extraction.py`, `test_projection.py`, `test_ledger_model.py`,
  `test_api.py`, and the new `test_readings.py` and `test_replay.py`). Digest of
  `git diff 4c83c57 30e6af8 -- tests` without the two new files, followed by
  them: `20f0a57c3f4e26e8`, the same content assessed before. `6777a44` changed
  no test. The user then committed four scenarios in `test_projection.py`
  (AC-013, AC-016) at `fe43b67`, with the regenerated reference pages and these
  records and no source change; digest of `git diff 6777a44 fe43b67 -- tests`:
  `de3dc980932c385f`, the content assessed. `70ff076` then changed only
  `coverage_badge.svg` and these records. Draft PR 53 heads at `70ff076`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment synced offline from `uv.lock`. pydantic-ai-slim 2.82.0,
  genai-prices 0.4.0.
- Reason: REVERIFY after the F-5 Recovery Frame 1 returned (`RESUME` from
  `DEVELOPING`). Purpose `FULL`, target `NONE`, restoring Suspended Assignment 2.
  On 2026-12-18 the user authorized a local supplementary render of
  `data/handwritten.pdf` index 0 and my viewing it and the overlay sheets for
  indexes 2 and 7, with no model calls. The user approved live Claude Opus 5.5
  runs and ran three; their outputs are under `pydelity-output/acceptance/`.
  No transcription of the recovered contact details.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible here, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection of spec findings and remedies | Design evidence owned by Architect and accepted at planning. Not re-tested. |
| AC-003 | `test_cli.py`: `test_a_default_run_says_recovery_is_off...`, `test_recover_obscured_keeps_results...`, `test_no_recover_obscured_wins_over_a_config_grant`, `test_a_config_grant_for_another_pdf...`; `test_api.py`: `test_aextract_keeps_authorized_pages_apart...`, `test_a_recovery_setting_that_is_not_a_boolean...` | VERIFIED. Off by default, even with `-y`; `-ro`, `-nro`, YAML and mapping config, keyword argument on an async call; denial overrides a grant; another PDF's digest is refused before any request. |
| AC-004 | `test_a_default_run_says_recovery_is_off...` | VERIFIED. Log and report carry the exact off notice, which names no content and claims no redaction detection. |
| AC-005 | `test_a_run_without_permission_never_reuses_recovered_results`; `test_visibility.py` hidden-text case; `test_without_permission_a_covered_page_sends_no_supplement` | VERIFIED. Recovered results are not inherited, and hidden, covered and undisplayed text stays out of hints. On `data/improperly_redacted.pdf`, hints keep 16 of 22 spans, against 22 of 23 on `non_redacted.pdf`. |
| AC-006 (mechanism) | `test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models`; `test_replay.py` (6) | VERIFIED. With permission, extraction and its verifier each get the clean page, then the supplement, whose bytes match the saved `inputs.supplement` hash. A page without covered detail records `absent` and sends none. Of the redaction PDFs, only `improperly_redacted.pdf` gets a supplement. Covering paint inside a turned clip now gives a supplement: the F-5 reproducer passes unchanged. |
| AC-006 (`handwritten` index 0) | Authorized local render; live run `handwritten_ro` | VERIFIED. The supplement shows all six phone numbers and the emails legibly at their places; its hash equals the one the live run sent. The page 0 verifier passed with no problems. The table's readings match the supplement, where the run without recovery had them broken, and 14 domain strings carry them, each citing its cell whole, with no coverage gap in that table. Nothing recovered is transcribed here. |
| AC-007 | `test_replay.py`: separate box; placed scan under later text; turned page; annotations kept and off-crop content left out; content the PDF no longer holds | VERIFIED. The supplement lines up with the upright image on a turned page, leaves annotations and off-crop content alone, and is withheld when the covered content is gone, so the request keeps only the visible page. |
| AC-008 (mechanism) | `test_extraction.py` marked-copy checks, including the turned target page; `test_overlays.py` (3) | VERIFIED. Legend and sheets reach the verifier, at page size and in grid position, after the unmarked page. |
| AC-008 (`handwritten` indexes 2 and 7) | Pixel check and authorized viewing of overlays rebuilt from saved page boxes; live run `handwritten_ro` | VERIFIED. Offline, all 9 and 29 boxes are on page-size sheets, outlined on all four edges, with centers clear, on a scan with no text layer; the old index 2 heading box sits a line low and the index 7 table box stops above the last rows. Live, the index 2 verifier reports the heading box one line too low and the index 7 verifier reports the table box cutting off its bottom row. Both corrections applied. Sheets rebuilt from the corrected boxes show the heading box on the printed heading and the table box around every row. |
| AC-009 | `test_overlays.py`; `test_budget.py` image counts; `test_a_turned_page_s_marked_copy_outlines_its_box_where_the_upright_image_shows_it` | VERIFIED. Turned and wide pages, overlapping boxes, malformed boxes and shared references; no sheets and no cost with verification off. |
| AC-010, AC-011 | `test_readings.py` (4); `test_a_reading_on_a_later_page_keeps_its_ranges_in_the_joined_table_s_rows`; `test_a_crossing_answer_is_quoted_once_in_order_beside_both_option_states`; live run `handwritten_ro` | VERIFIED. Offline: a reading across a rule keeps each piece's own match in order; one-cell readings, text a cell lacks and overlapping readings are refused; ranges survive a page join. Live, index 1: the verifier's corrected table keeps the checked "Yes" and unchecked "No" cells with the writing that crosses between them, recorded as one reading of five pieces alternating between the two cells. After the page join it sits on row 13 of `u-p0000-011`. The domain holds it once, in piece order, as a sentence without either option label, beside options Yes (checked) and No (unchecked), each quoting its own cell; the cell copies keep both states. Row 13 has no coverage gap. |
| AC-012, AC-013 | Live run `imnci_p60` (all pages, after the page 60 run); `test_pictures_placed_in_a_joined_table_s_cells_are_listed_by_the_cells_holding_them`; `test_a_failing_answer_is_sent_back_and_kept_with_its_failures_listed`; `test_a_picture_the_mapping_leaves_out_shows_in_its_cell_as_left_out_with_why`; `test_a_cell_naming_no_figure_is_broken_and_a_figure_two_cells_name_is_a_conflict`; `test_a_table_and_its_picture_share_one_window_and_a_spanning_cell_lists_it_once` | VERIFIED. Live: the proposed schema gives each cell a `pictures` list, and on index 59 the domain holds 2, 3, 3, 2 and 2 pictures under the five cells of the table's second row. Each picture is its own record citing its cell and its figure unit on page 59. Across the document all 69 figures are recorded once, every citation names its own page, the 12 linked figures sit under their own cells, and coverage shows no figure gap. Offline: links survive a page join; a citation outside its window is sent back; a picture the mapping leaves out reads `left_out` with its reason in its cell's line; a link to a missing figure reads `broken`; a figure two cells name reads `conflict` and travels with neither table; and under a tight window limit a table and the picture in its row-spanning cell share one window, listed once each way. |
| AC-014, AC-015 | `test_projection.py` styled-text test; `test_domain_schema.py` pack boxes; `imnci` request rebuilt from saved outputs | VERIFIED offline. In the rebuilt window, table `u-p0056-002` sits in outer box `c-p0055-c01` (pages 55–56) while its section is `u-p0055-017`, a heading inside child box `c-p0055-c03`. Heading `u-p0056-001` keeps `left_out` with its reason. |
| AC-016, AC-017 | Live run `get_photo_p7` (all pages, after the page 7 run); `test_a_checkbox_and_a_radio_button_alike_in_print_reach_each_later_model_by_type`; probe widget tests; `test_an_edited_proposal_is_mapped_again_and_kept_after_the_document_changes`; `test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged`; `test_enums_finds_values_not_printed_and_ignores_case_spacing_and_numbers` | VERIFIED. Live, index 6 has no PDF widgets, and both signature fields reach the domain with `field_type` `signature` and `is_signed` false, each citing its own unit; the run without the change gave one as a generic field. The document has no checkboxes or radio buttons. Offline, a checkbox and a radio button printed alike and both unchecked reach the proposer, the projector and both verifiers with their own types; the test fails on the source before field types were sent. Undisplayed export values and states are not reported. Edited and supplied schemas stay unchanged, and enum checks read printed text only. |
| AC-018, AC-019 | Four-document replay; offline example | VERIFIED offline. The three `handwritten` rows formerly listed are credited, and each removed support exposes its gap. |
| AC-020 | `test_coverage_lists_a_cell_no_copy_cites_and_a_line_quoted_only_in_part`; `test_an_equal_value_from_two_windows_keeps_the_support_of_both_places`; replay | VERIFIED. Equal values from two windows keep both supports, so a partly quoted line reads `partly_cited`. The new test fails on `70510b5` and passes now. |
| AC-021 | `test_report_shows_projection_s_domain_coverage_and_review_issues`; `test_cli.py` summary | VERIFIED. Coverage file, loaded result, review issues and HTML agree. |
| AC-022 | Inspection of `pyproject.toml` and `uv.lock`; `uv lock --check --offline` | VERIFIED. Floors 2.82.0 and 0.4.0 resolve to exactly those versions. |
| AC-023 | `test_every_step_and_its_verifier_run_on_gpt_6_3_astra_and_are_priced`; Gemini every-step tests; Anthropic default suite | VERIFIED offline. Every step and verifier on `openai:gpt-6.3-astra` sends the step's effort with `context: auto`, native output with `strict` off only for schema and projection answers and their verifiers, one PDF upload cited by the requests that read it, and priced ledger lines with no warning. The test fails on the source before reasoning context was sent. |
| AC-024 | `test_pricing.py` (3) | VERIFIED. 272,000 input tokens cost USD 1.050440 and 272,001 cost 2.078676. |
| AC-025 | Existing ledger and total tests | VERIFIED by the passing regression suite. |
| AC-026 | Independent Decimal calculation from the spec rates | VERIFIED (first pass, inputs unchanged). Total 2.189201 over 14 rows; `price_usage` agrees; ledger hash unchanged. |
| AC-027 | `test_budget.py` estimate cases | VERIFIED. Estimates include marked sheets, supplements, cache assumptions and unpriced requests. |
| AC-028 | `test_api.py` load cases | VERIFIED. Hand-changed and other-PDF page files are hidden. |
| AC-029 | Existing check and retry tests | VERIFIED by the regression suite. |
| AC-030 | Full suites; hint retention; four-document replay | VERIFIED offline. All four replayed values are unchanged and `handwritten` regains its two supports (518 to 520). Hints keep 98–100% of spans on text-layer fixtures. |
| AC-031 | `test_a_visible_arabic_title_and_subtitle_are_kept`; hint retention; version constants | VERIFIED. Arabic keeps 98.0% of spans (20.4% before the fix). No probe, prompt or output version changed. |
| AC-032 | Replay, hint retention, repricing and estimates | VERIFIED offline. Losses come from processing, not the model. No saved run had verification on, so on and off are compared through estimates only. |
| AC-033 | Full suites and doctests on 3.13 and 3.14; ruff, ty, interrogate; build, `twine check --strict`, lock check; CI on draft PR 53 at `fe43b67` and `70ff076` | VERIFIED. At `70ff076` every PR 53 check passes. The wheel build, install and smoke test (CLI and Python API with each provider against the stand-in) pass on Windows, macOS and Ubuntu. The Python 3.13 job passes every git hook and lint recipe with no generated file changed, 689 tests, 123 doctests (1 skipped) and the coverage badge check (94%: 18,949 statements, 722 missed, 5,402 branches, 581 partial). The Python 3.14 tests pass. Locally on macOS the same suites, static and package checks pass. |
| AC-034 | Approved live runs `handwritten_ro`, then `imnci_p60` and `get_photo_p7` (each first on one page, then on all pages) | VERIFIED. Each `report.html` shows the models, the verification requested for every step, the selected pages and their page images, the recovery notice, warnings, review issues and spend by step, for the run and the folder. Per page and for the survey it also says whether a verifier ran, so reused verified work in the unverified `imnci` run stays visible. Totals equal `run.json` and `cost.jsonl` for every folder, with no unpriced request. `handwritten_ro` has 23 remaining review issues (22 `heading_left_out`, 1 `box_forms_differ`); `get_photo_p7` 5 `heading_left_out`; `imnci_p60` 374 (184 `heading_left_out`, 98 `text_added`, 81 `text_outside_box`, 10 `reading_order`, 1 `contents_unmatched`). Offline provider results live only in tests. |
| AC-035 | None | PENDING Documenter. Guides, examples and reference. |

## Scenario Budget

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `utils/visibility.py` | None before | 4: covered paint; invisible mode; fill and outline; Arabic title | NONE |
| `pipeline/current.py` | Updated `test_api.py` current-output cases | 5: default; `-ro`; `-nro`; another digest; no reuse | NONE |
| `cli.py` | Existing option tests | 3: default notice; `-ro`; `-nro` | NONE |
| `api.py` | Existing API tests | 2: async grant and denial; non-boolean refusal | NONE |
| `config/schemas.py` | Existing config tests | 2: another digest; own digest with `-nro` | NONE |
| `pipeline/runner.py` | Existing run tests | 2: notice log line; separate reuse | NONE |
| `report/html.py` | Existing report tests | 1: notice in report | NONE |
| `extracting/overlays.py` | Marked-copy checks in `test_extraction.py` | 4: wide-page alignment; malformed or shared refs; separate sheets; turned target page | NONE |
| `costs/pricing.py` | Existing pricing cases | 3: short tier; long tier; Astra run | NONE |
| `extracting/replay.py` | None before | 6: text under a separate box; scan under later text; text in a turned clip over a scan (F-5 reproducer); turned page; annotations kept and off-crop content left out; content no longer held gives none | +1 for the F-5 reproducer, approved by the user on 2026-12-18 (limit 6) |
| `extracting/extraction.py` | Existing extraction tests | 3: authorized supplement to both requests; same PDF without permission; turned target page | NONE |
| `extracting/llm.py` | Existing request tests | 2: authorized supplement; without permission | NONE |
| `extracting/rendering.py` | Existing rendering tests | 2: authorized supplement; without permission | NONE |
| `extracting/readings.py` | None before | 4 (two are rows of one parameterized test): valid crossing with a recurring cell; one-cell reading sent back; text not in the cell sent back; overlapping readings both dropped | NONE |
| `assembling/chains.py` | Existing chain tests | 1: reading across a page join | NONE |
| `projecting/support.py` | Existing coverage tests | 1: crossing answer quoted beside both states | NONE |
| `projecting/merging.py` | F-1 reproducer (matched record keys) | 1: an equal value from two windows keeps both supports | NONE |
| `pyproject.toml` | Existing provider tests on `gpt-6.2-astra` | 1: every step and verifier on `openai:gpt-6.3-astra` | NONE |
| `assembling/prompts.py` | Existing field and pack tests | 1: a checkbox and a radio button printed alike reach the proposer, projector and their verifiers with their own types | NONE |
| `assembling/evidence.py` | Joined-table picture test in `test_chains.py` | 3: a left-out picture keeps its status and reason in its cell; a link to a missing figure is broken; a figure two cells name is a conflict with no owner | NONE |
| `projecting/places.py` | Window cut tests | 1: a table and the picture in its row-spanning cell share one window under a tight limit | NONE |
| Other changed files | Existing suite | 0 | NONE |

The async keyword case is charged to `api.py` only. Its folder and denial
outcomes repeat the `-ro` and `-nro` cases already charged to
`pipeline/current.py`.

The `merging.py` allocation was first planned as matched array items. Support
is recorded by place, and matched verbatim items must cite the same places, so
a second item adds nothing observable. The scenario covers equal scalars
instead; the keyed-record path is the F-1 reproducer.

The following replace tests of replaced contracts or fix test mistakes, using
their existing allocations:

- fixture shapes (`readings`, `bbox_valid`, page inputs);
- `current.json` listings and hidden pages;
- marked-copy request shapes;
- estimate fields and image counts;
- probe widget states and values;
- repeated-line IDs taken from facts;
- cell-level coverage;
- box dictionary and pack box lines;
- report component counts;
- the async survey overlap check, replacing a wall-clock bound;
- a `ty` ignore on the non-boolean recovery call in `test_api.py`, which passes
  a string on purpose.

## Execution Evidence

Offline checks ran from the repository root on 2026-12-18, against `6777a44`
and the tests digest above, with no network access for model calls. Earlier
offline results whose inputs `6777a44` does not touch are kept and say so.

- **Full suite, Python 3.13.**
  `.venv/bin/python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' --tb=short -rfE`:
  685 passed, 0 failed, exit 0. `test_replay.py` alone: 6 passed. Before the
  fix the reproducer failed at `supplement is not None`. With the four new
  `test_projection.py` scenarios: 689 passed, 0 failed.
- **Full suite, Python 3.14.** The same command with the scratch 3.14.10
  environment from `UV_PROJECT_ENVIRONMENT=… uv sync --offline --locked --python 3.14`:
  685 passed, exit 0; 689 passed with the new scenarios.
- **Doctests.** `python -B -m pytest -q -p no:cacheprovider --doctest-modules src`:
  123 passed and 1 skipped (an explicit `+SKIP`) on both interpreters.
- **Static and package checks.** `ruff check` and `ruff format --check` on
  examples, scripts, src and tests passed. `ty check` passed. `interrogate`
  reported 100%. `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` on the wheel and sdist passed. The `uv` commands ran
  outside the sandbox, which blocks the uv cache.
- **Validity of new tests.** On source from `70510b5` (via `PYTHONPATH`), the
  equal-value test fails at the support list. On source from before `a049c22`,
  the Astra test fails at `reasoning`. On `30e6af8` the F-5 reproducer fails
  and on `6777a44` it passes. On source from before `b3c00fe`, the field-type
  test fails because the requests carry no `field_type`, the left-out picture
  test fails because cell lines list no figures, and the window test fails
  because the picture gets a window apart from its table. The link-status test
  needs `assembling/evidence.py`, which that source lacks; it asserts exact
  statuses on both sides. Earlier controls for the replay, supplement and
  readings tests still hold. `ruff`, `ruff format --check` and `ty` pass with
  the new tests.
- **Supplements across fixtures after the fix** (sockets blocked, counts only).
  Pages with a supplement are unchanged: `improperly_redacted` 1 of 1, CAPS 8
  of 8, 1040 (1950) 4 of 4, W-9 6 of 6, Arabic 2 of 2, Chinese 2 of 2; none on
  `non_redacted`, `properly_redacted`, BLS, `scan`, the W-9 instructions and
  their rotated copy, or the gazette.
- **`handwritten` index 0 after the fix** (authorized, sockets blocked). The
  supplement is present, with changed pixels along the watermark's diagonal.
  The contacts area was viewed: every phone number and email is legible.
  Nothing was transcribed. Its SHA-256 equals the live run's
  `inputs.supplement.sha256`.
- **Hint retention by span** (scratch script, sockets blocked, counts only):
  `imnci` 97.9% (7,160 of 7,310); `irs_pub1_arabic` 98.0%;
  `caps_english_hl_pages_28_35` and `irs_form_1040_1950` 98.7%;
  `irs_pub1_chinese_simplified`, `irs_w9_instructions` and its rotated copy
  99.5%; `bls_navigating_slides`, `irs_form_w9` and the gazette 100%.
  `handwritten` keeps 0 of 10 (a clip that is not axis-aligned) and
  `handwritten_indic` 0 of 128 (an invisible OCR layer); both drops are by
  design. Scans have no text layer. The `imnci` filter takes 7.6 s.
- **Four-document replay** (scratch copies of the output folders, sockets
  blocked, `bbox_valid` and empty `readings` added in memory, windows matched by
  ID). Current source against `70510b5`: all four values equal the saved
  `domain.json`; objects, strings, conflicts, issues and gap counts are the
  same on both. Support: `handwritten` 518 to 520, `handwritten_indic_astra`
  64, `get_photo` 269 and `imnci` 8,245 on both. Gaps: `handwritten` 8
  uncited and 75 partly cited, `imnci` 15 and `handwritten_indic_astra` 13
  partly cited, `get_photo` none. The copies were unchanged afterward.
- **`imnci` 55–56 request.** The same scratch copy, planned with current code
  and printed with text values removed. Result under AC-015.
- **`handwritten` overlays.** Boxes from saved pages 2 and 7 converted to grid
  units, page rendered upright, marks laid out with `mark_proposals`, and pixels
  compared with the unmarked page. Index 2: 9 entries on 3 sheets; index 7: 29
  on 4. Every sheet is 1623×2296, like the page. Changed pixels cover 47–95%
  of each edge band, and none of the 25 at each box's center. With the user's
  permission, half-size sheets were saved to the session scratch folder and
  viewed; findings under AC-008.
- **`handwritten` index 0** (authorized, sockets blocked). Paint sequence: one
  `fill-image` (the scan, in its own clip) and one `fill-text` (the watermark,
  in a clip that is not axis-aligned). `rendering._supplement` returns no
  image. Tracing `replay` shows the `fill-text` record sees 0 changed samples:
  MuPDF draws inside a non-rectangular clip on a separate layer and only
  composites it at `pop_clip`. The rendered page was viewed to identify the
  cover; nothing recovered was transcribed.
- **F-5 reproducer.** A synthetic page with a placed raster of rules and gray
  text over it gives a supplement with no clip, a full-page clip or an
  axis-aligned clip, and none with a turned clip. The committed test fails at
  `supplement is not None` after confirming the text covers the rules; the same
  test with a level clip passes.
- **Redaction PDFs** (`data/improperly_redacted.pdf`, `non_redacted.pdf`,
  `properly_redacted.pdf`; local only, counts only, nothing viewed or saved).
  Improper: 1 page, supplement present, 23,639 pixels changed. Unredacted:
  none. Proper: a single flattened image, no text, none.
- **Live-run estimates** (`pydelity.estimate`, Claude Opus 5.5, verification on,
  pauses off, sockets blocked): `handwritten` all 10 pages USD 11.04 with
  recovery off and 11.53 with it on; `imnci` page 60 (index 59) USD 8.10;
  `get_photo` page 7 (index 6) USD 1.46.
- **Live runs by the user** (Claude Opus 5.5 for every step, pauses off;
  outputs reviewed read-only).

  | Run | Command options | Status | Spend (USD) | Estimate |
  | --- | --- | --- | --- | --- |
  | `handwritten_ro` | all pages, `-vf`, `-ro`, `-mc 14` | completed, every step | 10.902039 | 11.53 |
  | `imnci_p60` | `-p 60`, `-vf`, `-mc 10` | stopped after extraction, `missing_page_files` | 3.176955 | 8.10 |
  | `get_photo_p7` | `-p 7`, `-vf`, `-mc 3` | stopped after extraction, `missing_page_files` | 0.745602 | 1.46 |
  | `imnci_p60` again | all pages, verification off, same folder | completed; survey and page 60 reused | 37.618836 | 50.16 |
  | `get_photo_p7` again | all pages, `-vf`, same folder | completed; survey and page 7 reused | 6.622497 | 8.36 |

  Folder totals: `imnci_p60` 40.795791 over 237 ledger lines, `get_photo_p7`
  7.368099 over 57. All five runs together: USD 59.07.

  `handwritten_ro` spend by step: survey 0.37, extraction 4.68, page breaks
  0.99, assembly 1.18, schema 0.93, projection 2.74. It and `get_photo_p7`
  logged `max_cost_exceeded` and the user let them go on. Results of the
  authorized run sit under `recovered/<pdf sha256>/`, while the folder's top
  level keeps the survey and `current.json` with recovery off. The `-p` runs
  were my error: a page selection cannot reach the domain.
- **Full-run estimates** (same method, sockets blocked, copies of the
  `-p` folders so saved work counts). `imnci` all 94 pages: USD 112.23 in a new
  folder, 103.12 more in the `imnci_p60` folder (survey and page 60 reused), or
  50.16 more there with verification off. `get_photo` all 9 pages: USD 9.99 in
  a new folder, 8.36 more in the `get_photo_p7` folder. Actual spend came to
  39% to 95% of the estimates (75% and 79% for these two).
- **Reused first-pass results.** AC-026 repricing and the estimate rises
  recorded then (14–19% early estimates) still hold: their inputs did not
  change.

## Open Findings and Dependencies

- **Coverage badge, AC-033: resolved.** At `fe43b67` CI's 3.13 job failed
  only because `coverage_badge.svg` read 95% against a measured 94%. The local
  test recipe rewrote it, the user committed it at `70ff076`, and every check
  passes.
- **Stale reference pages, AC-033: resolved.** At `6777a44` CI's lint job
  failed because nine generated reference pages were stale. The user
  regenerated and committed them at `fe43b67`, and CI's lint recipes now leave
  every file unchanged. My local checks had run `ruff`, `ty` and `interrogate`
  one by one and missed this generator; `just lint` and `just test` are the
  complete checks.
- **Coverage, observation.** Total coverage fell from 95% to 94% with this
  cycle's new code. The tony style sets no coverage target, so this is not a
  defect.
- **Correction to this report.** Before the full runs, the AC-016 row said
  existing tests kept checkbox and radio types apart. No committed test did;
  Developer checked it with a script. The new field-type test now covers it,
  and the three AC-013 scenarios cover the link cases Developer checked the
  same way.
- **F-1 to F-5: resolved.** Their reproducers pass unchanged. The replay
  confirms F-1 on real outputs and the live run confirms F-5 on `handwritten`
  index 0.
- **Observations, not routed as defects.** They follow the spec's
  conservative rules and are for the Reviewer and Documenter to weigh.
  - Overlapping glyph boxes: any later separate text operation whose glyph box
    overlaps counts as cover. This drops the repeated vertical heading on the
    CAPS pages and adjacent italic words in separate text objects.
  - Contrast threshold: 24 drops a light-grey footer with contrast 20.
  - Ignoring `ActualText`: small-caps hints read mixed-case (`Grade r`).
  - The filter makes the `imnci` probe several times slower.
  - The `imnci` run with verification off leaves 374 review issues, mostly
    headings left out of the outline and extraction text checks. They are the
    expected cost of skipping verifiers, not defects.
  - In `handwritten_ro` the index 1 extraction marks the slash in
    "leave / vacate" as a mark span. The domain quotes it as a mark and
    coverage counts it, so nothing is lost; it is model output.
  - Replay counts any later stroke over an earlier fill edge or ruling as
    cover. With recovery on, every page of five of the nine public fixtures
    with a text layer gets a supplement, and it shows box borders and small
    segments at line crossings removed. Estimates
    already count one supplementary image per authorized page.
- **User decisions, 2026-12-18.** Q1 to Q5 are answered. Q6, a pull request
  for CI, is answered: the user opened draft PR 53. Q7, committing the four
  scenarios, is answered: the user committed them at `fe43b67`. Q8,
  committing the coverage badge, is answered: the user committed it at
  `70ff076`. `BlockedOn` is `NONE`.
  - Q5, AC-012 and AC-016: the user ran full `imnci` (verification off) and
    `get_photo` (verification on) runs in the earlier folders.
  - Q1, AC-006: render `handwritten` index 0 locally; Tester may view it.
  - Q2, AC-008: Tester may view the overlay sheets.
  - Q3, AC-034: live Claude Opus 5.5 runs approved; the user runs the commands
    Tester gave: `imnci` page 60 (estimate USD 8.10) and `get_photo` page 7
    (USD 1.46) now, `handwritten` with `-ro` (USD 11.53) after the F-5 fix.
    They settle AC-034 and the document clauses of AC-006, AC-010/011, AC-012
    and AC-016.
  - Q4, AC-033: the user pushes the branch and shares CI's Windows result.
  - One more scenario on `extracting/replay.py` for the F-5 reproducer.
- **Pending on other roles.** AC-035: Documenter.

## Resume or Handoff

Suspended Assignment 2 was restored when the F-5 Recovery Frame 1 returned and
is complete. The full gate passes: every current AC has valid evidence except
AC-035, which waits on Documenter for the guides, examples and reference
explanations, and AC-001 and AC-002, which are Architect's design evidence. No
implementation, upstream or verification defect is open, and no Tester-owned
obligation or blocking question remains.

Handed off to Reviewer, review kind `IMPLEMENTATION`
(`TESTING -> REVIEWING_IMPLEMENTATION`), at `70ff076` on draft PR 53. For the
Reviewer: the observations under Open Findings are smaller issues for the
major-only bar, and the live-run outputs are under
`pydelity-output/acceptance/` (the authorized `handwritten` results in its
`recovered/` folder; do not transcribe the recovered contact details).
