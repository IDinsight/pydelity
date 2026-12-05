# pydelity: inputs for projection (step 6)

Five pipeline steps and an optional translation step are built, in six STANDARDS
cycles. A seventh cycle changed the survey and page extraction, and an eighth
removed the cost estimate's maximum:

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
  instructions and the `advanced.extraction.neighbor_pages` setting, released as
  0.4.0 through pull requests 24 and 25. Cycle
  `survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8`, with its
  records in commit `c8b8701` (`git fetch origin pull/24/head`). They end at the
  final review. Synchronization then passed and the user signed off on
  2026-11-30, but neither was committed, so `STATE.md` there still reads
  `SYNCHRONIZING`.
- Assembly (step 4) and translation, released as 0.5.0 (tag `v0.5.0`) through
  pull requests 31 and 32. Cycle
  `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`, with its
  records in commit `aa4a5c3` (`git fetch origin pull/31/head`).
- The removal of the maximum cost from the estimate before a run, released as
  0.5.1 (tag `v0.5.1`) through pull requests 33 and 34. Cycle
  `remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204`, with its
  records in commit `2b8131a` (`git fetch origin pull/33/head`).
- The domain schema (step 5), for release as 0.6.0. Cycle
  `step-5-domain-schema-20261203T231102Z-c1240117`, with its records in the last
  commit of branch `tz6/step5` before STANDARDS is uninstalled.

STANDARDS is uninstalled before each merge to `main`, so cycle records live only
in git history, under `.standards/docs/` at those commits.

`artifacts/design_brief.md` holds the full request, the design directions, each
step's design points (options only for step 3), known defects in the source
code, evidence E1–E23 and the KGForEdGlobal consumer contract. Where the brief
and this file disagree, this file is newer, and the brief's points for steps 1
to 5 are history. The user styles, which hold the code conventions, are in
`artifacts/user-styles/`. Nothing here is an acceptance condition.

## User decisions that apply to later steps

A rule marked as a design choice was an Architect's rather than the user's, and
a later Architect may revisit it.

The domain schema (step 5's cycle, the user's choices of 2026-12-03 to
2026-12-05, the later ones after the first real runs). They replace the brief's
domain schema row in its step table ("Agreed design directions") and its "Step 5
(schema proposal) design points":

- Without a user schema, the model proposes `schema_proposed.json` from an
  evidence pack that code builds from `document.json`, with the whole PDF beside
  it, sent as the survey sends it, so the model sees the styling and layout
  `document.json` doesn't keep. The pack holds the outline, the boxes, every
  unit of the reading flow and the page furniture, one JSON line each, with IDs,
  kinds, roles, labels, pages, the box each sits in, sections and the text as
  printed. It has no token budget, no sampling and no splitting, and no plain
  versions or translations.
- One request per document (a design choice). A proposal (`proposer`) holds the
  schema and the notes' entries together. For a user or edited schema, a mapping
  (`mapper`) holds the entries only. Requests are batched only where several
  like requests exist, so the step batches nothing.
- The model decides the record types, such as Grade, Term, Skill Area,
  Sub-strand and Skill for a curriculum. No code rule marks text as a record,
  and code never adds, removes or renames anything in a proposed, edited or user
  schema.
- Property names and descriptions are in English for every document unless
  `advanced.schema.instructions` asks for another language. Enum values come
  from the printed text, in the document's own language.
- The accepted keywords are `type`, `properties`, `required`,
  `additionalProperties` (only `false`), `items`, `enum`, `anyOf`, `$ref` (`#`
  or `#/$defs/<name>`), `$defs` (root only) and `description`, plus annotations
  whose names start with `x-` (a design choice, from both providers'
  documentation). The subset is valid JSON Schema (draft 2020-12). Other `x-`
  annotations pass through untouched, so a consumer can tag schema paths.
- `x-key` sits on every array of objects and nowhere else, in one of two forms:
  a list of item fields, each a required property of the items, or the string
  `"position"`, which says that the items are told apart by where they sit in
  the document (2026-12-04). In a proposal, every key field holds a value the
  document prints: it can't be null and has `x-verbatim: true` or an `enum`
  (`printed_keys`), so that no key is a number or text the model makes up, which
  two of projection's windows would give differently. A proposal uses the
  position form when no printed field tells the items apart, such as a list's
  lines. `x-verbatim: true` sits only on strings. Code checks `x-key`'s form and
  `x-verbatim` on every schema.
- Text that fits none of the record types sits inside the record it belongs to,
  or in a top-level list when it belongs to none. Each such list is an array
  named `other_text` of `{text, kind}` objects, `text` with `x-verbatim`, both
  required, `x-key: ["text"]` (a design choice). A proposal must have one at its
  root. Code recognizes them by name. A user schema need not have one, and its
  `other_text` properties are not checked.
