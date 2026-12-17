# pydelity: decisions and backlog

This file holds the rules and decisions the user set that still apply, the work
moved to later cycles, and the next cycle's work: issue 15 and Gemini models. It
replaces `artifacts/design_brief.md`, `artifacts/next_cycle_inputs.md` and
`artifacts/issues_to_fix.md`, which are in git history at `5a484b5` (the 0.8.0
cycle's sign-off) for anyone who needs the evidence behind an entry.

Add to **Postponed work** whenever work moves out of a cycle.

## Rules and decisions

A rule marked as a design choice was an Architect's rather than the user's, and
a later Architect may revisit it.

### Domain schema

The user's choices of 2026-12-03 to 2026-12-05, the later ones after the first
real runs:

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
  (`advanced.schema.verify`).
- A proposal is reused while the evidence pack, the PDF, the step's model,
  settings, instructions and prompt version are unchanged, and a mapping also
  while the schema is (a design choice). New translations or plain versions
  reuse it. A user schema is in no earlier step's fingerprint and seeds no
  page-profile label.
- A default run goes through every step. `document_only`
  (`--document-only`/`-do`) ends a run once `document.json` is written, and
  translated when `translate_to` is set. `propose_schema` and `apropose_schema`
  ignore it.
- With `pause` on, a run stops before the domain schema when assembly asked for
  a decision, a chain or the outline, or translation made new translations, and
  before projection when the domain schema asked for a new proposal or mapping.
- The step's requests stream, with `max_output_tokens` 128,000 and
  `request_timeout_seconds` 3,600 by default, as assembly's do (design choices).
- The saved schema holds no citation fields.
- The estimate's counting was kept on purpose (2026-12-04). It prices the input
  as plain input where Anthropic bills a cache write, and counts the pack at
  four characters a token and the PDF at 3,000 tokens a page, where the first
  real runs showed about 2.2 to 2.5 characters and 1,900 to 2,500 tokens.
  `max_cost` still guards each request at its most.
- Release 0.6.0. Names the user approved: the step noun `schema`, the settings
  `schema` and `document_only`, `schema_proposed.json`, `schema_notes.json` and
  the folder `schema/`, `propose_schema`/`apropose_schema`,
  `Config.schema_model` and `Config.verify_schema`, the agents `proposer`,
  `mapper` and `verifier` in `cost.jsonl`, and `SchemaError`.

### Assembly and translation

The user's choices from 2026-11-29 to 2026-12-03:

- The model decides how the document fits together, and code keeps the books.
  Code gathers each request's inputs, follows the verdicts' links into chains,
  copies what needs no decision, checks each answer against the page files and
  verdicts, and records where each piece came from. It decides nothing about how
  text, lists, tables or headings fit together, or what a plain version says.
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
  rather than as an upright copy. Contents pages and bookmarks are hints. A page
  whose content is turned sideways therefore shows sideways in that request,
  though its headings' text and boxes are given upright (the user chose this on
  2026-11-30 over a second upload of an upright copy).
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
  answer (design choices). The survey, page extraction and translation, their
  verifiers included, have the same limits as assembly: 128,000 output tokens,
  streamed requests and a 3,600-second wait by default (2026-12-16). On IMNCI,
  Gemini at effort `high` passed 32,000 tokens on a translation batch and came
  close on a page, most of it thinking. Page-break verification keeps 32,000
  tokens and 600 seconds and does not stream, since each request judges one
  break.
- A table cell that spans rows can go on past a page break while the rows beside
  it end there, such as a construct label in a curriculum table (2026-12-02). A
  verdict's `append_rows` or `merge_split_row` piece names each such cell in
  `continuing_cells`, with the cell under it on the later page and how their
  texts join, and assembly keeps it as one cell whose `row_span` covers its rows
  on every page.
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
- pydelity is for general PDF use. `document.json` has no KGForEdGlobal fields,
  segment IDs or written mapping, and any adapter comes later on KGForEdGlobal's
  side.
