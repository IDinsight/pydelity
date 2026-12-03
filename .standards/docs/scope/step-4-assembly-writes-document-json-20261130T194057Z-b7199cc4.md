<!-- STANDARDS
Artifact: SCOPE
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
-->

# pydelity assembly (step 4), translation and release 0.5.0

## Goal

pydelity 0.4.0 surveys a PDF, extracts its pages and verifies its page breaks.
This cycle builds assembly, the fourth of the pipeline's six steps, and an
optional translation step after it, and ships both as 0.5.0.

Assembly reads the page files and the page-break verdicts and writes
`document.json`: the whole PDF as one document in reading order, with every item
accounted for once, content that crosses pages joined into one unit only where
the verdicts say it continues, an outline of headings, each unit's place in that
outline, and where every piece came from. Later steps (the domain schema and
projection) and other programs read it. pydelity is for general PDF use, so
`document.json` is not shaped to any one consumer.

Joins follow the user's direction of 2026-11-29. The verdicts of consecutive
breaks link pieces into chains, such as a table that runs across several pages.
Assembly joins each chain with one model request that sees the chain's pages and
items, so that it can line up tables extracted with different widths, drop what
a later page repeats, join a box given in two forms and place figures page
extraction put after a table. Code checks each answer against the page files. A
chain that fails the checks, or that the model can't join, stays split and goes
on the review list. No pass extracts pages again before assembly. This replaces
the assembly row of the brief's step table, which joined chains in code, and the
brief's "Step 4 (assembly) design points", which called the model only for the
outline and the grouping columns.

