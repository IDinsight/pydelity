<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: simplify-pydelity-architectural-20261231T122338Z-d32f8ca1
-->

# Development Plan

`Cycle`: `simplify-pydelity-architectural-20261231T122338Z-d32f8ca1` `Mode`:
`STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`: `COMPLETE`
`Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`: `NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/simplify-pydelity-architectural-20261231T122338Z-d32f8ca1.md`
- `Architecture`:
  `.standards/docs/specs/simplify-pydelity-architectural-20261231T122338Z-d32f8ca1.md`
- `Request`: Simplify pydelity after 0.11.0 while keeping its guarantees, and
  apply the four approved page-break rules. The eight listed trade-offs stay
  unapproved.

## Build Steps

### DEV-001 — Compare the working copy with 0.11.0 offline

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-012`, `AC-013`,
`AC-014`, `AC-023`

**Goal**

One command runs 0.11.0 and the working copy on the same fixtures with the same
stand-in answers and reports every difference. Later steps use it to show that
nothing else changed.

**Affected Area**

`.cache/release_comparison/`, which git ignores. It holds the source of
`86e174a` from `git archive`, the comparison script and its results. The script
reuses `tests/fixtures/mock_providers.py`, the fixture PDFs and their canned
answers. No shipped file changes.

**Expected Outcome**

- Compares published files, review lists, errors and summaries, and each
  request's content and order on Anthropic, Google and OpenAI. Run IDs, times
  and paths are normalized. Nothing else is.
- Covers full, standalone, `document_only`, estimate, load, unchanged rerun,
  changed setting, verification on and off, failed correction, exhausted retry,
  pause and refused budget.
- Reports `current.json` rewrites and bytes, all bytes written, page
  measurements and renders, answer walks and paired timings on blank 5, 20 and
  40 page runs.
- Reports code lines, the largest import cycle, private names shared across
  modules, function-local imports and session fields, using the audit's counting
  rules. Reproduces the audit's 57,831 lines, 53 modules, 341 names, 12 imports
  and 51 fields on 0.11.0, or records why a number differs.
- Recovery cases use made-up PDFs and stand-ins only.

**Self-Check**

Run it on the unchanged working copy and get no difference. Plant one change in
a scratch copy for each compared output and confirm it is reported.

Results on 2026-12-31, run from the repository root:

- `.venv/bin/python .cache/release_comparison/compare.py behavior` gave "No
  difference" over 794 tests and cases, 1,459 public calls, 5,310 requests,
  39,781 files and 568 loaded folders. It took about 5 minutes for both
  versions.
- 13 changes planted in a scratch copy were each reported: request text, sent
  image, request order, a request paid again, budget error, spending warning,
  estimate text, recorded cost, a page file, `report.html`, a file not written,
  a load that fails and command output.
- `compare.py code` reproduces 57,831 code lines, a cycle of 53 modules, 12
  imports inside functions and 51 session fields. It counts 340 private names,
  not 341, because it leaves out `__version__`, which `cli.py` may import.
- `compare.py resources` gave the same counts for both versions. `current.json`
  is written 60, 180 and 340 times (0.8, 8.9 and 32.8 MB) on 5, 20 and 40 blank
  pages. The scan walks its answer 4 times, then 3 on a rerun and 3 on a load.
  Paired times on 20 pages differed by at most 3% (first run 8.7 s, rerun 1.7 s,
  load 0.2 s).
- `.venv/bin/python -m pytest -p no:cacheprovider -n 10 -q tests` gave 728
  passed. The extracted source is identical to `src/pydelity`.

Limits:

- Run IDs, times, paths, ports, upload IDs, attempt IDs and the IDs PyMuPDF puts
  in PDFs it writes are fixed or replaced. The order of ledger rows from
  concurrent requests and of keys in `current.json` is ignored. Every encrypted
  PDF is recorded as the same marker.
- The order of requests about different pages or breaks is compared only in the
  26 cases that send one request at a time.
- `tests/examples` and `tests/pydelity/test_package.py` start their own
  processes, and two tests let threads race for the first request:
  `test_two_async_surveys_on_different_folders_run_in_one_loop` and
  `test_break_requests_sent_at_once_are_held_to_max_cost_together`. The
  comparison leaves them out. They still run in the test suite.
- A time difference under about 3% is noise.

**Implementation Notes**

`PYTHONPATH` pointing at the extracted source makes `.venv/bin/python` import
0.11.0. `just clean` deletes `.cache/`, including the script. The records of
0.11.0 are kept until a test, a case, the recorder, `uv.lock` or an example
changes. Pass test names to compare only those, `--ignore NAME` for a file whose
layout changes on purpose, and `--source DIR` for another copy.

### DEV-002 — Resolve each projection answer once

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`: `AC-008`, `AC-011`,
`AC-013`, `AC-019`

**Goal**

Checks, `window_uncited` and the merge share one resolved answer, and matching
computes each place's words, numbers and marks once.

**Affected Area**

`projecting/validators.py`, `projecting/projection.py`, `projecting/merging.py`,
`projecting/support.py`, `projecting/positions.py`, `projecting/llm.py`,
`projecting/places.py`.

**Expected Outcome**

- One `AnswerWalk` per distinct answer, with its own walk for a correction. The
  extra walk and attribution pass for `window_uncited` are gone.
- Every row of the coverage table in context section 3 still prevents its
  incorrect result. Each remaining special case has a comment naming it.
- `domain.json`, `domain_coverage.json`, issues and request counts match 0.11.0.

**Self-Check**

`tests/pydelity/projecting`, doctests of the changed modules and the comparison.
Also compare both versions on seeded made-up documents with split words,
repeated quotes, signs, decimals, marks, conflicts and explicit `$supports`,
since the suite covers little of this code. `just lint-python`.

Results on 2026-12-31, run from the repository root:

- `.venv/bin/python .cache/release_comparison/compare.py behavior` gave "No
  difference" over 794 tests and cases, 1,459 public calls, 5,310 requests,
  39,781 files and 568 loaded folders.
- `.venv/bin/python .cache/release_comparison/documents.py --count 4000` gave
  "No difference", as did `--first 4000` and `--first 8000`. The documents reach
  99% of `support.py` and `positions.py`, 93% of `merging.py` and 91% of
  `validators.py`. They never reach the branch of `_uncertain_positions` that
  drops excess characters, so `final_support` was called directly with 40,000
  random quotes and claims. The branch dropped characters 631 times, with the
  same result in both versions.
- Of 8 mistakes planted in the changed code, the documents caught 7. The eighth
  treated near-equal answers as one, which they never produce. A direct check
  keeps answers apart that differ in property order or in `1`, `1.0`, `true` and
  `"1"`.
- `compare.py resources`: on the scan, `walk_answer` runs once on a first run, a
  rerun and a load, instead of 4, 3 and 3 times, and `contributions` once
  instead of 3, 2 and 2. Page passes, renders and writes are unchanged, and
  paired times on 20 pages differ by at most 3%. `cost_state.json` differs by up
  to 23 bytes in a total of 9.8 MB, because its size varies between runs of the
  same version.
- Checking and merging 400 made-up documents took 7.7 to 8.0 s, against 10.7 to
  11.0 s for 0.11.0, over three alternating runs.
- `compare.py code`: 57,864 code lines against 57,831, and 102,575 lines against
  102,391. The coupling figures are unchanged.
- `tests/pydelity/projecting` and the 17 doctests of `projecting` passed.
  `.venv/bin/python -m pytest -p no:cacheprovider -n 10 -q tests` gave 728
  passed. Ruff, ty and interrogate, the tools `just lint-python` runs, passed
  from `.venv`. The recipe itself could not run because the sandbox blocks uv's
  cache folder.

**Implementation Notes**

- `WindowRequest.resolve` keeps one `ResolvedAnswer` per distinct value, and
  `checks`, `_window_uncited` and `merge_answers` read it. The walk's styles and
  window settings never change what the merge reads from it.
- `Place.once` keeps what matching finds in a place, and `_Reading` finds a
  text's words, numbers and marks once. Places are made for each projection. A
  module-level cache was rejected because the design lets separate calls share
  no in-memory results.
- This step adds 33 code lines. It removes repeated work, not code.
- `documents.py` and its two templates are in `.cache/release_comparison/`.

