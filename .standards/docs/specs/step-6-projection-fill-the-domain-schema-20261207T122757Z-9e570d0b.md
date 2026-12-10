<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Technical Design: projection, and requests too long for one context window

## Context

- Scope:
  `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (`AC-001` to `AC-036`, `AC-038`, `AC-041` to `AC-050`, `AC-052` to `AC-056`;
  `AC-037`, `AC-039`, `AC-040` and `AC-051` retired). Design mode: feature.
  Projection is a new step after the domain schema. It reads `document.json`
  (`DocumentFile`) and `schema_notes.json` (`SchemaNotesFile`) from the output
  folder, fills the schema in use, and writes `domain.json` and a coverage
  report.
- This revision corrects the rules the final review's real runs on the Japanese
  gazette, the Pulaar guide, IMNCI and the Afrikaans workbook showed wrong
  (`.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md`,
  `F-005` to `F-008`): content printed before its record's heading or in a
  window that sits in another section (F-005), content printed only in page
  furniture (F-006), a required value the window holds but leaves out (F-007),
  and records merged through a heading their windows only cite as context
  (F-008). The rules F-001 to F-004 corrected stand, as do work items 10 and 11
  (a run finishes on a PDF whose request passes the model's context window;
  `PromptPair` in every `prompts.py`) and the reading of an array's keys under
  `anyOf` kinds that key it differently.
- DEV-021 then showed two cases the `shape` rules left open (development plan,
  DEV-021 progress): which `anyOf` kinds a record only the window gives must
  meet, since an answer's walk does not choose kinds by `required`, and whether
  a way down with nothing at its end, such as the IRS 1040A fixture's
  `{"dependents": []}`, passes. **Checks** settles both.
- The user's rework after the reruns on that code (`STATE.md` frame 3) adds
  three projection corrections, the heading's field on the record holding a list
  or table (`AC-056`), and work item 12 (`AC-052` to `AC-055`):
  - Pulaar run `20261209T211616Z-62f6d27c`: the window `part:u-p0046-004` (Leçon
    7's contents table, placed at `/$defs/lesson_block/properties/contents`) had
    both neighboring lessons' headings as context (`u-p0045-016`, `u-p0046-005`;
    the rebuilt window's text hash matches the run's), but its lesson record
    cited only the table, so the table keys a lesson of its own. The step window
    `section:u-p0145-005` (`/$defs/step`) cited the activity heading
    `u-p0144-025` on its lesson record, not the lesson's `u-p0144-023`. Nothing
    checks which heading a record above the target cites.
  - Sorting by earliest citation: IMNCI's chart sections sort by the parent
    heading each copies from its context, the two-column table of contents (one
    unit) by row-major cell order, and Pulaar lessons by the page tabs they
    cite. Replaying the saved answers without the sort puts IMNCI's 182 sections
    and Pulaar's 337 lessons in their headings' order, and the table of contents
    in the order the model gave (left column, then right). Within one window the
    model's order can still differ from the units' order (Afrikaans week 8's
    `other_text`, one window, lists a table's text before the figure that comes
    before it in reading order).
  - Wolof math run `20261209T231636Z-58ed8d2b`: the notes place each
    "Apprentissages ponctuels — …" section at
    `/properties/domains/items/properties/punctual_learning`; the answers that
    copied its heading into the domain's `punctual_learning_heading` were sent
    back by the way-down rule, and the field is `null` in all four domains.
  - Work item 12: the user's test of the bilingual and two-place rule
    (`pydelity-output/real-0.6.0d/schema-rule-test.yaml`) took the Afrikaans
    guide's `values_differ` conflicts from 47 to 0. gpf_reading's notes place
    "Contributors", "TABLE 3…", "TABLE 4…", "APPENDIX C…" and "TABLE 5…" at
    array items whose schema has no field for the heading, so four answers cite
    nothing (`window_uncited`) and "TABLE 5…" became Grade 1's title.
    `proposer_instructions(None)` is also the verifier's rules.
  - The user then narrowed the heading's field to an `x-verbatim` string field
    (`AC-056`, replacing `AC-051`): a heading field that is not an `x-verbatim`
    string, which a user's or edited schema may give, is a non-goal and is
    filled only as before.
- The user's rework before steps 9 and 10 were built (`STATE.md` frame 3)
  clarifies the proposal rules. The Afrikaans test's proposal
  (`pydelity-output/real-0.6.0d/schema-rule-test/afrikaans_math_grade_1_term_1`)
  has no field for a week's label: the default proposal's `weeks[].week_label`
  was filled from the WEEK N page tabs (24 citations), while the test cites a
  tab once. Its descriptions send values printed twice to one record (the term
  plan's week topic "fills weeks[].title_* instead"), and "WEEK 2" is also
  printed in the term plan and in each day's header, so the two-place clause
  likely took the week record's field away. A heading printed above a list is
  often also the title of the record that holds it (the Wolof guide's domain
  heading above its table is the domain's `name`), so the heading clause adds a
  field only for a heading that has none.
- A second rework before those steps were built (`STATE.md` frame 3) settles
  where projection puts such a heading. gpf_reading's "TABLE 5…" section holds
  only its heading, with the grades as its subsections, and is placed at
  `grade_descriptor_tables/items`, an array keyed by `grade`. Its window's
  context holds the next record's heading ("GRADE 1"), so the saved answer
  (`window-7221630fb43a248d.json`) gave a Grade 1 item, its `grade` copied from
  "GRADE 1" and its `title` from "TABLE 5…". That window comes first, so its
  title is Grade 1's and Grade 1's own title is only in `values_differ`. Such an
  item passes every check, so a heading field on the root alone does not stop
  it.
- A third rework narrows that rule to the heading alone. The gazette's "政令"
  window holds a category heading printed above the cabinet orders and the
  promulgation of the first order; its saved answer
  (`window-c4f854c4c15b9224.json`) gives an item keyed by the next order's
  number from the context (`u-p0000-009`) that holds the promulgation, which is
  the F-005 fix. A rule that made no item keyed from the context there would
  drop the promulgation as soon as a proposal gives the root a field for "政令",
  and only the coverage report would show it. List headings followed by text of
  their own are common (26 in the Afrikaans run, 14 in IMNCI, 6 in CAPS, 4 in
  gpf_reading, 2 in the W-9).
- A fourth rework keeps such headings as their records' titles. Each of those
  sections is a record of its own: the W-9's "General Instructions", in
  `instructions` keyed by `heading`, holds two paragraphs of introduction, and
  its subsections name it as their `parent_heading`. Read literally, the heading
  clause would give the root a field for it, since it is printed above its
  subsections, and projection would then keep it out of its record and key the
  introduction from the next heading in the context ("What's New"), as gpf's
  "TABLE 5…" took Grade 1's title. The sections the clause is for print no text
  of their own: gpf_reading's "Contributors", "TABLE 3…", "TABLE 4…", "TABLE 5…"
  and "APPENDIX C…" and the Wolof guide's "Apprentissages ponctuels — …" are
  followed directly by their subsections' headings.
- What the runs show: the gazette's notes place a category heading section
  ("政令") at the cabinet orders' items, before the subsection that prints the
  order's number, and place the running header and masthead (page furniture) at
  `issue` by their own `parts` entries. The Pulaar guide's notes place 335
  lessons at `lesson_blocks/items`, 485 activity subsections at
  `/$defs/activity` and one contents table, printed at the top of a page before
  its lesson's heading and so in the previous section, at
  `/$defs/lesson_block/properties/contents`; the week, day and lesson numbers
  are printed only in page-header tabs that no entry places, and a tab at a
  page's top has the previous section in its `section_path`. IMNCI's notes place
  182 sections, chapters and their subsections alike, at `chart_sections/items`,
  whose items are told apart by places. Projection requests leave out figure
  descriptions, which the domain schema's evidence pack gives and which its
  schemas ask for (the Pulaar `illustration`'s required `description`).
- Nearest analogues (`.standards/CONTEXT.md`, **Nearest Analogues**): the domain
  schema step (`proposing/`) for streamed requests, output validators with
  `ModelRetry`, answer files by fingerprint, the opt-in verifier and review
  issues; assembly and translation for many concurrent requests under a
  semaphore with per-answer reuse; assembly's "model points, code copies".
- The notes may fail their own checks (a section given twice, a path that names
  no schema node), the schema may be a proposal still failing checks or a user
  schema keyed by unprinted fields, and `document.json` may keep earlier
  failures. Projection reads `issues` and `checks` rather than assume the shape,
  and treats no property name, `other_text` included, as special.
- Below the root, the accepted subset lets a node leave `type` out, so an object
  may be described only by `properties`, `required` or `additionalProperties`,
  or only through `$ref` and `anyOf`. Records often sit under `anyOf`: a
  nullable record (a `$ref` or `null`), or one of several record kinds, whose
  choices may be open. `check_keys` asks `x-key` only of arrays whose items are
  typed objects, so an array of `anyOf` records may have none. A kept proposal
  may still hold keyword values the subset does not allow, such as an unknown
  type name. Notes paths are JSON Pointers to schema nodes, `$defs` entries
  included (`/$defs/Topic/properties/subtopics/items`).
- Requests that carry the whole PDF today: the survey and its verifier
  (`surveying/llm.py`, through `attach_pdf`), assembly's outline and its
  verifier, and the domain schema's proposal, mapping and verifier (through
  `assembling/llm.py::run_with_pdf`). A chain request carries one image per page
  it spans. Nothing in pydelity knows a model's context window. PydanticAI 2.69
  raises a provider's context-window rejection as
  `ModelContextWindowExceededError` (an HTTP 400 that is also a
  `ModelHTTPError`) for Anthropic (`prompt is too long`) and OpenAI
  (`context_length_exceeded`); `LedgerModel._provider_error` turns it into
  `ProviderError` today, and a rejected request is neither recorded in
  `cost.jsonl` nor retried.
- The evidence pack (`proposing/prompts.py::evidence_pack`) already holds every
  printed text of every unit and furniture piece, so the PDF adds only what the
  page looks like to the domain schema's requests. The outline's text holds only
  headings, contents-page units, bookmarks and the survey's profile.
- `LedgerModel._upper_bound` holds `max_cost` for each document part of a
  request at the context PDF's page count, each image at the profile's image
  tokens, and text at characters over `PROMPT_CHARS_PER_TOKEN`.
- Project references: none (`.standards/project-references/` does not exist).
- User style for this design: `tony` (no backwards compatibility). What stops
  working is listed under **Risks and Follow-up**.

## Decision

1. **Windows by record.** Code places every unit of the reading flow by the
   notes' rule, and a page furniture unit only when the notes place it by its
   own entry or a box's. Within a section, a unit whose entry's path lies inside
   another entry's path joins that entry's window, so one window holds a whole
   record. Windows are split at unit boundaries above `WINDOW_CHARS` (60,000)
   printed characters. One projector request fills each window. Windows are
   independent, so they run concurrently and resume one by one.
2. **Text only.** A projector request carries document.json's printed text, with
   a place reference on every unit, list entry, table row and cell, and each
   figure's description, which is not printed and is never copied or quoted. Its
   context gives the page furniture printed on the window's pages, which an
   answer may take values from. It carries no PDF, page image, plain version or
   translation.
3. **A fixed answer envelope, with the domain's answer form in the prompt.** The
   provider's output type is one fixed Pydantic model whose `value` is free
   JSON: prompted on Anthropic, native with `strict` off on OpenAI. The
   domain-specific shape travels as text in the request (the "answer form",
   derived from the schema in use), and code checks the answer against it.
4. **Model points, code copies.** Each `x-verbatim` string is a copy of a place
   or a quote with the places it comes from. Every other JSON object of an
   answer is a record that cites its places.
5. **Each answer holds the root, with keys on the way down.** Code merges every
   answer by key path, so no request waits for another.
6. **Code checks, merges and reports; it decides no content.** An answer gives
   the window's content at the window's node or inside it, and above it only the
   way down, except that the record holding the window's node takes a heading of
   the window, copied or quoted, in a field it has for that heading, and no list
   item takes that heading or is made only to hold it; the window's other
   content still fills the item it belongs to. It may leave out any property its
   window does not give, `required` or not, except the key fields of a keyed
   item and, on a record only this window can give, a required property with no
   empty value (of one kind it fits, under `anyOf`). After the merge, a required
   property nothing gave gets the empty value its schema allows. Items told
   apart by places are identified by the places that set them apart from their
   siblings, among the window's own units at or below the window's node. Above
   it, an item is identified by the heading of the record it belongs to: one of
   its array's record headings in the window's context, which the answer must
   cite when the context holds one. Page furniture identifies nothing. Lists
   from several windows are combined, and a quote may hold or leave out a list
   marker.
7. **Provenance beside the value.** `domain.json` holds the filled instance in
   `value` and side tables of IDs, key paths, schema nodes and citations, with
   pages. The coverage report is a separate file.
8. **The usual step contract** for projection: settings, verifier, pause,
   `schema_only`, estimate, `max_cost`, reuse, review list, `run.json`,
   `report.html`, CLI and a sync/async Python pair.
9. **Too long is the provider's rejection, never a guess.** A request is too
   long only when the provider rejects it with a context-window error, which
   `ProviderError.context_window_exceeded` records. pydelity keeps no limit and
   counts no tokens ahead. A rejected request costs nothing and is not recorded.
10. **Steps that read how pages look keep them as pages, and steps that read
    content send text.** The survey reads a rejected PDF in page ranges, halving
    each rejected range. Assembly joins a rejected chain in windows of pages
    that overlap by one page, halving each rejected window. Both go in reading
    order, each request carrying forward what the earlier ones decided, so the
    model keeps the answer consistent and code only concatenates. The outline,
    the domain schema and their verifiers resend a rejected request with no PDF
    and the document's text, and list the pages they did not see.
11. **Shared `PromptPair`.** `OutlinePrompts`, `PlainPrompts` and
    `TranslationPrompts` are replaced by `PromptPair`; no request text changes.
12. **Array order from the units each item gives, then the model's order.**
    Items follow the first unit of the content their windows gave them, never a
    heading copied from context or a page tab. Items that start in the same unit
    keep the merge order, which within one answer is the model's: only the model
    can read the columns of a table in order.
13. **Two proposal rules, written once.** The proposal's default instructions
    give text printed in more than one language a field per language, say in a
    description which printed place fills a value printed twice, and give a
    heading printed above a list or table its own field on the object holding
    it. Its verifier reads the same instructions. Nothing checks these rules:
    the model decides the schema.

Names for the user's approval before the build step that creates them: the issue
names `window_uncited` and `pages_as_text`, the output fields `pdf_survey.json`
`ranges` and chain answer files' `windows`, and
`ProviderError.context_window_exceeded`. No later revision adds a setting, CLI
option, file, folder, output field or issue name. Names approved earlier stand:
the step noun `projection`; `advanced.projection.*` and `schema_only`
(`--schema-only`/`-so`); `domain.json` and `domain_coverage.json`; `projection/`
with answer files `window-<16 hex digits>.json`; `project` and `aproject`;
`Config.projection_model` and `Config.verify_projection`; the agent `projector`;
`ProjectionError`; and the check and issue names below.

## Acceptance Coverage

- `AC-001`: **Placement and windows**: the code rule matches `SchemaNotesFile`'s
  docstring, only placed units of `document.units` and page furniture the notes
  place by its own entry or a box's are sent, and each unit's line names the
  node its own entry gives when it differs from its window's; the keyed-record
  context, and the `shape` rule that keeps an answer's content at or below the
  window's node, so that each unit fills the node its entry gives; the
  record-heading rule of `citations`, so that content placed in a record's part
  joins that record.
- `AC-002`: the `shape` check per answer, which sends back a record only the
  window can give that leaves out a required property with no empty value of
  every `anyOf` kind it fits; figure descriptions in the window lines; the fill
  of required properties under **Merge**; whole-tree validation with
  `domain_invalid` issues, a value under `anyOf` that fits no choice being
  reported where its closest choice fails; `domain.json` is written in either
  case.
- `AC-003`: every JSON object of an answer other than a copy or a quote is a
  record with the citation property (**Answer form**, **Walking an answer**);
  copy/quote citations; the `objects` and `strings` tables; the `citations`
  check. An empty value the fill gives cites nothing.
- `AC-004`: place references, page furniture included, and the `places` check on
  every citation, copy and quote the walk finds, with retries and kept failures
  listed.
- `AC-005`: copy and quote forms; the `verbatim` check against the cited places'
  printed lines, markers included, under **Checks**.
- `AC-006`: `strings[].whole` with `plain`, `translation` and
  `translation_plain` copied from the place's `Text`, `null` otherwise.
- `AC-007`: `Citation.pages` from the place's sources.
- `AC-008`: window fingerprints cover printed text only; `domain.json` is merged
  again from saved answers when `document.json` changes, with no request.
- `AC-009`: key paths and IDs under **Merge**, unique within each array.
- `AC-010`: keyed array merge, by key fields only where every array merged at a
  location gives the same `x-key`, records merged item by item, lists of other
  values combined, `null` giving way to a value, `values_differ` issues for the
  rest, under **Walking an answer** and **Merge**.
- `AC-011`: identifying places for items told apart by places, under **Merge**:
  at or below the window's node, places in the units of the window's entry only;
  above it, the record headings of its array that it cites (**Placement and
  windows**), which `citations` requires when the context holds one; page
  furniture never.
- `AC-012`: array order under **Merge**: the first unit each item's windows gave
  it, then the merge order, which keeps the model's order within an answer.
- `AC-013`: `domain_coverage.json` under **Coverage report**, on places of the
  reading flow only; page furniture, sent or context, is never in it.
- `AC-014`: `domain_coverage.json` under **Coverage report**, with `sent_back`
  records in answer files for verbatim retries.
- `AC-015`: the fixed envelope (Decision 3); the answer form transform; and
  **Walking an answer**, which applies every node and every fitting `anyOf`
  choice, and tells an array's items apart by places when the kinds a record
  fits key it differently. Projection never writes a schema file.
- `AC-016`: tolerant placement, no special property names, keyword values the
  subset does not allow ignored, a merge that never raises, `null` copies for
  missing plain versions and translations, and the fill and keyed-record context
  (through `$ref` too) for schemas whose records no entry reaches or whose
  record content sits in another section.
- `AC-017`: `run_agent` maps refusals, used-up output tokens and unusable
  answers to `ProjectionError`; walking, checks, the merge and the fill never
  stop a run.
- `AC-018`: freshness rule under **Pipeline**.
- `AC-019`, `AC-021`: `ProjectionConfig` and `Config.projection_model` under
  **Settings**; instructions reach the projector and its verifier only.
- `AC-020`: per-window verifier under **Requests**.
- `AC-022`, `AC-023`: pause and `schema_only` rules under **Pipeline**.
- `AC-024`, `AC-025`: estimate rules under **Pipeline** and
  `estimate_projection`; requests built on the run's `SpendGuard`.
- `AC-026`: fingerprints and reuse under **Answer files and reuse**.
- `AC-027`, `AC-028`, `AC-029`, `AC-030`: **Pipeline**, **Python API and CLI**
  and **Report** contracts.
- `AC-031`, `AC-032`: generated reference pages and the guide under **Docs**.
- `AC-033`: test seams under **Test seams**; the tests themselves are
  Tester-owned.
- `AC-034`: no architectural impact beyond the repository's existing gates;
  satisfaction depends on implementation, Tester's coverage and CI.
- `AC-035`: prompts, defaults and code paths name no document type, language or
  writing direction; list markers come from `document.json` and Unicode
  categories, not word lists.
- `AC-036`: no architectural impact; a convention for Developer and Documenter.
- `AC-038`: no architectural impact; the user's review and acceptance of real
  runs, with spend from `cost.jsonl`, in a later phase.
- `AC-041`: `pages_as_text` issues under **Text in place of PDF pages**.
- `AC-042`: the stop under **Text in place of PDF pages**.
- `AC-043`: holds and reuse under **Spend and reuse of split requests**.
- `AC-044`: no architectural decision beyond this design's contracts, which the
  docs describe; Documenter's work under **Docs**.
- `AC-045`: test seams under **Test seams**; the tests are Tester-owned.
- `AC-046`: no architectural impact; the user's review and acceptance of a real
  long-PDF run in a later phase.
- `AC-047`: **Survey in page ranges**.
- `AC-048`: **Text in place of PDF pages**.
- `AC-049`: **Chains in windows of pages**.
- `AC-050`: **Prompt classes**.
- `AC-056`: the heading exception to the way-down rule under **Checks**, the
  projector's instructions under **Requests**, and the copy or quote's citations
  in `strings`. A copy or quote exists only at an `x-verbatim` string node
  (**Answer form**), so the exception covers exactly the fields `AC-056` names;
  a heading field that is not an `x-verbatim` string is the scope's non-goal and
  still fails the way-down rule there.
- `AC-052`, `AC-053`: **Proposal rules**.
- `AC-054`: no architectural decision beyond **Proposal rules**, which the guide
  describes; Documenter's work under **Docs**.
- `AC-055`: no architectural impact; the user's review and acceptance of real
  runs with the default instructions, with spend from `cost.jsonl`, in a later
  phase.

## Components

- `src/pydelity/projecting/` (the step's package):
  - `places.py`: place references, page furniture included, each place's printed
    texts and printed lines, `Text`s, pages and reading-order position; the
    placement rule, for page furniture too; each array's record sections;
    windows, their per-unit nodes, their context (headings, keyed-record
    headings and page furniture) and their record headings.
  - `prompts.py`: `PROMPT_VERSION = 1`, the answer form transform, window lines,
    projector and verifier instructions, request text.
  - `schemas.py`: the answer envelope, verifier verdict, answer file,
    `DomainFile`, `DomainCoverageFile` and their parts.
  - `validators.py`: the one walk, the subset instance validator, the comparison
    forms, and the `shape`, `places`, `citations` and `verbatim` checks.
  - `merging.py`: resolving copies and quotes, the merge, item identity, the
    fill, key paths and IDs, ordering, whole-tree validation and the coverage
    report.
  - `agents.py`, `llm.py`, `projection.py`: requests, reuse, concurrency, answer
    files and writing outputs.
- Requests too long for one context window:
  - `errors.py` and `providers/ledger_model.py`: the context-window flag on
    `ProviderError`, and a ledger context that carries the PDF part a request
    attaches (a page range's own page count).
  - `utils/pdf.py`: cutting a page range out of the PDF, on the `PdfWorker`.
  - `surveying/` (`survey.py`, `llm.py`, `prompts.py`, `schemas.py`,
    `validators.py`): page ranges, carrying forward, checks bounded to a range,
    `PdfSurvey.ranges`.
  - `assembling/` (`assembly.py`, `chains.py`, `llm.py`, `prompts.py`,
    `schemas.py`, `validators.py`): chain windows with continued units, chain
    checks bounded to the pages so far, the outline's text form.
  - `proposing/` (`domain_schema.py`, `llm.py`, `prompts.py`, `schemas.py`): the
    text form of the proposal, mapping and verifier requests.
- Proposal rules: `proposing/prompts.py` (`proposer_instructions`).
  - `review.py`: `pages_as_text` and `window_uncited`.
- Prompt classes: `assembling/prompts.py`, `translating/prompts.py` and their
  callers (`assembling/llm.py`, `assembling/assembly.py`, `translating/llm.py`,
  `translating/translation.py`).

## Interfaces and Contracts

### Places

- A place is a unit of `document.units` or `document.furniture`, or a list
  entry, table row or table cell within one. References: a unit by its ID
  (`u-p0003-007`); a list entry by its `UnitEntry.id` (`u-p0003-007.2`); a table
  row as `<unit id>/r<row>`; a cell as `<unit id>/r<row>/c<cell>`. Rows count
  from 0 in `table.rows`, and a cell is its position in its row's list of cells,
  from 0.
- A place's printed texts, in order: a text, code or formula unit's `text`; a
  list's entry texts; a table's cell texts row by row; a row's cell texts; a
  cell's or entry's text; a figure's `figure.text` (never its description); a
  field's `prompt`, `value` and `options`. `null` texts are skipped. A place's
  text is its printed texts joined by line breaks, and a copy gives it.
- A place's printed lines are its text with each list entry's line starting with
  the entry's `marker` and a space, when `document.json` records a marker. Only
  the `verbatim` check reads them.
- A place's pages: a unit's `pages`; an entry's or cell's sources' page indexes;
  a row's cells' sources' page indexes; each falls back to the enclosing place's
  pages when it has no sources. Pages are 0-based.
- Reading-order position: the unit's index in `document.units`, then the entry's
  or row's index, then the cell's index; a whole unit sorts before its parts. A
  page furniture unit sorts just before the first unit of the reading flow whose
  first page is its own first page or a later one (after every unit when there
  is none), and furniture units that meet at one place keep their
  `document.furniture` order. So a page's header sorts at the start of that
  page's content, for array order, window order and the keyed-record headings
  alike.

### Placement and windows

- Each unit of `document.units` is placed by the first applicable rule, using
  the first entry that names a section or ID when the notes give it twice:
  1. a section's heading unit (an outline node's `unit`; the first node counts)
     goes with that section's entry;
  2. else its own `parts` entry;
  3. else the entry of the innermost box holding it that has a `parts` entry,
     walking `unit.container` and then each `DocumentContainer.container`
     upward, stopping at a box seen before;
  4. else the entry of its section, the last ID of `section_path`;
  5. else, with an empty `section_path`, `before_first_heading`.
- Outcome per unit: placed at a path; `left_out` (the entry gives no path, with
  its reason or `null`); `not_placed` (no entry applies); or `unknown_path` (the
  entry's path names no node of the schema in use). Only placed units are sent.
- Page furniture (`document.furniture`) is placed by rules 2 and 3 only, with
  the outcomes above: its own `parts` entry, else the entry of the innermost box
  holding it. A furniture unit whose section's entry or `before_first_heading`
  would place it is not sent to be filled: its `section_path` names the section
  where its page broke, not what it labels (a tab at the top of a Pulaar page
  has the previous lesson's section), and every running footer would join every
  record. Of the furniture units placed at one path, one whose printed text, in
  whitespace-free form, equals that of an earlier one in `document.furniture` is
  not sent either, so one copy of a repeated logo or header fills the node. A
  placed furniture unit that is sent joins windows like a unit of the reading
  flow, by its own `section_path`. Every furniture unit reaches the windows on
  its pages as context (below). Page furniture is never in the coverage report.
- A unit's section is the heading unit of rules 1, 4 and 5 (`null` before the
  first heading). A path holds another when it equals it or is a prefix of it
  that ends where a pointer segment ends (`/properties/a` holds
  `/properties/a/items/properties/b`, not `/properties/ab`). Holding is read on
  the pointers as written; a path inside a `$defs` entry is held only by paths
  inside the same entry.
- Window grouping: each placed unit goes to the window of its window entry. Its
  window entry is, among the entries that place units of the same section (the
  section's own entry, or `before_first_heading`, included), the one with the
  shortest path that holds the unit's own entry's path; on a tie, the section's
  own entry, else the entry whose first unit comes first in reading order. So a
  part entry inside a record that its section's entry places joins that window,
  and part entries of one section with the same path share one window.
- A window is the units one window entry gathers, in reading order. Its ID is
  the window entry's ID: `section:<heading unit id>`, `part:<id>` or
  `before_first_heading`. Its node is the window entry's path. Each unit whose
  own entry's path differs from the window's node is sent with that path (the
  unit's node). When a window's printed characters pass `WINDOW_CHARS`, it is
  cut at unit boundaries into consecutive chunks of at most `WINDOW_CHARS` (a
  larger unit is a chunk by itself); chunk IDs append `#<n>` from 1. Windows are
  ordered by their first unit's reading-order position.
