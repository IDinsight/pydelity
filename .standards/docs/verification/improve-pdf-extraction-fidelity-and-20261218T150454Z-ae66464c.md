<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`REVERIFY` `Status`: `COMPLETE` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

Full reverification of the three maintenance steps DEV-083 to DEV-085 for recovery
frame 1. They should change no behavior. The pass on `64167c2` is the baseline.

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035. Spec `.standards/docs/specs/<cycle>.md`
  (`aa5ba83f3892c6d4`). Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`).
  Tester style `tony.md` (`f30ccc199ae713e5`).
- Development plan `.standards/docs/development/<cycle>.md`
  (`358abc5c04462167`), `COMPLETE`, all 85 steps `DONE`, `AFTER_IMPLEMENTATION`.
  Implementation review `0723894ce1a65afa`, passed on `64167c2` with
  [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043) resolved.
  `artifacts/post_testing_refactors.md` (`2064b9490eb38745`).
- Source: commit `481c79e` on `tz6/evals`. `git diff 64167c2 481c79e -- scripts src`
  hashes to `d99e79162d1e236b` and changes 15 source files, mostly `costs/budget.py`,
  `assembling/`, `translating/translation.py`, `proposing/domain_schema.py`,
  `surveying/survey.py` and `utils/answers.py`. `api.py`, `cli.py`, `config/`,
  `costs/pricing.py`, `pyproject.toml`, `uv.lock` and every version constant are
  unchanged.
- Tests: `git diff 5500f10 -- tests` hashes to `acd942e6763ff8c3` at entry, as in the
  previous pass, and to `168b202ba692bee0` with the one test added now (uncommitted).
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment, PyMuPDF 2.1, pydantic-ai-slim 2.82.0, genai-prices 0.4.0.
- Limits kept: no live calls, spending or commits. Recovery ran only in the 10 fixture
  tests the user allowed for this pass. Source PDFs, saved runs and reports are
  unchanged. The checks read copies, and this report holds counts and IDs only.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

"Suite" means the 713 tests under Execution Evidence. "Same as the baseline" means that
the source before and after the three steps gave the same requests, files and results.
"Batch N" refers to the catalogue table below.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection | Design evidence owned by Architect. Not tested again. |
| AC-003 | Suite; batch 4; four tests that grant recovery | VERIFIED. Off by default, another PDF's digest is refused with nothing sent or changed, and a denial overrides a grant. |
| AC-004 | Suite | VERIFIED. Off notice in log and report. |
| AC-005 | `test_visibility.py`; batches 1 and 14 | VERIFIED. Concealed text and checkbox states reach neither the extractor nor its verifier. |
| AC-006 | `test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models`; recovery check on `handwritten` index 0 | VERIFIED. The extractor and its verifier get the same supplement. The `handwritten` check of 2026-12-27 still holds, because the code that finds, draws and sends recovered content has not changed. |
| AC-007 | `test_replay.py` (6) | VERIFIED. |
| AC-008, AC-009 | Suite; batch 15 | VERIFIED offline. |
| AC-010, AC-011 | Suite; batches 7 and 8 | VERIFIED, also on `handwritten` index 1: the crossing answer reaches the domain once, from its two cells, without an option mark and beside both states. |
| AC-012, AC-013, AC-014, AC-015, AC-016, AC-017 | Suite; batches 7, 10, 14, 15 and 17 | VERIFIED, also on `imnci` indexes 55, 56 and 59 and `get_photo` index 6 in the replays of the previous pass, which stay valid. |
| AC-018, AC-020 | Suite; `test_a_correction_to_a_number_printed_with_decimals_is_kept_and_cites_the_cell`; number comparison; `handwritten` replay | VERIFIED. The 17 states in three `handwritten` rows give no false gap, and dropping one exposes that one. |
| AC-019, AC-021 | Suite; batches 9 and 18 | VERIFIED, also on `imnci`: all 60 description-only pictures count as represented, and dropping two exposes those two. |
| AC-022 | `uv lock --check --offline` | VERIFIED. |
| AC-023, AC-024 | Suite; wheel smoke check with all three providers | VERIFIED. |
| AC-025 | Suite; risk area 1; stopped and killed runs | VERIFIED. Every response has its ledger row, also after stops. See O-9 for answers charged again after a stop at the limit. |
| AC-026 | Repricing by hand and through both pricing paths, in the previous pass | VERIFIED. 14 rows agree, total USD 2.189201. `costs/pricing.py` is unchanged. |
| AC-027 | `test_budget.py`, with one new test; risk area 1 | VERIFIED. |
| AC-028 | Suite, including the two `test_run_continues_*` tests; risk areas 2 and 3; 239 killed runs; folder and between-call checks of the previous pass | VERIFIED. Unchanged resumes send nothing, in place and from a copy. A killed run loses only answers in flight. |
| AC-029 | Suite; batch 6 | VERIFIED. A correct answer is accepted the first time and a correct verifier correction is kept. |
| AC-030 | Suite; batches 7, 8, 11 and 16 | VERIFIED. A cited `3,0` keeps its support. |
| AC-031 | Suite; `git diff` of version constants | VERIFIED. No version value changed. Point, comma, fullwidth and Arabic decimal marks give the same result. |
| AC-032 | Estimates of the four local documents with verification on and off; old and new source compared | VERIFIED. All estimates are the same as the baseline, so the table of 2026-12-27 against the code before the cycle still applies. |
| AC-033 | Suite, doctests, lint, types, build, wheel smoke check on 3.13 and 3.14 | VERIFIED on macOS for this source, on both Python versions. Windows and CI not run (G-3). |
| AC-034 | Earlier approved live runs | Historical evidence for older source and prompts. Reviewer to weigh. |
| AC-035 | None | PENDING Documenter: guides, examples and reference, including `docs/src/content/docs/guides/costs.md`, which calls "Up to N requests" the most a step can send. |

### Corrective batches and catalogue entries

Each entry's original failure was attempted again on `7f91f11`, with nearby
variations. None reproduces. Later passes rechecked the batches whose files changed.
In this pass the suite covers all batches, and the comparisons below cover the ones the
three steps touch (5, 6, 11, 12 and 16). The design no longer covers files changed during
a call, so that part of I-14 no longer applies.

| Batch | Entries | Result |
| --- | --- | --- |
| 1 Visible controls | I-01 | Corrected |
| 2 Interruption controls | [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) and I-12 (controls) | Hold |
| 3 PDF identity | I-02, I-04, I-77, I-64, I-65 | Corrected; the T-2 regression is corrected too |
| 4 Disclosure and input protection | I-03, I-37, I-40, I-76 | Corrected |
| 5 Spend and paid answers | I-05, I-74, I-09, I-07 | Corrected |
| 6 Malformed retained answers | I-18, I-33, I-28 | Corrected |
| 7 Tables, lists and picture links | I-17, I-60, I-56, I-19, I-82, I-20, I-62, I-84 | Corrected; Q-1 on I-60 |
| 8 Quoted positions and styles | I-22, I-23, I-79, I-73, I-26, I-52 | Corrected |
| 9 False coverage | I-31, I-43, I-32, I-36 | Corrected |
| 10 Record identity and schema choices | I-30, I-75, I-39, I-66 | Corrected |
| 11 Translation and retained warnings | I-70, I-71, I-42 | Corrected |
| 12 Estimates, ledger and reuse | I-10, I-69, I-59, I-08, I-44, I-72 | Corrected |
| 13 Cleanup, reports and freshness | I-63, I-13, I-55, I-14, I-45 | Corrected between calls; T-3, T-4 and T-5 are corrected |
| 14 Fields, repeats and joins | I-15, I-41, I-57, I-83, I-86 | Corrected |
| 15 Pictures, captions and groups | I-21, I-16, I-81, I-61 | Corrected |
| 16 Wording and numeric safety | I-25, I-38, I-47, I-68, I-48 | Corrected; the T-1 regression is corrected too |
| 17 Schema, identity and order | I-27, I-29, I-58, I-85, I-53, I-78 | Corrected |
| 18 Coverage and conflicts | I-34, I-35, I-67, I-80 | Corrected |

Controls [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) held on `7f91f11` and hold in the suite.

### Three regression-risk areas

These are the areas the three steps changed. All checks ran on the source before and
after them, with the same results.

1. **Cost estimation and execution planning: no defect found.** 24 cases of 15 calls
   each on three providers, one request at a time and in parallel. Each send lowered the
   remaining cost by its own price. A limit just under the plan sent nothing. Answers
   that cost more than forecast stopped the run, and it resumed later. An unknown price
   with a limit sent nothing. A swap of two jobs' prices passed the existing tests, so
   one test was added for it. **Gap:** real provider cache behavior is not covered.
2. **Assembly and translation batching: no defect found.** New text on one page asked
   for two plain batches and one translation batch only. Turning reviews, plain text or
   translation off and on, and undoing an instruction change, reused saved answers.
   Failed corrections, corrections that changed the wording, left-out texts, 12 stopped
   runs, lost files and a copied folder resumed as designed. With the text of 30 `imnci`
   and 9 `get_photo` pages, all 48 compared values are equal. **Gap, as before:** two
   source texts with the same translation each get their own plain version.
3. **Outline and schema review matching: no defect found.** All four combinations of
   PDF and text for producer and reviewer, with proposed, supplied and edited schemas.
   Repeats, switched forms, reviews off and restored effort sent nothing. Corrections,
   kept findings and unusable reviews asked only the reviewer on resume.

## Scenario Budget

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `utils/visibility.py` | None before | 5: covered paint; invisible mode; fill and outline; Arabic title; white glyphs around dark ink ([F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004)) | NONE |
| `utils/pdf.py` | Existing page-range tests | 1: a fillable PDF surveyed in page ranges (T-2) | NONE |
| `pipeline/current.py` | Updated `test_api.py` current-output cases; `test_turning_the_survey_s_verifier_on_surveys_again_only_what_no_verifier_reviewed` for a new survey that keeps the pages | 14: default; `-ro`; `-nro`; another digest; no reuse; a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); a page-break review keeps the saved variants ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)); a withheld translation regains its plain version with the same wording; a run stopped after a survey that turns the pages ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)); a run that fails after a new language ([F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)); a copied folder loads the original's results (T-3); a run continues from a copied folder without new requests (T-4); new times and permissions on a run's files neither stop it nor cost a request (T-5) | +1 for [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001), approved by the user on 2026-12-18 (limit 6); +1 for [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005), approved on 2026-12-19 (limit 7); +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved on 2026-12-19 (limit 9); +1 for [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010), approved on 2026-12-19 (limit 10); +1 for [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011), approved on 2026-12-19 (limit 11); +1 for T-3, approved on 2026-12-26 (limit 12); +2 for T-4 and T-5, approved on 2026-12-27 (limit 14) |
| `proposing/domain_schema.py` | Existing schema-source tests | 2: a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); both also charged to `current.py` | NONE |
| `cli.py` | Existing option tests | 3: default notice; `-ro`; `-nro` | NONE |
| `api.py` | Existing API tests | 2: async grant and denial; non-boolean refusal | NONE |
| `config/schemas.py` | Existing config tests | 2: another digest; own digest with `-nro` | NONE |
| `pipeline/runner.py` | Existing run tests | 9: notice log line; separate reuse; a language change stopped by `max_cost` ([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002)); a pause after translation with a supplied schema hides the saved notes ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)); the same pause with nothing changed keeps them ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) control); new translation instructions at the assembly pause hide the held translation ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)); a withheld translation regains its plain version with the same wording; a saved page break hidden when only the survey's continuation notes change ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)); a run that fails after a new language ([F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)) | +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved by the user on 2026-12-19 (limit 7); +1 for [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010), approved on 2026-12-19 (limit 8); +1 for [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011), approved on 2026-12-19 (limit 9) |
| `surveying/facts.py` | Existing facts refresh and recovered-folder tests, which run the folder-aware suspension call | 0 | NONE |
| `report/html.py` | Existing report tests | 1: notice in report | NONE |
| `assembling/assembly.py` | Existing assembly and translation tests | 2: a new language chosen at the assembly pause keeps no earlier translation ([F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007)); a page-break review keeps the saved variants ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)) | NONE |
| `translating/translation.py` | Existing translation tests | 4: new translation instructions at the assembly pause ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)); the same instructions keep the held translation (control); a withheld translation regains its plain version with the same wording; new wording gets no plain version | NONE |
| `extracting/overlays.py` | Marked-copy checks in `test_extraction.py` | 4: wide-page alignment; malformed or shared refs; separate sheets; turned target page | NONE |
| `costs/budget.py` | Existing budget tests | 1: pages with very different prices sent one at a time, where the forecast keeps the price of the page still to come | NONE |
| `costs/pricing.py` | Existing pricing cases | 3: short tier; long tier; Astra run | NONE |
| `extracting/replay.py` | None before | 6: text under a separate box; scan under later text; text in a turned clip over a scan (F-5 reproducer); turned page; annotations kept and off-crop content left out; content no longer held gives none | +1 for the F-5 reproducer, approved by the user on 2026-12-18 (limit 6) |
| `extracting/extraction.py` | Existing extraction tests | 3: authorized supplement to both requests; same PDF without permission; turned target page | NONE |
| `extracting/llm.py` | Existing request tests | 2: authorized supplement; without permission | NONE |
| `extracting/rendering.py` | Existing rendering tests | 2: authorized supplement; without permission | NONE |
| `extracting/readings.py` | None before | 4 (two are rows of one parameterized test): valid crossing with a recurring cell; one-cell reading sent back; text not in the cell sent back; overlapping readings both dropped | NONE |
| `assembling/chains.py` | Existing chain tests | 1: reading across a page join | NONE |
| `projecting/support.py` | Existing coverage tests | 5: a corrected number printed with a zero after the point, one with no zero before it, and one with a decimal comma (T-1); crossing answer quoted beside both states; a number cited from a cell of two numbers ([F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-003)) | NONE |
| `projecting/merging.py` | F-1 reproducer (matched record keys) | 1: an equal value from two windows keeps both supports | NONE |
| `pyproject.toml` | Existing provider tests on `gpt-6.2-astra` | 1: every step and verifier on `openai:gpt-6.3-astra` | NONE |
| `assembling/prompts.py` | Existing field and pack tests | 1: a checkbox and a radio button printed alike reach the proposer, projector and their verifiers with their own types | NONE |
| `assembling/evidence.py` | Joined-table picture test in `test_chains.py` | 3: a left-out picture keeps its status and reason in its cell; a link to a missing figure is broken; a figure two cells name is a conflict with no owner | NONE |
| `projecting/places.py` | Window cut tests | 1: a table and the picture in its row-spanning cell share one window under a tight limit | NONE |
| Other changed files, including `projecting/projection.py` | Existing suite; scripted old-output resume | 0 | NONE |

**This pass.** One scenario added:
`test_a_page_about_to_be_sent_leaves_only_the_other_page_in_the_forecast` in
`tests/pydelity/costs/test_budget.py`. It passes on the source before and after the three
steps and fails when two jobs' prices are swapped. `pipeline/current.py` stays at its
limit of 14 and `pipeline/runner.py` at 9.

## Execution Evidence

### This pass (source `481c79e`, tests `168b202ba692bee0`), 2026-12-28

All runs were offline with loopback stand-ins. Recovery ran only in the 10 tests listed
below. Probes ran in a scratch copy of the tests against the source of `64167c2` and of `481c79e`.

- **Entry.** `node .standards/bin/check.mjs` passed, and again after the test was added.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings`
  without the 10 tests that grant recovery: 703 passed on 3.13.9 and on 3.14.10.