### DEV-003 — Decide what a page displays in one place

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`: `AC-007`, `AC-011`,
`AC-018`

**Goal**

Text, fields and graphics share the same clip, mask, opacity and error handling
in `utils/visibility.py`. Decisions that catch different hidden content stay
separate.

**Affected Area**

`utils/visibility.py` and its consumers `surveying/probe.py` and
`extracting/text_layer.py`.

**Expected Outcome**

- One implementation of the shared paint state and of callback failures.
- The glyph, field and graphics tests, the five-point cover test, the resolution
  retry and the limits remain, each with a comment on what it catches.
- A failed measurement withholds the same evidence as in 0.11.0. A failed text
  pass never falls back to the raw text layer or its counts.

**Self-Check**

`tests/pydelity/utils/test_visibility.py`, `surveying/test_probe.py`,
`extracting/`, doctests and the comparison. Compare visible blocks, controls and
graphics between versions on every fixture page and on made-up PDFs covering
covered text and controls, white on white, soft masks, image and text clips,
shading, tiles, hidden layers and forced failures. `just lint-python`.

Results on 2026-12-31, run from the repository root:

- `.venv/bin/python .cache/release_comparison/pages.py --count 1500` compares
  every visible block, control state, graphic and line on the 55 fixture pages
  and on 1,500 made-up PDFs. It gave "No difference", as did `--first 1500` and
  `--first 3000`. Of the 4,500 made-up pages, 1,152 had a forced failure. The
  pages reach 97% of `visibility.py` in both versions.
- `compare.py behavior` gave "No difference" over 794 tests and cases, 1,459
  public calls, 5,310 requests, 39,781 files and 568 loaded folders.
- Of 16 mistakes planted in the changed code, the made-up pages caught 13. The
  other three needed their own page or failure: a gradient clipped to a circle
  next to covered text, a gradient that cannot be measured, and an error while a
  soft mask is replayed. On those, both versions agree and each mistake shows.
- `compare.py resources`: page passes, field passes, renders and writes are
  unchanged. Measuring two pages of each fixture PDF took 6.0 s against 6.2 s
  for 0.11.0, the median of three alternating runs.
- `compare.py code`: 57,702 code lines against 57,831 in 0.11.0, and 162 fewer
  than after `DEV-002`. The coupling figures are unchanged.
- `tests/pydelity/utils/test_visibility.py`, `surveying/test_probe.py` and
  `extracting/` gave 135 passed, and the 8 doctests of the three modules passed.
  The full suite gave 728 passed. Ruff, ty and interrogate passed from `.venv`,
  since the sandbox still blocks `just lint-python`.

**Implementation Notes**

- Only `utils/visibility.py` changed. `surveying/probe.py` and
  `extracting/text_layer.py` already read its results and needed no edit.
- `_ClippedPaint` holds the fill, stroke, picture and gradient callbacks.
  `_PagePaint`, `_Paint`, `_FieldPaint` and `_GraphicPaint` say only what they
  do with a mark. `_guard_callback` covers every device and `_recording` closes
  a device and marks an incomplete drawing as failed.
- A gradient still counts over its whole bounds when it covers text or a
  control, even inside a clip, as in 0.11.0. Text beside a clipped gradient can
  therefore be left out of the hints.
- The inputs of `_visibility_sha256` are unchanged, so saved runs are neither
  measured nor asked again.
- `pages.py` calls `_page_blocks`, `visible_controls`, `_visible_graphics` and
  `line_boxes` by name in both versions. A later step that renames one must
  update it.

### DEV-004 — Measure and render each page once per call

`Status`: `DONE` `Depends On`: `DEV-003` `Acceptance`: `AC-007`, `AC-018`,
`AC-023`

**Goal**

One call keeps a page measurement or encoded image for as long as a later
request needs it, instead of making it again.

**Affected Area**

`extracting/rendering.py` (`PdfWorker`), `utils/pdf.py`, `surveying/probe.py`,
`extracting/`, `verifying/verification.py`, `assembling/assembly.py`, and the
places in `pipeline/runner.py` that open workers.

**Expected Outcome**

- The runner opens one worker for the call and passes it to each step.
- The survey, extraction, page breaks and joins share matching measurements and
  views. A lookup and its computation happen in one worker call, so two requests
  cannot both miss.
- Images are released after their last use. A supplement still needs permission
  for its own page. Nothing new is written to disk.
- Canceling one call doesn't expose another worker's MuPDF messages.

**Self-Check**

`tests/pydelity/extracting`, `verifying`, `assembling`, `test_api.py` and the
comparison. Page passes and renders must fall, and image bytes and requests must
match. Check overlapping and canceled calls and record peak memory at 40 pages.
`just lint-python`.

Results on 2026-12-31, run from the repository root:

- `compare.py behavior` gave "No difference" over 794 tests and cases, 1,459
  public calls, 5,310 requests with their images, 39,781 files and 568 loaded
  folders.
- `compare.py resources`, 0.11.0 against now, on a first run:

  | PDF             | Page passes | Field passes | Renders   |
  | --------------- | ----------- | ------------ | --------- |
  | 40 blank pages  | 80 to 40    | none         | 236 to 80 |
  | 6-page Form W-9 | 15 to 7     | 30 to 15     | 52 to 22  |
  | 2-page scan     | 10 to 8     | none         | 8 to 4    |

  An unchanged rerun makes the same number of each as before. Files and bytes
  written are the same, apart from 12 bytes of `cost_state.json`, whose size
  varies between runs of one version.

- Times for 20 blank pages, median of two runs: first run 3.11 s against 8.42 s,
  unchanged rerun 1.66 s against 1.65 s, `load` 0.21 s against 0.21 s.
- Peak memory at 40 pages taken from the fixture PDFs, one run of each: first
  run 736 MB against 847 MB, unchanged rerun 436 MB against 421 MB. The kept
  images reach 19.7 MB, about 0.5 MB a page. `memory.py 40 <folder>` in the
  comparison folder measures this.
- In 426 tests of the steps, the report and the API, a pytest plugin counted
  1,694 draws and measurements. No open PDF drew or measured the same thing
  twice.
- A script checked overlapping and canceled calls: eight requests for one view
  draw it once, two workers share nothing, and closing one leaves the other
  open. A canceled worker finishes its work and closes on its own thread, and
  its cancellation doesn't show another worker's MuPDF messages. A kept
  supplement is refused without permission.
- All 17 mistakes planted in the changed code were caught. The existing tests
  miss one of them: marking a review's proposals on a neighbor's image. A rerun
  of a reviewed six-page Form W-9 catches it.
- `pages.py --count 1500` and `--count 1000 --first 60000`, with one set of
  measurements shared as a run does, gave "No difference". Drawing 655 pages
  from a PDF that was already measured gave the same bytes as from a clean one.
- `compare.py code`: 57,841 code lines against 57,831 in 0.11.0 and 57,702 after
  `DEV-003`. The largest import cycle is unchanged at 53 modules.
- The full suite gave 728 passed, and 68 doctests passed with 1 skipped. Ruff,
  ty and interrogate passed from `.venv`, since the sandbox still blocks
  `just lint-python`.

**Implementation Notes**

- `pipeline/runner.py` opens the only `PdfWorker`, in `_open`, and every entry
  point runs inside it. `PageMeasurements` in `utils/visibility.py` keeps the
  measurements and holds no MuPDF objects.
- Measurements of a page are released once its text is read for extraction. An
  image stays until page breaks and joins can no longer use it, and supplements
  stay until extraction ends. An estimate keeps only the next pages' neighbors.
- Two errors for images that "changed during extraction" are gone, because both
  uses now read the same object.
- Drawing a fillable page marks the open PDF as changed, since MuPDF makes the
  field appearances the file leaves out. `_Snapshot._check_document` therefore
  checks only that the PDF uses the same bytes. `_identity` still refuses a
  changed PDF when a file is first opened.
- A failed measurement is remembered for the rest of the call, where 0.11.0
  tried again at each use.
- For Tester: no existing test covers the shared worker's overlapping requests,
  releases, permission on a kept supplement, or marks on the right page.

### DEV-005 — Give saved answers one selection rule

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`: `AC-005`, `AC-009`,
`AC-011`, `AC-016`

**Goal**

`utils/answers.py` chooses among answers the steps hand it, without importing a
step or guessing the kind of answer from a file name.

**Affected Area**

`utils/fingerprints.py` (request data, proof types, outcome hashing),
`utils/answers.py`, `utils/check_retries.py` (failure identity and disposition),
`providers/ledger_model.py`, and the `llm.py`, `agents.py` and `schemas.py`
modules of the steps.

**Expected Outcome**

- Steps supply typed outcomes and evidence in request order. `_file_outcomes`,
  the eight step branches in `_compatibility` and the decoder's local import are
  gone.
- One rule covers matching a request, accepting a correction, matching a review
  and reusing an exhausted strict failure.
- The files on disk don't change yet.

**Self-Check**

`tests/pydelity/utils`, `providers`, `test_context_window.py`, the reuse tests
of each step and the comparison. Edit saved answers to have missing, extra,
reordered and misbound proof, a new strict failure and an exhausted one, and
compare both versions' decisions. `just lint-python`.

Results on 2026-12-31, run from the repository root:

- `compare.py behavior` gave "No difference" over 814 tests and cases, 1,625
  public calls, 5,789 requests, 44,431 files and 588 loaded folders. Three sets
  of cases are new, and the last two ran on their own afterwards, also with "No
  difference":
  - `test_a_strict_failure` (20) gives each agent a strict failure it can't fix.
    The rerun reuses the exhausted answer, and one more failure makes the agent
    answer again.
  - `test_damaged_proof` (14) spoils the recorded proof of every saved answer:
    missing, extra, reordered or changed. Only the agents whose proof is spoiled
    are asked again.
  - `test_fewer_retries` (7) allows no retries after an agent needed two
    answers.
- The committed and new proof code ran side by side in the full suite and agreed
  on all 8,852 record lists and 8,316 answer digests.
- About 105,000 damaged versions of 711 saved files gave 211 different
  decisions, in two groups that the program can't produce. For about 125, the
  new code refuses a chain record that has no label but a matching digest. The
  other 86 rename the survey to a file name no survey can have.
- The committed and new selection rule agreed on 215,025 combinations of
  failures, recorded exhaustion, reviews and corrections.
- The two matching rules gave the expected result on 112 combinations.
- All 19 mistakes planted in the changed code were caught. In the test folders
  run for each one, existing tests caught only 6.
- The JSON schemas of all models are the same as before this step.
- `compare.py resources`: files, bytes, page passes and renders are as after
  `DEV-004`. For 20 blank pages, first run 3.12 s, unchanged rerun 1.66 s,
  `load` 0.21 s.
- `compare.py code`: 57,958 code lines against 57,841 after `DEV-004`. Private
  names imported across modules rose from 339 to 378. Private attributes read
  across modules fell from 143 to 139, and imports inside functions from 12
  to 11. The largest import cycle is unchanged at 53 modules.
- The full suite gave 728 passed, and 124 doctests passed with 1 skipped. Ruff,
  ty and interrogate passed from `.venv`, since the sandbox still blocks
  `just lint-python`.

**Implementation Notes**

- Nothing new to see when this is done. Its first visible effect is in
  `DEV-007`.
- Each answer file's model lists its own outcomes in `_outcomes`, in its step's
  `schemas.py`. `_Outcome`, `_Origin` and `_DecoderProof` are in
  `utils/fingerprints.py`.
- `utils/answers.py` went from 1,206 lines to 665 and imports no step. It still
  imports `pipeline/current.py`, which imports the steps, until `DEV-012`.
- Saving an answer now reads the written bytes back into their model once more,
  so the proof is checked on the typed file. The time isn't measurable at 20
  pages.
- A correction that could not be read is kept by projection itself and never
  reaches the shared rule.
- For Tester: the existing tests never contain damaged proof, a new strict
  failure on a saved answer, or a review with too many attempts. The new cases
  are in the git-ignored comparison folder only.

### DEV-006 — Identify requests and growth reasons by type

`Status`: `DONE` `Depends On`: `DEV-005` `Acceptance`: `AC-010`, `AC-014`,
`AC-020`

**Goal**

A planned request is named by its step, agent and typed target. Text shown to
users is written from those values and never read back.

**Affected Area**

`costs/schemas.py`, `costs/budget.py`, `providers/ledger_model.py`, and the
callers in `surveying/`, `assembling/` and `pipeline/runner.py`.

**Expected Outcome**