- A window's context, in reading order, with no unit that is in the window:
  - the heading units named in its units' `section_path`s that are in the
    reading flow;
  - the keyed-record headings: for each array whose items hold the window's
    node, the heading unit of the nearest of its record sections before the
    window's first unit and of the nearest one after its last unit, when no
    section a unit of the window belongs to (its own or one in its
    `section_path`) is one of them, or, for an array told apart by key fields,
    always. This gives the model the keys and places of the records around
    content that sits outside them, such as a promulgation printed before its
    order's number, or a contents table printed before its lesson's heading. An
    array told apart by key fields here is one whose array node (the items node
    without its last segment) gives an `x-key` that names fields;
  - the page furniture printed on the pages of the window's units, every unit of
    `document.furniture` whose `pages` share one, in `document.furniture` order
    after the headings.
- The arrays whose items hold a node: each prefix of the node that ends in
  `/items` and is an array's `items` node; and, when the node lies inside a
  `$defs` entry, each `items` node whose `$ref` chain, or an `anyOf` choice's,
  leads to that entry, with the arrays whose items hold that `items` node in
  turn, stopping at an entry seen before. So the items of
  `/properties/lesson_blocks`, whose `$ref` is `#/$defs/lesson_block`, hold
  `/$defs/lesson_block/properties/contents`.
