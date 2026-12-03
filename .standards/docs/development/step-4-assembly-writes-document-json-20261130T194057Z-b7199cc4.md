<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
-->

# Development Plan

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`Mode`: `STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`COMPLETE` `Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`:
`NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4.md`
- `Architecture`:
  `.standards/docs/specs/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4.md`
- `Request`:
  `Build assembly, which reads every page file and verdict and writes document.json (chains joined by one model request each with code copying the text, decisions at breaks whose judgments differ, an outline, plain versions), and translation after it, off by default; give both the settings, pauses, estimate, spend control, reuse, opt-in verifiers, review list, report, Python functions, smoke test and reference pages, ready for release 0.5.0. The eleventh user rework adds a figure description's own language in page files and document.json, and an assembly estimate built on measured sizes. The twelfth adds cells that span rows past a break, a joined unit's role and label from a piece of its own kind, and pictures placed in table cells with a hint for those left out. The fourth implementation re-review's two spanning-cell findings restate those checks page by page, and the final review's split-row finding lets one spanning cell carry a label through a split row. The thirteenth gives assembly the default model's 128,000 output tokens, streamed requests and a 3,600-second timeout.`

## Build Steps

The steps are slices. After DEV-001, each step ends with something the user can
run on an output folder and inspect: `document.json`, `report.html`, `run.json`
and the cost. Each step's **Expected Outcome** ends with how to try it.

### DEV-001 — Settings, shared names, ledger target, versions and errors

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-008, AC-009, AC-010, AC-043, AC-044, AC-046, AC-049, AC-051, AC-058, AC-085, AC-092`

**Goal**

Give the config every new setting and the shared modules the two steps' names,
so the slices that follow read them.

**Affected Area**

`src/pydelity/config/schemas.py`, `src/pydelity/config/loading.py`,
`src/pydelity/providers/profiles.py`, `src/pydelity/providers/factory.py`,
`src/pydelity/pipeline/runner.py` (`_step_model` only), `src/pydelity/cli.py`,
`examples/config.json`, `examples/config.yaml`, `src/pydelity/review.py`,
`src/pydelity/costs/schemas.py`, `src/pydelity/providers/ledger_model.py`,
`src/pydelity/schema_versions.py`, `src/pydelity/errors.py`.

**Expected Outcome**

- `advanced.assembly` and `advanced.translation` (`AssemblyConfig`,
  `TranslationConfig`, `extra="forbid"`) with the design's **Defaults**;
  `Config.plain_text` and `Config.translate_to` (checked as `languages` tags
  are); `assembly_model`, `translation_model`, `verify_assembly` and
  `verify_translation` resolve as the design says; `DEFAULT_ASSEMBLY_MODEL` and
  `DEFAULT_TRANSLATION_MODEL`.
- `--translate-to`/`-t` and `--no-plain-text`/`-npt`; no `advanced.*` setting
  becomes a CLI option. Both example files hold every new setting at its
  default, keys alphabetical, and load.
- `StepName` gains `assembly` and `translation`; `AssemblyCheckName`,
  `AssemblyIssueName` and `TranslationCheckName` join `IssueName`.
- `LedgerEntry.target` (required, `None` allowed) and `LedgerModel.for_target`;
  request numbers count per step, page, agent and target.
- `DOCUMENT_SCHEMA_VERSION`, `ASSEMBLY_ANSWER_SCHEMA_VERSION`,
  `TRANSLATION_ANSWER_SCHEMA_VERSION` (`"1.0"`); `AssemblyError` and
  `TranslationError`.
- Try it: `pydelity --help` shows the two options; both example files load. No
  step uses the settings yet.

**Self-Check**

The lint commands, used by every step, from the repo root:
`.venv/bin/ruff check scripts src tests`,
`.venv/bin/ruff format --check scripts src tests`,
`.venv/bin/ty check scripts src tests`,
`.venv/bin/interrogate scripts src tests`. Then
`.venv/bin/pytest --numprocesses auto -p no:cacheprovider` and
`--doctest-modules src` (tests that build a `LedgerEntry` without `target` are
expected to fail until Tester updates them, and are listed); a scratchpad script
that resolves each model, effort and verifier switch from files, keywords and
CLI options, rejects out-of-range values, unknown keys and a bad language tag,
and rejects a ledger line without `target`; regenerated reference pages.

Ran 2026-11-30 from the repo root on HEAD `84701c6` plus uncommitted changes
(`git diff HEAD -- src scripts examples docs`: 19 files, 550 insertions, 58
deletions, SHA-256
`25a15deb087aa1607fc8ea4aa7c0d1f3624d2749084d6471d2d04940e980d07e`):

- The lint commands passed; interrogate 100%.
- pytest: 292 passed, 70 warnings (all `missing_page_files` warnings that
  existed before). No test builds a `LedgerEntry` without `target`, so none
  failed. Doctests: 42 passed, 1 skipped.
- `PYTHONPATH=src .venv/bin/python <scratchpad>/check_dev_001.py`: 38 of 38
  checks passed. It covered default, `model` and step-override models; effort
  and every default; blank instructions; `verify` against each step's null, true
  and false; `translate_to` standardized (`FR` to `fr`, `pt-br` to `pt-BR`) and
  `zz` rejected; out-of-range `check_retries`, `concurrent_requests` and
  `effort`; the unknown keys `advanced.assembly.concurrent_breaks` and
  `advanced.translation.keep_page_furniture`; a bad assembly model; both example
  files; a config file overridden by a keyword; a ledger line without `target`
  rejected; `for_target` labels and per-target request numbers written to
  `cost.jsonl` through a PydanticAI test model; `--help` showing `-t` and
  `-npt`; and the CLI passing `translate_to="fr"` and `plain_text=False`, and
  neither when the options are not given.
- `scripts/generate_reference_docs.py` then the Markdown formatter (run outside
  the sandbox, since prek writes its log under the home folder): `cli.md`,
  `configuration.md` and `cost-jsonl.md` changed as expected. `page-json.md`,
  `page-break-json.md`, `pdf-survey-json.md` and `run-json.md` changed too,
  since their review lists now name the new steps and checks.

**Implementation Notes**

- `-t` and `-npt` set the config, but no step reads them until DEV-008 (plain
  versions) and DEV-010 (translation).
- `translate_to` is checked by the same validator as `languages` in
  `config/schemas.py`, so `config/loading.py` needed no change.
- The `--verify` help and the `Config.verify` and `Config.pages` docstrings
  still describe only the earlier steps; DEV-003 and DEV-008 update them with
  the steps they describe.

### DEV-002 — `document.json` from the page files, in code, from Python

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`:
`AC-002, AC-006, AC-011, AC-012, AC-013, AC-014, AC-015, AC-018, AC-019, AC-020, AC-025, AC-057, AC-078, AC-079, AC-080`

**Goal**

Write `document.json` for a whole PDF with no model request: every item copied
from its page file, in reading order, with provenance, and reused when current.

**Affected Area**

CREATE `src/pydelity/assembling/__init__.py`, `schemas.py` (`DocumentFile` and
its parts, `AssemblyInputs`, `TranslationRecord`, `TranslationInputs`),
`chains.py` (atoms, effective verdicts, chains, document containers, markers,
`verdict_not_applied`, units copied from page files, reading order, IDs, the
atom check), `assembly.py` (inputs, reuse, atomic write). MODIFY
`src/pydelity/pipeline/runner.py` (`run_assembly_step`), `src/pydelity/api.py`
(`assemble`, `aassemble`), `src/pydelity/__init__.py` (exports).

**Expected Outcome**

- Assembly reads the page files, verdicts, survey and facts, forms chains from
  the kept verdicts and logs each one (pages and items). In this slice every
  item stays its own unit and nothing is left out; DEV-004 joins the chains.
- Containers linked by verdicts become one document container; markers are
  recorded; verdict values code cannot apply are listed as
  `verdict_not_applied`; page furniture is outside the flow, or in it with
  `keep_page_furniture`.
- Units in reading order with IDs (`u-<item id>`), pieces (page, item, entries,
  container, box), entry IDs with sources, tables with the page file's rows and
  spans, and `caption_of`; the atom check runs before writing.
- `document.json` is written atomically and reused with no work when its inputs
  are unchanged; a damaged one is made again.
- `assemble()` and `aassemble()` run or reuse every earlier step, never pause,
  and return the `DocumentFile`, or `None` with the warning when a page lacks a
  current page file. The outline is empty, and there are no plain versions or
  decisions yet.
- Try it: `pydelity.assemble(<pdf>, output_dir=<folder>)` on a folder whose
  earlier steps are done writes `<folder>/document.json`. No model request, no
  spend.

**Self-Check**

The lint commands; pytest and doctests; a scratchpad script on hand-built page
files and verdicts (a sentence across a break, a table across three pages, a
list and a container across a break, a `no_content` break, each
`verdict_not_applied` case, page furniture, right-to-left and Chinese text
copied unchanged, an atom check that fails on a missing, an extra and a
duplicate atom) and on a folder the stand-in makes for
`irs_form_1040a_1965_scan`: a first run, a rerun with no work, a damaged
`document.json`. Needs the package reinstalled (see **Plan Notes**).

Ran 2026-11-30 from the repo root on HEAD `b2b2160` plus uncommitted changes
(`git diff HEAD -- src scripts examples docs`: 4 files, 363 insertions, 3
deletions; new `src/pydelity/assembling/` with 4 modules, 2,461 lines; SHA-256
of that diff followed by the 4 new files' bytes in name order
`79c4d83332a7b04c1a66faadd6938f6eb6b5c573eef1c6e7bb9f0bffaa8cdaab`):

- `uv sync --locked --reinstall-package pydelity`, outside the sandbox, after
  `assembling/` existed; `import pydelity` from outside the repo then finds
  `assemble` and `DocumentFile`.
- The lint commands passed; interrogate 100%.
- pytest: 292 passed, 70 warnings (the existing `missing_page_files` warnings);
  no test failed. Doctests: 42 passed, 1 skipped.
- `.venv/bin/python -I <scratchpad>/check_dev_002.py <scratchpad>`: 36 of 36
  checks passed.
  - Hand-built pages over 4 pages and 3 breaks: a sentence across a break with a
    repeated item; a table across three pages; a list in a container across a
    break; a box in two forms whose container holds a nested container; a
    `no_content` break that ends every chain. They gave the three expected
    chains, two document containers (one nested in the other), and units with
    the expected document containers.
  - 11 `verdict_not_applied` issues, one per case, each on the page before the
    break: a missing container; a box naming a text item, page furniture or two
    tables; a marker on a missing item; a marker with a row but no cell; a
    repeated item missing or page furniture; a piece ending in a missing item, a
    missing entry or page furniture.
  - Pieces, entry IDs and sources, table rows and cells, field texts, captions
    (and `None` for a missing captioned item), markers with their units, and
    Arabic and Chinese text copied unchanged.
  - The atom check passed with and without page furniture in the flow and with
    `left_out` items and rows, and failed naming a missing, an extra and a
    duplicated atom.
  - Assembly's build on the hand-built pages wrote
    `<scratchpad>/dev_002_hand_built/document_keep_furniture_{false,true}.json`:
    18 units and 4 furniture units, or 22 units with furniture placed in the
    flow. Each chain was logged.
  - A copy of the 0.4.0 stand-in folder for `irs_form_1040a_1965_scan`, with
    `cost.jsonl` removed, under the stand-in provider: the first
    `pydelity.assemble` wrote `document.json` with all 31 items as units, reused
    every earlier output and made no request. A rerun reused `document.json`. A
    damaged one gave the damaged-output warning and was built again.
    `keep_page_furniture` built it again. `pages="1"` still assembled from the
    reusable page files. With a page file removed, it returned `None` with the
    `missing_page_files` warning and wrote no `document.json`. No run made a
    request.
- Reference pages regenerated and formatted: `python-api.md` gains `assemble`,
  `aassemble`, `AssemblyError` and `DocumentFile`.

**Implementation Notes**

- Values only the drops use are listed with the drops in DEV-004: more repeated
  header rows than the table has, a `cell_joins` list whose length does not
  match the merged row, and a repeated item that is also where a piece starts.
  In this step nothing is left out, so those values change nothing yet.
- `AssemblyInputs` has no `prompt_version` until `assembling/prompts.py` exists
  in DEV-004. Adding it changes the fingerprint, so DEV-004 builds
  `document.json` again.
- `AssemblyRecord.answers` and `TranslationRecord.answers` come with the answer
  files in DEV-004 and DEV-009. `TranslationRecord` and `TranslationInputs`
  exist only as `DocumentFile.translation`'s type, which is `None` until
  translation runs.
- With no model answer used, `assembly.verified` equals `verify_assembly`, so a
  file built with the verifier on is reused while it stays on.
- The page files and verdict files are named in `AssemblyInputs.files` by their
  path relative to the output folder, with the SHA-256 of their bytes. Assembly
  reads the verdict files from disk for their bytes and stops with
  `AssemblyError` if one is missing, damaged or made from other page files.
- Names added beyond the approved list: `AssemblySettings` and
  `TranslationSettings` (the step settings inside each step's inputs, as
  `PageInputs.settings` and `BreakInputs.settings` are), `AssemblyInputs.files`,
  `LeftOutReason`, and the module-level `assemble_document`,
  `DOCUMENT_FILE_NAME`, `BreakLinks`, `Chain` and their helpers.