- `_CHAIN_WINDOWS`, `_SURVEY_RANGES`, `_PDF_TRANSPORT`, `_TEXT_FALLBACK` and
  `_JOINED_PLAIN` no longer act as identifiers, and no code parses
  `", page indexes "`.
- Estimates, prompts for approval, `cost.jsonl` targets and errors read as they
  do today.

**Self-Check**

`tests/pydelity/costs`, `providers`, `test_context_window.py`, `test_cli.py` and
the comparison, including split survey ranges, split chain windows and
PDF-to-text fallback. `just lint-python`.

Results on 2026-12-31, run from the repository root:

- `compare.py behavior` gave "No difference" over 933 tests and cases, 2,139
  public calls, 9,814 requests, 62,010 files and 707 loaded folders. Six sets of
  cases are new:
  - `test_a_budget_refused_while_splitting` (8) stops a run at limits inside the
    survey's page ranges and a chain's windows.
  - `test_a_survey_split_into_ranges` (27) splits the survey and its review.
  - `test_a_pdf_sent_as_text` (18) sends text when the PDF is too long, for an
    answer or its review.
  - `test_a_lost_upload` (32) loses the uploaded PDF before each request.
  - `test_a_lost_upload_sent_as_text` (8) does both to one request.
  - `test_a_reused_review_under_a_limit` (5) asks for a page again and keeps its
    saved review, under several limits.
- The committed and new spending guards gave the same answers to 20,000 random
  plans, both allowed and refused.
- All 26 mistakes planted in the changed code were caught. The existing tests
  and the random plans caught 22. The other four show only in the comparison,
  and two of those needed the last two sets of cases above.
- The JSON schemas of all models are the same as before this step.
- `compare.py resources`: files, bytes, page passes and renders are as after
  `DEV-005`. For 20 blank pages, first run 3.13 s, unchanged rerun 1.67 s,
  `load` 0.22 s.
- `compare.py code`: 58,066 code lines against 57,958 after `DEV-005`. Private
  names imported across modules rose from 378 to 399. The largest import cycle
  (53 modules), private attributes read across modules (139) and imports inside
  functions (11) are unchanged.
- The full suite gave 728 passed, and 124 doctests passed with 1 skipped. Ruff,
  ty and interrogate passed from `.venv`, since the sandbox still blocks
  `just lint-python`.

**Implementation Notes**

- Nothing new to see when this is done. Estimates, warnings, `cost.jsonl` and
  saved proof keep their exact text.
- `costs/schemas.py` holds the types. `_Growth` lists the 18 reasons a step can
  need more requests, each with the sentence users see. `_JobTarget` and its
  subclasses say what a request is about: the document, a page or break, a page
  range, a chain or window, a batch, or a projection window. A `_Job` is a step,
  an agent and a target.
- Each target writes its own text for fingerprints, `cost.jsonl` and errors.
  These differ in 0.11.0, so they are separate properties. For example, a
  batch's hash is in the proof but not in the ledger.
- Every step that sends requests had to change, not only the callers listed
  above, because each one now names its step and target. `for_page` and
  `for_target` became one `for_agent`.
- The code grew by 108 lines. The types are new, and what they replace was
  mostly text built in place. `DEV-008` to `DEV-011` build on them.
- `StepEstimate` carries its typed reasons privately during a run. They are
  cleared with the priced jobs before the estimate reaches the user or a file.
- For Tester: the existing tests don't cover a lost upload followed by the text
  fallback, or a reused page review in a run that also needs a new one. The new
  cases are in the git-ignored comparison folder only.

### DEV-007 — Read a page-break verdict one way

`Status`: `DONE` `Depends On`: `DEV-004`, `DEV-005` `Acceptance`: `AC-009`,
`AC-011`, `AC-013`, `AC-015`, `AC-016`, `AC-021`, `AC-022`

**Goal**

Judging, saved answers, arbitration and assembly use the same reading of markers
and box links, with the four approved rules.

**Affected Area**

`verifying/validators.py` (owns the shared reading),
`verifying/verification.py`, `verifying/llm.py`, `assembling/chains.py`,
`assembling/assembly.py`, `assembling/replay.py`.

**Expected Outcome**

- A marker with only a row or only a cell fails `ids` strictly. If it remains,
  only the marker is skipped. The whole-row search is gone.
- A furniture table paired with a container fails `furniture` strictly and is
  never linked, whatever `keep_page_furniture` says.
- Two containers under `mismatched_boxes` fail `ids` strictly. If they remain
  and are unambiguous, the boxes join, their text doesn't, and the failure stays
  listed.
- Repeated identical links apply once. Every link touching an endpoint with
  several partners is skipped, in any order. Independent links survive.
- Skipped values are listed as `verdict_not_applied` with their source.
- The second marker and box implementation in `chains.py` is gone. Page breaks
  select saved answers and build estimates from the same decision.

**Self-Check**

`tests/pydelity/verifying`, `assembling` and the comparison. Every difference
must trace to one of the four rules. Run each rule on fresh and saved answers,
before and after retries run out, with both `keep_page_furniture` settings and
links in different orders. `just lint-python`.

Results on 2026-12-31, run from the repository root:

- `compare.py behavior` covered 1,001 tests and cases, 2,683 public calls,
  12,642 requests, 81,018 files and 843 loaded folders. It found differences in
  27 cases, all in the new set `test_a_page_break_rule`, and none elsewhere.
- That set runs 17 verdicts in four ways: corrected on a retry, kept when
  retries run out, kept with the verifier on, and decided by the arbiter. Each
  runs as listed with `keep_page_furniture` off, then in reverse order with it
  on, and reruns both unchanged.
- The 27 cases come from eight verdicts, and each traces to a rule:
  - A marker with only a row, and furniture before or after the break, now fail.
    The judge or arbiter is asked again until the value is corrected or retries
    run out.
  - Competing links, within a field, across fields or with an unknown box, are
    skipped and listed.
  - A pair filed in both fields applies once, with no issue for the other entry.
  - A pair repeated in a field appears once in the joiner's prompt.
- For 6,000 random verdicts, every difference from 0.11.0 traced to a rule in a
  separate reading of them. Every value that passed the strict checks applied,
  and every skipped link or marker had a strict failure.
- The working copy resumed 51 folders saved by 0.11.0. Only verdicts with a row
  alone or a furniture link were asked for again, plus any chain whose prompt
  had listed a box twice. The estimate gave each request first, failures that
  had run out of retries stayed settled, and a further rerun sent nothing.
- All 25 mistakes planted in the changed code were caught by the random
  verdicts, and an unchanged copy passed. The existing tests in `verifying` and
  `assembling` caught three.
- The JSON schemas of all models are the same as before this step.
- `compare.py resources`: page passes, renders and timings are as after
  `DEV-006`. For 20 blank pages, first run 3.14 s, unchanged rerun 1.67 s,
  `load` 0.21 s.
- `compare.py code`: 58,078 code lines against 58,066 after `DEV-006`. Private
  names imported across modules rose from 399 to 402. The other measures are
  unchanged.
- The full suite gave 728 passed, and 124 doctests passed with 1 skipped. No
  existing test broke. Ruff, ty and interrogate passed from `.venv`, since the
  sandbox still blocks `just lint-python`.

**Implementation Notes**

- The only step meant to change results. In real use it can send extra requests
  for answers that newly fail. A saved 0.11.0 answer that now fails is asked for
  again.
- `_box_links` in `verifying/validators.py` reads both fields of a verdict
  together and says which links apply. `_marker_place_problem` says whether a
  marker is on an item or cell that exists. The checks and assembly use both.
- `verification.py`, `verifying/llm.py`, `assembly.py` and `replay.py` needed no
  change. They already call `run_checks` and `apply_verdict`, and runs and
  estimates already share `plan_breaks`.
- Assumption: every box a verdict names counts as a competitor, also one that
  the other page doesn't have or that is page furniture. So
  `c01 to c01, c01 to c09` joins nothing when `c09` doesn't exist.
- A failure that 0.11.0 already found keeps its name and wording, so saved
  answers that had it are not asked for again.
- The comparison tool has a new `--accept` option. It keeps the 2,222 reviewed
  differences in the git-ignored `accepted.json`. Later steps report only a new
  difference, or an accepted one that is gone.
- For Tester: the existing tests missed 22 of the 25 planted mistakes, so they
  barely cover the four rules. Cover each rule in the checks and in assembly,
  with links in both orders and both `keep_page_furniture` settings.
- For Documenter: `guides/assembly.md` lists the values assembly skips, without
  competing links. `guides/page-breaks.md` describes `mismatched_boxes` without
  the page furniture rule. The generated `reference/page-break-checks.md` has
  the earlier wording of `ids`, `furniture` and `markers`.

Corrections after the second verification:

- One `run_checks` call read the two pages' boxes and the verdict's links twice,
  each marker's place twice and the verdict's pieces six times, because every
  check worked them out for itself. `run_checks` now reads them once into
  `_Reading` and passes that to each check. A marker's place is worked out when
  the first check asks for it.
- Each side of a link also keeps the `details` key for its ID, so a failure no
  longer looks the ID up again.
- The reading lasts for one call. The judge's verdict, the verifier's, a
  correction and the arbiter's decision are each read on their own.
- Assembly needed no change. `apply_verdict` already reads the links and each
  marker once for a break.
- The nine checks are now private and take the reading. Most of the diff is
  these functions moving among the private ones.
- For Tester: `check_ids` and `check_joins` exist only for two existing tests.
  They can go once those tests call `run_checks`.

Results on 2027-01-02 on the final source, `97d6c70` plus the uncommitted change
to `verifying/validators.py`:

- Counted by call in `tests/pydelity/verifying` and `assembling/test_chains.py`,
  in about 260 check runs and 133 uses by assembly. In one check run, links,
  boxes and markers went from at most 2 readings to 1, pieces from 6 to 1, and
  the index of a page's items from 6 to 8 down to 1 to 3. The caption link check
  still builds it again for each link, which is outside this correction.
- The checks before and after this change gave the same failures, with the same
  order and wording, on 30,537 verdicts. These are the ones in the `verifying`
  and `assembling` tests and random variants of them, also on pages with added
  furniture tables and containers. Six mistakes planted in the new code were all
  caught.
- `compare.py behavior --ignore current.json` covered 2,875 tests and cases,
  18,951 public calls, 61,526 requests, 652,156 files and 3,055 loaded folders.
  It found the 1,996 accepted differences and no other.
