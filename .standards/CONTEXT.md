# Project Context

## Project Baseline

- pydelity is a Python library and CLI (`pydelity`) that surveys a PDF, extracts
  its pages and verifies its page breaks with Anthropic or OpenAI models, with
  an optional verifier for each step. It writes `pdf_facts.json`,
  `pdf_survey.json`, `pages/<NNNN>.json`, `page_breaks/<NNNN>-<NNNN>.json`,
  `run.json`, `cost.jsonl`, `uploads.json` and `report.html`, with a review list
  of problems for a person to check.
- The baseline is pydelity 0.4.0 on `main`: `9fc81bd` (pull request 24, the
  survey's furniture-label check C8 `artifact_label` and
  `advanced.extraction.neighbor_pages`) and `6875199` (pull request 25, release
  0.4.0, tag `v0.4.0`). `pyproject.toml` `version` is `0.4.0`.
- Branch `tz6/step4` is `main` plus the STANDARDS installation (`e6c7689`).
  Outside `.standards/`, `.claude/`, `.agents/` and `.codex/`, only `AGENTS.md`
  and `CLAUDE.md` differ from `main`, and only by the managed STANDARDS block.
- Three pipeline steps exist: the survey, page extraction and page-break
  verification. Assembly does not exist: there is no `src/pydelity/assembling/`,
  and no file under `src/`, `docs/src/content/docs/` or `README.md` mentions
  `document.json` or assembly.
- Prior cycle records (git history only; STANDARDS is uninstalled before each
  merge to `main`):
  - 0.4.0 cycle
    `survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8` at
    `c8b8701` (`git fetch origin pull/24/head`; the object is already in the
    local repository). Its `STATE.md` reads `SYNCHRONIZING`; per the user,
    synchronization then passed with no discrepancies and the user signed off on
    2026-11-30, but neither was committed.
  - Step 3 cycle
    `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896` at
    `5dd1686` (`git fetch origin pull/21/head`; also local).
- `artifacts/next_cycle_inputs.md` at HEAD is byte-identical to its version at
  `c8b8701` (last changed in `9fc81bd`). It is stale in three places that matter
  to this cycle: its 0.4.0 entry (lines 18–23) still says the records are "in
  the last commit of branch `tz6/step4` before STANDARDS is uninstalled";
  **Loose ends** (lines 564–566) still asks to check that release-please opens
  0.4.0, which `6875199` and tag `v0.4.0` have done; and it holds none of the
  0.4.0 real-run results recorded in that cycle's final review (see **Relevant
  Existing Behavior**).

## Stack and Tooling

- Python `>=3.13`; CI tests 3.13 and 3.14. setuptools packaging (`src/` layout);
  uv for the environment and lock (`uv.lock`).
- Runtime dependencies (`pyproject.toml`): `genai-prices>=0.2.4`,
  `langcodes>=3.5.1`, `loguru>=0.8.0`, `pydantic>=2.14.3`,
  `pydantic-ai-slim[anthropic,openai]>=2.69.0`,
  `pydantic-settings[yaml]>=2.16.3`, `pymupdf>=2.1`, `typer>=0.29.1`.
- Dev tools (dependency group `dev`, exact pins): pytest 9.2 with
  pytest-randomly, pytest-xdist and pytest-cov; ruff (lint and format, NumPy
  docstrings, McCabe 10); ty; interrogate at 100% docstring coverage, private
  and nested functions included; prek hooks; `rust-just`; zizmor;
  detect-secrets; twine.
- Docs: Astro site in `docs/` (pnpm; Node `24.22.3` kept by hand). Reference
  pages under `docs/src/content/docs/reference/` are generated from code by
  `scripts/generate_reference_docs.py`; CI fails on stale or uncommitted ones.
  Guides today: `command-line`, `configuration`, `costs`,
  `models-and-providers`, `outputs`, `page-breaks`, `page-extraction`, `python`,
  `reruns`, `verifiers`. Reference pages today: `cli`, `configuration`,
  `cost-jsonl`, `extraction-checks`, `page-break-checks`, `page-break-json`,
  `page-json`, `pdf-facts-json`, `pdf-survey-json`, `python-api`, `run-json`,
  `survey-checks`, `uploads-json`.