- **Recovery tests.** The user allowed the 10 fixture tests for this pass on 2026-12-28.
  All pass on both versions, which makes 713. They use made-up PDFs, stand-in models and
  loopback only: `tests/pydelity/extracting/test_replay.py` (6),
  `test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models`,
  `test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant`,
  `test_a_run_without_permission_never_reuses_recovered_results` and
  `test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest`.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types** on `examples scripts src tests`: `ruff check`,
  `ruff format --check`, `ty check` and `interrogate` pass.
- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass. The wheel holds the source at `481c79e` and no tests or
  local files. The smoke check passed 19 of 19 on both versions with all three
  providers, with dependencies from the offline cache and `.venv`, not PyPI. The
  reference generator writes the 21 committed pages, apart from line layout.
- **Old and new source compared.** The first 33 probes gave the same requests, prices,
  questions and outcomes. With a fixed clock and fixed IDs, 55 probes also gave the same
  saved files and `load` results. The one difference is the digest of
  `schema_notes.json`, which records the path of a supplied schema file.
- **Functions compared directly** on 10,000 random inputs for answer indexing and
  review matching: same results.
- **Estimates (AC-032),** sockets blocked, nothing written, equal on both sources:

  | Document | Verification off (USD) | Verification on (USD) |
  | --- | --- | --- |
  | `handwritten` | 6.64 | 13.95 |
  | `handwritten_indic` (Astra) | 7.29 | 15.51 |
  | `imnci` | 68.12 | 141.86 |
  | `get_photo` | 5.92 | 12.43 |

  These cover the whole pipeline with a translation to French, so they are higher than
  the table of 2026-12-27.