- The full suite gave 735 passed on Python 3.13.9 and on 3.14.10. 125 doctests
  passed with 1 skipped on each. Ruff, ty and interrogate passed on `examples`,
  `scripts`, `src` and `tests`. The text that the reference page takes from each
  check is unchanged.
- `compare.py resources` was not run again, since no saved file, page pass or
  request changes.

### DEV-008 — Decide survey and page work once

`Status`: `DONE` `Depends On`: `DEV-004`, `DEV-005`, `DEV-006` `Acceptance`:
`AC-009`, `AC-011`, `AC-015`, `AC-016`, `AC-018`

**Goal**

The survey and page extraction each make one decision per input about what to
reuse, rebuild or request. Estimates, runs and reruns use it.

**Affected Area**

`surveying/survey.py`, `surveying/llm.py`, `surveying/facts.py`,
`extracting/extraction.py`, `extracting/agents.py`, and their estimators in
`pipeline/runner.py`.

**Expected Outcome**

- The planner returns the selected answers with their proof, the local work and
  the outstanding requests. The step doesn't look them up again.
- Survey ranges, clipped proposals, corrections, crops and unselected pages
  behave as in 0.11.0.

**Self-Check**

`tests/pydelity/surveying`, `extracting`, `test_context_window.py` and the
comparison, including changed settings, verification turned on, a missing or
edited crop and a page selection. `just lint-python`.

Results on 2026-12-31, run from the repository root:

- `compare.py behavior` covered 1,131 tests and cases, 3,625 public calls,
  14,912 requests, 96,405 files and 977 loaded folders. The only differences
  from 0.11.0 are the 2,222 accepted in `DEV-007`.
- 130 of the cases are new. They cover damaged, missing and edited pictures,
  before extraction and before a later step. They also cover pages rebuilt
  without a request, and resumed surveys that are cut again or stopped by a
  spending limit. The rest turn reviews on, or select pages after a change.
- Of 20 mistakes planted in the changed code, the comparison caught 18, and an
  unchanged copy passed. An existing budget test caught another, "recheck a new
  plan too". The last, "accept a review nothing proves", changes no result: the
  page then fails to build, and publication treats that as not current.
- The JSON schemas of all models are the same as before this step.
- `compare.py resources`: page passes and renders are as after `DEV-007`. For 20
  blank pages, first run 3.10 s, unchanged rerun 1.65 s, `load` 0.21 s.
- `compare.py code`: 57,633 code lines against 58,078 after `DEV-007` and 57,831
  in 0.11.0. Private names imported across modules fell from 402 to 401. The
  other measures are unchanged.
- The full suite gave 728 passed, and 124 doctests passed with 1 skipped. No
  existing test broke. Ruff, ty and interrogate passed from `.venv`, since the
  sandbox still blocks `just lint-python`.

**Implementation Notes**

- `plan_survey` always returns a plan. A new survey is a plan with one
  unanswered part, a resumed one has its saved parts, and a request that is too
  long is cut inside the same plan. `_finish_survey` is the only loop. The
  separate paths for new surveys, resumed surveys and page ranges are gone.
- The survey plan also gives its own price, so `estimate_survey` in
  `costs/budget.py` is gone.
- `prepare_prompts` returns one `PlannedPage` for every page of the PDF, with
  its evidence, inputs, saved answer and pictures. Extraction, estimates, the
  page-break step and unselected pages use it. `plan_pages` is gone.
- `pipeline/current.py`, `verifying/verification.py` and `extracting/prompts.py`
  changed to take the planned pages. `surveying/facts.py` and
  `extracting/agents.py` needed no change.
- One visible difference: a resumed survey whose saved request is now too long
  logs the existing "too long" message when it is first cut. 0.11.0 logged it
  only for a new survey. It is an INFO message, so the command line shows it
  only with `--verbose`. The comparison doesn't record log messages.
- `build_survey` stays only because `tests/pydelity/surveying/test_survey.py`
  imports it. `DEV-013` can remove it once Tester changes that test.
- Left for `DEV-012`: the survey and pages are still read again when they are
  published, and the supplementary sheets are still rendered a second time.
- For Tester: the existing tests caught 11 of the 20 planted mistakes. They
  missed eight that change a result: resuming a survey without checking it
  again, pricing a new survey like a resumed one, lost pictures of pages that
  aren't selected, and rebuilt pages that stay marked as pending. The other four
  are trusting saved pages without a check, trusting a missing supplementary
  view that wasn't confirmed, never reusing the review of a new answer, and
  planning without the marked sheets. Only the comparison covers these.
- For Documenter: nothing to change beyond the log message above, and only if a
  guide says when it appears.

### DEV-009 — Decide joins and text work once

`Status`: `DONE` `Depends On`: `DEV-006`, `DEV-007` `Acceptance`: `AC-009`,
`AC-011`, `AC-015`, `AC-016`

**Goal**

Arbitration, chains, outline, plain versions and translations follow the same
pattern as `DEV-008`.

**Affected Area**

`assembling/assembly.py`, `assembling/replay.py`, `assembling/llm.py`,
`assembling/wording.py`, `translating/translation.py`, and their estimators in
`pipeline/runner.py`.

**Expected Outcome**

- Compatible chain windows, partly usable batches and matching reviews are kept.
  Only outstanding texts are batched, in first-use order.
- Agent setup, retry order and result building are written once where these
  steps don't need to differ.

**Self-Check**

`tests/pydelity/assembling`, `translating`, `test_context_window.py` and the
comparison, including interrupted chains, changed batches, two languages and
styled text. `just lint-python`.

Results on 2027-01-01, run from the repository root:

- `compare.py behavior` covered 1,390 tests and cases, 5,921 public calls,
  23,988 requests, 184,807 files and 1,236 loaded folders. The only differences
  from 0.11.0 are the 2,222 accepted in `DEV-007`.
- 259 of the cases are new, and 2 of them skip themselves. They cover settings
  changed and changed back, requests that fail and limits that are reached while
  joining or writing texts, and edited or missing answers. They also cover pages
  read again, several batches, verdicts on good and failing answers, answers
  asked for again after their proof is damaged, chains built from several saved
  answers, and changes between pauses.
- The comparison doesn't record log messages, so a separate run compared them
  for 302 tests and cases. All 74,392 messages are the same. Only the order of
  messages from requests sent at the same time differs.
- Of 26 mistakes planted in the changed code, the comparison caught 24, and an
  unchanged copy passed. The other two change nothing in any case: pricing the
  texts again when nothing is left to send, and allowing for an outline after
  the decisions. The second could matter only for a heading outside the reading
  flow.
- The JSON schemas of all models are the same as before this step.
- `compare.py resources`: page passes and renders are as after `DEV-008`. For 20
  blank pages, first run 3.13 s, unchanged rerun 1.66 s, `load` 0.21 s.
- `compare.py code`: 57,211 code lines against 57,633 after `DEV-008` and 57,831
  in 0.11.0. Private names imported across modules fell from 401 to 399, and
  private attributes read across modules from 139 to 136. The other measures are
  unchanged.
- The full suite gave 728 passed, and 124 doctests passed with 1 skipped. No
  existing test broke. Ruff, ty and interrogate passed from `.venv`, since the
  sandbox still blocks `just lint-python`.

**Implementation Notes**

- Each stage of assembly and translation now returns its plan with the new
  answers in it. The document, the counts and the next stage read that plan, so
  the separate result types for chains, outlines, plain versions and batches are
  gone.
- `AssemblyPlan.estimate` and `TranslationPlan.estimate` price what each plan
  sends. The two estimators in `pipeline/runner.py` and the functions that
  measured each kind of request are gone.
- `ask`, `AnswerReview` and `save_reviewed` in `assembling/llm.py` hold the
  agent setup, the review and the order of saving for decisions, chains,
  outlines, plain versions and translations. Chains still save once, after all
  their windows.
- `PlannedBatch` in `assembling/wording.py` serves plain versions and
  translations. Each keeps its own instructions, answer format and checks.
- `utils/answers.py`, `utils/coroutines.py`, `assembling/prompts.py` and
  `translating/llm.py` also changed. Two private helpers are new: `_select_file`
  selects a saved file's answer with its review, and `_run_each` does the same
  work for each item under a limit.
- The estimate revised after the break decisions still doesn't allow for an
  outline or chain windows that a join can add, while the estimate before the
  step does. This is as in 0.11.0.
- Kept from 0.11.0: the log says "Assembly: wrote translation/plain-…" for the
  plain version of a translation, since assembly's agent writes it.
- Left for `DEV-012`: a saved answer in use is read again when it is published,
  because that read is what admits the file.
- For Tester: the existing tests caught 8 of the 26 planted mistakes. Of the 16
  that only the comparison caught, the ones that could repeat paid requests are:
  forgetting a matching review of a new batch or decision, forgetting saved
  translations, asking for saved plain versions again, and forgetting the
  windows of earlier answers. The ones that could hide or lose a result are:
  publishing joins before the decisions, publishing a batch without its new
  review, not linking a kept review to the file it came from, leaving out window
  reviews, and not holding a whole join for its review.
- For Documenter: nothing to change.

### DEV-010 — Decide schema and projection work once

`Status`: `DONE` `Depends On`: `DEV-002`, `DEV-005`, `DEV-006` `Acceptance`:
`AC-009`, `AC-011`, `AC-015`, `AC-016`, `AC-017`, `AC-019`

**Goal**

Schema proposal and projection follow the same pattern. `domain_schema.py`
decides once whether the schema is supplied, edited or generated.

**Affected Area**

`proposing/domain_schema.py`, `proposing/llm.py`, `projecting/projection.py`,
`projecting/llm.py`, and their estimators in `pipeline/runner.py`.

**Expected Outcome**

- The schema source is settled before any request that needs it. An edited
  proposal survives a pause, a failure and a resume, and is told apart from
  another PDF's proposal.
- Domain and coverage are rebuilt once from the selected answers.

**Self-Check**

`tests/pydelity/proposing`, `projecting`, `test_cli.py` and the comparison,
including an edited, reformatted, foreign, damaged and supplied schema, with and
without overwrite. `just lint-python`.

Results on 2027-01-01, run from the repository root:

- `compare.py behavior` covered 1,897 tests and cases, 10,200 public calls,
  35,466 requests, 313,552 files and 1,743 loaded folders. The only differences
  from 0.11.0 are the 2,222 accepted in `DEV-007`. It ran in three parts on the
  final code: the new cases, the other cases and the tests.