- The notes are a JSON file that code checks, `schema_notes.json`, with three
  kinds of entry (2026-12-04). Each section of the outline (`sections`) gives
  its heading unit, its printed `heading_path`, and either the JSON Pointer of
  the schema node its content fills or a reason to leave it out.
  `before_first_heading` does the same for the text before the outline's first
  heading, such as a cover, and is `null` when there is none; with no outline
  sections it covers all the text. `parts` names each unit or box whose content
  fills a different node from its section's, such as a table or box without a
  heading of its own, with its node. A JSON Pointer of `""` is the root. Each
  unit goes where the most specific entry puts it: its own entry in `parts`,
  else the entry of the innermost box holding it, else its section's entry, or
  `before_first_heading` for a unit before the first heading
  (`SchemaNotesFile`'s docstring states the rule). The notes also hold a copy of
  the schema in use (`domain_schema`), its source (`proposed`, `edited` or
  `user`), the checks, the review issues and the answer, so projection reads one
  file.
- Every record type of a proposal is reached by some entry (`reach`,
  2026-12-04): an entry at it, at its array, inside it, or at a record type that
  holds it, following `$ref`. A path to the root reaches none.
- A user schema (`schema`, `--schema`/`-s`) passes structural checks only
  (`keywords`, `keys` with either form, `verbatim`), and the model still maps
  the document to it with the same three kinds of entry. Its enum values are not
  checked against the document, its key fields need not be printed, and its
  record types need not be reached. A user or edited schema that fails a check
  stops the run with `ConfigError` before any request.
- A proposal the user edits is kept from then on as the user's schema
  (`edited`), even when the edit breaks its JSON, which then stops every run
  that includes the step until the file is fixed or deleted or `overwrite` is
  used. pydelity tells its own file from an edit by comparing it with the kept
  schema of each proposal saved in `schema/` (a design choice).
- Every kind of model request the step makes has the opt-in verifier
  (`advanced.schema.verify`), which may return a full correction, kept when it
  passes every check.
- A proposal is reused while the evidence pack, the PDF, the step's model,
  settings, instructions and prompt version are unchanged, and a mapping also
  while the schema is (a design choice). New translations or plain versions
  reuse it. A user schema is in no earlier step's fingerprint and seeds no
  page-profile label.
- `document_only` (`--document-only`/`-do`) ends a run once `document.json` is
  written, and translated when `translate_to` is set. `propose_schema` and
  `apropose_schema` ignore it.
- With `pause` on, a run stops before the domain schema when assembly asked for
  a decision, a chain or the outline, or translation made new translations.
  There is no pause after the domain schema and no `--review-schema` option
  until projection exists (see **Pushed to later steps**).
- The step's requests stream, with `max_output_tokens` 128,000 and
  `request_timeout_seconds` 3,600 by default, as assembly's do (design choices).
- The saved schema holds no citation fields. Projection adds what it needs when
  it sends the schema to a model.
- Release 0.6.0 (tag `v0.6.0`), one non-breaking `feat:` commit. Names the user
  approved: the step noun `schema`, the settings `schema` and `document_only`,
  `schema_proposed.json`, `schema_notes.json` and the folder `schema/`,
  `propose_schema`/`apropose_schema`, `Config.schema_model` and
  `Config.verify_schema`, the agents `proposer`, `mapper` and `verifier` in
  `cost.jsonl`, and `SchemaError`.

Assembly and translation (step 4's cycle, the user's choices from 2026-11-29 to
2026-12-03). They replace the brief's assembly row in its step table ("Agreed
design directions") and its "Step 4 (assembly) design points":

- The model decides how the document fits together, and code keeps the books.
  Code gathers each request's inputs, follows the verdicts' links into chains,
  copies what needs no decision, checks each answer against the page files and
  verdicts, and records where each piece came from. It decides nothing about how
  text, lists, tables or headings fit together, or what a plain version says.
  KGForEdGlobal stitches in code, which made its stitching complex and brittle.
- The model points, and code copies. Assembly's model names page content by
  item, list entry, table row and cell (`p0003-007`, `p0003-007.2`,
  `p0003-007/r2`, `p0003-007/r2/c1`), and code copies the text from the page
  files. A model writes text only where it is new: plain versions, translations
  and reasons.
- Assembly never edits a kept piece. A piece is kept word for word, or left out
  as a repeat a verdict names and recorded in `left_out`. A continuation marker
  such as "(contd)" stays in its text, and `markers` lists it.
- One request joins each chain of pieces that the verdicts link across
  consecutive breaks, a chain the verdict already says how to join included. No
  pass extracts pages again before assembly. Tables, their columns, repeated
  header rows and split rows are the model's to join, with no table rebuilding
  in code.
- At a break where page-break verification's verifier ran and its judgment
  differs from the kept verdict, one request sees both judgments and the two
  pages and decides the break, and assembly joins by that decision.
- A unit around a `no_content` break stays split. A "continued on the next page"
  note stays as printed, where page extraction put it, and no step is to remove
  it.
- One request builds the outline from the heading units, contents pages,
  bookmarks, the survey's profile and the whole PDF, sent as the survey sends it
  rather than as an upright copy. Contents pages and bookmarks are hints.
- Each unit has `section_path_text` beside `section_path`: each heading's text
  as printed, or its label when it has none, copied with no request and with no
  plain version or translation of its own (2026-12-01).
- Plain versions are on by default (`plain_text`, `--no-plain-text`/`-npt`). The
  model writes them, the prompts state the general aim with no particular mark
  or example, and code checks only that each text gets one. Turning `plain_text`
  off keeps the plain versions `document.json` already holds.
- Translation is off by default and runs after assembly when `translate_to`
  (`--translate-to`/`-t`) names a BCP-47 language, one language at a time. Text
  already in that language is copied, not sent. Turning translation off keeps
  the translations `document.json` already holds.
- A figure's description carries its own language (2026-12-02). Page extraction
  records it in the page file's `Figure` as `description_language`, the language
  the model wrote the description in, apart from the item's `language`, which is
  the language of the text printed inside the figure. Assembly gives the
  description's `Text` that language, and translation compares each text's own
  language with `translate_to`, so an Arabic description of a logo whose letters
  are English is translated into English.
- Assembly's expected cost is to be close to what assembly spends (2026-12-02):
  between half and one and a half times the measured spend of the 2026-12-01
  default runs, before the page files exist and once they and the verdicts
  exist. Its request count still counts every request assembly could make, each
  with every check retry. Closer estimates for translation and the other steps
  were left out.
- Assembly's default output-token limit is the most the default model gives in
  one answer, so that long PDFs finish with the default settings (2026-12-03).
  `advanced.assembly.max_output_tokens` defaults to 128,000, Claude Opus 5.5's
  maximum, whatever the model, and a model that gives fewer needs it lowered.
  One setting covers every assembly request, chains and plain versions included
  (a design choice). Assembly's requests stream, as Anthropic asks for a large
  `max_tokens`, and `advanced.assembly.request_timeout_seconds`, 3,600 by
  default, limits each wait for the next part of an answer rather than the whole
  answer (design choices). Translation's and the earlier steps' limits stay at
  32,000, and their requests are not streamed. An outline too long for one
  answer still stops the run (see **Pushed to later steps**).
- A table cell that spans rows can go on past a page break while the rows beside
  it end there, such as a construct label in a curriculum table (2026-12-02). A
  verdict's `append_rows` or `merge_split_row` piece names each such cell in
  `continuing_cells`, with the cell under it on the later page and how their
  texts join, and assembly keeps it as one cell whose `row_span` covers its rows
  on every page. Code checks such a cell page by page and by rows, so a label
  over several breaks, a label inside another label and a label in a row split
  at the break before or after each keep one cell, and the verifiers guard the
  model errors that keep every piece's text.
- A unit joined across pages takes its role and label from its first piece of
  the unit's own kind, or its first piece when none has it (2026-12-02). A
  joined table whose first piece is a heading, such as a box title the model
  puts in the table's first row, is a table unit and never an outline node.
- Page extraction gives each picture shown inside a table cell as a figure item
  of its own, after its table, with `cell` naming the table, row and cell
  (2026-12-02). In `document.json` it stays a figure unit, and the cell that
  holds its page cell lists it in `figures`. The `images_dropped` hint lists the
  images the PDF places inside a table that no figure covers, and the user chose
  a hint on the review list over a check that sends the answer back. Pictures
  drawn as vector graphics are not counted.
- Assembly's and translation's verifiers review each answer and may return a
  full correction, kept when it passes every check.
- pydelity is for general PDF use. `document.json` has no KGForEdGlobal fields,
  segment IDs or written mapping, and any adapter comes later on KGForEdGlobal's
  side.
- Grouping columns and filled-down views of tables moved to later steps (see
  **Pushed to later steps**).
- Release 0.5.0. Names the user approved include the step nouns `assembly` and
  `translation`, `document.json`, `assemble`/`aassemble`,
  `translate`/`atranslate`, `advanced.assembly.keep_page_furniture`,
  `translate_to` and `plain_text`.

The cost estimate (the maximum cost's removal, the user's choices of
2026-12-03):

- The estimate before a run shows no maximum cost. 0.5.0's maximum assumed every
  check retry with the longest answer allowed, so it sat far above what runs
  spend (0.5.0 estimated assembly on the stand-in form at about $0.10, at most
  $18.65). The user found it too inaccurate and more likely to give users
  sticker shock than to help. Each step's line gives the expected cost ("about
  $X") and the request count, and `CostEstimate` and `StepEstimate` have no
  `max_usd`. No other figure takes its place.
- The request count stays: `requests_max`, "up to N requests" in a priced step's
  line, and "at most N requests" for a model with no known price.
- The `max_cost` spend limit stays as in 0.5.0. The check before the run adds
  the expected cost to the folder's spend, and the check before each model
  request holds that request's highest possible cost, its input plus
  `max_output_tokens` of output.
- Release 0.5.1, a `fix:` that is not marked breaking, though code reading
  `max_usd` stops working.

Acceptance and reviews:

- Each step is accepted on the user's review of real runs on PDFs of their
  choice, covering two-column right-to-left, Chinese or Japanese, a tax or
  fillable form, a slide deck or image-heavy PDF, and CAPS. Cost is reported
  with no pass/fail target, and there is no parity target with KGForEdGlobal.
  The survey and page extraction were accepted on Anthropic and OpenAI runs.
  Page-break verification, 0.4.0's changes, assembly and translation (the user's
  choices, 2026-11-30) and the domain schema (2026-12-03) are accepted on
  Anthropic runs only, with mocked tests showing that every request works with
  OpenAI. Step 5's acceptance also compares CAPS Grade 3's proposed schema with
  the hierarchy of KGForEdGlobal's hand-written CAPS config (the brief's E16),
  as the user's judgment rather than a parity target. Ask the user which
  providers step 6's runs use.
- Reviews raise only major issues: on input the release targets, a finding must
  make the delivered output wrong, lose money, fail a run, or break a function
  the acceptance review relies on. Smaller problems are recorded as limitations.
  Page extraction's, page-break verification's, 0.4.0's, step 4's and step 5's
  reviews kept this bar (confirmed for step 5 on 2026-12-03). Ask the user
  whether step 6's reviews keep it.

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
  of it. The survey's, page extraction's, assembly's, translation's and the
  domain schema's verifiers may return a full correction, kept when it passes
  every check. Page-break verification's verifier judges each break again
  without seeing the first verdict, and code compares the two.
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
- PDF transport, whenever a step sends the PDF (the survey, assembly's outline
  and the domain schema): upload it with the provider's file API, reuse the
  upload recorded in `uploads.json` while it is usable, and send it inside the
  request only when the upload path fails.
- Every Python function that measures, estimates or runs has an async version
  named with an `a` prefix. `load` stays sync (a design choice). The docs lead
  with the async functions.