- Release 0.5.0. Names the user approved include the step nouns `assembly` and
  `translation`, `document.json`, `assemble`/`aassemble`,
  `translate`/`atranslate`, `advanced.assembly.keep_page_furniture`,
  `translate_to` and `plain_text`.

### The cost estimate

The user's choices of 2026-12-03:

- The estimate before a run shows no maximum cost. 0.5.0's maximum assumed every
  check retry with the longest answer allowed, so it sat far above what runs
  spend. The user found it too inaccurate and more likely to give users sticker
  shock than to help. Each step's line gives the expected cost ("about $X") and
  the request count, and `CostEstimate` and `StepEstimate` have no `max_usd`. No
  other figure takes its place.
- The request count stays: `requests_max`, "up to N requests" in a priced step's
  line, and "at most N requests" for a model with no known price.
- The `max_cost` spend limit stays. The check before the run adds the expected
  cost to the folder's spend, and the check before each model request holds that
  request's highest possible cost, its input plus `max_output_tokens` of output.

### Projection and long documents

The user's choices from 2026-12-07 to 2026-12-10, built in 0.7.0:

- A value that copies part of a text, such as a key taken from a longer heading,
  gets no plain version or translation (2026-12-07). `domain.json` gives a
  copied text's plain version and translation only when the value copies the
  whole text.
- A run finishes when a whole-PDF request passes the model's context window
  (2026-12-08): the survey reads the PDF in page ranges and combines the
  answers, and the outline and the domain schema send text in place of PDF
  pages.
- A chain across many pages is joined in overlapping windows of pages and their
  answers combined, keeping every page image (2026-12-08).
- Projection fills the schema from the root in one window per top-level section
  (2026-12-10).

### Fixes from real runs

The user's choices for 0.8.0, from 2026-12-13 to 2026-12-15:

- The model has the final say after a check retry. When a check sends an answer
  back and the model gives the same decision again, its answer is kept, because
  the model sees the document and code cannot foresee every layout. This holds
  in every step that checks answers, even with `check_retries` left. A strict
  failure, one no page could make right (a ref to an item the answer lacks, a
  box outside the page, a value that is not a number), still goes back until
  `check_retries` runs out. Each review issue on a kept answer says whether the
  model kept it or retries ran out. There is no setting that turns this off or
  changes which failures are strict.
- Page extraction sends a page's stored lines as a spelling guide when the
  survey rates its stored text `good` (`advanced.extraction.spelling_guide`, on
  by default). The image decides content, order, layout and how many symbols
  there are; a word, number or symbol the image shows uses the stored
  characters; and stored text not visible on the page is never copied. Pages
  rated `none` or `garbled`, and every page with the setting off, get no guide.
- Every page's rules say to write every symbol the image shows with the
  character the image shows, such as a check box, arrow, pointer or star drawn
  as a graphic, while drawn lines and rules are still ignored. A field's prompt
  keeps the symbols printed with it.
- Notation keeps its own characters: Unicode superscripts and subscripts,
  symbols such as × and ≤ rather than look-alike letters, a formula item for
  inline notation with no Unicode form, and ruby as a reading in parentheses
  after its word.
- A caption's `caption_of` is a list of refs, so one caption can label a table
  or figure printed in parts.
- A table row gives one cell per column, left to right. An empty cell is null, a
  cell covered by a spanning cell repeats its text, and a row whose only cell
  spans the whole table stays one cell. The schema and projection prompts state
  the same rule.
- Wherever a record gives a text one field per language, it also gives a field
  for the whole text as printed, for text whose languages cannot each be copied
  as one unbroken stretch. The rule covers headings, titles and labels as well
  as table cells and figures.
- Two languages share one record only when both are printed inside one top-level
  section.
- A proposal may leave out only a section that prints nothing worth keeping
  beyond its heading, or one the instructions ask to leave out, and each
  left-out section is a review issue before projection is paid for.
