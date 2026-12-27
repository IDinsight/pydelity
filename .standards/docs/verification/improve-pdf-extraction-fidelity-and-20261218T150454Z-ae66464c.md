<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`REVERIFY` `Status`: `IN_PROGRESS` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

**Result.** The full gate does not pass. T-2 and T-3 are corrected. T-1 is
corrected for numbers printed with a point but still
[publishes wrong values](#open-findings-and-dependencies) for numbers printed
with a decimal comma. T-4 is new: a folder whose device or file numbers changed
cannot resume. Both need a rule the design does not give, so the assessment
suspends for Architect.

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035. Spec `.standards/docs/specs/<cycle>.md`
  (`52554f42cf86f05b`). Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`).
  Tester style `tony.md` (`f30ccc199ae713e5`).
- Development plan `.standards/docs/development/<cycle>.md`
  (`16720ada0c085684`), `COMPLETE`, all 82 steps `DONE`, `AFTER_IMPLEMENTATION`.
  Implementation review `1efaaa02ad1a5b42`, [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012) to [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043) open, [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  resolved.
- Source: `tz6/evals` at `99e9e9b`, no uncommitted source change.
  `git diff 7f91f11 99e9e9b -- src/pydelity` hashes to `c6b9f2923d26b91d`, as
  Developer recorded. It changes only `projecting/support.py`,
  `pipeline/current.py` and `utils/pdf.py`. Results from `7f91f11` that do not
  depend on those three stay valid.
- Tests: 18 files under `tests/pydelity/` corrected or extended, not committed.
  `git diff HEAD -- tests` hashes to `8e24ca93cd49b80d`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch copy synced offline from `uv.lock`, PyMuPDF 2.1,
  pydantic-ai-slim 2.82.0, genai-prices 0.4.0.
- Limits kept: no live calls, spending, commits or recovery of obscured
  content by choice (see the slip under Execution Evidence). Source PDFs, saved
  runs and reports are unchanged. The repricing read token counts from one
  saved ledger and wrote nothing.
- Four assessment agents ran the catalogue checks with isolated stand-ins. The
  Tester reproduced every regression reported below on the current and the
  earlier source (`3bf3db2`).
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

"Suite" means the 695 tests under Execution Evidence. "Batch N" refers to the
catalogue table below.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection | Design evidence owned by Architect. Not tested again. |
| AC-003 | Suite, including the four cases that grant recovery; batch 4 | VERIFIED. Off by default, another PDF's digest is refused before any request, and a denial overrides a grant. |
| AC-004 | Suite | VERIFIED. Off notice in log and report. |
| AC-005 | `test_visibility.py`; batches 1 and 14 | VERIFIED. Concealed text and checkbox states reach neither the extractor nor its verifier. |
| AC-006 | `test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models` | VERIFIED on committed fixtures. The `handwritten` index 0 outcome is not repeated (G-1). |
| AC-007 | `test_replay.py` (6) | VERIFIED. |
| AC-008, AC-009 | Suite; batch 15 | VERIFIED offline. |
| AC-010, AC-011 | Suite; batches 7 and 8 | VERIFIED on committed fixtures. `handwritten` replay not repeated (G-2). |
| AC-012 to AC-017 | Suite; batches 7, 10, 14, 15 and 17 | VERIFIED on committed fixtures. `imnci` and `get_photo` replays not repeated (G-2). |
| AC-018, AC-020 | Batches 9 and 18; `test_a_correction_to_a_number_printed_with_decimals_is_kept_and_cites_the_cell`; number comparison | FAILED by T-1 for a decimal comma. Verified for a point. |
| AC-019, AC-021 | Suite; batches 9 and 18 | VERIFIED on committed fixtures (G-2 for `imnci` figures). |
| AC-022 | `uv lock --check --offline` | VERIFIED. |
| AC-023, AC-024 | Suite; wheel smoke check with all three providers | VERIFIED. |
| AC-025 | Batches 5 and 12; risk area 1 | VERIFIED. Seven kinds of ledger loss are flagged and stop a capped run. |
| AC-026 | Repricing by hand and through both pricing paths | VERIFIED. 14 rows agree, total USD 2.189201. |
| AC-027 | `test_budget.py`; risk area 1; batch 12 | VERIFIED, with one minor observation (O-1). |
| AC-028 | Suite; batches 5, 12 and 13; risk areas 2 and 3; folder checks | FAILED by T-4. Unchanged resumes send nothing in place, after a rename, and after a survey in page ranges. |
| AC-029 | Suite; batch 6 | FAILED by T-1 for a decimal comma: a correct answer is retried, and a correct verifier correction is rejected. |
| AC-030 | Suite; batches 7, 8, 11 and 16 | FAILED in part by T-1: a cited `3,0` lost its established support. |
| AC-031 | Suite; `git diff` of version constants | FAILED in part by T-1: the result depends on the decimal mark a language prints. A fillable PDF alone suffices again. No existing version value changed. |
| AC-032 | None in this pass | NOT RUN (G-2). |
| AC-033 | Suite, doctests, lint, types, build, wheel smoke check on 3.13 and 3.14 | Suite, doctests, lint and types VERIFIED on macOS for `99e9e9b`. Build and wheel results are from `7f91f11` and must be repeated on the corrected source. Windows and CI not run (G-3). |
| AC-034 | Earlier approved live runs | Historical evidence for older source and prompts. Reviewer to weigh. |
| AC-035 | None | PENDING Documenter: guides, examples and reference, including `docs/src/content/docs/guides/costs.md`, which still calls "Up to N requests" the most a step can send. |

### Corrective batches and catalogue entries

Each entry's original failure was attempted again on `7f91f11`, with nearby
variations. None reproduces. The entries that rest on the three changed modules
(batches 3, 9, 13, 16 and 18) were rechecked on `99e9e9b` by the suite alone.
Repeat their catalogue checks after the next correction.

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
| 13 Cleanup, reports and freshness | I-63, I-13, I-55, I-14, I-45 | Corrected; T-3 is corrected, T-4 comes from the same ownership check |
| 14 Fields, repeats and joins | I-15, I-41, I-57, I-83, I-86 | Corrected |
| 15 Pictures, captions and groups | I-21, I-16, I-81, I-61 | Corrected |
| 16 Wording and numeric safety | I-25, I-38, I-47, I-68, I-48 | Corrected; T-1 is a regression from the exact number reader, open for a decimal comma |
| 17 Schema, identity and order | I-27, I-29, I-58, I-85, I-53, I-78 | Corrected |
| 18 Coverage and conflicts | I-34, I-35, I-67, I-80 | Corrected |

Controls [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) hold. The older control scripts copy output folders,
which T-4 blocks, so those scripts ran with the file identity check replaced in
scratch. I-12 and every assigned entry ran on the source as it is.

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
| `pipeline/current.py` | Updated `test_api.py` current-output cases; `test_turning_the_survey_s_verifier_on_surveys_again_only_what_no_verifier_reviewed` for a new survey that keeps the pages | 12: default; `-ro`; `-nro`; another digest; no reuse; a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); a page-break review keeps the saved variants ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)); a withheld translation regains its plain version with the same wording; a run stopped after a survey that turns the pages ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)); a run that fails after a new language ([F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)); a copied folder loads the original's results (T-3) | +1 for [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001), approved by the user on 2026-12-18 (limit 6); +1 for [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005), approved on 2026-12-19 (limit 7); +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved on 2026-12-19 (limit 9); +1 for [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010), approved on 2026-12-19 (limit 10); +1 for [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011), approved on 2026-12-19 (limit 11); +1 for T-3, approved on 2026-12-26 (limit 12) |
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
| `projecting/support.py` | Existing coverage tests | 4: a corrected number printed with a zero after the point, and one printed with no zero before it (T-1); crossing answer quoted beside both states; a number cited from a cell of two numbers ([F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-003)) | NONE |
| `projecting/merging.py` | F-1 reproducer (matched record keys) | 1: an equal value from two windows keeps both supports | NONE |
| `pyproject.toml` | Existing provider tests on `gpt-6.2-astra` | 1: every step and verifier on `openai:gpt-6.3-astra` | NONE |
| `assembling/prompts.py` | Existing field and pack tests | 1: a checkbox and a radio button printed alike reach the proposer, projector and their verifiers with their own types | NONE |
| `assembling/evidence.py` | Joined-table picture test in `test_chains.py` | 3: a left-out picture keeps its status and reason in its cell; a link to a missing figure is broken; a figure two cells name is a conflict with no owner | NONE |
| `projecting/places.py` | Window cut tests | 1: a table and the picture in its row-spanning cell share one window under a tight limit | NONE |
| Other changed files, including `projecting/projection.py` | Existing suite; scripted old-output resume | 0 | NONE |

**This pass.** Four scenarios added as listed for T-1 (two rows of one
parameterized test), T-2 and T-3. Each fails on `7f91f11` and passes on
`99e9e9b`. `projecting/support.py` has one allocation left, kept for the decimal
comma. `pipeline/current.py` is at its limit of 12, so a permanent T-4 test needs
another user approval.

## Execution Evidence

### This pass (source `99e9e9b`, tests `8e24ca93cd49b80d`), 2026-12-26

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

### Open defects, owner Architect (`ARCHITECTURE`)

Both work on `3bf3db2` and fail on `99e9e9b`. Developer applied the design as
written. Each correction needs a rule the design does not state.

- **T-1 (major, partly corrected): a number printed with a decimal comma loses its
  evidence.** AC-018, AC-020, AC-029, AC-030, AC-031. A cell prints `3,0` and the
  projector gives 30. The verifier corrects it to 3.0, the correction is refused
  three times and **30 is published**. `10,0`, `0,0`, `10,0 kg` and `12,0 %` fail
  the same way on all three providers. A correct first answer is asked for three
  times and its cell is listed as uncited.
  - *Cause.* The design has numbers normalized, so `3.0` becomes `3`. The matcher
    restores dropped zeros only at a printed point. The design also says never to
    infer a locale, and Developer read that as excluding other decimal marks. The
    design does not say how a normalized number matches such a print.
  - *Same guarantee, failing on both versions.* `2,50`, `0,50`, `100,00` and
    `1.250,00`; spaces between thousands (`1 250`); digits of other scripts (`३`,
    `٣`). Decide whether the rule covers them or they become documented limits.
  - *Limit to respect.* `3,000` may mean 3 or 3000. Crediting 3 for it could hide a
    thousandfold error. It is refused today and accepted for 3000 with the comma
    listed as a gap, as `2,5` is for 2.5.
- **T-4 (major): an unchanged folder cannot resume once its device or file numbers
  change.** AC-028. This happens to the original folder on an external disk that
  is plugged in after another one, and to a folder restored from a backup or moved
  to another disk. `estimate` and `run` stop with "Cannot confirm that
  schema_proposed.json belongs to this PDF" and suggest `--overwrite`, which stops
  with "Cannot replace an unrecognized output." The only way on is a new folder,
  which pays for every request again. A run stopped after its first page fails the
  same way.
  - *Cause.* `_owned` in `pipeline/current.py` requires the live device, file number
    and creation time before reuse as well as before replacement. The design asks
    for "validated ownership records" and "exact" identities without defining them.
  - *Decision needed.* What proves that saved files are pydelity's own when their
    hashes and records all match but the physical numbers do not, for reuse and
    for replacement. The previous pass accepted refusing to overwrite a copy. It
    did not consider refusing to resume.
  - *Not established.* How often device numbers change on the user's disks. The
    internal disk kept its number throughout.

Save this as `tests/pydelity/projecting/test_repro.py` to reproduce both, then
remove it:

```python
import json
import os
import shutil

import pydelity


def test_decimal_comma(assemble_pdf, page_answer, page_item, table):
    schema = {
        "type": "object",
        "properties": {"low": {"type": "number"}},
        "additionalProperties": False,
    }
    with open("schema.json", "w") as file:
        json.dump(schema, file)
    supports = [{"pointer": "/low", "place": "u-p0000-001/r0/c0"}]
    wrong = {"value": {"low": 30, "$supports": supports}}
    right = {"value": {"low": 3.0, "$supports": supports}}
    problem = {"description": "Wrong amount.", "ref": None}
    assemble_pdf(
        [page_answer(page_item("table", table=table([["3,0"]], header_rows=0)))],
        mapping_answers=[{"before_first_heading": {"path": "", "reason": None},
                          "parts": [], "sections": []}],
        projection_answers={"before_first_heading": wrong},
        answer_verdicts={"projector": [
            {"corrected": right, "passed": False, "problems": [problem]}]},
        run={"schema": "schema.json",
             "advanced": {"projection": {"verify": True}}},
    )
    assert pydelity.load("out").domain.value == {"low": 3}


def test_restored_folder(canned_answers, mock_providers, pdf_path):
    name = "irs_form_1040a_1965_scan.pdf"
    mock = mock_providers(**canned_answers(name))
    pydelity.run(pdf_path(name), output_dir="out", pause=False)
    shutil.copytree("out", "backup")
    shutil.rmtree("out")
    os.rename("backup", "out")
    sent = len(mock.requests)
    pydelity.run(pdf_path(name), output_dir="out", pause=False)
    assert len(mock.requests) == sent
```

### Corrected in this pass

- **T-1 for a printed point.** Trailing zeros, a missing zero before the point and
  exponent spellings.
- **T-2.** A fillable PDF surveyed in page ranges.
- **T-3.** Copied, renamed and remounted folders load.

### Observations below the major threshold

- **O-1.** `estimate` raises `AssemblyError` when `pdf_facts.json` is missing or
  damaged in a finished folder, although `run` then completes with no request.
  `3bf3db2` gave an estimate.
- **O-2.** Running one step alone on a finished folder removes `report.html` and
  hides the run record until the next full run, which is free.
  `measure(overwrite=True)` does the same. Nothing stale is shown.
- **O-3.** A damaged survey is warned about twice in `run.json`. The I-76 message
  is misleading. An output folder that is a symlink is refused. A correction made
  only of a zero-width character still replaces a translation.

### Question for the Reviewer

- **Q-1 (I-60).** A joiner or its verifier can swap two cells inside one appended
  row with no issue raised. The design protects row membership, and
  `docs/src/content/docs/guides/assembly.md` leaves column alignment to the model. Treated as a
  documented limit.

### Evidence gaps

- **G-1. `handwritten` index 0 under recovery not repeated.** The 10 fixture tests
  the user allowed all pass. AC-006 also names the six phone numbers and the email
  on `handwritten`. Earlier evidence predates changes to `rendering.py` and
  `llm.py`. Repeating it needs the user's permission to recover content in that
  PDF, or Reviewer can weigh the approved live run.
- **G-2. Replays of the four local documents not repeated.** AC-032 and the
  document-specific parts of AC-010 to AC-019 need them on the final source. T-1
  still changes support and coverage, so they belong after its correction.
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

Frame 2 routes T-1 and T-4 to Architect. Frame 1 stays open and returns to the
independent implementation Reviewer only after the full Tester gate passes.

### Suspended Assignment 1

`Recovery Frame`: `2` `Recovery Reason`:
`T-1 to T-3. Printed decimals lose their evidence, fillable PDFs fail when the survey needs page ranges, and copied output folders load as empty. See the verification report.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`source 7f91f11, tests diff dc9d443b0ce84caa, scope 3b46a2b06efc5746, spec 52554f42cf86f05b, plan cd1b9f09c39ab03d, review 1efaaa02ad1a5b42`
`Next Action`:
`Reconcile the changed source. Verify T-1 to T-3 and add their regression scenarios within approved limits. Repeat the affected catalogue checks, the suite on both Python versions and the wheel check. Settle G-1 with the user, run the G-2 replays, then apply the full gate.`

This assignment was resumed on 2026-12-26 and is suspended again below.

### Suspended Assignment 2

`Recovery Frame`: `2` `Recovery Reason`:
`T-1 and T-4. The design does not say how a saved number matches one printed with a decimal comma, or what proves ownership once a folder's device or file numbers change. See the verification report.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`source 99e9e9b, tests diff 8e24ca93cd49b80d, scope 3b46a2b06efc5746, spec 52554f42cf86f05b, plan 16720ada0c085684, review 1efaaa02ad1a5b42`
`Next Action`:
`Reconcile the revised design and source. Verify T-1 for a decimal comma and T-4, using the last support.py allocation and asking before exceeding the current.py limit. Repeat the catalogue checks of batches 3, 9, 13, 16 and 18, the suite on both Python versions, the build and the wheel check. Settle the rest of G-1 with the user, run the G-2 replays, then apply the full gate.`