- PyMuPDF 2.x is the PDF library, chosen for fixes that include `get_pixmap`
  hangs (#5082, and #5125 on heavily tagged pages), and the user accepted its
  AGPL-3.0 license (pydelity stays MIT). PyMuPDF is not safe across threads, so
  page extraction, page-break verification and assembly make their PyMuPDF calls
  on a worker thread (`PdfWorker`).
- No backwards compatibility while pydelity has no public users: no aliases,
  deprecation warnings, migrations or defaults kept for old files.
  `PROBE_VERSION`, each `PROMPT_VERSION` and every output `schema_version` stay
  at their first value, so real runs after a prompt change use new output
  folders or `--overwrite`. 0.4.0 changed the survey's and page extraction's
  instructions and kept them all at 1 (the user's choice, 2026-11-30).
  Assembly's and translation's versions start at 1 (`"1.0"` for `document.json`)
  and stayed there through the user's reworks of step 4, `section_path_text`
  included (2026-12-01). The reworks of 2026-12-02 kept page extraction's and
  page-break verification's versions at 1 too, though they added
  `description_language` and `cell` to page files and `continuing_cells` to
  verdicts. The domain schema's versions start at 1 (`"1.0"` for
  `schema_notes.json`). When to raise them, and when to start keeping backwards
  compatibility, is open, likely once pydelity has public users.
- `advanced.extraction.neighbor_pages` sets how many pages before and after its
  own page each page extraction request shows: a whole number from 0 to 2,
  default 1, one number for both sides, with 0 turning the neighboring pages
  off, set from Python or the config file with no CLI option (the user's
  choices, 2026-11-30). Each page file records it in
  `inputs.context.neighbor_pages`, which is in the page's fingerprint.

Names and interface:

- Names of settings, CLI options, files and folders are the user's to approve
  before the build step that creates them. Each step gets one folder under
  `src/pydelity/` named with an "-ing" word. `assembling/`, `translating/` and
  `proposing/` are built, and `projecting/` comes next. Inside it, `agents.py`,
  `llm.py`, `prompts.py`, `validators.py` and `schemas.py` sit beside the step's
  own module. Outputs, logs and estimates name a step with a noun (`survey`,
  `extraction`, `page_breaks`, `assembly`, `translation`, `schema`).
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

- **1.** A default run goes through all six steps. `document_only` stops it
  after `document.json` (built in 0.6.0).
- **8.** A user-supplied domain schema does not seed page-profile labels, so
  changing it reruns only steps 5–6.

## What step 6 builds on

The code and the docs site's reference pages describe 0.6.0 in full, and the
`document.json` and `schema_notes.json` references describe every field. What
step 6 most needs to know:

- **`document.json` is the input.** `DocumentFile` in `assembling/schemas.py`
  holds the units in reading order (`units`), the page furniture apart from them
  (`furniture`, unless `keep_page_furniture` puts it in the reading flow), the
  `outline`, the `containers` that cross pages, the `decisions` made at breaks
  whose judgments differ, what was `left_out` as a repeat, the continuation
  `markers`, the review `issues`, and the `assembly` and `translation` records
  with every model answer and its checks. A unit has an `id` (`u-` and its
  earliest item's ID), `kind`, `role`, `label`, `pages`, `pieces` (the page
  items it came from, with their boxes), `section_path`, `section_path_text` and
  its content: `text`, `entries`, `table`, `figure` or `field`. A table's cells
  hold their spans and sources. Every text is a `Text` with `text` as printed,
  `language`, `plain`, `translation` and `translation_plain`. A figure's
  description has its own language, which can differ from the language of the
  text printed inside the figure. A table cell lists in `figures` the figure
  units it shows, each also a unit of its own, and a cell can span rows on
  several pages. A joined unit's role and label come from its first piece of the
  unit's own kind.
- **Inputs are not guaranteed to follow their rules.** A chain whose answer
  still fails a check after every retry, or that the model says it can't join,
  stays split as the page files give it (`chain_split`). An outline still
  failing a check is kept and listed. A text can have no plain version or
  translation (`null`). A verdict assembly can't apply is listed
  (`verdict_not_applied`). The page files and verdicts behind the document keep
  their own faults when their check retries run out, such as a `container` or
  `caption_of` that is `null`, a `column_order` against the writing direction,
  or a survey profile with overlapping ranges or no furniture label. Read
  `issues` and each answer's `checks` rather than assume the shape.
- **Text is kept as printed.** `text` is page extraction's text word for word,
  continuation markers and marks included, and a plain version sits beside it
  without replacing it. A check that a value matches the PDF word for word, such
  as `x-verbatim`, compares with `text`.
- **`schema_notes.json` holds the schema and where the content goes.**
  `SchemaNotesFile` in `proposing/schemas.py` holds `domain_schema` (the schema
  in use, every annotation kept), `schema_source` and `schema_file`, `sections`
  (each outline section's heading unit `unit`, its `heading_path`, and the JSON
  Pointer `path` of the schema node its content fills, or a `reason` to leave it
  out), `before_first_heading` (`path` or `reason` for the text before the first
  heading, or `null`), `parts` (each unit or box placed on its own: `id`,
  `pages`, `heading_path` and `path`), `checks`, `issues`, `answer`, `verified`,
  `inputs` and `fingerprint`. A part's `heading_path` is `[]` only for a unit or
  box before the first heading, and `null` for a box that holds no unit of the
  reading flow. Projection reads the entries by the rule under **User
  decisions** (the most specific entry wins), and a path of `""` is the root.
  `inputs.evidence_sha256` is the SHA-256 of the evidence pack made from
  `document.json`, so projection can tell whether the notes match the document
  it reads, as `load` does. `RunResult.schema_notes` returns them.
- **Schemas are not guaranteed to pass every check.** A proposal still failing a
  check after its retries is kept, written and listed, such as an enum value the
  document doesn't print or a section given twice. A user or edited schema
  passed only `keywords`, `keys` and `verbatim`, may key by fields the document
  doesn't print, may leave record types that no entry reaches, may have no
  `other_text`, and may use the name `other_text` for another shape, so check
  the shape before treating it as the place for unmatched text. The subset
  allows a `$ref` that refers to itself (`#`, or a `$defs` entry that refers to
  itself) and `anyOf` beside `type`. Read `issues` and `checks` rather than
  assume the shape.
- **The evidence pack and heading paths can be reused.** `evidence_pack` and
  `heading_paths` in `proposing/prompts.py` render `document.json` as one JSON
  line per section, box, unit and piece of page furniture, and give each section
  its printed headings. Projection's windows may build on them.
- **IDs can change.** Item IDs follow reading-order position (`p0003-007`, list
  entries `<item id>.<k>`, containers `p<NNNN>-c<nn>`), a unit takes its
  earliest item's ID, and a list entry its unit's ID and position
  (`u-p0003-007.2`). A page extracted again can number its items differently, so
  an output that cites unit or item IDs must depend on the `document.json` it
  read. The same holds for the notes' `parts` and for the items of an array
  keyed by `"position"`, which projection keys by the places in `document.json`
  they cite; a page extracted again also makes the domain schema run again.
- **Positions and roles.** Boxes are `[x0, y0, x1, y1]` in points on the
  displayed page, origin top left. Page furniture has role `artifact`, contents
  pages role `navigation`, and captions name what they caption in `caption_of`.
- **Reuse.** A fingerprint covers what an output is made from and nothing more,
  so a changed input reruns its own outputs and everything downstream, and
  nothing else. `document.json`'s covers every page file and verdict file, the
  survey's profile, the PDF's bookmarks and assembly's model, settings,
  instructions and prompt version, and translation's covers assembly's
  fingerprint and translation's own inputs. Each decision, chain, outline,
  plain-version and translation answer is saved in `assembly/` or `translation/`
  under its own fingerprint, so a rerun asks only about what changed. **Risks**
  and **Observations left for later** name inputs a fingerprint leaves out, such
  as a neighboring page's rotation. No verifier switch is in a fingerprint.
  While a step's verifier is on, an output no verifier reviewed is made again,
  except that page-break verification keeps the judge's verdict and adds only
  the second judgment, and assembly and translation keep their saved answers and
  add only the review.
- **Images and text.** `PdfWorker.page_image` and `PdfWorker.crop` draw page
  images, with the 0–1000 grid mapping in `extracting/rendering.py`.
  `extracting/text_layer.py` normalizes stored text for comparison (NFKC,
  case-folded, only letters, marks and digits, compared as character trigrams).
- **Extending the pipeline.** A new step adds its name to `StepName` and its
  check and issue names to `review.py`, names its agents in `cost.jsonl` (today
  `surveyor`, `extractor`, `judge`, `arbiter`, `joiner`, `outliner`,
  `simplifier`, `translator`, `proposer`, `mapper` and `verifier`, each line
  with the request's `target`), and adds its estimate to `costs/budget.py`, its
  settings under `advanced.<step>`, a pause after it when a later step follows,
  its guide and its generated reference pages (CI fails on stale ones).
  `missing_page_files`' message and `RunResult` name each step that needs the
  document.
- **Tests.** `tests/fixtures/mock_providers.py` is a stand-in Anthropic and
  OpenAI server that routes answers by request text: `Page index <i> (` for a
  page, `Page break between page indexes <i> and` for a break,
  `Chain <unit id> across page indexes` for a chain,
  `Break to decide between page indexes <i> and` for a decision,
  `Outline of the document's headings.` for the outline, `Plain versions, batch`
  and `Translation into <tag>, batch` for batches of texts,
  `Domain schema proposal.` and `Domain schema mapping.` for the domain schema,
  and `The extraction to review:`, `The survey answer to review:` or
  `The answer to review:` for a verifier. The texts that name a neighboring page
  keep "page index" in lower case, so the page route never matches them. A
  break's judge and verifier send the same request, so they take that break's
  answers in turn. Only `irs_form_1040a_1965_scan` has canned answer files, one
  per step under `tests/fixtures/` (`schema_answers/` for the domain schema), so
  step 6 needs answers for the PDFs it tests. Its domain schema answer gives
  `before_first_heading` and `parts` and passes every check. With no canned
  answer, the stand-in proposes a schema holding only `other_text` with every
  section, and the text before the first heading, mapped to it, or a mapping
  that leaves them all out. Content continues across breaks in
  `irs_w9_instructions.pdf` (sentences cross PDF pages 2–3, 4–5 and 6–7) and in
  the CAPS excerpt's tables.
- **Real-run costs.** In 0.2.0's acceptance runs (5 PDFs, 18 pages), the surveys
  and page extraction cost $0.79 and $2.09 on Anthropic without verifiers and
  $1.58 and $3.39 with them, and $1.78 and $3.00 on OpenAI without verifiers and
  $2.03 and $4.16 with them. In 0.3.0, the 120-page GPF math PDF cost $28.34 on
  Anthropic without verifiers ($1.81 survey, $16.79 page extraction, $9.75
  page-break verification). In 0.4.0, the survey, page extraction and page-break
  verification of six PDFs cost $8.80 on Anthropic without verifiers, against
  estimates of $12.62. In step 4's runs of 2026-12-01, every step on the same
  six PDFs cost $9.90 on Anthropic without verifiers, assembly $1.55 of it, and
  in the runs of 2026-12-02 $9.80, assembly $1.53 of it (see **Observations left
  for later**). In step 5's first real runs, on 2026-12-04, before the notes
  gained `before_first_heading` and `parts` and the key and reach checks, a
  domain schema proposal cost $0.14 to $0.46 on five short PDFs and $1.24 to
  $4.59 on PDFs of 59 to 257 pages ($3.60 on CAPS Grade 3), mostly for the
  input. Its verifier pays for the PDF again ($3.45 on CAPS Grade 3).

## KGForEdGlobal sources

KGForEdGlobal (`/Users/tzz/Projects/private/idi/KGForEdGlobal`) is read-only.
Its assembly code is `backend/src/kgfeg/document_ir/` (such as
`stitch_segments.py`) and `backend/src/kgfeg/entries/stitch_document_ir.py`.
Step 4 did not port its stitching of text and tables, since the model joins each
chain, and step 5 ported nothing. KGForEdGlobal's hand-written CAPS config
(`examples/funda_wande/config_english_curriculum.json`, the brief's E16) is a KG
config, not a JSON Schema, and covers CAPS PDF pages 35 to 135. It is an
expected answer for the hierarchy of a CAPS schema, not a parity target.
KGForEdGlobal targets pydantic-ai 1.63.0 and PyMuPDF 1.26.7, so any code ported
from it needs updating for PydanticAI 2.69 or later (output retries are
`Agent(retries={"output": n})`) and PyMuPDF 2.1 or later.

## Pipeline outcomes for step 6

Scoped before the pipeline was split into one cycle per step. Assembly (step 4)
and the domain schema (step 5) are built, and **User decisions** records where
they depart from the outcomes first scoped for them, such as the notes as
`schema_notes.json` rather than `schema_notes.md`, and a user schema to which
the document is still mapped. The KGForEdGlobal compatibility outcome is
dropped: `document.json` is not shaped to KGForEdGlobal, and any adapter comes
later on KGForEdGlobal's side (the user's choice, 2026-11-30).

- Projection (step 6): `domain.json` validates against the schema, `x-verbatim`
  strings match their cited items, cited IDs exist, objects get stable IDs from
  their key paths, arrays follow document order, and conflicting values go on
  the review list. A coverage report lists uncited content items, verbatim
  retries and merge conflicts.
- Each later step extends the cross-cutting outcomes (configuration, CLI and
  library use, cost and spend controls, resume, providers and tests, the review
  list and HTML report, user docs) to its own outputs.

## Constraints and non-goals still in force

- The PDF path is the only required input. Configuration is one optional JSON or
  YAML file with an `advanced:` section, and a normal run resumes. The domain
  schema is JSON Schema data with `x-key` and `x-verbatim`, never Python source.
  pydelity's outputs are not shaped to any one consumer, and consumer-specific
  needs go in the consumer's adapter. Automated tests mock every model call and
  make no network calls to providers. Target maturity is Level 3 (internally
  testable).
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
  at the provider, with no ledger line, and concurrent requests multiply it. An
  assembly request that stops after its streamed answer has started gets a
  ledger line with the usage the stream gave until then, which can be less than
  the provider bills.
- Eight concurrent requests (`concurrent_pages`, `concurrent_breaks`, and
  `concurrent_requests` for assembly and translation) can hit low provider rate
  limits. Lowering them is the remedy.
- Only assembly and the domain schema stream. A later step that raises its
  output limit can stream the same way, through the event stream handler
  `run_agent` passes and `LedgerModel.request_stream`, which step 4's tests
  cover on both providers. Non-streaming requests with a large
  `max_output_tokens` need an explicit request timeout, and Anthropic's SDK
  refuses a non-streamed request it expects to take over about 10 minutes unless
  the timeout is set. The SDKs retry a streamed request only before its answer
  starts, so a stream that drops part way stops the run with `ProviderError`,
  and the next run asks that request again. A connection that hangs with nothing
  sent waits up to `request_timeout_seconds` for each attempt, an hour for
  assembly and the domain schema, and is tried `provider_retries` more times.
- With `max_cost` set, each of assembly's and the domain schema's requests holds
  128,000 output tokens against it until its answer is recorded, $2.56 at Claude
  Opus 5.5's price and four times what it held at the 32,000 limit, and up to
  `concurrent_requests` assembly requests hold theirs at once. A run therefore
  asks or stops sooner during assembly. The expected cost does not change.
- With the default model, assembly's default limit is already its maximum, so
  the advice in the error for used-up output tokens, to raise
  `advanced.assembly.max_output_tokens`, can't help there. For a Claude model
  whose maximum PydanticAI holds below the setting (64,000 for Claude Opus 4.5,
  Sonnet 4.5 and Haiku 4.5), PydanticAI lowers each request's limit, and an
  answer that uses it up stops the run with the error naming the setting's own
  value. Other models get the setting as it is, and a provider that rejects it
  stops the run with `ProviderError`. A PydanticAI release that changes those
  maxima changes which models get which. No real answer near 128,000 tokens has
  been measured, so whether one finishes inside an hour for each wait is
  unknown. CAPS Grade 3's longest answer, the outline's 32,344 output tokens,
  finished well inside it (see **Observations left for later**).
- Two runs in one process can run PyMuPDF on two threads at once (each has its
  own `PdfWorker`, and the report and the probe use `asyncio.to_thread`). It has
  not been seen to fail.
- The cost estimate is a heuristic. Prompt text is counted at 4 characters a
  token, which undercounts non-Latin text, and request bounds price input at the
  plain rate though Anthropic bills cache writes at 1.25 times. Before the
  survey exists, page extraction's estimate uses fixed request sizes that count
  about 100 tokens a request too few for a profile with many labels (12 on GPF
  reading). Those sizes allow text for one neighboring page on each side, so at
  `neighbor_pages` 2 they count up to about 350 characters a request too few,
  and at 0 a few hundred too many. It counts each request's images at the
  setting. Before the verdicts exist, assembly's expected cost counts a quarter
  of a two-page chain at every break, so a document where most breaks carry
  content, such as the W-9 instructions (5 chains in 6 breaks), costs more than
  expected. Before the page files exist, assembly's estimate counts each page's
  stored text for the plain versions, and before `document.json` exists,
  translation's counts each page's stored text, so both run low on a scanned
  PDF. Assembly's expected answer sizes, the 3,000 tokens a page for the PDF in
  the outline request and the size of a plain-version answer, which
  translation's estimate also uses, come from the 2026-12-01 Anthropic runs. A
  decision's answer, a translation's answer and every answer on OpenAI are
  unmeasured. Spend control measures each real request, so `max_cost` still
  holds.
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
  Nothing in code checks what a plain version or a translation says.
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
  more than that figure predicted. 0.4.0's real runs measured about 4,800 input
  tokens a page image. A request at 2 carries up to 5 images, and pydelity
  checks no per-model image limit. Each page is rendered again for every request
  that shows it, up to five times at 2. Smaller neighboring page images, which
  would cut the cost, are not built. The estimate before each run counts every
  image a request carries.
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
- Every chain makes a request, a sentence the verdict already says how to join
  included. A chain across many pages sends one image per page, and a provider
  can reject a long one as too large, which stops the run with `ProviderError`.
  No windowing exists (see **Pushed to later steps**).
- Plain versions cost output tokens for every text, even one that needs no
  change (`null`), and translation's plain versions send the translated text
  again. A text already in the target language is copied as its translation but
  still goes to translation's simplifier for a plain version, though assembly
  made one for the same text, which costs extra on a document mostly in that
  language.
- The outline request carries the PDF as the survey sends it, so a page whose
  content is turned sideways shows sideways there, though its headings' text and
  boxes are given upright. A page with a rotation attribute shows upright only
  if the provider applies the attribute. The user chose this on 2026-11-30 over
  a second upload of an upright copy.
- Assembly applies a verdict as it stands. Page-break verification's known check
  limits (under **Observations left for later**) can let a wrong verdict
  through, and assembly then drops the text it names as a repeat, recorded only
  in `left_out`.
- The chain checks hold a `merge_split_row` answer to the verdict's merged row,
  but a model answer that moves list entries away from a `continue_entry` or
  `new_entry` boundary while keeping the two ends in place still passes. The
  verifier is the guard there.
- A model may leave a figure offered to a chain unlinked. It stays its own unit
  in place.
- Answer files are never removed except by `overwrite`, so `assembly/`,
  `translation/` and `schema/` grow across reruns with changed inputs.
- The domain schema's request carries the whole PDF and the whole evidence pack,
  so a PDF long enough for the two together to pass the model's context window
  stops the run with `ProviderError`, even when the survey, which sends the PDF
  alone, fit. Its verifier pays for the PDF again. The step's estimate can come
  out lower or higher than what it pays: on the first real runs it was about 3%
  to 33% low on documents of 59 to 257 pages and high on short ones. It prices
  the input as plain input where Anthropic bills a cache write, and counts the
  pack at four characters a token and the PDF at 3,000 tokens a page, where the
  runs showed about 2.2 to 2.5 characters and 1,900 to 2,500 tokens. The
  counting was kept on purpose (the user's choice, 2026-12-04); `max_cost` still
  guards each request at its most. The notes' unit and box entries and the new
  checks' retries add to the answer.
- The `reach` check is a floor, not proof that each table or box has an entry of
  its own. An entry at a record type reaches every record type it holds, and an
  entry at a shared `$defs` entry reaches every record type that uses it, so a
  proposal can pass with a broad path above a table that deserves its own entry.
  A key field with an `enum` of numbers passes `printed_keys`, and `enums`
  compares only strings, so a model could still key by numbers it chose. The
  instructions and the verifier are the guard for both.
- No provider holds a proposal to its format. The schema is a free-form JSON
  object, so OpenAI's native output sends `strict: false` for the proposal and
  its verdict, and Anthropic's prompted output holds no answer to a format. A
  long schema with a syntax slip costs a check retry, or stops the run with
  `SchemaError` once the retries run out.
- Telling pydelity's `schema_proposed.json` from the user's edit rests on the
  proposals saved in `schema/`. Deleting `schema/`, or a proposal's answer file
  in it, makes an unedited file count as edited from then on. A file set back by
  hand to an earlier proposal still saved there counts as pydelity's and is
  replaced with the proposal for the current inputs, since it can't be told
  apart from a run stopped after a new proposal was saved, and the user keeps an
  earlier proposal by copying it and setting `schema`. A run killed while it
  writes the verifier's correction of a saved proposal can leave the model's
  schema in the file, which the next run maps as an edit and says so. A broken
  `schema_proposed.json`, whatever broke it, stops every run that includes the
  step at its start until the user fixes or deletes it or uses `overwrite`,
  which redoes every step. An `overwrite` run that fails keeps an edit it was
  asked to replace.
- The `enums` check is a substring test after case folding, so `Term 1` passes
  inside `Term 10`. It guards against invented values only.
- The accepted keywords leave out `title`, `$schema`, `format`, `pattern`,
  `const` and `minItems`, among others, so a user schema with them is refused
  with an error naming each one. Widening the subset is a scope decision.
- No test sends assembly's arbiter or a verifier request to OpenAI, and step 4's
  real runs use Anthropic only. Their output types transform cleanly for
  OpenAI's strict mode and use the same agent factory as the tested requests.
- 0.5.0 can't read a `cost.jsonl` written by 0.4.0, whose lines have no
  `target`, so it raises `OutputError` on a 0.4.0 output folder. Use a new
  folder. Assembly's `PROMPT_VERSION` stayed 1 through step 4's reworks, so a
  folder made with an earlier build of step 4 reuses its saved answers and
  `document.json`, which can hold text a `repeat` text join dropped or code
  whose indentation a join removed. Run such a folder again with `overwrite`. A
  page file holding a figure and written before `description_language` existed
  fails to load, so a run warns `damaged_output`, extracts the page again and
  follows through page-break verification and assembly, and `load_run` raises
  `OutputError` on its folder. Extraction's `PROMPT_VERSION` stayed 1, so a page
  file with no figure is reused. In the same way, a page file holding a figure,
  a verdict file holding a piece, an assembly decision file holding a piece and
  a `document.json` holding such a decision fail to load when written before
  `cell` and `continuing_cells` existed, and are made again. A page file with no
  figure and a verdict file with no piece are reused, so a picture an old answer
  left out of a table stays missing. A folder whose verdicts were made after
  `continuing_cells` existed but before the spanning-cell checks were revised
  (`c5fdd7a`) reuses those verdicts and its chain answers, so a chain whose
  correct answer the old checks rejected stays split. Run such folders again
  with `overwrite`. A folder assembled before a label in a split row could go on
  past another break as one cell (`91d6d0c`) reuses its `document.json`, since
  its fingerprint holds no code version, so such a chain stays split. Removing
  `document.json` and `assembly/` from a copy of the folder makes assembly ask
  every chain again while it reuses the survey, page files and verdicts.
  Removing only `document.json` checks the saved answers again with no request,
  so the chain joins only if its saved answer passes. Raising assembly's output
  limit to 128,000 asks every saved assembly answer again, since
  `max_output_tokens` is among each answer's inputs, while a config file that
  sets the old value keeps it.
- Code can't tell a page table's columns, so assembly's checks of a cell that
  goes on past a break look at rows only. These model errors keep every piece's
  text and pass, and the verifier is the guard: a spanning cell that also takes
  the label above it, or a cell of another column right above or under its
  cells; one that takes the cell beside it in the first row after a break when
  its continuing cell names no later cell; one that takes a cell of another
  column of a split row within its rows in place of the label's cell there; a
  span that ends early below that row when no later cell is named; and a label
  split into two cells at a middle page that gives its column one cell per row,
  or at a split row, such as the first page's label in its own cell of the
  merged row beside a cell that holds the label's other pages. When the earlier
  page gives a label's text over an empty earlier cell, the later page's
  reprinted label can't be a `repeat`, so the label shows twice in the cell. A
  continuing cell whose earlier cell the verdicts leave out other than as the
  `repeat` later cell of a continuing cell at the break before, such as a split
  row's label printed again as a `repeat`, stands on no cell. Its later cell
  joins the text before it by the slot's separator, and the cell that holds it
  is checked as a spanning cell. When the verdicts keep no later cell either,
  the continuing cell is not checked. Page-break verification's `joins` check
  skips the continuing cells of a table item with no rows, which page
  extraction's `content` check already fails, and assembly then skips each one
  that names a missing cell as `verdict_not_applied`.
- A wrong `cell` from the extractor puts a picture in the wrong cell. The
  `content` check catches only a table, row or cell that doesn't exist. A placed
  picture whose page cell the verdicts leave out as a repeat, or that a chain
  answer puts in a list entry, is listed by no cell and stays its own unit. One
  with role `artifact` is listed by its cell while its unit sits in `furniture`,
  unless `keep_page_furniture` is on.
- `images_dropped` counts only images whose shorter side is 18 points or more.
  On the Afrikaans Grade 1 maths guide, the pictures were 19 to 107 points on
  their shorter side and the parts of composite pictures 11 to 15, so a very
  small picture can go unlisted. A picture drawn with vector paths is never
  counted, and nothing notes a left-out picture outside a table. PyMuPDF gives
  an image's whole placement, not the part a clipping path shows, so a cropped
  picture covered by a figure can still be listed, and a large image clipped to
  a small window can be skipped as holding the whole table. The hint never sends
  a page back, so a left-out picture is only listed.
- One run per output folder at a time, which is not detected. On Windows,
  `os.replace` fails while another program holds the target open. Large PDFs
  make large reports and large `document.json` files, which hold a `Text` for
  every table cell.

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
  Since 0.5.0, a run stopped there before assembly also lists `assembly/` and
  `document.json` among the assembly step's outputs in `run.json` and the
  summary, though neither was written, because `runner.py` adds them before
  asking.

From step 4's reviews (limits that rest on a model error, none seen in a real
answer):

- A chain answer reference written with leading zeros, such as
  `p0000-001/r02/c1`, is read as row 2, cell 1, but the verdict's cell joins are
  keyed by `p0000-001/r2/c1`. A merged cell named that way and given a separator
  gets the separator instead of its cell join, such as "inter- national" for
  "international". No text is lost.
- The pause before translation follows a joiner, arbiter or outliner request. A
  verifier turned on later whose correction changes a join does not pause the
  run before translation, which then translates the corrected text.
- The run summary's "reused" count for translation also counts repeats of a text
  sent once in the same run, so a first translation of the CAPS excerpt reports
  "17 reused". No output or cost is affected.

From step 5's reviews, made before its real runs:

- The proposer's and mapper's instructions, and two docstrings, give the example
  pointer `/properties/grades/items`. It names no document type, language or
  writing direction, and step 5's real runs are where a steered property name
  would show.
- `Config.schema` and `AdvancedConfig.schema` hide Pydantic's deprecated
  `BaseModel.schema()`, with one Pydantic warning and one `ty` diagnostic
  suppressed on those two fields. A Pydantic or `ty` release that changes either
  needs the suppression revisited.
- Two code paths run in no test: the estimate's `overwrite` case for saved
  translations with `pause` on, and removing pydelity's `schema_proposed.json`
  when the file is already gone.

From page-break verification's reviews (limits of the checks, none of which
makes a verdict wrong unless the model has already erred):

- `repeats` accepts containment either way and of any length, so a wrongly named
  repeated item passes when its text contains a short text printed on page N,
  such as a page number, or is contained in a longer one, and assembly drops it,
  recorded only in `document.json`'s `left_out`. A verifier doesn't help, since
  the comparison of two verdicts leaves out repeated items.
- `repeats` skips repeated items with no text, such as a table or list named as
  repeated.
- `repeats` matches a `repeat` cell against any cell of the split row on page N,
  so it can pass a wrong `repeat` when another cell of that row has similar
  text, and assembly drops that cell's text, recorded only in `left_out`.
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
  One page in one run does not tie it to the neighboring pages. Since 0.5.0 the
  `images_dropped` hint lists an image inside a table that no figure covers. A
  left-out picture outside any table is still not noted.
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

From 0.4.0's real runs, which the user accepted on 2026-11-30 (its final
review's R9 to R12 and L3):

- The user ran 0.4.0 at `a5882e1` on Anthropic models into
  `pydelity-output/real-0.4.0/`: default settings on the slides, the W-9, the
  CAPS excerpt, the Arabic and the Chinese PDFs and the Japanese gazette;
  `neighbor_pages` 0 on the CAPS excerpt and the slides and 2 on the CAPS
  excerpt, each from a copy of the default run's survey; and the gazette with
  verifiers. Every run completed. Every survey listed page furniture with a
  label of role `artifact` and passed all eight checks on the first attempt, the
  gazette's included, and no run listed `no_matching_label`. So no real run sent
  an answer back for `artifact_label`, and that path rests on mocked tests.
- Review lists without verifiers: slides `text_dropped` 4 (the footer line on
  four slides), W-9 `text_added` 1, Arabic `text_dropped` 12 and `text_added`
  10, gazette `form_fields` 1, `text_dropped` 1 and `text_added` 6, CAPS excerpt
  and Chinese none. The gazette with verifiers had none. Against 0.3.0 with one
  page on each side, the lists were equal (Arabic, CAPS, Chinese) or shorter
  (the slides lost `reading_order` 1, and the W-9's `text_added` fell from 6 to
  1).
- Neighboring pages: on the CAPS excerpt, an extractor request took about 10,400
  input tokens at 0, 15,300 to 20,200 at 1 and 20,200 to 29,900 at 2, by
  distance from the ends, about 4,800 tokens a page image. The CAPS excerpt's
  text was the same at 0, 1 and 2, one table a page as in 0.3.0, so these runs
  don't show the setting's or the label sentence's effect on boxes in two forms.
  The slides at 0 differed from 1 on three slides, only in line breaks and how
  contact lines were grouped.
- Spend against the printed estimate, default runs: slides $3.11 ($5.46), W-9
  $2.16 ($2.44), CAPS excerpt $1.73 ($2.90), Arabic $0.90 ($0.78), Chinese $0.69
  ($0.72), gazette $0.21 ($0.32), $8.80 in all against $12.62. The Arabic
  extraction went over ($0.66 against $0.37, with one retry), as the estimate
  counts too few tokens for non-Latin text. Page extraction on the CAPS excerpt
  cost $0.61, $0.96 and $1.20 at 0, 1 and 2 ($1.08, $1.38 and $1.59 estimated),
  and on the slides $0.97 at 0 and $1.84 at 1 ($1.90 and $2.53). The gazette
  with verifiers cost $0.36 ($0.64). All runs cost $11.94. No `max_cost` was
  set, so spend control was not exercised.
- Page extraction's check retries rose on the slides, from 4 in 0.3.0 to 11 at 1
  and 3 at 0, adding about $0.19 to the default run, and its requests rose on
  the W-9 (6 to 7) and the Arabic and Chinese PDFs (2 to 3). The INFO log does
  not say which checks failed, so the cause is unknown. The kept answers pass
  every check.

From step 4's real runs of 2026-12-01 (its final review's R9), made before a
figure's description had its own language and before assembly's estimate used
measured sizes:

- The user ran step 4 at `18ed378` on Anthropic models into
  `pydelity-output/real-0.5.0/`: default settings with pauses off on the six
  PDFs of 0.4.0's runs (`default/`), verifiers on for the CAPS excerpt and the
  W-9 instructions (`verify/`), and translation on copies of those folders
  (`translate/`): the Arabic and Chinese PDFs into English with the verifier
  off, and the CAPS excerpt and the W-9 instructions into French with verifiers
  on. Every run completed, and every item and list entry is in one unit,
  furniture entry or `left_out` record.
- Joins followed the verdicts. The W-9 form joined a sentence across pages 1–2
  and a list across pages 3–4. The CAPS excerpt (rotation 90 on every page)
  became one table across all eight pages, 7 rows from 16 page rows, with the 7
  repeated titles and header rows and the "PHONICS (contd)" cell in `left_out`.
  The slides, the Arabic and the Chinese PDFs had no chain. With verifiers, the
  W-9 instructions joined 5 chains in 6 breaks. In no run did a break's two
  judgments differ, so no decision ran, and the decision path rests on the
  tests.
- The default runs' outlines held 1 to 28 headings, `section_path_text` agreed
  with `section_path`, and each left out 1 to 3 headings with a fitting reason.
  The CAPS excerpt's verifier run had no heading unit, so no outline request
  ran.