- 507 of the cases are new, and 9 of them skip themselves. They cover a proposed
  schema that was edited, reformatted, reordered, damaged, missing, linked,
  supplied or from another PDF, with and without overwrite. They also cover
  edits between pauses, requests that fail, limits, settings changed and changed
  back, verdicts on good and failing answers, spoiled files, lost uploads and
  documents with little to map.
- 14 more cases were added afterwards for mistakes the others missed: a saved
  answer whose review fails, and an answer file put back beside a later one.
  They show no difference either.
- The comparison doesn't record log messages, so a separate run compared them
  with the code before this step for 623 tests and cases. All the messages are
  the same, apart from file names and sizes that vary with each generated PDF.
- Of 18 mistakes planted in the changed code, the comparison caught 13. The
  other five change nothing in any case. Two repeat what the request's
  fingerprint or the reading of saved answers already checks. One needs a saved
  correction that holds `NaN`, and a run stops before saving one. One needs a
  window review kept from a different request, and one needs both forms of an
  answer to be usable at once. No sequence of runs tried here leads to either.
- The JSON schemas of all models are the same as before this step.
- `compare.py resources`: page passes, renders and bytes written are as after
  `DEV-009`. For 20 blank pages, first run 3.23 s, unchanged rerun 1.77 s,
  `load` 0.22 s. In the same run 0.11.0 took 8.85 s, 1.72 s and 0.22 s.
- `compare.py code`: 56,732 code lines against 57,211 after `DEV-009` and 57,831
  in 0.11.0. Private names imported across modules fell from 399 to 390, private
  attributes read across modules from 136 to 133, and session fields from 51
  to 48. The other measures are unchanged.
- The full suite gave 728 passed, and 124 doctests passed with 1 skipped. No
  existing test broke. Ruff, ty and interrogate passed from `.venv`, since the
  sandbox still blocks `just lint-python`.

**Implementation Notes**

- The outline, a proposed schema and a mapping each have one answer about the
  whole document. `DocumentRequest` in `assembling/llm.py` describes such a
  request, and `PlannedDocumentAnswer` in `assembling/replay.py` selects, sizes,
  asks for and reviews all three. The separate code for each is gone.
- `resolve_schema_source` still decides once whether the schema is supplied,
  edited or generated. That decision picks the request, its answer's model and
  its checks.
- Each window now asks for its own answer and review, and goes back into
  projection's plan. The plan's answers are what the domain and coverage are
  rebuilt from.
- `SchemaPlan.estimate` and `ProjectionPlan.estimate` price what each plan
  sends. The schema's estimator in `pipeline/runner.py` is gone.
- `assembling/assembly.py`, `assembling/wording.py`, `assembling/prompts.py`,
  `proposing/agents.py` and `pipeline/current.py` also changed.
- Kept from 0.11.0: the steps disagree on a saved answer that is due a review.
  The schema and projection set it aside in `current.json` until the review is
  in, while assembly and translation leave it listed. One line in
  `save_reviewed` holds this. Merging the two rules would change no published
  result in any case, but `AC-022` leaves the choice to the user. `DEV-012`
  replaces that part of the index, so ask then.
- Found in 0.11.0 and left as it is: when the schema verifier's correction still
  holds `NaN` or an infinity on its last attempt, the run stops with a plain
  `ValueError` ("Out of range float values are not JSON compliant") instead of
  one of pydelity's errors. It comes from hashing the outcome in
  `providers/ledger_model.py`.
- Left for `DEV-012`: the schema's caches in the session and the helpers in
  `pipeline/current.py` that trace where a proposed schema came from.
- For Tester: the existing tests caught 6 of the 18 planted mistakes. Of the
  seven that only the comparison caught, three could lose paid work or the
  user's file: overwrite deleting the proposed schema when it was also supplied,
  not linking a kept schema review to the file it came from, and accepting a
  schema that holds `NaN`. The others are recording that an answer from the text
  form saw the PDF, pricing a review as a new answer, and the two rules for
  setting a saved answer aside.
- For Documenter: nothing to change.

### DEV-011 — Keep one plan and one spending history

`Status`: `DONE` `Depends On`: `DEV-008`, `DEV-009`, `DEV-010` `Acceptance`:
`AC-010`, `AC-011`, `AC-014`, `AC-020`

**Goal**

One private plan covers approval, reservations and remaining work. One
reconciled history supplies every total.

**Affected Area**

`costs/budget.py`, `costs/accounting.py`, `costs/ledger.py`,
`providers/ledger_model.py`, `providers/uploads.py`, `pipeline/runner.py`, and
the cost figures in `api.py` and `report/`.

**Expected Outcome**

- The runner passes the guard and journal to the sender. A request is compared
  with its approval once per send, and each immutable part is hashed once.
- Lost, torn, restored and edited records lead to the same amounts, gaps,
  warnings and errors as in 0.11.0. Private forms that differ but give the same
  published result are merged.
- `Ledger.spent_usd`, `Ledger.unpriced_requests`, the separate charge list and
  the global ledger lock are gone.

**Self-Check**

`tests/pydelity/costs`, `providers`, `assembling/test_reruns.py`, `test_cli.py`
and the comparison. Damage made-up folders in each way listed in context section
5 and compare both versions. Check cancellation, interrupted streams, unpriced
replies, a failed journal write and nested splits. `just lint-python`.

Results on 2027-01-01, run from the repository root:

- `compare.py behavior` covered 2,525 tests and cases, 16,353 public calls,
  45,482 requests, 483,522 files and 2,371 loaded folders. The only differences
  from 0.11.0 are the 2,222 accepted in `DEV-007`. It ran in four parts on the
  final code, except that one comment changed after the spending cases ran.
- 518 of the cases are new and damage the spending records. They tear, remove,
  repeat, edit, reorder and restore rows, the checkpoint and the run record,
  then read, estimate, run under a limit and run again. They also cover requests
  with no answer, streams cut off, cancellation while waiting and while
  recording, writes that fail at each step, two answers during a failed write
  and unknown prices.
- 96 more cases cover a chain that stops early under a limit, and an upload that
  expires while a request is being recorded.
- The old and new plan gave the same answer at every step of 12,000 random
  sequences of planning, splitting, sending, retrying and finishing, 97,090
  results in all.
- Log messages are the same before and after this step in 950 tests and cases,
  about 100,000 messages, apart from the sizes of generated PDFs.
- Of 18 mistakes planted in the changed code, the comparison caught 12, the
  random sequences two more and the existing tests another two. The last two
  broke rules this step didn't change, and nothing tried here reaches them. One
  checks the limit again when an answer is recorded between a request's
  reservation and its sending. The other stops queued requests after a refusal
  or a cancellation.
- The JSON schemas of all models are the same as before this step.
- `compare.py resources`: page passes, renders and writes are as after
  `DEV-010`. For 20 blank pages, first run 3.05 s, unchanged rerun 1.70 s,
  `load` 0.21 s. In the same run 0.11.0 took 8.56 s, 1.68 s and 0.22 s.
- `compare.py code`: 56,553 code lines against 56,732 after `DEV-010` and 57,831
  in 0.11.0. Private attributes read across modules fell from 133 to 126,
  private names imported across modules from 390 to 389, and session fields from
  48 to 47. The other measures are unchanged.
- The full suite gave 728 passed, and 124 doctests passed with 1 skipped. No
  existing test broke. Ruff, ty and interrogate passed from `.venv`, since the
  sandbox still blocks `just lint-python`.

**Implementation Notes**

- `_Plan` in `costs/budget.py` holds the approved work, the costs held by
  running requests and the forecast of what is left. It replaces the grant, its
  two price lists and the separate count of reservations. The approval itself
  never changes.
- The run's settings, PDF, pages and ID are no longer compared again at each
  step. The run keeps its own copy of the settings, and no caller receives it.
  The confirmation callback gets a copy of the estimate, so editing it changes
  nothing.
- Approval now ends with the run's guard. Before, it was also withdrawn when the
  steps ended. Every step waits for its requests, so none is left to send then.
- `_Journal` in `costs/accounting.py` is opened once and passed to the estimate,
  the guard and the sender. Its one history supplies the limit, the run record
  and the progress messages.
- The sender compares a request with its plan once per send. Around the write
  that records the attempt it checks only what can change meanwhile: consent,
  the upload's expiry and where a text answer will be saved.
- Images and inline PDFs carry the hash made when they were rendered or opened,
  so sending them doesn't hash them again.
- `api.py` and `report/` needed no change. They already read the history from
  the run record.
- `extracting/extraction.py`, `extracting/rendering.py`, `surveying/survey.py`,
  `verifying/verification.py`, `projecting/decoding.py`, `utils/pdf.py`,
  `costs/schemas.py` and `pipeline/current.py` also changed.
- `compare.py` now keeps 0.11.0's records for named tests, so comparing in parts
  or with a planted mistake no longer records the same tests again.
- Left as it is: the checkpoint is written twice for each response, so the total
  written grows with the square of the number of requests. Changing that would
  change the file, which this step doesn't.
- For Tester: the existing tests caught 6 of the 18 planted mistakes. Of those
  they missed, these could cost the user money: going on after a request that
  ended without an answer, not repairing the records after a failed write,
  leaving later steps out of the forecast, and sending an upload that expired
  while waiting. The two rules that nothing reached also need a test.
- For Documenter: nothing to change.

### DEV-012 — Replace the folder index and the open-run session

`Status`: `DONE` `Depends On`: `DEV-011` `Acceptance`: `AC-004`, `AC-005`,
`AC-006`, `AC-009`, `AC-011`, `AC-013`, `AC-015`, `AC-017`, `AC-018`, `AC-023`

**Goal**

`pipeline/current.py` owns bytes and publication only. The runner orders the
steps and passes each what it needs. `load`, estimates and runs use the same
step decisions.

**Affected Area**

`pipeline/current.py`, `pipeline/runner.py`, `utils/files.py`,
`utils/answers.py`, `utils/pdf.py`, `api.py`, `report/`, and every module that
imports `pipeline.current`.

**Expected Outcome**

- `current.json` holds only `pdf_sha256`, `recover_obscured`, `owned_files`,
  `outputs` and `pending_writes`. A 0.11.0 folder is refused with an error that
  says to use a new folder.