### DEV-003 — Assembly in runs, `load`, the CLI and the report

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`:
`AC-001, AC-002, AC-003, AC-004, AC-005, AC-007, AC-049, AC-058, AC-059`

**Goal**

Make assembly part of every default run after page-break verification, and let a
person read `document.json` in the report.

**Affected Area**

`src/pydelity/pipeline/runner.py` (`_steps` with a last step to run instead of
the `page_breaks` flag, the assembly step, the pause after page-break
verification, `_log_pause`, the summary, `load_run`),
`src/pydelity/pipeline/schemas.py` (`RunResult.document`),
`src/pydelity/errors.py` (the `missing_page_files` text), `src/pydelity/api.py`
(`load`), `src/pydelity/cli.py`, `src/pydelity/report/html.py` (the document
section).

**Expected Outcome**

- A default run records `assembly` after `page_breaks`; a run that wrote a
  verdict file pauses before assembly with `pause` on and says how to go on;
  missing page files skip assembly with the warning naming both steps; a
  one-page PDF runs assembly.
- `run.json` records the step's outputs, status and cost; the summary line comes
  from counts the runner keeps in memory (no new `run.json` field); assembly's
  issues are listed. A failed step ends the run `failed`.
- `load()` returns `document.json` only when its PDF and every page and break
  file SHA-256 match the files it returns.
- The report's document section shows every unit in reading order with kind,
  role, ID, pages and text, tables as HTML tables with spans, page furniture,
  containers and markers; each assembly issue links to its unit or page. Later
  slices add what they make.
- Try it: `pydelity <pdf> -d <folder>` on a finished folder writes `run.json`,
  `document.json` and `report.html` with the document section. No spend.

**Self-Check**

The lint commands; pytest and doctests (tests that expect a run to end after
page-break verification, or call `_steps` with `page_breaks`, fail until Tester
updates them, and are listed); a scratchpad script running `run_pipeline` with
the stand-in: paused then continued, a narrowed `pages`, a one-page PDF; `load`
on a matching folder and after one page file changes; the report opened in the
browser pane.

Ran 2026-11-30 from the repo root on HEAD `28fb6cb` plus uncommitted changes
(`git diff HEAD -- src scripts examples docs`: 6 files, 849 insertions, 135
deletions; SHA-256 of that diff
`7b7c42f23b468eea4d5ff2736895e3e2e9b24b6f2c34526f9283a4693fd7358d`):

- The lint commands passed; interrogate 100%.
- pytest: 282 passed, 10 failed, 70 warnings. Each failure expects 0.4.0's run:
  three steps where a run now records four, or the old `missing_page_files`
  text. They wait for Tester:
  - `tests/pydelity/pipeline/test_runner.py`:
    `test_a_rerun_with_unchanged_inputs_reuses_everything`,
    `test_run_json_records_each_step_its_pages_cost_and_review_issues`;
  - `tests/pydelity/test_cli.py`:
    `test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment`,
    `test_pages_and_no_pause_extract_only_those_pages_in_one_run`;
  - `tests/pydelity/extracting/test_extraction.py`:
    `test_a_failed_page_stops_the_run_and_the_next_run_extracts_only_what_is_missing`;
  - `tests/pydelity/verifying/test_verification.py`:
    `test_the_api_with_a_narrowed_pages_returns_no_verdict_and_warns`,
    `test_a_narrowed_pages_judges_every_break_once_the_other_pages_are_current`,
    `test_the_step_s_instructions_reach_only_its_requests_and_rerun_only_it`,
    `test_run_pauses_after_the_survey_and_page_extraction_then_judges`,
    `test_a_page_file_made_at_another_neighbor_count_is_extracted_again`. No
    test calls `_steps`. Doctests: 42 passed, 1 skipped.
- `.venv/bin/python -I <scratchpad>/check_dev_003.py <scratchpad>`: 27 of 27
  checks passed, under the stand-in for `irs_form_1040a_1965_scan`.
  - A copy of the 0.4.0 folder: `survey`, `extraction` and `page_breaks` reused,
    `assembly` completed, run `completed`, no request. `run.json` records the
    step with outputs `document.json`, 0 requests and $0.00. The summary reads
    `assembly completed (31 units in the reading flow, 0 outside it)` and lists
    `document.json`. A rerun reused `document.json`.
  - `load`: returns the document on that folder; `None` once a page file's or
    the verdict file's bytes change, and the document again once restored;
    `OutputError` for a damaged `document.json`.
  - Pause on, from an empty folder: paused after the survey, after page
    extraction, after page-break verification (with `assembly` skipped and the
    line "Paused after page-break verification wrote new verdict files ... to
    assemble the document"), then completed with `assembly` completed. Pause
    off: every step completed in one run.
  - `pages="1"` on a finished folder reused `document.json`. With page 2's file
    removed, `page_breaks` and `assembly` were skipped, the run completed, no
    `document.json` was written and the warning named both steps.
  - A one-page PDF cut from page 1: with pause off, `page_breaks` skipped and
    `assembly` completed with `page_count` 1 and every unit on page 1. With
    pause on: paused after the survey, then after page extraction with the line
    "... to assemble the document", then completed. No break request.
- `pydelity tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf -d <copy of the 0.4.0 folder>`
  with no API key set: exit 0, the summary above, and `run.json`,
  `document.json` and `report.html` written. No spend.
- `report.html` from that run, opened in the browser pane: the document section
  after the page breaks, its counts, 31 unit cards in reading order with kind,
  role, label, pages and content, the dependents table with its header row, and
  links to the item boxes. A report written from that run's record and DEV-002's
  hand-built document (18 units, 4 furniture units, 2 containers, 2 markers, 11
  issues): the review table's unit links reach the unit cards, each issue shows
  on its unit card, unit-less issues link to their page, and the containers and
  markers tables link to the nested container, the units and the breaks.
- Reference pages regenerated and formatted: `python-api.md` changes for
  `RunResult.document`, `load` and the `run` docstrings.

**Implementation Notes**

- `_steps` takes `last`, the last step to run, in place of `page_breaks`.
  `run_assembly_step` now runs assembly through it and returns
  `RunResult.document`'s value.
- `assemble_document` returns the document and whether it was reused, so the
  step records `reused` or `completed`.
- A one-page PDF whose page extraction wrote new page files pauses before
  assembly with `pause` on, and the pause line names assembly as the next step.
  Decision 13 gives a pause after each step that wrote new output; this is that
  pause where no break sits between the two steps.
- The summary's assembly counts come from `RunResult.document`: units in the
  reading flow and outside it. DEV-004 adds the chain counts.
- An assembly issue's place in the summary leaves out the page, as a break's
  does, since its message names the pages, and names its unit when its details
  hold one. DEV-004's chain issues should start their messages with their pages,
  as `verdict_not_applied` does.
- In the report, an assembly issue goes on the card of the unit in its details,
  or of the unit that holds its item, and links there; one with neither stays on
  its page's card and links to the page. Item links go to boxes only on pages
  the report draws.
- `errors.py` needed no change: the `missing_page_files` text is in `runner.py`.
- At a narrow window, a wide table pushes the report wider than the window, in
  the pages section as in 0.4.0 and now in the document section too. Not changed
  here.

### DEV-004 — Joining chains with the model

`Status`: `DONE` `Depends On`: `DEV-003` `Acceptance`:
`AC-009, AC-017, AC-019, AC-021, AC-022, AC-024, AC-026, AC-050, AC-051, AC-052, AC-053, AC-054, AC-057, AC-058, AC-059, AC-078, AC-080, AC-095`

**Goal**

Join each chain with one `joiner` request, copy and join its text in code, and
apply the verdicts' drops.

**Affected Area**

`src/pydelity/assembling/schemas.py` (`ChainAnswer` and its parts, the chain
answer file), CREATE `prompts.py`, `validators.py`, `agents.py`, `llm.py`,
`src/pydelity/utils/answers.py`; MODIFY `chains.py` (applying an answer, joining
text, drops, offered figures, two-form boxes), `assembly.py` (chain requests,
answer files in `assembly/`, reuse, re-joining, `overwrite`),
`src/pydelity/verifying/prompts.py` (helpers made importable),
`src/pydelity/costs/budget.py` (`estimate_assembly` for chains, before and after
verdicts exist), `src/pydelity/report/html.py`.

**Expected Outcome**

- One request per chain, as decision 5 describes, with upright page images, the
  step's instructions last and only in its own requests.
- Checks `references`, `kinds`, `coverage` and `verdict_joins` send a failing
  answer back within `check_retries`; when retries run out or the answer says
  the chain cannot be joined, the chain stays split and `chain_split` is listed.
- Code copies each referenced text and joins it as **Joining text** says; tables
  keep the answer's rows and spans; repeated items, header rows and `repeat`
  cells become `left_out` records; markers name their unit. The values only the
  drops use and code cannot apply are listed as `verdict_not_applied`: more
  repeated header rows than the table has (the rows that exist are dropped), a
  `cell_joins` list whose length does not match the merged row (the joins for
  cells that exist apply), and a repeated item that is also where a piece starts
  (it is kept).
- Each accepted answer is saved in `assembly/chain-<16 hex>.json` and reused; a
  changed page file or verdict re-requests only its chains; a failed request
  writes no `document.json`.
- The estimate counts chain requests; the report marks joined units with their
  pages and shows left-out pieces and `chain_split` issues.
- Try it: delete `<folder>/document.json`, run `pydelity <pdf> -d <folder>`: the
  estimate shows chain requests, `document.json` holds joined units, and a rerun
  makes no request. Costs one request per chain.

**Self-Check**

The lint commands; pytest and doctests; a scratchpad script with PydanticAI's
`FunctionModel` on hand-built page files and the stand-in folder: every join
kind, a dehyphenated join, a `null` cell join, copied and listed rows with
spans, a figure in a cell, a two-form box, a reference that names nothing or is
used twice, a chain that fails its checks and stays split, a rerun with no
request, a rerun after one page file changes, a run interrupted after one saved
answer, and the captured request's first line, images and instructions on both
providers' settings.

Ran 2026-11-30 from the repo root on HEAD `488c4e6` plus uncommitted changes:
`git diff HEAD -- src scripts examples docs` (10 files, 2,639 insertions, 375
deletions; SHA-256 of that diff
`4627ac8b2c66aa3fbf6c2d44353c833039844bdc6013303115b4de87859090d9`) and five new
files, `assembling/agents.py`, `llm.py`, `prompts.py`, `validators.py` and
`utils/answers.py` (1,858 lines; SHA-256 of the five concatenated in that order
`3628db9e97f04e7090b2a8e31e2424ace06f3929fd440b6f36c954827dac3ccd`). The scratch
scripts ran with `PYTHONPATH=src`. After the user's go-ahead,
`uv sync --locked --reinstall-package pydelity` reinstalled the editable package
outside the sandbox, and the new modules load from the installed tree.

- The lint commands passed; interrogate 100%.
- pytest, after the reinstall: 272 passed, 20 failed, 70 warnings. DEV-003's 10
  still fail. The 10 new failures wait for Tester:
  - the stand-in has no route for chain requests, so a run whose verdicts link
    items now fails in assembly with `AssemblyError` ("the model gave no usable
    answer"): `tests/pydelity/report/test_html.py`:
    `test_a_break_card_shows_its_pieces_beside_both_pages_with_links_from_issues`;
    `tests/pydelity/verifying/test_verification.py`:
    `test_the_verifier_judges_the_break_again_unseen_and_lists_each_difference[agrees]`,
    `[differs]`,
    `test_a_verifier_verdict_that_fails_a_check_is_sent_back_then_compared_as_it_is`,
    `test_a_box_in_two_forms_both_judgments_record_is_listed_once_and_drawn`,
    `test_a_refused_verifier_request_keeps_the_judge_s_verdict_for_the_next_run`,
    `test_a_page_with_no_content_items_and_turning_on_the_step_s_verifier`,
    `test_extracting_one_page_again_judges_only_the_two_breaks_beside_it`;
  - the estimate now lists assembly as a step the run reaches:
    `tests/pydelity/costs/test_budget.py`:
    `test_the_estimate_covers_the_later_steps_and_their_verifiers_only_when_they_run`,
    `test_estimate_writes_nothing_and_a_reusable_survey_costs_nothing`. The
    three `test_package.py` tests pass on the installed tree, including
    `test_import_reads_no_settings_opens_no_connection_and_prints_nothing`,
    which failed on HEAD `488c4e6` before the reinstall.
- Doctests: 43 passed, 1 skipped.
- `<scratchpad>/check_dev_004.py`: 43 of 43 checks passed, with a
  `FunctionModel` behind `LedgerModel` on three hand-built page files and two
  verdicts, page images from `irs_form_1040_1950.pdf`:
  - Six chains, one per join kind and one two-form box. A dehyphenated
    `continue_text` reads "The quick brown fox jumped over the dog."; a
    `continue_entry` gives "Beta goes on."; `new_entry` keeps two entries;
    `append_rows` copies three rows and leaves out the repeated header row; a
    `merge_split_row` joins one cell by its `space` join, one by a `null` join
    (a space), leaves out the `repeat` cell, and lists a row whose first cell
    shows the offered figure and whose second spans two columns; the box's
    container text joins the table as a row spanning two columns.
  - Left out: the repeated item, the header row and the `repeat` cell, in page
    order. No `verdict_not_applied`.
  - A reference that names nothing is sent back once with a message naming it;
    the second answer is kept, with 2 attempts in its file. A reference used
    twice fails `coverage` and `verdict_joins` three times: the chain stays
    split, its items are units of their own, and its `chain_split` issue reads
    "pages 1 to 2: chain_split: chain u-p0000-004 stays split, each of its 2
    items a unit of its own, and nothing is left out; its answer still fails the
    coverage, verdict_joins checks after every retry". An answer with `joined`
    false gives `chain_split` with the model's reason and keeps the header row.
  - 9 requests (6 chains, 1 + 2 retries), 6 answer files, one `AnswerRecord` per
    chain. A rerun reused `document.json` with no request; with `document.json`
    deleted it was rebuilt from the answers with no request; a changed page 3
    asked again only about the chain on pages 2 and 3; a request that fails with
    one request at a time left one answer file and no `document.json`, and the
    next run asked about the other five; `overwrite` asked about all six and
    removed a stray file in `assembly/`.
  - The request: first line "Chain u-p0000-002 across page indexes 0 to 1.",
    each page's text then its JPEG image, no "Page index 0 (" or "Page break
    between page indexes", and the user's assembly instructions after the rules
    with no other step's. Anthropic settings carry
    `anthropic_cache_instructions` and images with no detail; OpenAI settings
    carry none and images with detail `original`.
  - The estimate counts 6 chains and 18 requests at most; before verdicts, one
    two-page chain per break.
- `<scratchpad>/check_dev_004_runner.py`: 12 of 12 checks passed, on a copy of
  the 0.4.0 stand-in folder whose verdict links `p0000-018` to `p0001-010`, with
  a stub joiner and the stand-in for the other steps:
  - `estimate` lists assembly with 3 requests at most and writes nothing.
  - A run: the assembly step makes the estimate and asks once ("Assembly cost
    estimate: about $0.13, at most $2.46 (up to 3 requests to
    anthropic:claude-opus-5-5)"), joins the chain, writes `assembly/` and
    `document.json`; the summary reads "assembly completed (30 units in the
    reading flow, 0 outside it; 1 chain: 1 joined, 0 split, 0 reused)";
    `run.json` records outputs `assembly/` and `document.json`; `report.html`
    shows the chain counts and the joined unit. A rerun reused it all, "1 chain:
    1 joined, 0 split, 1 reused".
  - With the verdict file removed, page-break verification's estimate covers
    assembly before verdicts (3 requests); `estimate` with `overwrite` lists the
    survey, page extraction, page-break verification and assembly.
- Reference pages regenerated and formatted: `cost-jsonl.md` gains
  `TYPICAL_CHAIN_OUTPUT_TOKENS`; `python-api.md` updates the `AssemblyError`
  text.
- No real model run.

**Implementation Notes**

- Names added: `Reference` (was the private atom tuple), `ChainContext`,
  `chain_context`, `answer_units`, `in_reading_order` and `BreakLinks.drops` in
  `chains.py`; `AnswerKind`, `Separator`, `AssemblyCheckResult`, `AnswerRecord`,
  `AssemblyInputs.prompt_version`, `AssemblyRecord.answers`, `ChainPage` and the
  answer models in `schemas.py`; `ChainPrompts`, `join_chain`,
  `joiner_instructions` and `PROMPT_VERSION` in `prompts.py`; `CHECKS`,
  `check_results`, `retry_message` and `run_checks` in `validators.py`;
  `chain_label` and `create_chain_agent` in `agents.py`; `JOINER`,
  `ChainResult`, `StepModel` and `ask_joiner` in `llm.py`; `answer_file_name`,
  `clear_answers`, `load_answers` and `save_answer` in `utils/answers.py`;
  `ASSEMBLY_FOLDER_NAME`, `AssemblyPlan`, `PlannedChain`, `plan_assembly`,
  `request_sizes` and `request_sizes_before_verdicts` in `assembly.py`.
  `container_line`, `item_line`, `json_line`, `page_about` and
  `with_user_instructions` in `verifying/prompts.py` became public; the
  page-break prompts are unchanged, compared field by field.
- `assemble_document` is now async and takes a plan from `plan_assembly`, so the
  runner can make the estimate between them. `AnswerVerification` and the answer
  file's `verification` come with assembly's verifier in DEV-008;
  `document.json`'s `verified` is true only when the verifier is on and no
  answer was used, so with the verifier on, `document.json` is built again each
  run (from the saved answers, with no request) until DEV-008.
- Checks run again on reused answers. An answer that fails a check, or says
  `joined` false, is saved too, so a rerun does not ask again; it gives
  `chain_split`. Coverage also rejects two units that start with the same item,
  since they would get the same unit ID.
- A unit's text slot takes no table cells, since `Unit.text` has no sources to
  say where each part came from; list entries and cells take them.
- A `null` cell join with text on both sides uses the slot's separator, or a
  space when there is none.
- The verdicts' drops become `verdict_not_applied` issues whatever the chain's
  outcome; `left_out` records are kept only for joined chains.
- The runner keeps `estimated` on the run: the step that asks the spend question
  sets it, and each later step makes no estimate. This replaces the per-step
  `estimate` flags. Before the verdicts exist, the survey, page extraction or
  page-break verification adds assembly to its estimate (one two-page chain per
  break, as the design says) and checks assembly's API key, when assembly
  follows without a pause.
- `run_estimate` covers assembly: precisely, from the saved files, when nothing
  earlier would be written again, else one two-page chain per break unless the
  run would pause first.
- The report's document section adds the chain counts, the count of pieces left
  out and a table of them; joined units already show "joined across pages" with
  their pages, and a `chain_split` issue shows on the unit of the chain's first
  item.
- DEV-008 adds `verification` to the chain answer file, so answer files made
  before it will no longer load then and their chains will be asked about again.

### DEV-005 — Decisions at breaks whose judgments differ

`Status`: `DONE` `Depends On`: `DEV-004` `Acceptance`:
`AC-027, AC-051, AC-052, AC-059`

**Goal**

Decide what continues at a break whose two judgments differ, with one `arbiter`
request, before chains are formed.

**Affected Area**

`src/pydelity/assembling/prompts.py` (the decision request), `agents.py`,
`llm.py`, `validators.py` (decisions run
`pydelity.verifying.validators.run_checks`), `assembly.py` (decision answer
files, effective verdicts), `src/pydelity/costs/budget.py`,
`src/pydelity/report/html.py`.

**Expected Outcome**

- Each break whose verifier ran with differences gets one request showing both
  pages, both judgments and the survey's continuation hints; the checked
  decision is the break's effective verdict, saved in `decision-<16 hex>.json`,
  recorded in `document.json` with its reason, and listed when it still fails a
  check.
- The estimate counts decisions; the report shows each decision with its reason.
- Until this step, such a break follows the kept verdict.
- Try it: on a folder where page-break verification ran with its verifier and
  `run.json` lists `verdicts_differ`, delete `document.json` and run: one
  decision per such break, and chains re-requested only where the decision
  changes their links.

**Self-Check**

The lint commands; pytest and doctests; a scratchpad script with `FunctionModel`
on hand-built verdicts with differences: a decision that adds a link, one that
removes one, one failing a check then passing, one still failing and kept, and a
rerun with no request.

Ran 2026-11-30 from the repo root on HEAD `0352e19` plus uncommitted changes:
`git diff HEAD -- src scripts examples docs` (10 files, 1,612 insertions, 441
deletions; SHA-256 of that diff
`8ea655644daecfc2c628ea08acce0a9442b3a9e90f3db9bf0e3c0411090d6ba4`). No new
modules, so no reinstall. `check_dev_005.py` ran with `PYTHONPATH=src`, the
other two scripts with `PYTHONPATH=src:.` for the mock providers.

- The lint commands passed; interrogate 100%.
- pytest: 272 passed, 20 failed, 70 warnings. The 20 failures are the same 20
  tests that fail on HEAD `0352e19` (the HEAD tree's `src/` on `PYTHONPATH`,
  failure lists compared): DEV-003's 10 and DEV-004's 10. DEV-005 adds none.
- Doctests: 43 passed, 1 skipped.
- `<scratchpad>/check_dev_005.py`: 39 of 39 checks passed, with a
  `FunctionModel` behind `LedgerModel` on four hand-built page files and three
  verdicts, page images from `irs_form_1040_1950.pdf`, and page-break
  verification's verifier on:
  - Break 0's kept verdict says nothing continues and its verifier joins a
    hyphenated word; break 1's kept verdict joins two paragraphs and its
    verifier says nothing continues; break 2 has one judgment. The plan lists
    two decisions to make and, from the kept verdicts, the chain across break 1
    to ask about. The estimate counts 2 decisions with 2 images each and 12
    requests at most.
  - The run made 3 decision requests (break 0's first decision names `p0000-099`
    and is sent back with a message naming it), then asked about the chains of
    the effective verdicts, `u-p0000-002` and `u-p0002-002`. The added link
    reads "The quick brown fox jumped over the lazy dog."; break 1's paragraphs
    stay apart; break 2 keeps its verdict. `document.json.decisions` holds both,
    in break order, with their reasons and files
    `assembly/decision-<16 hex>.json`; the answer records list the decisions
    first, with no target; break 0's file records 2 attempts and passing checks;
    the ledger has 3 `arbiter` rows on pages 0 and 1 with no target.
  - The request: first line "Break to decide between page indexes 0 and 1.",
    then a JPEG image, the later page's text, its image, the judgments and a
    cache point. The judgments text gives the kept verdict, then the verifier's,
    each as one line of JSON, then the survey's hints. No "Page index 0 (" or
    "Page break between page indexes". The instructions carry the page-break
    verdict rules, the decision paragraph, and the user's assembly instructions
    last.
  - A rerun reused `document.json` with no request; with `document.json` deleted
    it was rebuilt from the saved decisions and chains with no request. With
    break 0's decision file deleted and a different decision given, only break 0
    was decided again and only its chain asked about again. A changed page 0
    decided break 0 again and reused break 1's decision.
  - With `overwrite`, a decision for break 1 that says content continues with no
    pieces fails `continues` three times; it is kept, its file's checks record
    the failure, and the issue reads "pages 2 and 3: continues: continues is
    true, but pieces is empty. Name each piece that continues, or set continues
    to false", with step `assembly` and details `file`, `kind` `decision` and
    `pages` `[1, 2]`. The report's document section shows the count and a
    decisions table with "failed: continues".
  - Before verdicts, one possible decision per break with the verifier on and
    none with it off; they raise the maximum, not the expected cost.
- `<scratchpad>/make_dev_005_folder.py <folder>`: the mock providers answer the
  survey, page extraction and page-break verification of the 1965 stand-in with
  the verifier on; the judge says nothing continues and the verifier joins
  `p0000-018` to `p0001-010`, so `run.json` lists one `verdicts_differ` issue.
  Stand-ins replace `ask_arbiter` (it follows the verifier) and `ask_joiner`.
  The summary reads "assembly completed (30 units in the reading flow, 0 outside
  it; 1 decision: 1 made, 0 reused; 1 chain: 1 joined, 0 split, 0 reused)", and
  the second run "1 decision: 0 made, 1 reused; 1 chain: 1 joined, 0 split, 1
  reused". `report.html` shows the decisions table. 6 mock requests.
- `<scratchpad>/check_dev_005_runner.py`: 3 of 3 checks passed on copies of that
  folder through `arun_with_questions`. With `assembly/` and `document.json`
  removed, assembly's question counts 3 requests at most: the decision only,
  since the kept verdict has no link (see the notes). With the verdict file also
  removed, page-break verification's question lists assembly at 6 requests at
  most, one chain and one possible decision.
- Reference pages regenerated and formatted: `cost-jsonl.md` gains
  `TYPICAL_DECISION_OUTPUT_TOKENS`.
- No real model run.

**Implementation Notes**

- Names added: `VERDICT_RULES`, `break_page_text` and `survey_hints` in
  `verifying/prompts.py` (were private) and `check_issues` in
  `verifying/validators.py`, so decisions share the page-break rules, page text,
  hints and issue messages. The page-break prompts are unchanged.
  `DecisionInputs` and `DecisionAnswerFile` in `schemas.py`; `DecisionPrompts`,
  `arbiter_instructions` and `decide_break` in `prompts.py`; `ARBITER` and
  `ask_arbiter` in `llm.py`; `AssemblyResult`, `PlannedDecision`,
  `AssemblyPlan.decisions` and `decisions_to_ask`, `decision_request_sizes` and
  `decision_request_sizes_before_verdicts` in `assembly.py`;
  `TYPICAL_DECISION_OUTPUT_TOKENS` in `costs/budget.py`. `request_sizes` and
  `request_sizes_before_verdicts` became `chain_request_sizes` and
  `chain_request_sizes_before_verdicts`. In the runner, `_ask_about_chains`
  became `_ask_assembly_model`, and `_planned_estimate` makes assembly's
  estimate from a plan.
- No `assembling/validators.py` change: decisions run
  `pydelity.verifying.validators.run_checks` through the page-break agent,
  created with agent `arbiter` and assembly's `check_retries`.
- `assemble_document` returns an `AssemblyResult` with the decisions and chains
  it asked about, since the plan's chains are provisional until the decisions
  are made. It empties `assembly/` for `overwrite` once, before the first
  decision, and shares one `PdfWorker` and one request limit between decisions
  and chains.
- Estimate limitation: the estimate is made before the first decision, from the
  kept verdicts. A chain across an undecided break counts as one to ask about,
  but a chain that a decision adds where the kept verdict had no link is not
  counted, so the estimate can be one chain low per such break.
- `PROMPT_VERSION` stays 1, and `document.json`'s fingerprint does not cover the
  decisions, so a `document.json` written before this step is reused as it is.
  Delete it to see the decisions.
- The report's document section adds the decisions count and a table: the break,
  whether content continues, the pieces, the reason, the checks and the answer
  file. The summary line adds "N decisions: M made, K reused" before the chains.

### DEV-006 — The outline

`Status`: `DONE` `Depends On`: `DEV-004` `Acceptance`:
`AC-017, AC-028, AC-030, AC-031, AC-051, AC-052, AC-059, AC-081, AC-082`

**Goal**

Build the outline with one `outliner` request carrying the whole PDF, and give
each unit its `section_path`.

**Affected Area**

`src/pydelity/assembling/schemas.py` (`OutlineAnswer`), `prompts.py`,
`validators.py` (`tree`, `order`, `headings`, `navigation`), `agents.py`,
`llm.py`, `assembly.py`, `chains.py` (section paths),
`src/pydelity/providers/uploads.py` (`attach_pdf` and `replace_missing_upload`
take the step's model choice), `src/pydelity/surveying/llm.py`,
`src/pydelity/costs/budget.py` (the PDF priced as the survey prices it),
`src/pydelity/report/html.py`.

**Expected Outcome**

- One request when the document has heading units, none otherwise; the PDF is
  attached as the survey attaches it, its upload reused while usable.
- The checked outline is kept, and listed when it still fails a check; left-out
  headings and unmatched contents entries and bookmarks are listed as
  `heading_left_out` and `contents_unmatched`; every unit gets its
  `section_path`.
- The report shows the outline as a nested list linked to its units.
- Try it: delete `document.json` and run: one outline request (chain answers are
  reused), the outline and section paths in `document.json` and the report.
  Costs about as much as the survey's request.

**Self-Check**

The lint commands; pytest and doctests (survey tests calling `attach_pdf` or
`replace_missing_upload` with the old signature fail until Tester updates them,
and are listed); a scratchpad script with `FunctionModel`: an outline with a
left-out heading and an unmatched contents entry, a looped outline kept and
listed, a document with no headings, the upload reused, and section paths
checked by hand.

Ran 2026-12-01 from the repo root on HEAD `1496b0a` plus uncommitted changes:
`git diff HEAD -- src scripts examples docs` (13 files, 2,038 insertions, 280
deletions; SHA-256 of that diff
`56460ba33b1b81ec60dfd8a287077fa0a4dac137819f26fce102e6797eef80d3`). No new
modules, so no reinstall. `check_dev_006.py` ran with `PYTHONPATH=src`,
`make_dev_006_folder.py` with `PYTHONPATH=src:.` for the mock providers.

- The lint commands passed; interrogate 100%.
- pytest: 265 passed, 27 failed, 70 warnings. 20 of the failures are the 20
  tests that fail on HEAD `1496b0a` (the HEAD tree's `src/` on `PYTHONPATH`,
  failure lists compared). The other 7 come from the new outline request, which
  the test mock providers do not know: they answer it with the survey's answer,
  so `OutlineAnswer` fails to validate, in
  `test_runner.py::test_no_output_file_holds_the_api_key`,
  `test_html.py::test_a_break_with_an_empty_page_and_markup_in_a_verdict_show_safely`
  and `::test_a_page_no_verifier_reviewed_says_so_in_the_report`,
  `test_survey.py::test_turning_the_survey_s_verifier_on_surveys_again_only_what_no_verifier_reviewed`
  and `test_api.py::test_async_run_gives_what_run_gives_with_the_same_warnings`;
  and
  `test_cli.py::test_verify_adds_a_verifier_request_for_each_step_and_to_the_estimate`
  (both parameters) counts the requests after page-break verification exactly.
  No test calls `attach_pdf` or `replace_missing_upload` directly, so none fails
  on their new `choice` argument.
- Doctests: 45 passed, 1 skipped.
- `<scratchpad>/check_dev_006.py`: 34 of 34 checks passed, with a
  `FunctionModel` behind `LedgerModel` on three hand-built page files (a
  contents line, headings "1 Introduction", "1.1 Background", "2 Methods" and
  "Figure note", and a paragraph joined across break 0), the 1965 scan as the
  PDF, and an `uploads.json` written first:
  - The plan lists 4 heading units and 1 contents-page unit and the outline to
    ask. The outline's size carries 3 PDF pages and no image; with one chain the
    estimate is 6 requests at most, and the outline raises the expected cost
    from $0.13 to $0.39. Before the verdicts, one outline with every page.
  - The run asked about the chain, then the outline twice: the first answer
    leaves out "Figure note" from both lists and is sent back with a message
    naming `u-p0002-003`. The upload `file-stand-in-001` was reused (log line
    "Reusing upload ... on anthropic, no expiry") and `on_attached` heard
    `upload`. The outline file `assembly/outline-<16 hex>.json` records 2
    attempts and the four checks passing; its inputs hold the model, the
    instructions, the PDF's hash and the text sent. The ledger has 2 `outliner`
    rows with no page and no target; the answer records list the chain, then the
    outline with no page and no target.
  - Section paths match the hand-worked ones, such as `[]` for the contents line
    and "1 Introduction", `["u-p0000-002"]` for "1.1 Background" and the joined
    paragraph, `["u-p0000-002", "u-p0001-002"]` for the paragraph under it and
    `["u-p0002-001"]` for the left-out "Figure note".
  - Issues: "page 3: heading_left_out: heading unit u-p0002-003 is left out of
    the outline: ..." with item `p0002-003`, and "page 1: contents_unmatched:
    u-p0000-001 matches no heading in the outline: ...", both of kind `outline`.
  - The request: the uploaded file, then the text, then a cache point. The text
    lists one JSON line per heading unit with its page, box on the 0–1000 grid
    and text, the contents-page unit, the bookmarks and the survey's profile;
    the instructions end with the user's assembly instructions.
  - A rerun reused `document.json` with no request; with it deleted, it was
    rebuilt from the saved chain and outline with no request. A changed body
    paragraph on page 1 asked about the chain again and reused the outline.
  - An outline whose two parents loop is sent back on every attempt, then kept:
    the loop stays in `document.outline`, its record lists `tree` and `order`
    failed, both are listed as issues of kind `outline` with the file, and
    section paths stop where the loop comes back.
  - The report's document section shows the outline as a nested list linked to
    the unit cards, the left-out headings and unmatched refs with their reasons,
    the counts, and "in section" links on each unit card. A looped outline shows
    each heading once.
  - With no heading units, nothing is planned or estimated, no request is made,
    the outline is empty, the log says so and no unit has a section path. With
    no chain, only the outline is asked; with `overwrite`, `assembly/` is
    emptied before it is asked again.
- `<scratchpad>/make_dev_006_folder.py <folder>`: the mock providers answer the
  survey, page extraction and page-break verification of the 1965 stand-in; the
  judge joins `p0000-018` to `p0001-010`. Stand-ins replace `ask_joiner` and
  `ask_outliner` (every heading but the last at the top level, the last left
  out). The summary reads "assembly completed (30 units in the reading flow, 0
  outside it; 1 chain: 1 joined, 0 split, 0 reused; outline of 2 headings,
  made)" and the second run "... 1 reused; outline of 2 headings, reused".
  Assembly's estimate is 6 requests at most; `run.json` records assembly's
  `pdf_transport` as `upload` on the first run. `report.html` shows the outline.
  5 mock requests.
- A one-page PDF (page 1 of `irs_form_w9.pdf`) now estimates assembly at 3
  requests at most, the outline's.
- Reference pages regenerated and formatted: `cost-jsonl.md` gains
  `TYPICAL_OUTLINE_OUTPUT_TOKENS`.
- No real model run. The path that uploads the PDF again when the provider no
  longer has it was not exercised, since it needs a provider error.

**Implementation Notes**

- Names added: `OutlineAnswer`, `OutlineInputs` and `OutlineAnswerFile` in
  `schemas.py`, where `Outline` now extends `OutlineAnswer`; `OutlineContext`,
  `outline_context` and `section_paths` in `chains.py`; `OUTLINE_CHECKS`,
  `check_tree`, `check_order`, `check_headings`, `check_navigation` and
  `run_outline_checks` in `validators.py`; `OutlinePrompts`, `outline_request`
  and `outliner_instructions` in `prompts.py`; `OUTLINE_LABEL` and
  `create_outline_agent` in `agents.py`; `OUTLINER`, `OutlineResult` and
  `ask_outliner` in `llm.py`; `PlannedOutline`, `AssemblyPlan.outline`,
  `outline_answers` and `outline_to_ask`, `AssemblyResult.outline_asked`,
  `outline_request_size` and `outline_request_size_before_verdicts` in
  `assembly.py`; `TYPICAL_OUTLINE_OUTPUT_TOKENS` and
  `AssemblyRequestSize.pdf_pages` in `costs/budget.py`.
- `attach_pdf` and `replace_missing_upload` take `choice`, the step's model, in
  place of reading the survey's model from the config. The survey passes its
  own.
- The outline is planned twice. At plan time it is made from the units the saved
  chain answers give, a chain with no saved answer counting as split, for the
  estimate and for whether the model is needed. Once the decisions and chains
  are asked, it is found again from the joined units and reused when its
  fingerprint matches. Its inputs hold the text sent, so a change to a body
  paragraph leaves it reused, and a change to a heading or contents-page unit
  asks again.
- The estimate counts the outline when it has no saved answer and also while a
  decision or chain is still to be asked, since their answers can change the
  heading units. The estimate can be one outline high when it is reused after
  all.
- `assemble_document` takes `on_attached` and `pdf` in place of `pdf_path`, and
  empties `assembly/` for `overwrite` once, before the first request of any
  kind. The outline request runs after the chains, so it needs no share of the
  request limit. The runner builds assembly's model with the PDF, so the
  ledger's reservation counts its pages, and records the outline's transport as
  assembly's `pdf_transport`.
- A PDF of one page has no breaks but can have headings, so the estimates before
  verdicts now include assembly for it, and assembly's API key is read whenever
  assembly follows.
- Issues: each outline check failure is listed with `file` and `kind` `outline`,
  on the unit's first item when it names a heading unit. A `contents_unmatched`
  issue names no item, and a left-out unit that is not a heading unit is listed
  only by the `headings` check.
- `PROMPT_VERSION` stays 1, and `document.json`'s fingerprint does not cover the
  outline, so a `document.json` written before this step is reused as it is.
  Delete it to see the outline.
- The report's document section adds the outline counts, the nested outline with
  its left-out headings and unmatched refs, and each unit's section on its card.
  The summary line adds "outline of N headings, made" or "reused".

### DEV-007 — Plain versions

`Status`: `DONE` `Depends On`: `DEV-004` `Acceptance`:
`AC-019, AC-051, AC-052, AC-054, AC-059, AC-087, AC-089, AC-092, AC-096`

**Goal**

Give every text a plain version from `simplifier` batches while `plain_text` is
on, and keep held ones while it is off.

**Affected Area**

`src/pydelity/assembling/schemas.py` (`PlainAnswer`), `prompts.py` (batches of
up to 200 texts and 12,000 characters), `validators.py` (`plain_versions`),
`agents.py`, `llm.py`, `assembly.py` (batches run with the outline, per-text
reuse, held plain versions), `src/pydelity/costs/budget.py`,
`src/pydelity/report/html.py`.

**Expected Outcome**

- Every `Text` without a current plain version is sent once per identical text
  and language; `null` means no change; a text the model missed is listed.
- The prompt states the aim in general terms and names no mark or example.
- With `plain_text` off, no request; held plain versions stay for unchanged text
  unless `overwrite` is on; turned on again, only texts without one are sent.
- The estimate counts batches while `plain_text` is on; the report shows plain
  versions.
- Try it: delete `document.json` and run: each text has `plain`; run again with
  `-npt` after changing nothing: no request, plain versions kept.

**Self-Check**

The lint commands; pytest and doctests; a scratchpad script with
`FunctionModel`: joined text, cells and page furniture, a missed text,
`plain_text` off then on again, identical texts sent once, and the captured
prompt checked for marks and examples.

Ran 2026-12-01 from the repo root on HEAD `79e6783` plus uncommitted changes:
`git diff HEAD -- src scripts examples docs` (12 files, 1,468 insertions, 89
deletions; SHA-256 of that diff
`9a0fd13ba858ae61055ee54d0435cd0233035ae3baa6ced90ff7c55616ada7c6`). No new
modules, so no reinstall. `check_dev_007.py` ran with `PYTHONPATH=src`,
`make_dev_007_folder.py` with `PYTHONPATH=src:.` for the mock providers.

- The lint commands passed; interrogate 100%.
- pytest: 259 passed, 33 failed, 70 warnings. 27 of the failures are the 27
  tests that fail on HEAD `79e6783` (the HEAD tree's `src/` on `PYTHONPATH`,
  failure lists compared). The other 6 come from the new plain-version request,
  which the test mock providers do not know: they answer it with another step's
  answer, so `PlainAnswer` fails to validate, in `test_verification.py`:
  `test_a_damaged_verdict_file_warns_and_its_break_is_judged_again`,
  `test_a_failed_check_is_sent_back_then_the_last_verdict_is_kept_for_review`,
  `test_a_failed_request_stops_the_run_and_the_next_run_judges_only_the_rest`,
  `test_a_one_page_pdf_makes_no_page_break_request_and_completes`,
  `test_load_leaves_out_a_verdict_whose_page_file_changed` and
  `test_rotated_pages_are_sent_upright_with_boxes_on_the_upright_grid`.
- Doctests: 45 passed, 1 skipped.
- `<scratchpad>/check_dev_007.py`: 44 of 44 checks passed, with a
  `FunctionModel` behind `LedgerModel` on four page files: the 1965 scan's two
  (headings, 23 form-field texts, a table of 6 cell texts) and two hand-built
  ones (a paragraph with "$5.00*", "Identical note." on both pages and once in
  German, a paragraph joined across break 2 that ends "dog[1].", "Methods text."
  and the page number "Page 4+" outside the reading flow). The 1950 form gave
  the page images. The stand-in simplifier drops `*`, `+` and `[n]`, answers
  null otherwise, and never gives the ID of "Methods text.".
  - The plan holds one batch made from the units with the chain split, the
    halves counted. The batch's size has no image or PDF page; it adds 3
    requests (one plus its retries) and raises the expected cost from $0.42 to
    $0.51. Before the verdicts, batches while `plain_text` is on and none while
    it is off; with it off, the plan has no batch and no plain answers.
  - The run asked about the chain first, then the outline and the batch: the
    batch sent 43 texts, each text and language once (the joined text whole,
    "Identical note." once in English and once in German) and was sent back
    twice for the missed text, then kept. `plain_asked` is 43.
  - Marked texts got their plain versions ("The fee is $5.00 per form.", "...
    the lazy dog."), null gave the text itself, every table cell, field text and
    the page furniture got one ("Page 4"), and "Methods text." got none. The
    answer records list the chain, the outline, then the batch with no page or
    target, its `plain_versions` check failed. One issue: "page 4:
    plain_versions: t42 has no plain version. ... (unit u-p0003-004, text
    "Methods text.")" with item `p0003-004`, kind `plain` and the file. The file
    `assembly/plain-<16 hex>.json` records 3 attempts and each text's key; the
    ledger has 3 `simplifier` rows with no page and target `batch 1`.
  - The request: the text, then a cache point. Its first line is "Plain
    versions, batch 1 of 1." and each text is a JSON line with `id`, `language`
    and `text`. The instructions are `simplifier_instructions(None)` and contain
    none of: asterisk, footnote, superscript, dagger, bracket, example, e.g.,
    "such as", "like", `*`, `[1]`, a dagger or a superscript digit.
  - A rerun reused `document.json` with no request. With it deleted, it was
    rebuilt from the saved answers with no request and the same plain versions.
  - With `plain_text` off and nothing changed: no request and every plain
    version kept, no plain answer record, and the log says so. With it off after
    "$5.00" became "$6.00": only that page's chain was asked again, the changed
    text had no plain version and the others kept theirs. Turned on again, only
    "The fee is $6.00* per form." was sent.
  - `overwrite` with `plain_text` off asked no plain request and kept no plain
    version. `overwrite` with it on sent every text again and left one plain
    file in `assembly/`.
  - `plain_batches`: 450 short texts make batches of 200, 200 and 50, each
    numbered with the total and its IDs from `t1`. Texts of 5,000 characters go
    two to a batch, and one of 13,000 goes alone.
  - The report's document section shows "Plain versions:" with "text &rarr;
    plain" on each card whose plain version differs, on no other card, and the
    count "43 of 44 texts, 3 different from the text".
- `<scratchpad>/make_dev_007_folder.py <folder>`: the mock providers answer the
  survey, page extraction and page-break verification of the 1965 stand-in.
  Stand-ins replace `ask_joiner`, `ask_outliner` and `ask_simplifier` (which
  drops `$` and thousands separators from money amounts). The first run's
  estimate is 9 requests at most (chain, outline and batch, each with retries).
  Its summary reads "assembly completed (30 units in the reading flow, 0 outside
  it; 1 chain: 1 joined, 0 split, 0 reused; outline of 2 headings, made; 35
  plain versions made)". The second run, with `plain_text` off and nothing
  changed, made no request ("Assembly: plain text is off, so held plain versions
  are kept"), rebuilt `document.json` with all 35 plain versions, and its
  summary has no plain count. `report.html` shows 4 cards with plain versions
  and "35 of 35 texts, 4 different from the text". 5 mock requests.
- Reference pages regenerated and formatted: `cost-jsonl.md` gains
  `TYPICAL_PLAIN_OUTPUT_TOKENS`.
- No real model run.

**Implementation Notes**

- Names added: `PlainText`, `PlainAnswer`, `PlainSent`, `PlainInputs` and
  `PlainAnswerFile` in `schemas.py`; `map_texts` and `unit_texts` in
  `chains.py`; `PLAIN_BATCH_CHARS`, `PLAIN_BATCH_TEXTS`, `PlainBatch`,
  `PlainPrompts`, `plain_batches`, `plain_request` and `simplifier_instructions`
  in `prompts.py`; `check_plain_versions` and `run_plain_checks` in
  `validators.py`; `create_plain_agent` and `plain_label` in `agents.py`;
  `SIMPLIFIER`, `PlainResult` and `ask_simplifier` in `llm.py`; `PlannedBatch`,
  `AssemblyPlan.plain_answers`, `plain_batches` and `previous`,
  `AssemblyResult.plain_asked`, `plain_request_sizes` and
  `plain_request_sizes_before_verdicts` in `assembly.py`;
  `TYPICAL_PLAIN_OUTPUT_TOKENS` and `estimate_assembly(plain=...)` in
  `costs/budget.py`.
- Reuse is per text. Each text sent carries a key: the fingerprint of its text,
  its language, the model, the instructions, the prompt version, the settings,
  the PDF's hash and the answer schema version. A text whose key is in a saved
  `plain-*.json` gets that answer's plain version, whatever the batch's other
  texts. A missed text counts as answered, so it is not sent again until its
  file is deleted or `overwrite` is used, and its issue is listed on each build.
- The batches are planned twice, like the outline: at plan time from the units
  the saved chain answers give, for the estimate and for whether the model is
  needed, and again from the joined units once the chains are answered. The
  outline and the batches then run together under the step's request limit.
- With `plain_text` off, the held plain versions come from the previous
  `document.json`, matched by text and language, also when its fingerprint no
  longer matches. With `overwrite` there is no previous document, so no plain
  version is kept. Saved `plain-*.json` files are not read while it is off.
- A batch's check failures become issues only when their ID names a text the
  document holds, on the first unit that holds it. Every failure stays in the
  batch's answer record.
- The estimate before the verdicts allows each page 2,000 characters plus its
  text-layer characters and splits the total into requests of about 12,000
  characters. `TYPICAL_PLAIN_OUTPUT_TOKENS` is 4,000 per batch, not measured
  yet.
- The report's counts add "Plain versions", and each unit card lists its texts
  whose plain version differs. The run summary adds "N plain versions made" when
  a batch's answer is used, N being the texts sent in this run.

### DEV-008 — Assembly's verifier

`Status`: `DONE` `Depends On`: `DEV-005, DEV-006, DEV-007` `Acceptance`:
`AC-045, AC-046, AC-047, AC-052, AC-056, AC-059`

**Goal**

Let a second request review every answer assembly's model gives, when the
verifier is on.

**Affected Area**

`src/pydelity/assembling/schemas.py` (verifier verdicts), `prompts.py`,
`agents.py`, `llm.py`, `assembly.py`, `src/pydelity/costs/budget.py`,
`src/pydelity/report/html.py`.

**Expected Outcome**

- With `verify_assembly` on, each chain, decision, outline and plain-version
  answer gets a `verifier` request right after it is accepted; a correction is
  kept only when it passes every check; a decision's verifier runs before chains
  are formed.
- Answer files and `document.json` record each outcome; `assembly.verified` is
  true only when every answer used was reviewed; turned on later, the kept
  answers are reviewed with no new answer request.
- The estimate adds verifier requests; the report shows the outcomes or that
  none ran.
- Try it: set `advanced.assembly.verify: true` in a config file (not `--verify`,
  which also turns on the earlier steps' verifiers and redoes their paid work)
  and run: only verifier requests.

**Self-Check**

The lint commands; pytest and doctests; a scratchpad script with `FunctionModel`
giving each outcome (pass, problems without a correction, a passing correction,
a failing correction) for each answer kind, and a rerun with the verifier turned
on after a run without it.

Ran 2026-12-01 from the repo root on HEAD `95e6151` plus uncommitted changes:
`git diff HEAD -- src` (9 files, 1,654 insertions, 327 deletions; SHA-256 of
that diff `961702424d6e778d3964f5ece18964010dae7b70eb427dc64779708d59e0e6ca`).
No new modules, so no reinstall. `check_dev_008.py` ran with `PYTHONPATH=src:.`
for the mock providers.

- The lint commands passed; interrogate 100%.
- pytest: 259 passed, 33 failed, 70 warnings. The 33 are the same tests that
  failed after DEV-013 (compared by ID with that run's list). No test builds an
  answer file, `AnswerRecord`, `AssemblyRequestSize` or `PlannedBatch`, so none
  fails for the new fields yet.
- Doctests: 45 passed, 1 skipped.
- `<scratchpad>/check_dev_008.py <folder>`: 39 of 39 checks passed.
  - Part A, the 1965 stand-in with the mock providers for the earlier steps,
    page-break verification's verifier on (the judge and verifier differ at the
    one break, so one decision is made) and stand-ins for assembly's requests.
    The first run, assembly's verifier off, asked the arbiter, joiner, outliner
    and simplifier; the 4 answer files had `verification: null` and
    `document.json` had `verified: false`.
  - The estimate with `advanced.assembly.verify` on, before the rerun: verifier
    on, not reused, 12 requests at most (4 reviews with their retries), $0.67
    expected and $11.32 at most on `anthropic:claude-opus-5-5`. With it off:
    reused, $0.
  - The rerun with it on made only the four verifier stand-in calls (decision
    first) and no mock request. The same 4 answer files were written again, each
    with its review and its answer unchanged. `document.json` had
    `verified: true` and every answer record had its outcome. The decision
    passed. The chain's problem with no correction became the issue "page 1:
    verifier: The join drops a space." on item `p0000-018` with the file, kind
    and ref in its details. The outline's correction failed `headings` 3 times,
    so the answer was used, its checks passed and the problem was listed on the
    heading's item and page. The plain-version correction passed and its text
    reached `document.json`. The summary added "4 answers reviewed by the
    verifier". `report.html` shows the verifier line and the "Model answers"
    table with "listed for review" and "its correction was kept".
  - A third run reused `document.json` with no call.
  - On a copy without `document.json` and with the decision's review removed,
    the stand-in verifier corrected the decision's reason. The order of calls
    was the decision's review, then the joiner (the chain's inputs hold the
    verdict, so it was asked again), then the chain's review. The outline and
    plain versions were reused, and `document.json` holds the corrected verdict.
  - Part B called `verify_chain`, `verify_decision`, `verify_outline` and
    `verify_plain` with a `FunctionModel` and five outcomes each: passed;
    problems with no correction; a passing correction (used, 1 attempt); a
    correction that always fails (3 attempts, not used, its failures recorded:
    `coverage` and `verdict_joins`, `ids`, `headings`, `plain_versions`); one
    that fails then passes (2 attempts, used). Each request's instructions start
    with the verifier's task, its text has "The answer to review:" and the
    checks the answer still fails, a retry carries "Your correction does not
    pass every check", and the ledger wrapper is the answer's: chain `target`
    with page 0 and its unit ID, decision `page` 0, outline agent only, plain
    `target` "batch 1".
  - The self-check found one bug, fixed before the final run: `_plain_index`
    read the model's answer, so a used plain-version correction did not reach
    `document.json`.
- Reference pages regenerated and formatted: `configuration.md` gains the
  assembly sentence of `verify`.
- No real model run.

**Implementation Notes**

- Names added: `AnswerProblem`, `VerifierOutcome`, `ChainVerifierVerdict`,
  `DecisionVerifierVerdict`, `OutlineVerifierVerdict`, `PlainVerifierVerdict`,
  `AnswerVerification` (now generic over the verdict), each answer file's
  `verification` and `kept`, and `AnswerRecord.verification` in `schemas.py`;
  `review_text` and `verifier_instructions` in `prompts.py`;
  `create_verifier_agent` in `agents.py`; `VERIFIER`, `verify_chain`,
  `verify_decision`, `verify_outline` and `verify_plain` in `llm.py`;
  `AssemblyPlan.verify`, `asks_model`, `chains_to_send`, `decisions_to_send` and
  `outline_to_send`, `AssemblyResult.reviewed` and `PlannedBatch.saved` in
  `assembly.py`; `AssemblyRequestSize.answered` in `costs/budget.py`.
  `VerifierOutcome` is a Developer's proposal not yet approved: `document.json`
  records the outcome (passed, problems, attempts, whether the correction is
  used and the checks it failed) without a second copy of the correction, which
  stays in the answer file.
- An answer file keeps the model's `answer` and `checks`. `kept` gives the
  verifier's correction when it is used, and every use (chains, decisions,
  outline, plain versions, the checks run again and the records) reads `kept`.
- The verifier request is the answer's request without its cache point, then
  `review_text` (the answer as one JSON line and the checks it still fails),
  then a cache point. Its instructions are the answer's instructions without the
  user's, then how to review, then the user's assembly instructions. The
  outline's review attaches the PDF as its request does, through the same upload
  and missing-file retry.
- Each review runs in the same request slot as the answer it reviews, so the
  page images are rendered once. The answer file is written when the answer is
  accepted and again with the review.
- A saved answer with no review is reviewed only. Saved plain-version files that
  the document's texts use become batches after the new ones, numbered on from
  them, since a file does not keep its batch number. Their review request says
  "batch N of M" with the new numbers.
- Decisions are reviewed before the chains are found again. A decision still to
  be reviewed counts as decided in the plan, so when its correction changes the
  verdict, the chains asked about again are not in the estimate.
- `document.json`'s `verified` is true when the verifier is on and every answer
  used has a review. A verifier issue is listed for each problem when the
  correction is not used, on the item and page its ref names (an item for chains
  and decisions, a heading unit for the outline, a text ID for plain versions),
  else on the answer's page.
- The estimate adds one verifier request per answer to send while the verifier
  is on, its input the request plus a typical answer and its maximum the request
  plus one longest answer per attempt. A size with `answered` counts only its
  review. `verifier` is on when the verifier is on and the step is not reused.
- Outside the affected area: `pipeline/runner.py` (the plan's `asks_model`, the
  run's `reviewed` count and "N answers reviewed by the verifier" in the
  summary) and `config/schemas.py` (`Config.verify` names assembly). The
  `--verify` help already says "each step's answer", so it is unchanged.
- `PROMPT_VERSION` stays 1, so answers made before this step are not asked again
  for the prompt. Answer files made before this step have no `verification`
  field, so they no longer load: each gives a `damaged_output` warning and is
  asked again, as DEV-004's notes say.

### DEV-009 — Translation from Python

`Status`: `DONE` `Depends On`: `DEV-007` `Acceptance`:
`AC-019, AC-039, AC-040, AC-042, AC-058, AC-085, AC-091, AC-094`

**Goal**

Translate each text of `document.json` without a current translation, with plain
versions of the translations, callable from Python.

**Affected Area**

CREATE `src/pydelity/translating/__init__.py`, `schemas.py`, `prompts.py`,
`validators.py`, `agents.py`, `llm.py`, `translation.py`. MODIFY
`src/pydelity/assembling/assembly.py` (held translations carried),
`src/pydelity/pipeline/runner.py` (`run_translation_step`),
`src/pydelity/api.py` (`translate`, `atranslate`), `src/pydelity/__init__.py`.

**Expected Outcome**

- Texts already in the target language (`langcodes`, maximized language and
  script) are copied, the rest sent in `translator` batches; checks
  `translations` and `plain_versions` send failing answers back, and a final
  failing answer is kept and listed.
- While `plain_text` is on, translations get plain versions from assembly's
  plain-version requests with translation's settings, as agent `simplifier` in
  step `translation`.
- Answers are saved in `translation/` and reused per text; a new `translate_to`
  replaces the translations into the earlier language; with translation off,
  assembly keeps held translations for unchanged text.
- `translate()` and `atranslate()` never pause, run what is missing first, and
  raise `ConfigError` when `translate_to` is unset.
- Try it: `pydelity.translate(<pdf>, output_dir=<folder>, translate_to="fr")`:
  translations and their plain versions in `document.json`; a rerun makes no
  request.

**Self-Check**

The lint commands; pytest and doctests; a scratchpad script with
`FunctionModel`: a text already in the target language, a missed translation,
plain versions on and off, a rerun with no request, a changed `translate_to`,
translation off then on again.

Ran 2026-12-01 from the repo root on HEAD `163ad36` plus uncommitted changes:
`git diff HEAD -- src` (7 files, 624 insertions, 142 deletions; SHA-256 of that
diff `067ae4fca8a6d38957aac1ce5f6c7b8a52afa7223e25c9824c197823a6ade921`) and the
new `src/pydelity/translating/` (7 files, 2,046 lines; SHA-256 of their contents
joined in name order
`377d7bcc94c08b70914067104dee826e4c80e69c9f941275765d4051e23df9da`).
`uv sync --locked --reinstall-package pydelity` ran outside the sandbox with the
user's go-ahead, after `translating/` existed. `check_dev_009.py` ran with
`PYTHONPATH=src:.` for the mock providers.

- The lint commands passed; interrogate 100%.
- pytest: 259 passed, 33 failed. The 33 are the same tests that failed after
  DEV-013 and DEV-008 (compared by ID with that run's list). No test calls
  translation yet.
- Doctests: 46 passed, 1 skipped (`_in_language` adds one).
- `<scratchpad>/check_dev_009.py <folder>`: 30 of 30 checks passed.
  - Part A assembled the 1965 stand-in with the mock providers and assembly's
    stand-ins (35 texts, all tagged `en`), then called `pydelity.translate` with
    stand-ins for the translator and the simplifier. With no `translate_to` it
    raised `ConfigError` naming `translate_to`, with no call.
  - Into `fr`, the translator stand-in left out one ID: 34 texts got `fr[...]`
    and a plain version (one given as null, so the translation itself), and
    "Sign here" got neither. Its issue reads "page 2: translations: t35 has no
    translation. Give every ID listed (unit u-p0001-011, text "Sign here")" on
    item `p0001-011`, with the file, kind, unit and text in its details, as
    assembly's plain-version issues read. `translation` records `fr`, a
    fingerprint, the two answer files and `verified: false`; assembly's issues
    are kept; `translation/` holds `translation-*.json` and `plain-*.json`. No
    mock request and no assembly call.
  - A rerun logged "the translations in document.json reused" with no call. A
    copy of the assembled folder given the saved `translation/` made no call and
    the same translations; the missed text was not sent again.
  - Into `en-US`, all 35 texts were copied as their translations with none sent,
    their plain versions were asked for, and the log said "(35 already in it)".
    The fixture has no text in another language, so a mix of copied and sent
    texts was not run; `_in_language`'s doctests cover the comparison.
  - With `plain_text` off: no simplifier call, no `translation_plain`, no
    `plain-*.json`.
  - Into `de`: every text asked again, the document in `de`, the `fr` answer
    files kept.
  - Translation off: assembling with changed assembly instructions rebuilt the
    document (assembly's stand-ins called, no translator) and kept every `de`
    translation, logging "keep the translations into de". The held record has
    language `de`, no fingerprint, no inputs and no answers. Translating into
    `de` again made no call and rebuilt the record from the saved answers.
  - Part B called the real `ask_translator` with a `FunctionModel`: a passing
    answer (1 attempt), an unknown ID then a passing answer (2 attempts, the
    retry names `t9`), and an answer that always fails the check (3 attempts,
    kept with its 2 failures). Each request's first line is "Translation into
    fr-CA, batch 1 of 1.", the texts carry their language (`null` included), the
    instructions name the tag and end with the user's translation instructions,
    and the ledger wrapper is `target` with agent `translator`, no page and
    "batch 1". An answer that never matches the format raised
    `TranslationError`. `ask_simplifier` with translation's `StepModel` used
    translation's instructions and agent `simplifier`.
- Reference pages regenerated and formatted: `python-api.md` gains `translate`
  and `atranslate`.
- No real model run.

**Implementation Notes**

- Names added: package `translating/` with `schemas.py` (`TranslatedText`,
  `TranslationAnswer`, `TranslationBatchInputs`, `TranslationAnswerFile`),
  `prompts.py` (`PROMPT_VERSION`, `TranslationPrompts`, `translation_request`,
  `translator_instructions`), `validators.py` (`check_results`,
  `check_translations`, `retry_message`, `run_checks`), `agents.py`
  (`create_translation_agent`, `translation_label`), `llm.py` (`TRANSLATOR`,
  `BatchResult`, `ask_translator`) and `translation.py`
  (`TRANSLATION_FOLDER_NAME`, `PlannedTranslation`, `TranslationPlan`,
  `TranslationResult`, `plan_translation`, `translate_document`);
  `TranslationCheckResult` and `TranslationRecord.answers` in
  `assembling/schemas.py`; `StepModel.step` and `run_agent` (was `_run`) in
  `assembling/llm.py`; `run_translation_step` in `pipeline/runner.py`;
  `translate`, `atranslate` and `TranslationError` exported by the package.
  Developer's proposals added while building, which the user approved on
  2026-12-01: `TranslationCheckResult`, `TranslationPrompts`, `BatchResult`,
  `PlannedTranslation`, `TranslationPlan`, `TranslationResult`, `run_agent` and
  `TRANSLATION_FOLDER_NAME`.
- A text's translation is found by a key of the text, its language and
  translation's settings, so it is reused while those are unchanged, whatever
  batch it was sent in. A missed text keeps its key with no value and is not
  sent again while its answer file is kept. A translation's plain version is
  found the same way, by the translation's key under assembly's plain-version
  inputs with translation's model and settings.
- Plain versions of translations go through assembly's `ask_simplifier` and
  `PlainAnswerFile`, saved in `translation/` with translation's answer-file
  schema version. Assembly's prompts and `run_agent` take the step from
  `StepModel.step`, so their instructions name the user's translation
  instructions, their errors are `TranslationError`s and their output-token
  message names `advanced.translation`. `PlainInputs.settings` takes either
  step's settings; a saved file reads back as `AssemblySettings`, whose dump
  equals the `TranslationSettings` dump, so fingerprints still match.
- `_in_language` compares the maximized language and script of the text's tag
  and `translate_to` with `langcodes`; a text with no tag, an unknown tag or
  `und` is sent.
- `document.json`'s `verified` stays false until DEV-011.
- With translation off, assembly copies each text's translation and its plain
  version from the earlier `document.json` by text and language, and keeps the
  record with its language only, so the next translation rebuilds it from the
  saved answers with no request.
- Outside the affected area: `assembling/schemas.py`, `prompts.py` and `llm.py`
  (the step-neutral plain-version and verifier code above); `pipeline/runner.py`
  also gains the translation step in `_steps`, after assembly, which only
  `translate()` reaches until DEV-010.
- Left for DEV-010, as planned: `run` and the CLI do not translate; translation
  has no estimate line, spend question or `max_cost` check; its API key is
  checked only when the step starts, after the earlier steps; no pause before
  it; no summary or report lines. Left for DEV-011: the verifier. DEV-011 adds
  `verification` to `TranslationAnswerFile`, so translation answer files made
  before it no longer load: each gives a `damaged_output` warning and is asked
  again.

### DEV-010 — Translation in runs, the estimate, the CLI and the report

`Status`: `DONE` `Depends On`: `DEV-009` `Acceptance`:
`AC-041, AC-049, AC-051, AC-052, AC-058, AC-059, AC-093`

**Goal**

Run translation after assembly when `translate_to` is set, with its pause,
estimate, summary and report.

**Affected Area**

`src/pydelity/pipeline/runner.py` (the translation step, the pause after
assembly, the summary), `src/pydelity/costs/budget.py` (`estimate_translation`),
`src/pydelity/cli.py`, `src/pydelity/report/html.py`.

**Expected Outcome**

- With `translate_to` unset, no translation step in `run.json`, no request and
  no estimate line.
- With it set, a run in which assembly made a chain, decision or outline request
  pauses before translation with `pause` on; new plain versions alone do not
  pause it.
- The estimate counts translation batches and their plain versions; the summary
  gives texts translated and reused; the report shows translations; issues link
  to their unit.
- Try it: `pydelity <pdf> -d <folder> -t fr`.

**Self-Check**

The lint commands; pytest and doctests; a scratchpad script running
`run_pipeline` with and without `translate_to`, paused and continued, and the
estimate with each switch.

Ran 2026-12-01 from the repo root on HEAD `0af536b` plus uncommitted changes:
`git diff HEAD -- src` (7 files, 980 insertions, 201 deletions; SHA-256 of that
diff `dc8d3b180fc3cf1dc9daf3269c06ed10eb56ac08e6bb8e5c46540fdef91c6a4b`). No new
module, so no reinstall. `check_dev_010.py` ran with `PYTHONPATH=src:.` for the
mock providers.

- The lint commands passed; interrogate 100%.
- pytest: 259 passed, 33 failed. The 33 are the same tests that failed after
  DEV-009 (compared by ID with that run's list). No test runs translation in a
  run yet.
- Doctests: 46 passed, 1 skipped.
- `<scratchpad>/check_dev_010.py <folder>`: 28 of 28 checks passed, with the
  mock providers for the survey, extraction and page-break verification and
  stand-ins for assembly's and translation's model calls, as in
  `check_dev_009.py`.
  - Estimates: with no `translate_to`, the steps end at `assembly`; with
    `translate_to="fr"` and `pause=False`, `translation` follows `assembly`;
    with `pause` on, a fresh folder estimates the survey only. `plain_text` off
    cut translation's estimate from 6 to 3 requests ($4.64 to $2.32 at most).
    Once `document.json` exists, the estimate reuses assembly and sizes
    translation from its plan (6 requests).
  - A paused run with `-t fr`: runs 1 to 3 paused after the survey, extraction
    and breaks, as before. Run 4 asked the joiner and outliner, made one
    estimate in assembly with no Translation line, recorded `translation` as
    skipped and paused with "Paused after assembly wrote a new document. Check
    document.json and report.html, then run pydelity again to translate the
    document, ...". Run 5 reused assembly, estimated translation alone ("about
    $0.25, at most $4.64 (up to 6 requests ...)"), translated, and summed up
    "translation completed (35 texts into fr: 35 sent, 0 reused, 0 already in
    it; 35 plain versions made)". Run 6 made no call and said "translation
    reused (35 texts into fr)".
  - Assembled first with `plain_text` off, then run with `plain_text` on and
    `-t fr` and `pause` on: only assembly's simplifier was asked, the run did
    not pause, and the one estimate, made in assembly, had an Assembly and a
    Translation line.
  - `pause=False -t fr` on a fresh folder: every step completed in one run, the
    survey's estimate covered all five steps once, and the summary said "35
    sent, ...; 1 without a translation; 34 plain versions made". The report
    shows each unit's "Translation into fr:" list (`lang="fr"`), a Translations
    count and a Translation answers table, and lists the missed text's issue
    under Translation, linked to unit `u-p0001-011`, whose card carries it too.
  - With no `translate_to`, `run.json` has no translation step, and neither the
    summary nor the estimate names translation.
  - With the translation model set to `openai:gpt-6.2-astra` and
    `OPENAI_API_KEY` unset, the run raised `MissingApiKeyError` naming it before
    any request.
- Reference pages regenerated and formatted: `configuration.md` (`pause`),
  `cost-jsonl.md` (`TYPICAL_TRANSLATION_OUTPUT_TOKENS`) and `python-api.md`
  (`run`, `estimate` and the run functions' `TranslationError`).
- No real model run.

**Implementation Notes**

- Names added: `estimate_translation` and `TYPICAL_TRANSLATION_OUTPUT_TOKENS` in
  `costs/budget.py`; `translation_request_sizes`,
  `translation_request_sizes_before_document`,
  `translation_plain_request_sizes`,
  `translation_plain_request_sizes_before_document` and
  `TranslationResult.copied` in `translating/translation.py`. Developer's
  proposals added while building, which the user approved on 2026-12-01: the
  four size functions and `copied`.
- `run` and the CLI run translation after assembly when `translate_to` is set.
  The CLI needed no change: `-t` already set `translate_to`, and its error
  handling already covers `TranslationError` as a `PydelityError`.
- The first step that makes a request makes the run's one estimate and checks
  every following step's API key, translation's included. With `pause` on, a
  step's estimate covers no later step, except that assembly's covers
  translation when assembly asks for no decision, chain or outline, since the
  run then goes on to translation.
- Before `document.json` exists, translation is estimated from every page's text
  layer, each page counted at its text plus 2,000 characters, so it counts texts
  already in the language and translations that would be reused. The plain
  versions of translations are sized from the same text.
- The summary's translation counts come from counts the runner keeps in memory:
  texts sent, copied as already in the language, and reused (the rest).
- The report shows a unit's translations after its plain versions, each
  translation's plain version after an arrow when it differs.
- Outside the affected area: `config/schemas.py` (the `pause` docstring),
  `api.py` (docstrings of `arun`, `arun_with_questions`, `run` and `aestimate`),
  `report/report.css` (`.item-translation`) and `translating/translation.py`
  (the size functions and `copied`).
- Left for DEV-011: translation's verifier; its estimate line says no verifier.

### DEV-011 — Translation's verifier

`Status`: `DONE` `Depends On`: `DEV-008, DEV-010` `Acceptance`:
`AC-045, AC-046, AC-048, AC-052, AC-056, AC-059`

**Goal**

Let a second request review each translation answer, plain versions included,
when the verifier is on.

**Affected Area**

`src/pydelity/translating/schemas.py`, `prompts.py`, `agents.py`, `llm.py`,
`translation.py`, `src/pydelity/costs/budget.py`, `src/pydelity/report/html.py`.

**Expected Outcome**

- With `verify_translation` on, each translation and plain-version batch gets a
  `verifier` request; corrections are kept only when they pass every check;
  outcomes are recorded; turned on later, kept answers are reviewed with no new
  answer request.
- Try it: set `advanced.translation.verify: true` and run with `-t`.

**Self-Check**

The lint commands; pytest and doctests; a scratchpad script with `FunctionModel`
giving each verifier outcome, and a rerun with the verifier turned on after a
run without it.

Ran 2026-12-01 from the repo root on HEAD `b575124` plus uncommitted changes:
`git diff HEAD -- src` (10 files, 614 insertions, 181 deletions; SHA-256 of that
diff `4401ffcd8169abec348f97e1fa63accdd74f287b526c618c32907946d859b229`). No new
module, so no reinstall. `check_dev_011.py` ran with `PYTHONPATH=src:.` for the
mock providers.

- The lint commands passed; interrogate 100%.
- pytest: 259 passed, 33 failed. The 33 are the same tests that failed after
  DEV-010 (compared by ID with that run's list). No test runs translation's
  verifier yet.
- Doctests: 46 passed, 1 skipped.
- `<scratchpad>/check_dev_011.py <folder>`: 22 of 22 checks passed. Part A used
  the mock providers and stand-ins for assembly's and translation's model calls,
  translation's two verifier calls included, with `pause=False -t fr`.
  - With translation's verifier off: no review, `translation.verified` false, no
    answer file or record has a review.
  - The estimate with `advanced.translation.verify: true` on that folder reused
    every earlier step and gave translation 6 requests at most (2 reviews, 3
    attempts each), with its verifier on.
  - Turned on later with a stand-in verdict whose correction is used: no
    translator call and no mock request; the saved batch of translations and of
    plain versions were reviewed (the log said "1 saved answer for the verifier
    to review"); every translation became the correction's `fixed-fr[...]`;
    those got new plain versions from one simplifier request, reviewed too.
    `translation.verified` is true, each record has its outcome, the reviewed
    answer files hold their reviews, and the summary said "translation completed
    (35 texts into fr: 0 sent, 35 reused, 0 already in it; 35 plain versions
    made; 2 answers reviewed by the verifier)". The report's Translation
    verifier row counts 1 corrected.
  - A rerun made no call: "translation reused (35 texts into fr)".
  - From the first folder, a verdict with two problems and no correction kept
    the translations and listed two `verifier` issues: "page 1: verifier:
    Stand-in: this translation drops a word. (unit u-p0000-003, text ...)" on
    item `p0000-003`, and one with no ref on no page. The report lists them
    under Translation, linked to the unit.
  - With the verifier on from the start, the calls ran translator, its review,
    simplifier, its review; the survey's estimate said "Translation with its
    verifier cost estimate"; `verified` is true.
  - A translation answer file with its `verification` field removed gave a
    `damaged_output` warning and was asked again.
  - Part B called the real `verify_translations` with a `FunctionModel`: a
    passing verdict (1 attempt, nothing used), a correction that passes (used),
    a correction that keeps leaving out an ID (3 attempts, not used, its
    `translations` failure kept), and a reply that never matches the format,
    which raised `TranslationError` ("Translation into fr, batch 1 of 1,
    verifier: the model gave no usable answer ..."). Each request starts with
    "Translation into fr-CA, batch 1 of 1." and adds "The answer to review:";
    the instructions start with the review task, carry the translator's rules
    and end with the user's translation instructions; the ledger wrapper is
    `target` with agent `verifier`, no page and "batch 1".
- Reference pages regenerated and formatted: `configuration.md` (`verify`).
- No real model run.

**Implementation Notes**

- Names added: `TranslationVerifierVerdict`,
  `TranslationAnswerFile.verification` and `TranslationAnswerFile.kept` in
  `translating/schemas.py`; `verify_translations` in `translating/llm.py`;
  `PlannedTranslation.saved` and `TranslationResult.reviewed` in
  `translating/translation.py`; `AnswerVerdict` in `assembling/schemas.py`, the
  verdicts' base, public now that translation's verdict derives from it (it was
  `_VerifierVerdict`). Developer's proposals added while building, which the
  user approved on 2026-12-01: `AnswerVerdict`, `TranslationAnswerFile.kept`,
  `verify_translations`, `PlannedTranslation.saved` and
  `TranslationResult.reviewed`.
- The review follows assembly's: the request is the batch's translation request
  without its cache point, then `review_text`, then a cache point; the
  instructions are `verifier_instructions` over the translator's rules, ending
  with the user's translation instructions. The plain versions of translations
  are reviewed with assembly's `verify_plain` and translation's `StepModel`.
- Each review runs in the same request slot as the answer it reviews. A saved
  answer the document uses with no review is batched for its review only,
  numbered after the new batches. Translation's saved `document.json`
  translations are reused only when the verifier is off or `verified` is true.
- A correction that is used changes the translations, so their plain versions
  are found again after the translations are reviewed; the new ones are asked
  for and reviewed. The estimate cannot foresee those, so its expected cost
  counts only the reviews; its maximum counts every review's retries.
- A problem not fixed by a used correction becomes a `verifier` issue on the
  unit of the text its ref names, or on no page when the ref names no text sent.
  A ref to a text the document no longer holds is left out, as the check
  failures are.
- `AnswerVerification.correction_failures` and
  `VerifierOutcome.correction_failures` also take `TranslationCheckResult`.
  `create_verifier_agent` takes `TranslationVerifierVerdict`, so
  `assembling/agents.py` imports `translating/schemas.py`. Translation builds
  its `VerifierOutcome` and decides whether a correction is used with the same
  rules as assembly's private helpers, in its own code.
- Outside the affected area: `assembling/schemas.py` and `agents.py` (above),
  `pipeline/runner.py` (the summary's review count), `config/schemas.py` (the
  `verify` docstring) and `review.py` (docstrings naming every step's verifier).
  `translating/prompts.py` and `agents.py` needed no change.
- Translation answer files made before this step have no `verification` field,
  so they no longer load: each gives a `damaged_output` warning and is asked
  again.

### DEV-012 — Reference pages, smoke script and package description

`Status`: `DONE` `Depends On`: `DEV-011` `Acceptance`: `AC-066, AC-068, AC-071`

**Goal**

Keep the generated reference pages, the installed-wheel smoke test and the
package description current with assembly and translation.

**Affected Area**

`scripts/generate_reference_docs.py`, `scripts/smoke_installed_wheel.py`,
`pyproject.toml` (`description`), generated pages under
`docs/src/content/docs/reference/` (new `document-json.md`,
`assembly-checks.md`, `translation-checks.md`).

**Expected Outcome**

- Reference pages for `document.json`, assembly's checks and translation's
  checks, and the new settings, options, functions and `cost.jsonl` `target` on
  the existing pages, matching the code.
- The smoke script runs every step through assembly and translation with the
  stand-in.
- The package description names assembly and translation.

**Self-Check**

The lint commands; `just lint` (outside the sandbox if prek needs its cache);
`just build` and the smoke script on the built wheel (it needs Tester's stand-in
routes for the new requests; if they do not exist yet, the limitation is
recorded); pytest and doctests.

Ran 2026-12-01 from the repo root on HEAD `53d597c` plus uncommitted changes:
`git diff HEAD -- scripts pyproject.toml` (2 files; SHA-256 of that diff
`151145e290db216f8369cf3d2286f1d58c7b043c2b66d1946f3439bc74ba6fb1`), and the
regenerated pages under `docs/src/content/docs/reference/` (3 new, 7 changed).
No source module changed, so no reinstall.

- The lint commands passed; interrogate 100%. `just lint` passed (outside the
  sandbox), with the reference pages regenerated and formatted and markdownlint
  passing.
- pytest: 259 passed, 33 failed. The 33 are the same tests that failed after
  DEV-011 (compared by ID with that run's list).
- Doctests: 46 passed, 1 skipped.
- Reference pages: 16 written. New: `document-json.md` (order 8, every field of
  `DocumentFile` and the models nested in it), `assembly-checks.md` (order 15)
  and `translation-checks.md` (order 16). `run-json.md` and the later pages
  moved down one place in the side panel. `python-api.md` now links
  `DocumentFile` to `document-json`. The new settings, CLI options, functions
  and `cost.jsonl` `target` were already on `configuration.md`, `cli.md`,
  `python-api.md` and `cost-jsonl.md`, generated from the code in earlier steps.
- `just build` passed: the wheel and sdist of 0.4.0 built and
  `twine check --strict` passed. The wheel's `Summary` is the new description.
- `scripts/smoke_installed_wheel.py` on that wheel (pip downloaded the
  dependencies from PyPI, with the user's go-ahead): 3 of 13 checks passed, exit
  code 1. `pydelity --version` and both "pydelity is the installed copy" checks
  passed. Each of the 4 runs (command and Python API, Anthropic and OpenAI)
  stopped with `AssemblyError`: "Outline, outliner: the model gave no usable
  answer: Exceeded maximum output retries (2)". The stand-in has no route for
  the outliner, so it answers the outline request with the survey answer, which
  does not validate as an `OutlineAnswer`. A run in the repo against the
  stand-in stops the same way with `plain_text` on or off: past page-break
  verification, the test PDF's first request is the outline's (DEV-006), and
  with `plain_text` on, 3 simplifier attempts also get the survey answer. See
  the limitation below.

**Implementation Notes**

- Names added in `scripts/generate_reference_docs.py`: `assembly_checks_page`
  and `translation_checks_page`, following the other `*_checks_page` functions,
  and `_code_path`, which writes a model's path as code for its heading and the
  links to it.
- The check pages take each check's text from its docstring (`CHECKS`,
  `OUTLINE_CHECKS`, `check_plain_versions` and `check_translations`). The
  introductions and the other review issues (`chain_split`,
  `contents_unmatched`, `heading_left_out`, `verdict_not_applied`, `verifier`)
  are written in the generator from the modules' docstrings and the code that
  makes each issue. Decisions are described as going through page-break
  verification's checks, with a link to that page.
- `AnswerRecord.checks` holds a union of three check results, and
  `AssemblyCheckResult` and `TranslationCheckResult` reach the same path,
  `assembly.answers[].checks[]`, so markdownlint failed on the duplicate
  heading. The generator now gives a model whose path another model took first
  its class name after the path, such as
  `` `assembly.answers[].checks[]` (TranslationCheckResult) ``. No other page
  changed from this.
- The package description now names assembly into one document and translation,
  and what `document.json` holds (the outline, plain versions and translations).
  README and the docs site's other pages are Documenter's.
- Limitation: `AC-066` is not met yet, and CI's wheel smoke job fails on this
  branch until it is. `scripts/smoke_installed_wheel.py` is unchanged. Running
  the smoke runs through assembly and translation needs the stand-in's routes
  and canned answers for the outliner and the simplifier (and the translator and
  its simplifier requests once a run sets `translate_to`), which are Tester's,
  in `tests/fixtures/mock_providers.py` and its answer fixtures. Once they
  exist, the script needs a Developer change: `--translate-to` on the command
  and `translate_to` in the Python API run, checks that `document.json` loads
  with units and translations, and `EXPECTED_REQUESTS` for the new requests. The
  correction below makes that change.

**Correction (recovery frame 1, 2026-12-01)**

Tester's full verification found the limitation above (EE 7 in the verification
report: 3 of 13 checks) and routed it back as `IMPLEMENTATION`. Tester's commit
`d7b2957` added the stand-in's routes for assembly's and translation's requests
and the 1965 scan's assembly answers
(`tests/fixtures/assembly_answers/irs_form_1040a_1965_scan.json`). DEV-012 was
reopened and `scripts/smoke_installed_wheel.py` changed as the finding asks:

- Both runs translate: the command adds `--translate-to fr` and the Python API
  run passes `translate_to="fr"`. The language is the new constant
  `TRANSLATE_TO`.
- The stand-in gets the outline answer through `read_assembly_answers` and the
  new constant `ASSEMBLY_ANSWERS_PATH`. It makes the plain versions and
  translations itself. The `**` call carries
  `# ty: ignore[invalid-argument-type]`, as `mock_providers.main` does.