- Plain versions: every text has one. In the default runs, 19 differ from their
  text, all on the W-9 form (footnote marks and asterisks removed), and the
  model answered "no change" for all 46 CAPS texts, the cell with "/f/"
  included. The W-9 instructions' verifier run made 225, none different from its
  text. The prompts leave the choice to the model, and whether this is enough is
  the user's call in acceptance.
- Review lists without verifiers, against 0.4.0's runs with the same extraction
  code: equal for the slides, the Arabic PDF, the gazette and the CAPS excerpt
  (none), the W-9 form's `text_added` rose from 1 to 5, the Chinese PDF's from
  none to 1, and the slides gained `no_matching_label` 1, besides each run's
  `heading_left_out`.
- Translation read sound against the source. Numbers carried over in every text.
  Into French, the verifier rejected three batches of the W-9 instructions for
  real errors (a dropped "beginning", a custodial account called a deposit
  account, and "dealer" given the word for "broker"), and each correction passed
  and was kept. Terms vary between batches: "backup withholding" became "retenue
  de sauvegarde" 25 times and "retenue de réserve" 11 times, and the CAPS grades
  are "grades" in the table and "classes" in the page footers.
- The IRS logo's description, written in Arabic or Chinese, was copied
  untranslated into English, because it took the language of the letters "IRS"
  inside the logo. 0.5.0 gives a description its own language, so it is now
  translated.