- A form field's printed prompt is content, kept next to its value. A section
  that mixes paragraphs, lists and tables keeps them in one array of blocks.
- On OpenAI, projection's projector and verifier ask for native structured
  output that is not strict, as the domain schema step does.
- Settled before this cycle and not to reopen: tables and figures stay under the
  heading before them in reading order, and whether the document title heads the
  whole outline varies by run, with both outlines fine.
- Release 0.8.0, a `feat:` that is not marked breaking.

### Acceptance and reviews

- Each step was accepted on the user's review of real runs on PDFs of their
  choice, covering two-column right-to-left, Chinese or Japanese, a tax or
  fillable form, a slide deck or image-heavy PDF, and CAPS. Cost is reported
  with no pass/fail target, and there is no parity target with KGForEdGlobal.
  The survey and page extraction were accepted on Anthropic and OpenAI runs, and
  the later steps on Anthropic runs only, with mocked tests showing that every
  request works with OpenAI. Ask the user which providers a new cycle's runs
  use.
- For 0.8.0, acceptance needed no request to a provider: tests mock every model
  call, and after implementation review the user ran each issue's check on the
  real PDFs and looked for regressions. Those runs were not acceptance
  conditions.
- Reviews raise only major issues: on input the release targets, a finding must
  make the delivered output wrong, lose money, fail a run, or break a function
  the acceptance review relies on. Smaller problems are recorded as limitations.
  The reviews from page extraction to the domain schema kept this bar (confirmed
  for the domain schema on 2026-12-03). Ask the user whether a new cycle's
  reviews keep it.

### Design rules

