<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`REVERIFY` `Status`: `COMPLETE` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

Full reverification after Developer corrected the two schema errors for runs with a page
selection ([F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045), DEV-025), in recovery frame 2. The baseline is
`c869c91`, which passed the last full verification. **The correction holds and no major
defect is open.** With pages selected, both errors now say that a new proposal needs all pages,
and how to clear the selection, before they name the command. Following them replaces the
file without paying twice. One new test with two cases covers this. The full Tester gate
passes. AC-034 and AC-035 stay with later roles.

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035. Spec `.standards/docs/specs/<cycle>.md`
  (`aa5ba83f3892c6d4`). Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`).
  Tester style `tony.md` (`f30ccc199ae713e5`).
- Development plan `.standards/docs/development/<cycle>.md` (`0d0c0ef45f665a14`),
  `COMPLETE`, `AFTER_IMPLEMENTATION`, DEV-001 to DEV-095 done. Implementation review
  `02a70d0e40c173d7`, blocked on [F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045) only. Final review `0e866d1e3c501140`.
  Documentation record `9f25ebffedf4e46a`.
- Source: commit `bd4bad7` on `tz6/evals`, clean at entry. `git diff 47be500 HEAD -- src`
  hashes to `44016f359b11930d`, as Developer recorded. It changes one file,
  `proposing/domain_schema.py` (`2c314d898b94160b`). `src` is the same on `c869c91` and
  `47be500`.
- Comparing the syntax trees shows a new `_overwrite_warning`, changes in `_unusable` and
  `resolve_schema_source` that only build the message, and two removed constants. `scripts`,
  `pyproject.toml`, `uv.lock` and every version constant are unchanged.
- Tests: `git diff 5500f10 -- tests` hashes to `edbce8aea301e73c`. It was
  `c9d5b2a42bf7f64c` at entry. This pass changes `test_cli.py` and
  `proposing/test_domain_schema.py` under `tests/pydelity/`, not committed.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment made from the lock file.
- Limits kept: no live calls, spending, recovery or commits. The 10 fixture tests that
  grant recovery were not run in this pass. Source PDFs, saved runs and reports are
  unchanged. This report holds counts and IDs only.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

"Suite" means the 718 tests under Execution Evidence. "Recovery tests" means the 10
fixture tests that passed on `481c79e`, reused here for the reason given there. "Same as
the baseline" means that `dac60c2` and `1d5432b` gave the same result in an earlier pass. "Batch N" refers
to the catalogue table below. Replays and live checks of earlier passes stay valid because
those two sources send the same requests and write the same files. Since then three things
have changed: instructions to the surveyor, extractor, projector and their verifiers, the way
coverage credits a boolean that has no attribution of its own, and the restart and schema
messages. The messages change no request, saved file or decision.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection | Design evidence owned by Architect. Not tested again. |
| AC-003 | Suite; batch 4; four recovery tests (reused) | VERIFIED. Off by default, another PDF's digest is refused with nothing sent or changed, and a denial overrides a grant. |
| AC-004 | Suite | VERIFIED. Off notice in log and report. |
| AC-005 | `test_visibility.py`; batches 1 and 14 | VERIFIED. Concealed text and checkbox states reach neither the extractor nor its verifier. |
| AC-006 | `test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models` (reused); recovery check on `handwritten` index 0 | VERIFIED. The extractor and its verifier get the same supplement. The `handwritten` check of 2026-12-27 still holds, because the code that finds, draws and sends recovered content has not changed. |
| AC-007 | `test_replay.py` (6, reused) | VERIFIED. `extracting/replay.py` is unchanged. |
| AC-008, AC-009 | Suite; batch 15 | VERIFIED offline. |
| AC-010, AC-011 | Suite; batches 7 and 8 | VERIFIED, also on `handwritten` index 1: the crossing answer reaches the domain once, from its two cells, without an option mark and beside both states. |
| AC-012, AC-013, AC-014, AC-015, AC-016 | Suite; batches 7, 10, 14, 15 and 17; form, table and chart page on three providers | VERIFIED offline, also on `imnci` indexes 55, 56 and 59 and `get_photo` index 6 in the replays on `1d5432b` and earlier, which stay valid. |
| AC-017 | Suite; batches 10 and 17; rejected and replaced schema edits, below | VERIFIED. A rejected edit keeps its bytes, and the error says to copy it before it names the command that replaces it. With pages selected it also says that a new proposal needs all pages ([F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045) corrected; final review [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-004) corrected). |
| AC-018, AC-020 | Suite; `test_a_correction_to_a_number_printed_with_decimals_is_kept_and_cites_the_cell`; `test_a_mark_whose_value_lost_a_conflict_is_listed_and_supports_no_other_value`; mark forms and conflicts on three providers; 27,000 random documents; six saved runs | VERIFIED. An answer that follows the mark rule is accepted for every way of printing a mark that was tried. A state that lost a merge conflict is listed as a gap, and no other value gets its mark. The six saved runs give the same values, support and gaps as on `036c971`. |
| AC-019, AC-021 | Suite; batches 9 and 18 | VERIFIED, also on `imnci`: all 60 description-only pictures count as represented, and dropping two exposes those two. |
| AC-022 | `uv lock --check --offline` | VERIFIED. |
| AC-023, AC-024 | Suite; wheel smoke check with all three providers | VERIFIED. |
| AC-025 | Suite; stops at each projected total; killed surveys | VERIFIED. Every response has its ledger row, also after stops. When a kill leaves a charge unknown, the next run sends nothing under `max_cost`. See O-9 and O-12 for answers charged again. |
| AC-026 | Repricing by hand and through both pricing paths, on `64167c2` | VERIFIED. 14 rows agree, total USD 2.189201. The prices and the pricing code are unchanged. |
| AC-027 | `test_budget.py`; three tests in `test_context_window.py`; stops under `max_cost`, below | VERIFIED. A stop now says that `--yes` accepts the full plan and spending over the limit, and how to turn `overwrite` off first (final review [F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-003) corrected). [F-044](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-044) stays corrected: only two error texts changed in `costs/`, and requests and prices are the same as on `62a1478`. The advice before a schema refresh no longer leads to a purchase that cannot replace the file ([F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045) corrected). See O-11. |
| AC-028 | Suite, including the two `test_run_continues_*` tests; schema refresh with a page selection, below; resumes after a stop, a pause and a page selection, below; earlier folder, between-call and 239 killed-run checks | VERIFIED. Following the advice resumes without a second survey, and a finished folder sends nothing. Unchanged resumes send nothing, in place and from a copy, also after one damaged file or missing proof at a time (470 cases on an earlier source, whose reuse code is unchanged). A killed run loses answers in flight, and a survey in page ranges loses all of its own (O-12), which the design allows. |
| AC-029 | Suite; batch 6; mark forms as a first answer and as a correction | VERIFIED. A verifier's correction of two swapped states is kept at the first try for all 15 mark forms. See O-16. |
| AC-030 | Suite; batches 7, 8, 11 and 16 | VERIFIED. A cited `3,0` keeps its support. |
| AC-031 | Suite; `git diff` of version constants; 108,490 marks checked against the wording | VERIFIED. No version value changed. Point, comma, fullwidth and Arabic decimal marks give the same result, and the mark rule names no document, language or provider. See O-16. |
| AC-032 | Estimates of the four local documents with verification on and off | VERIFIED on `c869c91`, whose planning code is unchanged. The same requests and costs as on `62a1478`, so the table of 2026-12-27 against the code before the cycle still applies. |
| AC-033 | Suite, doctests, lint, types, build, wheel smoke check on 3.13 and 3.14 | VERIFIED on macOS for this source, on both Python versions. Windows and CI not run (G-3). |
| AC-034 | Earlier approved live runs | Historical evidence for older source and prompts. No live run has used the new wording. Reviewer to weigh. |
| AC-035 | Quoted messages compared with the program | PENDING Documenter. The guides were finished for the old messages. Three quotations and two statements are now out of date, see Open Findings and Dependencies. |

### Corrective batches and catalogue entries

Each entry's original failure was attempted again on `7f91f11`, with nearby
variations. None reproduces. Later passes rechecked the batches whose files changed.
In this pass the suite covers all batches. The random documents on `62a1478` cover batches 9
and 18, whose file has not changed since. The design no longer covers files changed during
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

### Schema errors with a page selection (DEV-025)

The guarantee under test: advice given before spending must describe a run that can do what it
promises, whatever the effective settings are. [F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045) broke it, because a page selection stops
an `overwrite` run before the proposal. Other settings that could do the same were looked for:
`document_only` never reads the file, `schema_only` still reaches the proposal, and the message
turns the pause off itself. **No defect found.**

| Check | What was tried | Result |
| --- | --- | --- |
| Both errors in the CLI | Five kinds of broken edit and a file of unknown origin, ten ways to select pages or none (both flags, YAML, JSON, a flag over YAML, a full range, `null`), five option sets | All 300 stop with exit 2 before any request and leave the file as it was. With pages selected the order is copy, risk, all pages, how to clear, command. Without a selection there is no page text. No schema text is shown. |
| Both errors in Python | Eight functions with YAML, a mapping, a `Config` and a keyword | All 128 rejections agree with the effective setting. `pages=None` clears each source. |
| The advice followed | Selection cleared from YAML or the flag, then `overwrite` | 8 requests, one survey and both pages, like a control that never had a selection. The new proposal and the domain values are the same, and the copy is intact. |
| The advice ignored | Selection kept with `overwrite` | 2 requests, the file and the error stay, and the later full run asks 8 more. So the warning is true. |
| A full range, `1-2`, with `overwrite` | The same command | 8 requests, and the file is replaced |
| The other ways out, with page 1 still selected | Repair, delete, select a schema, use another folder | Nothing is paid twice. Repair asks the mapper and projector only. |
| Neighboring errors | A broken supplied schema, a page past the end | No advice to overwrite in either |
| Three providers, with verifiers and a French translation | The error, then the full refresh | 20 requests each, like the first run, and the same proposal |

On `47be500` 15 of these 18 probe tests fail, all on the missing page text. The three that pass do
not depend on it.

### Restart and schema messages (DEV-018 and DEV-025)

This is the assessment on `c869c91`. The runner, budget and CLI messages have not changed
since, and without a page selection the schema errors have the same text.

The guarantee under test: a user who does exactly what a message says does not pay again for
finished work and does not lose an edit without being told first. Each message was read from a
real run, then followed. The same probes ran on `0c8cf6f` and `c869c91`: 144 checks, all pass
on `c869c91`, and 69 fail on `0c8cf6f`. All 69 are about the text. Requests, charges, exit codes
and files are the same on both. **No defect found.**

| Situation | What was followed | Result |
| --- | --- | --- |
| Stop under `max_cost`, `overwrite: true` in YAML, new folder | `--yes` with the file unchanged, and `overwrite: false` | The first asks 8 requests with a second survey, as the message warns. The second asks 7 without it. |
| The same stop in a finished folder, before and after the survey | `overwrite` off | Nothing is sent and the domain values are the same |
| Declined, or no terminal | The message alone | Nothing is sent. It says what `--yes` accepts and does not promise that answers are reused. |
| Pause with `overwrite` from the flag, JSON or YAML | Flag left out, or the file set to false | Two page requests and no survey. Left on, the survey runs again, as warned. |
| Missing page files with `overwrite` on | `overwrite` off and no page selection | One page request, no survey, and the document is completed. The warning in `run.json` and `report.html` is the same. |
| Six single-step functions and `arun` with `overwrite` | `overwrite=False` in Python | It beats a file, a mapping and a `Config`. With `overwrite` on, every step starts at the survey, so the text is true for them too. |
| Rejected edit: broken JSON, `allOf`, a list, UTF-16, a repeated key | Repair, delete, or copy and overwrite, from the CLI and five Python functions | Nothing is sent and the bytes stay. Repair asks only the mapper again, deleting is free, and the copy survives the overwrite. The CLI shows no schema text. |
| Edit before and after a new proposal is written | A pause, a refused proposal, a later step that fails | The edit survives the first two and is replaced in the third, as the text says |
| `schema_proposed.json` of unknown origin | Select a copy, or overwrite | Blocked with nothing sent. The copy is used and kept, and overwrite replaces the file. |

### Final prompt pass (DEV-092 to DEV-095)

This is the assessment on `62a1478`. The files it covers have not changed since.

The guarantee under test: the instructions ask for nothing the code refuses, no earlier rule
is lost, and a mark counts for a value only when that value comes from it.

| Step | What could go wrong | Check | Result |
| --- | --- | --- | --- |
| All | Answer forms, versions or other agents' requests change | 3,983 requests of 437 tests recorded on `036c971` and `62a1478` | Only the instructions of the surveyor, extractor, projector and their verifiers differ, plus the wording their reviewers repeat. Bodies, counts and all other agents are the same on all three providers. |
| DEV-092 fields and units | A blank signature or a second field on a line is dropped, or a unit is lost | One synthetic page through every step on three providers | Both fields, the blank signature and the unit reach the proposer, the projector and its verifier. |
| DEV-093 aligned rows | Wrapped text or a list in a cell is split or refused | The same page | Kept in one cell and quoted without a problem. |
| DEV-094 panels and headings | Panel text is lost, or a caption is taken for a heading | The same page; existing caption, title and symbol tests | Both panels' legends and axis values reach the later models. |
| DEV-095 marks | The attribution the wording asks for is refused | 15 ways to print a mark in a cell, a text item and a list entry, as a first answer and as a correction of two swapped states; three separate list markers | All accepted at the first try, and a repeat is free. T-6 is corrected. |
| DEV-095 wording | The wording and the check disagree for another symbol | 7,775 Unicode symbols in 108,490 combinations, run through the code's own check | They agree, apart from 17 rare characters (O-16). |
| DEV-016 coverage | A boolean with no attribution borrows a mark that belongs to another value, and hides a gap | Conflicts between two pages where the other value has an attribution, a copy, a quote, the same string or a field state, on three providers with review off and on | All 30 list the lost mark in the coverage file, the issues and the HTML report. All 30 fail on `d026e97`. |
| DEV-016 coverage | A mark that does support a value loses its credit | 27,000 random documents against rules written separately from the code; six saved runs; saved states removed one at a time | No difference from the rules. `d026e97` gives 297 of 3,000 documents credit the rules do not allow, and hides a gap in 22. The saved runs are unchanged. |
| All | An earlier rule is lost or two rules conflict | Old and new wording compared rule by rule | No lost rule and no conflict. O-15 is settled. See O-14. |

These checks show that the pipeline can carry such answers. They do not show that a model
will read a page this way. That needs a live run, which was not allowed here.

The private runs were made with the old wording, so they show the problem and not the cure
(counts only):

- `get_photo` index 6 gave 3 blank text fields in one run, and 3 text fields and 2 blank
  signatures in the other. Index 7 gave 8 blank text fields in both.
- `imnci` index 86 gave 0 and 9 fields. Index 85 gave a table in one run and 3 fields in
  the other.
- `handwritten_ro` gave 36 cells with marks beside other text in one run and none in the
  other.
- Every checkbox mark beside words in these runs is one symbol, and no saved projection
  answer has a refused attribution. So T-6 never showed in them.
- `handwritten_ro` was not merged again in this pass. It holds two recovered folders, and
  reading those needs recovery permission.

### Second maintenance pass (DEV-086 to DEV-091)

Each step replaced copies of the same logic with one function. The guarantee under test:
every caller gets the result its own copy gave, for every input it can meet. Differences
between the old copies are where that could fail, so those were tried first. **No defect
found.**

| Step | What could have changed | Check | Result |
| --- | --- | --- | --- |
| DEV-086 schema messages | Instructions missing or repeated, order of the text and the answer, PDF or text form taken from the wrong agent | 24 cases: three providers, PDF or text for producer and reviewer, proposed or supplied schema, each repeated and then run without the review's proof | Instructions once per request. Repeats send nothing. Without the proof only the reviewer is asked. All 837 requests are the same as the baseline. |
| DEV-087 review summary | A missing review, a correction that could not be read, or correction details lost in one of five callers | 9,000 summaries compared directly, and reports compared | Same as the baseline |
| DEV-088 saved survey reader | A survey of another PDF, a changed file or other recovery permission accepted | The reader called directly on changed, deleted, unowned and mistyped files, with matching permission and without | 296 rows, same as the baseline. A page file under other permission is refused. |
| DEV-089 check failures | Unknown IDs, texts no unit uses, first unit, order, step label | 6,000 random batches against an independent statement of the rules | Same on both sources and as the rules say |
| DEV-090 saved chains and outlines | File order, quiet mode, warnings, versions, window bounds that do not fit | The reader called directly on each kind of damage, quiet and not. File order by reading only | Same as the baseline |
| DEV-091 generator | A forward reference left as text, a missing name hidden, broken links | 21 pages on 3.13 and 3.14 | No `ForwardRef`, 355 links and none broken, the same pages on both versions. On 3.13 only `page-json.md` differs from before. An unknown name stops the script before it writes. |

### Survey spending after the correction of [F-044](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-044)

The guarantee under test: at every send, the forecast holds each request still to come
once, at its current price, and nothing else. [F-044](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-044) broke it for reviews of a replaced
answer. Nearby ways to break it were tried too: other ranges' reviews dropped, planned
ranges taken for new cuts, prices left stale after a longer answer or a correction, and a
later cut the plan did not mention. **No defect found.**

| Check | `1c5d945` | `481c79e` |
| --- | --- | --- |
| Six review layouts on three providers, smallest limit that finishes | Equal to the work done in all 18 | Too high wherever reviews were replaced, up to 0.52 USD |
| 320 random saved surveys, then new settings | All pass | 19 of 120 fail |
| 360 random saved surveys with one or two lost proofs, 0 to 2 retries | All pass | 43 of 100 fail (earlier version of the check) |
| Planned against reserved price, 513 sends in 60 random surveys | Plan 0.3% to 1.4% higher, never lower | Not comparable, most runs stop |
| A correction that forces a later cut | Completes | Refused as outside the confirmed plan |
| 94 one-page ranges, a correction on every review | Completes in 36 s | Refused |

Also checked: lost uploads before each of four requests on three providers, a stop at each
projected total followed by a resume, six folders in one event loop, cancellation at four
points, and the command line with a limit that is enough and one that is not.

### Three regression-risk areas

This is the assessment on `481c79e`. The survey part of area 1 is replaced by the section
above. DEV-086, DEV-089 and DEV-090 have since changed shared code in areas 2 and 3, and
the maintenance table covers that.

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
| `proposing/domain_schema.py` | Existing schema-source tests | 5, at the limit: a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); both also charged to `current.py`; a `schema_proposed.json` that no saved run wrote stops the run and is kept; a rejected edit with pages selected in a config file, and a file of unknown origin with `-p` (two rows, [F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045)) | NONE |
| `cli.py` | Existing option tests | 3: default notice; `-ro`; `-nro` | NONE |
| `api.py` | Existing API tests | 2: async grant and denial; non-boolean refusal | NONE |
| `config/schemas.py` | Existing config tests | 2: another digest; own digest with `-nro` | NONE |
| `pipeline/runner.py` | Existing run tests | 9: notice log line; separate reuse; a language change stopped by `max_cost` ([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002)); a pause after translation with a supplied schema hides the saved notes ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)); the same pause with nothing changed keeps them ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) control); new translation instructions at the assembly pause hide the held translation ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)); a withheld translation regains its plain version with the same wording; a saved page break hidden when only the survey's continuation notes change ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)); a run that fails after a new language ([F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)) | +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved by the user on 2026-12-19 (limit 7); +1 for [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010), approved on 2026-12-19 (limit 8); +1 for [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011), approved on 2026-12-19 (limit 9) |
| `surveying/facts.py` | Existing facts refresh and recovered-folder tests, which run the folder-aware suspension call | 0 | NONE |
| `report/html.py` | Existing report tests | 1: notice in report | NONE |
| `assembling/assembly.py` | Existing assembly and translation tests | 2: a new language chosen at the assembly pause keeps no earlier translation ([F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007)); a page-break review keeps the saved variants ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)) | NONE |
| `translating/translation.py` | Existing translation tests | 4: new translation instructions at the assembly pause ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)); the same instructions keep the held translation (control); a withheld translation regains its plain version with the same wording; new wording gets no plain version | NONE |
| `extracting/overlays.py` | Marked-copy checks in `test_extraction.py` | 4: wide-page alignment; malformed or shared refs; separate sheets; turned target page | NONE |
| `costs/budget.py` | Existing budget tests | 5, at the limit: pages with very different prices sent one at a time, where the forecast keeps the price of the page still to come; the four survey scenarios below | NONE |
| `surveying/survey.py` | Existing page-range tests in `test_context_window.py` | 4: replaced reviews with enough room; the same one cent short; saved one-page ranges asked again; long notes that raise later prices | NONE |
| `providers/ledger_model.py` | Existing request tests | 4: the same four scenarios | NONE |
| `costs/pricing.py` | Existing pricing cases | 3: short tier; long tier; Astra run | NONE |
| `extracting/replay.py` | None before | 6: text under a separate box; scan under later text; text in a turned clip over a scan (F-5 reproducer); turned page; annotations kept and off-crop content left out; content no longer held gives none | +1 for the F-5 reproducer, approved by the user on 2026-12-18 (limit 6) |
| `extracting/extraction.py` | Existing extraction tests | 3: authorized supplement to both requests; same PDF without permission; turned target page | NONE |
| `extracting/llm.py` | Existing request tests | 2: authorized supplement; without permission | NONE |
| `extracting/rendering.py` | Existing rendering tests | 2: authorized supplement; without permission | NONE |
| `extracting/readings.py` | None before | 4 (two are rows of one parameterized test): valid crossing with a recurring cell; one-cell reading sent back; text not in the cell sent back; overlapping readings both dropped | NONE |
| `assembling/chains.py` | Existing chain tests | 1: reading across a page join | NONE |
| `projecting/support.py` | Existing coverage tests | 9, at the limit: a corrected number printed with a zero after the point, one with no zero before it, and one with a decimal comma (T-1); crossing answer quoted beside both states; a number cited from a cell of two numbers ([F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-003)); a mark whose value lost a conflict, owned by an attribution, a field state, a quote or the same string (four rows) | +4 for the DEV-016 coverage correction, approved by the user on 2026-12-29 (limit 9) |
| `projecting/merging.py` | F-1 reproducer (matched record keys) | 1: an equal value from two windows keeps both supports | NONE |
| `pyproject.toml` | Existing provider tests on `gpt-6.2-astra` | 1: every step and verifier on `openai:gpt-6.3-astra` | NONE |
| `assembling/prompts.py` | Existing field and pack tests | 1: a checkbox and a radio button printed alike reach the proposer, projector and their verifiers with their own types | NONE |
| `assembling/evidence.py` | Joined-table picture test in `test_chains.py` | 3: a left-out picture keeps its status and reason in its cell; a link to a missing figure is broken; a figure two cells name is a conflict with no owner | NONE |
| `projecting/places.py` | Window cut tests | 1: a table and the picture in its row-spanning cell share one window under a tight limit | NONE |
| `proposing/llm.py` | Existing instruction and long-document tests | 1: the user's instructions appear once in the proposer's and the reviewer's request, and the answer comes after the document | NONE |
| `assembling/schemas.py` | Existing review tests of each step | 1: a correction that cannot be read keeps its problem and reason in `domain.json` | NONE |
| `assembling/wording.py` | Existing missing-text test | 1: a plain version for an unknown ID is listed on its batch, without a page or item | NONE |
| `assembling/replay.py` | Existing rerun tests | 1: a damaged joined text and a damaged outline are each warned about once | NONE |
| `surveying/prompts.py` | Existing survey request tests | 0 | NONE |
| `extracting/prompts.py` | Existing prompt tests in `test_extraction.py` (section titles, captions, kinds, symbols) | 0 | NONE |
| `projecting/prompts.py` | Existing projection and coverage tests | 0. The one held for T-6 is not needed, because a test there would only repeat the wording | NONE |
| `scripts/generate_reference_docs.py` | CI compares the generated pages with the committed ones | 0 | NONE |
| Other changed files, including `projecting/projection.py` | Existing suite; scripted old-output resume | 0 | NONE |

**This pass.** Two new scenarios for `proposing/domain_schema.py` (5 of 5), as two rows of
`test_a_schema_error_with_pages_selected_says_a_new_proposal_needs_all_pages` in `test_cli.py`:

- **Why they were needed.** No test combined a schema error with a page selection, so the 716
  tests passed with [F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045) open.
- **What they check.** The order of the advice, that nothing is sent and the file is kept, and
  that following the advice surveys once, extracts both pages and replaces the file.
- **They can fail.** Both rows fail on `47be500` and pass on `bd4bad7`.

`test_a_proposed_schema_of_unknown_origin_stops_the_run_and_is_left_as_it_is` now also checks
that there is no page advice without a selection. That uses no allocation.

**Previous pass, on `c869c91`.** One new scenario, for `proposing/domain_schema.py`, and stronger
assertions in five existing scenarios, which use no allocation:

- New: `test_a_proposed_schema_of_unknown_origin_stops_the_run_and_is_left_as_it_is`. No test
  covered this error, which names a command that replaces the file.
- Stop over `max_cost` with `overwrite` on:
  `test_earlier_spend_counts_and_a_disallowed_run_stops_resumably`.
- Stop with no terminal: `test_over_max_cost_without_a_terminal_or_yes_stops`.
- Pause with `overwrite` on:
  `test_an_overwrite_with_the_pause_on_keeps_an_edit_for_the_next_run_to_map`.
- Rejected edit, in the CLI and in Python:
  `test_overwrite_with_no_pause_replaces_a_proposed_schema_that_is_not_json` and
  `test_a_proposed_schema_that_is_not_json_stops_the_run_and_is_left_as_it_is`.

All six fail on the source of `0c8cf6f` and pass on `c869c91`. The missing-pages warning with
`overwrite` on has no permanent test. It needs a new `pipeline/runner.py` scenario, and that
file is at its limit of 9. The probes above cover it, so the gate does not depend on it. One
more scenario would close it if the user wants one.

**Earlier pass, on `62a1478`.** Four scenarios in one test with four rows, for `projecting/support.py`:
`test_a_mark_whose_value_lost_a_conflict_is_listed_and_supports_no_other_value`.

- **Why it was needed.** No existing test noticed when the DEV-016 correction was undone. The
  711 tests of the entry suite pass on `d026e97`, and the 69 projection and report tests pass
  with each of seven planted faults.
- **What it checks.** Two pages disagree about a value that owns a mark. The mark of the value
  that lost must stay a gap and must not count for a boolean beside it. The rows are the ways
  another value can own the mark: an attribution, a checkbox field's state, a quote and the
  same string.
- **It can fail.** All four rows fail on `d026e97`, and five of the seven planted faults make
  at least one row fail. The other two mainly take valid credit away and so show a gap that is
  not there. Only the random documents catch those.

**Earlier pass, on `1d5432b`.** Four scenarios in four tests, all of which pass on `dac60c2` too,
since the behavior is not new:

- `test_the_proposal_s_reviewer_gets_the_instructions_once_and_the_answer_last`
- `test_the_reason_a_correction_could_not_be_read_is_in_the_domain_record`
- `test_a_plain_version_answer_for_an_unknown_text_is_listed_without_a_page`
- `test_a_damaged_joined_text_and_outline_are_each_warned_about_once`

Each was added because a planted fault passed the existing tests, and each fails with that
fault. `pipeline/current.py` stays at its limit of 14 and `pipeline/runner.py` at 9.

## Execution Evidence

### This pass (source `bd4bad7`, tests `edbce8aea301e73c`), 2026-12-30

All runs were offline with loopback stand-ins, from the repository root or on scratch copies of
`47be500` and `bd4bad7`. macOS Darwin 27.2.0.

- **Entry.** `node .standards/bin/check.mjs` passed.
- **Suite.** The command of the previous pass, with the same guard and without the 10 recovery
  tests: 718 passed on 3.13.9. On 3.14.10 it ran against the files of the built wheel: 717
  passed and 1 failed. The failure was a setup mistake.
  `test_import_reads_no_settings_opens_no_connection_and_prints_nothing` starts Python with an
  empty environment, which dropped the path to the wheel. With the wheel's files in the scratch
  environment, all 4 tests of `test_package.py` pass there.
- **Recovery tests: not run, evidence reused.** They need the user's approval. All 10 passed
  on `481c79e` on both versions. Since then the code they reach has changed only in prompt
  text, messages and docstrings.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types** on `examples scripts src tests`: `ruff check`, `ruff format --check`
  (172 files) and `ty check` pass. `interrogate` gives 100% on `src/pydelity` and `test_cli.py`.
- **Schema errors.** 18 probe tests pass, see the table of schema errors with a page selection.
- **Requests, estimates and reference pages** were not compared again. Only code that builds the
  two messages changed, so the comparisons on `c869c91` stay valid. The three provider runs above
  gave the same counts and simulated costs as there.
- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass. The 108 files in the wheel equal the source.
- **Setup notes.** `uv` ran outside the command sandbox, which blocks its cache. Two drafts of
  the probes failed on their own mistakes, which were corrected.
- **Limits.** Stand-ins do not show real provider behavior or charges. Windows and CI were not
  run (G-3).

### Previous pass (source `c869c91`, tests `c9d5b2a42bf7f64c`), 2026-12-30

The suite, lint and package results are superseded. The message, request, estimate and reference
page checks stay valid, because the code they cover is unchanged.

All runs were offline with loopback stand-ins, on scratch copies of `62a1478`, `0c8cf6f` and
`c869c91` or from the repository root. macOS Darwin 27.2.0.

- **Entry.** `node .standards/bin/check.mjs` passed.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings -n 5`
  with network and recovery blocked and without the 10 recovery tests: 716 passed on 3.13.9
  and 716 on 3.14.10. Before the test changes, 715 passed on both.
