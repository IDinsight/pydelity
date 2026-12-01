# pydelity: inputs for assembly (step 4)

Three pipeline steps are built, in four STANDARDS cycles, and a fifth cycle
changed the survey and page extraction:

- The survey (step 1), released as 0.1.0 and 0.1.1. Cycle
  `build-the-pydelity-pipeline-and-its-20261117T153947Z-a967fe4c`, with its
  records in commit `83743ef` (`git fetch origin pull/4/head`).
- Page extraction (step 2) and opt-in verifiers, released together as 0.2.0
  through pull request 14. Cycles
  `build-step-2-page-extraction-of-the-20261119T174118Z-0419318a` and
  `add-opt-in-verifiers-to-the-survey-and-20261121T021844Z-c829eada`, with their
  records in commit `af1b2d1` (`git fetch origin pull/14/head`).
- Page-break verification (step 3), released as 0.3.0 through pull requests 21
  and 22. Cycle
  `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`, with its
  records in commit `5dd1686` (`git fetch origin pull/21/head`).
- The survey check `artifact_label`, a label sentence in page extraction's
  instructions and the `advanced.extraction.neighbor_pages` setting, for release
  as 0.4.0. Cycle
  `survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8`, with its
  records in the last commit of branch `tz6/step4` before STANDARDS is
  uninstalled.

STANDARDS is uninstalled before each merge to `main`, so cycle records live only
in git history, under `.standards/docs/` at those commits.

`artifacts/design_brief.md` holds the full request, the design directions, each
step's design points (options only for step 3), known defects in the source
code, evidence E1–E23 and the KGForEdGlobal consumer contract. Where the brief
and this file disagree, this file is newer, and the brief's points for steps 1
to 3 are history. The user styles, which hold the code conventions, are in
`artifacts/user-styles/`. Nothing here is an acceptance condition.

## User decisions that apply to later steps

A rule marked as a design choice was an Architect's rather than the user's, and
a later Architect may revisit it.

Assembly (step 4), the user's direction after page-break verification's real
runs (2026-11-29):

- Assembly joins what crosses pages with the model, in one call for each chain
  of pieces that the verdicts join across consecutive breaks, and code checks
  each answer against the page files. See **Pushed to later steps**.
- No pass extracts pages again before assembly, a box that a verdict records in
  two forms included.
- This departs from the brief, whose step table ("Agreed design directions")
  joins pieces in code and whose "Step 4 (assembly) design points" call the
  model only for the outline and the grouping columns. Step 4's Scoper and
  Architect revise both.

Acceptance and reviews:

- Each step is accepted on the user's review of real runs on PDFs of their
  choice, covering two-column right-to-left, Chinese or Japanese, a tax or
  fillable form, a slide deck or image-heavy PDF, and CAPS. Cost is reported
  with no pass/fail target, and there is no parity target with KGForEdGlobal.
  The survey and page extraction were accepted on Anthropic and OpenAI runs.
  Page-break verification, and 0.4.0's changes (the user's choice, 2026-11-30),
  are accepted on Anthropic runs only, with mocked tests showing that every
  request works with OpenAI. Ask the user which providers step 4's runs use.
- Reviews raise only major issues: on input the release targets, a finding must
  make the delivered output wrong, lose money, fail a run, or break a function
  the acceptance review relies on. Smaller problems are recorded as limitations.
  Page extraction's, page-break verification's and 0.4.0's reviews kept this
  bar. Ask the user whether step 4's reviews keep it.

Design rules:

- Reuse before rewriting: port KGForEdGlobal's code where it fits (see
  **KGForEdGlobal sources**), without the defects the brief lists.
- Document-type agnostic: no core logic, prompt, output field or default may
  assume a document type, a language or a writing direction, and there is no
  hand-written per-document config, domain Pydantic class or language-specific
  word list or pattern. Document-specific knowledge comes only from the survey's
  profile and each step's instructions.