- `_LOAD_CHECK` takes the language as its second argument and also checks that
  `document.json` loads with units, that its `translation` names that language,
  and that every text (`unit_texts`) holds a translation. `_RUN_CHECK` checks
  that `run()` returned a document with a translation, and still compares
  `load()` with it.
- `EXPECTED_REQUESTS` is one upload and 8 model requests: the surveyor, 2
  extractors, the judge, the outliner, 1 simplifier batch, 1 translator batch
  and 1 simplifier batch for the translations' plain versions. A run of the CLI
  in the repo against the stand-in sent these, in this order, for both
  providers.
- The module docstring and the `--help` description name assembly and
  translation.

Self-check, run 2026-12-01 from the repo root on HEAD `d7b2957` plus uncommitted
changes: `git diff HEAD -- scripts` (1 file, `scripts/smoke_installed_wheel.py`,
65 insertions and 20 deletions; SHA-256 of that diff
`4a7ce6bc8dd961ac31c99fc4c82183d4190c03cde18b2e27998983e405bce96c`; of the file
`b14d351a1740a83729d6d4080a6c565859a0e9f2fbf9beaec223afec9a6253ad`). No source
module, test or doc changed.

- `ruff check`, `ruff format --check`, `ty check` and `interrogate` passed.
  `just lint` passed (outside the sandbox), and changed no file.