- Releases: release-please reads the squash-merge title (Conventional Commits).

## Structure and Boundaries

Assembly's inputs:

- `src/pydelity/extracting/schemas.py` — `PageFile` (`pages/<NNNN>.json`):
  `items` in reading order, `containers`, `checks`, `hints`, `issues`,
  `verification`, `inputs` (`PageInputs`, in the fingerprint), `fingerprint`,
  `page_index`, `page_number`, `rotation`, `width_pt`, `height_pt`,
  `writing_direction`, `column_order`, `text_comparison`, `schema_version`.
  `Item` has `id`, `kind`, `role`, `label`, `bbox` (points on the displayed
  page, origin top left), `container`, `caption_of`, `language` (BCP-47, `None`
  without text), and per kind `text`, `entries` (`Entry`: `id`, `level`,
  `marker`, `text`), `table`, `figure` (`crop`, `description`, `text`), `field`,
  `latex`. `Table` has `header_rows` and `rows` of `TableCell` (`col_span`,
  `row_span`, `text`); "a cell covered by another cell's span is left out", as
  in HTML. `Container` has `id`, `bbox`, `container` (nesting), `label`. Output
  models accept unknown fields (no `extra="forbid"`).
- `src/pydelity/surveying/schemas.py` — `ItemKind` (`code`, `field`, `figure`,
  `formula`, `list`, `table`, `text`) and `ItemRole` (`artifact`, `aside`,
  `body`, `caption`, `footnote`, `heading`, `navigation`), "the contract later
  steps build on". `Profile` has `continuation_notes`, `labels`, `languages`,
  `page_numbering`, `rotation`, `start_markers`, `writing_direction`. `PdfFacts`
  holds `bookmarks` (`Bookmark`: level, page, title) and `structure`
  (`StructureFacts`: counts and quality, no tags).