- An array's record sections: the sections, in reading order, whose entry's path
  is the array's `items` node or a node that node leads to through `$ref`, or
  through an `anyOf` choice and its `$ref` chain in turn, stopping at a node
  seen before. So the sections placed at `/$defs/activity` are record sections
  of every array whose items are `{"$ref": "#/$defs/activity"}`. Their heading
  units are the array's record headings.
- A window's record headings: for each array whose items hold its node (by
  `items` node), the array's record headings that are in the window's context,
  in reading order. `Window` carries them; the `citations` check and the merge
  read them by the `items` node of the array an item sits in.

### Requests

- Projector (agent `projector`, one request per window, streamed). The shared
  prefix is the projector instructions, `advanced.projection.instructions`
  through `with_user_instructions`, and the answer form, identical for every
  window of a run, followed by a cache point where the provider uses one. The
  window's text follows: a first line `Projection window <window id>.`, the
  window's node as a JSON Pointer, the window's heading path (the window
  entry's, from the notes' `heading_path`, `[]` before the first heading), which
  chunk it is when split, the context lines and the window lines. Lines are JSON
  as in `evidence_pack`, with `place` on each entry, row and cell, printed text,
  a figure's `description` (as the evidence pack gives it), and `node` on each
  unit line whose node differs from the window's. A page furniture line is a
  unit line like any other; its `role` says it is furniture.
- Answer envelope (`WindowAnswer`): `value: JsonValue`, the domain's root in the
  answer form with the window's content at the window's node or inside it, or
  `null` when nothing in the window fills it.
- Verifier (agent `verifier`, one request per window answer while
  `Config.verify_projection` is on). It sends the same request with the answer
  and the checks it still fails, and returns `WindowVerifierVerdict`. A
  correction is kept only when it passes every check; the verifier's problems go
  on the review list as `verifier` issues when its correction is not kept.
  Problem `ref`s name a JSON Pointer into the answer or a place.
- Requests run under an `asyncio.Semaphore` of
  `advanced.projection.concurrent_requests` through `StepModel` and `run_agent`,
  with `retries={"output": check_retries}`. `run_agent` raises `ProjectionError`
  for projection's model.
- Instructions say, besides what they say now: a unit line's `node` is where
  that unit's content goes; context may hold the headings of the records around
  the window, whose keys and places the answer may use for the record the
  window's content belongs to, and the page furniture printed on the window's
  pages, from which a field of the window's content may take its value and
  citation; above the window's node, give only the way down (citations, the
  property that leads down, and the key fields of an item told apart by key
  fields), and cite there the context heading of the record the window's content
  belongs to, which for a record of a list told apart by places is one of the
  headings of that list's records in the context; when the form gives the record
  that holds the window's node a field for a heading of the window, such as the
  heading printed above the list or table the window fills, that heading goes
  there, copied or quoted, and in no item of the list, and no item is made only
  to hold it; the window's other content still fills the item it belongs to,
  keyed from a heading in the context when that record's key is printed there,
  such as text printed before its record's heading; a figure's description is
  not printed text, so it fills a field that describes the figure but is never
  copied or quoted; leave out a field the window does not give a value for, even
  one the form marks required, but give the key fields of every item of an array
  told apart by key fields, and every required field with no empty value of an
  item at or below the window's node of an array told apart by places, and of
  everything inside one, for the kind it is when the form gives several; a quote
  may hold the marker that starts a list entry, leave it out, or be the marker
  alone. `PROMPT_VERSION` stays 1.

### Answer form

Built from a deep copy of `notes.domain_schema`, which projection never mutates
or writes:

- An object node is a node whose `type` is or includes `object`, or a node with
  no `type` that has `properties`, `required` or `additionalProperties`. `anyOf`
  choices and `$defs` entries are nodes like any other. Each object node gains
  the citation property, an array of place references, in `properties` and
  `required`. Its name is `$cites`, or when the schema names a property
  `$cites`, the first of `$cites2`, `$cites3`, … it does not name.
