# Project Context

## Project Baseline

pydelity 0.11.0 is a typed Python library and CLI that turns any PDF into page
files, a connected document and a populated, document-specific JSON Schema with
provenance. This brownfield baseline describes the released source. `src/` has
not changed since `7650171` (PR #57). The release is `86e174a` and the audited
head is `d3922cf`.

The last cycle took `src/` from 0.10.0 (`8230ca6`) to 0.11.0 with 39,424 lines
added and 11,617 removed, a net **27,807**. Tests grew by 3,796 net lines. The
package now has 106 modules and 102,391 lines, of which 57,831 are code and
31,544 are docstrings.

The growth came in rounds of review and repair. The history before the squash
(`8230ca6..91d0c6f`, 207 commits, 149 touching `src/`) shows
`pipeline/current.py` changing in 83 commits, going from 861 lines on 2026-12-18
to 4,997 on 2026-12-27 and 4,640 at release. Many safeguards answer one of the
45 findings of the implementation review, cited below as `F-NNN`. Each records a
concrete failure, usually reproduced offline. They explain why a safeguard
exists, without showing that its present form is the only way to prevent the
failure.

This file separates four things: what the user decided, what the public docs
promise, what is a design choice open to revision, and what is only a property
of the current code.

## Stack and Tooling

- `pyproject.toml`, `uv.lock` and `.python-version` define a setuptools build
  and a locked uv environment. Python 3.13 and 3.14 are supported and tested in
  CI. Windows matters. PyMuPDF 2.x is the accepted AGPL dependency and is not
  safe across threads, so its calls run on one worker thread (`PdfWorker`).
- Typer, Pydantic v2, pydantic-settings, PydanticAI (Anthropic, Google, OpenAI),
  genai-prices, langcodes and loguru.
- Ruff (88 columns, `max-complexity = 10`), ty and interrogate at 100% docstring
  coverage, including private and nested functions. The complexity limit and the
  docstring rule both shape the code. There are 1,910 private functions out of
  2,703, and docstrings take 31% of all lines. `src/` has 71 `PLR0913` waivers
  (too many arguments) and 11 `PLC0415` (imports inside functions).

## Structure and Boundaries

Paths are relative to `src/pydelity/` unless stated otherwise.

- `api.py`, `cli.py` — 52 public names, async functions with an `a` prefix and
  sync wrappers, sync-only `load`.
- `pipeline/runner.py` — planning, pauses, estimates, step order, `load`.
- `pipeline/current.py` — what counts as a current saved result, and the checks
  around writing one. Most importers call it `publication`. The ledger and
  `cost_state.json` are written by `costs/`.
- `surveying/`, `extracting/`, `verifying/`, `assembling/`, `translating/`,
  `proposing/`, `projecting/` — the seven steps, in run order.
- `costs/`, `providers/` — estimates, spending limit, accounting, requests.
- `utils/` — shared pieces, including `answers.py`, `check_retries.py`,
  `files.py`, `fingerprints.py`, `pdf.py` and `visibility.py`.
- `report/`, `review.py` — the HTML report and the review list.

Main concentrations. Coverage is from the full offline suite (see Testing).
"Commits" counts the last cycle's commits that touched the file.

| Module                      | Lines | Code  | Commits | Line % | Branch % | Functions never run |
| --------------------------- | ----- | ----- | ------- | ------ | -------- | ------------------- |
| `pipeline/runner.py`        | 5,257 | 2,859 | 50      | 96.0   | 89.9     | 0 of 108            |
| `pipeline/current.py`       | 4,640 | 3,425 | 83      | 81.1   | 68.5     | 13 of 232           |
| `assembling/chains.py`      | 4,656 | 2,431 | 27      | 90.1   | 80.0     | 2 of 128            |
| `assembling/assembly.py`    | 3,967 | 2,544 | 31      | 95.0   | 85.3     | 2 of 112            |
| `costs/budget.py`           | 2,360 | 1,419 | 23      | 92.4   | 80.0     | 3 of 74             |
| `utils/visibility.py`       | 2,328 | 1,883 | 21      | 80.8   | 67.3     | 30 of 121           |
| `projecting/merging.py`     | 2,259 | 1,123 | 10      | 92.0   | 84.5     | 1 of 56             |
| `providers/ledger_model.py` | 1,807 | 1,212 | 20      | 91.6   | 77.9     | 1 of 55             |
| `projecting/support.py`     | 1,648 | 1,267 | 9       | 76.2   | 60.8     | 6 of 61             |
| `utils/answers.py`          | 1,206 | 868   | 12      | 92.5   | 80.6     | 0 of 48             |
| `assembling/replay.py`      | 1,085 | 862   | 3       | 85.6   | 65.3     | 3 of 46             |
| `costs/accounting.py`       | 942   | 695   | 10      | 63.4   | 42.4     | 8 of 40             |

### Dependencies

Measured over every runtime import, including those inside functions:

| Fact                                  | 0.10.0 | 0.11.0 |
| ------------------------------------- | ------ | ------ |
| Modules                               | 94     | 106    |
| Modules in the largest import cycle   | none   | 53     |
| Private names imported across modules | 1      | 341    |
| Imports inside functions              | 0      | 12     |

- `pipeline/current.py` is the hub of the cycle. Ignoring imports of that one
  module leaves a single four-module cycle (`extracting.agents`,
  `providers.factory`, `providers.ledger_model`, `utils.answers`).
- 26 modules import `pipeline.current`, and it imports 29, eight of them step
  modules inside functions. Other modules use 98 of its names, 75 of them
  private. The most used are `authorized`, `_plan_write`, `select_outputs` and
  `page_prompts`.
- `utils/files.py` and `pipeline/current.py` call into each other for reads,
  writes and cleanup, so neither can be understood alone.
- `runner.py` imports private names from `budget`, `assembly`, `extraction`,
  `verification`, `facts`, `survey` and `domain_schema`.

## Nearest Analogues

- **0.10.0** (`git show 8230ca6:…`) resumed with each file's recorded `inputs`
  and a request fingerprint, without a folder index, recovery mode or import
  cycle. It lacked the guarantees listed below, so it is a reference for shape
  and cost, not a target.
- **The last cycle's own simplifications** show what has already been tried and
  accepted. `64167c2` dropped checks for edits during a call (`current.py` −328
  lines, `files.py` −157) after the user withdrew that requirement. `6639398`
  shared integrity checks. Five later refactors joined prices to jobs, shared
  text batching and shared review matching.
- **`utils/answers.py:_select_answer`** is the one shared rule for choosing a
  saved answer. Eight call sites wrap it. Page breaks do not use it.
- **`git show 91d0c6f:.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`**
  holds the reasoning behind the current design, with rejected alternatives from
  line 2082. `91d0c6f` is held only by the local reflog and git can prune it.

## Commands

- `just install` — sync the locked environment and install hooks.
- `just lint` — regenerate the reference docs, then format and check code,
  Markdown and workflows. `just lint-python` runs Ruff, ty and interrogate only.
  Both rewrite files.
- `just test` — the suite in parallel, then the doctests, then the coverage
  badge. `KEEP_GOING=1` runs past the first failure.
- `.venv/bin/python -m pytest -p no:cacheprovider -n 6 -q tests` — the suite
  alone, without touching the badge.
- `just docs-reference`, `just docs-build`, `just build` — generated reference
  pages, the docs site and the distributions.
- `node .standards/bin/check.mjs` — workflow files only.

## Conventions and Constraints

### Settled by the user

From `graveyard/decisions_and_backlog.md` unless noted. The file is git-ignored
and local.

- **Agnostic.** No document type, language, writing direction or provider in
  core logic, prompts, fields or defaults.
- **Model decides, code checks.** Measurements are hints and never send an
  answer back or fail a run. Checks test the answer's own consistency. Strict
  and non-strict failures differ, and a repeated non-strict decision stands.
  Assembly keeps every piece word for word or names it as a repeat.
- **One writer per folder, stable inputs during a call.** A call is one CLI
  invocation or public Python operation. A pause ends it. Between calls, saved
  results are checked against the paths and hashes in `current.json`. The user
  dropped checking for edits throughout a call because it "added complexity for
  a use case we don't support".
- **Copied or restored folders work.** No directory ID, file times or inodes.
- **Reuse.** Fingerprint the actual model request and the verifier request
  separately. Recheck saved answers and rebuild derived results locally where
  possible. Keep evidence for facts that cannot be reconstructed. Keep no
  archive of past responses.
- **Exhaustion.** A new strict failure on a saved original earns a fresh
  request. Once it has used up its retries, an unchanged rerun must not pay
  again. A failed correction alone leaves the original in place.
- **Schema edits.** Resuming protects an edited `schema_proposed.json`. A schema
  in its own file is never touched.
- **Recovery** of obscured content is off unless allowed for that PDF.
  Permission to spend, verify or overwrite never grants it. A config grant is
  bound to the PDF's SHA-256 and a direct choice wins. Recovered results stay
  separate.
- **Spending.** `max_cost` covers the folder across runs, counts prior spend,
  reserves for requests in progress, includes expected pending work and treats
  an incomplete history as a possible overrun. Expected cost and request count
  stay separate, with no maximum shown. Prices come from upstream.
- **Pre-public policy.** Replace interfaces and files outright, with no aliases,
  migrations or fallbacks. `PROBE_VERSION` and every `PROMPT_VERSION` stay at 1
  and output versions at `"1.0"`.
- **Names** of settings, options, fields, hints, review issues, files and
  folders are the user's to approve.
- **Live model calls need approval.** Ask which providers to use in each cycle,
  and whether reviews keep the bar of raising only major issues.

### Open to revision

The decisions file marks these as design choices: everything under "Evidence and
coverage in the domain", the second recovery view, marked verifier copies,
readings that cross cells kept beside the cells, one spending question per run,
and sync-only `load`. The user settled that `current.json` holds paths and
hashes checked between calls. The technical design chose the rest of its fields,
the session object, the digests in `utils/answers.py`, a full replay as the
proof that a saved result is current, and how gaps in the spending files are
rebuilt.

### For this cycle

The saved request adds: prefer simplification that preserves behavior; list any
trade-off that would change a guarantee separately for the user; no
compatibility machinery, line-count targets, cosmetic file splits or generic
frameworks; no new features or unrelated fixes; leave Postponed work out. No
Postponed item was found to be a dependency.

### House style

American English, plain wording and no process notes, decision dates or workflow
IDs in shipped files. Private definitions come before public ones in a module,
and config keys stay alphabetical. Step checks live in `<step>/validators.py`.
Commit messages carry no AI attribution. Tooling must work on branches without
`.standards/`.

## External Systems and Data

- **Providers.** Anthropic and Gemini use prompted output, OpenAI native output
  where supported. Page images travel inline. The survey, the outline and the
  domain schema send the original PDF, whatever the recovery setting.
- **The output folder** is the only persistence. The docs describe every file in
  it. `current.json`, `cost_state.json` and `report/manifest.json` are
  documented as existing, without a published format. The step outputs and
  `cost.jsonl` have field references in `docs/src/content/docs/reference/`.
- **Local, git-ignored data.** `data/` holds the user's PDFs and
  `pydelity-output/` the saved runs. Neither may be changed. Approved fixtures
  are the public PDFs under 500 KB in `tests/fixtures/pdfs/`.

## Testing and Verification Baseline

- **Suite.** 583 test functions, 728 cases. All 728 passed on Python 3.13.9 on
  2026-12-31 in 145 s with six workers. Total coverage is 87.8% (91.0% of lines,
  78.1% of branches). One case,
  `test_two_async_surveys_on_different_folders_run_in_one_loop`, failed once in
  a second, heavier run and passed five times alone. It relies on a two-second
  overlap.
- **Style.** Most tests run the public API or CLI against a loopback stand-in
  for all three providers (`tests/fixtures/mock_providers.py`). No test imports
  a private pydelity name, and none imports `pipeline.current`,
  `projecting.support`, `costs.accounting` or `utils.answers`. Of 11 patches on
  pydelity code, one is on a private name (`domain_schema._write_proposed`).
  Internals can therefore change without rewriting tests. Imports that do
  constrain structure: `utils.visibility.visible_blocks`; eight names in
  `costs.budget`; `RetryRule` and `failure_groups` in `utils.check_retries`;
  `files.write_text_atomic`; `chains.unit_texts`; `api.arun_with_questions`; and
  the steps' `validators` and `schemas`.
- **Recovery tests.** Ten cases grant recovery on made-up or fixture PDFs with
  stand-in models. The last cycle asked the user before each run of them.
- **The strongest evidence for interruptions is not in the repository.** The
  last cycle killed runs after each of 239 file replacements, killed surveys at
  192 points, compared folders between calls, damaged ledgers and checked 27,000
  random coverage documents. Those scripts are gone. Only the reports remain, at
  `91d0c6f`.
- **Planted faults.** In three passes the permanent tests caught 5 of 20, 4 of
  10 and 2 of 8 faults. The report names nine rules that "no permanent test
  would notice if one broke later", three of them in `pipeline/current.py`: a
  survey of another PDF, an answer of another PDF, and an answer made under
  another recovery permission.

Protection by guarantee (paths under `tests/pydelity/`):

| Guarantee                    | Main tests                                                                                      | Gap                                                                                                                                               |
| ---------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| Resume without paying again  | `pipeline/test_runner.py:291`, `assembling/test_reruns.py`, `extracting/test_extraction.py:705` | No test leaves an interrupted write to recover. `_recover_replacements` and the `_surviving_*` functions never run.                               |
| Copied or moved folder       | `test_api.py:466`, `:796`, `:821`                                                               | —                                                                                                                                                 |
| Damaged or edited files      | `test_runner.py:501`, `:558`, `test_api.py:488–592`, `test_reruns.py:143`                       | Mostly invalid JSON. No test was found that edits a file into other valid content.                                                                |
| Recovery stays separate      | `test_cli.py:128`, `:158`, `:654`, `:1197`, `test_api.py:65`, `:118`                            | No covered checkbox, the case behind F-012.                                                                                                       |
| Hidden content stays out     | `utils/test_visibility.py` (4), `surveying/test_probe.py:367`, `:399`, `:588`                   | No soft mask, image or text clip, shading, tile or hidden layer.                                                                                  |
| Schema edits                 | `proposing/test_domain_schema.py` (11 cases), `test_cli.py:692`, `:1088`                        | —                                                                                                                                                 |
| Exhausted failures stay paid | `utils/test_check_retries.py`, `test_extraction.py:1740`, `test_projection.py:429`              | In-run rule only. No test was found that reruns an exhausted answer, and `answers.py:979`, which asks again for a new strict failure, never runs. |
| Spending                     | `costs/test_budget.py`, `test_context_window.py`, `test_cli.py:992–1061`                        | No test asserts `incomplete_accounting` or `unresolved_attempts`. Torn or restored ledger code never runs.                                        |
| Coverage and support         | `projecting/test_projection.py` (about 50 end-to-end cases)                                     | Explicit `$supports` attribution is reached by six cases, mark positions by one.                                                                  |

## Relevant Existing Behavior

### 1. Saved work: `pipeline/current.py`

**What it guarantees.** A saved result is shown or reused only when its bytes,
its inputs, the requests that made it and its review all still hold. Paid
answers survive a refused budget, a pause, a failure and an interrupted write.
Stale results are hidden as soon as a run starts to replace them. Files pydelity
did not write, supplied schemas and the PDF are never overwritten or deleted.

**State.** `current.json` (`_Index`) has nine fields: `pdf_sha256`,
`recover_obscured`, `outputs`, `candidates`, `owned_files`, `pending_writes`,
`replacements`, `dependencies` and `proposal_sha256`. The open call lives in
`_Session`, a 51-field object in a `ContextVar`, with its own lock and one
global ledger lock. It holds the PDF bytes, byte and hash caches, about 16
cached plans typed for the step modules, records of where answers came from,
spending previews and mode flags. Callers reach it through module functions, so
what a function needs is not visible in its signature. Many functions also
handle having no open session.

**Lifecycle.**

1. _Open._ `bind` → `_preflight` → `_bind_index` checks the PDF digest and
   permission, picks the ordinary folder or `recovered/<sha256>/`, checks every
   recorded path, then finishes or undoes interrupted writes.
2. _Read._ `files.load_model` → `_read_result` checks ownership, hash and
   dependencies, then `matches`. That dispatches by file kind to a replay: it
   calls the step's own planner to rebuild the expected request or result, and
   compares. Eight step modules are reached this way.
3. _Write._ `write` → `_publish` checks the destination and the replaced file,
   withdraws dependents, saves the index, replaces the file, saves the index
   again, restores dependents that still match, and saves a third time.
4. _Withdraw and reselect._ `invalidate`, `suspend_pages` and `_withdraw` move
   entries from `outputs` to `candidates`. `select_outputs` publishes them again
   once a plan accepts them.
5. _Resume after an interruption._ `_recover_writes` and `_recover_replacements`
   compare the bytes on disk with both sides of the recorded replacement.

**Distinctions that protect different guarantees**

| Distinction                             | Failure it prevents                                                                                       |
| --------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `outputs` / `candidates`                | Showing results for earlier settings (F-011) without losing paid answers when a budget is refused (F-017) |
| `owned_files` / `outputs`               | Deleting a user's file, or an input, during cleanup or overwrite (F-015, F-040)                           |
| `proposal_sha256` / file hash           | Taking another PDF's generated schema for a user's edit (F-001, F-014)                                    |
| Producer request / verifier request     | Paying for both when only the review changed (user decision)                                              |
| `exhausted_strict` on each answer       | Paying again for a failure that already used its retries (user decision)                                  |
| `pending_writes` and `replacements`     | Losing a paid answer, or mixing `domain.json` with another coverage file, after a kill                    |
| Ordinary folder / `recovered/<sha256>/` | A run without permission inheriting recovered content (user decision)                                     |

**The same fact kept in several places**

- _A file's digest_ sits in `outputs`, `owned_files` and sometimes `candidates`,
  `replacements`, `pending_writes`, each dependent's `dependencies` and the
  retained `dependencies`, plus four session caches. `_check_index_paths` drops
  an entry when `owned_files` and `outputs` disagree.
- _PDF identity and permission_ sit in the index, the folder name,
  `authorized()`, the PDF snapshot, each request record, each result's `inputs`,
  the image and schema fingerprints, and `document.json`.
- _Which schema is in use_ is worked out by about 15 functions in this module
  (`_schema_current`, `_schema_link`, `_stale_schema`, `_owns_schema*`,
  `_proposal_*`, `_schema_hashes`, `_schema_input`, `_rebind_notes` and others)
  and again in `proposing/domain_schema.py`.
- _Whether a result is current_ is decided by the stored fingerprint, by the
  replay, and by separate relationship checks in `runner._load_*`.

**Checks that look past the contract.** These are facts for the user and Scoper
to weigh, since stable inputs during a call are assumed:

- Seven places reread a file already validated in the same call and stop if it
  differs from the plan: `runner.py:567` and `:3875` (pages, breaks),
  `assembly.py:2769`, `:2789` and `:2809` (chains, decisions, outline),
  `wording.py:349` and `projection.py:733`. `extraction.py:516` and `:539` stop
  if a page rendered twice in one call differs. No test reaches any of these
  errors.
- Six readers have a branch for a saved file with another major version
  (`_damage` in extraction, for example). Every version is frozen at `"1.0"`, so
  no released file can reach it.
- `_check_destination` compares each written path with every input, including
  hard links and aliases, on every write as well as in preflight. F-015 is the
  failure behind it. Neither the inputs nor their links can change during a
  supported call. A schema file with several hard links is refused outright.
- Ten broad `except` tuples turn five or more exception types into "not
  current", so a programming error in a replay reads as a stale result.

**Measured cost** (blank pages, stand-in models, `document_only`)

| Pages | Files published | `current.json` rewrites | Written to `current.json` | Time publishing |
| ----- | --------------- | ----------------------- | ------------------------- | --------------- |
| 5     | 23              | 60                      | 0.8 MB                    | not measured    |
| 20    | 68              | 180                     | 8.9 MB                    | 1.9 of 15.3 s   |
| 40    | 128             | 340                     | 32.8 MB                   | 5.3 of 37.8 s   |

The index is rewritten about 2.7 times per file, so the bytes grow with the
square of the page count. On 20 pages an unchanged rerun takes 1.75 s against
0.02 s in 0.10.0, and `load` 0.32 s against under 0.01 s. About 1.4 s of that
rerun renders every page image again to compare it with the image the model saw.
The last cycle's report timed the 94-page `imnci` at 6 s to load and about a
minute for an unchanged rerun.

### 2. Visible evidence: `utils/visibility.py`

**What it guarantees.** Text, marks and field values that the displayed page
does not show never reach a page prompt, the spelling guide, the verifier's
differences or the survey's form facts. The docs promise this. F-004 (white
digits sent as text) and F-012 (a covered consent box's state, the only P0) are
the failures behind it. The module never decides an answer. When it cannot
measure something it withholds the hint, and the run carries on.

**What the promise does not cover.** The survey, outline and domain schema still
send the original PDF with everything stored in it. The filter protects page
extraction and its verifier only.

**Path.** `_page_blocks` replays the page's drawing through a MuPDF device to
list glyphs and what later paint covers, samples the rendered page at 144 dpi
(and at 200 dpi when unsure) to test each glyph's contrast, replays the text
without the rejected glyphs, then isolates each form field. `visible_controls`
renders each checkbox and radio button in both states through temporary PDFs and
reports a state only if the displayed page tells them apart. `visible_blocks`,
`line_boxes`, `visible_controls` and `_visible_graphics` feed
`surveying/probe.py`, `extracting/text_layer.py` and the verifier's differences.

**Inherent in PDF.** Paint order, clip paths, soft masks, transparency groups,
patterns, optional layers and widget appearance streams can all hide content,
and PyMuPDF's text extraction reports hidden text like any other. A field's
stored value can differ from what its appearance draws.

**Chosen in this implementation**

- Two methods decide visibility, paint replay and pixel contrast, and a letter
  counts only when both accept it. Text and graphics use separate cover tests
  with different rules (`_covered` samples five points, `_exposed` and `_Cover`
  work on areas).
- Seven device classes (two of them bases) reimplement overlapping callbacks for
  fill, stroke, clip, mask, group and image. Two failure styles coexist, a
  shared guard (`_guard_callback`) and hand-written handlers in `_FieldPaint`
  and `_PageText`.
- A failure loses a different amount of evidence by kind: the whole page's text,
  one field's text, all graphics, or all controls.
- Nothing is shared between callers. Per page, the survey runs the full pass
  once and the controls twice. Extraction runs the full pass up to three times
  (`text_layer.read_page_text`) and repeats it on every rerun, even when nothing
  changed, because the hints are part of the request being compared.

**Measured cost** per page, plain text extraction against one `_page_blocks`:
slides 2 → 75 ms, CAPS 38 → 365 ms, Form W-9 95 → 734 ms, Arabic Pub. 1 18 → 369
ms, the dense 1950 Form 1040 33 → 1,297 ms, plus 4 to 404 ms for graphics. A
scan with no text costs under 1 ms.

**Separation from recovery.** Recovery does not use this module. With
permission, `extracting/rendering.py` replays the covered drawing
(`extracting/replay.py`, `extracting/overlays.py`) into a second image.
`PdfWorker` refuses without `authorized()`, and
`providers/ledger_model.py:_checked_view` checks every picture's PDF, and a
recovered picture's page and permission, before sending. About 25 call sites
consult `authorized()` to choose prompts, labels and folders.

### 3. Evidence and coverage: `projecting/support.py`

**What it guarantees.** Coverage counts a printed character only when a value
that survived merging accounts for it. It never causes a retry, except that an
explicit attribution must itself be valid.

**Path.** The model's answer cites places and may attribute them with
`$supports`. `contributions` checks those entries and, when merging, infers more
from each record's citations. `merging.py` carries origins, matches and portions
beside each value, resolves conflicts, then `final_support` settles which value
holds each character, and `unsupported` lists the gaps. `positions.py` finds
where text matches. Reports and `domain_coverage.json` use the result.

**Why each distinction exists**

| Distinction                                        | Incorrect result it prevents                                                          |
| -------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Copy, quote, value, record (the published `basis`) | A row citation hiding a missing cell                                                  |
| Whole words with their own positions               | A value of 100 covering both numbers in `10 100` (F-003)                              |
| Numbers separate from words                        | 12.5 or 125 covering `1.25`, and `2.500` read as both 2.5 and 2500 (F-027, user rule) |
| Signs, units and separators                        | `100` covering `−100`, or 75 covering `75%` (F-027)                                   |
| Marks separate from text                           | One boolean covering a cell's words, or two marks sharing one value (F-028)           |
| Unchecked state counts                             | An empty box reported as missing content                                              |
| Shared positions only for a repeated quote         | Crediting whichever copy happened to match first                                      |
| Ordered, deduplicated places                       | A quote that reverses a row's cells (F-024)                                           |
| Exact marker prefixes                              | An invented sign or checkbox passing as printed (F-025)                               |
| Combining characters kept whole                    | A struck-out box counted without its stroke (F-027)                                   |
| Merge losers dropped                               | A rejected value covering text the domain does not hold                               |

**Overlap in the current code**

- Five origin types (`CoverageSupport`, `_Mark`, `_Number`, `_Partial`,
  `_Words`) carry partial evidence from attribution to the end of merging,
  because a character's owner is unknown until conflicts are resolved.
- Digits are handled by two families of functions: one for numeric values, one
  for digits inside strings. `_number_fragment` joins them. Seven functions call
  `_number_marks` and six split a place with `_components`, mostly on the same
  printed text.
- Each kept answer is walked separately to validate it, to merge it and to list
  uncited places. A one-window run makes four `walk_answer` and three
  `contributions` passes, and an unchanged rerun three and two.
- `validators.py` and `merging.py` both resolve citations, and must agree on
  which place a quote came from. The last fix here (`62a1478`) brought mark
  attribution back in line with validation.

**Weak protection.** Branch coverage is 60.8%. `_number_fragment`,
`_word_positions` and `_split_words` run only in part or not at all in the
suite. The random-document comparison that exercised them is not in the
repository.

### 4. Saved answers, planning and loading

**What it guarantees.** A paid answer is reused only if the same request would
be sent today and the answer passes today's checks. A valid correction is used
even if the original no longer passes. Turning verification on asks only for the
missing review, except for the survey and a page, which are asked again in full
(documented in `guides/reruns.md`).

**Records.** `utils/answers.py` stores, per model call, the agent, target,
request and prompt digests, the evidence that cannot be rebuilt, the exhausted
strict failures, and a `compatibility` digest over all of it. That function
(`_compatibility`) has about eight branches, one per step. The answer files keep
the original typed answer beside the result.

**The same steps written several times**

- _Choosing a saved answer._ All eight callers of `_select_answer` wrap it in
  the same sequence: match the producer, recompute the failures, mark the kept
  ones, match the review, choose, then restore checks and copy the result. The
  `_stored`/`_select` pairs alone take about 390 lines. Matching a review has a
  separate implementation in projection, chains, assembly decisions, extraction,
  wording and the survey. Only the outline and schema share one. `verifying/`
  has its own rule (`_KeptVerdict`, `_rechecked`), because its verifier judges
  the break without seeing the first verdict.
- _Accepting a correction._ One rule, that the correction passes every check, is
  written five times for fresh answers (`extraction.py:744`, `survey.py:1464`
  and `llm.py` in `assembling/`, `proposing/` and `projecting/`) and once for
  saved ones (`answers.py:867`).
- _Helpers._ Each step has its own `check_results` and `retry_message`, seven of
  each. Ten functions that build a step's model agent take about 780 lines and
  mostly match.
- _Planning._ The planners (`plan_pages`, `plan_breaks`, `plan_assembly`,
  `plan_translation`, `plan_schema`, `plan_projection`) serve the estimate, the
  run and the replay in `current.py`. That sharing is deliberate: one builder
  per request. It also makes every read of a result depend on its step's planner
  and causes the import cycle.
- _Estimating._ Work whose inputs do not exist yet has separate estimators,
  seven in all (`_extraction_before_survey`, `_breaks_estimate_before_survey`,
  `_assembly_before_verdicts`, `_document_before_verdicts`,
  `_translation_before_document`, `_schema_before_document` and
  `window_request_sizes_before_notes`), plus others that carry a partial plan
  forward (`_after_pages`, `_after_assembly`, `_after_kept_answers`). The user
  requires an estimate before spending, within half to one and a half times the
  measured cost for assembly. How it is computed is open.
- _Repeated planning in one call._ On an unchanged rerun of two pages,
  `plan_pages` runs four times, `_plan_document` and `_rebuild` twice each, and
  `prompt_hash` 388 times. Session caches absorb part of this. Assembly repeats
  the most once a page or review changes.
- _Running a step._ Each step in `runner.py` repeats plan, revise the approved
  work, publish or invalidate, ask or rebuild, record. The full run and the
  standalone `run_*_step` functions have separate entry points for it.
- _Loading._ `_load_pages`, `_load_breaks`, `_load_document`,
  `_load_schema_notes` and `_load_domain` check relationships that `matches` has
  already checked for the same files.
- _Rebuilding._ `assembling/replay.py` (1,085 lines) and `extracting/replay.py`
  (308) are different things. The first recomputes joined results from saved
  answers. The second redraws covered content.

**Repetition that protects something**

- Verdict rules are checked when the verdict is judged
  (`verifying/validators.py`) and again when assembly applies it
  (`chains.py:apply_verdict`). A verdict that runs out of retries is kept with
  its failures, so assembly must skip its unusable parts or it would join
  missing items or drop content that is no repeat.
- `check_atoms` covers the whole document, `check_coverage` one chain. Only the
  first catches content lost between chains.
- `_linked_repeats` keeps an omitted item that another chain's caption or cell
  still needs. `run_window_checks` includes earlier windows to catch content
  lost between them.

**Copies that have drifted.** Some verdict rules share one function on both
sides. Others are written twice, and three of those disagree. For a marker with
a row and no cell, the judge passes it and assembly skips it
(`validators.py:2317`, `chains.py:1844`). For a furniture table paired with a
box, the judge accepts it and assembly skips it (`validators.py:397`,
`chains.py:694`). For two boxes listed as one in two forms, the judge fails it
and assembly joins them (`validators.py:2445`, `chains.py:732`). Whether the
differences are intended is unknown, and no test compares the two sides.

**Weak protection.** The branch that asks again for a new strict failure
(`answers.py:979`, `verifying/validators.py:2969`, `wording.py:84`) never runs
in the suite.

### 5. Spending

**What it guarantees.** No request leaves without an approved job and a
reservation under `max_cost`. Every response that arrives is recorded once. A
request that may have been billed without an answer stays counted as unknown and
holds up further spending under a limit (F-016). All of this is documented in
`guides/costs.md` or decided by the user.

**Order per request.** `cost_state.json` records the attempt, the request goes
out, its row is appended to `cost.jsonl` and synced, then `cost_state.json`
records the receipt. `run.json` stores the totals.

**What each record alone can show** (offline probes, except the last row)

| What happened                                     | Shown by              | Result                                      |
| ------------------------------------------------- | --------------------- | ------------------------------------------- |
| Sent, no answer recorded                          | Open attempt          | Unresolved, holds up spending under a limit |
| Row written, receipt not                          | Open attempt and row  | Settles with no gap                         |
| Row torn                                          | Open attempt          | Unresolved                                  |
| Rows or the whole ledger deleted                  | Receipts              | Gap with a known amount                     |
| `cost_state.json` lost or out of date             | Rows without receipts | Gap, total intact                           |
| Both files lost or out of date                    | `run.json`            | Shortfall                                   |
| A valid row edited                                | Receipt hash          | `OutputError`, every call stops             |
| Whole folder copied                               | —                     | Clean                                       |
| Every file restored to an older state, not tested | Nothing               | Later spend is invisible                    |

**Required and discretionary.** The user requires prior spend, reservations,
pending work and caution about an incomplete history. The docs publish
`cost_state.json`, unresolved attempts and the `incomplete_accounting` warning.
Row hashes, the five kinds of gap, `run.json` as a third witness and matching a
torn row's bytes are choices of the last design. The first three rows above are
the ones an interrupted run can produce. The rest need files to be lost,
replaced or edited between calls. pydelity's own writer cannot create a torn row
that already has a receipt, yet `_short_fragment`, `_next_receipt` and part of
`_Gap._restored` handle one.

**Duplicated state and checks**

- Spending is held in memory as ledger entries, receipts, history totals and
  per-item charges, and in `run.json` as about six overlapping totals that
  `load` computes again from the ledger.
- A planned request passes through `*RequestSize`, `_RequestCost`,
  `StepEstimate`, `CostEstimate` and `_Grant`, then is rebuilt at sending as
  `LedgerContext`, `_Request` and `_RequestInputs`. The agent, page and target
  are held in four of these.
- `_Grant` identifies the reasons a plan can grow by comparing their user-facing
  sentences (`_CHAIN_WINDOWS`, `_SURVEY_RANGES`, `_PDF_TRANSPORT`,
  `_TEXT_FALLBACK`), so display text is also identity.
- One page request is compared with its plan three times and its signature built
  four times, and each image is hashed six times. `_check_scope` compares
  settings, PDF, pages and run ID again on every request, although the runner
  never reassigns them.
- `Ledger.spent_usd` and `Ledger.unpriced_requests` have no callers in `src/` or
  `tests/`.

**Measured cost.** `cost_state.json` takes about 214 bytes per response and is
rewritten twice for each, so its total writes grow with the square of the
request count: about 2 MB for 100 responses and 214 MB for 1,000 (calculated).

**Weak protection.** `accounting.py` has the lowest coverage of the large
modules (42.4% of branches) and `ledger.py` 31.2%. No test names any kind of
gap, and none of the code for restored or short histories runs. These two
modules are where a mistake would misreport money.

### 6. Guarantees that carry a cost

Changing any of these would change behavior that the user decided or the docs
promise, so each is the user's call. They are listed as facts, without a
recommendation.

| Guarantee today                                                                          | Source                          | Cost it carries                                                    |
| ---------------------------------------------------------------------------------------- | ------------------------------- | ------------------------------------------------------------------ |
| A rerun compares the actual page images and hints with those sent                        | User decision, as implemented   | Every page rendered and measured again on every rerun              |
| Each saved page survives a kill at any point                                             | User decision, docs             | Durable index writes per file, plus the recovery code no test runs |
| Hidden text stays out of page hints even though other steps send the whole PDF           | Docs, F-004, F-012              | `visibility.py` and its repeated passes over each page             |
| Coverage accounts for each character, sign and mark                                      | Design choice, published fields | `support.py` and the evidence carried through merging              |
| Edited schemas are told apart from generated ones across PDFs, pauses and recovery modes | User decision, F-001, F-014     | The schema functions in `current.py` and `domain_schema.py`        |
| An exhausted strict failure is never paid for again                                      | User decision                   | Failure identities stored with every answer                        |
| Running one step alone removes the report until the next full run                        | Docs                            | Tracking which report and images still match, and protecting them  |

### 7. Noticed, outside this cycle

- `guides/costs.md:348` says a changed ledger line makes the history incomplete.
  The code stops with an error, as `guides/reruns.md` says.
- The three verdict rules that disagree between judging and assembly (section 4)
  may be defects. They matter here only as evidence of what separate copies
  cost.

## Known Unknowns

- **Which reviewed failures still need their safeguard.** Several findings
  predate the decision to assume stable inputs during a call. The history does
  not say which later code exists only for the dropped requirement.
- **Behavior after a kill.** The current code passed the last cycle's scripts,
  but nothing in the repository can show that a changed version still does.
- **Real-document timing.** Measurements here use blank or fixture pages. The
  `imnci` figures come from the last cycle's report and were not repeated.
- **How often hidden or masked content occurs** in the PDFs users run. No count
  exists, so the value of each visibility rule cannot be weighed by frequency.
- **Live effect.** Live runs predate the final prompts. No live call was made
  here.
- **For the user in this cycle:** which providers any later live checks may use,
  whether reviews keep the major-issues-only bar, and whether the ten recovery
  tests may run as part of the suite.

## Evidence

- `graveyard/decisions_and_backlog.md` — user decisions, design choices and
  Postponed work, read in full.
- `src/pydelity/` at `d3922cf` — `current.py`, `visibility.py`, `support.py`,
  `positions.py` and `answers.py` read in full; `runner.py`, `budget.py`,
  `accounting.py`, `ledger_model.py` and the steps read where these areas meet.
- `git log 8230ca6..91d0c6f` and `91d0c6f:.standards/docs/` — history, review
  findings, test records and rejected designs of the last cycle.
- `docs/src/content/docs/guides/{reruns,costs,page-extraction,projection,outputs}.md`
  — published guarantees.
- Offline measurements on 2026-12-31, scratch scripts outside the repository —
  import graph of both releases, index writes and timings at 5, 20 and 40 pages,
  visibility time on ten fixture pages, the full suite with branch coverage.
