<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`VERIFY` `Status`: `IN_PROGRESS` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035. Spec `.standards/docs/specs/<cycle>.md` (`f147feb7a3ce38f1`).
  Development plan `.standards/docs/development/<cycle>.md`
  (`8ac3b0c92a60174a`), 18 steps `DONE`, `AFTER_IMPLEMENTATION`, style tony.
  Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`). Tester style
  `.standards/user-styles/tester/tony.md` (`e64ef290173c7c32`).
- Source: branch `tz6/evals` at `1d0b954`. Commits `64b3bd5` to `1d0b954` change
  53 files under `src/` (about 6,100 lines added) and no test. `src/` has no
  uncommitted change.
- Tests: uncommitted Tester changes to 21 files under `tests/`, three of them
  new (`tests/pydelity/utils/test_visibility.py`,
  `tests/pydelity/costs/test_pricing.py`,
  `tests/pydelity/extracting/test_overlays.py`). The SHA-256 prefix of
  `git diff HEAD -- tests` followed by the three new files is
  `208fdc6576a0fc35`.
- Environment: macOS Darwin 27.2.0. Python 3.13.9 in `.venv`, and Python
  3.14.10 in a scratch environment synced offline from `uv.lock`.
  pydantic-ai-slim 2.82.0 and genai-prices 0.4.0. `uv run` cannot write its
  cache inside the sandbox, so tests ran through the interpreters directly.
- Reason: full verification after `DEVELOPING` handed off all 18 steps. No
  live requests, paid calls or real supplementary rendering are authorized.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible here, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection of spec findings and remedies | Design evidence owned by Architect and accepted at planning. Not re-tested. |
| AC-003 | `test_cli.py`: `test_a_default_run_says_recovery_is_off...`, `test_recover_obscured_keeps_results...`, `test_no_recover_obscured_wins_over_a_config_grant`, `test_a_config_grant_for_another_pdf...`; `test_api.py`: `test_aextract_keeps_authorized_pages_apart...`, `test_a_recovery_setting_that_is_not_a_boolean...` | VERIFIED. Off by default, even with `-y`; `-ro`, `-nro`, YAML and mapping config, keyword argument on an async call; denial overrides a grant; another PDF's digest is refused before any request. |
| AC-004 | `test_a_default_run_says_recovery_is_off...` | VERIFIED. Log and report carry the exact off notice, which names no content and claims no redaction detection. |
| AC-005 | `test_a_run_without_permission_never_reuses_recovered_results`; `test_visibility.py` hidden-text case; existing `test_api.py` current-output cases | VERIFIED for non-inheritance and for hidden, covered and undisplayed text. The filter defects below lose visible text but disclose nothing. |
| AC-006 | None | BLOCKED. Needs a supplementary render of `data/handwritten.pdf` index 0, which is not authorized. A synthetic covered-PDF test is also still to write. |
| AC-007 | None | UNCOVERED. Synthetic overlay and missing-content tests still to write. |
| AC-008 | `test_extraction.py` marked-copy checks; `test_overlays.py` (3) | PARTIAL. Legend and sheets reach the verifier, at page size and in grid position. The private `handwritten` indexes 2 and 7 still need a local, read-only overlay check. |
| AC-009 | `test_overlays.py`; `test_budget.py` image counts | PARTIAL. Wide upright page alignment, malformed boxes and shared references, overlapping boxes, and no sheets without verification are covered. A turned target page is still to cover. |
| AC-010, AC-011 | Developer's embedded offline example, rerun | PARTIAL. It reproduces the crossing quote, both states and the partial cells offline. A formal test and the `handwritten` index 1 clause are still to do; that clause needs a live run (AC-034). |
| AC-012, AC-013 | Four-document replay | PARTIAL. Saved `imnci` answers predate links, so 12 links stay unresolved, as Developer recorded. The index 59 clause needs a live run. |
| AC-014, AC-015 | `test_projection.py` styled-text test (box dictionary with parent and fill); `test_domain_schema.py` pack boxes | PARTIAL. Outline status and box chains reach the requests. The `imnci` 55–56 clause is still to check offline. |
| AC-016, AC-017 | Existing field-type tests; probe widget tests replaced | PARTIAL. Undisplayed export values and states are no longer reported. The `get_photo` index 6 clause needs a live run. |
| AC-018, AC-019 | Four-document replay; offline example | VERIFIED offline. The three `handwritten` rows formerly listed are now credited, and each removed support exposes its gap (Developer evidence, agreeing with the replay). |
| AC-020 | `test_coverage_lists_a_cell_no_copy_cites_and_a_line_quoted_only_in_part` | FAILED. An equal value merged from a second window loses its support, so a partly quoted line reads `uncited`. See F-1. |
| AC-021 | `test_report_shows_projection_s_domain_coverage_and_review_issues` (now checks loaded coverage against the report); `test_cli.py` summary | VERIFIED. Coverage file, loaded result, review issues and HTML agree on places, components and reasons. |
| AC-022 | Inspection of `pyproject.toml` and `uv.lock`; `uv lock --check --offline` | VERIFIED. Floors 2.82.0 and 0.4.0 resolve to exactly those versions. |
| AC-023 | Existing provider tests; Developer matrix | PARTIAL. Anthropic, OpenAI and Gemini stand-in tests pass. Only the survey has an Astra test. |
| AC-024 | `test_pricing.py` (3) | VERIFIED. 272,000 input tokens cost USD 1.050440 and 272,001 cost 2.078676. An Astra run records the genai-prices source, short-rate cost and no warning. |
| AC-025 | Existing ledger and total tests | VERIFIED by the passing regression suite. |
| AC-026 | Independent Decimal calculation from the spec rates | VERIFIED. All 14 rows match per request. Steps: survey 0.183210, extraction 0.758501, page breaks 0.422102, assembly 0.403858, schema 0.232280, projection 0.189250; total 2.189201. `price_usage` agrees. Assumes 30-minute cache writes; the highest input is 22,564, so all rows use the short tier. Ledger SHA-256 `7ecec2d0…c6d20` unchanged. |
| AC-027 | Updated `test_budget.py` estimate cases | VERIFIED. Estimates include marked sheets, cache assumptions and unpriced requests. |
| AC-028 | Updated `test_api.py` load cases | VERIFIED. Hand-changed and other-PDF page files are hidden. |
| AC-029 | Existing check and retry tests | VERIFIED by the regression suite. |
| AC-030 | Full suite; four-document replay | FAILED. Visible text is lost from hints (F-2, F-3) and from coverage support (F-1). All four replayed final values are unchanged. |
| AC-031 | `test_a_visible_arabic_title_and_subtitle_are_kept`; inspection of version constants | FAILED. Hint fidelity depends on script (F-2). Probe, prompt and output version values are unchanged. |
| AC-032 | Four-document replay, hint retention, repricing and estimates (see Execution Evidence) | VERIFIED offline. Losses come from processing, not the model. No saved run had verification on, so on and off are compared through estimates only. |
| AC-033 | Full suites on 3.13 and 3.14; ruff, ty, interrogate; build and `twine check --strict` | PARTIAL. Doctest F-4 and the reproducers fail. Windows is not available here. |
| AC-034 | None | PENDING. Needs user-approved live Claude Opus 5.5 runs. |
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
| `extracting/overlays.py` | Marked-copy checks in `test_extraction.py` | 3: wide-page alignment; malformed or shared refs; separate sheets | NONE |
| `costs/pricing.py` | Existing pricing cases | 3: short tier; long tier; Astra run | NONE |
| Other changed files | Existing suite | 0 | NONE |

The async keyword case is charged to `api.py` only. Its folder and denial
outcomes repeat the `-ro` and `-nro` cases already charged to
`pipeline/current.py`.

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
- the async survey overlap check, replacing a wall-clock bound.

## Execution Evidence

- **Full suite, Python 3.13.** From the repository root:
  `.venv/bin/python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' --tb=line -rfE`.
  - Developer's baseline was 384 passed and 268 failed.
  - After the fixes, before the 13 new scenarios: 652 passed and 3 failed.
  - Final run, with the new scenarios: 665 passed and 3 failed.
  - The three failures are the reproducers for F-1, F-2 and F-3.