- **Recovery tests: not run, evidence reused.** They need the user's approval. All 10 passed
  on `481c79e` on both versions. Since then the code they reach has changed only in prompt
  text, messages and docstrings.
- **Doctests:** 124 passed, 1 skipped, on both versions, before the test changes. No source
  file has changed since.
- **Lint and types** on `examples scripts src tests`: `ruff check`, `ruff format --check`
  (172 files), `ty check` and `interrogate` (100%) pass with the changed tests.
- **What changed in the source.** Comparing the syntax trees with `62a1478` shows
  documentation only in five files, string constants only in `cli.py` and `costs/budget.py`,
  and code that picks or builds a message in `pipeline/runner.py` and
  `proposing/domain_schema.py`.
- **Requests.** A full run with verifiers and a French translation on Anthropic, Google and
  OpenAI sends the same requests and gives the same domain and simulated cost (USD 0.48, 0.36
  and 0.96) on `62a1478` and `c869c91`.
- **Messages.** 144 checks, see the restart and schema messages table.
- **Estimates (AC-032),** connections blocked: the same requests and costs as in the table of
  the previous pass, and nothing written.
- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass. The 108 files in the wheel equal the source. The wheel smoke
  check passes 19 of 19 on both versions, with dependencies from existing environments.
- **Reference pages.** The generator writes the same 21 pages from `0c8cf6f` and `c869c91`.
- **Setup notes.** `uv` ran outside the command sandbox, which blocks its cache. Some probes
  failed at first on their own mistakes, which were corrected.
