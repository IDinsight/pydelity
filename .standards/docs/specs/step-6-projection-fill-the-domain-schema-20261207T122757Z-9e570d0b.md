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
- This revision corrects two merge defects the user found in real runs after the
  implementation review of whole-record windows (`STATE.md` frame 2), before
  documentation:
  - Records one answer gives apart merge when their key fields are equal. The
    Afrikaans run
    (`pydelity-output/real-0.6.0f/default/afrikaans_math_grade_1_term_1`) keys
    `video_card` by title, and weeks 4 and 5 each print two cards with the
    week's title (`u-p0083-007` and `u-p0083-014`, `u-p0105-012` and
    `u-p0105-018`). Each pair, given as two items by one answer, became one
    card, and cards 1.13 and 1.16 were kept only in four `values_differ` issues.
  - Windows are not always in reading order. A window sorts by its first unit,
    and page furniture sorts at the start of its page, so the gazette's window
    `section:u-p0000-016`, which holds the layout marks `u-p0000-022` to
    `u-p0000-024` of page 0, sorts before `section:u-p0000-004`, which page 0
    prints first, and `domain.json` merges 告示 before 政令. The merge order
    also decides which value a `values_differ` issue keeps and the order of
    array items that start in one unit.
  - Re-merging the saved answers of the 11 real runs in
    `pydelity-output/real-0.6.0f/default/` offline with this revision's rules,
    with no request: keeping apart the records one answer gives apart changes
    only the Afrikaans run, which keeps both cards of each pair (893 objects to
    895, 4 conflicts to 0). Ordering windows by their first unit of the reading
    flow puts the gazette's 政令 before 告示 and changes the W-9's window order,
    whose `domain.json` stays the same. Nothing else changes in any run. Also
    ordering array items by the reading flow before page furniture changes no
    array in any run, so items keep their rule.
- The whole-record windows came from the user's earlier rework: projection's
  per-section windows became whole-record windows, and every rule that existed
  only to rebuild records from small windows went, with no legacy code or
  compatibility kept. It replaced the window, way-down, record-heading and
  identifying rules that the corrections for the final review's findings
  (`.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md`,
  `F-005` to `F-008`) and for the Pulaar, IMNCI and Wolof reruns added. The
  rules those corrections added for page furniture, figure descriptions,
  `required` and the fill, the keys of arrays under `anyOf`, combined lists,
  markers in quotes, `window_uncited` and array order stand, as do work items 10
  to 12.
- Evidence for whole-record windows: a throwaway test
  (`pydelity-output/experiments/record_windows.py` and `compare_runs.py`; run
  folders `pydelity-output/real-0.6.0e/records/<run>` against
  `pydelity-output/real-0.6.0e/default/<run>`, same schemas and notes) grouped
  the usual section windows by top-level outline section, up to 60,000 printed
  characters, gave each the headings above its first unit and the page furniture
  of its pages as context, and had each fill the schema from the root. Over the
  11 real runs it made 515 model requests against 2,370, sent back 2 answers
  against 200, left 1 issue against 43 and spent 54.70 USD against 81.73 on
  projection, and the records the usual windows split rejoined. Re-merging its
  saved answers with context headings allowed to identify records joined the two
  Pulaar sessions the reading order splits on PDF pages 54 and 55 (338 sessions
  to 336) and changed nothing in the other 10 runs.