- **Killed runs.** The process was killed after each of 239 file replacements and
  resumed from a copy. All 239 end with the same document and domain, and another repeat
  sends nothing. 214 resumes sent at most three extra requests. The other 25 were
  repeated on both sources: up to 7 before and 8 now, with 8 requests in flight.
- **Planted faults.** Eight faults, one at a time. The related tests caught two, and the
  new test catches a third (swapped prices). The probes or the direct comparison catch
  three more: the first saved answer kept instead of the last, any review prompt
  accepted, and a missing proof accepted. The last two had no visible effect in any
  run: a deferred job treated as ready, and review inputs not compared. The logic
  behind both was checked by reading.
- **Reused from the previous pass,** since behavior is the same as the baseline: the
  replays, number checks, repricing, folder checks, changes between calls, ledger
  damage, faults and file reads.
- **Setup notes.** `uv` and the Python 3.14 environment ran outside the command
  sandbox, which blocks the uv cache.

### Previous pass (source `64167c2`, tests `acd942e6763ff8c3`), 2026-12-28

The suite, package, killed-run and estimate results are superseded. The rest stays
valid, as noted above.

All runs were offline with loopback stand-ins. Probes ran in a scratch copy of the
tests, many of them on `98405ac` too for comparison.

- **Entry.** `node .standards/bin/check.mjs` passed.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings`
  without the 10 tests that grant recovery: 702 passed on 3.13.9 and on 3.14.10.
- **Recovery tests.** The user allowed the 10 fixture tests on 2026-12-28. All pass on
  both versions, which makes 712. They use made-up PDFs, stand-in models and loopback
  only: `tests/pydelity/extracting/test_replay.py` (6),
  `test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant`,
  `test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models`,
  `test_a_run_without_permission_never_reuses_recovered_results` and
  `test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest`.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types** on `examples scripts src tests`: `ruff check`,
  `ruff format --check`, `ty check` and `interrogate` (100%) pass.
- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass. The wheel smoke check passed 19 of 19 on both versions
  with all three providers. Its dependencies came from the previous pass's
  environments, not PyPI. The reference generator writes its 21 pages.
- **Killed runs.** The process was killed before and after each of 92 file
  replacements, then resumed in place and from a copy. All 184 resumes complete with
  the same domain and buy again at most two answers, those in flight.
- **Folders (68 checks).** Copies, renames, restores and missing or damaged files. A
  lost or damaged page, break or survey costs one request and any other file none.
  Damaged `current.json` or `cost_state.json`, or a missing index, stops with an error
  and no request. User edits and unknown files stay.
- **Changes between calls (35 checks).** Edited, reformatted, invalid and supplied
  schemas, links, three PDFs with equal page counts in one folder, another PDF's digest,
  new prices, a moved PDF and a linked output folder. Only affected work runs again, and
  invalid input stops before any request.
- **Ledger.** With `cost.jsonl` or `cost_state.json` cut or missing, new work under
  `max_cost` sends nothing, reuse is free, and without a limit the run warns and
  continues. Swapped or duplicate rows stop with `OutputError`.
- **Faults.** Bursts of 429, 503 and 529 complete with one ledger row per reply. After
  cancellation at six points nothing is written later. After full-disk errors at 16
  file operations the next call completes with at most one extra request. Three folders
  in one event loop stay apart.
- **Reports.** Cancellation waits for the report writer. If the old report cannot be
  deleted, the call stops and the next run replaces it.
- **File reads.** Each call opens the PDF, the settings and each saved file once. On 96
  blank pages, against `98405ac`:

  | Call | This source | `98405ac` |
  | --- | --- | --- |
  | Run | 45.5 s, 390 opens, 0.2 MB | 110.6 s, 579,861 opens, 9.2 GB |
  | Run again, nothing to do | 8.8 s, 300 opens | 22.6 s, 66,966 opens |
  | Estimate | 8.3 s, 202 opens | 9.7 s, 9,659 opens |
  | Load | 1.7 s, 200 opens | 7.0 s, 23,908 opens |

- **Numbers (T-1).** 41 claims and 21 verifier corrections on three providers give the
  same results as `98405ac`. Correct ones are accepted and wrong ones refused.
- **Replays of the local documents,** recovery off, with verification off and on:
  - `imnci` (94 pages): index 59 shows 2, 3, 3, 2 and 2 pictures with 12 separate
    citations. 76 of 76 pictures are cited, 60 of them without text. Dropping
    `u-p0000-001` and `u-p0059-004` lists those two.
  - `get_photo` and `handwritten`: both signatures keep their type, the crossing answer
    reaches the domain once from two cells, and the 17 states give no false gap.
    Dropping a signature or a state lists it.
  - Unchanged repeats send nothing.
  - `handwritten_indic_astra` was not replayed again. No extraction, assembly,
    translation or merging rule changed, and the other replays cover the same path.
- **Pricing (AC-026).** 14 `handwritten_indic_astra` rows repriced by hand and through
  the code agree, total USD 2.189201.
- **Estimates (AC-032).** With sockets blocked, all eight estimates of the four local
  PDFs equal the "after" figures in the previous pass's table.
- **Setup notes.** `uv` and the Python 3.14 environment ran outside the command
  sandbox, which blocks the uv cache lock.

### Earlier pass (source diff `d76ae0043ed9795e`, committed as `d478016`), 2026-12-27

The suite, package, folder, crash and timing results are superseded, and so are the
checks of files changed during a call. All 712 tests passed on both Python versions.
These results stay valid:

- **Recovery on `handwritten` index 0 (AC-006),** which the user allowed on 2026-12-27.
  With recovery off, neither request holds a supplement and the page file says `off`.
  With it on, both requests hold the same clean page and the same supplement, SHA-256
  prefix `babe28c7ff81`, equal to the hash saved by the approved live run. In that run's
  saved results the six numbers appear unchanged in `document.json` and `domain.json`.
  No text was shown or recorded, and the scratch output is deleted. `replay.py`,
  `overlays.py` and `llm.py` in `extracting/` have not changed since. `rendering.py`
  changed only in how it keeps the opened PDF.
- **Tokens, caching and spend (AC-032).** `pydelity.estimate` on the four local PDFs, on
  the code before the cycle (`66d4bf6`) and on that source. `handwritten_indic` used
  `openai:gpt-6.3-astra` and the others `anthropic:claude-opus-5-5`.

  | Document | Verification | Estimate (USD) | Input tokens | Planned requests |
  | --- | --- | --- | --- | --- |
  | `handwritten` | off | 4.67 → 5.32 | +2.7% | 114 → 114 |
  | `handwritten` | on | 9.45 → 11.04 | +6.9% | 282 → 228 |
  | `handwritten_indic` | off | 5.23 → 6.00 | +2.4% | 51 → 51 |
  | `handwritten_indic` | on | 10.63 → 12.66 | +8.9% | 120 → 102 |
  | `imnci` | off | 47.87 → 54.73 | +2.9% | 1,089 → 1,089 |
  | `imnci` | on | 95.73 → 112.22 | +6.7% | 2,736 → 2,178 |
  | `get_photo` | off | 4.22 → 4.82 | +2.8% | 102 → 102 |
  | `get_photo` | on | 8.55 → 9.99 | +7.0% | 252 → 204 |

  Output tokens rise by about 1%. Estimates rise by 14% to 19%. Most of that is a
  pricing correction, since estimates now count cache writes at their own rate. With
  writes at the plain input rate the rise is 2% to 6%. Reads are assumed only for
  projection windows that share a prefix. Planned requests include check retries, and
  the old count was a maximum. Actual provider caching is not covered.

### Earlier pass (source diff `37aada993431e29a`, tests `986109133e77b04e`), 2026-12-27

The suite, package and T-4 results are superseded. T-1 and the replays stay valid,
since no extraction, assembly, translation, proposing or projection file changed since.

- **T-1.** 36 supported amounts ran through full public runs on Anthropic, Google
  and OpenAI. Values, cited characters and gaps match a table written by hand from
  the design, with one projector request each run. They cover decimal commas,
  fullwidth and Arabic digits and marks, ranges, units and grouped decimals. 19
  wrong or unsupported claims are all refused, such as 3 for `3,000`, `3,01` or
  `13,0`, and 1250 for `1 250`.
- **Replays of the local documents.** Saved answers of `imnci` (94 pages),
  `get_photo` (9), `handwritten` (10) and `handwritten_indic_astra` (4) were turned
  back into model answers, without their style runs, and ran through every step with
  verification off and on. Recovery stayed off. Schema and projection answers were
  written for the check, and the crossing reading was added because the old extractor
  could not record it.
  - `imnci` index 59: 2, 3, 3, 2 and 2 pictures in the table, in the mapping and
    projection requests, in the reviews and in the domain, 12 separate citations.
  - `imnci` index 56: the table shows the outer box `c-p0055-c01` and its section
    path through `u-p0055-017`. The heading `u-p0056-001` keeps `left_out` with its
    reason.
  - `imnci` coverage: 76 of 76 pictures cited, 60 of them without text. Dropping
    `u-p0000-001` and `u-p0059-004` lists those two.
  - `get_photo` index 6: both signatures keep their type in every request and in the
    domain. Dropping one lists it.
  - `handwritten`: the crossing answer and 17 states as in the table above.
  - Unchanged repeats of `get_photo` and `handwritten`, and of `imnci` without
    verification, send nothing.

### Earlier pass (source `99e9e9b`, tests `8e24ca93cd49b80d`), 2026-12-26

The suite, T-1 and T-4 results are superseded. T-2, T-3 and the setup notes stay.

All runs were offline with loopback stand-ins, without live calls or spending.
Reproducers and probes ran in a scratch copy of the tests.

- **Entry.** `node .standards/bin/check.mjs` passed. The three reproducers from
  the previous pass now pass.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings`
  in two parts, nothing excluded: 709 passed on 3.13.9 (200 and 509). On 3.14.10,
  in a scratch environment synced offline from `uv.lock`: 695 passed before the
  additions, then the 10 recovery tests and the three extended files (99) passed.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types:** `ruff check`, `ruff format --check`, `ty check` and
  `interrogate` (100%) pass.