- `src/pydelity/verifying/schemas.py` — `BreakFile`
  (`page_breaks/<NNNN>-<NNNN>.json`): `verdict` (the kept verdict, always the
  judge's), `judgment` (`model` or `no_content`), `checks`, `hints`, `issues`,
  `inputs` (`BreakInputs`, covering both page files' `sha256:` byte digests),
  `fingerprint`, `verification` (`BreakVerification`: the verifier's verdict,
  its checks and `differences`), `earlier_page_index`, `later_page_index`.
  `BreakVerdict`: `continues`, `pieces` (`ContinuingPiece`), `containers`
  (`ContinuingContainer`: earlier and later container IDs), `mismatched_boxes`
  (`MismatchedBox`), `reason`. `ContinuingPiece`: `earlier_item`,
  `earlier_entry`, `later_item`, `later_entry`, `join` (`continue_text`,
  `continue_entry`, `new_entry`, `append_rows`, `merge_split_row`), `text_join`,
  `cell_joins`, `repeated_header_rows`, `repeated_items`, `markers`
  (`ContinuationMarker`: `item`, `row`, `cell`, `text`). `TextJoin`: `space`,
  `no_space`, `dehyphenate`, `newline`, `repeat`.
- `src/pydelity/verifying/verification.py` — `BREAKS_FOLDER_NAME`,
  `break_file_path`, `current_pages` (a page file is current when page
  extraction wrote it in this run or `plan_pages` would reuse it now),
  `plan_breaks`, `_pages_without_content` (a page whose every item has role
  `artifact` gives a `no_content` break), `verify_breaks`.
- `src/pydelity/extracting/extraction.py` `page_context` (line 1060) resolves
  the survey's ranges and label mapping for a page. `extracting/rendering.py`
  `PdfWorker` (line 304) with `page_image` (line 427) and `crop` (line 401)
  draws page images on a worker thread. `extracting/text_layer.py` normalizes
  text for comparison (NFKC, case-folded, letters, marks and digits, character
  trigrams).

What assembly would extend:

- `src/pydelity/pipeline/runner.py` — `run_pipeline` and `_steps` (line 1807)
  run the survey, page extraction and page-break verification; `_page_breaks`
  (line 1342) skips the step for a one-page PDF, a page without a current page
  file, or a pause after new page files. A run pauses only after a new survey or
  new page files; nothing pauses after page-break verification. Step names are
  constants (`_SURVEY_STEP`, `_EXTRACTION_STEP`, `_BREAKS_STEP`, lines 141–150).
  `run_estimate`, `run_survey_step`, `run_extraction_step`,
  `run_page_breaks_step` and `load_run` back the Python API. The cost estimate,
  spending question and `max_cost` check happen once, in the first step that
  makes a request.
- `src/pydelity/pipeline/schemas.py` — `StepRecord` (`name`, `status`,
  `outputs`, `pages`, `breaks`, `requests`, `cost_usd`, …), `RunRecord`
  (`run.json`: `steps`, `review`, `warnings`, `cost.by_step`, `settings`),
  `RunResult` (`breaks`, `facts`, `ledger`, `pages`, `record`, `survey`).
- `src/pydelity/review.py` —
  `StepName = "survey" | "extraction" | "page_breaks"`; check, hint and issue
  name `Literal`s per step, joined in `IssueName`; `CheckFailure`,
  `ReviewIssue`. Its docstring makes the names part of the `run.json` contract.
- `src/pydelity/config/schemas.py` — `AdvancedConfig` sections `extraction`,
  `models`, `page_breaks`, `provider_retries`, `survey`, `uploads`.
  `PageBreaksConfig` (`check_retries`, `concurrent_breaks`, `effort`,
  `instructions`, `max_output_tokens`, `model`, `request_timeout_seconds`,
  `verify`) and `ExtractionConfig` are the per-step pattern. `SurveyConfig` has
  no `model`. `Config` has `languages`, `max_cost`, `model`, `output_dir`,
  `overwrite`, `pages`, `pause`, `pdf`, `verify`, and properties
  `extraction_model`, `page_breaks_model`, `survey_model`, `verify_extraction`,
  `verify_page_breaks`, `verify_survey`. There is no global `instructions`
  setting (the brief's "one field sent to every agent" was not built); each
  step's instructions are `advanced.<step>.instructions`. Every model has
  `extra="forbid"` and attribute docstrings.
- `src/pydelity/providers/profiles.py` — `DEFAULT_SURVEY_MODEL`,
  `DEFAULT_EXTRACTION_MODEL`, `DEFAULT_PAGE_BREAKS_MODEL` (all
  `anthropic:claude-opus-5-5`), effort settings and image limits.
- `src/pydelity/costs/budget.py` — `estimate_survey`, `estimate_extraction`,
  `estimate_page_breaks`, `estimate_run`, `BreakRequestSize`, `PageRequestSize`,
  `SpendGuard`, `TYPICAL_*` output-token constants. `cost.jsonl` agents today:
  `surveyor`, `extractor`, `judge`, `verifier`.
- `src/pydelity/api.py` and `src/pydelity/__init__.py` — public `run`, `survey`,
  `extract`, `verify_breaks`, `estimate`, `measure`, `load` and their
  `a`-prefixed async versions (`load` is sync only); exports `BreakFile`,
  `PageFile`, `PdfSurvey`, `PdfFacts`, `RunRecord`, `RunResult` and the errors
  (`PageBreakError`, `ProviderError`, `BudgetExceededError`, `OutputError`, …).
- `src/pydelity/cli.py` — options with short forms: `--config/-c`,
  `--language/-l`, `--pages/-p`, `--output-dir/-d`, `--model/-m`,
  `--max-cost/-mc`, `--overwrite/-o`, `--no-pause/-np`, `--verify/-vf`,
  `--yes/-y`, `--verbose/-v`, `--version`, `--help/-h`. No `advanced.*` setting
  is a CLI option.
- `src/pydelity/report/html.py` — `write_report`, a section per step
  (`_STEP_TITLES`), page cards and break cards, the review section.
- `src/pydelity/schema_versions.py` — one `*_SCHEMA_VERSION = "1.0"` constant
  per output file.

## Nearest Analogues

- `src/pydelity/verifying/` — the newest step and the closest shape for a step
  that reads page files and makes model calls: `agents.py`
  (`create_break_agent`), `llm.py` (`JUDGE`, `VERIFIER`, `ask_model`, image
  content), `prompts.py` (`PROMPT_VERSION = 1`, page text and item lines with
  boxes on a 0–1000 grid), `validators.py` (`CHECKS` dict in run order, `HINTS`,
  `check_results`, `compare_verdicts`), `schemas.py`, `verification.py`
  (planning, per-output fingerprint over input file bytes, reuse, concurrent
  requests, a verdict written without a request when nothing can continue).
  Tests:
  `tests/pydelity/verifying/{conftest,test_prompts,test_validators,test_verification}.py`,
  canned answers in `tests/fixtures/break_answers/`.
- Per-step settings: `PageBreaksConfig` and `Config.page_breaks_model` /
  `Config.verify_page_breaks`; the pause after page extraction in `_steps`.
  Tests in `tests/pydelity/config/test_loading.py`,
  `tests/pydelity/pipeline/test_runner.py`, `tests/pydelity/test_cli.py`,
  `tests/pydelity/test_api.py`.
- Port source: KGForEdGlobal's Document IR stitching (see **External Systems and
  Data**). It is deterministic code with no model calls, so it covers the parts
  of assembly done in code, not the chain-join model call.

## Commands

- `just install` — create the environment from `uv.lock` and install the hooks.
- `just test` — tests in parallel (`pytest --exitfirst --numprocesses auto`),
  then the doctests in `src/`; `KEEP_GOING=1 just test` runs all and writes
  failures to `.cache/test-errors`.
- `uv run --locked pytest <path>` — one test file; reproduce an order with
  `--randomly-seed=<seed>`.
- `just lint` — regenerate reference pages, then Markdown, Python
  (`ruff check --fix`, `ruff format`, `ty check`, `interrogate`) and workflow
  lint. `just docs-reference` and `just lint-python` run parts of it.
- `just docs-build` — build the docs site and check its links.
- `just build` — build the wheel and sdist and check them with twine.
- Real runs need `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` and the user's
  go-ahead; tests never call providers.

## Conventions and Constraints

- The user's assembly direction (2026-11-29, in `next_cycle_inputs.md` lines
  40–51 and the step 3 design at `5dd1686` lines 1613–1617 and 1688–1698):
  assembly joins what crosses pages with the model, one call per chain of pieces
  the verdicts link across consecutive breaks, code checks each answer against
  the page files, and no pass extracts pages again before assembly. This departs
  from `artifacts/design_brief.md`'s step table (lines 223–230: chains joined in
  code) and "Step 4 (assembly) design points" (lines 385–405: the model only for
  the outline and grouping columns), which Scoper and Architect revise.