- Code's measurements of the PDF are hints, in every step that calls a model.
  Code measures facts such as stored text, page labels, rotation, repeated lines
  and form fields, and gives them to the model with the survey's findings. The
  model's own reading decides the answer, and no message asks it to match a
  hint. A step sorts its comparisons into two groups:
  - Hints compare the answer with what code measured or the survey found. A
    difference never sends an answer back and never fails a page, a step or a
    run. It goes on the review list unless that step's verifier passed the
    answer, its correction was kept, or its second judgment of a break matched
    the kept verdict, and the output's `hints` keeps it either way.
  - Checks test the answer's own consistency (against itself, the survey's
    profile and, for a verdict, the two page files) and hard limits (the page
    count, each page's area). They may send an answer back within the step's
    `check_retries`, and a final answer still failing one is kept and listed
    while the run goes on. The survey's `artifact_label` check (C8), which needs
    a label with role `artifact` when the answer lists page furniture, is a
    check like C1–C7, though it guards page extraction (the user's choice,
    2026-11-30).

  A run stops only on an unusable answer (none in the answer format within the
  retries, a refusal, or output tokens used up) or a provider error after the
  provider retries. Stored text can be wrong (broken Arabic letter forms,
  ligatures, private-use characters), so it is evidence, never the answer. Page
  extraction sends no stored text beyond the page's repeated lines and form
  field values, and its verifier's request quotes the stored lines a text
  difference is about.

- Each check sits where it can be enforced: Pydantic classes for shape,
  `<step>/validators.py` for what code can decide, and the step's verifier for
  what code cannot judge. A verifier is a second request to the step's own model
  with that step's instructions only. It runs on all of the step's work or none
  of it. The survey's and page extraction's verifiers may return a full
  correction, kept when it passes every check. Page-break verification's
  verifier judges each break again without seeing the first verdict, and code
  compares the two.
- One structured-output mode per model for every request: prompted output on
  Anthropic, and native output on OpenAI for models that support it (prompted
  otherwise). Anthropic compiles native output into a grammar whose limits page
  extraction's answer exceeded, and those limits can change, so no step depends
  on them.
- pydelity keeps no per-model limits and checks none before a model call. The
  provider enforces its own, the CLI shows its error, and Python raises
  `ProviderError`. Each provider's documented image limits, which size page
  images, are in `providers/profiles.py`.
- The CLI shows an estimate and asks once before spending (`--yes` answers yes),
  and Python never asks. There is no default `max_cost`. When a run could go
  over it, the CLI asks (at most once per run, a design choice), and Python
  callers pass `allow_over_max_cost=True` or get `BudgetExceededError`. That
  question can come partway through a run.
- PDF transport, whenever a step sends the PDF: upload it with the provider's
  file API, reuse the upload recorded in `uploads.json` while it is usable, and
  send it inside the request only when the upload path fails.
- Every Python function that measures, estimates or runs has an async version
  named with an `a` prefix. `load` stays sync (a design choice). The docs lead
  with the async functions.
- PyMuPDF 2.x is the PDF library, chosen for fixes that include `get_pixmap`
  hangs (#5082, and #5125 on heavily tagged pages), and the user accepted its
  AGPL-3.0 license (pydelity stays MIT). PyMuPDF is not safe across threads, so
  page extraction and page-break verification make their PyMuPDF calls on a
  worker thread (`PdfWorker`).
- No backwards compatibility while pydelity has no public users: no aliases,
  deprecation warnings, migrations or defaults kept for old files.
  `PROBE_VERSION`, each `PROMPT_VERSION` and every output `schema_version` stay
  at their first value, so real runs after a prompt change use new output
  folders or `--overwrite`. 0.4.0 changed the survey's and page extraction's
  instructions and kept them all at 1 (the user's choice, 2026-11-30). When to
  raise them, and when to start keeping backwards compatibility, is open, likely
  once pydelity has public users.
- `advanced.extraction.neighbor_pages` sets how many pages before and after its
  own page each page extraction request shows: a whole number from 0 to 2,
  default 1, one number for both sides, with 0 turning the neighboring pages
  off, set from Python or the config file with no CLI option (the user's
  choices, 2026-11-30). Each page file records it in
  `inputs.context.neighbor_pages`, which is in the page's fingerprint.

Names and interface:

- Names of settings, CLI options, files and folders are the user's to approve
  before the build step that creates them. Each step gets one folder under
  `src/pydelity/` named with an "-ing" word, and `assembling/`, `proposing/` and
  `projecting/` come next. Inside it, `agents.py`, `llm.py`, `prompts.py`,
  `validators.py` and `schemas.py` sit beside the step's own module. Outputs,
  logs and estimates name a step with a noun (`survey`, `extraction`,
  `page_breaks`).
- Every CLI option has a short form, and there is no `--quiet`.
- Shipped code, config, docstrings and docs never mention the development
  process: no dates, DEV or AC IDs, cycles, STANDARDS roles, KGForEdGlobal, or
  numbered steps such as "step 4". Name the step instead ("assembly", "later
  steps").

Platform, release and repo:

- Python 3.13 and 3.14 only, both tested in CI. Python 3.15 waits until
  `onnxruntime`, which PyMuPDF 2.x requires, ships a 3.15 build. People must be
  able to install and use pydelity on Windows, but `just` recipes that work
  there without a POSIX shell have not been a goal so far.
- Releases come from release-please, and a pull request's squash-merge title is
  the commit it reads, so it must be a Conventional Commit. `feat:` makes a
  minor release, `fix:`, `perf:`, `revert:`, `docs:` and `deps:` a patch, and
  `chore:`, `test:`, `ci:`, `build(deps):` and `ci(deps):` none. A breaking
  change below 1.0.0 would propose 1.0.0. Each cycle decides its own release,
  and its work merges to `main` after sign-off.
- Commit messages carry no `Co-Authored-By` trailer or other AI attribution.
- A new runtime dependency's minimum version is its latest stable release on the
  day it is added.
- STANDARDS is not installed on every branch, `main` included, so scripts,
  `just` recipes, hooks and CI work without `.standards/`.
- Test PDFs are real public documents the user approves, under 500 KB each. A
  copy with some pages' rotation attribute changed counts when
  `tests/fixtures/pdfs/SOURCES.md` says how it was made.

Working with the user:

- Developer works `STEPWISE`. Before each build step it lists the files and
  folders it will create or change and waits for the user's review. After each
  step it stops for a go-ahead, and its report ends with the next step's plan:
  what it builds and how, the files, how it will be checked, and anything
  needing approval, such as downloads or spending. The user makes the commits.
  Developer does not edit tests, so tests of a replaced contract fail until
  Tester updates them, and the user skips the `ty` commit hook for those
  commits.
- Self-checks use the stand-in provider and PydanticAI test models. Real runs
  use the user's keys, only with their go-ahead, and record the spend. Failure
  paths a provider cannot produce on demand use fault injection in scratch
  scripts, never in pydelity code.

## Answers to the brief's open questions

The numbers follow **Open questions for Scoper to settle with the user** in the
brief. The built steps, the rules above, the pipeline outcomes and **Pushed to
later steps** settle the others.

- **1.** A default run goes through all six steps, with a setting to stop after
  `document.json`.
- **8.** A user-supplied domain schema does not seed page-profile labels, so
  changing it reruns only steps 5–6.

## What step 4 builds on

The code and the docs site's reference pages describe 0.4.0 in full. What step 4
most needs to know:

- **Inputs are not guaranteed to follow their rules.** Step 4 reads
  `pages/<NNNN>.json` (`PageFile` in `extracting/schemas.py`) and
  `page_breaks/<NNNN>-<NNNN>.json` (`BreakFile` in `verifying/schemas.py`). When
  check retries run out, the last answer or verdict is kept with its failures.
  In a page file, `container` and `caption_of` are `null` when the model's ref
  matched nothing, and `column_order` can disagree with the writing direction.
  Read each file's `checks`, `hints` and `issues` rather than assume the shape.
  The survey's profile can have overlapping ranges, ranges past the PDF, an
  artifact mapping that misses, repeats or invents IDs, and page furniture with
  no label of role `artifact` (`artifact_label` failed in `pdf_survey.json`'s
  `checks`). `page_context` in `extracting/extraction.py` resolves the ranges
  and the mapping for a page.
- **What a verdict holds.** `verdict` (`BreakVerdict`) gives `continues`, the
  `pieces` that carry on (end and start items or list entries, `join`,
  `text_join`, `cell_joins`, `repeated_header_rows`, `repeated_items` and
  continuation `markers`), the `containers` that carry on, `mismatched_boxes`
  and a `reason`. A break where a page has no content items is written with no
  request and `judgment` `no_content`. With the verifier on, `verification`
  holds a second judgment, and the first is kept even when the two differ.
  Breaks are judged only between consecutive pages, and only when every page has
  a current page file.
- **Item IDs can change.** IDs follow reading-order position (`p0003-007`, list
  entries `<item id>.<k>`, containers `p<NNNN>-c<nn>`). A page extracted again
  can number its items differently, and both breaks next to it are judged again,
  so an output that cites item IDs must depend on the files it read.
- **Positions and roles.** Page furniture is extracted as items with role
  `artifact` where a reader meets them, and captions name what they caption in
  `caption_of`. Boxes are `[x0, y0, x1, y1]` in points on the displayed page,
  origin top left.
- **Reuse.** A fingerprint covers what an output is made from and nothing more,
  so a changed input reruns its own outputs and everything downstream, and
  nothing else. **Risks** and **Observations left for later** name inputs it
  leaves out, such as a neighboring page's rotation. No verifier switch is in a
  fingerprint. While a step's verifier is on, an output no verifier reviewed is
  made again, except that page-break verification keeps the judge's verdict and
  adds only the second judgment.
- **Images and text.** `PdfWorker.page_image` and `PdfWorker.crop` draw page
  images, with the 0–1000 grid mapping in `extracting/rendering.py`.
  `extracting/text_layer.py` normalizes stored text for comparison (NFKC,
  case-folded, only letters, marks and digits, compared as character trigrams).
- **Extending the pipeline.** A new step adds its name to `StepName` and its
  check and hint names to `IssueName` in `review.py`, names its agents in
  `cost.jsonl` (today `surveyor`, `extractor`, `judge` and `verifier`), and adds
  its estimate to `costs/budget.py`, its settings under `advanced.<step>`, its
  guide and its generated reference pages (CI fails on stale ones).
- **Tests.** `tests/fixtures/mock_providers.py` is a stand-in Anthropic and
  OpenAI server that routes answers by request text: `Page index <i> (` for a
  page, `Page break between page indexes <i> and` for a break, and
  `The extraction to review:` or `The survey answer to review:` for a verifier.
  The texts that name a neighboring page keep "page index" in lower case, so the
  page route never matches them. A break's judge and verifier send the same
  request, so they take that break's answers in turn. Only
  `irs_form_1040a_1965_scan` has canned answer files, so step 4 needs answers
  for the PDFs it tests. Content continues across breaks in
  `irs_w9_instructions.pdf` (sentences cross PDF pages 2–3, 4–5 and 6–7) and in
  the CAPS excerpt's tables.
- **Real-run costs.** In 0.2.0's acceptance runs (5 PDFs, 18 pages), the surveys
  and page extraction cost $0.79 and $2.09 on Anthropic without verifiers and
  $1.58 and $3.39 with them, and $1.78 and $3.00 on OpenAI without verifiers and
  $2.03 and $4.16 with them. In 0.3.0, the 120-page GPF math PDF cost $28.34 on
  Anthropic without verifiers ($1.81 survey, $16.79 page extraction, $9.75
  page-break verification).

## KGForEdGlobal sources

KGForEdGlobal (`/Users/tzz/Projects/private/idi/KGForEdGlobal`) is read-only.
Assembly's source is `backend/src/kgfeg/document_ir/` (such as
`stitch_segments.py`) and `backend/src/kgfeg/entries/stitch_document_ir.py`. It
targets pydantic-ai 1.63.0 and PyMuPDF 1.26.7, so ported code needs updating for
PydanticAI 2.69 or later (output retries are `Agent(retries={"output": n})`) and
PyMuPDF 2.1 or later.

## Pipeline outcomes for steps 4–6

Scoped before the pipeline was split into one cycle per step.

- Assembly (step 4): `document.json` with a `schema_version`, every item
  accounted for exactly once, joins only where verdicts say so, per-item
  provenance kept, and artifacts out of the reading flow unless
  `keep_headers_footers` is set. It drops the repeated header rows and repeated
  items a verdict names and folds its continuation markers ("(contd)",
  "continued", the brief's E9) into the original label. The pieces of a box that
  crosses pages join into one container. An outline tree of headings, with
  `section_path` as outline ancestors outermost first. Contents-page mismatches
  and cross-page role or kind inconsistencies go on the review list. Each list
  item gets an ID, and table grids mark spans as spans. Filled-down views of
  grouped tables moved to a later step (see "Pushed to later steps").
- Domain schema (step 5): without a user schema, `schema_proposed.json` (`x-key`
  on every array of objects with required key fields, `x-verbatim` only on
  strings, a place for content that is not a main record) and `schema_notes.md`
  mapping every outline section to a path or an exclusion reason. A user schema
  skips the proposal. Unknown `x-*` annotations pass through.
- Projection (step 6): `domain.json` validates against the schema, `x-verbatim`
  strings match their cited items, cited IDs exist, objects get stable IDs from
  their key paths, arrays follow document order, and conflicting values go on
  the review list. A coverage report lists uncited content items, verbatim
  retries and merge conflicts.
- KGForEdGlobal compatibility: segment IDs follow today's recipe and are stable
  across reruns, boxes are in PDF points, and an item ID to segment ID lookup is
  included. `document.json` holds the data an adapter needs for each KG field in
  use today and for CAPS requirement boxes, with a written mapping of where each
  comes from. KGForEdGlobal reads those boxes as one-column tables, while page
  extraction gives a box's title and heading row as a table where the box starts
  and its body mostly as a container, so the adapter builds the one-column table
  from those parts. Each KGForEdGlobal `TextUnit` needs a BCP-47 `language`,
  which page items with text already carry. KGForEdGlobal's KG stage loads
  `stitching/document_ir.json` with `extra="forbid"` models, so even a top-level
  `schema_version` fails there, and reading pydelity's output needs
  KGForEdGlobal-side changes outside pydelity's cycles. The brief's field-use
  counts are lines matching a substring. Lines matching the whole word are fewer
  for `segment_id` (38, not 223), `section_path` (23, not 72), `grid_sources`
  (46, not 53) and `columns_signature` (19, not 31).
- Each later step extends the cross-cutting outcomes (configuration, CLI and
  library use, cost and spend controls, resume, providers and tests, the review
  list and HTML report, user docs) to its own outputs.

## Constraints and non-goals still in force

- The PDF path is the only required input. Configuration is one optional JSON or
  YAML file with an `advanced:` section, and a normal run resumes. The domain
  schema is JSON Schema data with `x-key` and `x-verbatim`, never Python source.
  Consumer-specific needs go in `document.json` fields or the consumer's
  adapter. Automated tests mock every model call and make no network calls to
  providers. Target maturity is Level 3 (internally testable).
- The repo setup stays as it is unless a cycle needs a change. "Lint and test"
  and "TruffleHog secret scan" stay required checks on `main`.
- Non-goals: any change to KGForEdGlobal; KG, Learning Component and Learning
  Progression logic; generating KG config from a pydelity schema; splitting or a
  chunked survey for PDFs a provider rejects as too large; a hosted service, a
  web UI beyond the HTML report, telemetry and other Level 4 features.

## Risks

- Prices and model IDs drift. Prices follow `genai-prices` releases, and
  `advanced.models` covers a model it does not know yet. Older models that
  reject adaptive thinking, `effort` or `reasoning_effort`, or an OpenAI model
  without `detail: "original"`, fail with the provider's error.
- A request that times out or is canceled on pydelity's side may still be billed
  at the provider, with no ledger line, and concurrent requests multiply it.
- Eight concurrent requests (`concurrent_pages`, `concurrent_breaks`) can hit
  low provider rate limits. Lowering them is the remedy.
- A step that streams should add a test of `LedgerModel` on streamed requests,
  which nothing covers yet. Non-streaming requests with a large
  `max_output_tokens` need an explicit request timeout.
- Two runs in one process can run PyMuPDF on two threads at once (each has its
  own `PdfWorker`, and the report and the probe use `asyncio.to_thread`). It has
  not been seen to fail.
- The cost estimate is a heuristic. Maximums assume every retry with the longest
  answer, prompt text is counted at 4 characters a token, which undercounts
  non-Latin text, and request bounds price input at the plain rate though
  Anthropic bills cache writes at 1.25 times. Before the survey exists, page
  extraction's estimate uses fixed request sizes that count about 100 tokens a
  request too few for a profile with many labels (12 on GPF reading). Those
  sizes allow text for one neighboring page on each side, so at `neighbor_pages`
  2 they count up to about 350 characters a request too few, and at 0 a few
  hundred too many. It counts each request's images at the setting. Spend
  control measures each real request, so `max_cost` still holds.
- Prompted output on Anthropic has no grammar behind it, so an answer that is
  not valid JSON costs a retry and, on the last attempt, stops the run. A dense
  page can exceed 32,000 output tokens at effort `high` and stop the run with
  `ExtractionError`. Claude Opus 5.5 can stop with `refusal`, which is a
  failure. Server-side refusal fallbacks are off because they change the billed
  model mid-request.
- Uploaded PDFs stay in the user's provider storage until they expire (90 days
  on Anthropic by default).
- A `langcodes` release that changes a tag's standard form changes fingerprints.
- The review list is the only signal when the model is wrong. A verifier that
  wrongly passes, or a kept correction that drops or adds a line, keeps that
  difference off the list, visible only in the output's `hints`. Without
  verifiers, which is the default, nothing beyond the checks and hints catches
  missed or merged items, a wrong reading order or boxes on the wrong content.
- Page extraction's rules that a one-column bordered or shaded box is a
  container, and that a box or table carrying on across pages takes one form on
  every page, are in its instructions only, and no check enforces them. Each
  request shows the neighboring pages (one on each side by default, none at
  `neighbor_pages` 0), but each page is still extracted alone, so a box can come
  out as a table on one page and a container on the next. Page-break
  verification lists such a box (`box_forms_differ`) only when a verdict records
  it in `mismatched_boxes`, and a box no verdict records stays in two parts. The
  box rule can also turn a one-column data grid into a container, and a model
  can copy items from a neighboring page, which the `text_added` hint catches
  only in part. Page extraction's `PROMPT_VERSION` stayed 1 when 0.3.0 added the
  rules and the neighboring pages, and when 0.4.0 added the label sentence and
  `neighbor_pages`. Page files written before 0.4.0 have no
  `inputs.context.neighbor_pages`, so they fail to load, are warned
  `damaged_output` and are extracted again, and `load_run` on a folder holding
  them raises `OutputError`. A later prompt change at version 1 would reuse
  0.4.0's page files. The survey's `PROMPT_VERSION` also stayed 1, so a
  `pdf_survey.json` from 0.3.0 is reused without the furniture-label rule and
  with no `artifact_label` result in its `checks`. The neighbors' rotations (up
  to four at `neighbor_pages` 2) are not in a page's fingerprint.
- The neighboring pages, sent at full size, raise page extraction's cost. In the
  0.3.0 runs, at one page on each side, it cost 69% more on the whole CAPS PDF
  without verifiers ($18.76 against $11.08) and 86% more with them ($33.07
  against $17.78), against the design's estimate of about 60% and three
  quarters, and 39% more on the five PDFs of the acceptance runs. Since 0.4.0,
  `neighbor_pages` 0 turns them off and 2 shows two on each side. By the page
  extraction design's figure of about 4,700 input tokens for one full-size page
  image on Anthropic, each step of the setting adds about 9,600 input tokens to
  every extractor and extraction verifier request, and 0.3.0's real runs cost
  more than that figure predicted. A request at 2 carries up to 5 images, and
  pydelity checks no per-model image limit. Each page is rendered again for
  every request that shows it, up to five times at 2. Smaller neighboring page
  images, which would cut the cost, are not built. The estimate before each run
  counts every image a request carries.
- One changed word in a long line stays within the text hints' tolerance, so
  such misreadings don't reach the review list. The 2026-11-22 runs had a few in
  Arabic and Japanese.
- Probe mistakes, such as numbers in table cells or page labels on pages that
  print no number, reach the review list as `page_number_differs`. Keeping page
  labels apart from printed text would cut that noise and changes the facts
  schema.
- The `artifacts` hint trusts the model's boxes, and one covered occurrence is
  enough. The text hints can flag text read from pictures, and can be misled by
  right-to-left text stored in visual order or legacy encodings rated `good`.
- Every repeated line (up to 1,000) goes with the survey request. The survey's
  region boxes are often off, and page boxes rest on the models (see **Pushed to
  later steps**).
- One run per output folder at a time, which is not detected. On Windows,
  `os.replace` fails while another program holds the target open. Large PDFs
  make large reports.

## Observations left for later

From page extraction's implementation review:

- An interrupted `overwrite` can leave an old page file naming a crop the new
  answer overwrote, since crops are named by item position and written first.
- Temporary files in `pages/` or `figures/` are removed only when a page is
  extracted, and the provider image limits that size page images are not in the
  page fingerprint.
- A structure walk cut short at its cap (more than 20,000 elements) can count an
  unreached page as untagged when the tree is out of page order.
- Page JPEGs have no byte cap (synthetic grain reached 3.7–6.1 MB for a Letter
  page, against about 5 MB for Anthropic, not checked against its current docs),
  and figure crops have no pixel cap (a full-page figure on a 36 x 48 in page
  takes about 0.8 GB to render).

From the verifier cycle's reviews:

- The survey verifier's replacement upload after a 404, and a catalog `Outlines`
  entry naming a missing object, have no test of their own.
- A survey verifier problem's `page_index` is not checked against the page
  count, so an out-of-range one links nowhere in the report.
- The CLI reference's exit code `0` leaves out a paused run, and a run stopped
  at the spending question lists `pages/` and `figures/` before they exist.

From page-break verification's reviews (limits of the checks, none of which
makes a verdict wrong unless the model has already erred):

- `repeats` accepts containment either way and of any length, so a wrongly named
  repeated item passes when its text contains a short text printed on page N,
  such as a page number, or is contained in a longer one, and assembly would
  drop it with no review line. A verifier doesn't help, since the comparison of
  two verdicts leaves out repeated items.
- `repeats` skips repeated items with no text, such as a table or list named as
  repeated.
- `repeats` matches a `repeat` cell against any cell of the split row on page N,
  so it can pass a wrong `repeat` when another cell of that row has similar
  text, and assembly would drop that cell's text.
- `duplicates` is per item. When page N's last list entry carries on as a text
  item and the list goes on as a separate list item on page N+1, the correct
  verdict needs two pieces ending in the same list item and fails `duplicates`.
- `header_rows` uses text similarity only, so a repeated header row with a
  continuation word in a short cell can score below 0.8 and fail a correct
  count.
- A marker made only of symbols, such as "→", always passes `markers`, because
  its comparison form is empty.
- Some messages are loose. A `joins` failure can leave out a second reason,
  though the verdict is still sent back or listed. A review issue's `item_id`
  can hold a container ID. A `box_forms_differ` issue whose two IDs are a table
  and an ID missing from its page calls the missing one "the container", though
  the `ids` issue names it as missing. A `ProviderError` from a break names only
  the earlier page, where a `PageBreakError` names both.

From the user's real runs:

- The providers structure some pages differently (OpenAI put the ten rights on a
  Chinese page in one list where Anthropic gave 20 heading and body items, and
  marks more containers). Both fit the rules, so later steps must not assume one
  provider's structure.
- The survey can leave out the page furniture label, so page extraction labels
  furniture `other` with `no_matching_label` issues. The one-page Japanese
  gazette's survey did once, and so did the survey's verifier in one whole-CAPS
  run with verifiers in 0.3.0 (140 issues), though it kept the label in a later
  run. Since 0.4.0 the survey's instructions, the surveyor's and its verifier's,
  say that an answer listing page furniture gives a label the role `artifact`,
  and the `artifact_label` check (C8) enforces it. A failing answer or verifier
  correction goes back within the survey's check retries, a correction that
  still fails is not kept, and a kept answer that still fails goes on the review
  list. The check applies only when the answer lists page furniture. A label
  with role `artifact` that the profile then drops (an empty name, a name an
  earlier label uses, or a model-made `other`) passes it without reaching page
  extraction. C1 reports the first two. Code can't check label descriptions
  against page extraction's rules without the page images. Seeing that "per-term
  requirement tables" contradicts the one-column box rule takes knowing the
  boxes are one column, and matching words would work only in English and would
  also flag real ruled tables.
- The Japanese gazette's 0.6 x 0.8 pt `Signature1` widget gives a `form_fields`
  review issue without a verifier, though no model made up a field for it.
- Not exercised by real runs: a filled or handwritten form value, a page that is
  one picture, and Ctrl+C at a CLI question on Windows.
- A header row that a later page prints again can stay a body row where the
  verdict counts 0 repeated header rows. Seen three ways:
  - A CAPS page file from 0.2.0 put a strand label in the overview table's
    header row and gave the body row one cell too few. The same page extracted
    again was right.
  - In GPF math, page extraction split a grade table into two to four tables at
    the figures or strand headings inside it, and only the first part keeps the
    header row. The verdict ends at the last part and can't name a header row of
    another table. This was on five PDF pages (57, 65, 73, 83 and 94) in one
    run, and on three (50, 57 and 65) in a later run with the neighboring pages.
  - At CAPS excerpt break 0000-0001, page 0's table gives the row label one cell
    spanning the header row and the first body row, as the PDF draws it, so page
    1's header row, whose first cell is empty, doesn't match.
- In GPF math, pages of one table were extracted with different column layouts
  (3, 4, 6 or 7 columns, with the descriptor codes in their own cells or inside
  the text), so 33 of the 70 `append_rows` verdicts join tables of different
  widths, with and without the neighboring pages. Illustrations inside table
  cells were extracted as figures after the table (nine breaks), and the
  verdicts end at the table.
- In the GPF math run with the neighboring pages, page extraction left out the
  six small illustrations on page index 32 (PDF page 33), which an earlier run
  gave as figures, and nothing noted it, since `text_dropped` covers text only.
  One page in one run does not tie it to the neighboring pages. A check that
  compares the images a PDF places on a page with its figure items could catch
  it.
- On the whole CAPS PDF, the neighboring pages and the one-form rule cut the
  breaks where a box is a table on one page and a container on the other from 8
  to none without verifiers and from 13 to 3 with them (0065-0066, 0085-0086 and
  0097-0098), in 0.3.0 with one page on each side. The extraction verifier
  corrected none of the 3, which the run without verifiers gives one form. Each
  is recorded in `mismatched_boxes` and listed.
- The surveys of the latest whole-CAPS runs, with and without verifiers,
  described the one-column requirement boxes as tables, and page extraction gets
  each label's description. In the run with verifiers, the descriptions may have
  pushed the 3 boxes above toward tables. Since 0.4.0 page extraction's label
  instructions, the extractor's and its verifier's, say "An item's kind follows
  the rules above, never a label's description." before the labels. The change
  adds no model call. One pair of runs can't separate its effect from run-to-run
  variation, so whether it cuts boxes in two forms is not known.

## Loose ends

- After the merge, check that release-please opens the 0.4.0 release pull
  request (tag `v0.4.0`) from the `0.3.0` manifest, and that merging it
  publishes 0.4.0 to PyPI and the docs site, as it did for 0.3.0.
- Node `24.22.3` is kept by hand in two hooks in `.pre-commit-config.yaml` and
  in `docs.yml`. `docs/package.json`'s `engines.node` follows the locked Astro's
  minimum.
- Repo-setup risks: Dependabot's uv can lag below `required-version`, and
  Dependabot ignores setuptools, whose `[build-system]` minimum is kept by hand.
  Hand-kept pins (the uv bound, CI's uv, Node, Prettier) go stale unless bumped,
  and a Prettier bump can reformat many files. zizmor's online audits can fail
  CI when an advisory names an action the repo uses. prek is pre-1.0. PyPI
  versions are permanent.

## Pushed to later steps

Work moved out of a step, naming the step that picks it up. Add to this list
whenever work is moved out of the current step.

- **Joining each chain of pieces with one model call (assembly, step 4).** The
  verdicts of consecutive breaks link pieces into chains, such as a grade table
  that runs across several pages. Assembly sends each chain's page images and
  items to the model in one call, and the model returns the joined unit. It
  lines up tables of different widths, drops a header row that a later page
  prints again, joins a box recorded in `mismatched_boxes`, and places figures
  that page extraction put after a table. **Observations left for later** has
  examples of each. Code checks each answer against the page files. Every item
  of the chain must be used once, text and cell text must be kept word for word,
  and nothing may be added. A chain that fails a check, or that the model can't
  join, goes on assembly's review list and stays split.
- **Applying the verdicts (assembly, step 4).**
  - A `repeat` cell join, such as a row label printed again as "PHONICS
    (contd)", keeps the earlier cell's text once and drops the later cell's text
    with its marker.
  - A `newline` cell join, where the later cell starts a new bullet or
    sub-heading, joins the two texts on a new line.
  - A `no_content` break has a blank page, or one with only page furniture, on
    one side. A unit that continues around that page stays split in assembly
    (the user's choice, 2026-11-30). Joining it is content that continues
    between pages that do not follow each other (below).
  - At a break whose two verdicts differ (`verdicts_differ`), whether assembly
    joins by the kept verdict, waits for a person, or does something else is
    open.
  - Content that continues between pages that do not follow each other, such as
    text that jumps to a later page or a table interrupted by a full-page
    figure, gets no verdict (after assembly, not yet scheduled).
  - The verdict does not name a "continued on the next page" note on page N, and
    assembly keeps it where page extraction put it. The user chose on 2026-11-30
    to keep such notes as printed, since the PDF shows them, so no step is to
    remove them.
- **Translation (after assembly, step 4 or later).** An optional step that
  translates extracted text into a target language the user sets, worth having
  for other uses though KGForEdGlobal does not translate. A run for
  KGForEdGlobal leaves it off. Translating after assembly keeps text continued
  across a break as one unit.
- **Per-step settings (each later step).** As page extraction has:
  - a pause after the step when it wrote new output, so the user can check it
    before paying for the next, under the one `pause` setting
    (`--no-pause`/`-np` turns every pause off). Page-break verification, the
    last step so far, has no pause after it yet.
  - an optional `advanced.<step>.model`, else the global `model`, else the
    step's own default constant in `providers/profiles.py`
    (`anthropic:claude-opus-5-5`), with `advanced.<step>.effort` defaulting to
    `high`
  - a verifier, off by default, turned on by `verify` (`--verify`/`-vf`) or by
    `advanced.<step>.verify` (`null` follows `verify`, no CLI option), with a
    `Config.verify_<step>` property, `verification: null` in the step's outputs
    when no verifier ran, and an estimate that prices the verifier only when it
    runs
  - `advanced.<step>.instructions`, from the config file or Python with no CLI
    option, sent only to that step's models
- **Structure tags as evidence (page-break verification, not yet scheduled).**
  The brief's option A. Tags exist on some PDFs only, `pdf_facts.json`'s
  structure summary holds counts and flags but no tags, and nothing links tags
  to page extraction's items yet. `_walk_structure` in `surveying/probe.py` is a
  starting point for that probe work.
- **Snapping boxes to measured text (page extraction, not yet scheduled).** A
  few boxes sit off their text, such as a Chinese footer's box about 7 pt below
  its line and a vertical Japanese line's about 9 pt to its left. Moving a box
  onto the text layer's words for the item could tighten them on pages with a
  good text layer.
- **Judging each page's stored text (page extraction, not yet scheduled).** The
  text hints skip a page with no text layer, a garbled one, and one where fewer
  than half of the answer's trigrams are in the text layer. Pages whose stored
  text is wrong in part still list differences the model is right about, such as
  22–23 issues for the two Arabic test pages and 6–7 for the Japanese gazette
  (besides its `Signature1` issue) without verifiers in the 2026-11-22 runs.
  Comparing the stored text with the model's reading first, and skipping the
  hints when it is wrong, would cut that noise.
- **Two box rules for the page prompt (page extraction, not yet scheduled).**
  The prompt has no rule for a paragraph that continues at the top of the next
  column (two Chinese items' text held the continuation while their boxes
  covered only the first column), and does not say whether a field's box
  includes its printed label (OpenAI's W-9 boxes covered only the input area,
  Anthropic's took in the label). The user accepted both for 0.2.0.
- **A stage that fixes review issues after each step (not yet scheduled).** A
  model reads the step's review list, decides which issues are worth fixing, and
  fixes them. Its guards would check each fix again, keep the original when the
  fix is worse, record each decision, send the fix to the step that owns the
  output, and run the later steps again.
- **Filled-down views of grouped tables (a later step or an adapter, not yet
  scheduled).** Where a row label such as "PHONICS" covers the blank cells below
  it, a copy of the table with the label repeated into each row lets a program
  read each row on its own. Assembly leaves it out (the user's choice,
  2026-11-30): only a consumer that reads a table one row at a time needs it,
  steps 5 and 6 send the model whole boxes or sections, and on CAPS
  KGForEdGlobal's fill-down changed 0 of 52 tables (the brief's E11). Whoever
  picks it up has the model decide the grouping.
- **Sharing page images between chains in the prompt cache (assembly, not yet
  scheduled).** Each chain request starts with text about the chain, so chains
  on the same pages share no cached prefix, and each one pays Anthropic's cache
  write (1.25× the input price) for the same images. Sending the page images
  first with only page-level text, then a cache point, then the chain's items
  and the verdicts' text, lets the other chains on those pages read the images
  from the cache (0.05× on Opus 5.5). The first chain of each page set has to go
  before the others, since a cache entry can be read only once the response that
  writes it starts. For three chains on two pages on Opus 5.5, the images cost
  about $0.05 instead of $0.14. Limits:
  - Chains on overlapping but different page sets share nothing.
  - A page set with several chains takes two rounds of requests instead of one.
  - The item lists no longer sit right before their images, so answers need a
    real-model check.

  Measure how often chains share a page set on real documents before taking it
  up. The user chose on 2026-11-30 to leave it for later. A related point: the
  cache point at the end of each chain request charges the write on every first
  answer. On Opus 5.5 that pays off only when chains average about one retry for
  every four.