- **Recovery tests.** The user allowed the 10 held-back fixture tests on
  2026-12-26. All pass on both versions.
- **T-1.** 61 printed and saved number pairs ran through a full public run on
  `3bf3db2` and `99e9e9b`, 41 of them on `7f91f11` too. `3.0`, `0.0`, `2.50`,
  `10.00`, `1,250.00`, `.50`, `-0.50`, `0.000010` and `1.5e3` are accepted with
  only real gaps. Wrong claims such as 3 for `3.01`, `13.0` or `300` and 0.5 for
  `12.50` are still refused. A correction to 345 citing only the minus of `- 3.0`
  or the percent sign of `3.0 %` is dropped. Seven corrections on each provider
  show the remaining failure below.
- **T-2.** A six-page form with a field on every page completes in ranges on
  Anthropic, Google and OpenAI, when the survey or only its verifier is too long.
  The source file is unchanged and a repeat sends nothing. A PDF that MuPDF
  repairs on opening also completes.
- **T-3 and T-4.** `load` returns the same results in place, after a rename, after
  a copy and after a remount. `estimate`, `run` and `run` with overwrite work in
  place and after a rename only. The remount was real: a scratch disk image
  attached again after another image came back with device 16777243 in place of
  16777239.
- **Setup notes.** One suite failure came from putting `src` on `PYTHONPATH`, which
  `test_package.py` forbids. It passes without it. Building the 3.14 environment
  and mounting the disk image ran outside the command sandbox. The images are
  detached and deleted.