- `artifacts/next_cycle_inputs.md` **User decisions that apply to later steps**
  binds this cycle: hints never send an answer back and never fail a run; checks
  may send an answer back within `check_retries`, and a final failing answer is
  kept and listed while the run goes on; a run stops only on an unusable answer
  or a provider error; each check sits in `<step>/validators.py`, shape in
  Pydantic classes, what code cannot judge in the verifier; a verifier is a
  second request to the step's own model with that step's instructions only, all
  or none of the step's work; document-type, language and writing-direction
  agnostic code, prompts, fields and defaults; one structured-output mode per
  model (prompted on Anthropic, native on OpenAI where supported); no per-model
  limits checked by pydelity; estimate and one question before spending, no
  default `max_cost`; every measuring, estimating or running function has an
  `a`-prefixed async version; PyMuPDF calls on `PdfWorker`'s thread; no
  backwards compatibility, with `PROBE_VERSION`, each `PROMPT_VERSION` and every
  `schema_version` at their first value.
- Names (same file): names of settings, CLI options, files and folders are the
  user's to approve; each step gets one `src/pydelity/<-ing word>/` folder with
  `agents.py`, `llm.py`, `prompts.py`, `validators.py` and `schemas.py` beside
  its own module, `assembling/` next; outputs, logs and estimates name a step
  with a noun; every CLI option has a short form, no `--quiet`; shipped code,
  config, docstrings and docs never mention the development process (dates, DEV
  or AC IDs, cycles, roles, KGForEdGlobal, numbered steps).