- What the test leaves open, measured on its runs:
  - Answer size. On windows over 10,000 printed characters, an answer took from
    0.33 (IRS Publication 1 in Arabic) to 1.79 (the Afrikaans guide) output
    tokens per printed character; Wolof's largest window, 59,133 printed
    characters, took 79,626 of 128,000. Small windows take more per character
    (2.4 on a 944-character slide window, 15 on a 91-character gazette window),
    since an answer's structure costs tokens whatever its text.
  - Reading order. A top-level section's units are not always one run: the
    Afrikaans, Pulaar and CAPS documents return to an earlier top-level section
    8, 2 and 1 times, mostly to text before the first heading. The test grouped
    only consecutive windows.
  - The estimate. With each first request's input at the plain input price and
    the current output rule (half a token per printed character plus 4,000 per
    window), the usual windows come to 406.70 USD for 81.72 spent, and the
    record windows to 117.50 for 54.70. The Pulaar guide's 397 record windows
    come to 78.40 for 17.96, since each resends the same 70,000 characters of
    instructions and answer form, which the provider serves from its prompt
    cache. At one output token per printed character plus 1,000 per window, with
    that shared part priced as a cache read after the first 8 windows, the
    record windows come to about 58.33 (0.69 to 1.69 of each run's spend).
- Not fixed by this rework and outside projection (the user's list): the Pulaar
  lesson on PDF page 47 with no printed session title, CAPS's repeated page
  headers that extraction marks as headings, the Wolof schema's required
  `planning_heading`, and gpf_reading's "Contributors" and "ACRONYMS" headings
  with no field.
- What the earlier real runs showed and this design still relies on: notes may
  place content before its record's heading in reading order (the gazette's
  promulgation before its order's number); page furniture can hold values a
  schema asks for (the gazette's masthead, IRS labels, Pulaar and Afrikaans page
  tabs), and a furniture unit's `section_path` names the section where its page
  broke, not what it labels; figure descriptions, which the evidence pack gives,
  fill fields schemas ask for (the Pulaar `illustration`'s `description`).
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
  tokens, and text at characters over `PROMPT_CHARS_PER_TOKEN`. `price_usage`
  (`costs/pricing.py`) prices an estimate with no prompt caching, while
  `price_response` prices a sent request's cache reads and writes.
- Project references: none (`.standards/project-references/` does not exist).
- User style for this design: `tony` (no backwards compatibility). What stops
  working is listed under **Risks and Follow-up**.

## Decision

1. **Windows by record.** A window holds the placed units of one top-level
   outline section, wherever the reading order puts them, or the placed units
   before the first heading. A window whose printed characters would pass half
   of `max_output_tokens` is cut before a section's heading, and a section that
   passes it on its own is cut between units. One projector request fills each
   window. Windows are independent, so they run concurrently and resume one by
   one. They go, and their answers merge, in the order of their first unit of
   the reading flow; page furniture orders only a window that holds no unit of
   the reading flow.
2. **Text only.** A projector request carries `document.json`'s printed text,
   with a place reference on every unit, list entry, table row and cell, and
   each figure's description, which is not printed and is never copied or
   quoted. Its context gives the headings above its first unit that it does not
   hold and the page furniture printed on its pages, which an answer may take
   values from. It carries no PDF, page image, plain version or translation.
3. **A fixed answer envelope, with the domain's answer form in the prompt.** The
   provider's output type is one fixed Pydantic model whose `value` is free
   JSON: prompted on Anthropic, native with `strict` off on OpenAI. The
   domain-specific shape travels as text in the request (the "answer form",
   derived from the schema in use), and code checks the answer against it.
4. **Model points, code copies.** Each `x-verbatim` string is a copy of a place
   or a quote with the places it comes from. Every other JSON object of an
   answer is a record that cites its places.
5. **Every answer fills the schema from its root.** Each unit's line names the
   schema node its notes entry gives it, and the answer puts the unit's content
   there, inside the records it belongs to. Code merges every answer by key
   path, so no request waits for another.
6. **Code checks, merges and reports; it decides no content.** An answer gives
   only what its window and context hold, and may leave out any property,
   `required` or not, except the key fields of an item of an array told apart by
   key fields. After the merge, a required property nothing gave gets the empty
   value its schema allows, and `domain.json` is validated. Only records from
   different answers are one item: records one answer gives apart stay apart,
   whether key fields or places tell them apart, since only the model can tell
   two records with equal key values from one record given twice. Items told
   apart by places are identified by the places they cite among the window's
   units and its context's headings, never page furniture. Every record but the
   root cites a place. Lists from several windows are combined, and a quote may
   hold or leave out a list marker.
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
    Items follow the first of their window's units that they cite, never a
    heading of the context or a page tab the window does not hold. Items that
    start in the same unit keep the merge order, which within one answer is the
    model's: only the model can read the columns of a table in order. Across
    answers it is the windows' order, which follows the reading flow.
13. **Two proposal rules, written once.** The proposal's default instructions
    give text printed in more than one language a field per language, say in a
    description which printed place fills a value printed twice, and give a
    heading printed above a list or table its own field on the object holding
    it. Its verifier reads the same instructions. Nothing checks these rules:
    the model decides the schema.
14. **An estimate priced the way requests are sent.** Projection's estimate
    prices each window's answer from its printed characters, and the part of the
    request every window sends alike as a cache read after the first wave of
    concurrent requests.

Names approved before stand: the step noun `projection`; `advanced.projection.*`
and `schema_only` (`--schema-only`/`-so`); `domain.json` and
`domain_coverage.json`; `projection/` with answer files
`window-<16 hex digits>.json`; `project` and `aproject`;
`Config.projection_model` and `Config.verify_projection`; the agent `projector`;
`ProjectionError`; the issue names `window_uncited` and `pages_as_text`, the
output fields `pdf_survey.json` `ranges` and chain answer files' `windows`;
`ProviderError.context_window_exceeded`; and the check and issue names below.
This revision adds no setting, CLI option, file, folder, output field or issue
name. Window IDs are values: `section:<heading unit id>` now names a top-level
section only, and `part:` IDs go.

## Acceptance Coverage

- `AC-001`: **Placement and windows**: the code rule matches `SchemaNotesFile`'s
  docstring, and only placed units of `document.units` and page furniture the
  notes place by its own entry or a box's are sent. Each unit's line names the
  node its own entry gives (**Requests**), and every answer fills the schema
  from the root, so each unit's content reaches that node inside the records
  above it.
- `AC-002`: the `shape` check per answer; figure descriptions in the window
  lines; the fill of required properties under **Merge**; whole-tree validation
  with `domain_invalid` issues, a value under `anyOf` that fits no choice being
  reported where its closest choice fails; `domain.json` is written in either
  case.
- `AC-003`: every JSON object of an answer other than a copy or a quote is a
  record with the citation property (**Answer form**, **Walking an answer**);
  copy and quote citations; the `objects` and `strings` tables; the `citations`
  check on every record but the root, whose citations in `domain.json` are those
  of the objects inside it. An empty value the fill gives cites nothing.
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
- `AC-009`: key paths and IDs under **Merge**, unique within each array: records
  one answer gives with equal key values are told apart by `$n`.
- `AC-010`: keyed array merge, by key fields only where every array merged at a
  location gives the same `x-key`, records with equal key values from different
  answers merged item by item and those one answer gives kept apart, lists of
  other values combined, `null` giving way to a value, `values_differ` issues
  for the rest, under **Walking an answer** and **Merge**.
- `AC-011`: identifying places under **Merge**: the places an item cites among
  its window's units and its context's headings that no other item of its array
  in its answer cites; page furniture never.
- `AC-012`: window order under **Placement and windows**, by each window's first
  unit of the reading flow, so answers merge in reading order; array order under
  **Merge**: the first of its window's units each item cites, then the merge
  order, which keeps the model's order within an answer and the windows' order
  across answers.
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
  missing plain versions and translations, and windows that fill the schema from
  the root whatever node the notes give a unit, so records no entry reaches and
  record content placed in another section are still given.
- `AC-017`: `run_agent` maps refusals, used-up output tokens and unusable
  answers to `ProjectionError`; walking, checks, the merge and the fill never
  stop a run. The size limit keeps a window's expected answer at half of
  `max_output_tokens`.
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
- `AC-052`, `AC-053`: **Proposal rules**.
- `AC-054`: no architectural decision beyond **Proposal rules**, which the guide
  describes; Documenter's work under **Docs**.
- `AC-055`: no architectural impact; the user's review and acceptance of real
  runs with the default instructions, with spend from `cost.jsonl`, in a later
  phase.
- `AC-056`: the projector's instructions under **Requests**: a heading unit
  whose node lies inside a list or table goes, copied or quoted, in the field
  the form gives the record holding that list or table for it. Every answer
  fills from the root, so the heading and the record holding its list are in one
  answer; the copy's citations are in `strings`. A copy or quote exists only at
  an `x-verbatim` string node (**Answer form**), so the instruction covers
  exactly the fields `AC-056` names; a heading field that is not an `x-verbatim`
  string is the scope's non-goal.

## Components

- `src/pydelity/projecting/` (the step's package):
  - `places.py`: place references, page furniture included, each place's printed
    texts and printed lines, `Text`s, pages and reading-order position; the
    placement rule, for page furniture too; windows: grouping by top-level
    section, the size limit and its cuts, each unit's node, and each window's
    context.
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
    files, writing outputs, and the window sizes the estimate prices.
- `costs/budget.py` (`estimate_projection`, `WindowRequestSize`) and
  `costs/pricing.py` (`price_usage` with cache reads): projection's estimate.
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
  - `review.py`: `pages_as_text` and `window_uncited`.
- Proposal rules: `proposing/prompts.py` (`proposer_instructions`).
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
  page's content, for window order and array order alike.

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
  A placed unit's node is the path its entry gives.
- Page furniture (`document.furniture`) is placed by rules 2 and 3 only, with
  the outcomes above: its own `parts` entry, else the entry of the innermost box
  holding it. A furniture unit whose section's entry or `before_first_heading`
  would place it is not sent to be filled: its `section_path` names the section
  where its page broke, not what it labels (a tab at the top of a Pulaar page
  has the previous lesson's section), and every running footer would join every
  record. Of the furniture units placed at one path, one whose printed text, in
  whitespace-free form, equals that of an earlier one in `document.furniture` is
  not sent either, so one copy of a repeated logo or header fills the node.
  Every furniture unit reaches the windows on its pages as context (below). Page
  furniture is never in the coverage report.
- A unit's section is the heading unit of rules 1, 4 and 5 (`null` before the
  first heading). A unit's top-level section is the first ID of its
  `section_path`; for a section's heading unit whose `section_path` is empty,
  its own ID; else none, before the first heading. A sent furniture unit's
  top-level section comes from its own `section_path` the same way.
- Groups: the sent units, of the reading flow and of page furniture, that have
  one top-level section form one group, in reading order, wherever the reading
  order puts them; the sent units that have none form one group.
- Size limit: a window holds at most `max_output_tokens // 2` printed characters
  (`advanced.projection.max_output_tokens`; 64,000 by default), a unit's printed
  characters being those of its printed texts. At about one output token per
  printed character, the expected answer then takes half the output budget,
  which leaves room for denser answers (1.8 tokens per printed character, the
  most measured on a window over 10,000 printed characters). `WINDOW_CHARS`
  goes.
- A group within the limit is one window. A group over it is cut into runs: a
  run starts at the group's first unit and at each of its units that is a
  section's heading unit (rule 1). Runs fill windows in order: a run joins the
  current window when the window stays within the limit with it, else it starts
  the next window. A run over the limit on its own is cut between units into
  pieces of at most the limit, which fill windows the same way; a unit over the
  limit is a piece by itself. No unit is split.
- A window's ID is `section:<heading unit id>` of its top-level section, or
  `before_first_heading`, followed by `#<n>`, from 1, when its group is cut.
- Windows are ordered by the reading-order position of their first unit of the
  reading flow, and a window that holds none by its first unit's. Window order
  is the merge order, so it decides which value a `values_differ` issue keeps
  and the order of array items that start in one unit. Page furniture sorts at
  the start of its page, so ordering by a window's first unit, furniture
  included, would put a window holding a page's footer or marks before the
  windows that page prints first.
- A window's context, in this order, with no unit that is in the window:
  - the heading units of the reading flow named in the `section_path` of the
    window's first unit of the reading flow, in reading order (none when the
    window holds no unit of the reading flow). So a window that continues a
    record cut by size, or a top-level section the reading order comes back to,
    has the headings of the records it continues;
  - the page furniture printed on the pages of the window's units: every unit of
    `document.furniture` whose `pages` share one, in `document.furniture` order.

### Requests

- Projector (agent `projector`, one request per window, streamed). The shared
  prefix is the projector instructions, `advanced.projection.instructions`
  through `with_user_instructions`, and the answer form, identical for every
  window of a run, followed by a cache point where the provider uses one. The
  window's text follows: a first line `Projection window <window id>.`, which
  piece of its group it is when the group is cut, the context lines and the
  window lines. Lines are JSON as in `evidence_pack`, with `place` on each
  entry, row and cell, printed text, a figure's `description` (as the evidence
  pack gives it), and `node` on each unit line: the JSON Pointer of the schema
  node its entry gives, left out only when that is the root. A page furniture
  line is a unit line like any other; its `role` says it is furniture. The lines
  that gave a window's schema node and heading path go: every window fills the
  root, and the context gives the headings.
- Answer envelope (`WindowAnswer`): `value: JsonValue`, the domain's root in the
  answer form filled from the window, or `null` when nothing in the window fills
  it.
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
- The instructions drop every paragraph on the way down to a window's node, the
  headings of neighboring records in the context, citing a record's heading
  above the window's node, and the required fields of records only the window
  gives. They say: the answer is the root object of the answer form, filled from
  the window; each unit's content goes at the node its line gives, inside the
  records it belongs to, with the key fields of each item of an array told apart
  by key fields; nothing from outside the window and its context is given; the
  context's headings are those above the window's first unit, and a record the
  window continues from an earlier window is given again with its key fields and
  cites its heading there; the page furniture printed on the window's pages may
  give a field of the window's content its value and citation; a heading unit
  whose node lies inside a list or table goes, copied or quoted, in the field
  the form gives the record holding that list or table for it, when it gives
  one, and in no item of the list, and no item is made only to hold it; a
  figure's description is not printed text, so it fills a field that describes
  the figure but is never copied or quoted; a field the window does not give a
  value for is left out, even one the form marks required; every object but the
  root cites at least one place; a quote may hold the marker that starts a list
  entry, leave it out, or be the marker alone; other requests fill the other
  windows, and code merges the answers by key fields or by the places they cite.
  `PROMPT_VERSION` stays 1.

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
`projecting/validators.py`, from the root.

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
- A keyword value the subset does not allow is ignored as keywords outside the
  subset are. Walking never raises.

### Checks

`ProjectionCheckName = Literal["shape", "places", "citations", "verbatim"]`, in
that order, on every projector answer and verifier correction. Each check reads
what **Walking an answer** finds.

- `shape`: every value fits its nodes in the answer form (types, `enum`,
  `properties` with `additionalProperties: false`, `items`, `anyOf` by the
  choice rules, `$ref`, copy and quote forms). `required` is not enforced on an
  answer: a window gives only what it holds, the merge and the fill complete the
  record, and validation reports what stays missing in `domain.json`. One rule
  adds to it: every record that is an item of an array told apart by key fields
  gives those fields.
- `places`: every place the answer names (citations, `copy`, `from`) exists in
  `document.json` and is in the window or its context, page furniture included.
- `citations`: every record other than the root cites at least one place.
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

- Kept answers (the verifier's correction where kept) are merged in window order
  (**Placement and windows**). Each value is read as **Walking an answer** finds
  it: a record as an object, its citation property removed and recorded as its
  own citations; a copy or quote resolved to its string with its citations; an
  array item by item; any other value as given. A copy of a place that is not in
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
- Items from the same answer are never one item, whatever tells them apart: the
  model gave them apart. So an answer's arrays are merged with nothing until
  another answer gives the same array, and every group below holds at most one
  item from each window.
- Items told apart by key fields: going through the items in order (the kept
  items first, then the given answer's), a record joins the first group whose
  key values equal its own and which holds no item from a window the record came
  from; else it starts a group. A group's windows are its items'. So records
  with equal key values from different answers are one item, two records one
  answer gives with equal key values stay two, and a later answer's record whose
  key values several groups share joins the first of them in merge order. String
  keys compare by key form (NFC, whitespace runs as one space, trimmed); other
  values by canonical JSON. A record missing a key field is told apart by
  places.
- Items told apart by places (an array not told apart by key fields by the rules
  above, or a record missing a key field):
  - An item's own places are its citations plus its own verbatim strings'. The
    places that can identify it are those in its window's units and the heading
    units of its window's context; a place of page furniture, in the window or
    its context, never identifies an item. Its identifying places, computed
    within its answer, are those of its own places that can identify it and that
    no other item of the same array in the same answer also has among its own.
  - So a record continued in a later window joins the earlier window's record
    through the heading both cite, a unit of the earlier window and context of
    the later one, and a page tab two records on one page cite joins nothing.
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
  verbatim strings', in reading order; when that is empty, as for the root,
  those of the objects inside it.
- Order. The merge order of an array is the order its items first appear:
  answers in window order, each answer's items in the order it gives them, and
  an item merged into an earlier one at that one's place. An item's ordering
  places are, for each answer that gave it or an item merged into it, its own
  places there that can identify it and lie in that window's units, and the
  places of page furniture among that window's units that it cites. Its ordering
  unit is the earliest unit, in reading order, that holds one of them; with
  none, the earliest unit holding one of its citations. Every array is sorted,
  stably from its merge order, by its items' ordering units; items with no
  citation go last, in merge order. So items that start in the same unit, such
  as the entries of a two-column table of contents or the rows of one table,
  keep the model's order, and an item never moves for a heading of its window's
  context or a page tab its window does not hold.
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
- Window fingerprint (`WindowInputs`): the window and context text as sent (the
  lines with their printed text, figure descriptions and unit nodes, page
  furniture included, and the piece line, without the window ID line), the
  answer form's SHA-256, model, `check_retries`, `effort`, `max_output_tokens`,
  instructions, `PROMPT_VERSION`. The window's node and heading path leave it.
  Plain versions, translations, concurrency, timeouts and `verify` are not in
  it.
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
  `request_timeout_seconds` 3,600, `verify` `null`. `max_output_tokens` also
  sets the windows' size limit (**Placement and windows**).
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
  `estimate_projection` prices each window to be asked:
  - input: the window's own text at the input price, and the part of the request
    every window sends alike (the instructions with
    `advanced.projection.instructions`, the answer form and the answer format)
    at the input price for the first `concurrent_requests` windows asked and at
    the model's cache-read price for the others, which the provider serves from
    its prompt cache;
  - output: one token per printed character of the window plus 1,000 per window,
    up to `max_output_tokens`.

  The verifier, only when it runs, is priced the same way, with the answer added
  to its input and an answer as long. The request count includes every check
  retry. The constants are Developer's, starting from these values, which the
  record-window test measured.

- `WindowRequestSize` gives a window's shared characters and its own characters
  apart, with its printed characters and whether its answer is saved.
  `price_usage` takes cache-read tokens and prices them as `genai-prices` does,
  or at `advanced.models`' `cache_read_usd_per_mtok`, the input price when that
  is unset, as `price_response` already does.
- Before the notes exist, windows are counted from `document.json` by the window
  rules, with every unit of the reading flow placed and no page furniture sent.
  Before `document.json` exists, the text layer's printed characters are cut
  into windows of `_TYPICAL_WINDOW_CHARS` each, a Developer's constant set for
  record windows (the test's runs averaged from 120 to 30,000 printed characters
  a window, about 6,400 in the middle).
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
- Only the requests below catch it. Every other request, projection's included,
  and a split request that cannot be split further, raises the `ProviderError`
  as today.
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
- The cost estimate of these steps is unchanged: it prices each step's request
  with the PDF or all its images, which the scope allows.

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
  projection fills the heading's field through the projector's instructions
  (**Requests**).
- The words are Developer's. They name no language, document type, writing
  direction or one document's content; an example names only the shape of a
  field, such as one field per language named for its language. The user's
  tested text (`pydelity-output/real-0.6.0d/schema-rule-test.yaml`) is a
  starting point only: its examples name languages and one guide's labels.
- No check tests these rules; the model decides the schema. Nothing else in the
  domain schema step changes.

### Docs

- Documenter's. The projection guide and reference pages describe: windows by
  top-level outline section, cut when their printed characters would pass half
  of `max_output_tokens`, before a section's heading or, inside one long
  section, between units; every window filling the schema from its root, each
  unit going to the node its notes entry gives; the context (the headings above
  the window's first unit and the page furniture on its pages); page furniture
  sent when the notes place it by its own entry or a box's, with one copy of
  repeated text; figure descriptions in requests; `required` not enforced on
  answers, except the key fields of items of arrays told apart by key fields,
  and the fill; identifying places (the window's units and its context's
  headings, never page furniture); the root needing no citation; combined lists;
  markers in quotes; `window_uncited`; array order (the first of its window's
  units each item cites, then the model's order); a heading's `x-verbatim` field
  on the record holding its list or table (a heading field of another type, as a
  user's schema may have, is not filled from the list's content); and the
  estimate. Nothing they say about a way down to a window's node, neighboring
  records' headings in the context, records above a window's node citing their
  record's heading, or the required fields of records only one window gives
  stays.
- The guides and generated reference pages describe AC-044: page ranges, chain
  windows, text in place of PDF pages, `pages_as_text`, and the stop when the
  text alone is too long. Generated pages come from
  `scripts/generate_reference_docs.py`.
- The domain schema guide says how a proposal treats text printed in more than
  one language or place and a heading printed above a list or table, including
  that a value printed in more than one place keeps a field in each record type
  it belongs to, that a heading that already has a field gets no second one, and
  that a heading whose section prints text of its own stays its record's title
  (`AC-054`).

### Test seams

- The projector's user message starts `Projection window <window id>.`; the
  verifier uses `The answer to review:`. Canned answers for
  `irs_form_1040a_1965_scan` are under `tests/fixtures/projection_answers/`;
  they are made again for windows that fill the schema from the root.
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
- A window's size limit follows `max_output_tokens`, so a test can cut a small
  document's group into several windows by setting it low.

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
   place by its own entry or a box's, groups them by top-level section into
   windows cut by the size limit, gives each unit its node and each window its
   context (the headings above its first unit and the furniture of its pages),
   renders requests, computes fingerprints, loads saved answers and decides
   reuse; asks the missing windows concurrently and the verifier when on; merges
   in window order, orders each array, fills required properties, validates,
   lists `window_uncited` answers, and writes `domain.json` and the coverage
   report atomically.
5. The runner records each step, adds issues to the review list, and writes
   `run.json` and `report.html`.

## Technical Acceptance Criteria

- `AC-001`: each unit gets exactly one outcome by the placement rule; each
  placed unit appears in exactly one window's request, its line giving its own
  entry's path as `node` (left out only for the root); no `left_out`,
  `not_placed` or `unknown_path` unit appears in a request except as context.
- `AC-001`: a page furniture unit appears in a window's units only when its own
  `parts` entry or a box's entry places it at a schema node and no earlier
  furniture unit placed at the same path has the same whitespace-free printed
  text; every furniture unit that shares a page with a window's units and is not
  one of them is in that window's context.
- `AC-001`, `AC-016`: every unit of a window has the window's top-level section,
  or none in a `before_first_heading` window; a group within the size limit is
  one window, however the reading order interleaves it with other groups; a
  window passes the limit only when it is one unit; a cut falls only before a
  section's heading unit, except inside a run that passes the limit on its own;
  a window's context holds only the headings named in its first unit of the
  reading flow's `section_path` that it does not hold, and the furniture on its
  units' pages that it does not hold.
- `AC-001`, `AC-002`: an answer that gives content at a node other than its
  unit's, or that leaves out a required property, is not sent back for it; only
  a missing key field of an item of an array told apart by key fields fails
  `shape` among missing properties; a figure unit's line gives its description.
- `AC-002`: `domain.json` is written whenever projection completes; a required
  property that no answer gave and whose schema allows `null`, `[]` or an empty
  object of the same kind is present; each remaining validation failure is a
  `domain_invalid` issue.
- `AC-003`, `AC-007`: an answer whose root cites nothing passes `citations`, and
  one with any other record that cites nothing fails it; every entry of
  `objects` and `strings` that holds content from an answer that passed
  `citations` has at least one citation, the root through the objects inside it,
  and every citation has `pages`.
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
- `AC-009`, `AC-010`: two records of one array that one answer gives with equal
  key values are two objects in `domain.json`, each keeping its own values and
  citations, with IDs told apart by `$n`, and no `values_differ` issue compares
  them; a record of another answer with those key values merges into the first
  of them in merge order. Merging one answer alone gives every record it holds.
- `AC-011`: two items of one array from one answer are never one item; items
  from different answers are one only when their identifying places overlap;
  every identifying place lies in its window's units or is a heading unit of its
  window's context, and none is page furniture. So a record a later window
  continues, citing the record's heading from its context, joins the earlier
  window's record that cites that heading, when each is the only item of its
  array in its answer to cite it.
- `AC-012`: each array's items are in the order of their ordering units, and
  items with the same ordering unit in merge order; a heading of a window's
  context, and page furniture outside the window's units, never set an item's
  ordering unit.
- `AC-012`: windows, the answer records and fingerprints in `domain.json`, and
  the merge follow the reading-order positions of the windows' first units of
  the reading flow; a window holding page furniture of a page before its first
  unit of the reading flow never sorts before a window whose first unit of the
  reading flow comes earlier; a window that holds only page furniture sorts by
  its first unit.
- `AC-056`: an answer that copies or quotes a heading unit of its window into
  the `x-verbatim` field of the record holding the list or table that the
  heading's node lies in passes every check, and `domain.json`'s `strings` entry
  for that field cites the heading. The projector's instructions say that such a
  heading goes in that field and in no item of the list, and that no item is
  made only to hold it.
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
  gives the same `x-key` naming fields.
- `AC-013`: no place of page furniture is listed in `domain_coverage.json`.
- `AC-015`: the provider output type is `WindowAnswer` for every schema; the
  schema dict in the notes is unchanged after projection.
- `AC-017`: no walk, check, merge, fill or validation raises, whatever keyword
  values the schema holds; with the default settings no window holds more than
  64,000 printed characters unless it is one unit.
- `AC-018`: projection never reads notes whose evidence hash differs from the
  document's.
- `AC-024`: the estimate has a projection line exactly when projection will run
  in this run without a pause before it. It prices each window's answer from the
  window's printed characters, and the part every window sends alike at the
  cache-read price for each window asked after the first `concurrent_requests`.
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

Developer works `STEPWISE`. Steps 1 to 12 are built (development plan, DEV-001
to DEV-028): step 11 made whole-record windows that fill the schema from the
root and removed the rules that rebuilt records from small windows, and step 12
priced them with cache reads and output by printed characters. Step 13 is this
revision's. It adds no name that needs the user's approval and changes no
prompt, answer form, fingerprint, answer file or estimate, so `PROMPT_VERSION`
stays 1 and no saved answer is asked again.

No code is kept that the design does not use: each function, branch, parameter
and docstring passage that served only the rules step 13 replaces goes in that
step, and nothing is kept for older outputs. Before the step ends, Developer
searches `src/` for each name it removes and for each private name left with no
caller, and the step's report lists what was removed.

- Step 13, records one answer gives apart and window order. These files change
  together:
  - `MODIFY` `projecting/merging.py`: `_groups` puts a record told apart by key
    fields in the first group with equal key values that holds no item from a
    window the record came from, and tracks each group's windows for keyed and
    place groups alike. `_settle` and its call in `merge_answers` go, since
    merging one answer alone joins nothing. The module docstring and the
    docstrings of `_Group`, `_groups` and `_merge_items` say that items one
    answer gives apart are never one item, for every array, and drop "within and
    across answers".
  - `MODIFY` `projecting/places.py`: `make_windows` orders windows by the
    reading-order position of their first unit of the reading flow, or their
    first unit when they hold none; its docstring and the module docstring say
    so.
  - `MODIFY` `docs/src/content/docs/reference/projection-checks.md`, generated
    from these docstrings by `just docs-reference`, so CI's check for stale
    generated pages passes.

Tests are Tester's (`CANDIDATE` `tests/pydelity/projecting/test_projection.py`):
the Afrikaans case of two records with equal key values in one answer, a later
answer's record joining the first of them, and a window whose page furniture
lies on a page before its first unit of the reading flow. Docs are Documenter's:
`docs/src/content/docs/guides/projection.md` says that items whose key fields
are equal merge only across answers, and that windows merge in reading order.

## Risks and Follow-up

- What stops working (no backwards compatibility):
  - Step 13 changes how saved answers merge but no fingerprint of an answer or
    of `domain.json`'s inputs, so a folder whose window order it does not change
    keeps its earlier `domain.json`, with records one answer gave apart merged,
    until `domain.json` and `domain_coverage.json` are deleted; the next run
    then merges the saved answers again with no request. Where step 13 moves a
    window (the gazette and the W-9 among the 11 real runs), `domain.json`'s
    fingerprint changes and it is merged again on the next run.
  - Records one answer gives with equal key values get IDs with `$n`, so the IDs
    of the Afrikaans run's video cards in weeks 4 and 5 change, and the
    `values_differ` issues that compared them go. Where a window moves, the
    order of `domain.json`'s `answers` and `inputs.windows`, the root's
    properties and the value a conflict keeps can change.
  - Whole-record windows (step 11): every window's text and fingerprint changed,
    so every saved projection answer made before them is asked again (paid) and
    every `domain.json` is merged again from new answers. Answer files made
    earlier match no window, and `WindowInputs` loses the node and heading path
    they record; `overwrite` empties `projection/`.
  - Window IDs change: `part:` IDs go, and `section:` IDs name top-level
    sections only, so `cost.jsonl` targets, answer records and review issue
    details name other windows than before, and `domain.json` IDs and `$n`
    numbers can change.
  - The estimate's projection line changes for every run.
  - `pdf_survey.json`, chain answer files, outline and schema answer files, and
    `review.py`'s issue names gained values or fields in this cycle (`ranges`,
    `windows`, nullable `pdf_sha256`, `window_uncited`, `pages_as_text`); code
    that matches them exhaustively needs updating.
  - The projector's and the proposer's instructions are not in any fingerprint
    (`PROMPT_VERSION` stays 1), so a folder made before an instruction change
    reuses answers made under the old instructions. The accepted real runs, the
    record-window test and the runs in `pydelity-output/real-0.6.0f/default/` no
    longer show the delivered code; the user's real runs for `AC-038`, `AC-046`
    and `AC-055` use fresh output folders or `overwrite` (paid).
- Projection:
  - Nothing sends back content an answer puts at another node than its unit's,
    such as a parent's field filled from a child's unit: the merge keeps it
    where the model put it. The record-window test sent back 2 answers in 515
    and left one issue.
  - `required` is never enforced on an answer, so a required value the model
    leaves out is filled empty or reported only as `domain_invalid`. Sending
    back the required fields of records only the window gives made the model
    invent a session each of the 4 times it fired in the test.
  - A record cut across windows, by size or by the reading order, rejoins only
    by its key fields or by a heading both parts cite; a continued part that
    cites no heading of its context stays a record of its own.
  - Grouping by top-level section trusts `section_path`: a unit that
    `document.json` puts under the wrong top-level section is sent with that
    section's window, far from its own pages, where grouping only consecutive
    units would keep it among its neighbors. On the 11 real runs the grouping
    differs from the test's only in the Afrikaans, Pulaar and W-9 documents,
    whose sections there are under 12,000 printed characters and had no conflict
    or uncited place in the test.
  - A record whose languages are printed as separate top-level sections, as in
    the Afrikaans guide, where `activity_af` and `activity_en` sit in one record
    but each language is its own section on alternating pages, is filled by two
    windows and rejoins only by its key fields or at a location outside any
    array. Sending a page with its facing page in the other language would need
    a grouping rule this design does not have.
  - A context heading identifies a record, so a record of a later window that
    alone in its answer cites a heading above it joins the earlier window's
    record that alone cites it: a record that copies a parent heading can join
    its parent's record when both sit in one array. Re-merging the test's
    answers this way changed only the two Pulaar sessions.
  - Larger answers: an answer that uses up `max_output_tokens` is unusable and
    stops the run (`AC-017`). The size limit keeps the expected answer at half
    the budget; a window near the limit whose answer runs past two tokens per
    printed character (seen only on small windows) can still use it up. Lowering
    `max_output_tokens` gives smaller windows and cuts more records.
  - A window's request can be large: 64,000 printed characters with their lines,
    context and the answer form, about 100,000 tokens. Projection's requests are
    not split when a provider rejects one as too long: the run stops with the
    `ProviderError`, as for any request outside work item 10.
  - Fewer, larger windows run less in parallel: a document with one long
    top-level section is one or a few requests, each streaming a long answer
    within `request_timeout_seconds`, and a retry or a verifier review resends
    and re-answers a whole record.
  - The context gives only the headings above a window's first unit, so a
    heading inside the window that the notes leave out reaches the model only as
    the section heading ID on its units' lines.
  - Furniture context adds each page's headers, footers and tabs to the window
    on that page, so a window over many pages carries many.
  - Page furniture whose notes entry is its section's or `before_first_heading`
    is not filled where that entry says; it reaches only the windows on its
    pages, as context. Furniture on a page that holds no unit of any window
    reaches no window. Furniture texts that differ only in a page number, such
    as a slide deck's numbered footers that the notes place at a catch-all
    array, are each sent and kept. A footer sorts at the start of its page's
    content, not after it.
  - Figure descriptions were written by an earlier step's model, not printed; a
    field that describes a figure takes its value from that description.
  - Items whose ordering units coincide keep the model's order, so a model that
    lists one table's rows out of order is kept as it gave them.
  - A later answer whose item cites places that earlier items held apart joins
    the first of them only. Likewise a later answer's record whose key values
    several records share, which one answer gave apart, joins the first of them
    in merge order, which may not be the record it continues; such a record has
    only its key fields to say which it is.
  - A model that gives one record as two items with equal key values in one
    answer gets two records with `$n` IDs, each with part of its content. No
    answer of the 11 real runs did so: keeping such records apart changed only
    the Afrikaans run's two pairs of distinct cards.
  - An item that cites page furniture among its window's units, such as its
    page's tab, still sorts at the start of that page, so it can sort before an
    earlier item on the page that cites no furniture. Ordering items by their
    units of the reading flow first changed no array in the 11 real runs.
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
  - Conflicts keep the earliest window's value; the others are only listed.
  - The whole answer form is sent with every window; concurrent first requests
    each pay the cache write.
  - OpenAI gets a free JSON envelope with `strict: false`; only mocked tests
    send projection to OpenAI.
  - Each request holds 128,000 output tokens against `max_cost`, up to 8 at
    once.
  - No PDF in projection's requests, so the model cannot see styling.
  - Coverage lists each uncited place's full text.
  - The estimate prices one output token per printed character, where the test
    measured 0.33 to 1.8 on windows over 10,000 printed characters, so a run can
    spend up to about twice the estimated output, or a third of it. The
    cache-read price assumes the provider caches the shared part, as Anthropic
    does at projection's cache point and OpenAI does for long prefixes.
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
    node inside the object that holds the field and the answer copies the
    heading there (`AC-056`). Placed elsewhere, such as at the heading's field,
    it fills that node.
  - A model that still makes an item for a heading, as the gpf "TABLE 5…" answer
    did, passes every check. In a keyed array the item joins the next record by
    the key it copied, and its title, from the earlier answer, is kept over that
    record's own with a `values_differ` issue. `AC-055`'s run on a PDF with
    headings above lists or tables shows whether the instruction holds.
  - A proposal that still gives the holding object a field for a heading whose
    section prints text of its own takes that heading out of its record: in a
    list keyed by the heading, as the W-9's `instructions`, the introduction
    loses its key. Only the proposal's instructions prevent it.
- Not fixed by this rework and outside projection: the items in **Context**,
  recorded under **Pushed to later steps**.
- Pushed item kept for later: plain versions and translations of part of a text.

## Alternatives

- Per-section windows with rules that rebuild records (the design this
  replaces): a way down above each window's node, neighboring records' headings
  in the context, records above the node citing their record's heading, the
  holding record's heading exception, and required fields sent back on records
  only the window gives. On the 11 real runs it made 4.6 times the requests,
  sent back 100 times as many answers and left 43 issues against 1, for 1.5
  times the spend, and still split records.
- Grouping only consecutive windows, as the test did: a top-level section the
  reading order comes back to becomes two windows that only a cited heading
  joins.
- A fixed size limit in printed characters: the limit guards the answer's
  length, so it follows `max_output_tokens`, and a user who lowers that gets
  smaller windows rather than unusable answers.
- Cutting a large record only between units: cutting before a section's heading
  keeps subsections whole, with the record's heading in the next window's
  context.
- Context with the headings of neighboring records: they let the model key
  content to a record it does not belong to, and a whole-record window holds its
  own headings.
- Sending the domain schema as the provider's output schema, rewritten for
  OpenAI's strict mode: Anthropic's native output rejects recursion and `anyOf`
  beside `type`; the fixed envelope covers every schema on both providers.
- Re-typing every verbatim string: output tokens dominate and every typo costs a
  retry.
- A flat record list with parent links, or filling parents before children:
  moves structure into code, adds requests, or serializes them.
- The `jsonschema` package: a new runtime dependency for a small subset.
- Keeping `required` on answers: forces the model to invent or misplace values
  it cannot see, as in the IRS runs and the test's four sessions; a retry round
  after the merge for each `domain_invalid` failure would re-ask windows after
  all answers are in and serialize them.
- Sending page furniture by the notes' whole rule, its section's entry included:
  the section is where the page broke, so a Pulaar tab would fill the previous
  lesson, and every running footer would be sent to fill a record. Furniture
  only as context, never sent: no window would hold the gazette's masthead, so
  `issue` could not be filled. Keeping repeated furniture out of `other_text` by
  name: no property name is special.
- Letting context headings never identify a record: a record a later window
  continues, or a section the reading order splits, stays apart.
- Taking an array's keys from its record's schema node (the earliest chosen
  kind) or from the first `x-key` found: when several kinds fit, that is a
  guess, and a wrong guess merges distinct items and loses one.
- Merging records with equal key values within one answer too (the rule this
  revision replaces): it joins records the model gave apart, as the Afrikaans
  run's two cards that each print the week's title, and keeps one of them only
  in `values_differ` issues.
- Having the proposal's default instructions ask for key fields whose values
  differ between every two items the document prints, else `"position"`: a third
  proposal rule is a change to the domain schema step beyond the two the scope
  allows, the model may not follow it, and it does nothing for a user's or an
  edited schema, which the merge must also take as it is.
- Ordering a window by its first unit, page furniture included (the rule this
  revision replaces): furniture sorts at the start of its page, so a window
  holding a page's marks or footer goes before the windows that page prints
  first, as the gazette's 告示 before 政令.
- Ordering array items by their units of the reading flow before page furniture,
  as windows are: it changed no array in the 11 real runs, so items keep their
  rule.
- Keeping the merge order with no sort: the model's order within a window can
  differ from the units' order (Afrikaans week 8's `other_text`). Sorting by the
  earliest identifying place, a place within a unit: the row-major order of
  cells puts the two columns of IMNCI's table of contents in alternation.
- Making a version of the merge rules part of `domain.json`'s fingerprint:
  output versions stay at their first value in this project; deleting
  `domain.json` re-merges for free.
- Pricing all of projection's input at the plain input price, as the other
  steps' estimates do: every window resends one long shared part, which the
  provider serves from its cache; priced in full, the Pulaar guide's 397 windows
  came to 4.4 times their spend.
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
- Checking the proposal rules in code (a field per language, a heading field
  beside each list): code cannot tell languages or headings apart without naming
  them, and the model decides the schema.