- pytest: 359 passed, 0 failed. Doctests: 46 passed, 1 skipped.
- `uv build --offline` (outside the sandbox, which blocks uv's cache) built the
  0.4.0 wheel and sdist.
- Smoke script on that wheel, without downloading: a scratch harness ran the
  script's `main` with only `_install` replaced. It made the venv with `venv`,
  as the script does, added a `.pth` file pointing at the repo venv's
  site-packages for the dependencies, and installed the wheel with
  `pip install --no-deps --no-index`. The uv cache no longer holds every locked
  dependency, so an offline `uv pip install` could not resolve. Result: 13 of 13
  checks passed, exit code 0, for both providers, with each run sending one
  upload and 8 model requests. "pydelity is the installed copy" passed for both
  API runs.
- Negative control: `_LOAD_CHECK` exits 1 on a folder run without translation
  ("document.json holds no translation into fr") and on a translated folder
  checked for `de`.
- Not run: the script's own `pip install` from PyPI (a download), and Linux and
  Windows, which CI's wheel smoke job covers.

**Next Action for Tester**

Build the wheel, run the smoke script with its own installation (EE 7), and
reconcile `AC-066`.

### DEV-013 — Section path texts

`Status`: `DONE` `Depends On`: `DEV-006` `Acceptance`: `AC-097`

**Goal**

Give each unit in `document.json` the printed text of the headings in its
`section_path`, so a reader sees the section names without looking up IDs.

**Affected Area**

`src/pydelity/assembling/schemas.py` (`Unit.section_path_text`),
`src/pydelity/assembling/chains.py` (`section_paths` and the two places that
build a `Unit`).

**Expected Outcome**

- `Unit.section_path_text: list[str]`, required, one string per `section_path`
  entry in the same order: the heading unit's `text.text` as printed and joined,
  its `label` when its text is `None` or blank, and an empty string for an entry
  naming no unit.
- `section_paths` sets both lists in one pass, before plain versions are made,
  so the strings are never sent to the model and never get a plain version or
  translation. `section_path` and `schema_version` (`"1.0"`) do not change.
- A `document.json` written before this step fails to load; a run warns
  `damaged_output` and builds it again from the saved answer files with no
  request.
- Try it: run the W-9 command again on `pydelity-output/irs_form_w9`: a
  `damaged_output` warning, no model request, $0, and every unit in
  `document.json` with `section_path_text` beside `section_path`.
- The `document.json` reference page does not exist yet; DEV-012 creates it from
  the field docstrings, this field included.

**Self-Check**

The lint commands; pytest and doctests (tests that build a `Unit` without
`section_path_text` fail until Tester updates them, and are listed); a
scratchpad script: a free stand-in folder made with the previous code, run again
with this code (warning, rebuild, no request), and `section_path_text` checked
by hand against the headings for a nested path, a heading with no text, page
furniture and a looped outline naming a missing unit.

Ran 2026-12-01 from the repo root on HEAD `65dfd85` plus uncommitted changes:
`git diff HEAD -- src` (2 files, 40 insertions, 3 deletions), SHA-256
`d1a1247d8336d64436a7d204f7986e845027d4eaf90ae9ac059eb5d94c1739f3`.

- `.venv/bin/ruff check src scripts`,
  `.venv/bin/ruff format --check src scripts` and
  `.venv/bin/ty check scripts src tests`: all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider`: 259 passed, 33 failed.
  The 33 are the same tests that failed after DEV-007 (compared by ID), all from
  earlier steps' replaced contracts; no test builds a `Unit`, so none fails for
  the new field. Doctests (`--doctest-modules src`): 45 passed, 1 skipped.
- `scripts/generate_reference_docs.py` then the Markdown formatter left every
  reference page unchanged; no page covers `document.json` yet.
- `make_dev_013_folder.py` in the session scratchpad
  (/private/tmp/claude-501/-Users-tzz-Projects-private-idi-pydelity/c8813afd-0b0e-4756-b99c-20ab44a9d4a5/scratchpad),
  with the mock providers and stand-ins for the joiner, outliner (a two-level
  outline) and simplifier: `make` with HEAD's code wrote a folder without the
  field; `rerun` with this code warned `damaged_output` ("document.json is not
  valid: units.0.section_path_text: Field required; ... assembling the document
  again"), made no stand-in or mock request, cost $0.00, and wrote
  `section_path_text` for all 30 units, such as
  `['1040A U.S. Individual Income Tax Return (Less than $10,000 total income)', '1965']`
  beside `['u-p0000-001', 'u-p0000-002']`.
- `check_dev_013.py` on the rebuilt folder: 10/10 passed. Both lists have the
  same length on every unit; every text kept its plain version after the
  rebuild; on copies of the folder's units, a top heading gets `[]`, a heading
  with no text gives its label, one with blank text gives its label, a path
  entry naming no unit (a looped outline) gives `""`, a unit after the looped
  node gets both lists; the strings are plain `str`; `schema_version` is
  `"1.0"`. Limitation: this folder has no page furniture, so furniture was
  checked only through the same code path that places every unit.

### DEV-014 — Review corrections: text joins, `merge_split_row` checks, estimate

`Status`: `DONE` `Depends On`: `DEV-013` `Acceptance`:
`AC-012, AC-018, AC-022, AC-026, AC-052, AC-080`

**Goal**

Build the design's build step 10: no join drops or re-indents text, the
`verdict_joins` check holds a `merge_split_row` answer to the merged row's three
rules, and `estimate()` stops counting assembly and translation for a run that
will pause before them.

**Affected Area**

`src/pydelity/assembling/chains.py` (`apply_verdict`, `ChainContext.joins`,
`_cell_joins`, `_join`, module docstring),
`src/pydelity/assembling/validators.py` (`check_verdict_joins`,
`_table_join_problem`), `src/pydelity/assembling/prompts.py` (`_RULES`,
`_break_text`), `src/pydelity/pipeline/runner.py` (`run_estimate`,
`_breaks_estimate`, `_assembly_estimate`), and the generated
`docs/src/content/docs/reference/assembly-checks.md`.

**Expected Outcome**

- A kept `continue_text` or `continue_entry` piece whose `text_join` is `repeat`
  still links its ends and gets one `verdict_not_applied` issue for
  `pieces[<n>].text_join`. Its pair is not in `ChainContext.joins`, so the
  slot's separator joins it and both texts stay
  (`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001`).
  A `null` text join also leaves the pair to the separator, with no issue.
- `_join` follows **Joining text**: the earlier text loses its trailing
  whitespace; for `space`, `no_space` and `dehyphenate` the later text loses its
  leading whitespace; for `newline` it loses only the blank lines before its
  first line with content, so that line keeps its spaces and tabs
  (`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-002`).
  Nothing goes between two texts when one is empty after that. Whitespace before
  the slot's first text and after its last stays.
- `verdict_joins` fails a `merge_split_row` answer whose merged row misses a
  kept cell of the two split rows or holds another cell of either table, puts a
  later cell's source before or apart from the earlier cell's in one cell, or
  has a row of the later table before it or of the earlier table after it. It
  checks the piece as `append_rows` when the later table has no merged row left
  or every cell of it is left out. Each failure names the row and the cells.
- The chain request's instructions say that a piece whose `text_join` is null
  leaves its ends to the slot's separator, and give the merged row's three
  rules. `PROMPT_VERSION` stays 1.
- `run_estimate` counts every verdict file page-break verification would write,
  including one written without a request beside a page with no content items.
  With `pause` on, `estimate()` then leaves out assembly and translation
  whenever a break lacks a current verdict file.
- `assembly-checks.md` is generated again from the new `check_verdict_joins`
  docstring.
- Try it: `.venv/bin/python -m pytest -q -p no:cacheprovider` (free, no
  requests), and the scratchpad script `check_dev_014.py` that the step report
  names, which builds each case above with the stand-in and prints what it
  finds, at no cost.

Developer's proposals for approval: `ChainContext.text_join(piece)`, the text
join assembly applies for a piece or `None`, used by `joins` and by the chain
request, which shows a skipped `repeat` as `null`; and
`ChainContext.merged_rows(piece)`, the earlier table's last row and the later
table's merged row of a `merge_split_row` piece, used by `_cell_joins` and the
check. Both are internal to `assembling/`.

**Self-Check**

The lint commands; pytest and doctests, compared by test ID with a run at HEAD
`6b65218` first, any newly failing test listed as a replaced contract for
Tester; the reference generator and Markdown formatter, with only
`assembly-checks.md` changing; and `check_dev_014.py` in the session scratchpad:
the review's two failure cases through `pydelity.run` with the stand-in (both
sentences kept with one `verdict_not_applied` issue; the code keeps its
indentation), `_join` on blank lines, tabs, `\r\n`, a form feed, empty texts and
each join kind, `check_verdict_joins` on a passing `merge_split_row` answer and
on one breaking each rule, the fallback to `append_rows`, and `estimate()` on a
two-page PDF whose second page is blank, with `translate_to` set, with `pause`
on and off.

Ran 2026-12-01 from the repo root on HEAD `6b65218` plus uncommitted changes:
`git diff HEAD -- src docs` (5 files, 497 insertions, 105 deletions), SHA-256
`df02ce1e3715ad1d54a036bf30f7e84cd52dde2e761340cb33ce7bbe7a93ad59`. No module
was added, so no reinstall.

- `.venv/bin/ruff check src scripts`,
  `.venv/bin/ruff format --check src scripts`,
  `.venv/bin/ty check scripts src tests` and `.venv/bin/interrogate src` (100%):
  all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider`: 359 passed, 0 failed, the
  same as a run at HEAD `6b65218` before the change (359 passed). No test
  failed, so no contract was replaced. Doctests (`--doctest-modules src`): 49
  passed, 1 skipped, the new examples in `_join`, `_without_blank_lines` and
  `_row_names` included.
- `scripts/generate_reference_docs.py`, then the Markdown formatter (outside the
  sandbox, since prek writes its cache): only `assembly-checks.md` changed, in
  its `verdict_joins` section. markdownlint passed.
- `check_dev_014.py` in the session scratchpad
  (/private/tmp/claude-501/-Users-tzz--claude-spares-spare-SKi7b9/91ee1186-e22f-43f2-874b-8e2be739cee4/scratchpad),
  a pytest file on Tester's fixtures, run with
  `.venv/bin/python -m pytest -p tests.conftest -p tests.pydelity.assembling.conftest <path> -q -p no:cacheprovider --rootdir=.`:
  30 of 30 passed, with no request and no cost.
  - `_join` on blank lines, tabs, `\r\n`, a form feed, a later text of only
    whitespace, empty texts, `None` and a `null` join, for each join kind; and
    `_without_blank_lines`.
  - A `continue_text` piece with `text_join` `repeat`, through `pydelity.run`
    with the stand-in: both sentences kept, joined by the slot's separator; one
    `verdict_not_applied` issue for `pieces[0].text_join`; the chain request
    shows that piece's `text_join` as `null`, and the check asks for a separator
    on a first answer that gave none. A `null` text join gives no issue.
  - A code block split across a page break with a `newline` join keeps the later
    page's first line's indentation, with and without blank lines before it.
  - `check_verdict_joins` on five `merge_split_row` answers that each break one
    rule (a missing cell, another table's cell in the merged row, a later source
    before the earlier one in a cell, a later table's row before the merged row,
    an earlier table's row after it): each fails with the row and the cells
    named, and the retried answer gives the table
    `[["Name","Comment"],["Alice","Fine"],["Bob","Long comment here"],["Carol","Short"]]`.
    A good answer passes on the first request. A later merged row whose cells
    are all left out is checked as `append_rows`.
  - `estimate()` on a two-page PDF whose second page is blank, with
    `translate_to` `fr`, after a survey run and an extraction run: with `pause`
    on, the steps are survey, extraction and page breaks; with `pause` off,
    assembly and translation too. The next run pauses after page-break
    verification with 0 new requests.
- Limitation: the tests do not cover these cases yet. Tester's tests are needed
  for the `repeat` and `newline` joins, the `merge_split_row` rules and the
  estimate with a blank page.

**Implementation Notes**

- Names added: `ChainContext.text_join` and `ChainContext.merged_rows`, the two
  approved names; private helpers `_without_blank_lines` and `_text_join_skips`
  in `chains.py`, and `_split_cells`, `_merged_row_problems`,
  `_merged_table_problems`, `_row_atoms` and `_row_names` in `validators.py`.
  `_piece_join_problem` and `_table_join_problem` became `_piece_join_problems`
  and `_table_join_problems`, since each now returns every problem it finds.
- Each broken rule is its own `verdict_joins` failure, so one retry can name
  every problem in a merged row. The count message for "exactly one merged row"
  is unchanged.
- The chain request's instructions also say that, when every cell of the later
  table's merged row is left out, the rows are kept as for `append_rows`, which
  matches the check's fallback.
- `_cell_joins` keeps `repeat` cell joins. A cell with `repeat` is left out, so
  it is never a source and its join is never used.
- `_breaks_estimate` returns the step estimates and whether page-break
  verification would write a verdict file. `run_estimate` uses that flag for
  `new`, so a verdict written without a request still counts as new.
- `_assembly_estimate`'s `AssemblyError` fallback is gone. It runs only when
  every verdict file would be reused, so reading them cannot fail for a missing
  file; its import went with it.
- `PROMPT_VERSION` stays 1, so saved chain answers are reused and not asked
  again. The checks run again on each saved answer, so one that breaks a new
  `merge_split_row` rule now fails `verdict_joins`, and its chain stays split
  with a `chain_split` issue.

### DEV-015 — Assembly's expected cost from measured sizes

`Status`: `DONE` `Depends On`: `DEV-014` `Acceptance`: `AC-100, AC-052`

**Goal**

Build the design's build step 12 (decision 22): assembly's expected cost rests
on the sizes the 2026-12-01 default runs measured, and before the verdicts exist
it counts only a share of a chain at each break. The maximum does not change.

**Affected Area**

`src/pydelity/costs/budget.py` (the typical-output constants and their comments,
`TYPICAL_PDF_TOKENS_PER_PAGE`, `TYPICAL_CHAIN_BREAK_SHARE`, `estimate_assembly`,
`estimate_translation`), `src/pydelity/pipeline/runner.py`
(`_assembly_before_verdicts`, `_planned_estimate`),
`src/pydelity/assembling/assembly.py` (docstrings of
`chain_request_sizes_before_verdicts` and `_sizes_before_verdicts`),
`src/pydelity/api.py` where a docstring describes assembly's estimate, and the
generated `docs/src/content/docs/reference/cost-jsonl.md` (its constants list),
plus `python-api.md` if an API docstring changes.

**Expected Outcome**

- `TYPICAL_CHAIN_OUTPUT_TOKENS` 1,000, `TYPICAL_OUTLINE_OUTPUT_TOKENS` 1,500 and
  `TYPICAL_PLAIN_OUTPUT_TOKENS` 1,500, with comments that give the measured
  ranges in place of "not measured yet". `TYPICAL_DECISION_OUTPUT_TOKENS` stays
  4,000. New `TYPICAL_PDF_TOKENS_PER_PAGE` 3,000 and `TYPICAL_CHAIN_BREAK_SHARE`
  0.25 (a `Decimal`).
- `estimate_assembly` takes `possible_chains`. Each counts in `expected_usd` at
  `TYPICAL_CHAIN_BREAK_SHARE` of its request's cost plus, while assembly's
  verifier is on, its verifier request's cost, and in full in `max_usd` and
  `requests_max`, as `possible_decisions` do. The expected cost counts each PDF
  page at `TYPICAL_PDF_TOKENS_PER_PAGE`, or the profile's `pdf_tokens_per_page`
  when that is lower. The maximum keeps the profile's figure.
- Before the verdicts exist, `_assembly_before_verdicts` passes the one two-page
  chain per break as `possible_chains` and no `chains`. Once they exist, the
  plan's chains count in full, as now.
- For the same inputs, assembly's `max_usd` and `requests_max`, the survey's
  estimate and `SpendGuard`'s reservations do not change. Translation's
  plain-version batches share `TYPICAL_PLAIN_OUTPUT_TOKENS`, so their expected
  cost drops with it (the user's choice on 2026-12-02); the rest of
  translation's estimate, its maximum included, does not change.
- Try it, free and with no request: the scratchpad script `check_dev_015.py`
  that the step report names runs `pydelity.aestimate` with default settings and
  `pause` off on copies of the six folders in
  `pydelity-output/real-0.5.0/default/`. With only the facts and survey, the six
  assembly estimates total about $1.91; with the page files and verdict files
  and no `assembly/` or `document.json`, about $1.43. Both lie between $0.78 and
  $2.33, against $1.55 spent according to the folders' `cost.jsonl`.

**Self-Check**

The lint commands (`ruff check`, `ruff format --check`, `ty check`,
`interrogate`); pytest and doctests, compared by test ID with a run at HEAD
first, any newly failing test listed as a replaced contract for Tester (tests
that pin an old expected figure); the reference generator and Markdown
formatter, with only `cost-jsonl.md` (and `python-api.md` if an API docstring
changes) changing; and `check_dev_015.py` in the session scratchpad: the two
totals above per PDF, `max_usd` and `requests_max` equal to HEAD's for each
folder, the verifier on (a possible chain's verifier counted at the share), an
unpriced model (`None`), and translation's estimate equal to HEAD's except for
the expected cost of its plain-version batches.

Ran 2026-12-02 from the repo root on HEAD `f146aa3` plus uncommitted changes:
`git diff HEAD -- src docs` (4 files, 144 insertions, 61 deletions), SHA-256
`23f84b00048bf9d5cac0a460e990aa5a06cbbfdbde2a9778db7b751e855f27c2`. No module
was added, so no reinstall.

- `.venv/bin/ruff check src scripts`,
  `.venv/bin/ruff format --check src scripts`,
  `.venv/bin/ty check scripts src tests` and `.venv/bin/interrogate src` (100%):
  all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider`: 366 passed, 0 failed, the
  same as a run at HEAD `f146aa3` before the change (366 passed). No test
  failed, so no contract was replaced. Doctests (`--doctest-modules src`): 50
  passed, 1 skipped, the new example in `_share_of` included.
- `scripts/generate_reference_docs.py`, then the Markdown formatter and
  markdownlint (outside the sandbox, since prek writes its cache): only
  `cost-jsonl.md` changed, in its estimate constants. markdownlint passed.
- `check_dev_015.py` in the session scratchpad
  (/private/tmp/claude-501/-Users-tzz--claude-spares-spare-u9HHpp/37976351-7a81-4d54-9dc2-7bfac85f6670/scratchpad),
  run with no API key set, first at HEAD (`record`, saved as
  `estimates_head.json`) and then with the change (`compare`). It copies the six
  folders of `pydelity-output/real-0.5.0/default/` into the scratchpad in two
  forms, facts and survey only, and everything except `assembly/` and
  `document.json`, and calls `pydelity.aestimate` with each run's PDF,
  `pause=False` and default settings, then again with assembly's verifier on and
  with `translate_to="fr"`. No request, no cost.
  - Assembly's spend in the folders' `cost.jsonl`: $1.545433 (slides 0.253, CAPS
    excerpt 0.457, W-9 0.510, Arabic 0.155, Chinese 0.126, gazette 0.044).
  - Assembly's expected cost before page files exist: $7.76 at HEAD, now
    $1.904975 (slides 0.708, CAPS excerpt 0.418, W-9 0.410, Arabic 0.162,
    Chinese 0.124, gazette 0.083). With page files and verdicts: $3.56 at HEAD,
    now $1.433096 (0.275, 0.432, 0.432, 0.108, 0.102, 0.082). Both lie between
    $0.78 and $2.33.
  - For all 36 estimates (6 folders, 2 forms, 3 settings), every step's
    `max_usd`, `requests_max`, `reused` and `verifier` equal HEAD's, and so does
    every other step's `expected_usd`. Translation's expected cost drops only by
    its plain-version batches' smaller typical answer (slides $1.044 to $0.844,
    gazette $0.247 to $0.197).
- `check_dev_015_direct.py` in the same scratchpad, calling `estimate_assembly`
  directly: 11 of 11 passed. A possible chain's expected cost is 0.25 of a
  chain's request plus, with assembly's verifier on, 0.25 of its verifier
  request; its `max_usd` and `requests_max` equal a chain's; the outline's
  expected cost counts 3,000 tokens a PDF page and its maximum the profile's
  7,784; an unpriced assembly model gives `None` for both costs.
- Limitation: the figures rest on the 2026-12-01 folders, made before DEV-016.
  Once DEV-016 requires `description_language`, their page files no longer load,
  so the second form cannot be checked again on them.

**Implementation Notes**

- `_assembly_before_verdicts` in `pipeline/runner.py` passes the possible
  chains. The design names its caller `_document_before_verdicts`, which adds
  translation's estimate to it.
- New private helper `_share_of` in `costs/budget.py`. A whole request counts at
  a share of 1, so its cost is unchanged.
- `estimate_assembly`'s `reused` also needs no possible chain. Before the
  verdicts exist the outline is always counted, so this changes no estimate.
- The other typical-output constants keep their place; `TYPICAL_PLAIN_...` moved
  after `TYPICAL_PAGE_...` and `TYPICAL_PDF_...` so the block is alphabetical.

### DEV-016 — A figure description's own language

`Status`: `DONE` `Depends On`: `DEV-015` `Acceptance`: `AC-098, AC-099, AC-102`

**Goal**

Build the design's build step 11 (decision 21): page extraction records the
language of each figure's description, and assembly gives the description that
language, so translation translates a description that is not in the target
language even when the figure's printed text is.

**Affected Area**

`src/pydelity/extracting/schemas.py` (`AnswerFigure` and `Figure`),
`src/pydelity/extracting/prompts.py` (the paragraph on languages),
`src/pydelity/extracting/validators.py` (`check_languages`),
`src/pydelity/extracting/extraction.py` (copying an item into the page file),
`src/pydelity/assembling/chains.py` (`_figure`),
`src/pydelity/assembling/schemas.py` (`UnitFigure` docstring), and the generated
`page-json.md`, `document-json.md` and `extraction-checks.md` under
`docs/src/content/docs/reference/`.

**Expected Outcome**

- The extractor's answer, and the extraction verifier's corrected answer, give
  each figure `description_language: str`, between `description` and `text`. The
  paragraph on languages asks for the tag of the language the description is
  written in, with the same rules (`mul`, `und`, `zxx`), and names no language.
  The field's docstring says it can differ from the item's `language`, the
  language of the text printed inside the figure. Extraction's `PROMPT_VERSION`
  (1) and the page file's `schema_version` (`"1.0"`) do not change.
- The `languages` check also fails a description language that is not a valid
  tag, naming the item's ref, so the answer goes back within extraction's check
  retries; a final answer still failing is kept and listed, as for an item's
  language.
- The page file's `Figure.description_language` is in standard form when valid
  (`AR` becomes `ar`) and as the model gave it otherwise.
- In `document.json`, a figure's `description.language` is the page file's
  `description_language`, and its `text.language` is the item's `language`.
- Translation's code does not change. With `translate_to` `en`, an Arabic
  description of a figure whose printed text is English is sent to the
  translator and gets a translation, and a plain version of it while
  `plain_text` is on. The printed text is not sent.
- What stops working: a page file holding a figure without the field fails to
  load, so a run warns `damaged_output` and extracts that page again (a paid
  request in a real run), then verifies its breaks and assembles again. A page
  file with no figure is still reused. The 2026-12-01 folders hold figures, so
  rerunning them re-extracts those pages.
- Try it, free: `.venv/bin/python -m pytest -q -p no:cacheprovider` (tests whose
  figures lack the field fail until Tester updates them), and the scratchpad
  script `check_dev_016.py` that the step report names.

**Self-Check**

The lint commands; pytest and doctests compared by test ID with a run before the
step, newly failing tests listed as replaced contracts for Tester (canned
answers and page files with a figure but no `description_language`); the
reference generator and Markdown formatter, with only the three pages above
changing; and `check_dev_016.py` in the session scratchpad, with the stand-in
for the survey and page-break verification and PydanticAI's `FunctionModel` for
the extractor and translator: `check_languages` on valid, invalid and blank
description tags; a run whose page has a figure with item language `en` and
description language `AR`, with `translate_to` `en` (page file `ar`,
`document.json` languages, the translator request holding the description and
not the printed text); a page file without the field (warning, one new
extraction request); and a page file with no figure (reused, no request).

Ran 2026-12-02 from the repo root on HEAD `f146aa3` with DEV-015's changes
staged (4 files) and DEV-016's unstaged: `git diff -- src docs` (9 files, 102
insertions, 23 deletions), SHA-256
`06ad27165de549ea364791c1ca70c881f964199496474e4c0024ef16add9aa76`; both steps
together, `git diff HEAD -- src docs`, 13 files, 246 insertions, 84 deletions.
No module was added, so no reinstall.

- `.venv/bin/ruff check src scripts`,
  `.venv/bin/ruff format --check src scripts`,
  `.venv/bin/ty check scripts src tests` and `.venv/bin/interrogate src` (100%):
  all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider -rfE`: 346 passed, 20
  failed, against 366 passed before the step (with DEV-015's change). Rerun with
  `--tb=long`, every one of the 20 fails because test data holds a figure
  without `description_language`: an `AnswerItem` or `PageAnswer` built in a
  test (19 validation errors naming `figure.description_language`, through
  `tests/pydelity/extracting/conftest.py`'s `answer_item` or a test's own
  answer), a stand-in extractor answer the model output check rejects ("Exceeded
  maximum output retries"), or a page file a test writes (`OutputError`). These
  are the replaced contract, for Tester to update (canned answers and page files
  gain `description_language`):
  - `tests/pydelity/assembling/test_chains.py`:
    `test_a_figure_after_a_table_is_shown_in_a_cell_and_stays_its_own_unit`,
    `test_each_unit_s_section_path_lists_its_headings_with_their_text`.
  - `tests/pydelity/extracting/test_extraction.py`:
    `test_a_failed_page_stops_the_run_and_the_next_run_extracts_only_what_is_missing`,
    `test_a_one_page_pdf_s_requests_carry_only_its_page`,
    `test_a_page_file_naming_a_missing_crop_is_extracted_again`,
    `test_an_answer_becomes_a_page_file_with_ids_points_and_links`,
    `test_an_inconsistent_survey_still_gives_every_page_a_context`,
    `test_each_request_shows_the_neighboring_pages_the_setting_asks_for[0-openai]`,
    `test_each_request_shows_the_neighboring_pages_the_setting_asks_for[2-anthropic]`,
    `test_no_more_pages_run_at_once_than_the_limit`,
    `test_page_files_rerun_only_when_their_inputs_change`,
    `test_the_first_and_last_pages_show_only_the_neighbor_the_pdf_has`,
    `test_the_same_answer_gives_the_same_items_and_containers_again`,
    `test_turning_the_verifier_on_extracts_again_only_pages_it_has_not_reviewed`.
  - `tests/pydelity/extracting/test_validators.py`:
    `test_a_page_answered_as_one_full_page_figure_passes_every_check_and_hint`,
    `test_captions_check_needs_each_caption_to_name_a_non_caption_item`,
    `test_content_check_finds_wrong_fields_for_the_kind_and_bad_table_grids`,
    `test_languages_check_finds_invalid_tags_and_text_without_a_language`.
  - `tests/pydelity/report/test_html.py`:
    `test_report_draws_extracted_items_numbered_with_links_from_their_issues`.
  - `tests/pydelity/test_api.py`:
    `test_load_leaves_out_the_page_files_of_another_pdf`. Doctests
    (`--doctest-modules src`): 51 passed, 1 skipped, the new example in
    `_standard_form` included.
- `scripts/generate_reference_docs.py`, then the Markdown formatter and
  markdownlint (outside the sandbox): only `page-json.md` (both figure models),
  `document-json.md` (`UnitFigure`) and `extraction-checks.md` (`languages`)
  changed. markdownlint passed.
- `check_dev_016.py` in the session scratchpad
  (/private/tmp/claude-501/-Users-tzz--claude-spares-spare-u9HHpp/37976351-7a81-4d54-9dc2-7bfac85f6670/scratchpad),
  a pytest file on Tester's fixtures, run with
  `.venv/bin/python -m pytest -p tests.conftest -p tests.pydelity.extracting.conftest <path> -q -p no:cacheprovider --rootdir=. -s`:
  3 of 3 passed, with no real request and no cost. The stand-in played every
  model, the extractor and translator included, so `FunctionModel` was not
  needed.
  - `check_languages` on a figure whose `description_language` is `AR` or `ar`:
    no failure; `"not a tag"` or `""`: one `languages` failure each, with
    `item_ref` `f1` and the message "item 'f1' has the description language 'not
    a tag', which is not a valid BCP-47 tag, such as "en" or "ar"".
  - A two-page run with `translate_to="en"` and `plain_text` on, where page 0
    holds a figure with item language `en`, printed text `IRS` and an Arabic
    description tagged `AR`: the page file holds `description_language` `ar` and
    `language` `en`; in `document.json` the description's `language` is `ar` and
    the printed text's `en`; the translator's only text is the Arabic
    description, which gets `[en] ...` and a plain version of it; `IRS` and the
    other English texts are copied as their own translations.
  - The same folder with `description_language` removed from `pages/0000.json`:
    the next run warns "0000.json is not valid:
    items.0.figure.description_language: Field required; extracting page 1
    (index 0) again", sends one extractor request (page 0), reuses page 1, which
    has no figure, verifies the break and assembles again, and translation
    reuses its answer since no text changed.
  - An extractor that keeps answering `"not a tag"`: 3 requests for that page
    (the first and 2 check retries), the page file keeps `"not a tag"` as given,
    and the run's review list holds one `extraction` `languages` issue for
    `p0000-001`.

**Implementation Notes**

- Private helpers added: `_language_problems` in `extracting/validators.py`,
  which `check_languages` now calls for each item, and `_standard_form` in
  `extracting/extraction.py`, used for the item's language and the
  description's.
- The paragraph on languages also says that a figure's `language` is the
  language of the text printed inside it, so the two tags are not confused.
  `AnswerFigure.description` keeps "in the language of the page's text".
  Extraction's `PROMPT_VERSION` stays 1, as the design requires, so a page file
  with no figure is reused.

### DEV-017 — A joined unit's role and label

`Status`: `DONE` `Depends On`: `DEV-016` `Acceptance`: `AC-108`

**Goal**

Build the design's build step 14 (decision 24): a unit joined across pages takes
its role and label from its first piece whose item has the unit's kind, so a
table whose first piece is a heading item stays a table.

**Affected Area**

`src/pydelity/assembling/chains.py` (`_answer_unit`),
`src/pydelity/assembling/schemas.py` (the `role` and `label` docstrings of
`Unit`), and the generated `document-json.md` under
`docs/src/content/docs/reference/`.

**Expected Outcome**

- A unit built from a chain answer takes its role and label from its first
  piece, in reading order, whose item has the unit's kind, or from its first
  piece when none has. Its ID, container and each text's language still come
  from its earliest piece and first source.
- A table joined across pages whose first piece is a heading item is a table
  unit with its first table piece's role and label. The outline request does not
  list it as a heading, and no unit's `section_path` names it. A list joined
  from a text item and a list item takes the list's role and label.
- No file format changes, and saved answers are reused as before.
- Try it, free: the scratchpad script `check_dev_017.py`, which also rebuilds,
  with no request, the units of the saved chain answers in
  `pydelity-output/real-0.5.0b/extra/afrikaans_math_grade_1_term_1` (PDF pages
  10–11) and `caps_english_hl_grade_3` (PDF pages 89–90) and prints each joined
  table's kind, role and label. In those folders, deleting `document.json` and
  running assembly again reuses every chain answer, but sends the outline
  request again (one paid request carrying the whole PDF), since the heading
  units it lists change.

**Self-Check**

The lint commands; pytest and doctests compared by test ID with a run before the
step; the reference generator, formatter and markdownlint, with only
`document-json.md` changing; and `check_dev_017.py` in the session scratchpad: a
two-page chain whose answer puts a heading text item in a table's first row
(table unit with the table piece's role and label, not offered to the outline,
in no `section_path`), a list joined from a text item and a list item (the
list's role and label), and the two real folders above.

Ran 2026-12-02 from the repo root on HEAD `64211ab`, with only DEV-017's changes
in `src` and `docs`: `git diff -- src docs` (3 files, 29 insertions, 11
deletions), SHA-256
`420fd92ac22d62dc06d90d8095f02e2215518453cb3b907a1aed28c6ec0ae38f`. No module
was added, so no reinstall.

- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests`,
  `.venv/bin/ty check scripts src tests` and
  `.venv/bin/interrogate scripts src tests` (100%): all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider --numprocesses auto -rfE`:
  369 passed before the step and 369 passed after it, so no test's contract
  changed. Doctests (`--doctest-modules src`): 51 passed, 1 skipped.
- `scripts/generate_reference_docs.py`, then the Markdown formatter and
  markdownlint (outside the sandbox, which blocks uv's cache): only
  `document-json.md` changed (`Unit.kind`, `label` and `role`). markdownlint
  passed.
- `check_dev_017.py` in the session scratchpad
  (/private/tmp/claude-501/-Users-tzz--claude-spares-spare-bGSi9G/bb933765-2267-4b45-a688-d52ac2e761b2/scratchpad),
  a pytest file on Tester's fixtures, run with
  `.venv/bin/python -m pytest -p tests.conftest -p tests.pydelity.assembling.conftest <path> -q -p no:cacheprovider --rootdir=. -s`:
  4 of 4 passed, with no real request and no cost. With HEAD's
  `assembling/chains.py` put back for one run, all 4 failed, then the change was
  restored and they passed again.
  - Stand-in run: a box drawn as a frame holding a heading item on page 0 and as
    a table on page 1 (`mismatched_boxes`), joined into one table whose first
    row is the heading's text. `u-p0000-002` is a `table` unit with role `body`
    and label `Body` and pieces `p0000-002`, `p0001-001`. The outline request
    lists the real heading `u-p0000-001` and not `u-p0000-002`, the outline has
    one node, no unit's `section_path` names `u-p0000-002`, and assembly lists
    no issue. On HEAD's code the unit had role `heading` and label `Heading`.
  - Stand-in run: a heading text item on page 0 joined by `continue_entry`
    (`space`) into the first entry of a list on page 1. The unit is a `list`
    with role `body` and label `Body`, entries "1. Count all the numbers to
    twenty." and "Write them down.", and no outline request is sent. On HEAD's
    code it stayed a heading, so an outline request was sent, which the stand-in
    had no answer for.
  - Real folders of 2026-12-02, rebuilt with no request from their page files,
    verdicts, decisions in `document.json` and saved chain answers that pass
    every check: `afrikaans_math_grade_1_term_1` rebuilt 15 units, and only
    `u-p0009-001` (table, PDF pages 10–11) changes, from `heading`/`heading` to
    `body`/`table`; it was an outline node and in a `section_path`.
    `caps_english_hl_grade_3` rebuilt 21 units, and only `u-p0088-014` (table,
    PDF pages 89–90) changes, from `heading`/`section_heading` to
    `body`/`curriculum_table`; it was an outline node.

**Implementation Notes**

- The `kind` docstring of `Unit` said a unit's kind came from its earliest item,
  which a chain's answer can contradict (a table whose first piece is a heading
  text item). It now says a unit built from a chain's answer has the answer's
  kind. `answer_units`' docstring follows the new role and label rule.

### DEV-018 — Cells that go on past a break

`Status`: `DONE` `Depends On`: `DEV-017` `Acceptance`: `AC-106, AC-107, AC-110`

**Goal**

Build the design's build step 13 (decision 23): a verdict can say that a cell
reaching the bottom of the earlier page's table, such as a label spanning the
rows beside it, goes on past the break, and assembly keeps it as one cell whose
`row_span` covers its rows on both pages.

**Affected Area**

`src/pydelity/verifying/schemas.py` (`ContinuingCell`, `continuing_cells` on
`ContinuingPiece`), `src/pydelity/verifying/validators.py` (`_JOIN_FIELDS`,
`_JOIN_ONLY_FIELDS`, `check_joins`, `check_repeats`, `compare_verdicts`),
`src/pydelity/verifying/prompts.py` (the tables paragraph of the verdict rules),
`src/pydelity/assembling/chains.py` (`apply_verdict`, `ChainContext.joins` and
`_cell_joins`, `_row_drops`), `src/pydelity/assembling/validators.py`
(`check_verdict_joins`), `src/pydelity/assembling/prompts.py` (the chain and
decision rules, `_break_text`), and the generated verdict and assembly-checks
pages under `docs/src/content/docs/reference/`.

**Expected Outcome**

- `ContinuingPiece.continuing_cells: list[ContinuingCell] | None`, after
  `cell_joins`: a list for `append_rows` and `merge_split_row`, empty when no
  cell goes on, and null for every other join. `ContinuingCell` holds
  `earlier_cell`, `earlier_row`, `later_cell` (null when the later table's first
  row after the repeated header rows has no cell under it) and `text_join` (the
  values and meanings of `cell_joins`). In `merge_split_row`, a later cell that
  a continuing cell names has null in `cell_joins`. The verdict rules explain
  the field in their tables paragraph, with a label spanning the rows beside it
  as the example. Page-break verification's `PROMPT_VERSION` (1) and the break
  file's `schema_version` (`"1.0"`) do not change.
- `joins` fails a continuing cell whose earlier cell is not in the earlier table
  or does not reach its last row, whose later cell is not in the later table's
  first row after the repeated header rows, whose `text_join` is not null with
  no later cell, an earlier or later cell named twice, and, in
  `merge_split_row`, a named later cell with a `cell_joins` value. `repeats`
  fails a `repeat` later cell that is empty or does not match the earlier cell.
  The verifier's comparison gives one `verdicts_differ` difference per earlier
  cell that one verdict names and the other does not, or names with another
  later cell or text join. Assembly's decision answers pass the same checks.
- Assembly leaves out the later cell of a `repeat` (`left_out` reason
  `repeat_cell`), joins each continuing cell's earlier and later cell by its
  `text_join` (**Joining text**), and leaves those two cells out of the
  split-row pairs. The chain request lists `continuing_cells` with each piece,
  and its rules say where the spanning cell goes and that its `row_span` covers
  its rows on both pages. `verdict_joins` applies the spanning-cell rules of
  **Checks**, and `coverage` still sends back an answer that loses, repeats or
  adds a piece. `apply_verdict` lists a continuing cell that names no cell of
  its tables as `verdict_not_applied` and leaves it out.
- What stops working: a verdict file holding a piece without `continuing_cells`
  fails to load, so a run warns `damaged_output` and verifies that break again
  (a paid request in a real run), then assembles again. An assembly decision
  file and a `document.json` holding such a verdict are made again. A verdict
  file with no piece is still reused. The 2026-12-02 folders hold pieces, so
  rerunning them verifies those breaks again.
- Try it, free: `.venv/bin/python -m pytest -q -p no:cacheprovider` (tests whose
  verdicts lack the field fail until Tester updates them, and are listed), and
  the scratchpad script `check_dev_018.py` that the step report names. The
  user's reruns on real PDFs belong to `AC-111`.

**Self-Check**

The lint commands; pytest and doctests compared by test ID with a run before the
step, newly failing tests listed as replaced contracts for Tester; the reference
generator, Markdown formatter and markdownlint, with only the verdict and
assembly-checks pages changing; and `check_dev_018.py` in the session
scratchpad, with small page files built in code and PydanticAI's `FunctionModel`
or the stand-in for the joiner: each `joins` and `repeats` failure above and a
passing verdict; `compare_verdicts` on two verdicts that differ in one
continuing cell; a two-page table whose label spans the rows beside it, joined
with more text on the later page beside a new row (`append_rows`), with empty
later cells beside a split row (`merge_split_row`), and with a `repeat` later
cell; `verdict_joins` accepting the right answer and failing one whose spanning
cell holds another earlier cell, sits apart from its later cell, or ends above a
row holding later cells beside it; and `coverage` failing an answer that loses a
piece.

Ran 2026-12-02 from the repo root on HEAD `49b6350`, with only DEV-018's changes
in `src` and `docs`: `git diff -- src docs` (11 files, 1258 insertions, 106
deletions), SHA-256
`16cea9a1ab9e4f2cbd638bf5fe8c3a43d44aa47df2f0f0944b482c6bb8c64f50`. No module
was added, so no reinstall.

- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests`,
  `.venv/bin/ty check scripts src tests` and
  `.venv/bin/interrogate scripts src tests` (100%): all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider --numprocesses auto -rf`:
  369 passed before the step; after it 287 pass and 82 fail, all from replaced
  contracts. 68 fail because their verdict fixtures lack the now required
  `continuing_cells` (pydantic `Field required`, or the stand-in's verdict
  rejected so the judge gives no usable answer). With the field given a default
  of null for one run, then restored, 14 still failed, each for an intended
  change: a table piece whose `continuing_cells` is null fails `joins` ("uses
  append_rows, so continuing_cells must be set"), a piece's dump gains the key,
  and the `repeat` note now ends "in cell_joins and continuing_cells". The 82
  IDs are in `dev018_failing_tests.txt` in the session scratchpad: 25 in
  `verifying/test_validators.py`, 16 in `assembling/test_assembly.py`, 16 in
  `assembling/test_chains.py`, 12 in `translating/test_translation.py`, 6 in
  `verifying/test_verification.py`, 4 in `assembling/test_reruns.py` and 3 in
  `report/test_html.py`. Doctests (`--doctest-modules src`): 52 passed, 1
  skipped.
- `scripts/generate_reference_docs.py`, then the Markdown formatter and
  markdownlint (outside the sandbox): `page-break-json.md`,
  `page-break-checks.md`, `assembly-checks.md` and `document-json.md` changed.
  `document-json.md` changes because `decisions[].verdict` holds the verdict's
  pieces. markdownlint passed.
- `check_dev_018.py` in the session scratchpad, a pytest file on Tester's
  fixtures, run with
  `.venv/bin/python -m pytest -p tests.conftest -p tests.pydelity.assembling.conftest <path> -q -p no:cacheprovider --rootdir=. -s`:
  4 of 4 passed, with no real request and no cost. It cannot run on HEAD, which
  has no `continuing_cells`.
  - Page-break checks on the page files of a stand-in run (a label spanning the
    last two rows of the earlier table): the right verdict and an empty list
    pass every check. `joins` fails each of: an earlier cell the table lacks,
    one whose rows end above the last row, a later cell its row lacks, a text
    join with no later cell, an earlier cell named twice, a later cell named
    twice, null on `append_rows`, and a list on `continue_text`. `repeats` fails
    a `repeat` later cell whose text differs. `compare_verdicts` gives one
    difference, field `continuing_cells`, row 1, cell 0, kept
    `{later_cell: 0, text_join: space}` and verifier `no_space`, and none for a
    verdict against itself.
  - `append_rows` stand-in run: the label "Week 1" goes on as "and patterns"
    beside a new row. The joined table's label cell reads "Week 1 and patterns"
    with `row_span` 4, and assembly lists no issue. On the rebuilt context,
    `verdict_joins` fails answers whose spanning cell spans 2 rows, sits apart
    from its later cell, holds another earlier cell, or is a copied page row; an
    answer that loses the later cell fails `coverage` and `verdict_joins`.
  - `merge_split_row` stand-in run: the label's later cell is empty beside the
    split row. The table keeps "Week 1" with `row_span` 2 and the merged row
    reads "Add to ten" and "Use the number line", with no issue. An answer that
    puts the empty later cell in the merged row fails `verdict_joins`. A verdict
    giving that cell a `cell_joins` value fails `joins` and is applied with one
    `verdict_not_applied` issue; so is a continuing cell naming a missing
    earlier cell.
  - `repeat` stand-in run: the later page prints "Week 1" again. The table keeps
    it once with `row_span` 4, `left_out` holds `p0001-001` row 0, cell 0 as
    `repeat_cell`, and assembly lists no issue.

**Implementation Notes**

- Assembly decides which continuing cells apply in one private function,
  `_continuing_cells` in `assembling/chains.py`, which `_row_drops` and the new
  `ChainContext.continuing_cells` both call, so the issues, the drops, the
  joins, the chain request and `verdict_joins` agree. Pieces are not copied,
  since `ChainContext.pieces` finds a piece's position by identity. When two
  continuing cells name one cell, the first that applies wins.
- `verdict_joins` treats a cell as a spanning cell when it holds the earlier
  cell of any piece's continuing cell in the chain, so a label spanning three
  pages is one spanning cell for both breaks. The reach rule counts every cell
  of the unit's rows, spanning cells included.
- A copied page row that holds a continuing cell's earlier cell fails
  `verdict_joins` when a later cell applies, since the copied cell cannot hold
  it. With no later cell, the copied row passes.
- The HTML report's piece list shows "Continuing cells", such as
  `row 1, cell 0 to cell 0 (space)`, after "Cell joins", and its break-labels
  doctest sets the new field.
- `_value` writes a continuing cell's compared values in braces, such as
  `{later_cell: 0, text_join: space}`, for the difference message.

### DEV-019 — Pictures in table cells and the `images_dropped` hint

`Status`: `DONE` `Depends On`: `DEV-018` `Acceptance`:
`AC-103, AC-104, AC-110, AC-112`

**Goal**

Build the design's build step 15 (decision 25): page extraction gives each
picture shown in a table cell as a figure that names its cell, `document.json`
lists such figures in their cells, and a hint lists the images inside a table
that no figure covers.

**Affected Area**

`src/pydelity/extracting/schemas.py` (`AnswerFigureCell`, `FigureCell`, `cell`
on `AnswerFigure` and `Figure`), `src/pydelity/extracting/prompts.py` (the
figure line of the content paragraph, for the extractor and its verifier),
`src/pydelity/extracting/validators.py` (`check_content` and the new hint, last
in `HINTS`), `src/pydelity/extracting/text_layer.py` (`PageText.images` in
`read_page_text`), `src/pydelity/extracting/extraction.py` (mapping the table
ref to its ID), `src/pydelity/review.py` (`ExtractionHintName`),
`src/pydelity/verifying/prompts.py` (`item_line`),
`src/pydelity/assembling/chains.py` (placed figures per page cell, `_table`,
`_answer_table`, `_offered_figures`), `src/pydelity/assembling/validators.py`
(`check_references`), `src/pydelity/assembling/schemas.py` (`UnitCell.figures`
docstring), and the generated `page-json.md`, `document-json.md` and
`extraction-checks.md`.

**Expected Outcome**

- The extractor's answer and the page file give each figure `cell`, placed first
  in the figure's fields: an `AnswerFigureCell` (`table` ref, `row`, `cell`,
  from 0) or a `FigureCell` (the table's item ID) for a picture shown in a table
  cell, else null. A ref that names no item gives null in the page file, as
  `caption_of` does. The rules ask for each picture in a table cell as a figure
  item of its own after its table, with its description, description language
  and printed text. Extraction's `PROMPT_VERSION` (1) and the page file's
  `schema_version` (`"1.0"`) do not change.
- `content` fails a `cell` whose `table` names no table item on the page or
  whose row or cell that table does not have, and the answer goes back within
  the check retries. `item_line` shows a figure's `cell`, so page-break and
  chain requests see where each picture sits.
- `read_page_text` fills `PageText.images` with the box, on the upright grid, of
  each image placement, inline images included, whose shorter side is at least
  18 points. The `images_dropped` hint, run last, gives one difference, with the
  table's ref and the image's box, for each such image whose center lies in a
  table's box and that no figure's box covers, leaving out an image whose box
  holds the whole table. It never sends the answer back. Its issues go on the
  review list with the page and the table's item ID, and the verifier's request
  lists them with the other hints' differences.
- In `document.json` a placed figure stays a figure unit in reading order, and
  the cell holding its page cell lists its unit ID in `figures`, after the
  figures the chain answer gives: in a single-page table, in a joined table's
  answer cell whose sources hold the page cell, and in a row the answer copies
  whole. No chain request offers a placed figure, and `references` fails a cell
  answer naming one. A placed figure whose page cell a verdict leaves out stays
  its own unit and no cell lists it.
- What stops working: a page file holding a figure without `cell` fails to load,
  so a run warns `damaged_output` and extracts that page again (a paid request
  in a real run), then verifies its breaks and assembles again. A page file with
  no figure is still reused. The 2026-12-02 folders hold figures, so rerunning
  them extracts those pages again.
- Try it, free: `.venv/bin/python -m pytest -q -p no:cacheprovider` (tests whose
  figures lack `cell` fail until Tester updates them, and are listed), the
  scratchpad script `check_dev_019.py`, and a few lines of Python, given in the
  step report, that print `PageText.images` for
  `data/afrikaans_math_grade_1_term_1.pdf` pages 8, 11 and 212 with no model
  request.

**Self-Check**

The lint commands; pytest and doctests compared by test ID with a run before the
step, newly failing tests listed as replaced contracts for Tester; the reference
generator, formatter and markdownlint, with only `page-json.md`,
`document-json.md` and `extraction-checks.md` changing; `read_page_text` on the
three Afrikaans pages above, listing the measured pictures and not the 11–15
point parts; and `check_dev_019.py` in the session scratchpad, with small PDFs
made with PyMuPDF that place images inside and outside a table's box and the
stand-in or `FunctionModel` for the extractor and joiner: `content` on a good
and a bad `cell`; the hint on an uncovered image (one difference, answer not
sent back, review issue with page and table ID), on a figure covering two
images, on an image holding the whole table, on an image under 18 points and on
a page with no page text (nothing listed); the page file's `cell` with the
table's ID; and `document.json` cell figures for a single-page table, a joined
table's answer cell and a copied row, a placed figure absent from the chain
request, and `references` failing a cell answer that names one.

Ran 2026-12-02 from the repo root on HEAD `1836422` (DEV-018 committed), with
only DEV-019's changes in `src` and `docs`: `git diff -- src docs` (18 files,
480 insertions, 85 deletions), SHA-256
`6571947dc274ca35696012764a7703782a7e199d326f22d080f427e44a624d1b`. No module
was added, so no reinstall.

- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests` and
  `.venv/bin/interrogate scripts src tests` (100%): passed.
  `.venv/bin/ty check scripts src tests` passes on `src` and `scripts` and
  reports 6 `missing-argument` errors in Tester's files, each a `PageText(...)`
  without the now required `images`: `tests/pydelity/extracting/conftest.py:119`
  (`no_page_text`) and `tests/pydelity/extracting/test_validators.py` lines 516,
  559, 845, 1298 and 1305.
- `.venv/bin/python -m pytest -q -p no:cacheprovider --numprocesses auto -rfE`:
  on HEAD 287 pass and 82 fail (DEV-018's replaced contracts, not yet updated by
  Tester). After the step 253 pass, 104 fail and 12 error, all from replaced
  contracts. With `PageText.images`, `AnswerFigure.cell` and `Figure.cell` given
  defaults for one run, then restored, 85 failed: DEV-018's 82 and 3 that
  compare the list of extraction hints, which now ends with `images_dropped`
  (`test_every_hint_difference_is_a_review_issue_and_never_a_check_failure`,
  `test_a_page_answered_as_one_full_page_figure_passes_every_check_and_hint` and
  `test_a_page_no_verifier_reviewed_keeps_its_extraction_and_lists_each_difference`).
  The other 31 come from the new required fields: a `PageText` built without
  `images` (the `no_page_text` fixture's 12 errors and two tests), and answers
  or stored page files whose figures lack `cell` (pydantic `Field required`, or
  the stand-in's answer rejected so the extractor gives no usable answer). The
  116 IDs are in `dev019_failing_tests.txt` in the session scratchpad. Doctests
  (`--doctest-modules src`): 52 passed, 1 skipped.
- `scripts/generate_reference_docs.py`, then the Markdown formatter and
  markdownlint (outside the sandbox): `page-json.md`, `document-json.md` and
  `extraction-checks.md` changed as planned, and also `assembly-checks.md` (the
  `references` rule for placed figures), and `page-break-json.md`,
  `pdf-survey-json.md` and `run-json.md`, whose review issue `source` list gains
  `images_dropped`. markdownlint passed.
- `read_page_text` on `data/afrikaans_math_grade_1_term_1.pdf`, no model
  request: PDF page 8 places 37 images and keeps 32 (left out: shorter sides
  13.2, 15.3, 13.2, 10.9 and 10.9 points), page 11 places 67 and keeps 66 (left
  out: 12.9), page 212 places 6 and keeps 6. On the 2026-12-02 page files of
  `pydelity-output/real-0.5.0b/extra/afrikaans_math_grade_1_term_1/`, read as
  raw JSON with their boxes mapped to the grid, the hint lists every kept image
  under its table: 32 under `p0007-002`, 66 under `p0010-001` and 6 under
  `p0211-002`, none under `p0211-003`.
- `check_dev_019.py` in the session scratchpad, a pytest file on Tester's
  fixtures, run with
  `.venv/bin/python -m pytest -p tests.conftest -p tests.pydelity.assembling.conftest -p tests.pydelity.extracting.conftest <path> -q -p no:cacheprovider --rootdir=. -s`:
  7 of 7 passed, with no real request and no cost. It cannot run on HEAD, which
  has no `cell` or `images`.
  - `content`: no cell, row 0 cell 1, and row 1 cell 0 of a table whose row 0
    cell spans two rows pass. A cell naming no item, naming a text item, row 2,
    and row 1 cell 1 (covered by the span) each fail once, with the messages the
    design gives.
  - `_figure_cell` maps ref `t1` to the table's item ID, and a ref naming no
    item or no cell to null.
  - A PDF made with PyMuPDF holding a red picture at 200 by 60 points and a blue
    one 10 points wide, with `/Rotate` 0, 90, 180 and 270, each read with an
    upright rotation of 0 and of 90: `images` holds one box, the red picture's,
    equal to the box of its red pixels in the rendered page mapped to the grid,
    in all 8 cases. The thin picture is left out.
  - The hint: an uncovered image inside the table gives one difference with
    `item_ref` `t1` and `box`; a figure over it, an image holding the whole
    table, an image outside the table and a page with no images give none; two
    stacked images give two, and one figure over both gives none. It is the last
    entry of `HINTS`.
  - Extraction stand-in runs on that PDF with a table over the picture: with no
    figure and the verifier off, the page file's `hints` hold the difference and
    its one issue has item ID `p0000-001`; with the verifier on, its request
    lists the `images_dropped` line and, since it passed the page, the issue is
    left out as for every hint. Each run makes one extractor request. With a
    figure naming row 0, cell 1 of `t1`, the page file's figure has `cell`
    `{table: p0000-001, row: 0, cell: 1}`, no hint difference, and the
    verifier's request shows the answer's cell with ref `t1`.
  - Assembly stand-in runs: a single-page table lists `u-p0000-002` in row 1,
    cell 1, and the figure stays a figure unit. A two-page table joined by
    `append_rows` with one repeated header row lists `u-p0000-002` in the copied
    row 1 and `u-p0001-003` in the answer's row 2, cell 1; the figure placed in
    the later page's repeated header row, which the answer leaves out, is in no
    cell; all three stay figure units; assembly lists no issue. `item_line`
    shows `"cell": {"table": "p0000-001", "row": 1, "cell": 1}`. On the rebuilt
    context `placed` holds the three figures, `offered` is empty, the answer
    passes every check, and one naming `p0001-003` in a cell's figures fails
    `references` alone.

**Implementation Notes**

- `PageText.images` is required, like the other fields of `PageText`. Every
  `PageText` in `src` comes from `read_page_text`, so only Tester's fixtures
  build one without it.
- A cell lists placed figures after the figures the answer gives. In a copied
  row `_table` fills each cell from `ChainContext.placed`; in an answer cell
  `_placed_in` lists the placed figures of the page cells its sources hold, in
  reading order. A figure whose `cell` names a table, row or cell that does not
  exist (kept after the check retries) is not placed, so it may be offered.
- `_offered_figures` skips a placed figure but keeps the run of figures after a
  table going, so an unplaced figure after a placed one is still offered.
- `_figure_problem` in `assembling/validators.py` now takes the reference and
  checks placed figures first, which keeps `_reference_problem` under ruff's
  limit on return statements.
- The extraction verifier reviews the extractor's answer, so its request names
  the table by ref; page-break and chain requests use `item_line`, which names
  it by item ID.
- On the real pages most pictures are placed twice, a box and a slightly smaller
  box inside it, so the hint lists both. One figure over the picture covers both
  centers. On answers that give no figure items, as the 2026-12-02 runs did, a
  page's review list can hold dozens of `images_dropped` issues for one table
  (66 on PDF page 11).
- The hint's docstring states the 20 grid units of `_CONTAINER_TOLERANCE` as a
  number, as the artifacts hint does, since the docstring is published in
  `extraction-checks.md`.

### DEV-020 — Spanning cells checked page by page

`Status`: `DONE` `Depends On`: `DEV-019` `Acceptance`: `AC-106, AC-107`

**Goal**

Build the design's build step 16 (decision 23 as revised, **Joining text**,
**Checks**) for findings
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003`
and
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004`
of the fourth implementation re-review: `verdict_joins` accepts nested labels
that start in different rows and a label over several breaks whose middle page
gives its column as one cell per row, and fails the wrong answers the review
listed as limitations of the same rules.

**Affected Area**

`src/pydelity/assembling/chains.py` (`ChainContext.stands_on`, `joins`,
`_cell_joins`), `src/pydelity/assembling/validators.py` (`check_verdict_joins`
and its helpers `_continuing_atoms`, `_spanning_cell`, `_spanning_problems`,
`_reach_problems`, `_split_cells`, `_table_join_problems`),
`src/pydelity/assembling/prompts.py` (the `continuing_cells` item of the chain
rules), `src/pydelity/verifying/prompts.py` (the paragraph on cells that go on),
and the generated `docs/src/content/docs/reference/assembly-checks.md`.

**Expected Outcome**

- `ChainContext.stands_on(cell)` gives the earlier cell a continuing cell stands
  on: its own earlier cell when the verdicts keep it; when they leave it out as
  the `repeat` later cell of a continuing cell at the break before, the cell
  that one stands on; otherwise `None`. `joins` pairs that cell with the
  continuing cell's later cell by its text join, so a label reprinted on a
  middle page joins the next page's text to the cell that printed it first.
- `verdict_joins` checks spanning cells as **Checks** says. A spanning cell is
  an answer cell that holds a cell a continuing cell stands on, and it carries
  every continuing cell that stands on a cell it holds. Its page cells are the
  cells it holds and the left-out later cells of the continuing cells it
  carries. It fails when a copied row holds a cell a continuing cell stands on
  (with or without a later cell), and when a spanning cell sits outside the
  table unit that holds both tables of a piece it carries, holds a cell of
  another table, misses a named later cell that is kept, lists one table's
  sources apart or out of page order, holds page cells of one table that do not
  lie one under another (a left-out later cell first), or has a `row_span` that
  misses a row of that table unit holding a cell outside spanning cells from a
  page cell's rows, or, for a continuing cell naming no later cell, from the
  later table's first row after the repeated header rows. Other spanning cells
  never count for the reach, so a label inside another keeps its own cell. A
  continuing cell that stands on no cell is not checked. When spanning cells
  hold every kept cell of one table, the table unit that holds both is the one
  holding them and the other table's rows. `coverage` and the other rules do not
  change.
- The chain rules' `continuing_cells` item says what decision 23 says: one
  spanning cell per label in the table unit that holds both tables, its sources
  page by page and top to bottom on each page, over any number of breaks whether
  a middle page gives the column as one cell or one per row, a label inside
  another with a spanning cell of its own, a `row_span` that covers its rows on
  every page, and every other cell in its own row. The verdict rules' paragraph
  on cells that go on adds that when a page gives a label's column as one cell
  per row, the continuing cell names the cell in the table's last row, even when
  it is empty. Both steps' `PROMPT_VERSION` stays 1, and the
  `check_verdict_joins` docstring, published as `assembly-checks.md`, follows
  the new rules.
- What changes for saved work: answers the old rules accepted now fail, such as
  a copied page row holding a label with no later cell, a spanning cell placed a
  row below its earlier rows or holding a cell beside it, and a label split into
  two cells around a `repeat` on a middle page. Saved verdicts and chain answers
  are reused, since the prompt versions stay 1, so a folder made at `8445816` or
  later keeps the chains the old rules split until it is rerun with `overwrite`
  (the design's risk).
- Try it, free: `.venv/bin/python -m pytest -q -p no:cacheprovider` and the
  scratchpad script `check_dev_020.py` that the step report names. The user's
  reruns on real PDFs belong to `AC-111`.

**Self-Check**

The lint commands; pytest and doctests compared by test ID with a run before the
step, newly failing tests listed as replaced contracts for Tester; the reference
generator, Markdown formatter and markdownlint, with only `assembly-checks.md`
changing; and `check_dev_020.py` in the session scratchpad, on Tester's fixtures
with the stand-in joiner, with no real request:

- Nested labels that start in different rows (an outer label over rows 1–3 and
  an inner one in row 3, both going on): the right answer passes and the
  document joins the table with spans 5 and 3; one whose outer cell holds the
  inner label fails.
- Three pages whose middle page gives the label's column as one empty cell per
  row: one spanning cell over the three pages passes; the Reviewer's four-break
  probe joins into one table.
- The review's limitations: a `repeat` later cell whose spanning cell ends at
  the break, a spanning cell holding a cell beside it, a spanning cell placed a
  row below its earlier rows, and a label in two cells around a `repeat` on a
  middle page each fail; the right answer to the last passes and joins the third
  page's text to the first page's cell; a `merge_split_row` later table whose
  only kept content is the spanning cell passes.
- A copied row holding a label with no later cell fails, and the DEV-018 cases
  (one label, labels starting in one row, `repeat`, empty later cells) still
  pass.
- The Reviewer's reproducers in `/tmp/claude-501/rv12-a/test_rv_assembly.py`
  rerun, with their results recorded.

Ran 2026-12-02 from the repo root on HEAD `e5d2829`, with only DEV-020's changes
in `src` and `docs`: `git diff -- src docs` (5 files, 608 insertions, 192
deletions), SHA-256
`f7d4a80e21f5d5371ca224487d874a4d8e1d3cc0f3bd98fd72c2f28b040cfca8`. No module
was added, so no reinstall.

- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests`,
  `.venv/bin/ty check scripts src tests` and
  `.venv/bin/interrogate scripts src tests` (100%): all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider --numprocesses auto`,
  compared by test ID through `--junitxml`: 400 passed before the step; after it
  the same 400 IDs run, 397 pass and 3 fail, each a replaced contract. They are
  the cases `it holds another earlier cell`, `it sits apart from its later cell`
  and `it ends above rows of the cells beside it` of
  `tests/pydelity/assembling/test_chains.py::test_a_spanning_cell_that_breaks_its_rules_is_sent_back_with_what_it_breaks`.
  Each answer still fails `verdict_joins` once and is sent back, but the test
  looks for the old message: the first now gets "... comes after
  p0000-001/r1/c0, so it must start in row 3 of p0000-001, the row after the
  last row of p0000-001/r1/c0", the second "... must hold p0001-001/r0/c0 too",
  and the third "... cells from the page rows of p0001-001/r0/c0 are in rows 3
  and 4, which must lie within its rows". Doctests (`--doctest-modules src`): 52
  passed, 1 skipped, as before.
- `.venv/bin/python scripts/generate_reference_docs.py`, then
  `uv run --locked prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  and `uv run --locked prek run markdownlint-cli2 --all-files` (outside the
  sandbox, which blocks uv's cache): only `assembly-checks.md` changed, and
  markdownlint passed.
- `check_dev_020.py` in the session scratchpad, run with
  `.venv/bin/python -m pytest -p tests.conftest -p tests.pydelity.assembling.conftest <path> -q -p no:cacheprovider --rootdir=. -s`:
  7 of 7 passed, with no real request and no cost.
  - Nested labels, the outer cell holding the inner label as well: fails
    `verdict_joins` three times ("p0000-001/r3/c0 comes after p0000-001/r1/c0,
    so it must start in row 4") and the chain stays split.
  - Three pages with a `repeat` on the middle page and a `space` join on the
    third: the answer whose spanning cell holds `p0000-001/r1/c0` and
    `p0002-001/r0/c0` with `row_span` 6 passes every check on the first try; the
    label reads "Week 1 (end)" and `left_out` holds `p0001-001` row 0, cell 0 as
    `repeat_cell`, with no issue. Keeping the third page's label in a cell of
    its own fails ("the cell that holds p0000-001/r1/c0 must hold
    p0002-001/r0/c0 too").
  - A label with no later cell: copying its page row whole fails ("a cell of its
    own must hold it, not the copied row p0000-001/r1"); a spanning cell with
    `row_span` 4 passes.
  - A label's text over an empty earlier cell: sources `p0000-001/r1/c0`,
    `p0000-001/r2/c0`, `p0001-001/r0/c0` pass and read "Week 1 and more"; the
    same cells out of page order fail on order and on rows.
- The Reviewer's reproducers, copied to the scratchpad's `rv/` folder and run
  the same way: `test_rv_assembly.py` 13 of 13 ran.
  - Now joined on the first try with no issue: the nested labels of the first
    finding (spans 5 and 3), the second finding's three pages with the middle
    page in one empty cell per row (one spanning cell of `row_span` 5 over the
    three pages), and the later table whose only kept content is the spanning
    cell (`merge_split_row`).
  - Still joined: one label, two labels in one row, repeated header rows, a
    label over two breaks, the `merge_split_row` cell join that gives way, and
    the skipped continuing cells.
  - Now failing `verdict_joins`, each a limitation the review listed: the
    `repeat` later cell whose spanning cell ends at the break ("cells from the
    page rows of p0001-001/r0/c0, which the verdicts leave out, are in rows 3
    and 4"), a spanning cell holding the cell beside its later cell, a spanning
    cell placed a row below its earlier rows, and the label in two cells around
    a `repeat` on a middle page. The control with a short span still fails.
  - `test_multi.py` (four breaks, middle pages given as one cell, one cell per
    row, or a mix): 3 of 3 join into one table with no issue.
  - `test_rv_verifying.py`, run with `-p tests.pydelity.verifying.conftest`: 4
    of 4 passed; page-break verification's checks did not change.

**Implementation Notes**

- `ChainContext.stands_on` follows `repeat` later cells back through
  `_repeated_cells`, a private cached map from each such later cell to its
  continuing cell's earlier cell, until it reaches a cell the verdicts keep.
  Each step goes back one break, so the loop ends.
- `verdict_joins` finds spanning cells in `_spanning_cells` and attributes their
  failures: whether a spanning cell sits in the table unit that holds both and
  holds each named later cell is checked for each piece it carries, while the
  order of its page cells (`_page_cell_problems`) and its reach
  (`_reach_problems`) are checked once, with the first piece it carries. A
  copied row holding a cell that a continuing cell stands on is named once, with
  the continuing cell that stands on its own earlier cell (`_copied_problems`).
- `_holding_unit` finds the table unit that holds both tables, falling back to a
  unit whose spanning cells hold every kept cell of one table and whose rows
  hold the other's. A table with no kept cell never counts as held that way.
- A non-cell source in a spanning cell, such as a text item, is not a page cell
  and does not count in the order of tables. The design names only cells there.
- Messages about a page cell the verdicts leave out say so, since the answer
  does not list it.

### DEV-021 — A label through a split row

`Status`: `DONE` `Depends On`: `DEV-020` `Acceptance`: `AC-107`

**Goal**

Build the design's build step 17 (decision 23 and **Checks** as revised) for
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002`:
`verdict_joins` accepts one spanning cell for a label that sits in a row split
at one break (`merge_split_row`) and goes on past another break, in either
order, so a table such as the CAPS Grade 3 overview (PDF pages 28–35) can join.

**Affected Area**

`src/pydelity/assembling/validators.py` (`_Continuing`, `_Spanning`,
`_copied_problems`, `_spanning_cells`, `_spanning_problems`,
`_page_cell_problems`, `_reach_problems`, `_merged_table_problems`,
`_merged_row_problems`, `check_verdict_joins` and its docstring, and a private
helper that finds a `merge_split_row` piece's merged row in the answer),
`src/pydelity/assembling/prompts.py` (the joins paragraph and the
`merge_split_row` and `continuing_cells` items of the chain rules), and the
generated `docs/src/content/docs/reference/assembly-checks.md`.

**Expected Outcome**

- Each continuing cell that applies gets an anchor: the cell it stands on, from
  `ChainContext.stands_on`, or, when it stands on none, its later cell when one
  is named and the verdicts keep it. A spanning cell is an answer cell that
  holds an anchor, and it carries each continuing cell whose anchor it holds.
  The spanning set, `_spanning_cells`, `_copied_problems` and the messages that
  name the cell a spanning cell holds use the anchor. A copied row holding a
  later-cell anchor fails as one holding a cell a continuing cell stands on
  does. A continuing cell with no anchor is not checked.
- The merged row of a `merge_split_row` piece, with the spanning cells whose
  rows include it, holds every split-row cell `_split_cells` lists. Its other
  cells still hold no other cell of either table, and the rule on cells with
  sources from both tables still skips spanning cells. `_split_cells`, and so
  the exception that checks a piece as `append_rows`, does not change.
- A spanning cell may also hold cells of the two tables of each
  `merge_split_row` piece whose merged row (the one row of the spanning cell's
  table unit with cells of both tables outside spanning cells) lies within its
  rows. Its other rules (its table unit, the later cells it carries, page and
  row order, reach) do not change.
- `ChainContext.joins` does not change: a label's two cells in a split row join
  by `cell_joins` unless a continuing cell of the split row's own piece names
  either cell.
- The chain rules' joins paragraph and `merge_split_row` and `continuing_cells`
  items say what decision 23, **Joining text** and **Checks** say, including
  that a label in a split row before or after the break where it goes on is one
  spanning cell whose rows include the merged row. Assembly's `PROMPT_VERSION`
  stays 1. The `check_verdict_joins` docstring follows, and `assembly-checks.md`
  is generated again.
- What changes for saved work: answers that failed only these rules now pass.
  Saved chain answers and `document.json` are reused, since the prompt version
  stays 1, so a folder keeps its split table until it is assembled again. The
  design's risk gives the CAPS Grade 3 rerun: remove `document.json` from a copy
  of the folder to check the saved answers again with no request, or
  `document.json` and `assembly/` to ask every chain again (about $5.58 on
  2026-12-03).
- Try it, free: `.venv/bin/python -m pytest -q -p no:cacheprovider` and the
  scratchpad script `check_dev_021.py` that the step report names. The CAPS
  Grade 3 rerun belongs to `AC-111` and is the user's.

**Self-Check**

The lint commands; pytest and doctests compared by test ID with a run before the
step, newly failing tests listed as replaced contracts for Tester; the reference
generator, Markdown formatter and markdownlint, with only `assembly-checks.md`
changing; and `check_dev_021.py` in the session scratchpad, on Tester's fixtures
with the stand-in joiner, with no real request:

- A two-column table whose last row, a label and its text, is split at the first
  break (`merge_split_row`), and whose label goes on past the second break
  (`append_rows`, one continuing cell from the middle page's label cell), with
  that middle cell empty, holding more text, and given as a `repeat` cell join:
  the answer with one spanning cell holding every page's label cell beside the
  merged row passes every check on the first try and joins into one table.
- The reverse order (a continuing cell into the middle page's single row, which
  the second break splits), and a label in two split rows in a row that then
  goes on: each joins the same way.
- Answers that must still fail: a spanning cell that starts below the merged row
  and holds the split row's label cell, a spanning cell holding a cell of a
  split row's table whose merged row lies outside its rows, a spanning cell that
  ends above rows its page cells reach, and a copied row holding the later-cell
  anchor of the `repeat` case. The DEV-018 and DEV-020 cases still pass, through
  Tester's tests.
- The saved chain answers of the CAPS Grade 3 overview chain in
  `pydelity-output/real-0.5.0b/extra/caps_english_hl_grade_3/`, checked again in
  code against the folder's page files and verdicts, with no request: their
  `verdict_joins` failures before and after the step.

Ran 2026-12-03 from the repo root on HEAD `9c69cfa`, with only DEV-021's changes
in `src` and `docs`: `git diff -- src docs` (3 files, 361 insertions, 146
deletions), SHA-256
`69b8a8136917cd0008a384053b8a155b2cbeacba317e5ab8edfd438414b958f5`. No module
was added, so no reinstall.

- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests`,
  `.venv/bin/ty check scripts src tests` and
  `.venv/bin/interrogate scripts src tests` (100%): all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider --numprocesses auto`,
  compared by test ID through `--junitxml`: 412 passed before the step, and the
  same 412 IDs pass after it. No test changed result, so no replaced contract is
  left for Tester. Doctests (`--doctest-modules src`): 52 passed, 1 skipped, as
  before.
- `.venv/bin/python scripts/generate_reference_docs.py`, then
  `uv run --locked prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  and `uv run --locked prek run markdownlint-cli2 --all-files` (outside the
  sandbox, which blocks uv's cache): only `assembly-checks.md` changed, and
  markdownlint passed.
- `check_dev_021.py` in the session scratchpad, run with
  `.venv/bin/python -m pytest -p tests.conftest -p tests.pydelity.assembling.conftest <path> -q -p no:cacheprovider --rootdir=. -s`:
  5 of 5 passed, with no real request and no cost. Run the same way with
  `validators.py` and `prompts.py` as at HEAD (stashed, then restored, the diff
  hash checked), all 5 fail: the joiner is asked 3 times and the chain stays
  split.
  - Order 1, three pages: a two-column table whose last row, "Reading" and "Read
    a", is split at the first break (`merge_split_row`, `cell_joins`
    `[<label join>, space]`), the middle page's label cell spanning its two
    rows, and an `append_rows` second break with one continuing cell from that
    cell to the third page's "(contd)" (`space`). With the middle cell empty
    (`null`), holding "and viewing" (`space`) and given as "Reading" (`repeat`),
    the answer with one spanning cell of `row_span` 3 holding every page's label
    cell (the left-out middle cell excepted, with separator `space`) beside the
    merged row passes every check on the first try. The labels read "Reading
    (contd)", "Reading and viewing (contd)" and "Reading (contd)", the merged
    cell "Read a short story", with no issue; the `repeat` case leaves out
    `p0001-001` row 0, cell 0 as `repeat_cell`.
  - On the rebuilt context of each, `verdict_joins` fails a spanning cell placed
    a row below the merged row (the merged row misses the label cells, the cell
    holds `p0000-001/r1/c0` of a table it may not hold, and the rows its page
    cells reach lie outside it) and a spanning cell of `row_span` 1 (rows 2 and
    3 lie outside it). In the `repeat` case the spanning cell is named by its
    later cell ("the cell that holds p0002-001/r0/c0, which goes on from the
    left-out cell p0001-001/r0/c0"), and copying the third page's row whole
    fails with "p0002-001/r0/c0 goes on from the left-out cell p0001-001/r0/c0,
    so a cell of its own must hold it, not the copied row p0002-001/r0".
  - Order 2: a label that goes on at the first break (`append_rows`, `null`)
    into the middle page's single row, which the second break splits
    (`merge_split_row`, the later label cell empty). One spanning cell of
    `row_span` 2 holding the three label cells, beside the merged row below it,
    passes on the first try ("Reading" and "Retell a story"). A spanning cell of
    `row_span` 1 fails: the merged row misses `p0001-001/r0/c0` and
    `p0002-001/r0/c0`, and the cell may hold cells only of `p0000-001` and
    `p0001-001`.
  - A label in two split rows in a row (two `merge_split_row` breaks) that then
    goes on (`append_rows`, `space`), over four pages: one spanning cell of
    `row_span` 3 passes on the first try, beside one merged row holding the
    three pages' text ("Reading (contd)", "Read a short story").
  - Recorded, not required by the design to fail: an answer that keeps the first
    page's label in a cell of its own in the merged row, beside a spanning cell
    holding the other pages' label cells, passes every check in all three order
    1 cases, since the merged row with the spanning cell over it holds every
    split-row cell.
- The CAPS Grade 3 overview chain, `assembly/chain-544f0c4eec81a48d.json` in
  `pydelity-output/real-0.5.0b/extra/caps_english_hl_grade_3/` (8 tables, PDF
  pages 28–35), rebuilt from the folder's page files and verdict files with no
  request by `recheck_caps.py` in the session scratchpad. Its pieces: PDF 29–30
  and 31–32 `merge_split_row`, the others `append_rows`, and one continuing cell
  at PDF 32–33, `p0031-002` row 2 cell 0 to `p0032-003` row 2 cell 0 (`null`).
  - The saved last answer (third attempt): at HEAD `verdict_joins` gives 3
    failures, the two R38 names and that the cell holding `p0031-002/r2/c0`
    misses `p0032-003/r2/c0`. After the step only that last one is left. That
    answer copies PDF 33's row whole beside a one-row label cell, so it stays
    split until assembly asks the chain again.
  - `recheck_caps_natural.py`: the same answer with row 5's label cell made one
    spanning cell of `row_span` 2 over `p0030-003/r2/c0`, `p0031-002/r2/c0` and
    `p0032-003/r2/c0`, and PDF 33's row given cell by cell without its label. At
    HEAD it fails `verdict_joins` twice, with the R38 messages. After the step
    it passes every check.

**Implementation Notes**

- `_Continuing.anchor` is the cell it stands on, or its later cell when it
  stands on none and the verdicts keep that cell. Every rule that found spanning
  cells by the cells continuing cells stand on now uses anchors: the spanning
  set, `_spanning_cells`, `_holding_unit`, `_copied_problems` and the messages.
- `_copied_problems` names each anchor once, with the first continuing cell in
  break order whose anchor it is. For anchors that are standing cells this is
  the rule DEV-020 had, so its messages do not change.
- `_goes_on` words the clause after an anchor: "goes on past the break" for a
  cell a continuing cell stands on, else "goes on from the left-out cell ...".
- `_merged_row` finds a `merge_split_row` piece's merged row (unit and row) the
  way `_merged_table_problems` does, through the shared `_rows_with_both`.
  `_split_tables` uses it to list the extra tables a spanning cell may hold.
  Each call works out the holding unit again, which is cheap for chains of a few
  dozen pieces.
- The merged row's message now says that the spanning cells whose rows include
  it count. No Tester test checks its old wording.
- The chain rules' sentence that the merged row leaves out each continuing
  cell's cells moved into the `merge_split_row` item, as "that no continuing
  cell of the piece names".

### DEV-022 — Assembly's output limit and streamed requests

`Status`: `DONE` `Depends On`: `DEV-021` `Acceptance`: `AC-114, AC-115, AC-116`

**Goal**

Build the design's build step 18 (decision 26) for the thirteenth user rework:
assembly's answers may use the default model's 128,000 output tokens, every
assembly request streams, and assembly's request timeout leaves time for an
answer that long, so a long PDF such as CAPS Grade 3 finishes with the default
settings.

**Affected Area**

`src/pydelity/config/schemas.py` (`AssemblyConfig.max_output_tokens` and
`request_timeout_seconds`, their defaults and docstrings),
`src/pydelity/assembling/llm.py` (`run_agent`, a private handler that drops the
stream's events, and the module docstring),
`src/pydelity/providers/ledger_model.py` (`LedgerModel.request_stream` and the
module docstring), `examples/config.json`, `examples/config.yaml`, and the
generated `docs/src/content/docs/reference/configuration.md`.

**Expected Outcome**

- `advanced.assembly.max_output_tokens` defaults to 128,000 and
  `advanced.assembly.request_timeout_seconds` to 3,600, whatever the model.
  Their attribute docstrings say what **Settings** in the design gives. The
  first is the most tokens one assembly answer may hold, thinking included, its
  default is the most the default model gives in one answer, a model that allows
  fewer needs it lowered to that model's maximum, and the cost estimate's
  maximum and the spend held against `max_cost` count this many output tokens
  for each assembly request. The second says that assembly's requests stream and
  that it bounds each wait for the provider to connect, take the request or send
  the next part of the answer, not the whole answer. Translation's and the
  earlier steps' settings do not change.
- Assembly's SDK client, which also uploads the PDF, gets the 3,600-second
  timeout through `build_model`, as it gets the setting today. Each assembly
  request sends the setting as `max_tokens` on Anthropic and `max_output_tokens`
  on OpenAI, as today.
- `run_agent` passes `agent.run` an event stream handler that reads and drops
  the events when the step model's step is assembly, so PydanticAI sends every
  assembly request (chains, decisions, the outline, plain-version batches and
  their verifiers) through `LedgerModel.request_stream` with `"stream": true`.
  Translation's requests, which use the same `run_agent`, and the survey's, page
  extraction's and page-break verification's stay unstreamed.
- `LedgerModel.request_stream` checks `max_cost` and holds the request's reserve
  as `request` does, and records the response once when its stream closes, also
  when the run raises while the stream is open. A refused, cut-off or unusable
  answer is recorded when its stream closes, before PydanticAI raises, so it
  gets one line, as an unstreamed one does. A provider error raised before the
  stream opens records nothing and becomes `ProviderError`, as in `request`. One
  raised after the stream opened, such as a stream that drops part way, records
  the usage the stream gave and then becomes `ProviderError`.
- The answers, checks, retries, errors and `cost.jsonl` lines are the same as
  for an unstreamed request with the same reply. The estimate and `SpendGuard`
  follow the new limit with no code change.
- Both example config files hold the new values, with the YAML comments
  following the docstrings, and load. `configuration.md` is generated again.
- What changes for saved work: every saved assembly answer made at 32,000 is
  asked again once, since `max_output_tokens` is among its inputs. A config file
  that sets the old values keeps them.
- Try it, free:
  `.venv/bin/python -c "from pydelity.config.schemas import AssemblyConfig; print(AssemblyConfig())"`
  shows the new defaults, and the scratchpad script `check_dev_022.py` that the
  step report names sends streamed assembly requests to an in-process stand-in
  for both providers. The CAPS Grade 3 run belongs to `AC-117` and is the
  user's, with real Anthropic models (about $5 to $8 for assembly, by the
  scope).

**Self-Check**

The lint commands; pytest and doctests compared by test ID with a run before the
step, newly failing tests listed as replaced contracts for Tester (tests of the
old assembly defaults, and tests whose assembly requests reach the stand-in in
`tests/fixtures/mock_providers.py`, which answers a streamed request with a
whole JSON body until Tester changes it); the reference generator, Markdown
formatter and markdownlint, with only `configuration.md` changing; and
`check_dev_022.py` in the session scratchpad, with no real request. It builds
assembly's and translation's models through `build_model` on an
`httpx.MockTransport` that answers as each installed SDK's stream (Anthropic's
Messages events, OpenAI's Responses events) or as a whole reply, and checks:

- the defaults, the example files and the built client's timeout and output
  limit for assembly (3,600 and 128,000) and for translation (600 and 32,000);
- for each provider, a structured answer through `run_agent` with assembly's
  step model: the request body has `"stream": true`, the answer parses, one
  `cost.jsonl` line holds the usage the stream gave, and `SpendGuard` holds no
  reserve afterwards; with translation's step model, the body has no `stream`;
- a refusal, an answer cut off at the output limit and an unusable answer give
  the same `AssemblyError` message and the same `cost.jsonl` lines as the same
  replies unstreamed;
- an HTTP 500 gives `ProviderError` after the retries and no line, as
  unstreamed, and an error event part way through a stream gives `ProviderError`
  and one line with the usage received.

Ran 2026-12-03 from the repo root on HEAD `2e642e6`, with only DEV-022's changes
in `src`, `docs` and `examples`: `git diff -- src docs examples` (6 files, 118
insertions, 32 deletions), SHA-256
`1c6314fc6c5c1a5480af48057db08e298b7eced14517f81aec5a7295f48624d3`. No module
was added, so no reinstall.

- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests`,
  `.venv/bin/ty check scripts src tests` and
  `.venv/bin/interrogate scripts src tests` (100%): all passed.
- `.venv/bin/python -m pytest -q -p no:cacheprovider --numprocesses auto`,
  compared by test ID through `--junitxml`: 420 passed before the step. After
  it, the same 420 IDs run, 295 pass and 125 fail, every one because the
  stand-in in `tests/fixtures/mock_providers.py` answers a streamed assembly
  request with a whole JSON body, which the SDK reads as a stream with no
  events: `AssemblyError` "... the model gave no usable answer: Streamed
  response ended without content or tool calls" for a chain (80), a
  plain-version batch (19), the outline (12) or a decision (7) request, which
  shows that each kind now streams; the other 7 are CLI tests whose run stops on
  the same error at the outline or a plain-version batch. No failure is a
  translation request, and no test checks the old assembly defaults. These are
  replaced contracts for Tester, by module: `assembling/test_chains` 50,
  `assembling/test_assembly` 23, `verifying/test_verification` 15,
  `translating/test_translation` 13, `test_cli` 7, `report/test_html` 5,
  `assembling/test_reruns` 4, `pipeline/test_runner` 3, `test_api` 3,
  `costs/test_budget` 1 and `surveying/test_survey` 1 (each runs through
  assembly). The failing IDs are those listed by `pytest --junitxml` against
  this diff. Doctests (`--doctest-modules src`): 52 passed, 1 skipped, as
  before.
- `.venv/bin/python scripts/generate_reference_docs.py`, then
  `uv run --locked prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  and `uv run --locked prek run markdownlint-cli2 --all-files` (outside the
  sandbox, which blocks uv's cache): only `configuration.md` changed, with the
  two settings' new defaults and docstrings, and markdownlint passed. Running
  the generator and formatter again changes nothing more.
- Both example files load through `resolve_config` with
  `advanced.assembly == AssemblyConfig()` (128,000 and 3,600) and translation at
  32,000 and 600.
- `check_dev_022.py` in the session scratchpad, run with
  `.venv/bin/python <path>` from the repo root: 0 of its checks failed, with no
  real request and no cost. It replaces each SDK client's HTTP client, after
  `build_model` makes it, with an `httpx2.MockTransport` (the installed
  `anthropic` 2.10.0 and `openai` 3.53.0 use `httpx2`) that answers a request
  with `"stream": true` as server-sent events in each SDK's format (Anthropic's
  `message_start`, `ping`, `content_block_*`, `message_delta`, `message_stop`;
  OpenAI's `response.created` to `response.completed` or `response.incomplete`)
  and any other as a whole reply, and sends real plain-version requests through
  `ask_simplifier` and `run_agent`.
  - Defaults: assembly 128,000 and 3,600, translation 32,000 and 600, and both
    example files at assembly's defaults.
  - For each provider, assembly's request has `"stream": true`, sends 128,000
    (`max_tokens`, `max_output_tokens`), carries a 3,600-second timeout for
    connect, read, write and pool, and is sent on a client whose timeout is
    3,600. The answer parses, one `cost.jsonl` line holds the stream's usage
    (1,234 input and 56 output tokens), the reserve held is $2.561372 on
    Anthropic and $5.122744 on OpenAI (128,000 output tokens counted), and the
    guard holds nothing afterwards. Translation's request with its defaults is
    unstreamed, sends 32,000 and runs on a client whose timeout is 600.
  - For each provider, the same replies streamed through assembly's step model
    and unstreamed through translation's (its limit set to 128,000): an answer,
    a refusal, an answer cut off with no text, an answer cut off part way
    through its JSON, an unusable answer (three attempts at `check_retries` 2)
    and HTTP 500 (three attempts). Each pair gives the same answer, the same
    error class and message (step names aside), and the same `cost.jsonl` lines
    (one per attempt, none for HTTP 500), and the guard holds nothing
    afterwards.
  - A stream that drops part way (`httpx2.ReadError` after the first events) on
    each provider, and an Anthropic `error` event part way through: one request,
    not retried, `ProviderError` whose message ends "The answer stopped part
    way. A request is not retried once its answer has started.", and one
    `cost.jsonl` line with the usage received (Anthropic 1,234 input and 1
    output tokens; OpenAI 0 and 0, since its stream reports usage only at its
    end).

**Implementation Notes**

- `_ignore_events` reads the stream's events and drops them. PydanticAI streams
  a run's requests only when `agent.run` gets an event stream handler.
- `LedgerModel.request_stream` records in a `finally` inside the stream's
  context. PydanticAI raises for a refused, cut-off or unusable answer after the
  stream has closed, so those get their one line when it closes.
- `_provider_error` gained `answer_started`. Without it, a stream that failed
  part way said "It still failed after 2 retries", but the SDKs make one request
  then, as the check script showed. The sentence now says the answer stopped
  part way and is not retried. Unstreamed requests and streams that fail before
  they open keep the retries sentence.
- For Tester: the stand-in must answer `"stream": true` with server-sent events
  for both providers. `check_dev_022.py` holds event sequences that the
  installed SDKs and PydanticAI accept.

## Plan Notes

- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- The first proposal ordered the work by layer; it was replaced before approval
  by these slices, at the user's request, so each step can be run and its
  outputs checked.
- Trying a step on real outputs (the user's runs, with the user's own keys):
  - A folder whose survey, page files and verdicts already exist reruns none of
    them. A copy of a finished 0.4.0 output folder works once its `cost.jsonl`
    is removed, since 0.4.0's ledger lines have no `target`. DEV-002's
    self-check confirms the reuse on a folder made with 0.4.0's code.
  - The stand-in makes a free folder for `irs_form_1040a_1965_scan`, which is
    enough for DEV-002 and DEV-003. From DEV-004 on, the new requests need a
    real model, since the stand-in's routes for them are Tester's.
  - Between steps, delete `document.json` (and any answer files a step's report
    names) to see the new step's output. Never use `--overwrite` for this: it
    redoes the earlier steps' paid work.
- Names for the user's approval. The scope approved the step nouns,
  `document.json`, `assemble`, `aassemble`, `translate`, `atranslate`,
  `Config.assembly_model`, `verify_assembly`, `translation_model`,
  `verify_translation`, `keep_page_furniture`, `translate_to`, `plain_text`,
  `--translate-to`/`-t`, `--no-plain-text`/`-npt`, and each step's `model`,
  `effort`, `instructions` and `verify`. From the design unless marked as
  Developer's proposal, before the step that creates them:
  - DEV-001: keys `check_retries`, `concurrent_requests`, `max_output_tokens`,
    `request_timeout_seconds` under both sections; `AssemblyConfig`,
    `TranslationConfig`, `DEFAULT_ASSEMBLY_MODEL`, `DEFAULT_TRANSLATION_MODEL`;
    check names `references`, `kinds`, `coverage`, `verdict_joins`, `tree`,
    `order`, `headings`, `navigation`, `plain_versions`, `translations`; issue
    names `chain_split`, `contents_unmatched`, `heading_left_out`,
    `verdict_not_applied`; `AssemblyCheckName`, `AssemblyIssueName`,
    `TranslationCheckName`; `cost.jsonl` `target`, `LedgerModel.for_target`;
    `DOCUMENT_SCHEMA_VERSION`, `ASSEMBLY_ANSWER_SCHEMA_VERSION`,
    `TRANSLATION_ANSWER_SCHEMA_VERSION`; `AssemblyError`, `TranslationError`.
  - DEV-002: package `assembling/` with `schemas.py`, `chains.py`,
    `assembly.py`; `DocumentFile` and the fields of **`document.json`**
    (`Text.plain`, `Text.translation`, `Text.translation_plain` included),
    `AssemblyInputs`, `TranslationRecord`, `TranslationInputs`,
    `run_assembly_step`. Developer's proposal: `UnitPiece` for a unit's pieces
    and `ContainerPiece` for a document container's.
  - DEV-003: `RunResult.document`.
  - DEV-004: `utils/answers.py`, folder `assembly/`, files `chain-` plus 16 hex
    digits, agent `joiner`, the models of **Chain answer**, `estimate_assembly`.
    Developer's proposal: `ChainAnswerFile`, `ChainInputs`,
    `AnswerVerification`, `AssemblyRequestSize`, `TYPICAL_CHAIN_OUTPUT_TOKENS`.
  - DEV-005: agent `arbiter`, files `decision-`. Developer's proposal:
    `DecisionAnswerFile`, `DecisionInputs`, `TYPICAL_DECISION_OUTPUT_TOKENS`.
  - DEV-006: agent `outliner`, files `outline-`, the models of **Outline
    request**. Developer's proposal: `OutlineAnswerFile`, `OutlineInputs`,
    `TYPICAL_OUTLINE_OUTPUT_TOKENS`.
  - DEV-007: agent `simplifier`, files `plain-`, `PlainAnswer`, `PlainText`.
    Developer's proposal: `PlainAnswerFile`, `PlainInputs`,
    `TYPICAL_PLAIN_OUTPUT_TOKENS`.
  - DEV-008: agent `verifier`, `AnswerProblem`. Developer's proposal:
    `ChainVerifierVerdict`, `DecisionVerifierVerdict`, `OutlineVerifierVerdict`,
    `PlainVerifierVerdict`; added while building it: `VerifierOutcome`, which
    the user approved on 2026-12-01.
  - DEV-009: package `translating/` with `translation.py`, folder
    `translation/`, files `translation-`, agent `translator`,
    `TranslationAnswer`, `TranslatedText`, `run_translation_step`. Developer's
    proposal: `TranslationAnswerFile`, `TranslationBatchInputs`; added while
    building it, which the user approved on 2026-12-01:
    `TranslationCheckResult`, `TranslationPrompts`, `BatchResult`,
    `PlannedTranslation`, `TranslationPlan`, `TranslationResult`, `run_agent`
    and `TRANSLATION_FOLDER_NAME`.
  - DEV-010: `estimate_translation`. Developer's proposal:
    `TYPICAL_TRANSLATION_OUTPUT_TOKENS`. Developer's proposals added while
    building it, which the user approved on 2026-12-01:
    `translation_request_sizes`, `translation_request_sizes_before_document`,
    `translation_plain_request_sizes`,
    `translation_plain_request_sizes_before_document` and
    `TranslationResult.copied`.
  - DEV-011: Developer's proposal: `TranslationVerifierVerdict`, which the user
    approved on 2026-12-01 with the go-ahead to start DEV-011. Developer's
    proposals added while building it, which the user approved on 2026-12-01:
    `AnswerVerdict`, `TranslationAnswerFile.kept`, `verify_translations`,
    `PlannedTranslation.saved` and `TranslationResult.reviewed`.
  - DEV-012: Developer's proposal: reference pages `document-json.md`,
    `assembly-checks.md`, `translation-checks.md`, following
    `page-break-json.md` and `page-break-checks.md`, which the user approved on
    2026-12-01 with the go-ahead to start DEV-012.
- Local choice: the summary's assembly and translation counts come from counts
  the runner keeps in memory, since the design adds no count field to
  `run.json`.
- Order: DEV-005, DEV-006 and DEV-007 each depend only on DEV-004 and may run in
  any order; DEV-009 needs only DEV-007.
- The venv's editable install is a setuptools link tree
  (`build/__editable__.pydelity-0.4.0-py3-none-any/`) that links only the files
  that exist when it is installed. A step that adds a module needs
  `uv sync --locked --reinstall-package pydelity`, outside the sandbox, with the
  user's go-ahead, after the module exists: DEV-002 (`assembling/`), DEV-004
  (`prompts.py`, `validators.py`, `agents.py`, `llm.py`, `utils/answers.py`) and
  DEV-009 (`translating/`).
- Tests are Tester's, the stand-in's new routes and canned answers included.
  Tests of a replaced contract fail until Tester updates them: from DEV-001,
  code building a `LedgerEntry` without `target`; from DEV-003, runs that now
  pause after page-break verification or record an assembly step, and calls to
  `_steps` with `page_breaks`; from DEV-006, survey tests calling `attach_pdf`
  or `replace_missing_upload` with the old signature. Each step lists the
  failing tests in its evidence.
- Self-checks use `.venv/bin` tools directly, the stand-in for earlier steps and
  PydanticAI's `FunctionModel` or `TestModel` for the new requests, in scratch
  scripts under the session scratchpad. Developer plans no real model run,
  download or new dependency; any would need the user's go-ahead and would
  record the spend.
- The user makes the commits.
- The user approved the revised plan, its names and user style `tony` on
  2026-11-30.
- DEV-013 was added for `AC-097` (`section_path_text`), which the user asked for
  on 2026-12-01 after DEV-007. It comes next, before DEV-008. It adds no new
  name beyond the scope's `section_path_text`. The user approved it on
  2026-12-01.
- DEV-014 was added under recovery frame 1
  (`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-002`,
  owned by Architect) for the design's build step 10, which also carries
  `.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001`,
  the `merge_split_row` check and the estimate fix from the tenth user rework.
  The user approved it and its two names on 2026-12-01. It is done, the plan is
  `COMPLETE` again, and Developer hands to Tester, since the frame's
  `RerunThrough` is `TESTING`.
- DEV-015 and DEV-016 were added on 2026-12-02 as a downstream rerun under
  recovery frame 1 (the eleventh user rework, owned by Scoper, `RerunThrough`
  `DOCUMENTING`), for the design's build steps 12 and 11. No completed step is
  reopened: DEV-001 to DEV-014 still meet their outcomes, and the new conditions
  `AC-098` to `AC-100` need new code only. Developer had no unfinished
  assignment when the frame was pushed, so no suspended assignment is saved.
  DEV-015 goes first so its self-check can read the 2026-12-01 page files, which
  stop loading once DEV-016 requires `description_language` on figures. Neither
  step adds a module, so no reinstall is needed. Names from the design:
  `description_language`, `TYPICAL_PDF_TOKENS_PER_PAGE`,
  `TYPICAL_CHAIN_BREAK_SHARE` and `possible_chains`. Developer plans no real
  model run. The user approved both steps and these names on 2026-12-02,
  choosing that translation's plain-version batches share
  `TYPICAL_PLAIN_OUTPUT_TOKENS` rather than keep 4,000 through a constant of
  their own.
- DEV-015 and DEV-016 are done and the plan is `COMPLETE` again. Developer hands
  to Tester as a downstream rerun under recovery frame 1, whose `RerunThrough`
  is `DOCUMENTING`.
- DEV-017 to DEV-019 were added on 2026-12-02 as a downstream rerun under the
  current recovery frame 1 (the twelfth user rework, owned by Scoper, `ResumeAt`
  `SYNCHRONIZING`, `RerunThrough` `REVIEWING_FINAL`), for the design's build
  steps 14, 13 and 15. No completed step is reopened: DEV-001 to DEV-016 still
  meet their outcomes, and `AC-103`, `AC-104`, `AC-106` to `AC-108`, `AC-110`
  and `AC-112` need new code only. Developer had no unfinished assignment when
  the frame was pushed, so no suspended assignment is saved. DEV-017
  (decision 24) goes first, since the design makes it independent, so its
  self-check can read the 2026-12-02 folders under
  `pydelity-output/real-0.5.0b/extra/`, whose verdict and page files stop
  loading once DEV-018 requires `continuing_cells` and DEV-019 requires `cell`.
  DEV-019 follows DEV-018, as the design orders, since both change
  `assembling/chains.py`, `assembling/validators.py` and `verifying/prompts.py`.
  No step adds a module, so no reinstall is needed, and
  `scripts/smoke_installed_wheel.py` builds no answer or verdict of its own, so
  it does not change. Developer plans no real model run. Names from the design,
  for the user's approval: DEV-018, `continuing_cells`, `ContinuingCell`,
  `earlier_row`, `earlier_cell`, `later_cell`, `text_join`; DEV-019, `cell`,
  `AnswerFigureCell`, `FigureCell` (`table`, `row`, `cell`), `PageText.images`
  and `images_dropped`. Developer's proposal: `check_images_dropped`, the hint's
  function, named as `check_text_dropped` is. DEV-017 adds no name. The user
  approved the three steps and these names on 2026-12-02, with the go-ahead to
  start DEV-017.
- DEV-017 to DEV-019 are done and the plan is `COMPLETE` again. Developer hands
  to Tester as a downstream rerun under recovery frame 1, whose `RerunThrough`
  is `REVIEWING_FINAL`.
- DEV-020 was added on 2026-12-02 as a downstream rerun under recovery frame 2
  (the fourth implementation re-review's
  `.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003`
  and
  `.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004`,
  owned by Architect, `ResumeAt` `REVIEWING_IMPLEMENTATION`, `RerunThrough`
  `TESTING`), for the design's build step 16. It replaces the spanning-cell
  rules DEV-018 built, so DEV-018's notes that the reach counts spanning cells
  and that a copied row passes with no later cell no longer hold. DEV-018 is not
  reopened: its verdict field, page-break checks, drops and joins still meet
  their outcomes, and DEV-020 holds the revised check. Developer had no
  unfinished assignment when the frame was pushed, so no suspended assignment is
  saved. No module is added, so no reinstall is needed. Developer plans no real
  model run. Developer's proposal for the user's approval:
  `ChainContext.stands_on`.
- The user approved DEV-020 and `ChainContext.stands_on` on 2026-12-02.
- DEV-020 is done and the plan is `COMPLETE` again. Developer hands to Tester as
  a downstream rerun under recovery frame 2, whose `RerunThrough` is `TESTING`.
  Tester's tests to update are the three message checks listed in DEV-020's
  evidence; new scenarios for nested labels, a label over several breaks with a
  middle page in one cell per row, and the review's limitations are Tester's.
- DEV-021 was added on 2026-12-03 as a downstream rerun under recovery frame 2
  (the final review's
  `.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002`,
  owned by Architect, `ResumeAt` `REVIEWING_FINAL`, `RerunThrough`
  `DOCUMENTING`), for the design's build step 17. No completed step is reopened:
  DEV-020's page-by-page rules still hold, and DEV-021 widens which cells make a
  spanning cell and what the merged row counts. Developer had no unfinished
  assignment when the frame was pushed, so no suspended assignment is saved. No
  module is added, so no reinstall is needed, and no public name is added.
  Developer plans no real model run.
- The user approved DEV-021 on 2026-12-03, with the go-ahead to start it.
- DEV-021 is done and the plan is `COMPLETE` again. Developer hands to Tester as
  a downstream rerun under recovery frame 2, whose `RerunThrough` is
  `DOCUMENTING`. No Tester test changed result. New scenarios for both orders,
  the middle cell empty, with more text and as a `repeat` cell join, a label in
  two split rows in a row, and the answers that must still fail are Tester's;
  `check_dev_021.py` holds the shapes used here.
- DEV-022 was added on 2026-12-03 as a downstream rerun under recovery frame 2
  (the thirteenth user rework, owned by Scoper, `ResumeAt` `REVIEWING_FINAL`,
  `RerunThrough` `DOCUMENTING`), for the design's build step 18 (decision 26,
  `AC-114` to `AC-116`; `AC-117` is the user's real run). DEV-001 is not
  reopened: its settings exist, and DEV-022 holds their new assembly defaults,
  as DEV-020 held DEV-018's revised rules. No other completed step is affected.
  Developer had no unfinished assignment when the frame was pushed, so no
  suspended assignment is saved. No module is added, so no reinstall is needed,
  and no public name is added; the event handler is private to
  `assembling/llm.py`. Developer plans no real model run. Recording a stream
  that a provider error ends after it opened follows the design's "also when the
  run raises while the stream is open".
- The user approved DEV-022 on 2026-12-03, with the go-ahead to start it.
- DEV-022 is done and the plan is `COMPLETE` again. Developer hands to Tester as
  a downstream rerun under recovery frame 2, whose `RerunThrough` is
  `DOCUMENTING`. Tester's work: the stand-in's streamed replies for both
  providers, the 125 tests that fail until then, and the streamed scenarios the
  design's build step 18 lists.