### Earlier pass (source `7f91f11`, tests `dc9d443b0ce84caa`), 2026-12-26

The suite, lint and recovery-exclusion results are superseded. The diagnosis of the
111 failures, the fault injection and the package results stay as evidence for
unchanged source.

All runs were offline, from the repository root, with loopback stand-ins only.

- **Entry.** `node .standards/bin/check.mjs` passed. Without the 10 excluded
  recovery tests, the suite gave 584 passed and 111 failed on 3.13, matching
  Developer's count of failures.
- **Suite after corrections.**
  `.venv/bin/python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' --disable-warnings`
  with the exclusions in G-1: 695 passed on 3.13.9 in random order and again in
  fixed order, and 695 passed on 3.14.10. 705 tests are collected.
- **Doctests** (`--doctest-modules src`): 124 passed, 1 skipped, on both.
- **Lint and types** on `examples scripts src tests`: `ruff check`,
  `ruff format --check`, `ty check` and `interrogate` (100%) pass.
- **Package.** `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass in a scratch copy. The wheel smoke check passed
  19 of 19 on 3.13.9 and on 3.14.10, with the wheel installed from the offline
  cache rather than PyPI.
- **The 111 failures.** No implementation defect. The last three rows cover the
  rest.

  | Cause | Tests | Why the source is right |
  | --- | --- | --- |
  | Incomplete fixtures | About 66, 56 of them from one shared page-file fixture | The fixture lacked required checks and originals. Others put pictures outside their tables, planted an `uploads.json` pydelity never wrote, or drew no radio button. |
  | Request counts | Estimate and CLI lines | Conditional work now shows planned requests with its conditions and no maximum. |
  | Disclosure | Provider errors and review lines | Logs and errors carry statuses, checks and locations, never provider messages or source text. |
  | Reuse, ordering and ownership | Breaks, crops, temporary files, merge order, ancestry | A rewrite that leaves a request unchanged needs no call. A missing crop is cut again locally. Unknown files stay. |

- **Four Group 9 follow-ups.** Three were fixture problems: picture boxes lay
  outside the tables they were linked to. One follows the new merge order, where
  a context heading never orders an item.
- **Flaky test found and fixed.**
  `test_break_requests_sent_at_once_are_held_to_max_cost_together` failed under
  load. A canceled request that had already left adds a true "Spend history is
  incomplete" warning, which the test did not expect. It now checks the
  `max_cost` warning alone and passed in every later loaded run.
- **The corrected tests still detect defects.** Seven faults injected one at a
  time through a scratch plugin each failed the matching tests: review text in
  the log (2), provider text in errors (1), no cap on requests in flight (5),
  fixed maximum counts (72), no ancestry check (2), merge order (4), and cleanup
  by name pattern (1).
- **Slip, not counted.** Two reruns lacked the exclusions, so the four recovery
  cases in G-1 ran. They ran offline on fixtures with stand-ins, with no live
  call, spending or saved-run change. The user was told, their results are not
  used, and a guarded runner has excluded them since.

### Earlier passes (source up to `f1c4219`)

- **Still valid:** the Astra repricing, repeated here with the same total, and
  the approved live runs as history.
- **Superseded:** suite, lint, package and CI results, scratch checks A to AA,
  the replays and the estimate figures. The previous report is in Git at
  `3bf3db2`.

## Open Findings and Dependencies

No major defect is open.

### Corrected

- **T-1.** Numbers printed with a decimal comma or another script's decimal mark.
- **T-4.** Copied, restored and moved folders resume.
- **T-5.** New times, permissions or attributes on a run's files neither stop it nor
  cost a request.
- **O-1.** `estimate` works when `pdf_facts.json` is missing or damaged.
- **O-7.** The time and disk reads of long documents. Files are read once per call, and
  time grows in line with the page count.
- **O-8.** No longer applies. The check it described is gone.

### Observations below the major threshold

- **O-2.** Running one step alone on a finished folder removes `report.html` and
  hides the run record until the next full run, which is free.
  `measure(overwrite=True)` does the same. Nothing stale is shown.
- **O-3.** The I-76 message is misleading. An output folder that is a symlink is
  refused. A correction made only of a zero-width character still replaces a
  translation. The second warning about a damaged survey is gone.
- **O-4.** Amounts with three decimals ending in zero lose support by design, such as
  `2.500` for 2.5. A correct verifier correction is then refused and the wrong value
  stays. The user approved this limit in the design. Documenter should state it.
- **O-5.** A folder written before this change stops `load`, `run` and overwrite with
  "Cannot validate .../current.json", without suggesting a new folder. No
  compatibility is wanted.
- **O-6.** `load` on the 94-page `imnci` takes 6 seconds, against 32 on `98405ac`. An
  unchanged repeat takes about a minute, against about 85 seconds before, timed with
  another replay running. The design sets no limit.
- **O-9.** When answers cost more than forecast and the run stops at `max_cost`, it can
  cancel a request whose answer is charged but not yet saved. The next run pays for
  that answer again. With answers arriving together this happened in 12 of 12 stops,
  one page break each. With answers spread out it cost up to two requests. `98405ac`
  lost none in the first case and up to three in the last, so only the timing changed.
  The ledger records every charge. The design allows it ("the job remains pending and
  can cost again"), and `docs/src/content/docs/guides/models-and-providers.md` warns about requests in
  flight when a run stops. `docs/src/content/docs/guides/reruns.md` says "you never pay twice", which
  Documenter could qualify. Developer could let charged answers finish saving first.
- **O-10.** The generated reference page `page-json.md` (line 240) now shows
  `ForwardRef('PageAnswer | TextOnlyPageAnswer')` as the type of `answer`, from
  `_type_name` in `scripts/generate_reference_docs.py`. Cosmetic, owned by Developer.

### Question for the Reviewer

- **Q-1 (I-60).** A joiner or its verifier can swap two cells inside one appended
  row with no issue raised. The design protects row membership, and
  `docs/src/content/docs/guides/assembly.md` leaves column alignment to the model. Treated as a
  documented limit.

### Evidence gaps

- **G-1, G-2.** Closed on 2026-12-27 by the recovery check and the token and spend
  table.
- **G-3. No Windows or CI run on this source.** CI runs on pull requests to
  `main`.

### Maintenance follow-ups

The three follow-ups of the previous pass are done as DEV-083 to DEV-085.

## Resume or Handoff

The full Tester gate passes. No defect was found in DEV-083 to DEV-085. Frame 1 stays
active, and the workflow goes to the independent Reviewer, review kind `IMPLEMENTATION`.
After a passing review it resumes `DOCUMENTING` for AC-035.

For the Reviewer:

- Review the changes of DEV-083 to DEV-085 since `64167c2`, and the one added test.
- Q-1 (column alignment in joined rows), O-9 (answers charged again after a stop) and
  AC-034 (live runs on older source and prompts) stay as the last review left them.
- G-3 stays open until CI runs on a pull request.
- AC-035 is pending. Documenter owns the guides, examples and reference, including the
  "Up to N requests" line in `docs/src/content/docs/guides/costs.md` and the limit in O-4.

### Suspended Assignment 1

`Recovery Frame`: `2` `Recovery Reason`:
`T-1 to T-3. Printed decimals lose their evidence, fillable PDFs fail when the survey needs page ranges, and copied output folders load as empty. See the verification report.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`source 7f91f11, tests diff dc9d443b0ce84caa, scope 3b46a2b06efc5746, spec 52554f42cf86f05b, plan cd1b9f09c39ab03d, review 1efaaa02ad1a5b42`
`Next Action`:
`Reconcile the changed source. Verify T-1 to T-3 and add their regression scenarios within approved limits. Repeat the affected catalogue checks, the suite on both Python versions and the wheel check. Settle G-1 with the user, run the G-2 replays, then apply the full gate.`