- Each node with `"x-verbatim": true` whose `type` is or includes `string`
  takes, in place of `string`, `anyOf` of `{"copy": <place>}` and
  `{"quote": <string>, "from": [<place>, ...]}` (both closed objects with every
  property required); its other types stay. An `enum` on such a node applies to
  the resolved string and is stated in its `description`.
- Each array with `x-key` gets a sentence in `description` naming its key
  fields, or saying that its items are told apart by the places they cite.
- Every `x-` annotation is removed. Every other keyword, `$ref` and `$defs`
  stays, so recursion and `anyOf` beside `type` reach the model as written.
- A copy resolves to its place's text, and a quote to its `quote` as given.

### Walking an answer

The checks, the merge, the fill and the validation of `domain.json` all walk a
value with the schema in use by these rules, through one walk in
`projecting/validators.py`.

- A value's nodes are the node it sits at, each node its `$ref` leads to, and
  the chosen choices of each `anyOf` among them, each with its own `$ref` chain
  and `anyOf` in turn. The value is checked against the keywords of each of its
  nodes. A property of an object is walked with every node that the object's
  nodes name it with in `properties`, and an item of an array with its nodes'
  `items`. A value that no node describes fits any value and is read by the
  record rule below like any other.
- An `anyOf` choice fits when walking the value with that choice alone finds
  nothing wrong. Every choice that fits is chosen.
- When no choice fits, the closest choice is chosen: of the choices whose `type`
  along their `$ref` chain admits the value's JSON type (a node with no `type`
  admits any; a verbatim string node admits an object as a copy or quote), the
  one whose walk finds the fewest problems, the earliest when tied. Its problems
  are reported where they are found, and its records are kept. When no choice
  admits the value's JSON type, one problem at the value says that it fits none
  of the choices, naming each choice's first problem, and the value's contents
  are read as values no node describes.
- At a location where a chosen node is an `x-verbatim` string node, a JSON
  object is a copy or a quote, never a record. Every other JSON object of an
  answer is a record. Its citation property holds its own citations and is never
  checked against `properties`, `required` or `additionalProperties`.
- A record's schema node is its innermost object node: the earliest chosen
  `anyOf` choice that is or leads through `$ref` to an object node, else the
  last object node along its `$ref` chain, else none.
- An array node is a node whose `type` is or includes `array`, or a node with no
  `type` that has `items`. An array's items are told apart by key fields when
  all of its array nodes give the same `x-key` and it names fields. Otherwise
  they are told apart by places: an `x-key` of `"position"`, array nodes that
  give different `x-key`s or none, an `x-key` of another form, or no array node.
  So when a record fits several `anyOf` kinds that key one of its arrays
  differently, or that key it in one kind only, that array's items are told
  apart by places, since the answer does not say which kind the record is. A
  kind that names no such property gives the array no node.
- The target is the outermost location where one of the value's nodes is the
  window's node; "at or below the target" covers it and everything inside it.
- A keyword value the subset does not allow is ignored as keywords outside the
  subset are. Walking never raises.

### Checks

`ProjectionCheckName = Literal["shape", "places", "citations", "verbatim"]`, in
that order, on every projector answer and verifier correction. Each check reads
what **Walking an answer** finds.

- `shape`: every value fits its nodes in the answer form (types, `enum`,
  `properties` with `additionalProperties: false`, `items`, `anyOf` by the
  choice rules, `$ref`, copy and quote forms). `required` is not enforced on an
  answer in general: a window gives only what it holds, and the merge and the
  fill complete the record. Three rules add to it:
  - Every record that is an item of an array told apart by key fields gives
    those fields, above, at or below the target.
  - The way down: outside every target, the answer gives no content. There, each
    value is `null`, a record or an array, apart from a record's citation
    property and the key fields of an item of an array told apart by key fields,
    whatever those hold. Any other value outside every target (a string, number
    or boolean, a copy or a quote) is a failure at its own JSON Pointer, whose
    message says that the window's content goes at the window's node or inside
    it and that above it the answer cites the context heading of the record the
    content belongs to. So `null`, an empty array and a record that gives only
    its citations pass there, as does `{"dependents": []}` for a window at
    `/properties/dependents/items` whose text fills no dependent.
  - Headings on the holding record: the record that holds a target is the
    nearest record above it in the answer (the domain record holding
    `punctual_learning`, or the root holding `contributors` for a window at
    `/properties/contributors/items`). A property of that record whose value is
    a copy or a quote whose places all lie in units of the window whose `role`
    is `heading` is not a way-down failure. No other content passes there: a
    plain string, a copy of a body unit, or a heading on a record further up
    still fails. The way-down message also says that the record holding the
    window's node takes a heading of the window in a field it has for it. No
    check finds a heading put in an item instead, or an item made only to hold
    it: such an item passes, and only the instructions keep the heading out of
    it.
  - Records only the window gives: in a window not cut into chunks, each item at
    or below the target of an array told apart by places, and every record
    inside one, gives each property that its nodes require and whose nodes allow
    no empty value by the fill's rule (under **Merge**). Its identifying places
    are the window's own units (under **Merge**), so another window joins it
    only from above its own target, through a context heading, where the
    way-down rule lets it give no content; no other answer gives that property.
    For this rule, each outermost such item is walked again with those
    properties counted as required, so an `anyOf` choice fits only when it has
    them too, and when no choice fits, the closest is chosen by the walk's rule.
    A record that fits several kinds therefore needs only what one of them
    requires: a paragraph `{"text": …}` that also fits a heading kind requiring
    `level` passes. Each property missing in that walk is a failure naming the
    record and the property; the walk's other problems are not. The answer's own
    walk, which the other rules and checks, the merge and `window_uncited` read,
    chooses its kinds as before. Other records, such as an item told apart by
    key fields, which another window can give with the same key, or a record
    above the target, stay as they are.
- `places`: every place the answer names (citations, `copy`, `from`) exists in
  `document.json` and is in the window or its context, page furniture included.
- `citations`: every record at or below the target, and every record that is an
  item of an array told apart by places, cites at least one place. Each record
  above every target that is an item of an array told apart by places also
  cites, among its own citations, at least one of the window's record headings
  for that array's `items` node (under any of its array nodes), when the window
  has any. The failure names the record's JSON Pointer and lists those headings
  with their text, saying that the record cites the heading of the record the
  window's content belongs to. An item at or below a target, and an item of an
  array told apart by key fields, has no such rule.
- `verbatim`: a copy names a place with exactly one printed text. A quote passes
  when its whitespace-free form is not empty and either it is a substring of the
  whitespace-free form of its cited places' printed lines joined by line breaks
  in reading order, or its comparison form is not empty and is a substring of
  the comparison form of those lines. So a quote of a marker alone, a quote that
  keeps an entry's marker, one that leaves it out, and a leading number such as
  `3.1` of `3.1 GRADE R` all pass. Its message shows the quote and the cited
  lines.
- Whitespace-free form: Unicode NFC, then every whitespace character dropped.
  Comparison form: Unicode NFC; at the start of the text and after each line
  break, leading whitespace and then one list marker followed by whitespace are
  dropped, a marker being a `UnitEntry.marker` that `document.json` records or
  one character of Unicode category `Pd`, `Po`, `Sm` or `So`; then all
  whitespace is dropped. No case folding. `whole` (under **`domain.json`**)
  compares comparison forms as before.
- A kept answer still failing a check is used, and each failure is a review
  issue with `step="projection"` and details naming the window, the JSON Pointer
  in the answer and the places.
- `window_uncited` (a projection issue, never sent back): a kept answer that
  cites none of its window's units (a `null` answer included) is listed, naming
  the window and its units, so content placed but not filled is on the review
  list as well as in the coverage report.

### Merge

