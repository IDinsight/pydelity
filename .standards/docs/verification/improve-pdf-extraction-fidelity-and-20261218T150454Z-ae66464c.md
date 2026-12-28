<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`REVERIFY` `Status`: `COMPLETE` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

**Result.** The full gate passes. T-1 to T-5 are corrected and no major defect is open.
Every acceptance condition has evidence except AC-035, which waits for Documenter.
Windows and CI have not run on this source (G-3).

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035. Spec `.standards/docs/specs/<cycle>.md`
  (`619bbb2b32cbe9d2`). Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`).
  Tester style `tony.md` (`f30ccc199ae713e5`).
- Development plan `.standards/docs/development/<cycle>.md`
  (`2639336fc9c02554`), `COMPLETE`, all 82 steps `DONE`, `AFTER_IMPLEMENTATION`.
  Implementation review `1efaaa02ad1a5b42`, [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012) to [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043) open, [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  resolved.
- Source: `tz6/evals` at `a32baeb` plus uncommitted changes under `src/pydelity/`.
  `git diff HEAD -- src` hashes to `d76ae0043ed9795e`, as Developer recorded. Since
  the previous pass only `api.py`, `config/loading.py`, `costs/accounting.py`,
  `costs/ledger.py`, `pipeline/current.py`, `pipeline/runner.py` and `utils/files.py`
  changed.
- Tests: committed at `5500f10`, plus uncommitted cases in
  `tests/pydelity/projecting/test_projection.py` and two new tests in
  `tests/pydelity/test_api.py`. `git diff HEAD -- tests` hashes to
  `acd942e6763ff8c3`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch copy synced offline from `uv.lock`, PyMuPDF 2.1,
  pydantic-ai-slim 2.82.0, genai-prices 0.4.0.
- Limits kept: no live calls, spending or commits. Recovery ran only on page 1 of
  `data/handwritten.pdf`, as the user allowed on 2026-12-27.
  Source PDFs, saved runs and reports are unchanged. The replays read copies of
  the PDFs and the saved answers, and this report holds counts and IDs only.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

"Suite" means the 712 tests under Execution Evidence. "Batch N" refers to the
catalogue table below.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection | Design evidence owned by Architect. Not tested again. |
| AC-003 | Suite, including the four cases that grant recovery; batch 4 | VERIFIED. Off by default, another PDF's digest is refused before any request, and a denial overrides a grant. |
| AC-004 | Suite | VERIFIED. Off notice in log and report. |
| AC-005 | `test_visibility.py`; batches 1 and 14 | VERIFIED. Concealed text and checkbox states reach neither the extractor nor its verifier. |
| AC-006 | `test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models`; recovery check on `handwritten` index 0 | VERIFIED. The extractor and its verifier get the same supplement, byte for byte the one from the approved live run, where all six numbers and the emails were legible. In that run's saved results all six numbers reach the domain as read. |
| AC-007 | `test_replay.py` (6) | VERIFIED. |
| AC-008, AC-009 | Suite; batch 15 | VERIFIED offline. |
| AC-010, AC-011 | Suite; batches 7 and 8 | VERIFIED, also on `handwritten` index 1: the crossing answer reaches the domain once, from its two cells, without an option mark and beside both states. |
| AC-012, AC-013, AC-014, AC-015, AC-016, AC-017 | Suite; batches 7, 10, 14, 15 and 17 | VERIFIED, also on `imnci` indexes 55, 56 and 59 and `get_photo` index 6. See the replays under Execution Evidence. |
| AC-018, AC-020 | Suite; `test_a_correction_to_a_number_printed_with_decimals_is_kept_and_cites_the_cell`; number comparison; `handwritten` replay | VERIFIED. The 17 states in three `handwritten` rows give no false gap, and dropping one exposes that one. |
| AC-019, AC-021 | Suite; batches 9 and 18 | VERIFIED, also on `imnci`: all 60 description-only pictures count as represented, and dropping two exposes those two. |
| AC-022 | `uv lock --check --offline` | VERIFIED. |
| AC-023, AC-024 | Suite; wheel smoke check with all three providers | VERIFIED. |
| AC-025 | Batches 5 and 12; risk area 1; T-5 checks | VERIFIED. Harmless file changes no longer add paid requests, and every response has its ledger row. |
| AC-026 | Repricing by hand and through both pricing paths | VERIFIED. 14 rows agree, total USD 2.189201. |
| AC-027 | `test_budget.py`; risk area 1; batch 12; folder checks | VERIFIED. O-1 is corrected. |
| AC-028 | Suite, including the two new `test_run_continues_*` tests; batches 5, 12 and 13; risk areas 2 and 3; folder, crash and file-change checks | VERIFIED. T-4 and T-5 are corrected. Unchanged resumes send nothing, in place and after a copy, rename or restore. A killed run loses only answers in flight. |
| AC-029 | Suite; batch 6 | VERIFIED. A correct answer is accepted the first time and a correct verifier correction is kept. |
| AC-030 | Suite; batches 7, 8, 11 and 16 | VERIFIED. A cited `3,0` keeps its support. |
| AC-031 | Suite; `git diff` of version constants | VERIFIED. Point, comma, fullwidth and Arabic decimal marks give the same result. No existing version value changed. |
| AC-032 | Replays of the four local documents and estimates against the code before the cycle, with verification on and off | VERIFIED. See the replays and the token and spend table under Execution Evidence. |
| AC-033 | Suite, doctests, lint, types, build, wheel smoke check on 3.13 and 3.14 | VERIFIED on macOS for this source, on both Python versions. Windows and CI not run (G-3). |
| AC-034 | Earlier approved live runs | Historical evidence for older source and prompts. Reviewer to weigh. |
| AC-035 | None | PENDING Documenter: guides, examples and reference, including `docs/src/content/docs/guides/costs.md`, which still calls "Up to N requests" the most a step can send. |

### Corrective batches and catalogue entries

Each entry's original failure was attempted again on `7f91f11`, with nearby
variations. None reproduces. The previous pass rechecked batches 3, 9, 13, 16 and
18. This pass rechecked batches 5, 12 and 13, whose files changed, with the suite and
the folder, crash, cancellation and ledger checks, not entry by entry.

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
| 13 Cleanup, reports and freshness | I-63, I-13, I-55, I-14, I-45 | Corrected; T-3, T-4 and T-5 are corrected |
| 14 Fields, repeats and joins | I-15, I-41, I-57, I-83, I-86 | Corrected |
| 15 Pictures, captions and groups | I-21, I-16, I-81, I-61 | Corrected |
| 16 Wording and numeric safety | I-25, I-38, I-47, I-68, I-48 | Corrected; the T-1 regression is corrected too |
| 17 Schema, identity and order | I-27, I-29, I-58, I-85, I-53, I-78 | Corrected |
| 18 Coverage and conflicts | I-34, I-35, I-67, I-80 | Corrected |

Controls [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) held on `7f91f11` and hold in the suite.

### Three regression-risk areas

1. **Cost estimation and execution planning: no defect found.** With inputs
   priced and outputs free, each job's forecast was compared with the size of
   the request actually sent, on a six-page PDF with pages of very different
   lengths. Producer forecasts matched their own text and image requests to
   within 2% for extraction, breaks, wording and projection. This held on a
   fresh run and on resumes mixing fresh work with review-only wording batches
   and projection windows, one at a time and six at once. After each send the
   forecast fell by exactly that job's price and ended at zero. A cap USD 1
   below the plan sent nothing. Answers that cost more than forecast stopped the
   run after four of six requests. The ledger matched the billed usage, and the
   resume sent only the remaining two. **Gaps:** steps that attach the PDF
   (survey, outline, schema) were checked by job but not by size. Real provider
   cache behavior is not covered.
2. **Assembly and translation batching: no defect found.** Plain text,
   translation and plain versions of translations each sent a repeated text
   once, in order of first use. Missing batches were asked for and reviewed
   while saved batches got one review each. New text on one page sent only that
   text. Unchanged repeats sent nothing, also after turning reviews off and on.
   **Gap:** two different source texts with the same translation each get their
   own plain version. The key includes the source on purpose, so the cost is
   small.
3. **Outline and schema review matching: no defect found.** All four
   combinations of PDF and text for producer and reviewer completed, and
   repeats sent nothing whether or not the whole PDF was accepted again. The
   saved review matched only the same proposal with the same findings, in the
   form the reviewer saw. A changed proposal or finding matched nothing. After
   an unusable review, the resume asked only the reviewer. The path with a
   supplied schema gave the same results. **Gap:** changed proposals and
   findings were tested on the matching functions directly, since no public
   setting changes them alone.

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

**This pass.** Two scenarios added in `tests/pydelity/test_api.py`, both charged to
`pipeline/current.py`, now at its limit of 14:
`test_run_continues_from_a_copied_folder_without_new_requests` (T-4) and
`test_run_continues_when_only_the_times_and_permissions_of_its_files_change` (T-5). Both
fail on committed source `a32baeb`. The T-5 test also fails with "The configuration
changed during the call" when a scratch plugin brings back the comparison of times and
permissions. Each passed five times in a row on both Python versions.

## Execution Evidence

### This pass (source diff `d76ae0043ed9795e`, tests `acd942e6763ff8c3`), 2026-12-27

All runs were offline with loopback stand-ins. Probes ran in a scratch copy of the
tests.

- **Entry.** `node .standards/bin/check.mjs` passed.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -n 5 -p no:cacheprovider -m 'not costs-money' --disable-warnings`
  with nothing excluded: 712 passed on 3.13.9 and on 3.14.10, with the two new tests.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types:** `ruff check`, `ruff format --check`, `ty check` and
  `interrogate` (100%) pass, with the new tests.
- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline`
  and `twine check --strict` pass. The wheel smoke check passed 19 of 19 on both
  versions, with dependencies from PyPI.
- **T-5, harmless changes.** The macOS "last used" attribute, `chmod`, `touch` and a
  rewrite with the same bytes, each on 13 targets (PDF, settings, folders and saved
  files): 50 runs complete with the normal 8 requests and a repeat sends none. Two
  combinations do not apply to folders. The same holds on Anthropic, OpenAI and Google
  (9 runs).
- **T-5, many requests in flight.** On 24 pages with 8 in flight, an undisturbed run, a
  marked PDF, a simulated sync client that marks each new file after about 50 ms, and
  constant touching and reading of every file all send 25 requests and record 25 ledger
  rows.
- **Real changes still stop the run.** An appended byte, an edit and a byte-identical
  swap of 11 files: 33 of 33 stop at once. Edits, swaps and retargeted links behind a
  symbolic link stop too (15 checks with the harmless ones). An edit through a memory
  map while the CLI waits for the spending answer stops with exit code 2 and no request.
  Bytes that differ only during one read stop the run safely, and the next run gives the
  same domain.
- **Reports.** The PDF, a page image, the manifest, the domain, the schema or the HTML
  edited before or after the rename, or during the index save (18 cases): no stale
  report is published. Cancellation waits for the report writer, and nothing is written
  after the call returns. A rejected report whose deletion is blocked is gone after the
  next call.
- **T-4 controls.** Four kinds of copy or move, each of 17 files deleted and restored,
  and each missing or damaged: restored files cost nothing. A lost or damaged page,
  break or survey costs one request and any other file none. Edited schemas and reports
  and unknown files stay. A damaged `current.json` or `cost_state.json`, or a missing
  index, stops with an error and no request.
- **Killed runs.** The process was killed before and after each of 92 file
  replacements, then resumed in place and from a copy. All 184 resumes complete with
  the same domain and buy again only the answers in flight, at most two.
- **Ledger.** After a cut or missing `cost.jsonl`, `load` and `run` warn that the spend
  history is incomplete.
- **Recovery on `handwritten` index 0 (AC-006).** `pydelity.extract` on that page with
  verification, against loopback stand-ins. With recovery off, neither request holds a
  supplement and the page file says `off`. With it on, both requests hold the same clean
  page and the same supplement, SHA-256 prefix `babe28c7ff81`, equal to the hash saved by
  the approved live run. 18,051 pixels differ from the clean page, in the contacts table
  and the text item with the emails. In the live run's saved results the six numbers
  appear unchanged in `document.json` and `domain.json`. No text was shown or recorded,
  and the scratch output is deleted. The step from reading to domain was not rerun on
  this PDF. It rests on that run, the suite and the replays.
- **Tokens, caching and spend (AC-032).** `pydelity.estimate` on the four local PDFs in
  new folders, with sockets blocked, pauses off and recovery off, on the code before
  the cycle (`66d4bf6`) and on this source. `handwritten_indic` used
  `openai:gpt-6.3-astra` and the others `anthropic:claude-opus-5-5`. Nothing was written.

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
- **Time.** See O-7.
- **Setup notes.** The Python 3.14 environment, `uv` and the wheel check ran outside the
  command sandbox, which blocks the uv cache lock and certificate checks. The first
  wheel attempt inside it failed on certificates only.

### Previous pass (source diff `37aada993431e29a`, tests `986109133e77b04e`), 2026-12-27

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

### Previous pass (source `7f91f11`, tests `dc9d443b0ce84caa`), 2026-12-26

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
- **T-5.** New times, permissions or attributes on a run's files no longer stop it.
  The previous reproducer passes, and the drafted test covers the same change.
- **O-1.** `estimate` works when `pdf_facts.json` is missing or damaged.

### Observations below the major threshold

- **O-2.** Running one step alone on a finished folder removes `report.html` and
  hides the run record until the next full run, which is free.
  `measure(overwrite=True)` does the same. Nothing stale is shown.
- **O-3.** A damaged survey is warned about twice in `run.json`. The I-76 message
  is misleading. An output folder that is a symlink is refused. A correction made
  only of a zero-width character still replaces a translation.

- **O-4.** Amounts with three decimals ending in zero lose support by design, such as
  `2.500` for 2.5. A correct verifier correction is then refused and the wrong value
  stays. The user approved this limit in the design. Documenter should state it.
- **O-5.** A folder written before this change stops `load`, `run` and overwrite with
  "Cannot validate .../current.json", without suggesting a new folder. No
  compatibility is wanted.
- **O-6.** An unchanged repeat of the 94-page `imnci` takes about 85 seconds and `load`
  about 20. `99e9e9b` took 80 and 18. `3bf3db2` took 27 and 0.5. Timed once, with
  three runs at the same time. The design names slower inspection of large documents
  as a risk to measure, without a limit.
- **O-7.** The file checks during a call make long documents slower, and the cost grows
  with the square of the page count, because every request and write hashes every file
  again. Results, requests and saved answers are unaffected. Same load, stand-in
  provider without delay, against committed source `a32baeb`:

  | Document | This source (s) | `a32baeb` (s) |
  | --- | --- | --- |
  | 30 pages, detailed images | 44.7 | 34.3 |
  | 60 pages, detailed images | 103.5 | 69.3 |
  | 100 pages, detailed images | 251.3 | 141.8 |
  | 100 pages again, nothing to do | 37.1 | 28.4 |
  | 100 blank pages | 91.4 | 57.6 |
  | 50 blank pages, 52 MB PDF | 78.1 | 29.8 |

  At 100 detailed pages the checks take 124 s and hash 70.8 GB. 120 pages did not finish
  in 280 s, against 144 s. Each figure was timed once. The design sets no limit. Reviewer
  may weigh it.
- **O-8.** A hard link added to an input during a call changes its link count and stops
  the run. Seen in the code, not tried.

### Question for the Reviewer

- **Q-1 (I-60).** A joiner or its verifier can swap two cells inside one appended
  row with no issue raised. The design protects row membership, and
  `docs/src/content/docs/guides/assembly.md` leaves column alignment to the model. Treated as a
  documented limit.

### Evidence gaps

- **G-1.** Closed by the recovery check above, which the user allowed on 2026-12-27.
- **G-2.** Closed by the token and spend table above.
- **G-3. No Windows or CI run on this source.** CI runs on pull requests to
  `main`.

### Maintenance follow-ups for Developer after testing

These are not defects. `artifacts/post_testing_refactors.md`
(`2064b9490eb38745`) holds the detail. Consider them after the full gate passes.

1. Carry each known job and its price together through `_Grant._plan` in
   `costs/budget.py`.
2. Share the grouping of missing texts and the scheduling of saved reviews in
   `assembling/wording.py`.
3. Share review matching between `_matching_review` in `assembling/assembly.py`
   and in `proposing/domain_schema.py`.

## Resume or Handoff

The full Tester gate passes. Frame 1 closes and the workflow returns to the independent
Reviewer, review kind `IMPLEMENTATION`, to reassess [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012) to [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043) and the 27
additional cases.

For the Reviewer:

- Q-1 (column alignment in joined rows), O-7 (slower long documents) and AC-034 (live
  runs on older source and prompts) need a judgment.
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