- **Limits.** Stand-ins do not show real provider behavior. Windows and CI were not run (G-3).

### Earlier pass (source `62a1478`, tests `8e97e1b9add26c96`), 2026-12-29

The suite, lint and package results are superseded. The random documents, saved states and
request comparison stay valid, because the code they cover is unchanged.

All runs were offline with loopback stand-ins, on scratch copies of `036c971`, `d026e97` and
`62a1478` or from the repository root.

- **Entry.** `node .standards/bin/check.mjs` passed.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings -n 5`
  with network and recovery blocked and without the 10 recovery tests: 715 passed on 3.13.9.
  On 3.14.10 the same command ran against the installed wheel: 715 passed. Before the new test
  was added, 711 passed on both.
- **Recovery tests: not run, evidence reused.** They need the user's approval. All 10 passed
  on `481c79e` on both versions, and the code they reach has changed only in prompt text.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types** on `examples scripts src tests`: `ruff check`,
  `ruff format --check`, `ty check` and `interrogate` pass, repeated with the new test.
- **Requests over the suite.** Before the new test was added, 437 tests sent 3,983 requests on each of `036c971` and
  `62a1478`. See the first row of the final prompt pass table.
- **Random documents.** One to three windows with nested and keyed records, marks, field
  states, list markers and rows, checked against a separate statement of the rules. No
  difference in 27,000 documents (seeds 11 and 21 to 24). The check notices all seven planted
  faults.
- **Saved states removed one at a time** from `handwritten`: 67 removed, 59 exposed a gap, and
  the other 8 had no mark to lose. In `imnci` about 30 of 515 were tried in the time allowed,
  and none lost a state without a gap. No removal gave another value a state. `d026e97` gives
  the same.
- **Estimates (AC-032),** connections blocked, whole pipeline with a translation to French.
  The planned requests and every field other than prices are the same as on `036c971`:

  | Document | Requests (off / on) | Verification off (USD) | Verification on (USD) | Added by the wording (USD) |
  | --- | --- | --- | --- | --- |
  | `handwritten` | 150 / 300 | 6.64 | 13.95 | 0.0005 / 0.0011 |
  | `handwritten_indic` (Astra) | 69 / 138 | 7.29 | 15.51 | 0.0011 / 0.0022 |
  | `imnci` | 1,449 / 2,898 | 68.13 | 141.86 | 0.0043 / 0.0088 |
  | `get_photo` | 132 / 264 | 5.92 | 12.43 | 0.0005 / 0.0011 |

- **Saved runs.** A copy of `acceptance-036c971/get_photo` loads in full on `036c971`. On
  `62a1478` its results are withheld, and the estimate to make them again is USD 9.99 for 204
  requests.
- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass. The wheel holds the source at `62a1478` and nothing else.
- **Reference pages.** The generator writes the same 21 pages from both sources.
- **Setup notes.** `uv` ran outside the command sandbox, which blocks its cache. Several
  probes and the first draft of the new test failed on their own mistakes, which were
  corrected.
- **Limits.** Stand-ins do not show how a real model follows the wording. Windows and CI were
  not run (G-3).

### Earlier pass (source `d026e97`, tests `df06ca4d74c23056`), 2026-12-29

All runs were offline with loopback stand-ins, on scratch copies of `036c971` and `d026e97`
or from the repository root.

- **Entry.** `node .standards/bin/check.mjs` passed.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings -n 6`
  without the 10 recovery tests: 711 passed on 3.13.9. On 3.14.10 the same tests ran
  against the installed wheel with `-n 9`: 711 passed.