- Acceptance and reviews (same file): each step is accepted on the user's review
  of real runs on PDFs of their choice, cost reported with no pass/fail target
  and no parity target with KGForEdGlobal. The last three cycles accepted on
  Anthropic runs only, with mocked tests for OpenAI, and kept a
  major-issues-only review bar; the file says to ask the user about both for
  step 4.
- Working with the user (same file): Developer works `STEPWISE`, lists files
  before each build step, stops for a go-ahead and ends each report with the
  next step's plan; the user makes the commits; Developer does not edit tests;
  self-checks use the stand-in provider and PydanticAI test models; real runs
  only with the user's go-ahead, recording the spend; fault injection only in
  scratch scripts.
- Code style (project memory and `artifacts/user-styles/`, identical to
  `.standards/user-styles/`): `pyproject.toml` and justfile tables, keys and
  order-free lists alphabetical; constants first, then private classes and
  functions before public ones; American English; plain-language docstrings;
  NumPy docstrings on every function.
- Platform and repo (same file): Python 3.13 and 3.14; installable and usable on
  Windows; scripts, recipes, hooks and CI work without `.standards/`; a new
  runtime dependency's minimum is its latest stable release on the day it is
  added; test PDFs are approved real public documents under 500 KB listed in
  `tests/fixtures/pdfs/SOURCES.md`; commit messages carry no AI attribution;
  "Lint and test" and "TruffleHog secret scan" stay required on `main`.
- Out of scope for this cycle (Active Work request): the domain schema,
  projection, entries under **Pushed to later steps** marked not yet scheduled,
  and any change to KGForEdGlobal.

## External Systems and Data

- Providers: Anthropic (prompted structured output, cached instructions, a
  `CachePoint` after images) and OpenAI (native structured output where
  supported). Page images come from `PdfWorker.page_image`; image token costs
  are in `providers/profiles.py`.