- Kept answers (the verifier's correction where kept) are merged in window
  order. Each value is read as **Walking an answer** finds it: a record as an
  object, its citation property removed and recorded as its own citations; a
  copy or quote resolved to its string with its citations; an array item by
  item; any other value as given. A copy of a place that is not in
  `document.json`, and a JSON object at a verbatim string node that is neither a
  copy nor a quote, resolve to `null`. Every value remembers the windows whose
  answers gave it.
- Objects at the same location merge property by property.
- Two arrays at one location: when either holds a record, they merge item by
  item by the rules below, whatever node describes the items. Otherwise they are
  combined: the kept array's items, then each of the other's items that equals
  no item already kept (equal as JSON, and for a verbatim string also citing the
  same places). `[]` adds nothing. Arrays never conflict.
- The arrays merged at one location are told apart by key fields only when every
  one of them that holds a record is told apart by the same key fields in its
  answer's walk. Otherwise their items, the kept ones included, are told apart
  by places from then on. An array that holds no record does not change this.
- Items told apart by key fields: records whose key values are equal are one
  item, within and across answers. String keys compare by key form (NFC,
  whitespace runs as one space, trimmed); other values by canonical JSON. A
  record missing a key field is told apart by places.
- Items told apart by places (an array not told apart by key fields by the rules
  above, or a record missing a key field):
  - An item's own places are its citations plus its own verbatim strings'. The
    places that can identify it are, for an item at or below its answer's
    target, those in the units of its window's entry (every chunk of it: a unit
    or a place within one). For an item above the target, they are the window's
    record headings for its array that it cites, when the window has any for
    that array; otherwise, as for an array no section is placed at, the places
    in the units of its window's entry and the heading units of the window's
    context. A place of page furniture, in the window or its context, never
    identifies an item. Its identifying places, computed within its answer, are
    those of its own places that can identify it and that no other item of the
    same array in the same answer also has among its own.
  - So a record at its window's target, such as an IMNCI chart section, is told
    apart by its own heading and content, never by a chapter heading it copies
    from its context, and a record above the target, which a nested window gives
    only to lead down (a Pulaar lesson above an activity's or a step's window,
    or above its contents table's part window), joins its record by that
    record's heading, which `citations` makes it cite. An activity's heading or
    a chapter's heading it also cites joins nothing at the lesson's level. A
    later chunk's record joins the first chunk's by the section heading the
    first chunk holds. Page furniture, such as a page tab two records on one
    page both cite, joins nothing.
  - Items from the same answer never merge with each other: the model gave them
    apart.
  - Going through the items in order (the kept items first, then the given
    answer's), an item joins the first group whose identifying places overlap
    its own and which holds no item from a window the item came from; else it
    starts a group. A group's identifying places and windows are its items'.
  - An item with no identifying place, such as each of several list items that
    cite only one shared cell, merges with nothing.
- `null` and another value at one location are one: the other value is kept,
  with its citations, and no conflict is raised.
- Any other two values at one location (scalars, differing types) are one when
  equal (canonical JSON). Otherwise the earliest window's value is kept, with
  its citations, and a `values_differ` issue names the object ID, the property,
  and each value with its window and citations.
- Fill: after the merge, every record of `value` gets, for each property one of
  its object nodes requires and no answer gave, the empty value its schema
  allows: the first of `null`, `[]`, and an object made by this same rule from
  its own required properties, that validates at that location. A property whose
  nodes allow none of these stays missing and is reported by validation. When no
  answer fills anything, `value` is the root's empty value by the same rule, or
  `null` when it has none. An empty value cites nothing; an empty object is
  listed in `objects` with no citations. The rule stops at a `$ref` already
  followed on the way down.
- An object's citations in `domain.json` are its merged own citations plus its
  verbatim strings', in reading order; when that is empty, those of the objects
  inside it.
- Order. The merge order of an array is the order its items first appear:
  answers in window order, each answer's items in the order it gives them, and
  an item merged into an earlier one at that one's place. An item's ordering
  places are, for each answer that gave it or an item merged into it, its own
  places there that can identify it (by the rule above, for records and verbatim
  strings alike), and the places of page furniture among that window's units
  that it cites. Its ordering unit is the earliest unit, in reading order, that
  holds one of them; with none, the earliest unit holding one of its citations.
  Every array is sorted, stably from its merge order, by its items' ordering
  units; items with no citation go last, in merge order. So items that start in
  the same unit, such as the entries of a two-column table of contents or the
  rows of one table, keep the model's order, and an item never moves for a
  heading it copies from context or a page tab its window does not hold.
- Key path: from the root, each property name, then for an array item a key
  object: `{field: value}` with key-form values for key fields;
  `{"$place": <earliest identifying place>}` for an item told apart by places,
  or `{"$place": <earliest own place>}` when it has no identifying place;
  `{"$index": <n>}` for an item with no place. When two items of one array get
  the same key object, each of them gets `"$n"`: its 1-based position among them
  in the sorted array. ID: canonical JSON of the key path
  (`utils/fingerprints.canonical_json`), such as
  `["grades",{"grade":"Grade 3"},"terms",{"$place":"u-p0042-003/r2"}]`; the root
  is `[]`.
- The merged and filled `value` is validated against the schema in use by the
  subset validator through the same walk, `x-` annotations ignored. Each failure
  is a `domain_invalid` issue with the instance and schema pointers.
- The merge never raises on a kept answer that fails its checks. `value` never
  holds a citation property or a copy or quote form.

### `domain.json` (`DomainFile`, `schema_version` `"1.0"`)

- `value`: the filled instance.
- `objects`: one per object in `value`, in pre-order: `id`, `key_path`,
  `pointer`, `schema_path` (`null` when no object node describes it),
  `citations`.
- `strings`: one per `x-verbatim` string: `pointer`, `citations`, `whole`, and
  `plain`, `translation`, `translation_plain`. `whole` is true for a copy, or a
  quote citing one place with one printed text whose comparison form it equals;
  only then are the three copied from that place's `Text`, else `null`.
- `Citation`: `place`, `pages`.
- Also `translation_language`, `domain_schema` and `schema_source` from the
  notes, `answers` (`AnswerRecord`s, kind `window`, `target` the window ID),
  `issues`, `verified`, `inputs` (`document_sha256`, `notes_fingerprint`, each
  window answer's fingerprint in window order, `prompt_version`), `fingerprint`,
  `pydelity_version`, `projected_at`.

### Coverage report (`domain_coverage.json`, `DomainCoverageFile`)

- `domain_fingerprint`: the fingerprint of the `domain.json` it describes.
- `sections`: one per section with listed places, in reading order, then the
  text before the first heading: the heading unit ID (`null` before the first
  heading), `heading_path` and `places`.
- A listed place: `place`, `pages`, `text`, `reason` (`left_out`, `not_placed`,
  `unknown_path` or `uncited`), the entry's `reason` for `left_out`, the unit's
  own entry `path` for `unknown_path` and `uncited`, and the `window` for
  `uncited`.
- A place counts as cited when a value cites it or a place holding it. For each
  uncited unit, the report lists the unit when nothing in it is cited, else its
  uncited entries, or for a table its uncited rows and, in a row with a cited
  cell, its uncited cells. Places with no printed text are skipped.
- `verbatim_retries`: each answer sent back whose failures include `verbatim`:
  window, agent, attempt and the `verbatim` failures.
- `conflicts`: each `values_differ` issue's object ID, pointer, property and
  values.

### Answer files and reuse

- `projection/window-<16 hex>.json` (`WindowAnswerFile`, kind `window`) through
  `utils/answers.py`: `answer`, `answered_at`, `attempts`, `checks`, `sent_back`
  (each answer sent back: agent, attempt and failures by check), `fingerprint`,
  `inputs`, `verification` and `kept`.
- Window fingerprint (`WindowInputs`): node, heading path, the window and
  context text as sent (the lines with their printed text, figure descriptions
  and unit nodes, page furniture included, without the window ID line), the
  answer form's SHA-256, model, `check_retries`, `effort`, `max_output_tokens`,
  instructions, `PROMPT_VERSION`. Plain versions, translations, concurrency,
  timeouts and `verify` are not in it.
- A window with a matching saved answer makes no request; with the verifier on
  and no saved review, only the review is asked. `domain.json` and the coverage
  report are reused when `domain.json`'s fingerprint matches, `overwrite` is
  off, and the verifier state fits; otherwise they are merged again from the
  answers, with requests only for windows with no saved answer. `overwrite`
  empties `projection/` and redoes the step.

### Settings

- `ProjectionConfig` at `advanced.projection`, extra keys forbidden:
  `check_retries` 2 (0–5), `concurrent_requests` 8 (1–32), `effort` `high`,
  `instructions` (blank unset), `max_output_tokens` 128,000, `model`,
  `request_timeout_seconds` 3,600, `verify` `null`.
- `DEFAULT_PROJECTION_MODEL = "anthropic:claude-opus-5-5"`;
  `Config.projection_model` and `Config.verify_projection` as the other steps'.
- `Config.schema_only: bool = False`: end the run once the domain schema is
  made. With `document_only` also set, the run ends after `document.json`.
  `project`/`aproject` ignore both.

### Pipeline

- Step order ends `…, schema, projection`; `StepName` gains `projection`;
  `IssueName` gains `ProjectionCheckName` and
  `ProjectionIssueName = Literal["values_differ", "domain_invalid", "window_uncited"]`.
- Pause: with `pause` on, the run stops before projection when the domain schema
  asked its proposer or mapper in this run; its verifier alone does not pause.
- Freshness: projection is `skipped` when the run has no current
  `document.json`, or no notes whose `inputs.evidence_sha256` equals
  `evidence_pack(document).sha256`. Every entry point runs the domain schema
  step before projection.
- Estimate: projection is included when it follows with no pause before it, and
  left out when the run would pause before projection or end before it.
  `estimate_projection` prices each window request's characters, an output
  estimate per window capped at `max_output_tokens`, the verifier only when it
  runs, and every check retry in the request count. Constants are Developer's,
  unmeasured.
- Spend: projection's model comes from `_step_model` on the run's guard with no
  PDF, so `max_cost` holds each request's input plus `max_output_tokens`.
- `run.json`: step `projection`, outputs `projection/`, `domain.json`,
  `domain_coverage.json`; status `reused` when `domain.json` is reused.
  `cost.jsonl`: agents `projector` and `verifier`, `target` the window ID.
- `RunResult` gains `domain` and `domain_coverage`; `load_run` returns them only
  when they match the current `document.json`, notes and each other.
- The `missing_page_files` warning names projection among the skipped steps.

### Python API and CLI

- `project`/`aproject(pdf=None, *, allow_over_max_cost=False, config=None, **settings) -> DomainFile | None`
  run or reuse every earlier step and projection with `pause` off and never ask.
  `run`/`arun` include projection. `ProjectionError`, `DomainFile` and
  `DomainCoverageFile` are exported.
- CLI: a default run includes projection; `--schema-only`/`-so`; the summary
  names projection's outputs and counts; `ProjectionError` is shown like the
  other step errors.

### Report

- `report.html` has a projection section after the domain schema's: windows,
  objects, and the coverage report. Projection's review issues are placed under
  it.

### Too long for the context window

- `ProviderError` gains `context_window_exceeded: bool`, set by
  `LedgerModel._provider_error` when the PydanticAI error is a
  `ModelContextWindowExceededError`. Nothing else makes a request too long: a
  413, a file-size or page-count rejection, or any other 400 stops the run as
  today.
- Only the requests below catch it. Every other request, and a split request
  that cannot be split further, raises the `ProviderError` as today.
- Each fallback logs one line naming the step, the agent and what it does
  instead.

### Survey in page ranges

- The survey asks with the whole PDF first. When that request is too long, the
  pages are cut into two ranges (the first takes the extra page) and surveyed in
  order; a range whose request is too long is cut the same way; a one-page range
  that is too long raises the `ProviderError`.
- A range request attaches a PDF of only its pages, cut on the `PdfWorker`
  (PyMuPDF), written to a temporary file and attached through `attach_pdf` like
  the whole PDF. The ledger context of the request carries the range's own page
  count, so holds and error messages count its pages; an error names the source
  PDF and the range.
- A range request's text: the survey message with the range's pages
  (`The PDF holds pages <a> to <b> of a document of <N> pages, with the document's indexes <a> to <b>.`),
  the measured facts of those pages, and the repeated lines found on pages 0 to
  `b`. A range after the first also gets the document-wide fields of the survey
  so far as one line of JSON (`artifacts`, `non_artifact_lines`, `labels`,
  `languages`, `start_markers`, `continuation_notes`, `notes`,
  `writing_direction.default`), and is asked to keep them consistent and give
  them for pages 0 to `b`.
- A range answer is a `SurveyAnswer`. Its page-tied fields (`regions`,
  `rotation`, `page_numbering`, `writing_direction.ranges`) cover only its
  pages, in document indexes. The survey so far is the earlier ranges' page-tied
  fields, then this range's, with this range's document-wide fields. Each page
  keeps the writing direction the range that covered it gave: code adds a
  direction range for any earlier page whose direction differs from the latest
  default.
- Checks run on the survey so far with page bounds `a` to `b` for the range's
  page-tied fields and the repeated lines of pages 0 to `b` for `artifacts`
  (C5); a failure sends the range answer back within `check_retries`. Hints
  compare the range's pages. After the last range the survey so far is the
  survey's answer, and the whole-PDF checks and hints run on it as on any kept
  answer.
- Verifier: when it is on, each range answer is reviewed right after it is
  accepted, with the range's PDF, request text, answer, failures and hint
  differences; a correction is kept when the survey so far passes every check
  with it, and the next range carries the kept answer forward. When the survey's
  whole-PDF answer was accepted but the verifier's whole-PDF request is too
  long, code cuts the answer into ranges the same way (page-tied fields clipped
  to each range, document-wide fields carried) and the verifier reviews them in
  order.
- `PdfSurvey.ranges`: one entry per range request, in order: first and last page
  index, attempts, the range answer's checks and its verification. Empty when
  the whole PDF fit. `checks`, `hints`, `issues`, `profile` and `proposal`
  describe the combined answer. `cost.jsonl` `target` names each range's pages.
- Downstream steps read `pdf_survey.json` as today; nothing they read changes
  shape.

### Text in place of PDF pages

- Requests: the outline (agent `outliner`) and its verifier, the domain schema's
  proposal (`proposer`) or mapping (`mapper`) and its verifier. Each is sent
  with the whole PDF first. When that request is too long, it is sent again with
  no PDF part and the document's text, and its answer is used as any other.
- The document's text: the domain schema's requests already carry every unit's
  printed text in the evidence pack, so their text form is the same text with no
  PDF. The outline's text form adds, after its hints, every unit of the joined
  document in reading order, one JSON line each, rendered as the evidence pack
  renders units (printed text only). Developer places the shared renderer.
- Instructions in text form: the sentences that say the PDF comes first or
  overrides the hints say instead that the document comes only as these lines.
  `PROMPT_VERSION` stays 1.
- Inputs: `OutlineInputs.pdf_sha256` and `ProposalInputs.pdf_sha256` (and so
  `MappingInputs`) are the PDF the request carried, `null` for the text form, so
  text-form answers have their own fingerprints. A saved answer is looked up
  with the PDF form's fingerprint, then the text form's, and a request is sent
  only when neither is saved. Notes are current when they match either form's
  fingerprint. The verifier's record in the answer file gains `pdf_sha256` the
  same way.
- AC-041: each answer or review made in text form puts one `pages_as_text` issue
  on the review list: step `assembly` or `schema`, `details` with `agent` and
  `pages` (`[first, last]`, every page of the PDF), and a message saying the
  model saw those pages as text because the request with the PDF passed the
  model's context window. Outline issues go into `document.json`'s `issues`;
  domain schema issues into the notes' `issues`; both rebuilt from the answer
  files when reused, so they reach `run.json` and `report.html`.
- AC-042: a text-form request that is too long raises the step's error,
  `AssemblyError` for the outline and `SchemaError` for the domain schema, with
  a message naming the step and the model and saying that the document's text is
  too long for one request to it.

### Chains in windows of pages

- A chain is asked with all its pages first. When that request is too long, its
  pages are cut into two windows that share one page: pages `p0..pm` and
  `pm..pn`, `m` the middle position. A window whose request is too long is cut
  the same way; a window of two pages that is too long raises the
  `ProviderError`. Every break lies inside exactly one window, so each break is
  judged with both its pages' images.
- Windows are asked in reading order, one request each. A window's request is
  the chain request for its pages: their texts and images and the links of the
  breaks between them. A window after the first also gets, after its pages and
  before its links, the continued units: each unit of the chain so far that
  holds an item on the window's first page, as JSON with its references (no text
  of earlier pages is repeated). It is asked to give each continued unit again
  whole, its earlier references kept, continued on its pages, then the other
  units of its pages.
- The chain so far is the earlier windows' units minus the continued units, then
  this window's units. It is checked with the chain's checks against the chain
  limited to the pages up to the window's last page: references name those
  pages' items or offered figures; every atom of those pages is used exactly
  once; the verdict joins of the breaks between them hold. A failure sends the
  window's answer back within `check_retries`. After the last window the chain
  so far is the chain's answer, and the full chain checks decide, as for any
  chain, whether it is joined or stays split (`chain_split`).
- Verifier: when it is on, each window answer is reviewed right after it is
  accepted, with the window's request, answer and failures; a correction is kept
  when the chain so far passes every check with it.
- The chain's answer file keeps its kind, path and fingerprint (`ChainInputs`
  unchanged); `answer` and `kept` hold the combined answer, and `windows` lists
  each window request: its pages, attempts, checks and verification. Empty when
  the chain fit. `cost.jsonl` `target` names the chain and the window's pages.
- Windows of one chain run one after another, holding the assembly semaphore as
  a whole chain does today.

### Spend and reuse of split requests

- Every range, window and text-form request goes through `LedgerModel`, so
  `max_cost` holds each one's input plus `max_output_tokens` before it is sent:
  a range's PDF at its own page count, a window's images at the profile's image
  tokens, text at characters over `PROMPT_CHARS_PER_TOKEN`. The CLI's single
  question and `allow_over_max_cost` work as for any request.
- Reuse: a completed survey is reused from `pdf_survey.json` and a chain from
  its answer file by their unchanged fingerprints, and a text-form answer by its
  own, so a rerun with unchanged inputs sends no request for them, a rejected
  one included. Ranges and windows are not saved one by one: a run interrupted
  during them asks them again, as an interrupted survey or chain does today.
- The cost estimate is unchanged: it prices each step's request with the PDF or
  all its images, which the scope allows.

### Prompt classes

- `outline_request`, `plain_request` and `translation_request` return
  `PromptPair` (`system_message`, `user_message`); `OutlinePrompts`,
  `PlainPrompts` and `TranslationPrompts` are removed, and callers read
  `user_message` where they read `text`. Every request's text stays byte for
  byte the same.
- `ChainPrompts`, `DecisionPrompts` and `BreakPrompts` keep their own classes:
  their user text comes in several parts around page images.

### Proposal rules

- Where: two paragraphs in `proposing/prompts.py::proposer_instructions`, after
  "Text to copy." and before "Other text.", in both the PDF and the text form.
  The verifier follows them because its rules are `proposer_instructions(None)`,
  as now. `mapper_instructions` does not change: a user's schema is never
  changed. `PROMPT_VERSION` stays 1.
- Text printed more than once (`AC-052`): when the document prints the same
  content in more than one language, each language gets its own field for every
  text it prints in that language, for every field, list and record and not only
  titles, so that no field holds two languages' text; when the same value is
  printed in more than one place, the field's description says which printed
  place fills it and whether a printed label before or around the value is part
  of it. That clause says which place fills a field, never whether a record type
  has one: a value printed in more than one place keeps a field in each record
  type it belongs to, such as a label printed on each page of a record and again
  in an overview table.
- Headings of lists and tables (`AC-053`): each heading printed above a list or
  table gets a field of its own on the object that holds the list or table,
  outside the list's or table's items, a string with `"x-verbatim": true`, so
  that no item has to hold the heading. A heading that already fills a field
  outside the items, such as the title of the record that holds the list or
  table, gets no second field. A heading whose section prints text of its own
  before its list or table or before its subsections, such as an introduction,
  titles a record of its own: it stays that record's title and gets no field on
  the object that holds the list or table. The section such a heading starts is
  still mapped to the node its content fills, by the entry rules as they are;
  projection fills the heading's field by the heading rule of **Checks**.
- The words are Developer's. They name no language, document type, writing
  direction or one document's content; an example names only the shape of a
  field, such as one field per language named for its language. The user's
  tested text (`pydelity-output/real-0.6.0d/schema-rule-test.yaml`) is a
  starting point only: its examples name languages and one guide's labels.
- No check tests these rules; the model decides the schema. Nothing else in the
  domain schema step changes.

### Docs

- Documenter's. The projection guide and reference pages describe the corrected
  rules: windows by record, unit nodes and keyed-record context, page furniture
  (sent when the notes place it by its own entry or a box's, one copy of
  repeated text, and context on its pages otherwise, never in coverage), figure
  descriptions in requests, the way down above the window's node (no content
  there; `null`, empty arrays and records that only cite pass), `required`
  enforced only on records only the window gives (one `anyOf` kind's when they
  fit several), the fill, identifying places (the window's own units at its
  node; context headings above it; furniture never), combined lists, markers in
  quotes, and `window_uncited`. Anything the docs now say about page furniture
  never being sent changes. The guides and generated reference pages describe
  AC-044: page ranges, chain windows, text in place of PDF pages,
  `pages_as_text`, and the stop when the text alone is too long. Generated pages
  come from `scripts/generate_reference_docs.py`.