This assignment was resumed on 2026-12-26 and suspended again as assignment 2.

### Suspended Assignment 2

`Recovery Frame`: `2` `Recovery Reason`:
`T-1 and T-4. The design does not say how a saved number matches one printed with a decimal comma, or what proves ownership once a folder's device or file numbers change. See the verification report.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`source 99e9e9b, tests diff 8e24ca93cd49b80d, scope 3b46a2b06efc5746, spec 52554f42cf86f05b, plan 16720ada0c085684, review 1efaaa02ad1a5b42`
`Next Action`:
`Reconcile the revised design and source. Verify T-1 for a decimal comma and T-4, using the last support.py allocation and asking before exceeding the current.py limit. Repeat the catalogue checks of batches 3, 9, 13, 16 and 18, the suite on both Python versions, the build and the wheel check. Settle the rest of G-1 with the user, run the G-2 replays, then apply the full gate.`

This assignment was resumed on 2026-12-27 and is suspended again below.

### Suspended Assignment 3

`Recovery Frame`: `2` `Recovery Reason`:
`T-5. A harmless metadata change to a file during a run stops it and discards answers already paid for. See the verification report.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`source a32baeb plus diff 37aada993431e29a, tests diff 986109133e77b04e, scope 3b46a2b06efc5746, spec 619bbb2b32cbe9d2, plan 4dc824601310e026, review 1efaaa02ad1a5b42`
`Next Action`:
`Reconcile the changed source. Verify T-5 with its reproducer and repeat the T-4 controls. Ask the user to raise the current.py limit to 14 for permanent T-4 and T-5 tests. Repeat the suite on both Python versions, the build and the wheel check. Settle the rest of G-1 with the user and make the G-2 token and spend comparison, then apply the full gate. The replays stay valid if extraction, assembly and projection do not change.`

This assignment was resumed and completed on 2026-12-27.