- A paragraph that carries on into the next column of the same page stays two
  units (the Chinese PDF's page 2 splits one word across two), since assembly
  joins only across page breaks.
- Page files read the Arabic PDF as right to left with no column order. Whether
  it serves as the two-column right-to-left PDF for acceptance is the user's
  call.
- Spend against the printed estimate, default runs: slides $3.19 ($8.63), W-9
  form $2.51 ($3.98), CAPS excerpt $2.19 ($4.64), Arabic $0.92 ($1.34), Chinese
  $0.84 ($1.19), gazette $0.25 ($0.60), $9.90 in all against $20.38. Assembly
  cost $1.55 against $7.76, with 3 `joiner`, 6 `outliner` and 10 `simplifier`
  requests, each passing every check on the first attempt. 0.5.0's estimate
  gives these runs $1.91 for assembly before the page files exist and $1.43 once
  they and the verdicts exist. With verifiers, the CAPS excerpt cost $3.45
  (about $9.31 estimated) and the W-9 instructions $4.40 (about $9.24).
  Translation cost $0.19 and $0.17 into English (about $0.35 and $0.34) and
  $0.52 and $1.63 into French with verifiers (about $1.15 and $2.34).
- The page files holding a figure (on the slides, the Arabic and Chinese PDFs,
  the gazette and the W-9 instructions) fail to load in 0.5.0, so a run in these
  folders extracts those pages again and assembles again. The CAPS excerpt and
  the W-9 form have no figure. The runs are made again for acceptance.

From step 4's runs of 2026-12-02 (its final review's R22 to R25), made on the
code the final review assessed at `c37fff1`, after a figure's description had
its own language and assembly's estimate used measured sizes, and before the
fixes for cells that go on past a break, joined roles and pictures in table
cells. The user accepted all three sets on 2026-12-02:

- The user ran into `pydelity-output/real-0.5.0b/`: default settings with pauses
  off on the six PDFs (`default/`), verifiers on for the CAPS excerpt and the
  W-9 instructions (`verify/`), and translation on copies of those folders
  (`translate/`): the Arabic and Chinese PDFs into English with the verifier
  off, and the CAPS excerpt and the W-9 instructions into French with it on.
  Every run completed with no error or warning, every assembly answer passed
  every check on the first attempt, and every item, list entry and table row is
  in one place.
- Joins followed the verdicts, as on 2026-12-01: the W-9 form's sentence across
  pages 1–2 and list across pages 3–4, the CAPS excerpt as one table of 7 rows
  across all eight pages, and 5 chains in 6 breaks in the W-9 instructions. No
  break's two judgments differed, so no decision ran on real models.
- In the W-9 instructions, page 1's lead-in ("...(backup withholding), if:") and
  page 2's list of four conditions carry a `continue_entry` verdict. This time
  the chain answer put the lead-in and condition 1 in one text unit and left
  conditions 2 to 4 as their own list. On 2026-12-01 the lead-in became the
  start of list entry 1. The "1." marker is not kept either way, since a unit
  entry takes its first source's marker and a text item has none. The answer
  passes `verdict_joins`, and the user accepted it.
- Plain versions: 20 differ from their text on the W-9 form and none on the
  other default runs. In the CAPS excerpt's verifier run, 17 cells differ only
  by their "•" bullets removed. "/f/" stays in every CAPS plain version.
- The IRS logo's descriptions carry `ar` and `zh-Hans` with item language `en`,
  and translation into English now translates them. `verified` is `true` in both
  `verify/` runs and `false` in every `default/` run.
- Review lists match 2026-12-01's apart from model variation (one more or fewer
  `text_added`, fewer `heading_left_out` and `no_matching_label`).
- Translation: every text has a translation and its plain version. The verifier
  corrected three French batches, one on "(homophones)" in the CAPS excerpt and
  two on "registered at all times during the tax year" in the W-9 instructions,
  and "backup withholding" is "retenue de sauvegarde" all 37 times. No plain
  version of a translation differs from its translation.
- Spend against the estimate: the default runs cost $9.80 against $14.50
  estimated at the start ($12.19 once the surveys exist), assembly $1.53 against
  $1.91 expected (slides $0.25 against $0.71, CAPS excerpt $0.47 against $0.42,
  W-9 form $0.50 against $0.41). The verifier runs cost $8.46 against $12.94,
  assembly $2.27 against $1.88. Translation cost $0.64 against about $0.93 for
  the CAPS excerpt and $1.54 against $1.90 for the W-9 instructions into French,
  and $0.19 and $0.18 against $0.25 and $0.24 for the Arabic and Chinese PDFs
  into English.

From step 4's extra runs of 2026-12-02, on the imnci PDF, the Global Proficiency
Frameworks for Mathematics and for Reading (`data/gpf_math.pdf`, 183 pages, and
`data/gpf_reading.pdf`, 194 pages), the CAPS English Home Language Grade 3 guide
(`data/caps_english_hl_grade_3_fs.pdf`) and the Afrikaans Grade 1 maths guide
(`data/afrikaans_math_grade_1_term_1.pdf`, 257 pages). They found three faults,
which 0.5.0 fixes (see **User decisions**). Reruns of the pages concerned with
the fixes are read in step 4's final review:

- Cells that span rows across a break. GPF math hit it at 2 of its 35 split
  rows, both in Table 3. At PDF pages 21–22 the model cut the N5 and N5.1 spans
  from three rows to two and left "relative magnitude", the end of N5.1's text,
  in a cell of its own, so N5.1.3 lost N5 and N5.1. At pages 22–23 the verdict
  merged the separate rows M1.2.2 and M1.2.3 into one cell with one set of grade
  marks, and M1.2.3 to M1.2.9 lost M1 and M1.2. GPF reading hit it at 5 of its
  56 split rows, each a real split row beside spanning cells that go on empty,
  and the model ended 12 spans at the break, such as at pages 19–20, where
  R1.3.2 and R1.3.3 lost R1 and R1.3. No text was lost. The verdicts could only
  merge whole rows, and assembly's check allowed one row with cells from both
  pages.
- A joined table's role. On the Afrikaans guide, the "Kontrolelys • Checklist"
  box on PDF page 10 and the table that carries it on to page 11 became one
  table with role `heading`, from its first piece, a heading item. The outline
  made it a node, so the 14 units under it had "heading", its label, as the last
  `section_path_text` entry. CAPS Grade 3 had one more at PDF pages 89–90, which
  the outline left out.
- Pictures inside table cells. On the Afrikaans guide, page extraction left out
  all 7 pictures in the support materials table on PDF page 8 (its English
  version on page 9 kept them), all 19 in the manipulatives checklist on page
  11, and the row of resource pictures in the week 10 table on page 212, which
  came out as one empty cell. Only the QR card's printed text on page 8 was
  flagged, by `text_dropped`. The pictures on those pages are placed images 19
  to 107 points on their shorter side, and the parts of composite pictures 11 to
  15 points. GPF math pages 21–23 and CAPS Grade 3 pages 89–90 place no image.

From step 4's reruns of 2026-12-03 (its final review's R35 to R38), made with
`overwrite` and pauses off into the same `extra/` folders on the code with those
fixes. They cost $49.55 (GPF math), $48.13 (GPF reading), $60.52 (Afrikaans) and
$37.27 (CAPS Grade 3):