- **Full suite, Python 3.14.** Same command with a scratch 3.14.10 environment
  from `UV_PROJECT_ENVIRONMENT=… uv sync --offline --locked --python 3.14`:
  665 passed and the same 3 failed. Doctests:
  `python -B -m pytest -q -p no:cacheprovider --doctest-modules src` gave 122
  passed, 1 skipped and 1 failed (F-4) on both interpreters.
- **Static and package checks.** `ruff check` and `ruff format --check` on
  examples, scripts, src and tests passed. So did `ty check` and `interrogate`
  (100%). `uv build --offline` and `twine check --strict` passed on the wheel
  and sdist, and so did `uv lock --check --offline`. The `uv` commands ran
  outside the sandbox because it blocks the uv cache.
- **New scenarios.** The recovery, Astra pricing and overlay scenarios each
  passed three consecutive runs.
- **Async survey timing.** `test_two_async_surveys_on_different_folders_run_in_one_loop`
  failed under `-n auto` and passed alone.
  - Gathered time is ~1.12 s on the old code and ~1.50 s now, and 1.63 s under
    10-way load. The test's bound is 1.8 s.
  - The visibility filter adds about 0.34 s of page rendering to the Arabic
    probe: 0.08 s before, 0.42 s now.
  - The test now asserts that the stand-in had two requests in flight. A
    controlled sequential run gives one.
- **AC-026.** Read-only `Decimal` calculation over
  `pydelity-output/handwritten_indic_astra/cost.jsonl`, checked against
  `price_usage`, plus the tier example. The ledger hash is unchanged.