- **Recovery tests: not run, evidence reused.** They need the user's approval, which was
  given for earlier passes only. All 10 passed on `481c79e` on both versions. The code
  they reach has the same syntax tree as at `036c971` apart from prompt text, and the two
  texts they compare (the recovery supplement and the line before the visible page) are
  unchanged.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types** on `examples scripts src tests`: `ruff check`,
  `ruff format --check`, `ty check` and `interrogate` (100%) pass.
- **Old and new source over the suite.** 707 tests passed on each source. 454 of them sent
  requests, 3,983 on each source, with the same counts. OpenAI carries its instructions
  inside the body, so its 22 test functions ran again with instructions kept apart, and
  their bodies are the same too. The 3 walkthrough tests start a process that imports the
  checkout, so they compare nothing.
- **Estimates (AC-032),** sockets blocked, whole pipeline with a translation to French. The
  planned requests and every field other than prices are the same on both sources:

  | Document | Requests (off / on) | Verification off (USD) | Verification on (USD) | Added by the wording (USD) |
  | --- | --- | --- | --- | --- |
  | `handwritten` | 150 / 300 | 6.64 | 13.95 | 0.0002 / 0.0003 |
  | `handwritten_indic` (Astra) | 69 / 138 | 7.29 | 15.51 | 0.0003 / 0.0007 |
  | `imnci` | 1,449 / 2,898 | 68.13 | 141.86 | 0.0013 / 0.0025 |
  | `get_photo` | 132 / 264 | 5.92 | 12.43 | 0.0002 / 0.0003 |