- KGForEdGlobal (`/Users/tzz/Projects/private/idi/KGForEdGlobal`, read-only).
  Its checkout is branch `main` at `9d87cdb`; the brief pins `5e2d7cc`, and
  `backend/src/kgfeg/document_ir/` and `entries/stitch_document_ir.py` are
  identical at the two commits, so the brief's line references hold. Paths below
  are under `backend/src/kgfeg/`.
  - `document_ir/`: `normalize_page_items.py` (drops artifacts, optional bbox
    sort, caption codes), `compute_page_break_links.py` (heuristic links plus
    verdicts; changes items in place), `stitch_segments.py`
    (`build_stitched_segments` at line 2318), `utils.py`
    (`assert_page_items_consumed_exactly_once` at line 134, `row_signature`,
    `save_document_ir`), `schemas.py`. `entries/stitch_document_ir.py`
    `stitch_document_ir` (line 69) runs normalize, link, stitch, assert, save.
    No module makes a model call.
  - Segment ID (`stitch_segments.py` lines 242–244):
    `uuid.uuid5(uuid.NAMESPACE_URL, f"{doc_key}:segment:{kind}:p{page_index:04d}:i{item_index:04d}")`,
    `kind` `block` or `table`, page and item index of the chain's first item
    (the item index from the page's original item list). `doc_key` is the full
    SHA-256 hex of the PDF bytes (`utils/pdf.py` lines 13–31), the same value as
    pydelity's `pdf_sha256`.
  - Shapes (`document_ir/schemas.py`): `DocumentIR` (line 959: `coord_space`,
    `doc_key`, `dpi`, `page_count`, `pages`, `pdf_name`, `segments`,
    `warnings`), `BlockSegment` (line 465), `TableSegment` (line 603: `rows`,
    `rows_grid`, `rows_filldown`, `grid_sources`, `columns_signature`,
    `header_rows`, `header_rows_canonical`, `header_row_count`, `n_cols`,
    `row_provenance`, `local_code`, `section_path`, `segment_id`,
    `segment_provenance`, `slices`). Text is `TextUnit` (`language`, `text`,
    `text_en`). Boxes are pixels at 250 DPI (`coord_space` `px`). Every model
    sets `extra="forbid"` through `BaseSchema` (`schemas.py` lines 252–255).
  - Output path `{output_dir}/{doc_key}/stitching/document_ir.json`; the KG
    stage loads it with `DocumentIR.model_validate` (`kgs/utils.py` line 907)
    and checks `doc_key`, non-empty pages and segments, and unique
    `segment_id`s. It reads `kind`, `segment_id`, `section_path`,
    `segment_provenance[].page_index`, `local_code`, `block_type`, block text
    (`combined_text`, `text`, `list_items`, figure), `text.language`, and the
    table fields above (`kgs/sfi_extraction_windows.py` lines 904–934,
    `kgs/sfi_finalization.py` lines 1946–1951).
  - Today's joins: text joins with a space unless the earlier piece ends in a
    Latin sentence end (`.`, `!`, `?`, `...`, `…`; `stitch_segments.py` line
    994), then a new line; header-row inference counts Latin-1 letters only
    (`regexes.py` line 29); repeated headers dropped by `row_signature`
    comparison (`_drop_repeated_header`, line 344); table slices appended
    (line 1985) with no split-row merge found; list items concatenated with no
    mid-entry merge found; col-span repair (line 1425); fill-down on `rows_grid`
    (`_fill_down_table_rows`, line 624), on by default for 1 column;
    `section_path` appends every heading and never pops
    (`_update_section_stack`, line 2116). The brief lists the Latin-only join
    and header inference among defects to design out.
  - Tests: `backend/tests/kgfeg/document_ir/` (`test_compute_page_break_links`,
    `test_normalize_page_items`, `test_stitch_segments`, `test_utils`). None
    covers the segment ID recipe or the text join.
  - It targets pydantic-ai 1.63.0 and PyMuPDF 1.26.7 (`uv.lock`).

## Testing and Verification Baseline

- Tests live in `tests/pydelity/<module>/`, mirroring `src/pydelity/`, with
  shared fixtures in `tests/conftest.py` and per-package `conftest.py` files.
  pytest runs with `--strict-config`, `--strict-markers` and `xfail_strict`;
  `costs-money` marks tests that call a paid provider.
- `tests/fixtures/mock_providers.py` is a stand-in Anthropic and OpenAI server
  that routes answers by request text: `Page index <i> (` for a page,
  `Page break between page indexes <i> and` for a break, and
  `The extraction to review:` or `The survey answer to review:` for a verifier.
  Neighbor texts write "page index" in lower case so the page route never
  matches them. A break's judge and verifier send the same request and take that
  break's answers in turn. It supports fault injection (`add_fault`).
- Canned answers exist only for `irs_form_1040a_1965_scan` (`survey_answers/`,
  `extraction_answers/`, `break_answers/`). Test PDFs: `bls_navigating_slides`,
  `caps_english_hl_pages_28_35` (the CAPS excerpt, an 8-page sideways table,
  E9), `irs_form_1040_1950`, `irs_form_1040a_1965_scan`, `irs_form_w9`,
  `irs_pub1_arabic`, `irs_pub1_chinese_simplified`, `irs_w9_instructions`
  (sentences cross PDF pages 2–3, 4–5 and 6–7), `irs_w9_instructions_rotated`,
  `japan_official_gazette_2019_extra_9`.
- CI (`.github/workflows/ci.yml`): `prek run --all-files`, `just lint`,
  `just test` on 3.13 and 3.14, `just build`, and
  `scripts/smoke_installed_wheel.py` on the built wheel.

## Relevant Existing Behavior

- Inputs need not follow their rules (`next_cycle_inputs.md` lines 220–231):
  when check retries run out, the last answer or verdict is kept with its
  failures; a page item's `container` or `caption_of` is `null` when the model's
  ref matched nothing; `column_order` can disagree with the writing direction;
  the survey's profile can have overlapping ranges, ranges past the PDF and a
  faulty artifact mapping. Each file's `checks`, `hints` and `issues` say what
  failed.
- Verdicts (step 3 design at `5dd1686`, `.standards/docs/specs/<step 3 id>.md`
  lines 176–217, 612–716 and 857–973):
  - Breaks are judged only between consecutive pages, and only when every page
    has a current page file. A break where either page has no non-`artifact`
    item is written with `judgment: "no_content"`, nothing continuing, no
    request and `verification: null`.
  - `continues` is true exactly when `pieces` is not empty; a verdict holding
    only a continuing container or a two-form box says nothing continues.
  - Joins: `continue_text` (text to text, or code to code with `newline`),
    `continue_entry` (at least one end a list entry), `new_entry` (a new list
    entry; the earlier end may be a text item), `append_rows`
    (`repeated_header_rows` from 0), `merge_split_row` (`cell_joins` per cell of
    the later page's merged row: `space`, `no_space`, `dehyphenate`, `newline`
    for a finished line followed by a new one, `repeat` for a row label printed
    again, null when a side is empty). Figures, fields and formulas never
    continue. Text on one page and a table on the other is neither joined nor
    listed.
  - Checks, in order: `ids`, `continues`, `duplicates`, `joins`, `furniture`,
    `header_rows`, `repeats`, `markers` (NFKC and trigram Dice ≥ 0.8 matching).
    `header_rows` and `repeats` are checks rather than hints because assembly
    drops what they name. A verdict still failing a check is kept, so a kept
    verdict is guaranteed nothing; `BreakFile.checks` says which passed. The
    only hint is `start_markers`. `box_forms_differ` is always listed.
  - The verifier judges blind with the same request; each difference is a
    `verdicts_differ` issue, and no third request settles it. The comparison
    leaves out repeated items, markers, containers, `mismatched_boxes` and
    `reason`. The design states that assembly follows the kept (judge's) verdict
    and never uses the verifier's.
  - The design's "left to later steps" list (lines 1688–1698): continuation
    between pages that do not follow each other; "continued on the next page"
    notes on page N, which no verdict names; structure tags; whether a
    `no_content` page breaks a unit that continues around it; keeping a `repeat`
    cell's text once and dropping its marker; joining a `newline` cell with a
    line break; what assembly does at a break whose verdicts differ; and the
    user's chain direction. These match **Pushed to later steps** in
    `next_cycle_inputs.md` (lines 582–631).
  - Known check limits that can let a wrong verdict through
    (`next_cycle_inputs.md` lines 467–493): `repeats` accepts containment either
    way and skips repeated items with no text, and a `repeat` cell can match any
    cell of the split row, so assembly could drop text with no review line;
    `duplicates` is per item; `header_rows` uses text similarity only.
- IDs and positions: items `p<NNNN>-<nnn>` by reading-order position, list
  entries `<item id>.<k>`, containers `p<NNNN>-c<nn>`; a page extracted again
  can renumber its items, and both breaks next to it are judged again. Boxes are
  `[x0, y0, x1, y1]` in points on the displayed page, origin top left. Page
  furniture is extracted as items with role `artifact`; captions name what they
  caption in `caption_of`.
- Reuse: a fingerprint covers what an output is made from and nothing more, so a
  changed input reruns its own outputs and everything downstream. No verifier
  switch is in a fingerprint; while a step's verifier is on, an output no
  verifier reviewed is made again, except that page-break verification keeps the
  judge's verdict and adds only the second judgment. Writes are atomic; files
  are validated on load, and a damaged file is warned and made again.
- Pause and spend: `pause` (on by default; `--no-pause/-np` off) stops a run
  after a new survey or new page files; the estimate, one question (`--yes/-y`),
  and the `max_cost` check run before the first request of the run, and Python
  callers pass `allow_over_max_cost=True` or get `BudgetExceededError`.
- Real-run costs: 0.2.0's acceptance runs (5 PDFs, 18 pages) and 0.3.0's GPF
  math PDF ($28.34 on Anthropic without verifiers, $9.75 of it page-break
  verification) are in `next_cycle_inputs.md` lines 276–281. The 0.4.0 runs,
  recorded only in that cycle's final review at `c8b8701`
  (`.standards/docs/reviews/<0.4.0 id>/final-deliverable.md` lines 66–74,
  160–201, 225–239): Anthropic, code at `a5882e1`, the five acceptance PDFs and
  the Japanese gazette, plus `neighbor_pages` 0 and 2 runs and one gazette run
  with verifiers. Every survey kept a label with role `artifact` and passed all
  eight checks on attempt 1, with no `no_matching_label` anywhere; page-break
  verification completed on every multi-page PDF. Default runs cost $8.80
  against an estimate of $12.62 (the Arabic extraction overran, $0.66 against
  $0.37); all runs $11.94; `max_cost` was not exercised. About 4,800 input
  tokens per page image. The CAPS excerpt came out as one table per page at
  every setting. Slides' extraction check retries rose (4 to 11) with the cause
  unknown, since INFO logs do not name the failing check.
- Provider differences (`next_cycle_inputs.md` lines 497–500): the providers
  structure some pages differently, both within the rules, so later steps must
  not assume one provider's structure. Real runs showed tables split at figures
  or strand headings, pages of one table with different column layouts (33 of 70
  `append_rows` verdicts in GPF math join tables of different widths), figures
  extracted after a table, and boxes in two forms (lines 522–552).

## Known Unknowns

- No code or real run has joined a chain with a model call, so its request size,
  cost and failure rate are unmeasured; the estimate has no basis for assembly
  yet.
- Which existing guides change for assembly is not established beyond the
  pipeline overview pages (`outputs`, `configuration`, `costs`, `reruns`,
  `command-line`, `python`), since the guides were read only by name.
- The cause of the higher slides check-retry count in 0.4.0 is unknown; it does
  not bear on assembly's inputs.

## Evidence

- `git diff --stat main..HEAD` (excluding STANDARDS paths), `git log`,
  `git tag --list` — branch and release baseline.
- `artifacts/next_cycle_inputs.md` (full) and `artifacts/design_brief.md` (lines
  1–300, 385–405, 504–694) — user decisions, design directions, evidence E1–E23,
  consumer contract, pushed work.
- `src/pydelity/{extracting,verifying,surveying}/schemas.py`,
  `src/pydelity/verifying/verification.py`, `src/pydelity/review.py`,
  `src/pydelity/pipeline/{runner,schemas}.py`, `src/pydelity/config/schemas.py`,
  `src/pydelity/providers/profiles.py`, `src/pydelity/costs/budget.py`,
  `src/pydelity/{api,cli,__init__}.py`, `src/pydelity/report/html.py`,
  `src/pydelity/schema_versions.py`, `src/pydelity/utils/pdf.py` — inputs,
  extension points, settings, IDs.
- `pyproject.toml`, `justfile`, `.github/workflows/ci.yml`,
  `tests/fixtures/mock_providers.py`, `tests/fixtures/pdfs/SOURCES.md` — tooling
  and tests.
- `.standards/docs/` at `c8b8701` (0.4.0 scope lines 61–79, final review lines
  66–74, 160–201, 225–239, 265–274) and at `5dd1686` (step 3 specs lines
  176–217, 240–267, 612–716, 857–973, 1604–1617, 1688–1698).
- KGForEdGlobal at `9d87cdb` (`git diff --stat 5e2d7cc HEAD` empty for
  `document_ir/` and `entries/stitch_document_ir.py`):
  `backend/src/kgfeg/document_ir/*.py`, `entries/stitch_document_ir.py`,
  `schemas.py` lines 252–255, `utils/pdf.py` lines 13–31, `kgs/utils.py` around
  line 907, `backend/tests/kgfeg/document_ir/`.