- **AC-032.** Scripts in a scratch folder, read-only, behind a loopback socket
  guard. Summary:
  - The saved window answers were merged with current code after adding
    `bbox_valid` and `readings` in memory. All four final values equal the
    saved `domain.json`.
  - Coverage moved from rows to cells, marks and figure links:
    - `handwritten`: 8 uncited and 75 partly cited components;
    - `imnci`: 15 partly cited (12 links and 3 figures);
    - `handwritten_indic_astra`: 13 partly cited;
    - `get_photo`: none.
  - Merging dropped two supports in `handwritten`, at `/version` and
    `/issuing_body` (F-1).
  - Hint retention by span: `imnci` 98.1%, `handwritten` 0 of 10 (a clip
    that is not axis-aligned, dropped on purpose), `handwritten_indic_astra`
    0 of 128 (an invisible OCR layer, dropped correctly). `get_photo` has no
    text layer.
  - The `imnci` probe went from 1.33 s to 9.82 s.
  - Repricing reproduces the recorded spend of the three priced folders and
    gives USD 2.189201 for Astra.
  - Early estimates with pauses off rose 14–15% with verification off and
    17–19% with it on. Request ceilings per step are unchanged.
  - No model variability could be measured, since no new answers were
    obtained.
- **Developer's offline projection example.** Rerun from the plan's Implementation
  Notes and matched its stated output, including zero estimated spend and zero
  new requests on resume.

## Open Findings and Dependencies

- **F-1, `IMPLEMENTATION`, AC-020 and AC-030.**
  - Defect: `_combine` in `projecting/merging.py` keeps only the first of two
    equal scalars. The second answer's support is lost, so a line partly
    quoted from it is listed as `uncited` instead of `partly_cited`.
  - Reproducers: `test_coverage_lists_a_cell_no_copy_cites_and_a_line_quoted_only_in_part`
    and the `handwritten` replay, which loses two supports.
- **F-2, `IMPLEMENTATION`, AC-031 and AC-030.**
  - Defect: `utils/visibility.py` matches each stored character to a painted
    glyph by code point and origin. Joined Arabic letters and ligatures paint
    one glyph for characters stored in a different order, so visible spans are
    dropped. On `irs_pub1_arabic.pdf`, 94.2% of characters match but only
    20.4% of spans survive, including the title.
  - Reproducer: `test_a_visible_arabic_title_and_subtitle_are_kept`.
- **F-3, `IMPLEMENTATION`, AC-030.**
  - Defect: in fill-and-stroke text (render mode 2) a glyph's own outline is
    recorded as later `stroke-text` paint and treated as covering it. Faux-bold
    text is dropped; a private audited sample loses 28% of its spans.
  - Reproducer: `test_text_drawn_with_both_fill_and_outline_is_kept`.
- **F-4, `IMPLEMENTATION`, AC-033.**
  - Defect: the `answer_form` doctest in `projecting/prompts.py` still expects
    `['$cites', 'name']`. The function now also gives `$supports`.
- **Observations, not routed as defects.** They follow the spec's
  conservative rule and are for the Reviewer and Documenter to weigh.
  - Overlapping glyph boxes: any later separate text operation whose glyph box
    overlaps counts as cover. This drops the repeated vertical heading on all
    8 CAPS pages, and adjacent italic words in separate text objects.
  - Contrast threshold: 24 drops a light-grey footer with contrast 20.
  - Ignoring `ActualText`: small-caps hints read mixed-case (`Grade r`).
  - Slower probe: the `imnci` probe is 7× slower.
  - Hint cost of the filter: 1 to 6% of spans on other fixtures.
- **Still to do after recovery returns.**
  - AC-006 and AC-007: synthetic covered-PDF tests within the budget for the
    supplement and replay files.
  - AC-008 and AC-015: local, read-only checks on private outputs.
  - AC-009: a turned target page.
  - AC-010 and AC-011: a formal readings test.
  - AC-023: Astra coverage across the remaining steps.
- **User decisions needed later.**
  - AC-006: a local supplementary render of `data/handwritten.pdf` index 0,
    with no model calls.
  - AC-034: live Claude Opus 5.5 runs, which would also settle the
    document-specific clauses of AC-010 to AC-012 and AC-016.
- **Pending on other roles.**
  - AC-035: Documenter.
  - Windows install and use (AC-033): not available in this environment.

## Resume or Handoff

Implementation defects F-1 to F-4 route to Developer as `FAILURE`,
`IMPLEMENTATION`, with Recovery Frame 1 and `ResumeAt: TESTING`. Developer
corrects them without editing Tester-owned tests. The reproducers must pass
unchanged.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`:
`Visible-text and support losses and a stale doctest: F-1 to F-4 in the verification report.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`src at 1d0b954 with no uncommitted source change; tests diff plus new files 208fdc6576a0fc35; scope 3b46a2b06efc5746; spec f147feb7a3ce38f1; plan 8ac3b0c92a60174a`
`Next Action`:
`Reconcile the source changes, rerun the full suites on 3.13 and 3.14 and the doctests, re-measure hint retention and the four-document replay, then write the remaining tests listed under Still to do and ask the user about the AC-006 render.`