- **Saved runs.** A copy of `acceptance-036c971/get_photo` loads in full on `036c971` and a
  repeat is free. On `d026e97` its results are withheld, and the estimate to make them
  again is USD 9.99, shown before any spending. So old answers are not passed off as answers
  to the new wording.
- **T-6 reproducer.** Marks such as `[X]`, `(x)`, `X` and separate list markers were refused
  three times with the entry the wording required, and a correction of two swapped states was
  lost.
- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass. The wheel holds the source at `d026e97` and nothing else.
  Dependencies come from the offline cache, not PyPI.
- **Reference pages.** The generator writes the same 21 pages from both sources.
- **Setup notes.** `uv` ran outside the command sandbox, which blocks its cache. The first
  tries of three probes failed on mistakes in the probes, which were corrected.

### Earlier pass (source `1d5432b`, tests `df06ca4d74c23056`), 2026-12-28

The suite, lint, estimate and package results are superseded. The comparisons, the damaged
files and the planted faults stay valid, because the code they cover is unchanged.

All runs were offline with loopback stand-ins. Probes ran in a scratch copy of the tests
against exported copies of `dac60c2` and `1d5432b`.

- **Entry.** `node .standards/bin/check.mjs` passed, and again at the end.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings -n 6`
  without the 10 recovery tests: 711 passed on 3.13.9 and on 3.14.10.
- **Recovery tests: not run, evidence reused.** They need the user's approval, which was
  given for earlier passes only. All 10 passed on `481c79e` on both versions. `extracting/`
  is unchanged since. Of the code they reach, this pass changes how a saved survey is read
  (DEV-088). Called directly with and without recovery permission, the reader gives the
  same 296 results on both sources.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types** on `examples scripts src tests`: `ruff check`,
  `ruff format --check`, `ty check` and `interrogate` (100%) pass.
- **Old and new source over the suite.** 696 tests were recorded on each source with a
  fixed clock and fixed IDs. All 3,897 requests are identical. Of 8,751 output files, only
  those of 5 tests differ, and they also differ between two runs of the old source,
  because they hold random PDF IDs or real times.
- **One damaged file or missing proof at a time.** 470 cases in two layouts (proposed
  schema and supplied schema), each with `load`, a run and a repeat: requests, results and
  warnings are the same on both sources, and a repeat never pays again. A changed answer
  file at the place a new answer would go stays as it is, and the run stops without a
  request, as the design requires.
- **Schema request forms, review summaries, check failures, saved-answer readers and
  generator:** see the maintenance table under Acceptance Evidence.
- **Estimates (AC-032),** sockets blocked, nothing written, equal on both sources in every
  field. They cover the whole pipeline with a translation to French:

  | Document | Verification off (USD) | Verification on (USD) |
  | --- | --- | --- |
  | `handwritten` | 6.64 | 13.95 |
  | `handwritten_indic` (Astra) | 7.29 | 15.51 |
  | `imnci` | 68.12 | 141.86 |
  | `get_photo` | 5.92 | 12.43 |

- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass. The wheel holds the source at `1d5432b` and nothing else. On
  both versions the API, command line and package tests (79) pass against the unpacked
  wheel, with dependencies from the lock file, not PyPI.
- **Planted faults.** Twenty faults, one at a time. The existing tests caught 5, and the
  four new tests catch 6 more. The other 9 are caught only by the comparisons above:
  three in `pipeline/current.py` (a survey of another PDF, another answer of another PDF,
  and other recovery permission), an old prompt version, window bounds that do not fit, a
  missing proof, an unused text, the first item of a joined unit, and the report's count
  of window reviews. These 9 rules are older than this pass and hold on both sources, but
  no permanent test would notice if one broke later.
- **Setup notes.** `uv` ran outside the command sandbox, which blocks its cache.

### Earlier pass (source `1c5d945`, tests `b823b5d657bf48ca`), 2026-12-28

The suite, package, estimate and lint results are superseded. The survey and killed-run
checks stay valid, since that code has not changed.

All runs were offline with loopback stand-ins. Probes ran in a scratch copy of the tests
against the source of `481c79e` and of `1c5d945`.

- **Entry.** `node .standards/bin/check.mjs` passed, and again at the end.
- **Suite.**
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings -n 5`
  without the 10 recovery tests: 707 passed on 3.13.9 and on 3.14.10. On 3.14 the built
  wheel was installed.
