<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`REVERIFY` `Status`: `IN_PROGRESS` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035. Spec `.standards/docs/specs/<cycle>.md` (`f147feb7a3ce38f1`).
  Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`). Tester style
  `.standards/user-styles/tester/tony.md` (`e64ef290173c7c32`). All four are
  unchanged since the first pass.
- Development plan `.standards/docs/development/<cycle>.md`
  (`1fabea2d4fa558ac`): 18 steps `DONE`, `COMPLETE`, `AFTER_IMPLEMENTATION`.
  Only its recovery notes changed.
- Source: branch `tz6/evals` at `4c83c57`, no uncommitted source change. Since
  the first pass, `70510b5` changed `utils/visibility.py` (F-2, F-3) and
  `4c83c57` changed `projecting/merging.py`, `projecting/projection.py` and
  `projecting/prompts.py` (F-1, F-4). The domain fingerprint now includes the
  coverage schema version. No version constant changed.
- Tests: committed at `0c43536`, plus this pass's uncommitted changes to
  `test_chains.py`, `test_extraction.py`, `test_projection.py`,
  `test_ledger_model.py` and `test_api.py`, and the new `test_readings.py` and
  `test_replay.py`. Digest of `git diff HEAD -- tests` followed by the two new
  files: `20f0a57c3f4e26e8`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment synced offline from `uv.lock`. pydantic-ai-slim 2.82.0,
  genai-prices 0.4.0.
- Reason: REVERIFY after Recovery Frame 1 returned (`RESUME` from
  `DEVELOPING`). Purpose `FULL`, target `NONE`, restoring Suspended Assignment 1.
  On 2026-12-18 the user authorized a local supplementary render of
  `data/handwritten.pdf` index 0 and my viewing it and the overlay sheets for
  indexes 2 and 7, with no model calls. The user approved live Claude Opus 5.5
  runs and will run them. No transcription of the recovered contact details.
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
| AC-006 (mechanism) | `test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models`; `test_replay.py` (5) | PARTIAL. With permission, extraction and its verifier each get the clean page, then the supplement, whose bytes match the saved `inputs.supplement` hash. A page without covered detail records `absent` and sends none. Of the redaction PDFs, only `improperly_redacted.pdf` gets a supplement. Covering paint inside a turned clip is missed (F-5): `test_text_clipped_to_a_turned_shape_over_a_scan_shows_the_scan_s_strokes` fails. |
| AC-006 (`handwritten` index 0) | Authorized local render | FAILED (F-5). The scan holds the covered contact details under a slanted EXAMPLE watermark, drawn as text inside a turned clip. Replay returns no supplement. Once fixed, the live run (AC-034) shows whether both models read them and whether accepted readings reach cited values. |
| AC-007 | `test_replay.py`: separate box; placed scan under later text; turned page; annotations kept and off-crop content left out; content the PDF no longer holds | VERIFIED. The supplement lines up with the upright image on a turned page, leaves annotations and off-crop content alone, and is withheld when the covered content is gone, so the request keeps only the visible page. |
| AC-008 (mechanism) | `test_extraction.py` marked-copy checks, including the turned target page; `test_overlays.py` (3) | VERIFIED. Legend and sheets reach the verifier, at page size and in grid position, after the unmarked page. |
| AC-008 (`handwritten` indexes 2 and 7) | Pixel check and authorized viewing of overlays rebuilt from the saved page boxes | VERIFIED offline. All 9 and 29 boxes are on page-size sheets, outlined on all four edges, with centers clear, on a scan with no text layer. On the sheets, the index 2 heading box (I3) sits on the handwritten line below its printed heading, and the index 7 table box (I24) stops above the table's last rows. |
| AC-009 | `test_overlays.py`; `test_budget.py` image counts; `test_a_turned_page_s_marked_copy_outlines_its_box_where_the_upright_image_shows_it` | VERIFIED. Turned and wide pages, overlapping boxes, malformed boxes and shared references; no sheets and no cost with verification off. |
| AC-010, AC-011 | `test_readings.py` (4); `test_a_reading_on_a_later_page_keeps_its_ranges_in_the_joined_table_s_rows`; `test_a_crossing_answer_is_quoted_once_in_order_beside_both_option_states` | VERIFIED offline. A reading across a rule keeps each piece's own match in order; one-cell readings, text a cell lacks and overlapping readings are refused; ranges survive a page join; the domain quotes the answer once beside both checkbox states. The `handwritten` index 1 clause needs a live run (AC-034). |
| AC-012, AC-013 | Four-document replay | PARTIAL. Saved `imnci` answers predate links, so 12 links stay unresolved, as Developer recorded. The index 59 clause needs a live run (AC-034). |
| AC-014, AC-015 | `test_projection.py` styled-text test; `test_domain_schema.py` pack boxes; `imnci` request rebuilt from saved outputs | VERIFIED offline. In the rebuilt window, table `u-p0056-002` sits in outer box `c-p0055-c01` (pages 55–56) while its section is `u-p0055-017`, a heading inside child box `c-p0055-c03`. Heading `u-p0056-001` keeps `left_out` with its reason. |
| AC-016, AC-017 | Existing field-type tests; probe widget tests replaced | PARTIAL. Undisplayed export values and states are no longer reported. The `get_photo` index 6 clause needs a live run (AC-034). |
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
| AC-033 | Full suites and doctests on 3.13 and 3.14; ruff, ty, interrogate; build, `twine check --strict`, lock check | PARTIAL. All pass on macOS. Windows install and use is unavailable here; the user will push the branch and share CI's Windows wheel result. |
| AC-034 | Approved live runs, run by the user | PENDING. Approved on 2026-12-18; the user runs the commands Tester gave. `handwritten` waits for the F-5 fix. |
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

All runs from the repository root on 2026-12-18, against `4c83c57` and the
tests digest above, with no network access for model calls.

- **Full suite, Python 3.13.**
  `.venv/bin/python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' --tb=short -rfE`:
  684 passed, 0 failed, exit 0 (668 before this pass's 16 new tests). The F-5
  reproducer was added afterward: `test_replay.py` gives 5 passed and 1 failed
  (the reproducer), as expected.
- **Full suite, Python 3.14.** The same command with the scratch 3.14.10
  environment from `UV_PROJECT_ENVIRONMENT=… uv sync --offline --locked --python 3.14`:
  684 passed, exit 0.
- **Doctests.** `python -B -m pytest -q -p no:cacheprovider --doctest-modules src`:
  123 passed and 1 skipped (an explicit `+SKIP`) on both interpreters. F-4 is
  fixed.
- **Static and package checks.** `ruff check` and `ruff format --check` on
  examples, scripts, src and tests passed. `ty check` passed after the test
  fixes listed above. `interrogate` reported 100%. `uv lock --check --offline`,
  `uv build --offline` and `twine check --strict` on the wheel and sdist passed.
  The `uv` commands ran outside the sandbox, which blocks the uv cache.
- **Validity of new tests.** On source from `70510b5` (via `PYTHONPATH`), the
  equal-value test fails at the support list. On source from before `a049c22`,
  the Astra test fails at `reasoning`. Earlier controls for the replay,
  supplement and readings tests still hold.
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
- **Reused first-pass results.** AC-026 repricing and the estimate rises
  recorded then (14–19% early estimates) still hold: their inputs did not
  change.

## Open Findings and Dependencies

- **F-5, `IMPLEMENTATION`, AC-006 and the spec's index 0 criterion.**
  - Defect: `extracting/replay.py` records a covering paint by comparing the
    target surface just before and after the operation. Inside a clip that is
    not axis-aligned, MuPDF's draw device paints on a separate layer and only
    composites it at `pop_clip`, so the comparison sees no change and nothing
    is recorded. The spec requires replay to preserve each operation's clip and
    names `handwritten` index 0, whose watermark is drawn this way.
  - Reproducer: `test_text_clipped_to_a_turned_shape_over_a_scan_shows_the_scan_s_strokes`
    in `tests/pydelity/extracting/test_replay.py`, and the authorized
    `handwritten` index 0 render.
  - Required: a supplement for covering paint inside such clips, still without
    bypassing a clip, mask or group. The reproducer must pass unchanged.
- **F-1 to F-4: resolved.** Their reproducers pass unchanged and the replay
  confirms F-1 on real outputs.
- **Observations, not routed as defects.** They follow the spec's
  conservative rules and are for the Reviewer and Documenter to weigh.
  - Overlapping glyph boxes: any later separate text operation whose glyph box
    overlaps counts as cover. This drops the repeated vertical heading on the
    CAPS pages and adjacent italic words in separate text objects.
  - Contrast threshold: 24 drops a light-grey footer with contrast 20.
  - Ignoring `ActualText`: small-caps hints read mixed-case (`Grade r`).
  - The filter makes the `imnci` probe several times slower.
  - Replay counts any later stroke over an earlier fill edge or ruling as
    cover. With recovery on, every page of five of the nine public fixtures
    with a text layer gets a supplement, and it shows box borders and small
    segments at line crossings removed. Estimates
    already count one supplementary image per authorized page.
- **User decisions, 2026-12-18 (all answered; `BlockedOn` is `NONE`).**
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

Suspended Assignment 1 was restored when the earlier Recovery Frame 1 returned.
F-5 now routes to Developer as `FAILURE`, `IMPLEMENTATION`, with a new Recovery
Frame 1 and `ResumeAt: TESTING`. Developer corrects `extracting/replay.py`
without editing Tester-owned tests; the reproducer must pass unchanged.

On resume, Tester reruns the replay and extraction tests and the full suites,
renders `handwritten` index 0 again (authorized) and checks that the supplement
shows the covered details at their places, then folds in the user's live-run
outputs and CI's Windows result. Hand off to Reviewer (`IMPLEMENTATION`) only
when no present-phase evidence is missing.

### Suspended Assignment 2

`Recovery Frame`: `1` `Recovery Reason`:
`Replay misses covering paint inside a turned clip, so handwritten index 0 gets no supplement: F-5 in the verification report.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`src at 4c83c57 with no uncommitted source change; tests diff plus new files 20f0a57c3f4e26e8; scope 3b46a2b06efc5746; spec f147feb7a3ce38f1; plan 1fabea2d4fa558ac`
`Next Action`:
`Reconcile the F-5 fix, rerun test_replay.py, the extraction tests and the full suites on 3.13 and 3.14 with the doctests, re-render handwritten index 0 and check its supplement, then record the user's live-run outputs and CI's Windows result.`