- This design's latest corrections change what the projection guide says about
  the way down (a heading of the window, copied or quoted into an `x-verbatim`
  string field of the record holding its node; a heading field of another type,
  as a user's schema may have, is not filled from a window below it),
  identifying places above the window's node (the heading of the record it
  belongs to, which the answer must cite), and array order (the first unit each
  item's windows gave it, then the model's order). The domain schema guide says
  how a proposal treats text printed in more than one language or place and a
  heading printed above a list or table, including that a value printed in more
  than one place keeps a field in each record type it belongs to, that a heading
  that already has a field gets no second one, and that a heading whose section
  prints text of its own stays its record's title (`AC-054`).

### Test seams

- The projector's user message starts `Projection window <window id>.`; the
  verifier uses `The answer to review:`. Canned answers for
  `irs_form_1040a_1965_scan` are under `tests/fixtures/projection_answers/`.
- The stand-in provider needs a way to reject a request as too long by its size
  (such as more than a set number of PDF pages, images or characters), with each
  provider's error body that PydanticAI classifies as
  `ModelContextWindowExceededError`: Anthropic's 400 `invalid_request_error`
  whose message contains `prompt is too long`, OpenAI's 400 with code
  `context_length_exceeded`.
- Routing: a survey range's user message starts `The PDF holds pages`; a chain
  window's first page text names the window's page indexes, and a later window
  holds the continued units; a text-form request has no PDF part. The stand-in
  can count a request's PDF pages from the attached file.

## Data and Control Flow

1. Survey: whole PDF, or page ranges in order with the survey so far carried
   forward, each range reviewed when the verifier is on; `pdf_survey.json` is
   written once.
2. Assembly: chains concurrently, each whole or in windows in order; then the
   outline with the PDF or as text; `document.json` with any `pages_as_text`
   issue.
3. Domain schema: proposal (with its two rules for text printed twice and
   headings of lists and tables) or mapping with the PDF or as text, then its
   verifier the same way; notes with any `pages_as_text` issue.
4. Projection: `plan_projection` places units and the page furniture the notes
   place by its own entry or a box's, builds windows by record with their nodes,
   context (headings, keyed-record headings, the furniture of their pages) and
   record headings, renders requests, computes fingerprints, loads saved answers
   and decides reuse; asks the missing windows concurrently and the verifier
   when on; merges in window order, orders each array, fills required
   properties, validates, lists `window_uncited` answers, and writes
   `domain.json` and the coverage report atomically.
5. The runner records each step, adds issues to the review list, and writes
   `run.json` and `report.html`.

## Technical Acceptance Criteria

- `AC-001`: each unit gets exactly one outcome by the placement rule; each
  placed unit appears in exactly one window's request, with its own entry's path
  as its node; no `left_out`, `not_placed` or `unknown_path` unit appears in a
  request except as context.
- `AC-001`: a page furniture unit appears in a window's units only when its own
  `parts` entry or a box's entry places it at a schema node and no earlier
  furniture unit placed at the same path has the same whitespace-free printed
  text; every furniture unit that shares a page with a window's units and is not
  one of them is in that window's context.
- `AC-001`: an answer that gives a string, number, boolean, copy or quote
  outside every target, other than in a record's citation property or a key
  field of an item told apart by key fields, fails `shape` at that value;
  `null`, an empty array and a record that gives only its citations pass there.
- `AC-002`: `domain.json` is written whenever projection completes; a required
  property that no answer gave and whose schema allows `null`, `[]` or an empty
  object of the same kind is present; each remaining validation failure is a
  `domain_invalid` issue.
- `AC-002`: in a window not cut into chunks, an answer whose item at or below
  the target of an array told apart by places, or a record inside one, lacks a
  required property with no empty value fails `shape`; under `anyOf`, a record
  that has those of one kind it fits passes, and the answer's kinds for the
  other checks and the merge are those its own walk chooses; no other missing
  required property fails it; a figure unit's line gives its description.