- **Recovery tests: not run, evidence reused.** All 10 passed on `481c79e` on both
  versions. The correction changes only code for survey page ranges and for requests cut
  into smaller ones. By reading, none of the 10 tests reaches either, and
  `extracting/` is unchanged.
- **Doctests:** 124 passed, 1 skipped, on both versions.
- **Lint and types** on `examples scripts src tests`: `ruff check`,
  `ruff format --check`, `ty check` and `interrogate` (100%) pass.
- **Package,** in a scratch copy: `uv lock --check --offline`, `uv build --offline` and
  `twine check --strict` pass. The wheel holds the source at `1c5d945` and no tests or
  local files. The smoke check passed 19 of 19 on both versions with all three
  providers, with dependencies from the offline cache and `.venv`, not PyPI. The
  reference generator writes the 21 committed pages, apart from line layout.
- **Estimates (AC-032),** sockets blocked, nothing written: all eight equal the table of
  the previous pass below.
- **Killed surveys.** Three surveys asked again in ranges were killed after each of 192
  file replacements or ledger writes. All resume to the same result and a repeat sends
  nothing. In 54 cases the kill left a charge unknown, and a resume under `max_cost`
  sends nothing until the user allows it. Answers already received are paid for again
  (O-12). `481c79e` gives the same counts.
