<!-- STANDARDS
Artifact: VERIFICATION
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
-->

# Verification Report

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec`
`Mode`: `REVERIFY` `Status`: `IN_PROGRESS` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `77ed595c720b`, architecture `7ecd572f96dd`, development plan
  `4059a47b850b` (`COMPLETE`, DEV-001 to DEV-016 `DONE`, DEV-015's correction
  for F-1 recorded, cadence `AFTER_IMPLEMENTATION`), `.standards/CONTEXT.md`
  `02d99ef5a6ef`,
  `artifacts/decisions_and_backlog.md` `0a74ab2ad202` (git blob hashes, first 12
  characters). Current acceptance set: `AC-002` to `AC-033`, `AC-035` to
  `AC-039`; `AC-001` and `AC-034` are retired.
- Implementation: `bf90ed7`. Active change: every commit from `38f6d77` to
  `a5ad987` (53 files under `src/`, `scripts/`, `examples/`, `pyproject.toml`,
  plus `uv.lock` and `tests/fixtures/mock_providers.py`), then `bf90ed7`, which
  changes only `_plain_key` in `src/pydelity/assembling/assembly.py` and `_key`
  in `src/pydelity/translating/translation.py` (F-1). Scope, architecture,
  context and the decision log are unchanged since the first pass (same hashes).
- Tests: the Tester changes in 26 files under `tests/` are committed in
  `9aa7adb`; one uncommitted Tester change in
  `tests/pydelity/pipeline/test_runner.py` (the AC-037 test now runs in both
  directions, see Scenario Budget).
- Environment: macOS, Python 3.13.9 in `.venv` (editable install), pydantic
  2.14.4, pydantic-ai 2.81.0, google-genai 3.10.0, PyMuPDF 2.1.
- Reason: reconciliation after Developer's fix for F-1 (recovery frame 1 closed,
  `RESUME` to `TESTING`); the first pass on `a5ad987` was the cycle's first
  formal verification. Session metadata is not available. This assessment is
  rebuilt from the persisted records and the repository, in a conversation that
  holds no Developer implementation history.
- Project references loaded: `NONE` (no `.standards/project-references/`).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Stand-in" means the mock provider
server in `tests/fixtures/mock_providers.py`; no test reaches a real provider.

| AC | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-002 | `extracting/test_extraction.py::test_a_styled_answer_s_pieces_become_runs_and_its_fills_are_kept` | VERIFIED: cell fill `#f4b6c2` and box fill `#ffff00` kept, lowercased. |
| AC-003 | Same test (blank page, no text layer, styles on) | VERIFIED: runs and fills come from the model's answer; both style hints run with no differences. |
| AC-004 | Same test | VERIFIED: pink cell keeps its fill and a bold run over its second line (19 to 34). |
| AC-005 | Same test | VERIFIED: `* Refer URGENTLY to hospital` kept character for character; no style marks in any text. |
| AC-006 | `extracting/test_extraction.py::test_styles_and_fills_the_answer_misses_are_hints_only_with_the_setting_on[on]`; blank-page test; real run `pydelity-output/imnci_styles_anthropic` | FAILED on the real pages: findings F-2 and F-3. The fixture test still passes (hints found, never sent back, kept in hints, listed as review issues), but on IMNCI pages 8 and 27 every `fills_differ` difference (4 cells and 1 box) names a fill the page does not draw there, and the 3 `styles_differ` hints name stretches the text layer styles as the answer does. |
| AC-007 | Same test, `[off]` and `[on]`; `verifying/test_validators.py::test_styled_pages_give_every_check_and_hint_the_results_unstyled_pages_give` | VERIFIED: text hints identical in both modes; page-break checks (passing, `markers` failing, `repeats` failing) and hints give equal results on styled and plain pages. |
| AC-008 | `assembling/test_assembly.py::test_styles_and_fills_stay_on_their_characters_through_joins_and_plain_versions`; `assembling/test_chains.py::test_a_styled_cell_that_goes_on_past_a_break_keeps_both_pages_runs_and_its_fill`, `::test_styled_text_joined_over_a_hyphen_keeps_its_runs_on_the_same_letters`, `::test_a_space_joined_between_two_bold_stretches_is_bold_with_them` | VERIFIED: runs on the same characters across a space join, `continuing_cells`, a removed hyphen with stripped spaces; an added separator is bold only between two bold stretches. |
| AC-009 | `test_assembly.py` test above | VERIFIED: cell fill and container fill kept in `document.json`. |
| AC-010 | Same test | VERIFIED: plain `Go to hospital NOW` has a bold run on `NOW`, inside its text; an unchanged plain version keeps the text's runs. |
| AC-011 | `translating/test_translation.py::test_styled_texts_keep_their_runs_through_translation_and_its_plain_versions` | VERIFIED: translation and translation-plain runs inside their texts; a French text is copied with its runs. |
| AC-012 | Same test; AC-037 test below | VERIFIED: bold and unstyled `Give ORS` are sent as two texts to the simplifier and the translator. After the F-1 fix both keys still hash the text's runs (same test passes on `bf90ed7`). |
| AC-013 | `proposing/test_domain_schema.py::test_styles_and_fills_reach_the_proposal_and_its_enum_check_reads_only_text` | VERIFIED: the evidence pack shows cell fills and runs; the instructions' styles paragraph assumes no document type. |
| AC-014 | `projecting/test_projection.py::test_styled_texts_show_their_stretches_and_fills_and_copies_keep_their_runs` | VERIFIED: windows show `styles`, `fill` and `container_fill`. |
| AC-015 | Same test | VERIFIED: a cell copy keeps fill and run; a quote keeps the run at (10, 13) and the box fill; runs lie inside each string. |
| AC-016 | Same test | VERIFIED: a whole copy's plain version and translation keep their own runs. |
| AC-017 | Domain schema test above; projection test above | VERIFIED: `enums` and every projection check pass on the first answer for styled texts. |
| AC-018 | `providers/test_ledger_model.py::test_every_step_and_its_verifier_run_on_a_gemini_model_at_its_thinking_level` (3 rows), `::test_each_step_s_own_gemini_model_gets_only_that_step_s_requests` | VERIFIED against the stand-in: every step and verifier, translation included, on each of the three models; a per-step Gemini model gets only that step's requests. |
| AC-019 | Same 3 rows; inspection of `_GOOGLE_THINKING_LEVELS` in `src/pydelity/providers/profiles.py` | VERIFIED: `thinkingConfig` equals `{"thinking_level": LOW, MEDIUM or HIGH}` with no `MINIMAL` and no budget; the mapping depends on effort only, so each effort covers each model. Google's real acceptance is shown by AC-029. |
| AC-020 | `test_cli.py::test_a_missing_api_key_stops_after_saving_the_facts[google]`; `scripts/check_env_template.py` | VERIFIED: missing `GOOGLE_API_KEY` fails as for Anthropic; env-template check exit 0 (names only read). |
| AC-021 | `providers/test_uploads.py` rows `[google]` for fallback, forgotten file (403) and reuse; `::test_the_pdf_is_uploaded_to_gemini_once_and_recorded_for_48_hours` | VERIFIED: one upload through the file API, recorded in `uploads.json` with a 48-hour expiry, reused, re-uploaded once after a 403, and sent inline when the upload fails. |
| AC-022 | `costs/test_budget.py` `max_cost` row `[google]`; `test_cli.py::test_a_gemini_model_s_steps_are_priced_in_their_estimate_lines`; AC-018 rows (ledger) | VERIFIED: estimate lines priced above zero with request counts, ledger lines priced from `genai-prices` or `advanced.models`, `max_cost` stops the request. |
| AC-023 | `test_context_window.py` long-PDF row `[google]` | VERIFIED: page-range and text fallbacks as for the other providers. |
| AC-024 | AC-018 rows | VERIFIED: every Gemini request uses prompted output (`responseMimeType: application/json`, no `responseJsonSchema` or `responseSchema`). |
| AC-025 | Scripted comparison of `_upright_zoom` under the current and the earlier size check (scratch script, not kept); diff inspection of the Anthropic and OpenAI profiles | VERIFIED: 3136 cases (every fixture page and a size grid, 4 rotations), 0 differ; both profiles' image limits unchanged. |
| AC-026 | `just build`; `scripts/smoke_installed_wheel.py` (the CI step's command) | VERIFIED on `bf90ed7`: 19 of 19 checks passed, among them the `pydelity` command and the Python API with `google`, each completing every step with one upload and 10 model requests, all to the stand-in. |
| AC-027 | AC-024 evidence | NOT TRIGGERED: no Gemini request carries a native answer schema, so no real schema request is required. |
| AC-028 | Real runs, made by the user (commands under Resume or Handoff); Tester inspection of `pages/0007.json` and `pages/0026.json` against the rendered pages | PARTIAL. Anthropic (`pydelity-output/imnci_styles_anthropic`): every classification row's cells have the row's fill (pink `#f97894`/`#f87a96` against drawn `#fb7998`, yellow `#ffff00`, green `#5ce05c`), the header cells are white, and the pre-referral treatments are bold (all of each severe row's treatment cell, and `Give Amoxicillin for 7 days`, `for 5 days`, `Treat dehydration before referral...`, `Give Vitamin A`, `Refer to hospital`, `Give Zinc for 10 days`, `Treat for 3 days with Ciprofloxacin`); the user has not yet confirmed. OpenAI and Gemini runs not yet made. |
| AC-029 | Real run, made by the user (command under Resume or Handoff) | BLOCKED on the user's run and review: all 94 pages of `data/imnci.pdf` on `google:gemini-4-neon` with `--styles` and `--translate-to fr`; Tester checks the outputs, then the user accepts them. |
| AC-030 | None in this phase | PENDING later role: Documenter. Docs describe runs and fills in page files, `document.json` and `domain.json`; generated reference pages match the code. |
| AC-031 | None in this phase | PENDING later role: Documenter. Docs on naming a Gemini model, known models, the key; every provider list names Gemini. |
| AC-032 | None in this phase | PENDING later role: Documenter. `artifacts/decisions_and_backlog.md` updated as the AC states. |
| AC-033 | `test_a_styled_answer_s_pieces_become_runs_and_its_fills_are_kept`; `extracting/test_extraction.py::test_style_pieces_that_miss_their_text_or_a_color_not_in_hex_are_sent_back` | VERIFIED: item text, entries, cells, a field's prompt, value and options, and figure text keep runs; pieces that do not join to the text, or a color not in hex, are sent back. |
| AC-035 | `pipeline/test_runner.py::test_with_styles_off_no_request_or_output_holds_styles_or_fills` | VERIFIED: every step with every verifier and a translation sends no style or fill key or wording with the setting off; the same run with it on does. |
| AC-036 | Same test; `test_styles_and_fills_the_answer_misses_are_hints_only_with_the_setting_on[off]` | VERIFIED: page files, `document.json` and `domain.json` hold empty runs and null fills, no style hints, and no style reads of the page. |
| AC-037 | `pipeline/test_runner.py::test_changing_styles_extracts_every_page_again_and_reruns_every_later_step[on]`, `[off]` | VERIFIED on `bf90ed7`: turning the setting on, and turning it off after a run with it on, extracts every page again (each fingerprint changes), sends the break, plain-version, translation, proposal and projection requests again, reuses only the survey and the outline, and every inputs record says which setting made it. Both rows fail with the pre-fix keys. |
| AC-038 | None in this phase | PENDING later role: Documenter. Docs say the setting is off by default, how to turn it on from the CLI, config file and Python, and that changing it extracts pages again. |
| AC-039 | `config/test_loading.py::test_styles_is_off_by_default_and_turns_on_from_a_file_or_a_keyword`; `test_cli.py::test_styles_turns_on_styles_and_fills_for_the_run[--styles, -st]`; the `styles=True` keyword in the runner and step tests | VERIFIED: off by default; a JSON or YAML file, a keyword or either CLI form turns it on; a keyword overrides the file; no field under `advanced.extraction`. |

## Scenario Budget

Every row below is a new or newly parameterized scenario added in this cycle.
Corrections of existing tests reuse their existing allocations. In this
reconciliation, the AC-037 test was renamed from
`test_turning_styles_on_extracts_every_page_again_and_reruns_every_later_step`
and parameterized: `[on]` is the same scenario and keeps its allocation, and
`[off]` is one new scenario, charged to `pipeline/runner.py`,
`assembling/assembly.py` and `translating/translation.py`. Each scenario is
charged once to every source file whose changed behavior it verifies. No file
exceeds five, and no user additions were requested.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `providers/profiles.py` | existing profile and rendering tests | 5: Gemini every step (3 rows); 48-hour upload; long-PDF fallback `[google]` | NONE |
| `providers/factory.py` | existing model tests | 4: Gemini every step (3 rows); each step's own Gemini model | NONE |
| `providers/uploads.py` | existing upload tests | 4: fallback, forgotten file and reuse `[google]`; 48-hour upload | NONE |
| `providers/schemas.py`, `errors.py` | existing missing-key test | 1 each: missing key `[google]` | NONE |
| `surveying/llm.py`, `surveying/schemas.py` | existing survey tests | 3 each: Gemini every step (3 rows) | NONE |
| `config/loading.py` | existing loading tests | 3: missing key `[google]`; styles off by default; styles on from a file or keyword | NONE |
| `config/schemas.py`, `examples/config.*` | example-config test | 2 (schemas only): styles off by default; on from a file or keyword | NONE |
| `cli.py` | existing CLI tests | 3: `--styles`; `-st`; Gemini estimate lines | NONE |
| `costs/budget.py` | existing budget tests | 2: `max_cost` `[google]`; Gemini estimate lines | NONE |
| `costs/schemas.py` | existing ledger tests | 1: Gemini estimate lines (ledger price source) | NONE |
| `pipeline/runner.py` | existing runner tests | 3: setting off end to end; setting turned on between runs; setting turned off between runs | NONE |
| `styles.py` | NONE | 5: page pieces to runs; assembly joins; continuing cell; hyphen join; bold separator | NONE |
| `extracting/extraction.py` | existing extraction tests | 4: styled answer; hints `[off]`; hints `[on]`; bad pieces sent back | NONE |
| `extracting/validators.py` | existing validator tests | 3: bad pieces sent back; hints `[off]`; hints `[on]` | NONE |
| `extracting/text_layer.py` | existing text-layer tests | 2: hints `[off]` (no style reads); hints `[on]` | NONE |
| `extracting/schemas.py`, `prompts.py`, `llm.py`, `agents.py` | existing tests | 2 each: styled answer; setting off end to end | NONE |
| `extracting/rendering.py` | existing rendering tests (`_fits` corrected) | 0: AC-025 checked by a scripted comparison outside the suite | NONE |
| `review.py` | existing review tests | 1: hints `[on]` listed as review issues | NONE |
| `verifying/prompts.py`, `schemas.py`, `llm.py` | existing verification tests | 1 each: setting off end to end | NONE |
| `verifying/validators.py` (unchanged boundary) | existing validator tests | 1: styled pages give the same check and hint results | NONE |
| `assembling/chains.py` | existing chain tests | 4: assembly joins; continuing cell; hyphen join; bold separator | NONE |
| `assembling/assembly.py` | existing assembly tests | 4: joins and plain versions; plain keys by runs (translation test); setting turned on between runs; setting turned off between runs | NONE |
| `assembling/schemas.py`, `prompts.py`, `llm.py`, `agents.py`, `validators.py` | existing assembly tests | 2 each: joins and plain versions; setting off end to end | NONE |
| `translating/translation.py` | existing translation tests | 3: styled translation; setting turned on between runs; setting turned off between runs | NONE |
| `translating/schemas.py`, `prompts.py`, `llm.py`, `agents.py`, `validators.py` | existing translation tests | 2 each: styled translation; setting off end to end | NONE |
| `projecting/merging.py`, `places.py`, `projection.py`, `prompts.py`, `schemas.py` | existing projection tests | 2 each: styled windows and strings; setting off end to end | NONE |
| `proposing/domain_schema.py`, `llm.py`, `prompts.py`, `schemas.py`, `validators.py` | existing proposal tests | 2 each: styled pack and enum check; setting off end to end | NONE |
| `scripts/smoke_installed_wheel.py` | the script's own checks | 0: run as is (AC-026) | NONE |
| `pyproject.toml`, `uv.lock` | full suite | 0 | NONE |

## Execution Evidence

### Current: reconciliation on `bf90ed7`

All commands ran from the repository root on 2026-12-16, on `bf90ed7` plus the
uncommitted Tester change to `tests/pydelity/pipeline/test_runner.py`.

- AC-037 test:
  `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly tests/pydelity/pipeline/test_runner.py -k changing_styles`:
  2 passed (`[on]`, `[off]`).
- Test validity: with a scratch pytest plugin that puts back the pre-fix bodies
  of `assembly._plain_key` and `translation._key` in memory (no source file
  changed), the same command with `-p oldkeys_plugin` gave 2 failed. Both rows
  fail on the missing simplifier and translator requests, so the `[off]` row
  catches the reverse direction F-1 named, and that direction was also broken
  before the fix.
- Fingerprint inspection: every other fingerprint that merges an inputs record
  (page files, break verdicts, assembly, document, translation, proposal,
  notes, window and domain) adds only `schema_version`, and no inputs record has
  a `schema_version` field (the six such fields belong to answer and output
  file classes). No other key has the collision behind F-1.
- Full suite,
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  exit 0, 615 passed. The same suite in random order (`pytest-randomly` on):
  615 passed.
- Doctests,
  `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  123 passed, 1 skipped.
- `.venv/bin/ruff check examples scripts src tests`: all checks passed.
  `.venv/bin/ruff format --check examples scripts src tests`: 155 files already
  formatted. `.venv/bin/ty check examples scripts src tests`: all checks passed.
  `.venv/bin/interrogate examples scripts src tests`: 100.0% (passed).
- `.venv/bin/python scripts/check_env_template.py`: exit 0.
- AC-026: `just build` with `UV_CACHE_DIR` set under `$TMPDIR` (the sandbox
  blocks `~/.cache/uv`): exit 0, wheel and sdist built, `twine check --strict`
  passed. Then `uv run --locked python scripts/smoke_installed_wheel.py`, with
  the user's permission to download dependencies from PyPI: inside the sandbox,
  pip failed its certificate check (`OSStatus -26276`) and installed nothing;
  outside the sandbox, exit 0, 19 of 19 checks passed (Anthropic, Google and
  OpenAI; the command and the Python API; every request to the stand-in). Log
  kept only in the session's temporary folder.
- Reused without rerun: the AC-025 scripted comparison. It reads only
  `extracting/rendering.py` and the provider profiles, which `bf90ed7` does not
  touch.
- AC-028, Anthropic run (made by the user,
  `pydelity-output/imnci_styles_anthropic`, 2026-12-16): `run.json` status
  `completed`, styles on, pages `8,27`; survey 1 request, extraction 3 requests
  for 2 pages (one answer sent back once), later steps skipped with the expected
  `missing_page_files` warning; cost $1.96. 10 review issues: 3
  `text_outside_box` (an existing check), 3 `styles_differ`, 4 `fills_differ`.
  Inspection: each page file's tables, runs and fills printed with a scratch
  script and compared with pages 8 and 27 rendered at 110 dpi.
- F-2 and F-3 measurement (scratch scripts, nothing kept): `read_page_text` on
  pages 8 and 27 with each page file's context, and `_holding_fill` per line,
  give the right drawn fill under every line (`DEHYDRATION` under `#fb7998`,
  `#ffff00` and `#5ede5e`; the two `Fast breathing (≥60 bpm) and infant is`
  lines under `#fb7998` and `#ffff00`). PyMuPDF flags `SEVERE` and
  `DEHYDRATION` on page 27 bold, and `Severe chest indrawing, OR` and
  `Pneumonia or Local Bacterial Infection` on page 8 not bold. The superscript
  `a` after `37.5°C` and `35.5°C` on page 8 is bold in the text layer and plain
  in the answer, the only true differences the hints name.
- Not yet run: the OpenAI and Gemini AC-028 runs and the AC-029 run, which the
  user chose to make.

### Superseded: first pass on `a5ad987`

All commands ran from the repository root on `a5ad987` with the Tester test
changes described above, on 2026-12-16. The suite and lint results below are
superseded by the current runs, because `bf90ed7` changed two source files.

- Baseline, before any test change:
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider --continue-on-collection-errors -p no:randomly`
  gave 95 failed, 466 passed, 28 errors. Every failure was a test of a contract
  this cycle replaced (superseded result, kept for history).
- After the test corrections: the same command without
  `--continue-on-collection-errors` gave 585 passed (superseded by the run
  below).
- Current full suite:
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`
  exit 1: 613 passed, 1 failed (`pipeline/test_runner.py::test_turning_styles_on_extracts_every_page_again_and_reruns_every_later_step`,
  finding F-1). The same suite in random order (`pytest-randomly` on) gave the
  same single failure.
- Reproducer validity: with a scratch pytest plugin that replaced
  `assembly._plain_key` and `translation._key` in memory by versions that keep
  the inputs record under its own key (no source file changed),
  `pytest -p keyfix_plugin tests/pydelity/pipeline/test_runner.py tests/pydelity/translating tests/pydelity/assembling`
  gave 126 passed. Without the plugin the reproducer fails with no simplifier or
  translator request on the second run.
- `.venv/bin/ruff check examples scripts src tests`: all checks passed.
  `.venv/bin/ruff format --check examples scripts src tests`: 155 files
  formatted. `.venv/bin/ty check examples scripts src tests`: all checks passed.
  `.venv/bin/interrogate examples scripts src tests`: 100.0%.
- Doctests: `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  123 passed, 1 skipped.
- `.venv/bin/python scripts/check_env_template.py`: exit 0.
- AC-025 scripted comparison: 3136 page and size cases, 0 zooms differ.
- Not run: `scripts/smoke_installed_wheel.py` (needs a PyPI download, AC-026);
  real runs AC-028 and AC-029 (need the user's go-ahead and spend API keys).
- Coverage: every Gemini scenario runs against the stand-in, so it shows the
  request pydelity builds, not what Google accepts. AC-029 covers that.

## Open Findings and Dependencies

- F-2, `ARCHITECTURE`, owner Architect, affects AC-006 and the spec's
  `styles_differ` and `fills_differ` rules under page extraction. A stored line
  is matched to every table cell (or answer text) whose text holds most of its
  trigrams, so a line whose text appears in several cells counts for each of
  them. `_cell_fills` in `src/pydelity/extracting/validators.py` takes every
  such line inside the table, and `_cell_fill_phrases` keeps the fill under
  most of them, the first on a tie. On page 27 the three `DEHYDRATION` lines
  (pink, yellow, green rows) all match `SOME\nDEHYDRATION` and
  `NO\nDEHYDRATION` (`SOME` and `NO` are under `_MIN_TRIGRAMS`), so both cells
  get pink; `No dehydration` also gets pink. On page 8 the two identical
  `Fast breathing (≥60 bpm) and infant is` lines give the yellow pneumonia cell
  pink. `styles_differ` matches the same way: the bold-italic
  `YOUNG INFANT MUST BE CALM` note's words are found in the Look list, bold
  `SEVERE` and `INFECTION` from the classification cells are found in the signs
  cells, and `SEVERE\nDEHYDRATION`, bold in the layer, is reported as bold
  only in the answer. The spec says lines are matched by text ("the stored
  lines that its text matches", "the way the text hints match lines") and does
  not say what happens when several cells or texts hold the same line. Result
  on the cycle's target document: all 4 cell differences and nearly every
  named stretch are false. Of the 7 style and fill hints on the review list,
  one names a true difference (the bold superscript `a`, twice), beside two false
  stretches in the same hint. Required correction: Architect decides
  how a line that several cells or texts hold is matched (for example, to the
  one that holds most of it or lies nearest, or not at all), then Developer.
  Reproduce: `pydelity-output/imnci_styles_anthropic/run.json` `review`, or
  `read_page_text` and the matching above on pages 8 and 27 of
  `data/imnci.pdf`.
- F-3, `ARCHITECTURE`, owner Architect, affects AC-006 and the spec's fill
  measurement rule. White is never a fill, and a box's fill is "the filled
  shape that best covers the box", so a white box drawn on a colored box
  always differs: the answer's correct `#ffffff` for page 8's white Ask and
  Look box (`c2`) is compared with the grey box behind it (`#b2b2b2`). Table
  cells avoid this only because a fill that holds the whole table is skipped.
  Required correction: Architect decides how white boxes and cells on a
  colored background are measured, then Developer.
- Pending user action, saved for the resumed assignment (not in
  `Active Work.BlockedOn` while the defect is routed): the user makes the
  OpenAI and Gemini AC-028 runs and the AC-029 run with the commands under
  Resume or Handoff, then confirms the AC-028 fills and bold treatments and
  accepts the AC-029 output. The Anthropic run is made. A saved page file keeps
  the hints it was made with when its fingerprint still matches, so the
  AC-029 run (94 pages) is best made after the F-2 and F-3 correction.
- F-1: RESOLVED and verified on `bf90ed7` (AC-037 evidence above). Kept for
  history.
- F-1 (history), `IMPLEMENTATION`, owner Developer, affects AC-037 (and the
  spec's rule that plain-version and translation keys hash their inputs
  record).
  `_plain_key` in `src/pydelity/assembling/assembly.py` and `_key` in
  `src/pydelity/translating/translation.py` merge
  `base.model_dump(exclude={"texts"})` with a dict that holds the text's runs
  under `"styles"`. That key replaces the inputs record's `styles` boolean, so a
  text with no runs gets the same key with the setting on or off. After a run
  with the setting off, a run with it on in the same folder reuses every plain
  version and translation of an unstyled text, which were asked for without
  styles. The other direction is likely too: an off run could reuse an on-mode
  answer whose plain version or translation has runs for an unstyled text,
  which AC-036 forbids (not tested). Reproducer:
  `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly tests/pydelity/pipeline/test_runner.py -k turning_styles`.
  Required correction: make the setting part of both keys, so neither name can
  replace the other.
- N-1 (no action): the outline answer is reused when the setting changes.
  `OutlineInputs` is not among the records the spec says change, so the
  reproducer expects the outline to be reused.
- N-2 (limitation for Reviewer): `pydelity.run()` returns page files whose
  verifier verdict is a `TextOnlyVerifierVerdict`, while `pydelity.load()` gives
  a `VerifierVerdict`. The data are equal but pydantic's `==` is not; two
  existing tests now compare JSON dumps.
- N-3 (limitation for Reviewer): google-genai writes `thinking_level` and
  inline `mime_type` in snake case in the request body. The stand-in accepts
  them; AC-029 shows whether Google does.
- Unrun required checks: the OpenAI and Gemini AC-028 runs and the AC-029 run,
  waiting on the user action above; real-page evidence for AC-006 after the
  F-2 and F-3 correction.
- Later-role dependencies: AC-030, AC-031, AC-032 and AC-038, owner Documenter,
  evidence as listed under Acceptance Evidence.

## Resume or Handoff

F-2 and F-3 are routed to Architect as `ARCHITECTURE` (`TESTING ->
ARCHITECTING`, recovery frame 1, `ResumeAt: TESTING`); see Suspended
Assignment 2. The paragraphs below up to it describe the assessment as it stood
when the defect was found.

Earlier recovery frame 1 (F-1) is closed and Suspended Assignment 1 below was
restored: purpose `FULL`, target `NONE`. Its changed inputs are reconciled (plan `4059a47b850b`,
implementation `bf90ed7`, tests `9aa7adb` plus the AC-037 parameterization).
The reproducer passed with no change to its assertions, then gained the `[off]`
row.

AC-026 passed. The user makes the real runs from the repository root, with
the provider keys exported (pydelity reads no `.env` file):

- AC-028, page extraction only (the later steps wait for every page):
  - `uv run pydelity data/imnci.pdf --pages 8,27 --styles --no-pause --model anthropic:claude-opus-5-5 --output-dir pydelity-output/imnci_styles_anthropic`
  - `uv run pydelity data/imnci.pdf --pages 8,27 --styles --no-pause --model openai:gpt-6.2-astra --output-dir pydelity-output/imnci_styles_openai`
  - `uv run pydelity data/imnci.pdf --pages 8,27 --styles --no-pause --model google:gemini-4-neon --output-dir pydelity-output/imnci_styles_gemini`
- AC-029, every step:
  `uv run pydelity data/imnci.pdf --config pydelity-output/imnci_config.yaml --styles --translate-to fr --no-pause --model google:gemini-4-neon --output-dir pydelity-output/imnci_gemini`

Next action: when the user says the runs are done, check each folder: the run
record's status and warnings; for AC-028, the fills of the classification rows
and the bold runs over the pre-referral treatments in the page files for pages
8 and 27, compared across the three providers; for AC-029, that every step
completed on `gemini-4-neon` with styles on, the review issues, and that
`document.json` and `domain.json` hold runs and fills. Report what was found,
then ask the user to confirm AC-028 and accept AC-029, and clear
`Active Work.BlockedOn` with the answer. A failed run follows normal failure
routing.

If every allowed check passes and the user accepts the real runs, the full gate
can pass with AC-030, AC-031, AC-032 and AC-038 pending Documenter; then hand
off to Reviewer, review kind `IMPLEMENTATION`. A check the user does not allow
stays an unrun required check, and the gate cannot pass without it.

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
