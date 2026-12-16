<!-- STANDARDS
Artifact: VERIFICATION
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
-->

# Verification Report

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec`
`Mode`: `VERIFY` `Status`: `IN_PROGRESS` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `77ed595c720b`, architecture `7ecd572f96dd`, development plan
  `8994bfaae2dc` (`COMPLETE`, DEV-001 to DEV-016 `DONE`, cadence
  `AFTER_IMPLEMENTATION`), `.standards/CONTEXT.md` `02d99ef5a6ef`,
  `artifacts/decisions_and_backlog.md` `0a74ab2ad202` (git blob hashes, first 12
  characters). Current acceptance set: `AC-002` to `AC-033`, `AC-035` to
  `AC-039`; `AC-001` and `AC-034` are retired.
- Implementation: `a5ad987`, with no change under `src/`, `scripts/`,
  `examples/`, `pyproject.toml` or `uv.lock` since. Active change: every commit
  from `38f6d77` to `a5ad987` (53 files under `src/`, `scripts/`, `examples/`,
  `pyproject.toml`, plus `uv.lock` and `tests/fixtures/mock_providers.py`).
- Tests: uncommitted Tester changes in 26 files under `tests/` (corrections and
  the scenarios under Scenario Budget).
- Environment: macOS, Python 3.13.9 in `.venv` (editable install), pydantic
  2.14.4, pydantic-ai 2.81.0, google-genai 3.10.0, PyMuPDF 2.1.
- Reason: first formal verification of the cycle, after the recovery rerun that
  added the styles setting. Session metadata is not available. This assessment
  is rebuilt from the persisted records and the repository, in a conversation
  that holds no Developer implementation history.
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
| AC-006 | `extracting/test_extraction.py::test_styles_and_fills_the_answer_misses_are_hints_only_with_the_setting_on[on]`; blank-page test | VERIFIED: `styles_differ` and `fills_differ` found, one extractor request (never sent back, no retry message), kept in the page file's hints and listed as review issues. A page with no text comparison has empty style hints. |
| AC-007 | Same test, `[off]` and `[on]`; `verifying/test_validators.py::test_styled_pages_give_every_check_and_hint_the_results_unstyled_pages_give` | VERIFIED: text hints identical in both modes; page-break checks (passing, `markers` failing, `repeats` failing) and hints give equal results on styled and plain pages. |
| AC-008 | `assembling/test_assembly.py::test_styles_and_fills_stay_on_their_characters_through_joins_and_plain_versions`; `assembling/test_chains.py::test_a_styled_cell_that_goes_on_past_a_break_keeps_both_pages_runs_and_its_fill`, `::test_styled_text_joined_over_a_hyphen_keeps_its_runs_on_the_same_letters`, `::test_a_space_joined_between_two_bold_stretches_is_bold_with_them` | VERIFIED: runs on the same characters across a space join, `continuing_cells`, a removed hyphen with stripped spaces; an added separator is bold only between two bold stretches. |
| AC-009 | `test_assembly.py` test above | VERIFIED: cell fill and container fill kept in `document.json`. |
| AC-010 | Same test | VERIFIED: plain `Go to hospital NOW` has a bold run on `NOW`, inside its text; an unchanged plain version keeps the text's runs. |
| AC-011 | `translating/test_translation.py::test_styled_texts_keep_their_runs_through_translation_and_its_plain_versions` | VERIFIED: translation and translation-plain runs inside their texts; a French text is copied with its runs. |
| AC-012 | Same test | VERIFIED: bold and unstyled `Give ORS` are sent as two texts to the simplifier and the translator. The setting's own effect on these keys is finding F-1 (AC-037). |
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
| AC-026 | Inspection of `scripts/smoke_installed_wheel.py` (`_MODELS` holds `google:gemini-4-neon`; every provider runs) | UNRUN: the run builds the wheel and installs it with pip from PyPI, a download that needs the user's permission. To ask on resume, after F-1 is fixed. |
| AC-027 | AC-024 evidence | NOT TRIGGERED: no Gemini request carries a native answer schema, so no real schema request is required. |
| AC-028 | Real run | PENDING the user's go-ahead (Tester, after F-1 is fixed): IMNCI `--pages 8,27` on Anthropic, OpenAI and `gemini-4-neon` with styles on; the user confirms fills and bold treatments. |
| AC-029 | Real run | PENDING the user's go-ahead (Tester, after F-1 is fixed): every step on `gemini-4-neon`, on a PDF the user chooses; the user accepts the output. |
| AC-030 | None in this phase | PENDING later role: Documenter. Docs describe runs and fills in page files, `document.json` and `domain.json`; generated reference pages match the code. |
| AC-031 | None in this phase | PENDING later role: Documenter. Docs on naming a Gemini model, known models, the key; every provider list names Gemini. |
| AC-032 | None in this phase | PENDING later role: Documenter. `artifacts/decisions_and_backlog.md` updated as the AC states. |
| AC-033 | `test_a_styled_answer_s_pieces_become_runs_and_its_fills_are_kept`; `extracting/test_extraction.py::test_style_pieces_that_miss_their_text_or_a_color_not_in_hex_are_sent_back` | VERIFIED: item text, entries, cells, a field's prompt, value and options, and figure text keep runs; pieces that do not join to the text, or a color not in hex, are sent back. |
| AC-035 | `pipeline/test_runner.py::test_with_styles_off_no_request_or_output_holds_styles_or_fills` | VERIFIED: every step with every verifier and a translation sends no style or fill key or wording with the setting off; the same run with it on does. |
| AC-036 | Same test; `test_styles_and_fills_the_answer_misses_are_hints_only_with_the_setting_on[off]` | VERIFIED: page files, `document.json` and `domain.json` hold empty runs and null fills, no style hints, and no style reads of the page. |
| AC-037 | `pipeline/test_runner.py::test_turning_styles_on_extracts_every_page_again_and_reruns_every_later_step` | FAILED: finding F-1. Pages are extracted again and the recorded setting changes, but the plain versions and the translation made with the setting off are reused. |
| AC-038 | None in this phase | PENDING later role: Documenter. Docs say the setting is off by default, how to turn it on from the CLI, config file and Python, and that changing it extracts pages again. |
| AC-039 | `config/test_loading.py::test_styles_is_off_by_default_and_turns_on_from_a_file_or_a_keyword`; `test_cli.py::test_styles_turns_on_styles_and_fills_for_the_run[--styles, -st]`; the `styles=True` keyword in the runner and step tests | VERIFIED: off by default; a JSON or YAML file, a keyword or either CLI form turns it on; a keyword overrides the file; no field under `advanced.extraction`. |

## Scenario Budget

Every row below is a new or newly parameterized scenario added in this cycle.
Corrections of existing tests reuse their existing allocations. Each scenario is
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
| `pipeline/runner.py` | existing runner tests | 2: setting off end to end; setting changed between runs | NONE |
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
| `assembling/assembly.py` | existing assembly tests | 3: joins and plain versions; plain keys by runs (translation test); setting changed between runs | NONE |
| `assembling/schemas.py`, `prompts.py`, `llm.py`, `agents.py`, `validators.py` | existing assembly tests | 2 each: joins and plain versions; setting off end to end | NONE |
| `translating/translation.py` | existing translation tests | 2: styled translation; setting changed between runs | NONE |
| `translating/schemas.py`, `prompts.py`, `llm.py`, `agents.py`, `validators.py` | existing translation tests | 2 each: styled translation; setting off end to end | NONE |
| `projecting/merging.py`, `places.py`, `projection.py`, `prompts.py`, `schemas.py` | existing projection tests | 2 each: styled windows and strings; setting off end to end | NONE |
| `proposing/domain_schema.py`, `llm.py`, `prompts.py`, `schemas.py`, `validators.py` | existing proposal tests | 2 each: styled pack and enum check; setting off end to end | NONE |
| `scripts/smoke_installed_wheel.py` | NONE | 0: run pending (AC-026) | NONE |
| `pyproject.toml`, `uv.lock` | full suite | 0 | NONE |

## Execution Evidence

All commands ran from the repository root on `a5ad987` with the Tester test
changes described above, on 2026-12-16.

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

- F-1, `IMPLEMENTATION`, owner Developer, affects AC-037 (and the spec's rule
  that plain-version and translation keys hash their inputs record).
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
- Unrun required checks: AC-026 smoke run, AC-028 and AC-029 real runs (see
  Resume or Handoff).
- Later-role dependencies: AC-030, AC-031, AC-032 and AC-038, owner Documenter,
  evidence as listed under Acceptance Evidence.

## Resume or Handoff

F-1 is routed to Developer as `IMPLEMENTATION` (`TESTING -> DEVELOPING`,
recovery frame 1, `ResumeAt: TESTING`). Developer fixes the two key functions;
the reproducer must then pass with no change to its assertions.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`:
`Plain-version and translation keys ignore the styles setting, so answers made with the other setting are reused (AC-037).`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`scope 77ed595c720b, spec 7ecd572f96dd, plan 8994bfaae2dc, CONTEXT 02d99ef5a6ef, decisions_and_backlog 0a74ab2ad202, implementation a5ad987, Tester test changes in 26 files under tests/`
`Next Action`: `Reconcile the fix: rerun the reproducer and the full suite, lint, ty, interrogate and doctests; then ask the user for permission to run the AC-026 smoke script (pip install from PyPI) and for the go-ahead, models and PDF for the AC-028 and AC-029 real runs, persisting that question in BlockedOn.`