- `AC-003`, `AC-007`: every entry of `objects` and `strings` that holds content
  from an answer that passed `citations` has at least one citation, and every
  citation has `pages`.
- `AC-003`, `AC-015`: for every schema the subset allows, every JSON object of a
  kept answer is resolved as a copy or quote or recorded in `objects`; `value`
  holds no citation property and no copy or quote form.
- `AC-004`: no citation in `domain.json` names a place missing from the
  `document.json` read; places outside the window and its context fail `places`.
- `AC-005`: every quote kept without a `verbatim` failure is in its cited
  places' printed lines by the whitespace-free or the comparison rule; every
  copy equals its place's text; a quote of an entry's marker alone passes.
- `AC-006`: `plain`, `translation` and `translation_plain` are non-`null` only
  when `whole` is true and the `Text` holds them.
- `AC-008`, `AC-026`: window fingerprints exclude plain versions, translations,
  concurrency, timeouts and `verify`.
- `AC-009`: the same answers and inputs give byte-identical `domain.json`
  content apart from `projected_at`; no two objects share an ID.
- `AC-010`: arrays holding no record from several answers keep every distinct
  item; a `null` or `[]` never displaces content; no `values_differ` issue is
  raised for an array.
- `AC-011`: two items of one array from one answer are never one item; items
  from different answers are one only when their identifying places overlap.
- `AC-011`: an item at or below its answer's target has no identifying place
  outside the units of its window's entry; no place of page furniture is ever an
  identifying place; so records of different windows that cite the same context
  heading at their targets stay apart, and a record above a nested window's
  target that cites its record's context heading joins it.
- `AC-001`, `AC-011`: a record above every target that is an item of an array
  told apart by places, in a window with record headings for that array, fails
  `citations` unless it cites one of them, and only the record headings it cites
  identify it. On the Pulaar run's notes, the window `part:u-p0046-004` has
  `u-p0045-016` and `u-p0046-005` as record headings for
  `/properties/lesson_blocks/items`, and `section:u-p0145-005` has `u-p0144-023`
  (not `u-p0144-025`) for it and `u-p0144-025` for the activities' `items`.
- `AC-012`: each array's items are in the order of their ordering units, and
  items with the same ordering unit in merge order; a context heading cited at
  or below a target, and page furniture outside the window's units, never set an
  item's ordering unit. On the saved answers of the IMNCI and Pulaar runs, the
  chart sections and lesson blocks follow their headings' reading order, and the
  table of contents keeps the order the model gave.
- `AC-056`: a copy or quote of a window unit whose `role` is `heading`, as a
  property of the nearest record above a target, passes `shape`; a plain string,
  a copy of a body unit, or the same copy on a record further up fails it. With
  the Wolof run's notes and schema, an answer for `section:u-p0016-001` that
  copies `u-p0016-001` into the domain's `punctual_learning_heading` passes, and
  `domain.json`'s `strings` entry for that field cites `u-p0016-001`. The
  projector's instructions say that a heading of the window goes in the field
  the holding record has for it and in no item of the list, that no item is made
  only to hold it, and that the window's other content still fills the item it
  belongs to, keyed from a heading in the context when that record's key is
  printed there. So with a field on the root for "TABLE 5…", the gpf_reading
  answer gives no Grade 1 item, and with a field on the root for "政令", the
  gazette's answer still gives the first order's item with its promulgation.
- `AC-052`, `AC-053`: `proposer_instructions(None)`, its text form, and so the
  verifier's rules hold both rules; `mapper_instructions` is unchanged; neither
  rule names a language, document type or writing direction. The two-place
  clause says that a value printed in more than one place keeps a field in each
  record type it belongs to, and the heading clause gives no second field to a
  heading that already fills one outside the items, and no field on the object
  that holds the list to a heading whose section prints text of its own before
  its list, table or subsections, which stays its record's title.
- `AC-010`, `AC-011`, `AC-015`: records of an array merge by key fields only
  when every array node of that array, in every answer that gives it records,
  gives the same `x-key` naming fields. Under `anyOf` record kinds that key the
  array differently, two records one answer gives with equal key values stay two
  items.
- `AC-013`: no place of page furniture is listed in `domain_coverage.json`.
- `AC-015`: the provider output type is `WindowAnswer` for every schema; the
  schema dict in the notes is unchanged after projection.
- `AC-016`, `AC-001`: a part entry inside a record its section's entry places is
  in that entry's window; a window inside the items of an array gets the nearest
  records' headings as context when its units sit in none of them, and, for an
  array told apart by key fields, always; a node inside a `$defs` entry is
  inside the items of each array whose items lead to that entry through `$ref`.
- `AC-017`: no walk, check, merge, fill or validation raises, whatever keyword
  values the schema holds.
- `AC-018`: projection never reads notes whose evidence hash differs from the
  document's.
- `AC-024`: the estimate has a projection line exactly when projection will run
  in this run without a pause before it.
- `AC-047`, `AC-049`: only a `ModelContextWindowExceededError` starts page
  ranges or chain windows; every page is a PDF page in at least one survey
  request and an image in at least one chain request; every break of a chain
  lies inside one window; the combined survey or chain passes or lists the same
  checks a whole answer would.
- `AC-048`, `AC-041`: only a `ModelContextWindowExceededError` sends a request
  as text; a text-form request carries every unit's printed text; one
  `pages_as_text` issue exists per text-form answer or review, naming its step,
  agent and pages.
- `AC-042`: a text-form request that is too long raises `AssemblyError` or
  `SchemaError` naming the step and the model.
- `AC-043`: range and window requests are held at their own size; a rerun with
  unchanged inputs sends no survey, chain, outline or schema request, rejected
  ones included.
- `AC-050`: no `prompts.py` module defines a class with exactly a system message
  and one user text; every request's text is unchanged.

## Build Plan

Developer works `STEPWISE`. Steps 1 to 8 are built. Steps 9 and 10, this
revision's, add no name that needs the user's approval and are independent of
each other.

1. Projection corrections: `MODIFY` `projecting/places.py` (printed lines,
   window grouping, unit nodes, keyed-record context),
   `projecting/validators.py` (`shape` without `required`, `verbatim`, array
   keys), `projecting/merging.py` (windows per value, identifying places,
   combined lists, the fill, `$n`, the keys of arrays merged at one location),
   `projecting/prompts.py` (unit nodes, instructions),
   `projecting/projection.py` (`window_uncited`), `projecting/schemas.py` as
   needed, `review.py`.
2. Prompt classes: `MODIFY` `assembling/prompts.py`, `assembling/llm.py`,
   `assembling/assembly.py`, `translating/prompts.py`, `translating/llm.py`,
   `translating/translation.py`.