- A replacement saves the index at most twice, identical bytes once, and an
  unchanged index never.
- `_Session`, its context variable, plan caches, repeated rereads and the
  separate `_load_*` checks are gone. `answer_file_name` lives in
  `utils/files.py`. No step is imported by shared code.
- A process killed at any write leaves the old or the new result, never a mix,
  and keeps every paid answer 0.11.0 keeps.
- The PDF, supplied schemas and files pydelity didn't write stay untouched.

**Self-Check**

The full suite, doctests and the comparison without `current.json`. Kill a
made-up run at each write, flush, rename and index save, then again during
recovery. Edit saved files into valid but wrong content and swap in results of
another PDF or permission. Check links and aliases. Confirm rewrites, bytes and
timings don't rise. `just lint-python`.

Results on 2027-01-01, run from the repository root:

- `compare.py behavior --ignore current.json` on the final code covered 2,871
  tests and cases, 18,941 public calls, 61,490 requests, 651,862 files and 3,051
  loaded folders. Of the 2,647 differences from 0.11.0, 2,222 were accepted in
  `DEV-007`. The other 425, in 43 cases, are new and accepted here. They are
  listed under Implementation Notes.
- 273 of the new cases change one saved file (missing, edited, respaced,
  replaced by another PDF's, a folder, a link or a second name), then load,
  estimate and run again. Others put another PDF's or another permission's
  folder in place, link each output, and put the PDF, the settings or the schema
  where a run writes.
- A made-up run was stopped after every write, flush, rename and index save, and
  again during recovery. Six kinds of run gave 3,386 distinct folder states, and
  5,888 stops were checked. Each loaded as the old or the new result, or as the
  same run's document before its translation, which 0.11.0 also shows. None
  failed to continue, mixed two runs or lost a file. At every request count, the
  same paid answers are sent again as in 0.11.0. This full check ran before the
  last two fixes below. A quarter of it ran again after them with the same
  outcome. Its script was not kept, and it left out the cases that Tester then
  found failing. The corrections below replace it.
- The costs logged before and during runs match 0.11.0 in all 2,156 cases
  but 19. Fifteen follow from the page-break decisions in `DEV-007`. In the
  other four, 0.11.0 was logged without the stand-in clock that lets the upload
  expire. Their results match when both versions use it.
- Of 27 mistakes planted in the new index code, the stopped runs caught 9, the
  comparison 7, the existing tests 2 and direct checks 8. The last one changed
  nothing, because every step's results already depend on the survey. The method
  and pattern it concerned are removed.
- `compare.py resources` shows no increase. A W-9 first run saves the index 52
  times and 796,749 bytes (68 and 1,136,366 in 0.11.0), an unchanged rerun 11
  times and 270,982 bytes (12 and 351,873). First runs of 5, 20 and 40 blank
  pages save it 46, 136 and 256 times (60, 180 and 340), and 0.57, 6.28 and
  23.39 MB (0.82, 8.86 and 32.84).
- For 20 blank pages, first run 2.77 s, unchanged rerun 1.54 s, `load` 0.11 s.
  In the same run 0.11.0 took 8.39 s, 1.66 s and 0.21 s.
- `compare.py code`: 54,196 code lines against 56,553 after `DEV-011` and 57,831
  in 0.11.0. The largest import cycle fell from 53 modules to none, private
  attributes read across modules from 126 to 6, imports inside functions from 11
  to none, session fields from 47 to none, and private names imported across
  modules from 389 to 376 (340 in 0.11.0).
- The full suite gave 728 passed, and 125 doctests passed with 1 skipped. No
  existing test broke. Ruff, ty and interrogate passed from `.venv`, since the
  sandbox still blocks `just lint-python`.

**Implementation Notes**

By far the largest step. The design allows no version that reads both layouts,
so it can't be split into parts that each work.

The user chose on 2027-01-01 to keep a saved answer listed as finished while a
review turned on later is pending, in every step. New answers are still set
aside until their review is in. Pages, page breaks and the survey keep what
0.11.0 does, which is to hold the result back until its review is in. This
assumes the choice was about the answer files, as the question was.

- `pipeline/current.py` has 1,870 lines, down from 4,609. It knows file names,
  bytes, digests and dependencies, and nothing about what a step's result means.
  Each step decides whether its own saved work still fits, and `load`, estimates
  and runs call the same functions.
- Accepted differences from 0.11.0 besides the page-break decisions. None sends
  more requests.
  - After files were copied in from another folder, the warning about a verdict
    says what is wrong with it. 0.11.0 gave only the file's name when the file
    could be read. The code, the file it names and the number of warnings are
    the same. The guides promise those and not the wording.
  - When an image that pydelity didn't write is in the way, a run stops before
    it changes any file. 0.11.0 first rewrote the pages before that one. The
    design asks for this check before any change.
  - `domain.json` and `domain_coverage.json` are always replaced together, which
    the design also asks for.
  - Three others that were listed here are corrected. See Corrections after
    testing.
- After a failed rename or index save, nothing more is written until the folder
  is opened again, as the design asks. 0.11.0 went on writing.
- Correction to `DEV-011`. It removed a wait between recording a request and
  sending it. A run canceled at that moment could leave the request listed as
  unresolved, though it was never sent. It happened in 9 of 24 tries under load.
  The wait is back in `costs/accounting.py`, and 24 of 24 tries match 0.11.0.
- The comparison of logged costs found one more mistake, in this step's own
  code. With a changed or missing `pdf_survey.json`, a rerun of selected pages
  expected $4.57 instead of $0.83, and could have stopped at `max_cost` for
  nothing. An estimate now counts an unselected page only when it fits the saved
  survey.
- `load` leaves out a page whose figure image is missing or changed, as in
  0.11.0. It raises an error for a malformed `domain.json` or
  `domain_coverage.json`, which 0.11.0 leaves out. See Corrections after
  testing.
- Dropped because nothing reaches them: two errors in `load` about a survey or
  recovery permission that no longer fits, and its branches for other major
  schema versions.
- For `DEV-013`: `build_survey` and `write_text_atomic` are kept only because
  tests import them. `utils/check_retries.py`, `providers/ledger_model.py` and
  `costs/accounting.py` still name a step's or the pipeline's types for type
  checking only.
- For Tester: the existing tests caught 2 of the 18 planted mistakes tried on
  them. These rules could cost the user money or results and need tests: a file
  that pydelity didn't write or that was edited is never replaced, an input is
  never overwritten, a link is never followed, earlier spending is kept when
  another PDF uses the folder, nothing is written after a failed save, a run
  canceled while a request is recorded leaves no open request, and the estimate
  after a changed survey.
- For Documenter: `current.json` is described in `first-survey.md`,
  `domain-schema.md`, `outputs.md`, `python.md` and `reruns.md`. The Python
  reference has to be generated again for the new `load` docstring. It still
  says that a missing figure image raises an error.

**Corrections after testing**

Tester stopped runs at four points and found that an unfinished write in
`current.json` gave more authority than the one staged file it records. The
earlier check missed this. It never changed the index, never opened a recovered
run over a stopped one, and looked at results but not at which files were
staged.

- The name of a staged file must be its destination followed by the temporary
  suffix. An index with any other name is refused and nothing is changed.
- A recovered run settles only `uploads.json` in the main folder and, for the
  same PDF, the facts, the survey and the report that depends on them. Other
  unfinished writes and their staged files stay as the ordinary run left them.
- `domain.json` and `domain_coverage.json` are staged together when either
  changes, and an index that lists only one of them is refused. After a stop
  between the two renames, neither is shown and both are merged again from the
  saved answers.
- Each rename, deletion and new folder is followed by a sync of its folder,
  except on Windows, which has no such call. `costs/accounting.py` uses the same
  function.
- Assembly reuses a document only while its translations still follow from their
  saved answers. Otherwise it writes the document again and says `completed`, as
  in 0.11.0. Runs, estimates and `load` now ask the same function,
  `is_current_translation`. Before, `load` could hide a document that a run
  called `reused`.
- Projection merges again after a changed schema and says `completed`. It had
  checked that the saved values fit, but not that they were made from the new
  notes.
- `overwrite` keeps the answer files of another PDF and warns about them, as in
  0.11.0.

Results on 2027-01-02, all on the final source:

- The full suite gave 732 passed on Python 3.13.9 and on 3.14.10, including
  Tester's four new interruption tests. 125 doctests passed with 1 skipped on
  each. Ruff, ty and interrogate passed on `src`.
- `.cache/release_comparison/stops.py` is new and kept. It stops a made-up run
  after every rename, sync, deletion and new folder, also with a temporary file
  cut short, then loads and finishes each folder. All 768 of its tests passed.
  They cover 670 stopped folders from four kinds of run, 1,580 second stops
  while the next run puts the folder right, 182 changes that fail, 170 stopped
  runs followed by a recovered run on the same or another PDF, and 16 malformed
  pending names.
- In those stops, no file that pydelity didn't write changed, no result mixed
  two runs, and only requests whose answer wasn't saved yet were sent again. An
  answer file that is staged but not yet renamed is dropped, as the design says,
  so its requests are sent again. 0.11.0 drops it too.
- `compare.py behavior --ignore current.json` covered 2,872 tests and cases,
  18,945 public calls, 61,499 requests, 651,957 files and 3,052 loaded folders.
  684 of the 2,647 differences accepted before are gone. Of the 1,971 that
  remain, 1,898 follow from the page-break decisions in `DEV-007`. The other 73,
  in eight tests or cases, are the ones listed under Implementation Notes and
  the content of `current.json` itself where a case reaches it through a link.
- Three of Tester's new tests are left out of that comparison, because they stop
  a separate process whose clock can't be fixed. With times and run IDs
  replaced, they differ only in the wording of the error for a malformed index.
- `compare.py resources` gives the same counts as in `DEV-013`. For 20 blank
  pages, first run 3.08 s, unchanged rerun 1.64 s and `load` 0.12 s. In the same
  run 0.11.0 took 8.88 s, 1.73 s and 0.23 s.
- Not checked: a power failure, which stopping a process can't show. Windows,
  which needs CI. The wheel, `scripts/smoke_installed_wheel.py` and the docs
  build were not run again after these corrections.

Malformed projection files, settled by the user and the Damage section on
2027-01-02:

- `load` raises `OutputError` naming `domain.json` or `domain_coverage.json`
  when that file is shown but isn't UTF-8, JSON or its model. Each file is
  checked on its own, so a missing or outdated partner doesn't hide the damage,
  and `domain.json` is named first when both are malformed. Otherwise a missing
  or outdated file still gives `None` for both.
- The cause was in `_load_domain` in `pipeline/runner.py`. It was the only
  reader of a shown result that didn't call `_check_readable` when its step
  could not use the file. The other seven already did.
- The docstrings of `load` and `load_run` name both files and say when the pair
  or a page is left out. They no longer say that another major schema version
  raises an error, because neither version does that for a file that was
  changed.
- Estimates, reuse and repair are unchanged.

Results on 2027-01-02 on the final source, `e6ed809` plus the uncommitted change
to `api.py` and `pipeline/runner.py`:

- `.cache/release_comparison/damage.py` is new and kept. It damages the saved
  files of made-up runs in 248 ways on each version, loads each folder and
  checks that `load` changed no file and that no error repeats words put in the
  file. Each projection file is tried untouched, malformed in six ways and
  missing or outdated in five, in every combination with the other. The rest are
  the eight other saved files, a recovered folder, page images, and a malformed
  pair behind a changed input. On the working copy it also checks that a
  malformed pair that is withdrawn or not recorded is ignored.
- 112 of the 248 differ from 0.11.0. All have a malformed projection file, and
  the error names it. The other 136 match, including missing and outdated pairs,
  and pages with a missing or changed image. Half a pair was never returned.
- After each of 12 malformed files, an estimate expected no cost, and `project`
  rebuilt the same pair with no request.
- The full suite gave 732 passed on Python 3.13.9 and on 3.14.10. 125 doctests
  passed with 1 skipped on each. Ruff, ty and interrogate passed on `examples`,
  `scripts`, `src` and `tests`.
- `compare.py behavior --ignore current.json` covered the same 2,872 tests and
  cases as above. Eight differences are new, in the four cases that cut a
  projection file short and then load it. They are now accepted, which makes
  1,979 in all. No other result changed.
- `stops.py` passed all 96 of its tests. They ran in one part, which covers
  every stopped folder. The 768 above is eight times 96, which fits a run in
  eight parts. The sample of second stops depends on the number of parts and was
  not counted this time.
- `compare.py resources` was not run again. A current pair is loaded as before,
  and the new check reuses bytes already read. The limits listed above still
  hold for power failures, Windows, the wheel and the docs build.
- No existing test covers these errors. `AC-024` asks for permanent ones.

Corrections after the second verification:

- `load` left out a projection file that holds a bare `NaN`, `Infinity` or
  `-Infinity`. Pydantic's parser takes these three words as numbers, so the file
  counted as well formed. `parse_model` in `utils/files.py` now also parses the
  text with them turned off for `domain.json` and `domain_coverage.json`. Quoted
  words and large numbers such as `1e999` are still accepted.
- The other saved files are still left out when they hold such a word, as in
  0.11.0. `AC-013` approves the named error for the projection pair only.
  pydelity never writes these words itself.
- The folder decodes each saved JSON file once per call and keeps the model, or
  what is wrong with it, and the digest. The bytes are dropped after that. For a
  file that the call wrote itself it keeps only the digest, and reads the file
  back if a step asks for its model.
- `plan_write` no longer repeats its own check. Links and supplied inputs are
  compared once for each path in a call, and its file status is still read
  before every write. Temporary files have new random names and are opened so
  that an existing file is never replaced, so they aren't checked again.
- The warning about `document.json` on a failed run is gone. Assembly gave it
  before it had made a new document. It now leaves the warning to the save when
  the pages behind the document are new, as 0.11.0 does.
- `domain.json` is saved before `domain_coverage.json`, so their two warnings
  come in the same order as in 0.11.0.

Results on 2027-01-02 on the final source, `480a57c` plus the uncommitted
changes to `assembling/assembly.py`, `pipeline/current.py`,
`pipeline/runner.py`, `projecting/projection.py`, `surveying/facts.py`,
`surveying/survey.py` and `utils/files.py`:

- The full suite gave 735 passed on Python 3.13.9 and on 3.14.10, including
  Tester's test of a bare `NaN`. 125 doctests passed with 1 skipped on each.
  Ruff, ty and interrogate passed on `examples`, `scripts`, `src` and `tests`.
  After the later change to the order of the pair, Ruff and ty ran again on
  `src` only.
- `damage.py` now also puts the three words, bare and quoted, in each of ten
  saved files. It covers 311 cases on each version, and 121 differ from 0.11.0.
  All of those have a malformed projection file, and the error names it. Run it
  in one process for each version, because parallel workers overwrite each
  other's results.
- On a made-up `project` of the scanned fixture, the folder held no bytes at the
  end (15 buffers and 244,903 bytes before). Links were checked 107 times (234
  before) and destinations 100 times (158 before), three of them for
  `domain.json` (4 before). It compared no file with the supplied inputs by
  identity (47 times before). `load` decoded each file once, also in a damaged
  folder.
- With a temporary check that fails when a step changes a model the folder
  keeps, all 728 tests in `tests/pydelity` passed. This ran before the change to
  the order of the pair.
- `stops.py` passed all 96 of its tests in one part.
- `compare.py behavior --ignore current.json` covered 2,875 tests and cases,
  18,951 public calls, 61,526 requests, 652,156 files and 3,055 loaded folders.
  1,996 differences from 0.11.0 are accepted, against 1,979 before. 1,898 follow
  from the page-break decisions in `DEV-007`. The other 98 are:
  - 41 in the three copied-folder cases. All come from the wording of the
    verdict warning described under Implementation Notes. The `document.json`
    warnings and the order of the pair's warnings now match.
  - 34 in the eight tests and cases that read or repair a malformed projection
    file. 18 of them are in Tester's three newest tests, which 0.11.0 fails.
  - 15 where an image that pydelity didn't write stops a run before any change.
  - 8 in the content of `current.json`, in the case that reaches it through a
    link.
- `compare.py resources` gives the same counts as before, except that a W-9
  first run saves 797,223 bytes of index, 474 more than listed above. For 20
  blank pages, first run 2.95 s, unchanged rerun 1.59 s and `load` 0.12 s. In
  the same run 0.11.0 took 8.57 s, 1.68 s and 0.21 s.
- `compare.py code`: 54,313 code lines against 57,831 in 0.11.0.
- Not checked: the limits listed above for power failures, Windows, the wheel
  and the docs build.

### DEV-013 — Remove what is left over and measure the result

`Status`: `DONE` `Depends On`: `DEV-012` `Acceptance`: `AC-005`, `AC-006`,
`AC-010`, `AC-011`, `AC-012`, `AC-013`, `AC-014`, `AC-021`, `AC-023`, `AC-025`

**Goal**

Remaining duplication and unused code are gone, and the result is measured
against 0.11.0.

**Affected Area**

All of `src/pydelity/`, plus `scripts/generate_reference_docs.py` where it
imports something that moved.

**Expected Outcome**

- No import cycle, function-local import or cross-module private call remains
  without a recorded reason.
- Each special case in the audited areas has a comment naming the wrong result
  it prevents.
- The plan records before and after figures for code, saved and session state,
  coupling, repeated work and time. Any area that didn't improve has its reason.

**Self-Check**

Python 3.13 and 3.14 suites, `just test`, `just lint-python`, `just build`,
`scripts/smoke_installed_wheel.py`, `just docs-build` on the current pages and
the full comparison. Windows can only be checked in CI after the user pushes.

Results on 2027-01-01, run from the repository root before the corrections after
testing. `DEV-012` has the results after them, on 2027-01-02:

- The full suite gave 728 passed on Python 3.13.9 and on 3.14.10, and 125
  doctests passed with 1 skipped on each. No existing test broke. In the form
  `just test` uses, coverage is 89%, against 88% in 0.11.0. The badge was not
  rewritten.
- `compare.py behavior --ignore current.json` covered 2,871 tests and cases,
  18,941 public calls, 61,490 requests, 651,862 files and 3,051 loaded folders.
  It found the differences accepted in `DEV-007` and `DEV-012` and 13 others.
  - Eight are in the one case that reaches `current.json` through a link, so its
    content is compared there. `run.json` now lists `schema_proposed.json` among
    its inputs. An edit to that file is still allowed, and the cases that edit
    it give the same results as before. Accepted in place of that case's eight
    earlier differences, so the total is still 2,647.
  - Five were `report.html` missing in two cases. `compare.py code`, started
    during the run, replaced the copy of the source that the run was reading.
    Both cases match when run again. Run one `compare.py` at a time.
- The costs logged before and during runs match 0.11.0 in 2,141 of 2,156 cases.
  The other 15 follow from the page-break decisions in `DEV-007`.
- A quarter of the stopped-run check from `DEV-012` ran again: 698 stops in
  normal runs and 891 during recovery. Each loaded as the old or the new result,
  or as the document before its translation, and each continued. The full check
  in `DEV-012` replaces this.
- `uv build` and `twine check --strict` passed, and
  `scripts/smoke_installed_wheel.py` passed 19 of 19 checks on that wheel.
- The docs build passed on the current pages, with links checked in 44 pages. It
  ran in a scratch copy with Node 24.22.3, because the installed 22.23.3 is too
  old for it. The reference pages generated before and after this step are
  identical, and so are the JSON schemas of all models.
- Ruff, ty and interrogate passed from `.venv` on `examples`, `scripts`, `src`
  and `tests`. The `just` recipes themselves can't run in the sandbox.
- Not checked: Windows, which needs CI.

**Corrections after the second verification**

Tester found private members that modules used on other modules' objects. Each
is now a plain function in the module that owns the type, and nothing else calls
the member.

Results on 2027-01-02, all on the final source:

- No module uses another module's private member. There were 160 uses of 14
  names, and `_outcomes` through a protocol. Three members of libraries are
  left: `_mupdf`, `_asdict` and `_replace`. `code_size.py` counts only private
  names of modules, so it gave 0 before this correction too.
- The package exports the same 52 names, its classes have the same public
  members, and the JSON schemas of all models are the same as at `e90f2fa`. The
  generated reference pages are identical.
- With the renames undone, the code outside the five modules that own the types
  is the same as at `e90f2fa`, apart from the registrations below, one local
  variable, one type annotation and the protocol that they replace. No message
  changed.
- The full suite gave 735 passed on Python 3.13.9 and on 3.14.10, and 125
  doctests passed with 1 skipped on each. Ruff, ty and interrogate passed on
  `examples`, `scripts`, `src` and `tests`.
- `compare.py behavior --ignore current.json` covered 2,875 tests and cases,
  18,951 public calls, 61,526 requests, 652,156 files and 3,055 loaded folders.
  It found only the 1,996 differences accepted before.
- `stops.py` passed all 96 of its tests in one part.
- `compare.py resources`: for 20 blank pages, first run 2.82 s, unchanged rerun
  1.58 s and `load` 0.12 s. In the same run 0.11.0 took 8.60 s, 1.67 s and 0.21
  s. The function calls cost no measurable time.
- `damage.py` gives the same results for all 311 damaged folders as before this
  correction.
- `uv build` and `twine check --strict` passed, and
  `scripts/smoke_installed_wheel.py` passed 19 of 19 checks on that wheel. The
  docs build passed in a scratch copy, with links checked in 44 pages.
- The functions and their imports add 178 code lines. They add 67 imported names
  and no pair of modules. That is the cost of having no private call left
  without adding a public name to a class that users receive.
- Not checked: Windows, which needs CI.

Before and after, counted with the audit's rules. Code lines, all lines, saves,
bytes, times and private members were measured again on 2027-01-02 after all
corrections. The counts of imported names, fields and pairs of modules are from
before them:

| Measure                                            | 0.11.0  | Now     |
| -------------------------------------------------- | ------- | ------- |
| Code lines                                         | 57,831  | 54,501  |
| All lines                                          | 102,391 | 100,326 |
| Modules in the largest import cycle                | 53      | none    |
| Private names imported across modules              | 340     | 0       |
| Private attributes read through modules            | 143     | 0       |
| Private members used on other modules' objects     | 179     | 3       |
| Imports inside functions                           | 12      | 0       |
| Pairs of modules where one imports the other       | 789     | 768     |
| Names imported across modules                      | 2,285   | 2,286   |
| Fields of the open-run session                     | 51      | 0       |
| Fields on classes whose objects change             | 380     | 327     |
| Context variables                                  | 5       | 3       |
| Top-level fields of `current.json`                 | 9       | 5       |
| Saves of `current.json`, first run, 20 blank pages | 180     | 136     |
| Megabytes written to it in that run                | 8.86    | 6.28    |
| Page passes in that run                            | 40      | 20      |
| Page renders in that run                           | 116     | 40      |
| Walks over the scan's projection answer, first run | 4       | 1       |
| Walks over that answer, rerun and `load`           | 3       | 1       |
| First run of 20 blank pages, seconds               | 8.60    | 2.82    |
| Unchanged rerun, seconds                           | 1.67    | 1.58    |
| `load`, seconds                                    | 0.21    | 0.12    |

Code lines by audited area:

| Area                                                  | 0.11.0 | Now   |
| ----------------------------------------------------- | ------ | ----- |
| Saved work: `pipeline/current.py`, `utils/files.py`   | 3,509  | 1,279 |
| Visible evidence: `utils/visibility.py`               | 1,883  | 1,788 |
| Evidence and coverage: `projecting/support.py`        | 1,267  | 1,277 |
| Saved answers: `utils/answers.py`, `check_retries.py` | 1,211  | 827   |
| Fingerprints: `utils/fingerprints.py`                 | 216    | 340   |
| Orchestration: `pipeline/runner.py`                   | 2,859  | 2,594 |
| Spending: `costs/`                                    | 2,587  | 2,594 |

What didn't improve, and why:

- `projecting/support.py` has 10 more code lines. Its gain is in repeated work.
  The types that keep what matching found in a place cost about what they save.
  Every row of the audit's coverage table still prevents a wrong result, so no
  distinction was dropped.
- `utils/fingerprints.py` has 124 more, `assembling/` 130, `verifying/` 146 and
  `extracting/` 80. They took over decisions that `pipeline/current.py`,
  `utils/answers.py` and the separate schema requests made before, and hold the
  types that replaced text built in place. The package as a whole has 3,330
  fewer code lines, so the savings aren't only moved code.
- `costs/` is almost the same size. Typed targets replaced identities that were
  read from display text, which added as much as the simpler plan removed. Every
  kind of gap in the spending history was kept. Reporting fewer is trade-off 3,
  which isn't approved.
- The number of names imported across modules is flat. Making 264 shared names
  public removes the private ones without lowering coupling. The cycle, the
  session and the pairs of modules are where coupling fell.
- `cost_state.json` is still written twice per response. The scope doesn't ask
  for less.
- An unchanged rerun still draws each page once to compare its evidence.
  Trusting a saved image instead is trade-off 6, which isn't approved.
- The run's own state went from 32 to 36 fields, because it now holds what the
  steps used to share through the session.

**Implementation Notes**

- Removed what nothing reaches or what had no effect, among them a second write
  of an unchanged domain file, a branch for evidence that assembly never sends
  and three checks that an earlier one already makes. With a log message in each
  branch believed unreachable, the full suite reached none of them.
- Repeated rules now have one definition: which display settings hide a field,
  how the ledger is opened and which errors mean unreadable model output.
- About 60 comments name the wrong result that a special case prevents. Four
  read-only reviews of the audited files found the missing ones.
- Functions that replaced private members of objects that users receive:
  `for_display` and `display_message` in `errors.py`, `with_condition` and
  `failure_condition` in `review.py`, `is_incomplete`, `is_uncertain`,
  `caller_estimate`, `conditional_estimate`, `planned_growth`, `planned_work`
  and `with_work` in `costs/schemas.py`, `config_file` and `with_config_file` in
  `config/schemas.py`, and `language_key`, `batch_language` and `without_texts`
  in `assembling/schemas.py`. The package exports none of them.
- Each step registers its saved files with `recorded_outcomes` in
  `utils/fingerprints.py`, right after the class, so the selection rule still
  imports no step. All 11 kinds are registered. A kind that isn't now raises
  `NotImplementedError`. Before, its saved answers looked unusable.
- The five text-only answer classes that name their saved form do so as
  `saved_as`. Users never receive these classes, and the JSON schemas that the
  models see are unchanged.
- Imports for type checking only, which never run: `providers/uploads.py` and
  `providers/ledger_model.py` name each other's types. `costs/accounting.py`,
  `providers/ledger_model.py`, `utils/pdf.py`, `projecting/decoding.py` and
  `assembling/prompts.py` name a later module's. Removing them would mean weaker
  types.
- For Tester: `build_survey`, `open_pdf` and `write_text_atomic` exist only for
  the tests, as do a `SpendGuard` without a journal, `reserve` without an
  invocation, and rendering without a source or a view. They can go once the
  tests stop using them.
- For Tester: the existing tests don't notice when these rules are removed. A
  page range that was cut again asks for a new review. Form fields are drawn
  after other annotations. A page whose review changed is outdated when the PDF
  isn't at hand. The forecast from before a cut is kept.
- For Tester: `test_two_async_surveys_on_different_folders_run_in_one_loop`
  needs two requests to overlap within 2 seconds. It failed twice while other
  heavy work was running and passed in every run on an idle computer.
- For Documenter: the reference pages need no change from this step.
- For Auditor: `.standards/CONTEXT.md` describes 0.11.0 and still names
  `plan_pages` and private helpers that are now public.
- Seen and left alone, since it is an unrelated defect also in 0.11.0: a schema
  reviewer's last correction that holds `NaN` stops the run with a plain
  `ValueError`.

## Plan Notes

- Project references: `NONE`.
- Baseline on 2026-12-31 before any change, at `2828d50` with the two
  uncommitted workflow records:
  `.venv/bin/python -m pytest -p no:cacheprovider -n 6 -q tests` from the
  repository root gave 728 passed in 107.70 s.
- Every step also runs the full test suite and records the result.
- Formal tests belong to Tester. If an approved change breaks an existing test,
  record the test and the reason here and leave it unedited. Any other failing
  test is a defect in the step.
- The suite covers parts of `support.py`, `accounting.py` and `ledger.py`
  poorly, so passing tests alone don't complete the steps that change them.
- Outside this plan: `AC-001` to `AC-003` are met by the design. `AC-024`
  belongs to Tester. `AC-026` needs the user's approval of documents and spend.
  `AC-027`, including the generated reference pages, belongs to Documenter.
- Approving this plan also approves the folder name
  `.cache/release_comparison/`. No other new setting, option, field, hint,
  review issue, file or folder name is planned. Ask before adding one.
- No step sends a live request, commits, or touches `data/` or
  `pydelity-output/`.

### Suspended Assignment 1

`Recovery Frame`: `2` `Recovery Reason`:
`The design's Damage section says load raises named errors for a missing figure image and a malformed domain.json or domain_coverage.json, but 0.11.0 leaves these results out and AC-013 requires the same behavior.`
`Purpose`: `CORRECTION` `Target`:
`The saved-work defects of recovery frame 1, in DEV-012.` `Assessed Inputs`:
`7d2ff86 plus src and scripts 9c00453b3955, test_api.py 0206d30d11ff, scope 47ed3c3e1a1e, specs 08de0c29e445, context c27178c68bac`
`Next Action`:
`Apply the corrected Damage rule for load. If it matches 0.11.0, change no code and record it in DEV-012. Otherwise change load and rerun the affected checks. Then set DEV-012 to DONE and the plan to COMPLETE, run check, pop frame 1 and resume TESTING.`

Resumed and finished on 2027-01-02. The corrected rule differs from 0.11.0 for
malformed projection files only, so `load` changed there. `DEV-012` has the
results. The scope, the context and `test_api.py` are unchanged since this
entry.

### Corrections after the second verification

Tester's report at `480a57c` has five open findings for Developer. They are
corrections within the approved plan, so the plan needs no new approval. Each
reopened step covers its findings, in this order:

1. `DEV-012`: `load` leaves out a projection file that holds a bare `NaN`, which
   is the active recovery frame. Saved JSON is decoded more than once and its
   bytes are kept, and `plan_write` checks one path twice. Files copied without
   their index give a warning on a failed run that 0.11.0 doesn't give.
2. `DEV-007`: one `run_checks` call resolves the same marker places and box
   links twice.
3. `DEV-013`: private members are still used across modules, which the design
   doesn't allow.

All three were finished on 2027-01-02. `DEV-012` was committed as `97d6c70` and
`DEV-007` as `e90f2fa`. `DEV-013` is in the working tree.