The model makes the decisions about how the document fits together, and code
keeps the books (the user's direction of 2026-11-30). KGForEdGlobal stitches its
whole document in code, which made its stitching complex and brittle. Here the
model decides how each chain joins, everything about tables (lining up columns,
repeated header rows and split rows), the outline, and what continues at a break
whose two judgments differ. Code gathers each request's inputs, follows the
verdicts' links, copies what needs no decision, checks each answer against the
page files and keeps the records.

By default, each text in `document.json` also gets a plain version beside it,
which the model writes without the marks and notation that annotate the words
(the user's direction of 2026-11-30): "Digraphs that make the /f/ sound" becomes
"Digraphs that make the f sound". The text itself stays as printed. A setting
turns plain versions off.

Translation, off by default, adds to `document.json` a translation of each text
into a language the user sets, with a plain version of each translation while
plain versions are on. It runs after assembly, so text joined across pages is
translated as one unit.

The cycle extends the run features to both steps: settings, the CLI and Python
API, the pauses between steps, the cost estimate and spend control, resume, an
opt-in verifier for each step, the review list and HTML report, tests, docs and
the release.

Extra real runs on longer curriculum PDFs on 2026-12-02 found three faults that
this cycle also fixes (the user's choice on 2026-12-02). A table cell that spans
rows, such as a row label, could not go on past a page break while the rest of
its row ended there, so rows after the break lost it. A table joined across
pages whose first piece was a heading became a heading unit and an outline node.
Page extraction could leave the pictures inside table cells out of its answer,
and no check noticed.

A rerun of CAPS Grade 3 on 2026-12-03 stopped because assembly's outline used
all 32,000 output tokens its answer could have. An outline answer grows with the
document's headings, about 780 there. Assembly's default output-token limit
rises to the most the default model allows in one answer, so that long PDFs
finish with the default settings (the user's choice on 2026-12-03).

## Constraints

- Baseline: pydelity 0.4.0 on `main` (`9fc81bd`, pull request 24, and `6875199`,
  pull request 25, tag `v0.4.0`). Behavior this scope doesn't name stays as
  0.4.0 has it, and the changes must not worsen a limitation 0.4.0 records.
- Target maturity: Level 3 (internally testable) for the library, the CLI, the
  release and the docs site, as for earlier releases.
- Python 3.13 and 3.14 only, with Pydantic, pydantic-settings, PydanticAI,
  loguru, Typer and PyMuPDF 2.x. PyMuPDF calls run on one worker thread per run.
  Every request assembly and translation make, their verifiers' included, must
  work with both Anthropic and OpenAI models, with one structured-output mode
  per provider (prompted on Anthropic, native on OpenAI where the model supports
  it).
- Document-type agnostic: no core logic, prompt, output field or default may
  assume a document type, a language or a writing direction. There is no
  hand-written per-document config, no domain Pydantic class and no
  language-specific word list or pattern. Document-specific knowledge comes only
  from the survey's profile and the instructions the user gives each step. How
  two pieces of text join comes from the verdicts and the model, never from
  language rules, and KGForEdGlobal's Latin-only text join and header-row
  inference are not ported.
- The model decides, code keeps the books (the user's direction of 2026-11-30).
  Code gathers each request's inputs, follows the verdicts' links to form
  chains, copies an item that sits on one page into `document.json` as page
  extraction gave it, keeps the reading order, checks each answer against the
  page files and verdicts, and records where each piece came from. It makes no
  decision of its own about how text, lists, tables or headings fit together, or
  about what a text's plain version says. Assembly never edits text. A piece is
  kept word for word, or left out as a recorded repeat that a verdict names (the
  user's choice on 2026-11-30). A plain version sits beside its text and never
  replaces it.
- The model points, code copies (the user's choice on 2026-11-30). Assembly's
  model refers to page content by the page files' items, list entries, table
  rows and cells, and code copies their text from the page files. The model
  never retypes text that `document.json` keeps. It writes text only where the
  text is new, such as plain versions, translations and its reasons.
- Hints and checks, as in the earlier steps. Code's measurements of the PDF and
  findings from earlier steps that can be wrong, such as contents pages and
  bookmarks, are hints that the model's own reading overrides. No message asks
  the model to match a hint, and a difference from a hint never sends an answer
  back and never fails the step or a run. Checks test an answer's consistency
  with itself, the page files and the verdicts, and its hard limits. They may
  send an answer back within the step's check retries.
- A run stops only on an unusable answer (none in the answer format within the
  retries, a refusal, or output tokens used up) or a provider error after the
  provider retries.
- Each check sits where it can be enforced: Pydantic classes for shape, the
  step's `validators.py` for what code can decide, and the step's verifier for
  what code cannot judge. A verifier is a second request to the step's own model
  with that step's instructions only, and it reviews all of the step's work or
  none of it. Assembly's and translation's verifiers review each answer and pass
  it or return a full correction, which is kept only when it passes every check,
  as the survey's and page extraction's verifiers do (the user's choice on
  2026-11-30).
- Assembly's code sits in `src/pydelity/assembling/` and translation's in
  `src/pydelity/translating/`, each with `agents.py`, `llm.py`, `prompts.py`,
  `validators.py` and `schemas.py` beside the step's own module.
- Names approved by the user on 2026-11-30: the step nouns `assembly` and
  `translation` (outputs, logs, estimates, `run.json`, `advanced.assembly` and
  `advanced.translation`); `document.json` at the output folder's top level; the
  Python functions `assemble`, `aassemble`, `translate` and `atranslate`;
  `Config.assembly_model`, `Config.verify_assembly`, `Config.translation_model`
  and `Config.verify_translation`; the settings
  `advanced.assembly.keep_page_furniture`, `translate_to` and `plain_text`; and
  the CLI options `--translate-to`/`-t` and `--no-plain-text`/`-npt`. Every
  other new name of a setting, CLI option, agent, review issue, file or folder
  is the user's to approve before the build step that creates it.
- Reuse before rewriting, within the split above: pydelity ports KGForEdGlobal's
  assembly code (`backend/src/kgfeg/document_ir/` and
  `entries/stitch_document_ir.py`) only where it fits that split, such as its
  check that every page item is used exactly once, and does not port its
  stitching of text and tables in code. Ported code is updated for PydanticAI
  2.69 or later and PyMuPDF 2.1 or later and carries none of the defects listed
  under "Known defects in the source code to design out" in
  `artifacts/design_brief.md`. KGForEdGlobal
  (`/Users/tzz/Projects/private/idi/KGForEdGlobal`) is read-only.
- PDF transport, whenever a request sends the PDF: upload it with the provider's
  file API, reuse the upload recorded in `uploads.json` while it is usable, and
  send the PDF inside the request only when the upload path fails.
- pydelity keeps no per-model limits and checks none before a model call. There
  is no default `max_cost`. When a run could go over it, the CLI asks at most
  once per run, possibly partway through (`--yes` answers yes), and Python
  callers pass `allow_over_max_cost=True` or get `BudgetExceededError`.
- Assembly's default output-token limit is the same for every model (the user's
  choice on 2026-12-03). With a model that allows fewer output tokens in one
  answer, the provider rejects the request and the run stops with its error
  (`AC-058`) until the user lowers the setting.
- Every Python function that measures, estimates or runs has an async version
  named with an `a` prefix, and the docs lead with the async functions. `load`
  stays sync.
- Every CLI option has a short form, and there is no `--quiet`.
- No backwards compatibility is kept. A setting, option, function, output field
  or file format this cycle renames, removes or changes is replaced outright,
  with no aliases, deprecation warnings, migrations, fallbacks for old files or
  defaults kept for older calls, and output folders written by 0.4.0 may stop
  being reused. `PROBE_VERSION`, the existing `PROMPT_VERSION`s and every
  existing output `schema_version` stay where they are, and the new steps'
  versions start at 1 (`"1.0"` for `document.json`).
- Automated tests mock every model call and make no network calls to model
  providers. Real model runs use the user's own API keys, only with the user's
  go-ahead, and record the spend.
- Test PDFs are real public documents the user approves, under 500 KB each. A
  copy with some pages' rotation attribute changed counts when
  `tests/fixtures/pdfs/SOURCES.md` says how it was made.
- Acceptance rests on the user's review of real runs with Anthropic models (the
  user's choice on 2026-11-30). Mocked tests alone show that every request works
  with OpenAI models. There is no parity target with KGForEdGlobal, and cost is
  reported with no pass/fail target.
- Reviews raise only major issues (confirmed by the user for this cycle on
  2026-11-30). On input the release targets, a finding must make the delivered
  output wrong, lose money, fail a run, or break a function the acceptance
  review relies on. Smaller problems are recorded as limitations.
- The repo setup stays as it is unless this work needs a change. Scripts, `just`
  recipes, hooks and CI work without `.standards/`. "Lint and test" and
  "TruffleHog secret scan" stay required checks on `main`. A new runtime
  dependency's minimum version is its latest stable release on the day it is
  added.
- Shipped code, config, docstrings and docs never mention the development
  process: no dates, DEV or AC IDs, cycles, STANDARDS roles, KGForEdGlobal or
  numbered steps. They name the step ("assembly", "translation", "later steps").
- Commits follow Conventional Commits and carry no `Co-Authored-By` trailer or
  other AI attribution. The branch merges to `main` only after this cycle's
  sign-off and the STANDARDS reset or uninstallation on the branch.
- The release is 0.5.0 (tag `v0.5.0`), chosen by the user for this cycle. Once
  the cycle is signed off, its work reaches `main` as one non-breaking `feat:`
  commit (the squash-merged pull request's title). In-cycle evidence covers
  release readiness, not the upload or the docs site's deployment.

## Non-goals

- The domain schema (step 5) and projection (step 6), their outputs, and a
  setting to stop a run after `document.json`.
- Joining a unit across a page that has no content or only page furniture. The
  verdicts on both sides of such a page are `no_content`, and the unit stays
  split (the user's choice on 2026-11-30). Joining it, like any content that
  continues between pages that don't follow each other, stays under "Pushed to
  later steps".
- Handling a "continued on the next page" note on the earlier page, which no
  verdict names. It stays where page extraction put it (the user's choice on
  2026-11-30).
- The other entries under "Pushed to later steps" in
  `artifacts/next_cycle_inputs.md` marked not yet scheduled, such as structure
  tags as evidence and a stage that fixes review issues.
- `document.json` for part of a PDF. Assembly never assembles a subset of the
  pages because of a narrowed `pages` selection.
- A pass that extracts pages again before assembly, and assembly or translation
  changing page files or verdict files.
- Changing what the survey, page extraction and page-break verification produce,
  beyond the pause after page-break verification, the language of each figure's
  description in the page files (`AC-098`), the pictures inside table cells
  (`AC-103`, `AC-112`) and the verdict for a cell that goes on past a break
  (`AC-106`). Their limitations and the risks in
  `artifacts/next_cycle_inputs.md` stay open.
- Noticing a picture inside a table that the PDF draws as vector graphics rather
  than placing as an image. Page extraction still keeps such a picture in its
  cell when it gives it, but no hint lists one left out.
- A check that sends a page answer back for leaving out a picture inside a table
  (the user's choice on 2026-12-02). The extraction prompt asks for every such
  picture (`AC-103`), and a hint lists the ones still left out (`AC-112`).
- Making the runs the user accepted for `AC-075` to `AC-077` again for the three
  faults of 2026-12-02. `AC-111`'s reruns confirm the fixes (the user's choice
  on 2026-12-02).
- Changing the code behind the statements `AC-101` lists. The docs change to
  match the code, except where `AC-098` to `AC-100` change the code.
- A closer estimate for translation or for the other steps.
- An outline too long for one answer of the default model, such as by splitting
  it across requests. Such a run still stops and names the setting, as it does
  now.
- Changing the output-token limits of translation and the earlier steps.
- Verifiers that redo the work without seeing the first answer and compare, and
  a separate model, effort or other model setting for a verifier.
- Translating into more than one language in one run, and translating page
  files, verdicts or the survey.
- Grouping columns and filled-down views of tables, which only a consumer that
  reads a table one row at a time needs (the user's choice on 2026-11-30). They
  stay under "Pushed to later steps".
- Code that searches or rebuilds tables on its own, and editing text inside a
  kept piece, such as removing a continuation marker like "(contd)".
- Code that writes or checks what a plain version says, such as removing marks
  by pattern or comparing it with its text.
- Fitting `document.json` to KGForEdGlobal's `DocumentIR`: its segment ID
  recipe, the fields its KG stage reads, rebuilding CAPS requirement boxes as
  one-column tables, an item-to-segment lookup, and a written mapping. Any
  adapter comes later, on KGForEdGlobal's side (the user's choice on
  2026-11-30).
- Any change to KGForEdGlobal, and KG, Learning Component or Learning
  Progression logic.
- Raising `PROBE_VERSION`, an existing `PROMPT_VERSION` or an existing output
  `schema_version`, and deciding when pydelity starts keeping backwards
  compatibility.
- Real model runs with OpenAI models for this cycle's acceptance.
- Per-model limits, splitting a PDF a provider rejects, and a default spending
  limit.
- `just` recipes that work on Windows without a POSIX shell, a hosted service, a
  web UI beyond the HTML report, telemetry, and other Level 4 capabilities.

## Work

### 1. Run assembly in the pipeline

**Intent:** Make assembly part of a default run, after page-break verification,
whenever every page has a current page file and every break a current verdict,
and give it the per-step settings and pause that the earlier steps share.

**Done when:**

- `AC-001`: `pydelity <pdf>` and `run()` with default settings run assembly
  after page-break verification. The CLI and the Python API behave the same way.
- `AC-002`: Assembly runs only when every page of the PDF has a current page
  file and every break between consecutive pages has a current verdict made from
  those page files. It never reads a page file or verdict that another PDF left
  in the folder or one made from an older survey, other settings or another
  model.
- `AC-003`: When some pages lack a current page file or some breaks lack a
  current verdict, as can happen when `pages` selects only some pages, the run
  makes no assembly request and writes no `document.json`, says what is missing
  and how to get it, and does not fail.
- `AC-004`: A one-page PDF has no breaks. Assembly runs on its page file and
  writes `document.json`.
- `AC-005`: By default, a run in which page-break verification writes at least
  one new verdict stops after page-break verification, before assembly, and
  tells the user how to continue. The next run reuses the verdicts and goes on
  to assembly. A run that reuses every verdict goes straight on. The existing
  pause setting (`pause`, `--no-pause`/`-np`) turns this pause off as it turns
  off the others.
- `AC-006`: From Python, assembly also runs on its own through `assemble()` and
  `aassemble()`, which never pause. They reuse a valid matching survey, page
  files and verdicts, run what is missing or out of date first, and follow the
  same rule for a narrowed `pages` selection as `run()`.
- `AC-007`: `load(output_dir)` also returns the folder's `document.json` when it
  was made from the page files and verdicts that `load` returns.
- `AC-008`: The global `model` setting (and `--model`) chooses assembly's model
  unless `advanced.assembly.model` overrides it for this step only. With neither
  set, assembly uses `anthropic:claude-opus-5-5` at effort `high`, from its own
  default constant, and `advanced.assembly.effort` sets its effort.
- `AC-009`: Assembly has its own optional instructions setting,
  `advanced.assembly.instructions`, set in the config file or from Python, with
  no CLI option. Its instructions go to assembly's model and its verifier and to
  no other step's model, and assembly's requests carry no other step's
  instructions. Without the setting, assembly sends no instructions.
- `AC-010`: `examples/config.json` and `examples/config.yaml` hold every setting
  the config file accepts, the new ones included, at its default, and pydelity
  reads both without a settings error.

**Depends on:** None.

### 2. Write the whole document, every item accounted for

**Intent:** Give later steps and consumers one faithful file for the whole PDF,
in reading order, where every piece can be traced back to its page, item and
box, for any script, layout and writing direction.

**Done when:**

- `AC-011`: Assembly writes `document.json` at the output folder's top level,
  with a `schema_version`, holding the whole PDF as units in reading order: the
  pages in order, and each page's items in the reading order page extraction
  gives, with each joined unit placed where its first piece is.
- `AC-012`: Every item and list entry of every page file is accounted for in
  `document.json` exactly once: in one unit, as page furniture, or as a repeat
  that a verdict names and assembly dropped, recorded with that verdict. Nothing
  is added. Code checks this before `document.json` is written.
- `AC-013`: Each unit records where its pieces came from: for each piece, its
  page index, item ID, list entry IDs where they apply, and box in points on the
  displayed page, as the page files give them.
- `AC-014`: Page furniture (items with role `artifact`) sits outside the reading
  flow, with its page and box. `advanced.assembly.keep_page_furniture`, `false`
  by default and set in the config file or from Python with no CLI option, puts
  it into the reading flow where page extraction placed it.
- `AC-015`: Each list entry in `document.json` has an ID, and an entry joined
  across a break has one ID that leads to the page entries it came from.
- `AC-078`: A table in `document.json` keeps the rows and the cells' row and
  column spans that page extraction gave it, or that the model gives a table
  joined across pages, and code builds no grid of its own. A cell covered by
  another cell's span is never filled with copied text.
- `AC-079`: Each unit has an ID that stays the same on every rerun while the
  page files and verdicts it was made from don't change.
- `AC-098`: Page extraction records in the page files the language of each
  figure's description, as it records the language of each item's text, and the
  description in `document.json` carries that language (the user's choice on
  2026-12-02). A description can carry a different language from the text
  printed inside its figure, such as an Arabic description of a logo whose
  letters are English.
- `AC-103`: Page extraction gives each picture shown inside a table cell as a
  figure item, with its description, its description's language and the text
  printed in it, as for any figure, and the page file records which cell of
  which table shows it (the user's choice on 2026-12-02).
- `AC-104`: In `document.json`, each picture that a page file places in a table
  cell is a figure unit that the cell lists, for a table on one page and a table
  joined across pages alike, so the picture stays with its row.
- `AC-112`: A page extraction hint compares the images the PDF places inside
  each of the answer's tables, such as pictures in cells, with the answer's
  figures (the user's choice on 2026-12-02). Each image that no figure covers
  goes on the review list with its page and table, and the answer is never sent
  back for it. With page extraction's verifier on, its request lists these
  differences as it lists the other hints' differences. A figure that covers
  several images counts for each of them, and a page whose one image holds the
  whole table, such as a scanned page, lists nothing.
- `AC-017`: Assembly handles every writing direction and rotation page
  extraction handles: right-to-left and vertical text, pages whose rotation
  attribute is 90, 180 or 270, and content turned sideways on pages whose
  attribute is 0. Whatever the model is shown of a page reads upright.
- `AC-018`: Assembly runs to completion on page files and verdicts that keep
  failing checks, a verdict that names an item missing from its page included,
  on a `container` or `caption_of` that is `null` or a column order that does
  not fit the writing direction, and on a survey profile whose ranges overlap or
  run past the PDF or whose artifact mapping misses, repeats or invents IDs.
- `AC-019`: Assembly's and translation's core code, prompts, output fields and
  defaults name no document type or domain concept, hold no language-specific
  word lists or patterns, and assume no writing direction.

**Depends on:** 1.

### 3. Join what crosses pages

**Intent:** Turn each piece of content that the verdicts say continues into one
unit, with the verdicts' joins and drops applied, and catch a joined unit that
loses, changes or adds content.

**Done when:**

- `AC-020`: Assembly links pieces only where a verdict says content continues,
  following the kept verdict of each break, so that a unit running across
  several consecutive pages forms one chain. Nothing is joined where no verdict
  says so, and a `no_content` break ends every chain, so a unit that carries on
  around a page with no content stays split.
- `AC-021`: Assembly joins each chain with one model request, which sees the
  chain's pages, its items and the verdicts that link them, and returns the
  joined unit. A unit on one page needs no request.
- `AC-095`: A chain's answer refers to the page files' items, list entries,
  table rows and cells and holds none of their text. Code copies the text of
  every kept piece from the page files and applies the verdicts' joins to it
  (the user's choice on 2026-11-30).
- `AC-022`: The joined unit follows each verdict's joins. Text joins as the
  verdict's text join says (a space, no space, removing a line-end hyphen, or a
  newline for code). A list continues its last entry or starts a new one. A
  table appends rows, or merges the split row cell by cell as its cell joins
  say. A `repeat` cell join keeps the earlier cell's text once and drops the
  later cell's text with its marker, and a `newline` cell join joins the two
  texts on a new line.
- `AC-080`: The joined unit leaves out the repeated header rows and repeated
  items each verdict names, such as a header row or a "Term 2 (continued)"
  heading that a later page prints again, and a later cell that only repeats the
  cell above it. `document.json` records each piece left out with its page and
  the verdict that named it. Text kept in the unit is never edited, so a
  continuation marker such as "(contd)" on a piece with new content stays as
  printed, and `document.json` records each marker a verdict names with the item
  or cell that carries it.
- `AC-024`: The joined unit lines up the rows of a table extracted with
  different columns on different pages into one grid, joins a box that a verdict
  records as a table on one page and a container on the other into one unit, and
  places figures that page extraction gave after a table where the pages show
  them.
- `AC-025`: A container that continues across pages becomes one container in
  `document.json`, holding every item inside its pieces.
- `AC-026`: Code checks each joined unit against the page files before assembly
  accepts it: every reference names an item, entry, row or cell of the chain,
  each is used exactly once or left out as a repeat a verdict names, and nothing
  is added. A failing answer goes back to the model within assembly's check
  retries. When the retries run out, or the model says it can't join the chain,
  the chain stays split as the page files give it, goes on the review list, and
  the run goes on.
- `AC-027`: At a break where page-break verification's verifier ran and its
  second judgment differs from the kept verdict, assembly makes a model request
  that sees both judgments and the two pages and decides what continues there
  and how (the user's choice on 2026-11-30). Code checks the decision as
  page-break verification checks a verdict, sending a failing decision back
  within assembly's check retries, and a final decision still failing a check is
  kept and listed. Assembly joins by the decision, and `document.json` records
  it with its reason.
- `AC-106`: At a break inside a table, page-break verification's verdict can say
  that some cells reaching the bottom of the earlier page's table go on past the
  break and cover rows of the later page, such as a label that spans the rows
  beside it, while the other cells of their rows end at the break (the user's
  choice on 2026-12-02). The first row after the break is then a new row, or a
  split row merged cell by cell as before. The later page may print more text
  for a cell that goes on, which joins it by a text join, or leave the cells
  under it empty. Page-break verification's checks, its verifier's comparison
  and assembly's decision at a break whose judgments differ (`AC-027`) handle
  such cells as they handle the verdict's other joins.
- `AC-107`: Assembly joins a table at such a break so that each cell that goes
  on is one cell in `document.json` whose row span covers its rows on both
  pages, holding its text from both pages joined as the kept verdict or
  assembly's decision at the break says, while every row after the break keeps
  its other cells (the user's choice on 2026-12-02). The later page's empty
  cells that the span covers are accounted for by it. Code's check accepts such
  an answer and still sends back one that loses, repeats or adds a piece.
- `AC-108`: A unit joined across pages takes its role and label from its pieces
  of the unit's own kind where it has any (the user's choice on 2026-12-02). A
  table joined across pages whose first piece is a heading item, such as a box
  title the model puts in the table's first row, is a table unit with its table
  pieces' role and label. It is not a heading unit or an outline node, and no
  unit's `section_path` names it.

**Depends on:** 2.

### 4. Build the outline

**Intent:** Give each unit its real place in the document, so that later steps
and consumers see a heading's ancestors rather than every heading before it
(brief E12), and flag where the contents pages or the extraction disagree.

**Done when:**

- `AC-028`: `document.json` holds an outline: the tree of the document's
  headings, each node naming its heading unit and its parent.
- `AC-081`: One model request builds the outline. It gets the heading units with
  their IDs, pages and positions, the contents pages (items with role
  `navigation`), the PDF's bookmarks when it has them, the survey's profile, and
  the whole PDF, sent as the survey sends it, so that the model sees how each
  heading looks (the user's choice on 2026-11-30). It may leave out of the
  outline a unit extracted as a heading that is really a box or table title
  (brief E14). A document with no headings gets an empty outline without a
  request.
- `AC-030`: Code checks the outline: it is a tree, each parent comes before its
  children in reading order, and each node is a heading unit in `document.json`.
  A failing answer goes back to the model within assembly's check retries, and a
  final answer still failing a check is kept and listed while the run goes on.
- `AC-031`: Each unit's `section_path` lists its outline ancestors, outermost
  first.
- `AC-097`: Each unit also has `section_path_text`, a list of strings of the
  same length and in the same order as its `section_path` (the user's choice on
  2026-12-01). Each string is the text of the heading at that place in
  `section_path` as printed, or that heading unit's label when it has no text.
  The strings are copied from the heading units with no model request, and they
  get no plain version or translation of their own. `section_path` stays as it
  is, and `document.json`'s `schema_version` stays `"1.0"`.
- `AC-082`: The outline answer names each contents-page entry and bookmark that
  matches no heading in the outline, and each unit extracted as a heading that
  it leaves out, with the model's reason. Each goes on the review list, and
  `document.json` keeps it. Code does not match contents entries to headings or
  compare text across pages itself.
- `AC-114`: With default settings, assembly's outline request may use as many
  output tokens, thinking included, as the default model,
  `anthropic:claude-opus-5-5`, allows in one answer, as its provider documents
  it (the user's choice on 2026-12-03). The same default holds with any other
  model.
- `AC-115`: With default settings, only that limit ends the outline's answer
  early. Its request timeout leaves time for an answer that long, and the
  request is made in a form the default model's provider accepts for an answer
  that long.

**Depends on:** 2.

### 5. Give each text a plain version

**Intent:** Let a reader, a search or a later step use each text as plain words,
without the marks and notation that annotate them, while the text itself stays
as printed, and let a user who doesn't need them turn them off.

**Done when:**

- `AC-089`: With `plain_text` on, the default, every run that writes
  `document.json` gives each text it holds, list entries, table cells, headings
  and page furniture included, a plain version beside it, which assembly's model
  writes (the user's choice on 2026-11-30). The model may remove or rewrite
  marks and notation so that the text reads as plain words. For example,
  "Digraphs that make the /f/ sound" could get the plain version "Digraphs that
  make the f sound". A text that needs no change gets a plain version equal to
  it. Text joined across pages gets one plain version. Assembly's instructions
  can tell the model what else to remove or rewrite for a PDF. The text itself
  never changes.
- `AC-096`: Assembly's and translation's plain-version prompts state the aim in
  general terms, plain words without the marks and notation that annotate them,
  and list no particular mark or notation and no example from a particular
  document, such as the /f/ case above. The model decides case by case what to
  change, and each step's instructions can add cases for a PDF (the user's
  choice on 2026-11-30).
- `AC-087`: Code does not check what a plain version says or compare it with its
  text (the user's choice on 2026-11-30). It checks only that each text sent
  gets exactly one plain version. A failing answer goes back within assembly's
  check retries, and a text still without one when the retries run out goes on
  the review list while the run goes on.
- `AC-092`: `plain_text`, `true` by default and set in the config file, from
  Python or with `--no-plain-text`/`-npt`, turns plain versions off when `false`
  (the user's choice on 2026-11-30). Assembly and translation then make no
  plain-version request, and the cost estimate leaves them out. A plain version
  that `document.json` already holds stays in it while the text it was made from
  is unchanged and `overwrite` is off, and new or changed text gets none.
  Turning `plain_text` on again reuses each plain version already held, as
  `AC-054` reuses assembly's other answers, so a request goes only for text with
  no current plain version.

**Depends on:** 2, 3.

### 6. Translate the document

**Intent:** Let a user who reads another language use the document, with text
joined across pages translated as one unit.

**Done when:**

- `AC-093`: With `translate_to` unset, the default, a run makes no translation
  request and the cost estimate leaves translation out.
- `AC-085`: `translate_to`, a BCP-47 language tag set in the config file, from
  Python or with `--translate-to`/`-t`, turns translation on. Translation runs
  after assembly and adds to `document.json`, beside each text it holds, list
  entries, table cells and page furniture included, its translation into that
  language (the user's choice on 2026-11-30). Text joined across pages is
  translated as one unit.
- `AC-039`: Text whose language tag already names the target language is not
  sent for translation.
- `AC-099`: A figure's description whose language is not the target language is
  translated, and `document.json` holds its translation, even when the text
  printed inside the figure is in the target language.
- `AC-040`: Code checks each translation answer: every text sent gets exactly
  one translation, and a list or table keeps its entries and cells. A failing
  answer goes back within translation's check retries, and a final answer still
  failing a check is kept and listed while the run goes on.
- `AC-041`: With translation on, a run in which assembly writes new joins or a
  new outline stops after assembly, before translation, and tells the user how
  to continue, unless `pause` is off.
- `AC-042`: From Python, translation also runs on its own through `translate()`
  and `atranslate()`, which never pause, reuse a valid matching `document.json`,
  and run what is missing or out of date first.
- `AC-043`: The global `model` setting chooses translation's model unless
  `advanced.translation.model` overrides it. With neither set, translation uses
  `anthropic:claude-opus-5-5` at effort `high`, from its own default constant,
  and `advanced.translation.effort` sets its effort.
- `AC-044`: Translation has its own optional instructions setting,
  `advanced.translation.instructions`, from the config file or Python with no
  CLI option, sent only to translation's model and its verifier.
- `AC-091`: With translation on and `plain_text` on, each translation comes with
  a plain version of the translated text, which translation's model writes by
  the same rule as assembly's plain versions (the user's choice on 2026-11-30).
  Translation's instructions can tell the model what else to remove or rewrite.
  Code checks only that each translation has exactly one plain version. A
  failing answer goes back within translation's check retries, and a translation
  still without one goes on the review list while the run goes on.

**Depends on:** 2, 3, 5.

### 7. Verify assembly and translation

**Intent:** Give each new step the opt-in verifier the earlier steps have, so
that a second look can catch what code cannot judge.

**Done when:**

- `AC-045`: With default settings, assembly and translation send no verifier
  request, the cost ledger has no verifier lines for them, and `document.json`
  says that no verifier ran for each step.
- `AC-046`: The global `verify` setting (`--verify`/`-vf`, `verify=True`) turns
  on assembly's and translation's verifiers along with every other step's.
  `advanced.assembly.verify` and `advanced.translation.verify` (`true`, `false`,
  or `null` to follow `verify`), with no CLI option, override it for one step,
  and `Config.verify_assembly` and `Config.verify_translation` give the result.
- `AC-047`: With assembly's verifier on, a second request to assembly's model
  reviews every answer assembly's model gives (each joined chain, the outline,
  the plain versions, and each decision at a break whose judgments differ) and
  passes it or returns a full correction. A correction is kept only when it
  passes every check, and `document.json` records each outcome.
- `AC-048`: With translation's verifier on, a second request to translation's
  model reviews each translation answer, plain versions included, and passes it
  or returns a full correction, kept only when it passes every check, and
  `document.json` records each outcome.

**Depends on:** 3, 4, 5, 6.

### 8. Review, pay for, resume and stop the new steps

**Intent:** Give assembly and translation the run features the earlier steps
have: a review list, cost reporting and control, safe resume, a clear stop on
failure and a report a person can check the document in.

**Done when:**

- `AC-049`: Review issues from assembly and translation name the step, the pages
  and, where one applies, the item or unit. They are listed in `run.json` and in
  the CLI summary at the end of the run.
- `AC-050`: A hint difference in assembly or translation never sends an answer
  back to the model and never fails the step or a run. No message, retry
  messages included, asks the model to change its answer to match a hint.
- `AC-051`: Every assembly and translation request, verifier requests and
  decisions at breaks whose judgments differ included, is recorded in the cost
  ledger with its step, the pages or unit it covers and its agent, and the run
  reports each step's cost and the total.
- `AC-052`: The cost estimate the CLI shows before spending, and `estimate()`
  with `aestimate()`, include assembly and translation for the work the run will
  do, each verifier only when it will run, and leave a step out when the run
  will not reach it. A run whose first request is an assembly or translation
  request shows the estimate and asks before that request.
- `AC-100`: Assembly's expected cost (the estimate's "about" figure) is close to
  what assembly spends (the user's choice on 2026-12-02). For the six PDFs of
  the default real runs of 2026-12-01 (the slide deck, the W-9 form, the CAPS
  excerpt, IRS Publication 1 in Arabic and in Chinese, and the Japanese
  gazette), with the settings those runs used (default settings with pauses off)
  and their surveys, it totals between half and one and a half times their
  measured assembly spend of $1.55, that is between $0.78 and $2.33. This holds
  both before their page files exist and once their page files and verdicts
  exist. The estimate's maximum ("at most") still counts every request assembly
  could make, each with every check retry.
- `AC-053`: No run takes the output folder's recorded spend over `max_cost`
  through assembly or translation requests without the warning and, in the CLI,
  the question, or in Python, the caller's permission. This holds when several
  requests run at the same time.
- `AC-054`: Rerunning with unchanged inputs reuses `document.json` without a
  model call. Assembly makes a request again only for work whose inputs changed:
  a page file or verdict made again re-joins only the chains holding that page's
  items, the outline and plain versions are made again only when what they are
  made from changed, and `overwrite` redoes all of them. A change that affects
  only assembly reruns no earlier step.
- `AC-094`: A change that affects only translation, such as a new
  `translate_to`, makes no assembly request. Turning translation off keeps the
  translations `document.json` already holds, their plain versions included,
  each while the text it was made from is unchanged and `overwrite` is off (the
  user's choice on 2026-11-30), and new or changed text gets none. Turning
  translation on again with the same `translate_to` reuses each translation
  already held, so a request goes only for text with no current translation. A
  new `translate_to` replaces the translations into the earlier language.
- `AC-056`: Turning assembly's or translation's verifier on gets that step's
  kept answers reviewed on the next run, and reruns no earlier step.
- `AC-057`: An interrupted run (an error, a timeout or Ctrl+C) leaves no
  half-written `document.json` and keeps the assembly and translation answers
  already received, so the next run requests only the work without a valid
  matching answer. A damaged `document.json` is made again on the next run.
- `AC-058`: When an assembly, translation or verifier request still fails after
  the provider retries, or the model gives an unusable answer, the run stops.
  The CLI shows the error and exits non-zero, and the Python API raises an error
  that carries it.
- `AC-059`: The HTML report shows the outline and the document's units in
  reading order, marks each unit joined across pages with the pages it joins,
  and shows the plain versions, and the translations when present, each step's
  verifier outcomes or that none ran, and assembly's decision at each break
  whose judgments differ. Each review issue from assembly or translation points
  at its unit or page.

**Depends on:** 1–7.

### 9. Test across providers, Python versions and platforms

**Intent:** Prove assembly and translation work without paying for model calls,
on every Python version and platform the release supports.

**Done when:**

- `AC-064`: Automated tests cover items 1–8 with both providers' responses
  mocked and no network calls to model providers, using canned answers for the
  PDFs they test. They include a sentence that continues across a break, a table
  across three or more pages with repeated header rows, a repeated title, a
  split row with `repeat` and `newline` cell joins, a continuation marker,
  tables of different widths, a box given in two forms, a figure placed after a
  table, a list and a container across a break, a chain answer whose reference
  names nothing or is used twice, a chain that fails its checks and stays split,
  a `no_content` break, a break whose judgments differ, a Chinese or Japanese
  document, a right-to-left document, rotated pages, page furniture in and out
  of the flow, an outline with a contents-page mismatch, plain versions of
  joined text, cells and page furniture, a plain-version answer that misses a
  text, `plain_text` off and on again, translation on, off and on again with its
  plain versions and a changed target language, each kept or reused as the
  conditions above say, each verifier off and on with each of its outcomes, hint
  differences that are listed and sent nowhere, a check failure sent back, the
  rule for a narrowed `pages` selection, the pauses, reuse and re-joining after
  one page changes, an interrupted run, spend control, the stop on a failed
  request, `load` and the report.
- `AC-113`: Automated tests, with both providers' responses mocked and no
  network calls to model providers, also cover a cell that goes on past a break
  with more text on the later page and with empty cells under it, beside a new
  row and beside a split row; a table joined across pages whose first piece is a
  heading item; pictures in table cells on one page and in a table joined across
  pages; and a page answer that leaves out a picture inside a table, kept and
  listed without being sent back, beside a figure covering several images and a
  scanned page, which list nothing.
- `AC-065`: CI runs the tests on Python 3.13 and Python 3.14, and "Lint and
  test" and "TruffleHog secret scan" still gate merges to `main`.
- `AC-066`: On Linux, macOS and Windows, the built wheel installs with pip, and
  the `pydelity` command and the Python API run every step through assembly and
  translation with mocked model responses.

**Depends on:** 1–8.

### 10. Prepare release 0.5.0

**Intent:** Ship assembly and translation to PyPI as 0.5.0 once the cycle is
signed off and merged.

**Done when:**

- `AC-067`: The built wheel installs with pip into a clean environment and
  provides the package, its runtime dependencies and the `pydelity` command, and
  the wheel and sdist pass a package metadata check.
- `AC-068`: The package description, classifiers and README describe a release
  that surveys a PDF, extracts its pages, verifies its page breaks, assembles
  `document.json` and can translate it, with an optional verifier for each step.
- `AC-069`: The release setup produces 0.5.0. With the release-please manifest
  at `0.4.0`, this cycle's work reaching `main` as a non-breaking `feat:` commit
  makes release-please open a release pull request for 0.5.0 (tag `v0.5.0`), and
  the GitHub release it creates when accepted starts the PyPI release and the
  docs site's publication of 0.5.0.

**Depends on:** 9.

### 11. Document assembly and translation

**Intent:** Let a user run and understand assembly and translation, and a
maintainer work on them, from the docs alone, and leave the next cycle accurate
inputs.

**Done when:**

- `AC-070`: Following the docs site alone, a user can run assembly and
  translation, knows that assembly needs a current page file for every page and
  a current verdict for every break and what a narrowed `pages` selection does
  to it, can read `document.json` (units and their IDs, provenance, page
  furniture, list entry IDs, tables, recorded repeats and markers, the outline,
  `section_path`, plain versions and translations), knows what a plain version
  may change, how instructions steer it, how to turn plain versions off, and
  that turning translation or plain versions off keeps what `document.json`
  already holds, can read the review list and the report, can choose each step's
  model, instructions, verifier and settings, controls their spend, and can
  resume or rerun them. The Python guide shows the async functions first.
- `AC-071`: The generated reference pages cover every new setting, CLI option
  and public Python function, every field of `document.json`, every new or
  changed field of `run.json` and `cost.jsonl`, and assembly's and translation's
  checks and hints, and they match the code.
- `AC-072`: The README's quick start and every command and code example in the
  README and the docs match 0.5.0's behavior.
- `AC-101`: The README and the docs site state each of these behaviors as
  0.5.0's code has it, in every case the statement covers (the user's request of
  2026-12-01):
  - which of assembly's review issues carry `details.file` and `details.kind`,
    and every case in which assembly raises `verdict_not_applied`;
  - that the outline's checks account for every heading unit, and what happens
    to a contents entry the outline answer neither matches nor lists;
  - the whitespace code trims where it joins two texts;
  - which failures left in a plain-version or translation batch go on the review
    list and which stay only in the answer's record;
  - how `run.json`'s `steps` lists assembly and translation when a run pauses
    before them;
  - that, with `plain_text` on, a text already in the target language still goes
    to translation for the plain version of its translation;
  - when translation's estimate counts every page's stored text;
  - that `verified` is also false when a step's verifier is off;
  - when a run with `--translate-to` stops after assembly;
  - that `--no-plain-text` keeps the plain versions `document.json` holds;
  - which failed runs write `run.json` and `report.html`, a `--pages` value past
    the last page included;
  - what the example config files hold beyond every setting at its default.
- `AC-102`: The docs and the generated reference pages describe the language
  each figure description carries in the page files and `document.json`, how
  translation decides whether to translate a description, and how assembly's
  estimate counts its requests before the page files and verdicts exist and
  after.
- `AC-110`: The docs and the generated reference pages describe how a verdict
  says that a cell goes on past a break and how assembly joins it, where a unit
  joined across pages takes its role and label, how page files and
  `document.json` record the pictures inside table cells, and how page
  extraction lists the images inside a table that no figure covers.
- `AC-116`: The docs and the generated reference pages state assembly's default
  output-token limit and that it is the most the default model allows in one
  answer, that a model allowing fewer needs
  `advanced.assembly.max_output_tokens` lowered, and that the "at most" estimate
  and the spend `max_cost` sets aside for each assembly request follow that
  limit.
- `AC-073`: In `artifacts/next_cycle_inputs.md`, the 0.4.0 entry says its
  records are at `c8b8701` (`git fetch origin pull/24/head`) and that it was
  released through pull requests 24 and 25, the loose end about release-please
  opening 0.4.0 is gone, and the file holds the results of 0.4.0's real runs
  from that cycle's final review.
- `AC-074`: `artifacts/next_cycle_inputs.md` describes this cycle as it does the
  earlier ones, records the user decisions from this cycle that later steps rely
  on, lists under "Pushed to later steps" any work this cycle moves to a later
  step, and no longer lists as open the entries this cycle completes.

**Depends on:** 1–10.

### 12. User review of real runs

**Intent:** Confirm on real documents that `document.json` is right, which
mocked tests cannot show.

**Done when:**

- `AC-075`: The user runs every step through assembly with default settings, so
  that no verifier runs and nothing is translated, with real Anthropic models on
  PDFs of their choice covering at least one two-column right-to-left document,
  one Chinese or Japanese document, one tax or fillable form, one slide deck or
  image-heavy PDF, and CAPS, reviews the `document.json` files, their plain
  versions included, the review lists and HTML reports, and accepts them, with
  every issue they raise resolved.
- `AC-076`: The user runs every step with verifiers on, so that assembly's
  verifier reviews its answers and assembly decides any break whose judgments
  differ, with real Anthropic models on PDFs of their choice, reviews the
  results, and accepts them, with every issue they raise resolved.
- `AC-077`: The user runs translation, with its verifier off and on, with real
  Anthropic models on PDFs and a target language of their choice, reviews the
  translations and their plain versions, and accepts them, with every issue they
  raise resolved.
- `AC-111`: The user reruns, with real Anthropic models, the Global Proficiency
  Frameworks for Mathematics and for Reading (`data/gpf_math.pdf`,
  `data/gpf_reading.pdf`), the Afrikaans Grade 1 maths guide
  (`data/afrikaans_math_grade_1_term_1.pdf`) and the CAPS English Home Language
  Grade 3 guide (`data/caps_english_hl_grade_3_fs.pdf`), and accepts the pages
  where the three faults of 2026-12-02 showed, with every issue they raise
  resolved (the user's choice on 2026-12-02): GPF math PDF pages 21–23 and GPF
  reading's split rows beside spanning cells, such as PDF pages 19–20, where the
  rows after each break keep the cells that span them; Afrikaans PDF pages 10–11
  and CAPS Grade 3 PDF pages 89–90, where each joined table is a table unit and
  no outline node; and Afrikaans PDF pages 8, 11 and 212, where the pictures sit
  in the cells that show them.
- `AC-117`: The user runs CAPS Grade 3 (`data/caps_english_hl_grade_3_fs.pdf`)
  through assembly with real Anthropic models and no setting changed but the
  pauses. The run completes and writes `document.json`, and no assembly answer
  uses up its output tokens or runs past its request timeout.

**Depends on:** 1–8.

## Retired Acceptance Identifiers

The user's rework of 2026-11-30 moved the decisions about tables, the outline's
findings and grouping to the model, kept text word for word, and dropped the
KGForEdGlobal-specific work.

- `AC-016`: Replaced by `AC-078`. Tables keep the rows and spans page extraction
  or the model gives them, and code builds no grid.
- `AC-023`: Replaced by `AC-080`. Continuation markers stay as printed and are
  recorded, and pieces left out are recorded.
- `AC-029`: Replaced by `AC-081`, which adds the whole PDF and the survey's
  profile to the outline request.
- `AC-032`: Replaced by `AC-082`. The outline answer names unmatched contents
  entries and left-out headings, and code no longer compares them itself.
- `AC-033`: Replaced by `AC-083`. The model decides grouping for each table and
  gives the filled-down view.
- `AC-035`: Replaced by `AC-084`, which checks the model's filled-down view.
- `AC-038`: Replaced by `AC-085`, which translates page furniture too.
- `AC-060`: Removed. Today's segment ID recipe is KGForEdGlobal-specific.
  `AC-079` keeps a stable ID for each unit.
- `AC-061`: Removed. Each unit already lists its pieces' item IDs.
- `AC-062`: Removed with the KGForEdGlobal-specific fields and CAPS box rebuild.
- `AC-063`: Removed with the written KGForEdGlobal mapping.

A later rework the same day added `plain_text`, which turns plain versions off.

- `AC-086`: Replaced by `AC-089`. Plain versions are made by default rather than
  on every run.
- `AC-088`: Replaced by `AC-091`. Translation's plain versions follow
  `plain_text`.
- `AC-090`: Replaced by `AC-092`. Turning `plain_text` off keeps the plain
  versions `document.json` already holds instead of removing them.
- `AC-037`: Replaced by `AC-093`. `document.json` may still hold translations
  from earlier runs while translation is off.
- `AC-055`: Replaced by `AC-094`. Turning translation off keeps the translations
  `document.json` already holds instead of removing them.

The user then dropped grouping and filled-down tables from this cycle, since
only a consumer that reads a table one row at a time needs them.

- `AC-083`: Removed with filled-down tables.
- `AC-034`: Removed with filled-down tables.
- `AC-084`: Removed with filled-down tables.
- `AC-036`: Removed with the `fill_down` setting.

On 2026-12-02 the user made the comparison of a table's images with the answer's
figures a hint, listed on the review list only, instead of a check that sends
the answer back.

- `AC-105`: Replaced by `AC-112`. A picture left out of a table is listed, and
  the answer is not sent back.
- `AC-109`: Replaced by `AC-113`, whose test of a page answer that leaves out a
  picture expects it listed and not sent back.

## Assumptions

- Architect decides, with names left for the user's approval: `document.json`'s
  layout and unit kinds; how a chain's request shows its pages and items; the
  form of the references to page content in assembly's answers; whether the
  decision at a break whose judgments differ or the outline share a request with
  a chain join; how resume keeps answers already received; which comparisons are
  checks and which are hints; how translation batches its texts; assembly's and
  translation's agent names in `cost.jsonl`, their review issue names and their
  other settings (such as check retries, how many requests run at once, output
  tokens and request timeout), following the earlier steps' pattern; and the
  plain version's field name and whether plain versions are written in their own
  text-only requests or with a chain's join.
- Plain versions send the document's text to the model and get it back again, so
  every run with `plain_text` on pays for about as much output as the document
  has text. The cost is unmeasured until the real runs.
- The outline request sends the whole PDF, so it costs about as much as the
  survey's request ($1.81 for GPF math's 120 pages in 0.3.0).
- KGForEdGlobal's KG stage can't read `document.json` as it is. An adapter built
  later on KGForEdGlobal's side would convert it.
- The step 3 design's statement that assembly follows the kept verdict and never
  uses the verifier's is replaced by the decision at a break whose judgments
  differ (`AC-027`).
- The real runs of 2026-12-01 measured assembly's requests: the six default runs
  spent $1.55 on assembly (3 `joiner`, 6 `outliner` and 10 `simplifier`
  requests, each passing on the first attempt, with 3 chains in 32 breaks)
  against $7.76 estimated before their page files existed and $3.56 once their
  verdicts existed. Translation's estimates ran about twice its spend and stay
  as they are.
- Page files made before page extraction records each description's language are
  not reused, so every output folder made before, those of the real runs
  included, extracts its pages again, and page-break verification and assembly
  follow. The real runs for `AC-075` to `AC-077` are made again, about $20 at
  the 2026-12-01 runs' spend.
- With the pauses on, a new PDF takes four runs (survey, page extraction,
  page-break verification, assembly), and five with translation on, unless the
  user turns pauses off.
- Architect decides, with names left for the user's approval: how a verdict
  names the cells that go on past a break, how a page file names the pictures a
  cell shows, and which images the hint of `AC-112` counts, such as a size below
  which an image is not a picture.
- The prompt versions stay at 1, so page files and verdicts made before these
  fixes are reused unless a run sets `overwrite` or the design makes them fail
  to load. The reruns for `AC-111` need page files and verdicts made with the
  fixes on the pages concerned.
- Architect decides, with names left for the user's approval: the number for
  `AC-114` from the provider's documentation, whether assembly's other requests
  share the outline's limit, as one `advanced.assembly.max_output_tokens` does
  today, and the timeout and request form for `AC-115`.
- A higher limit raises the "at most" figure and the `max_cost` reserve of each
  request it covers, but not what a request spends.
- A change of the limit asks every saved assembly answer again while the design
  counts the limit among an answer's inputs, as it does now. The CAPS Grade 3
  run for `AC-117` can reuse the 2026-12-03 rerun's survey, page files and
  verdicts, and would then pay for assembly again, about $5 to $8.