3. Detection: `MODIFY` `errors.py`, `providers/ledger_model.py` (the flag, and a
   ledger context for a page range's PDF), `utils/pdf.py` (cutting a range).
4. Text in place of PDF pages: `MODIFY` `assembling/prompts.py`,
   `assembling/llm.py`, `assembling/assembly.py`, `assembling/schemas.py`,
   `proposing/prompts.py`, `proposing/llm.py`, `proposing/domain_schema.py`,
   `proposing/schemas.py`, `review.py` (`pages_as_text`).
5. Survey in page ranges: `MODIFY` `surveying/survey.py`, `surveying/llm.py`,
   `surveying/prompts.py`, `surveying/schemas.py`, `surveying/validators.py`,
   `surveying/facts.py` (facts of a range) as needed.
6. Chains in windows: `MODIFY` `assembling/assembly.py`, `assembling/chains.py`,
   `assembling/llm.py`, `assembling/prompts.py`, `assembling/schemas.py`,
   `assembling/validators.py`.
7. Wiring: `MODIFY` `pipeline/runner.py` and `report/html.py` only where the new
   issues, `ranges` and `windows` need them.
8. Corrections from the real runs: `MODIFY` `projecting/places.py` (furniture
   places and their reading-order position, furniture placement and its one-copy
   rule, keyed-record context through `$ref` and for arrays told apart by key
   fields, furniture context by page), `projecting/prompts.py` (figure
   descriptions in unit lines, instructions), `projecting/validators.py` (the
   way-down and records-only-the-window-gives rules in `shape`),
   `projecting/merging.py` (the places that can identify an item, from the
   window's entry units and context), and `projecting/projection.py` as the
   plan, coverage and checks need the furniture and the window's entry units.
   Coverage stays on the reading flow.
9. Record headings, the holding record's heading and array order: `MODIFY`
   `projecting/places.py` (record sections through `$ref` and `anyOf`, the
   keyed-record context on them, `Window`'s record headings),
   `projecting/validators.py` (the heading rule of the way down; the
   record-heading rule of `citations`), `projecting/merging.py` (identifying
   places above the target; ordering in place of the sort by earliest citation),
   `projecting/prompts.py` (instructions), and `projecting/projection.py` as the
   checks and the merge need the record headings.
10. Proposal rules: `MODIFY` `proposing/prompts.py` (`proposer_instructions`).

Tests, the stand-in's too-long rejection and canned answers are Tester's
(`CANDIDATE` `tests/fixtures/mock_providers.py`, `tests/pydelity/surveying/`,
`tests/pydelity/assembling/`, `tests/pydelity/proposing/`,
`tests/pydelity/projecting/`). Docs are Documenter's.

## Risks and Follow-up

- What stops working (no backwards compatibility):
  - Output folders made by earlier builds keep their saved projection answers
    for every window whose text is unchanged, so their `null` markers and
    contents stay, and keep `domain.json` until a window is asked again.
    Deleting `domain.json` merges it again from saved answers with no request;
    `overwrite` asks every window again (paid). Acceptance runs use fresh output
    folders or `overwrite`.
  - Windows with joined part entries or new context get new fingerprints and are
    asked again.
  - When `domain.json` is merged again, records of an array that its record
    kinds key differently get `$place` IDs where they had key-field IDs, and
    items that were merged by key may stay apart.
  - `pdf_survey.json`, chain answer files, outline and schema answer files, and
    `review.py`'s issue names gain values or fields (`ranges`, `windows`,
    nullable `pdf_sha256`, `window_uncited`, `pages_as_text`); code that matches
    them exhaustively needs updating.
  - This revision changes the text of every window with a figure, page furniture
    on its pages, or a new keyed-record heading, so nearly every saved window
    answer is asked again (paid), and `domain.json` merged from older answers
    can change IDs: a record that joined another through a context heading at
    its target now stays apart with its own `$place`. The ten accepted and
    checked real runs no longer show the delivered code.
  - The latest corrections change array order and `$n` numbers, and which
    records above a target join, in every `domain.json` merged again. The
    projector's and the proposer's instructions are not in any fingerprint
    (`PROMPT_VERSION` stays 1), so a folder made before them reuses its saved
    proposal and window answers, made under the old instructions and checks. The
    user's real runs for `AC-055` and the reruns use fresh output folders or
    `overwrite` (a full run is paid).
- Projection:
  - With `required` enforced only on records only the window gives, a field the
    model leaves out by mistake elsewhere is filled empty or reported only as
    `domain_invalid`, not sent back: on a record at the target that is not an
    item of an array told apart by places (the gazette's `issue`, which other
    windows at the same node could also fill), or on an item told apart by key
    fields. A required value with no empty value that the notes place in another
    section's window, inside an item only this window gives, costs a retry that
    cannot succeed and is kept as a `shape` failure.
  - The way-down rule sends back an answer that gives a parent's fields above
    the window's node, a paid retry where the model would have placed content
    one level too high.
  - The way-down rule lets a record that gives only citations stand anywhere
    above the target. In an array told apart by places whose record headings the
    window's context holds, `citations` sends back one that cites none of them
    (a paid retry), and one kept failing stays a record of its own. In an array
    no section is placed at, one that cites the window's own units rather than a
    context heading becomes a record of its own after the merge, its required
    fields filled empty or reported as `domain_invalid`.
  - `citations` makes a record above the target cite one of its array's record
    headings, not the right one: a contents table printed between two lessons
    may join the previous lesson. Above the target, an ancestor's heading (a
    chapter's) or the window's own units no longer join records of an array that
    has record headings in the context.
  - The heading rule of the way down lets a window copy a heading of its own
    onto the record holding its node even when the field is not that heading's
    (a step's heading as its activity's title). When the activity's own window
    fills the field too, the merge keeps the earlier window's value and lists
    `values_differ`. Only the nearest record above the target can take a
    heading, and only as a copy or quote: a heading field that is not an
    `x-verbatim` string, as a user's schema may have, is not filled from a
    window below it (the scope's non-goal).
  - Items whose ordering units coincide keep the model's order, so a model that
    lists one table's rows out of order is kept as it gave them. A record above
    a target that joins nothing sorts at the record heading it cites.
  - A record only the window gives that fits several `anyOf` kinds needs only
    one kind's required fields, so a heading that leaves out its `level` reads
    as a paragraph, is not sent back, and is labeled a paragraph in
    `domain.json`.
  - Holding is read on pointers as written, so a part entry inside a `$defs`
    record placed through `$ref` does not join its record's window; it stays its
    own window, which joins its record through the keyed-record heading it
    cites.
  - The keyed-record context gives the nearest records before and after; the
    model picks the right one. Content between two records of one array that
    belongs to neither may be given to one of them. For an array told apart by
    key fields every window at its items gets its neighbors' headings, so a
    model that gives a neighbor's key to its own record merges two records.
  - A section the notes place as its own item of an array told apart by places
    stays its own record even when its content belongs to the next one, as a
    category heading with a promulgation would: context never identifies a
    record at its target. Arrays told apart by key fields join it by the key the
    model gives from context.
  - Page furniture whose notes entry is its section's or `before_first_heading`
    is not filled where that entry says; it reaches only the windows on its
    pages, as context. Furniture on a page that holds no unit of any window
    reaches no window. Furniture texts that differ only in a page number, such
    as a slide deck's numbered footers that the notes place at a catch-all
    array, are each sent and kept. A footer sorts at the start of its page's
    content, not after it.
  - Furniture context adds each page's headers, footers and tabs to every window
    on that page, a small share of each request.
  - Figure descriptions were written by an earlier step's model, not printed; a
    field that describes a figure takes its value from that description.
  - A later answer whose item cites places that earlier items held apart joins
    the first of them only.
  - An array that a record's `anyOf` kinds key differently, in any answer, is
    told apart by places, so its records that are split over windows merge only
    when they share identifying places. A schema that tells its kinds apart,
    with closed records or a property whose `enum` differs by kind, keeps its
    keys wherever an answer's record fits one kind only.
  - Combined lists keep every distinct item, so two windows that print the same
    value twice for one list keep it once, and a list item two windows quote
    from different places is kept twice.
  - `null` gives way to a value, so a field one window sets to `null` on purpose
    and another fills keeps the filled value.
  - Ancestor keys must be printed in the window or its context.
  - Conflicts keep the earliest window's value; the others are only listed.
  - The whole answer form is sent with every window; concurrent first requests
    each pay the cache write.
  - OpenAI gets a free JSON envelope with `strict: false`; only mocked tests
    send projection to OpenAI.
  - Each request holds 128,000 output tokens against `max_cost`, up to 8 at
    once. `WINDOW_CHARS` is a constant, and a joined window over it is cut into
    chunks, which may split a record again.
  - No PDF in projection's requests, so the model cannot see styling.
  - Coverage lists each uncited place's full text.
- Requests too long for the context window:
  - A rejected request is sent and refused before any split, once per split
    level; it costs no tokens but takes a round trip.
  - Ranges and windows are not saved one by one, so a run interrupted during
    them pays for them again.
  - The survey's document-wide fields come from its last range, which the model
    keeps consistent with the earlier ones; the model may still rename or drop
    an earlier label, which the checks catch only when a region uses it.
  - Text in place of PDF pages loses what the pages look like (layout, type,
    figures' images) for the whole document, not only for the pages that did not
    fit, and the model sees figures only by their extracted text and
    description.
  - A long continued unit (a table over many pages) is repeated whole in each
    later window's answer, so output grows with it.
  - The estimate does not know a split will happen and may price PDF pages a
    step then sends as text.
- Proposal rules:
  - The model may not follow them, and no check tells. A proposal for a document
    printed in two languages has a field per language for each text, so more
    fields to fill and more output; a document printed once is unaffected.
  - That the two-place clause took the week label away in the Afrikaans test is
    likely, not proven. The clause that keeps a field in each record type is the
    fix this design makes; `AC-055`'s run on the Afrikaans guide checks it.
  - A heading's own field is filled only when the notes place its section at a
    node inside the object that holds the field, and the window keeps the copy
    (`AC-056`). Placed elsewhere, such as at the heading's field, the window
    fills it at its target.
  - A model that still makes an item for a heading-only window, as the gpf
    "TABLE 5…" answer did, passes every check. In a keyed array the item joins
    the next record by the key it copied from the context, and its title, from
    the earlier window, wins over that record's own with a `values_differ`
    issue. `AC-055`'s run on a PDF with headings above lists or tables shows
    whether the instruction holds. A model that reads it too broadly and makes
    no item for the window's other content leaves that content uncited, seen
    only in the coverage report, since the heading's copy cites the window.
  - A proposal that still gives the holding object a field for a heading whose
    section prints text of its own takes that heading out of its record in
    projection: in a list keyed by the heading, as the W-9's `instructions`, the
    introduction joins the next record by the key in the context. Only the
    proposal's instructions prevent it.
- Pushed item kept for later: plain versions and translations of part of a text.

## Alternatives

- Sending the domain schema as the provider's output schema, rewritten for
  OpenAI's strict mode: Anthropic's native output rejects recursion and `anyOf`
  beside `type`; the fixed envelope covers every schema on both providers.
- Re-typing every verbatim string: output tokens dominate and every typo costs a
  retry.
- A flat record list with parent links, or filling parents before children:
  moves structure into code, adds requests, or serializes them.
- The `jsonschema` package: a new runtime dependency for a small subset.
- Joining part entries only within a section's own path (the final review's
  first suggestion) without the keyed-record context: the Japanese gazette's
  promulgation sits before its order's section, so its key stays out of reach.
- Keeping `required` on answers and asking windows for `null`: forces the model
  to invent or misplace values it cannot see, as in the IRS runs. Requiring it
  on every record at or below the target has the same effect on records other
  windows complete; a retry round after the merge for each `domain_invalid`
  failure would re-ask windows after all answers are in and serialize them.
- Sending page furniture by the notes' whole rule, its section's entry included:
  the section is where the page broke, so a Pulaar tab would fill the previous
  lesson, and every running footer would be sent to fill a record. Furniture
  only as context, never sent: no window would hold the gazette's masthead, so
  `issue` could not be filled. Keeping repeated furniture out of `other_text` by
  name: no property name is special.
- Letting context places never identify any record: a nested window's record
  above its target could no longer join its parent, as the Pulaar activities
  join their lessons. Letting them identify at the target, as before: IMNCI's
  182 sections became 11.
- Joining part entries to their record's window through `$ref`: none of the
  observed splits needs it, since the Pulaar contents table and activities sit
  in other sections, and recursive schemas would gather much larger windows.
- Requiring every record above the target to cite a context heading: wrong where
  the parent's heading is a unit of the window itself or no section is placed at
  its array. `citations` asks it only of an item of an array told apart by
  places, and only for that array's record headings the context holds.
- Choosing among the `anyOf` kinds an answer's record fits by their `required`:
  a window gives only what it holds, so a record whose required field sits in
  another window would be read as another kind and keyed by that kind's `x-key`.
  Only the records-only-the-window-gives rule counts them, in its own walk,
  since no other window gives those records' fields.
- Asking a record only the window gives for every property any kind it fits
  requires: a paragraph that also fits a heading kind is sent back for the
  heading's `level`, which it does not have.
- Letting a property pass the way down only when its value holds a target: an
  answer that gives the way down with nothing at its end, such as
  `{"dependents": []}` for a window whose text fills no dependent, is sent back
  twice. Reading the way down from the schema, as the properties whose nodes
  lead to the window's node through `$ref` and `anyOf`, needs that search to
  tell apart only records that give no content.
- Taking an array's keys from its record's schema node (the earliest chosen
  kind) or from the first `x-key` found: when several kinds fit, that is a
  guess, and a wrong guess merges distinct items and loses one.
- Making a version of the merge rules part of `domain.json`'s fingerprint:
  output versions stay at their first value in this project; deleting
  `domain.json` re-merges for free.
- Counting tokens ahead or keeping each model's context window: the scope keeps
  no per-model limits, and only the provider knows its tokenizer.
- Keeping as many PDF pages as fit and sending the rest as text: needs a guess
  or a search of rejected requests, for a visual gain the scope does not ask.
- Combining survey ranges or chain windows in code only: labels named apart by
  each range, artifact decisions for lines that span ranges, and rows or
  spanning cells across the shared page need the model's judgment; carrying
  forward lets the model keep them consistent while code concatenates.
- A separate request that combines range or window answers: one more request the
  verifier would also have to review, with no page in front of it.
- Saving each range and window answer: new files and folders for a rare, already
  slow path.
- Putting a part printed before its record's heading, such as the Pulaar
  contents table, into the next record's window by code: code would decide which
  record content belongs to, and the next record is not always the right one.
  The model already gets both neighbors; `citations` makes it name one.
- Letting every context heading keep identifying a record above the target: the
  Pulaar step's lesson, keyed by its activity's heading, stays apart, and a
  chapter's heading could join two lessons of one chapter.
- Keeping the merge order with no sort: the model's order within a window can
  differ from the units' order (Afrikaans week 8's `other_text`). Sorting by the
  earliest identifying place, a place within a unit: the row-major order of
  cells puts the two columns of IMNCI's table of contents in alternation.
- Letting any value of the window stand on the record holding its node: the
  window would fill its parent's fields, the content one level too high that the
  way-down rule stops. Letting a plain string stand there when the record cites
  a heading of the window: nothing ties the string to the heading.
- Checking the proposal rules in code (a field per language, a heading field
  beside each list): code cannot tell languages or headings apart without naming
  them, and the model decides the schema.