- **Planted faults.** Ten faults, one at a time. The new and existing tests catch four:
  only the parent review dropped, one review kept, no new prices, and planned ranges
  taken for cuts. The probes catch five more: other ranges' reviews dropped, a later cut
  not mentioned, changed text ignored, reviews queued after later ranges, and a review
  priced without its answer. The tenth, no check right after new prices, has no visible
  effect, because the next reservation checks the same total before anything is sent.
- **Not covered by a permanent test:** the correction that forces a later cut. Only an
  edited `current.json` was found to reach it, so it stays a probe.
- **Setup notes.** A first suite run had `src` on `PYTHONPATH`, which `test_package.py`
  forbids, and gave three failures there. Both suites were run again in full without it.
  `interrogate` rewrote `interrogate_badge.svg`, which was restored.

### Earlier pass (source `481c79e`, tests `168b202ba692bee0`), 2026-12-28

The suite, package and survey spending results are superseded. The rest stays valid.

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

### Earlier pass (source `64167c2`, tests `acd942e6763ff8c3`), 2026-12-28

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

### Open

No major defect is open.

**For Documenter (AC-035).** Three quotations and two statements no longer match the program:

- `docs/src/content/docs/guides/domain-schema.md:275`, the error for a file of unknown origin.
  With pages selected it now has three more sentences, as does the error below.
- `docs/src/content/docs/guides/domain-schema.md:284-292`, the error for a rejected edit. "Stops
  every run that includes the domain schema" should cover only runs that use the edit.
- `docs/src/content/docs/guides/reruns.md:357-359`, the stop message and the sentence that
  corrects it.

- `docs/src/content/docs/guides/domain-schema.md:297` and `docs/src/content/docs/faq.md:214-217`
  say that `--overwrite --no-pause` gives a new proposal. That holds only when no page is left
  out.

### Corrected