- GPF math, GPF reading and the Afrikaans guide show the fixes, and the user
  accepted their pages on 2026-12-03. Each of GPF math's 70 and GPF reading's 20
  cells that go on past a break is one cell whose rows cover the first row after
  the break, and none of their joined tables has role `heading`. At GPF math PDF
  pages 21–22, the verdict reads page 22's top strip, which holds only "relative
  magnitude", as a new row and not as the rest of N5.1.3's row, so the table
  holds one empty row inside the N5 and N5.1 spans. Nothing is lost, and the
  user accepted it as it is. On the Afrikaans guide, 88 pictures on 26 pages sit
  in their table cells, and `images_dropped` lists none.
- No real run shows the joined-role fix. Afrikaans PDF pages 10–11 and CAPS
  Grade 3 PDF pages 89–90 joined nothing this time, so the fix rests on the
  tests.
- CAPS Grade 3's overview table at PDF pages 28–35 stayed eight tables, with a
  `chain_split` issue. Its row split at PDF pages 31–32 holds the label READING
  AND VIEWING, which goes on past the break at pages 32–33, and assembly's check
  rejected every answer for that shape. 0.5.0 fixes it, so such a label is one
  cell over all its pages (see **User decisions**).
- An `overwrite` run still warns `damaged_output` for each saved file that an
  earlier build wrote and that no longer loads, 323 on GPF math, since saved
  files are loaded before `overwrite` is checked. The run makes each file again,
  as the warning says.

From the CAPS Grade 3 rerun of 2026-12-03 on the code that keeps a label in a
split row as one cell (step 4's final review, R46 to R48), into the copy
`real-0.5.0b/extra/caps_english_hl_grade_3_split_rows/`:

- The PDF had been saved again by macOS that day, so the run warned
  `other_pdf_in_folder` and made every step again. It cost $37.08 (survey $1.81,
  extraction $19.08, page breaks $11.08, assembly $5.11) and stopped with
  `AssemblyError`, because the outline used all 32,000 output tokens. No
  `document.json` was written, and the chain and plain-version answers stayed in
  `assembly/`.
- Its 17 chains each joined and passed every check on the first attempt. The
  overview table at PDF pages 28–35 is one table on a real model, with READING
  AND VIEWING one cell holding its text from PDF pages 31 to 33, beside the
  merged row of PDF pages 31–32. PDF pages 89–90 joined nothing again.
- The outline's answer lists each heading unit as a node or as left out with a
  reason, so its size follows the number of heading units, about 780 on CAPS
  Grade 3 (62 nodes and 719 left out in the earlier 2026-12-03 rerun). Outline
  output tokens in the real runs: CAPS Grade 3 26,331, 29,302 and 32,000 (cut
  off), the Afrikaans guide 21,482 and 12,261, imnci 18,537, GPF reading 4,884
  and 6,034, GPF math 2,455 and 2,267, and every PDF of 16 pages or fewer under
  1,900. The design had sized the outline only on PDFs of 16 pages or fewer.
  0.5.0 raises assembly's limit to 128,000 (see **User decisions**).

From the CAPS Grade 3 run of 2026-12-03 with the 128,000 limit (step 4's final
review, R57 to R60), into `real-0.5.0b/extra/caps_english_hl_grade_3_128k/`, a
copy of the folder above:

- The run used the default settings with pauses off and completed with no error
  or warning. It reused the survey, the 142 page files and the 141 verdicts.
  Assembly made 36 requests for $5.14 in 4 minutes 18 seconds and wrote
  `document.json` with 1,680 units.
- The outline used 32,344 output tokens, over the old 32,000 limit and about a
  quarter of the new one, with 396,023 input tokens ($2.63). The 18 chain
  requests used at most 2,774 output tokens and the 17 plain-version batches at
  most 2,357. No answer used up its output tokens or timed out.
- The overview table at PDF pages 28–35 is one table unit, with READING AND
  VIEWING one cell holding its text from PDF pages 31 to 33, beside the merged
  row of PDF pages 31–32. Its chain passed every check on the second attempt,
  and every other answer on the first. PDF pages 89–90 joined nothing and gave
  no outline node. The outline has 78 nodes and leaves out 843 heading units
  with a reason.
- The user accepted PDF pages 28–35 and 89–90 on 2026-12-03, which completed
  CAPS Grade 3's acceptance for step 4.

## Loose ends

- After the merge, check that release-please opens the 0.6.0 release pull
  request (tag `v0.6.0`) from the `0.5.1` manifest, and that merging it
  publishes 0.6.0 to PyPI and the docs site. The squash-merge title must be a
  `feat:` Conventional Commit, not marked breaking, for release-please to
  propose 0.6.0.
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

- **A pause after the domain schema (projection, step 6).** With projection
  after it, a run that wrote a new proposal or mapping should stop before
  projection, so the user can check or edit the schema before paying to fill it,
  under the one `pause` setting. Step 5 left it out, with the brief's
  `--review-schema` option, since nothing followed the domain schema (the user's
  choice, 2026-12-03). The estimate's rule for leaving out a step the run will
  pause before needs the same case.
- **Sending the domain schema to a provider as an output schema (projection,
  step 6).** The saved schema keeps its `x-` annotations and has no citation
  fields. Projection strips or keeps the annotations, adds citation fields, and
  rewrites the schema for OpenAI's strict mode (every property required,
  `additionalProperties: false` everywhere, so `"x-key": "position"` goes with
  the other annotations). Anthropic's native structured output accepts no
  recursive schema and no `anyOf` beside `type`, both of which the accepted
  subset allows, and pydelity uses prompted output on Anthropic today.
- **Reading the notes and the position form (projection, step 6).** Projection
  places each unit by the notes' rule (the most specific entry wins), and keys
  the items of an array whose `x-key` is `"position"` by the places in
  `document.json` it cites, such as a table's unit ID and row or a list's unit
  ID and entry. Step 5 only records the entries and the key form (the user's
  choices, 2026-12-04).
- **Per-step settings (projection).** As every step from page extraction to the
  domain schema has:
  - a pause after the step when it wrote new output and a later step follows, so
    the user can check it before paying for the next, under the one `pause`
    setting (`--no-pause`/`-np` turns every pause off)
  - an optional `advanced.<step>.model`, else the global `model`, else the
    step's own default constant in `providers/profiles.py`
    (`anthropic:claude-opus-5-5`), with `advanced.<step>.effort` defaulting to
    `high`
  - a verifier, off by default, turned on by `verify` (`--verify`/`-vf`) or by
    `advanced.<step>.verify` (`null` follows `verify`, no CLI option), with a
    `Config.verify_<step>` property, and an estimate that prices the verifier
    only when it runs
  - `advanced.<step>.instructions`, from the config file or Python with no CLI
    option, sent only to that step's models
- **Content that continues between pages that do not follow each other (after
  assembly, not yet scheduled).** Text that jumps to a later page, or a table
  interrupted by a full-page figure, gets no verdict, since breaks are judged
  only between consecutive pages. A unit around a blank page, or one with only
  page furniture, is the same case: the verdicts on both sides are `no_content`,
  and assembly leaves the unit split (the user's choice, 2026-11-30).
- **An evidence pack longer than one request (domain schema, not yet
  scheduled).** The pack holds the whole document beside the whole PDF, with no
  token budget, sampling or splitting (the user's choice, 2026-12-03). A PDF
  whose request passes the model's context window stops the run with
  `ProviderError`. Sampling, splitting or sending the PDF in parts would avoid
  that.
- **The `--schema` help text (domain schema, not yet scheduled).** The help for
  `--schema` in `cli.py` says pydelity maps the document's outline to the user's
  schema. The mapping now also places the text before the first heading and the
  units and boxes that go somewhere else, so the help could say "maps the
  document to it", as the `schema` setting's docstring does.
- **Joining very long chains in windows (assembly, not yet scheduled).** A chain
  request sends one image per page, so a chain across many pages can be too
  large for the provider and stop the run. Joining it in overlapping windows
  would avoid that.
- **An outline longer than one answer (assembly, not yet scheduled).** The
  outline's answer grows with the number of heading units, and one answer of the
  default model holds at most 128,000 output tokens. A PDF whose outline needs
  more stops the run with `AssemblyError`. Splitting the outline across requests
  would avoid that. Step 4's scope left it out.
- **Translation and its plain version in one request (translation, not yet
  scheduled).** Translation's plain-version requests send the translated text
  again. Asking for both in one request would save that input, and so would
  reusing assembly's plain version for a text already in the target language.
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