- Document-type agnostic: no core logic, prompt, output field or default may
  assume a document type, a language or a writing direction, and there is no
  hand-written per-document config, domain Pydantic class or language-specific
  word list or pattern. Document-specific knowledge comes only from the survey's
  profile and each step's instructions. A PDF-specific workaround found in a
  real run is evidence, not the fix.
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
    `check_retries`, under the final-say rule in **Fixes from real runs**, and a
    final answer still failing one is kept and listed while the run goes on. The
    survey's `artifact_label` check (C8), which needs a label with role
    `artifact` when the answer lists page furniture, is a check like C1–C7,
    though it guards page extraction (the user's choice, 2026-11-30).

  A run stops only on an unusable answer (none in the answer format within the
  retries, a refusal, or output tokens used up) or a provider error after the
  provider retries. Stored text can be wrong (broken Arabic letter forms,
  ligatures, private-use characters), so it is evidence, never the answer. Page
  extraction sends stored text only as the spelling guide on pages rated `good`,
  plus each page's repeated lines and form field values, and its verifier's
  request quotes the stored lines a text difference is about.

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
  deprecation warnings, migrations, fallbacks or defaults kept for old files. A
  changed field, setting or output replaces the old form outright, and output
  folders from an earlier release may stop loading. `PROBE_VERSION`, each
  `PROMPT_VERSION` and every output `schema_version` stay at their first value
  (1, or `"1.0"` for `document.json` and `schema_notes.json`) even when prompts,
  measurement rules or output fields change, and their code comments stay as
  they are, so real runs after such a change use new output folders or
  `--overwrite`. When to raise them, and when to start keeping backwards
  compatibility, is open, likely once pydelity has public users.
- `advanced.extraction.neighbor_pages` sets how many pages before and after its
  own page each page extraction request shows: a whole number from 0 to 2,
  default 1, one number for both sides, with 0 turning the neighboring pages
  off, set from Python or the config file with no CLI option (the user's
  choices, 2026-11-30). Each page file records it in
  `inputs.context.neighbor_pages`, which is in the page's fingerprint.

### Names and interface

- Names of settings, CLI options, fields, hints, review issues, files and
  folders are the user's to approve before the build step that creates them.
  Each step gets one folder under `src/pydelity/` named with an "-ing" word.
  Inside it, `agents.py`, `llm.py`, `prompts.py`, `validators.py` and
  `schemas.py` sit beside the step's own module. Outputs, logs and estimates
  name a step with a noun (`survey`, `extraction`, `page_breaks`, `assembly`,
  `translation`, `schema`, `projection`).
- Every CLI option has a short form, and there is no `--quiet`.
- Shipped code, config, docstrings and docs never mention the development
  process: no dates, DEV or AC IDs, cycles, STANDARDS roles, KGForEdGlobal, or
  numbered steps such as "step 4". Name the step instead ("assembly", "later
  steps").

### Platform, release and repo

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

### Working with the user

- Developer works `STEPWISE` unless the user asks for `AUTONOMOUS`, as they did
  late in 0.8.0's cycle. Stepwise, before each build step it lists the files and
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

### Constraints and non-goals still in force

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

## Postponed work

Each item names the step that would pick it up. None is scheduled.

### From earlier cycles

- **Content that continues between pages that do not follow each other
  (assembly).** Text that jumps to a later page, or a table interrupted by a
  full-page figure, gets no verdict, since breaks are judged only between
  consecutive pages. A unit around a blank page, or one with only page
  furniture, is the same case: the verdicts on both sides are `no_content`, and
  assembly leaves the unit split (the user's choice, 2026-11-30).
- **A document whose text is longer than one request (assembly's outline and the
  domain schema).** A document whose text alone passes the model's context
  window still stops the run. Page ranges for the outline and the domain schema,
  with their answers combined into one heading tree or one schema, would avoid
  that and keep every page as a PDF page.
- **The `--schema` help text (domain schema).** The help for `--schema` in
  `cli.py` says pydelity maps the document's outline to the user's schema. The
  mapping also places the text before the first heading and the units and boxes
  that go somewhere else, so the help could say "maps the document to it", as
  the `schema` setting's docstring does.
- **An outline longer than one answer (assembly).** The outline's answer grows
  with the number of heading units, and one answer of the default model holds at
  most 128,000 output tokens. A PDF whose outline needs more stops the run with
  `AssemblyError`. Splitting the outline across requests would avoid that.
- **Translation and its plain version in one request (translation).**
  Translation's plain-version requests send the translated text again. Asking
  for both in one request would save that input, and so would reusing assembly's
  plain version for a text already in the target language.
- **Structure tags as evidence (page-break verification).** Tags exist on some
  PDFs only, `pdf_facts.json`'s structure summary holds counts and flags but no
  tags, and nothing links tags to page extraction's items yet. `_walk_structure`
  in `surveying/probe.py` is a starting point for that probe work.
- **Snapping boxes to measured text (page extraction).** A few boxes sit off
  their text, such as a Chinese footer's box about 7 pt below its line and a
  vertical Japanese line's about 9 pt to its left. Moving a box onto the text
  layer's words for the item could tighten them on pages with a good text layer.
  Issue 19's boxes on vertical text are the same case.
- **Judging each page's stored text (page extraction).** The text hints skip a
  page with no text layer, a garbled one, and one where fewer than half of the
  answer's trigrams are in the text layer. Pages whose stored text is wrong in
  part still list differences the model is right about, such as 22–23 issues for
  the two Arabic test pages and 6–7 for the Japanese gazette without verifiers
  in the 2026-11-22 runs. Comparing the stored text with the model's reading
  first, and skipping the hints when it is wrong, would cut that noise.
- **Two box rules for the page prompt (page extraction).** The prompt has no
  rule for a paragraph that continues at the top of the next column (two Chinese
  items' text held the continuation while their boxes covered only the first
  column), and does not say whether a field's box includes its printed label
  (OpenAI's W-9 boxes covered only the input area, Anthropic's took in the
  label). The user accepted both for 0.2.0.
- **A stage that fixes review issues after each step.** A model reads the step's
  review list, decides which issues are worth fixing, and fixes them. Its guards
  would check each fix again, keep the original when the fix is worse, record
  each decision, send the fix to the step that owns the output, and run the
  later steps again.
- **Filled-down views of grouped tables (a later step or an adapter).** Where a
  row label such as "PHONICS" covers the blank cells below it, a copy of the
  table with the label repeated into each row lets a program read each row on
  its own. Assembly leaves it out (the user's choice, 2026-11-30): only a
  consumer that reads a table one row at a time needs it, and the domain schema
  and projection send the model whole boxes or sections. Whoever picks it up has
  the model decide the grouping.
- **Sharing page images between chains in the prompt cache (assembly).** Each
  chain request starts with text about the chain, so chains on the same pages
  share no cached prefix, and each one pays Anthropic's cache write (1.25× the
  input price) for the same images. Sending the page images first with only
  page-level text, then a cache point, then the chain's items and the verdicts'
  text, lets the other chains on those pages read the images from the cache
  (0.05× on Opus 5.5). The first chain of each page set has to go before the
  others, since a cache entry can be read only once the response that writes it
  starts. For three chains on two pages on Opus 5.5, the images cost about $0.05
  instead of $0.14. Limits:

  - Chains on overlapping but different page sets share nothing.
  - A page set with several chains takes two rounds of requests instead of one.
  - The item lists no longer sit right before their images, so answers need a
    real-model check.

  Measure how often chains share a page set on real documents before taking it
  up. The user chose on 2026-11-30 to leave it for later. A related point: the
  cache point at the end of each chain request charges the write on every first
  answer. On Opus 5.5 that pays off only when chains average about one retry for
  every four.

- **Plain versions and translations of part of a text (projection or
  translation).** A value that copies part of a text gets neither (the user's
  choice, 2026-12-07). Giving those parts their own would need model requests.
- **What the record-window test runs showed outside projection.** Filling the
  schema in one window per top-level section left these four as they were, since
  none comes from projection's windows:
  - The Pulaar guide's lesson on PDF page 47 has no printed session title.
  - CAPS repeats its page headers, and page extraction marks them as headings.
  - The Wolof schema requires `planning_heading`.
  - gpf_reading's "Contributors" and "ACRONYMS" headings have no field in the
    schema.

### From 0.8.0's issues

The 0.8.0 cycle fixed issues 1–14 and 16–28 and left these parts out.

- **A hint for near-miss words (page extraction, issue 2).** Flag words that
  differ from the text layer by one or two letters. The text hints' tolerance
  lets one changed word in a long line through.
- **Dropping a stored character drawn twice (page extraction, issue 3).** Before
  the text layer is sent or compared, drop a character whose box sits inside the
  box of the same character just before it. GPF math's text layer stores each
  circle twice, as two copies of U+1F53E about 8 points apart (page index 53, x
  = 225.4 and 233.1). The spelling guide's rule that the image decides how many
  symbols there are covers it today.
- **Sending windows back after the merge (projection, issue 6).** After the
  merge, send each window holding an invalid record back with the validation
  failures, as a retry. 0.8.0 applies `required` in the `shape` check instead,
  to a record whose citations all lie in the window's own units.
- **A field for subheadings inside bulleted cells (domain schema, issue 7).**
  Unbulleted subheadings inside bulleted table cells, such as "Emergent Reading
  Skills" in the CAPS English skills overview, land among the skills as plain
  strings. The schema has no field for them.
- **A projection check for row width (projection, issue 11).** A record that
  cites one table row and fills an array from its cells gives one item per
  column, with spans spread out. 0.8.0 states the rule in the schema and
  projection prompts only.
- **Survey region edges (survey, issue 19).** The mobayes survey's region for
  the appendix table of contents on page index 14 ran from y 293 to 586, while
  the contents run from y 139 to 592. `check_regions` tests only that a box is
  on the page. Only the report reads survey regions, so no later step is
  affected. 0.8.0's survey prompt asks for a box that holds all of a region's
  content, from its heading to its last line, and no check tests the edges.
- **Continuation notes and printed page numbers (survey and page breaks, issue
  21).** Nothing checks that the survey's continuation notes cover every break
  where text carries on; the mobayes survey left out the breaks from index 4 to
  5 and from 23 to 24. Page-break reasons also name printed pages, such as the
  W-9's "on page 1" and mobayes's "page 1 ends … page 2" for the break from
  index 0 to 1.
- **Several quotes for one field per language (projection, issue 25).** Let a
  field per language take several quotes from one place, joined in printed
  order. This changes projection and the verbatim check, not only the prompt.
  0.8.0 adds a whole-text field instead.
- **A check of a value's language against its field (projection, issue 25).**
  Nothing checks that a value in an Afrikaans field is Afrikaans. In the first
  run, 65 figures put the whole text, English included, in `text_af`.
- **A heading that prints two languages on one line (domain schema and
  projection, issue 25).** The Afrikaans guide's heading "Skriftelike
  assessering • Written assessment" (odd page indexes 243 to 253) was copied
  nowhere, and it is unclear whether the whole-text rule's gap was the cause. No
  rule aims at it beyond the wider whole-text rule.
- **Prompted output for projection on every provider (projection, issue 27).**
  Ask for the projector's and the verifier's answers as prompted output on every
  provider, as Anthropic already does. 0.8.0 sends OpenAI's native output with
  `strict: false` instead.
- **Providers that take the answer schema natively (projection, issue 27).**
  Only Anthropic and OpenAI are checked. Any provider added later that takes the
  schema natively, such as Gemini in the next cycle, needs the same check that
  projection's free-form `WindowAnswer.value` is accepted.

### From issue 15's scoping

- **Styles and fills in the HTML report (report).** Page items, units, table
  cells and boxes in the report could show bold, italic, underline,
  strikethrough, text color and fills. The user left it out of the cycle that
  adds styles (2026-12-15), so the report shows plain text while the page files,
  `document.json` and `domain.json` hold the styles.

## Next cycle

### Issue 15: extraction keeps no formatting, so meaning carried by color or bold is lost

- **Seen:** IMNCI's classification charts color each row by urgency: pink for
  urgent referral, yellow for specific treatment, green for home care. The fills
  are drawn on page indexes 5–13 and 24–37. Twelve chart pages, such as page
  files 0005–0009, print "(Urgent pre-referral treatments are in bold print)",
  and page index 7 prints "Give first dose IM Ampicillin and Gentamicin" and
  "URGENTLY to hospital" in bold. `domain.json` keeps the note but neither the
  colors nor the bold.
- **Scope:** every test PDF's text layer has bold text except the 1965 scan, the
  Japanese gazette and the Chinese Pub 1. Italics are common in GPF math (3,273
  spans), Pulaar (4,302), GPF reading (1,077) and CAPS English (822). Whether
  the style carries meaning in those PDFs has not been checked.
- **Cause:** no step records style. The extraction prompt has no rule for bold,
  italic, underline or color (`extracting/prompts.py`), and items, entries and
  cells have no field for them (`extracting/schemas.py`). Projection works from
  text only, so a schema cannot ask for them either.
- **Fix (needs a design decision):**
  - What to keep: bold, italic, underline and strikethrough, text color, and the
    fill color of table cells and boxes.
  - How to hold it: style runs with offsets into the text, not Markdown marks,
    since the PDFs print literal asterisks, such as IMNCI's footnote marks and
    Afrikaans math's "EAT\*".
  - Where it comes from: on a born-digital page, the text layer gives each
    span's font flags and color, and the page's drawings give fill colors, so
    code can fill or check them. A scanned page needs the model to read them
    from the image.
  - What follows: text hints, verbatim checks and assembly's comparisons ignore
    styles. Plain versions and translations keep each run on the matching words.
    Projection needs a way to carry styles, such as a styled copy or a schema
    field for a fill color.
- **Workaround:** none. No setting can keep a style, since no step has a place
  for it.
- **Cost:** changing the extraction schema and prompt means every page is
  extracted again, and every later step runs again.
- **Tests:** a table cell with a pink fill and a bold line comes back with its
  fill color and a bold run over that line. A line with a literal asterisk keeps
  the asterisk as text.
- **Check:** rerun IMNCI's extraction with `--pages 8,27` and confirm each
  classification row's fill color and the bold pre-referral treatments come
  back.
- **Decided at scoping (2026-12-15):**
  - The page model decides a page's styles and fills from what it sees, on
    scanned and born-digital pages alike. On born-digital pages, code's
    measurements of span styles, text colors and drawn fills are hints that go
    on the review list and never send an answer back.
  - Styles reach `domain.json` in two ways: the domain schema's evidence pack
    and projection's windows show them, so a schema can hold a field for what a
    style means, and each copied string carries its own runs and fill.
  - The HTML report does not show styles this cycle (see **Postponed work**).
  - Acceptance includes real runs: IMNCI's extraction with `--pages 8,27` on
    Anthropic, OpenAI and `gemini-4-neon`, each with the user's go-ahead.
- **Decided during development (2026-12-16):**
  - The style hint counts a span that PyMuPDF flags as underlined or struck
    through only when a drawn line under or through it ends within a few points
    of the text's ends. In the test PDFs the flags alone mostly mark table
    rules, box borders and dash leaders.
  - Style and fill differences stay hints and never send an answer back. The
    user weighed a non-strict check that the model could overrule on retry, and
    kept hints: each retry costs a full page request, and a wrong measurement
    can talk the model into a wrong answer.

### Gemini models

Add Google's Gemini models as a third provider beside Anthropic and OpenAI, so
`model` and `advanced.<step>.model` can name a Gemini model for any step.

- **Which models:** to settle at scoping. The user named Gemini 4 Neon as an
  example; its exact model ID, and which Gemini models to support, need checking
  against Google's docs and the pydantic-ai release in use.
- **Where providers are wired in today:**
  - `ProviderName` in `providers/profiles.py` is `"anthropic"` or `"openai"`,
    and each provider has a profile there: image size limits, estimated tokens
    per PDF page, upload expiry, effort settings and output mode.
  - `providers/factory.py` builds each provider's SDK client and pydantic-ai
    model. pyproject's `pydantic-ai-slim` extras are `anthropic` and `openai`.
  - `config/loading.py` maps each provider to its API key variable
    (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`). `.template.env` already has an
    empty `GOOGLE_API_KEY=` line.
  - `providers/uploads.py` uploads the PDF through each provider's file API and
    reuses it while `uploads.json` says it is usable.
  - Prices come from `genai-prices`, and `advanced.models` covers a model it
    does not know yet.
- **Decisions to make:**
  - Gemini's structured-output mode (native or prompted), under the rule of one
    mode per model for every request. With native output, check that Gemini
    accepts projection's free-form `WindowAnswer.value` and the domain schema's
    free-form proposal (see issue 27 under **Postponed work**).
  - How effort maps to Gemini's thinking settings.
  - Gemini's image limits, PDF page token estimates and upload expiry for its
    profile, from Google's docs.
  - Whether acceptance needs real Gemini runs, or mocked tests showing that
    every request works with Gemini, as for OpenAI.
  - New names for the user to approve, such as the provider prefix in model
    strings and the API key variable.
- **Decided at scoping (2026-12-15):**
  - Gemini 4 Neon exists as `gemini-4-neon`. The cycle shows `gemini-4-neon`,
    `gemini-4-carbon` and `gemini-4-hydrogen` working. Other Gemini IDs are
    still accepted, and Vertex AI is left out.
  - Acceptance uses mocked tests for every request on all three models, plus a
    real run of every step on `gemini-4-neon` on a PDF the user chooses, and a
    real request showing that Gemini accepts any answer schema sent natively.
    Each real run needs the user's go-ahead.
  - Reviews keep the bar of raising only major issues.