- **[F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045).** With pages selected, both schema errors say that a new proposal needs all pages, what
  a partial refresh costs, and how to clear the selection in the command, a config file and
  Python. This comes after the advice to copy the file and before the command.
- **Final review [F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-003).** The stop, pause and
  missing-pages messages say that paid work starts again with `overwrite` on, and how to turn
  it off, also in a config file. They say what `--yes` accepts.
- **Final review [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-004).** The two schema
  errors no longer promise to keep an edit for good. They say to copy the file before they
  name the command that replaces it.
- **T-6.** The wording required an attribution that the code refuses for marks such as `[X]`,
  `(x)`, `X` or a list marker, so correct verifier corrections were lost. `_CITING` in
  `projecting/prompts.py` now asks for the entry only when the whole mark is one symbol in the
  place's own text.
- **DEV-016 coverage.** Developer found that a boolean with no attribution could borrow a mark
  already linked to another value in its record. If that value then lost a merge conflict, its
  gap was hidden. `projecting/support.py` now credits the boolean only with a source that no
  other value owns.
- **O-15.** The projection reviewer now also checks which sources an answer links to each
  value.
- **T-1.** Numbers printed with a decimal comma or another script's decimal mark.
- **T-4.** Copied, restored and moved folders resume.
- **T-5.** New times, permissions or attributes on a run's files neither stop it nor
  cost a request.
- **O-1.** `estimate` works when `pdf_facts.json` is missing or damaged.
- **O-7.** The time and disk reads of long documents. Files are read once per call, and
  time grows in line with the page count.
- **O-8.** No longer applies. The check it described is gone.
- **O-10.** The generator resolves forward references (DEV-091). `page-json.md` links
  `answer` to `PageAnswer` and `TextOnlyPageAnswer`. The committed page still shows the
  old text at line 240 until Documenter runs `just docs-reference`, and CI would report it
  as out of date until then.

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
- **O-11.** While an earlier saved range is being cut, a later saved range keeps the price
  based on the old earlier answer until the cut is finished. Its price is refreshed before
  it is sent, as the design requires. The highest forecast was 0.1% above a fresh survey's
  with short notes and 8% with 62,000 characters of notes, so a limit set very close to
  the cost could stop the run early.
- **O-12.** A survey read in page ranges is saved only when it is complete. If the process
  is killed first, the next run pays for all of its ranges again. The design allows it
  ("An interrupted survey or chain without a completed saved aggregate may need its
  unsaved parts again") and `481c79e` does the same. Documenter could mention it beside
  "you never pay twice" in `docs/src/content/docs/guides/reruns.md`.

- **O-13.** When a saved chain, outline or plain-version answer file has been changed or
  damaged, the run warns "Asking for its answer again" or that it is checking which texts
  need answers. It then stops with "Cannot replace an unrecognized output. Choose a
  separate output folder." and sends nothing. The design requires the stop, but the
  warning says otherwise and the error does not name the file. Moving the file away lets
  the run go on. `dac60c2` does the same. Developer could reword it, and Documenter could
  explain it in `docs/src/content/docs/guides/reruns.md`.

- **O-14.** When a fillable checkbox or text box sits inside a table cell, the page rules now
  keep its answer in the cell and give no field item. The page then gets a `form_fields`
  review note for each one, and the field's type is lost. The notes never cause a retry.
  From reading the code. No local PDF has fillable fields.
- **O-16.** Seventeen rare characters, such as spacing accents and musical signs, look like
  one-symbol marks to a reader but are refused by the check. `〇` (U+3007), which some Japanese
  and Chinese forms use as a circle mark, counts as a number in Unicode and is refused too. The
  wording leaves digits out, but a model may take it for a circle. An answer without the entry
  is accepted and the mark is listed as a gap. No saved local run has it.
- **O-17.** A user who already paid for a partial refresh with a file of unknown origin can move
  the file away and run without `overwrite`. That asks the 6 requests still missing, against 8
  for another full refresh. The error does not mention it. Documenter could.
- **Cautious by design.** Marks such as `[X]` are always listed as gaps, as at the baseline.
  When a value that owns a mark loses a conflict, the mark is a gap even if a boolean in the
  same record says the same thing.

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

The follow-ups of the pass on `64167c2` are done as DEV-083 to DEV-085, and the second
pass as DEV-086 to DEV-091. No new follow-up is proposed.

## Resume or Handoff

The full Tester gate passes for source `bd4bad7` with the test changes of this pass. Testing is
the last rerun of frame 2, so that frame closes and implementation review resumes for
[F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045). Frame 1 stays active. After a passing review it continues with `DOCUMENTING` for AC-035,
and then final review resumes.

Where to look first:

- `_overwrite_warning` and its two uses in `resolve_schema_source`
  (`proposing/domain_schema.py`), and `_unusable`, which puts the same advice in the exception
  and in the CLI summary.
- Whether any other setting can keep an `overwrite` run from the proposal. Tester found none.
- The new test in `test_cli.py`.

Still open for later roles:

- The 10 recovery tests were not run on this source. Reviewer should judge the reason for
  reusing their result under Execution Evidence.
- The missing-pages warning with `overwrite` on has no permanent test, because
  `pipeline/runner.py` is at its limit of 9 scenarios. Probes on `c869c91` cover it.
- G-3 stays open until CI runs on a pull request. Q-1, O-9, O-13 and AC-034 stay as the last
  review left them.
- AC-035 is pending. Documenter owns the quotations and statements above and its own record.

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

### Suspended Assignment 4

`Recovery Frame`: `2` `Recovery Reason`:
`T-6. The new projection wording always requires an attribution for a mark mixed with words, but the code refuses it for marks such as [X], (x), a letter X or a list marker, so correct verifier corrections are lost. See the verification report.`
`Purpose`: `FULL` `Target`: `NONE` `Assessed Inputs`:
`source d026e97, tests diff df06ca4d74c23056, scope 3b46a2b06efc5746, spec aa5ba83f3892c6d4, plan 34b413f94dd9b275, review d0da9138abd43d5c`
`Next Action`:
`Reconcile the changed source. Repeat the T-6 reproducer for every way to print a mark, with and without the entry, and the verifier correction of two wrong states. Compare the requests with 036c971 again and repeat the four estimates, the suite on both Python versions and the wheel build. Reread the changed wording for conflicts, then apply the full gate.`

This assignment was resumed and completed on 2026-12-29.
