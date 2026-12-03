<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
-->

# Technical Design: assembly, translation and release 0.5.0

## Context

- Scope:
  `.standards/docs/scope/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4.md`.
  Assembly reads every page file and every verdict file and writes
  `document.json`. Translation, off by default, adds a translation of each text.
  Both get the run features the earlier steps have, and the cycle ships 0.5.0.
- Baseline, from `.standards/CONTEXT.md`: pydelity 0.4.0 with three steps. The
  patterns this design follows are page-break verification's (`verifying/`:
  planning, per-output fingerprints over input file bytes, reuse, requests run
  several at a time, checks in an output validator, an opt-in verifier), the
  per-step settings of `PageBreaksConfig`, `LedgerModel` wrappers per agent,
  `SpendGuard`, `attach_pdf`, `PdfWorker` page images, atomic writes and
  validated loads that warn `damaged_output` and make the output again.
- Binding rules from the scope: the model decides how the document fits together
  and code keeps the books; the model points at page content and code copies its
  text; hints never send an answer back; checks may, within `check_retries`; a
  run stops only on an unusable answer or a provider error; one
  structured-output mode per provider; no per-model limits; no backwards
  compatibility. The user style `tony`, selected for this conversation, adds:
  replace old forms outright and list what stops working under **Risks and
  Follow-up**.
- KGForEdGlobal (read-only): only the idea of
  `assert_page_items_consumed_exactly_once`
  (`backend/src/kgfeg/document_ir/utils.py` line 134) is ported: one check that
  reports missing, extra and duplicate pieces together. Its stitching of text
  and tables in code is not ported.
- The eleventh user rework (2026-12-01) adds three corrections after the real
  runs of 2026-12-01: page extraction records each figure description's
  language, which assembly and translation then use (`AC-098`, `AC-099`), and
  assembly's expected cost comes close to what it spends (`AC-100`). Decisions
  21 and 22 hold them. The rest is Documenter's (`AC-101`, `AC-102`).
- The twelfth user rework (2026-12-02) fixes three faults the extra real runs
  found on longer curriculum PDFs: a cell that spans rows can go on past a break
  beside cells that end there (`AC-106`, `AC-107`), a joined unit takes its role
  and label from a piece of its own kind (`AC-108`), and page extraction places
  the pictures inside table cells and lists those it leaves out (`AC-103`,
  `AC-104`, `AC-112`). Decisions 23 to 25 hold them, with build steps 13 to 15.
  Measured on `data/afrikaans_math_grade_1_term_1.pdf`, the pictures on PDF
  pages 8, 11 and 212 are placed images 19 to 145 points on their shorter side,
  and the parts of composite pictures 11 to 15 points. GPF math pages 21–23 and
  CAPS Grade 3 pages 89–90 place no image.
- The fourth implementation re-review (2026-12-02) found that the spanning-cell
  rules of `verdict_joins` reject correct answers: nested labels that start in
  different rows (finding F-003, GPF math PDF pages 22–23) and a label over more
  than one break whose middle page gives its column as one empty cell per row
  (F-004). Extraction gives one label's column in either form (GPF math PDF
  pages 43 and 44), so any page of a label can have either. Decision 23 and
  **Checks** now state the rules page by page, so a label is one spanning cell
  over any number of breaks and a label inside another keeps its own. The same
  revision settles the review's limitations these rules touch: a `repeat` later
  cell, a spanning cell placed below its earlier rows, a label reprinted on a
  middle page, a spanning cell that takes a cell from beside it, and a later
  table whose only kept content is in spanning cells. Build step 16 holds it.
- The final review's F-002 (2026-12-03), from the user's CAPS Grade 3 rerun,
  found that `verdict_joins` rejects every answer for a label in a row split at
  one break (`merge_split_row`) that a continuing cell carries past the next
  break, and for the reverse order, a label that goes on past one break into a
  row split at the next. The spanning cell holds the split row's label cell from
  a table that no piece whose continuing cells it carries names, and the merged
  row's rule, which looks only at cells outside spanning cells, misses the
  label's cells in the split row. So the overview table at PDF pages 28–35 stays
  eight table units. A split row's verdict pairs no cell of the earlier row with
  a cell of the later row (`cell_joins` and `repeats` take any cell of the row),
  so code cannot tell which earlier cell is the label's. Decision 23 and
  **Checks** therefore let a spanning cell hold the cells of a split row whose
  merged row lies within its rows, count them as the merged row's, and give a
  continuing cell that stands on no earlier cell, such as one that goes on from
  a split row's `repeat` cell, the spanning cell that holds its later cell.
  Build step 17 holds it.
- The thirteenth user rework (2026-12-03) follows the user's CAPS Grade 3 rerun,
  whose outline used all 32,000 output tokens (final review R46). An outline
  answer lists every heading unit as a node or as left out, about 780 on CAPS
  Grade 3, and real outlines have taken up to 29,302 tokens there and 21,482 on
  the Afrikaans guide (R48). Facts the design rests on, read on 2026-12-03:
  Anthropic's models overview gives Claude Opus 5.5 a maximum output of 128K
  tokens on the synchronous Messages API, and PydanticAI's Anthropic profile
  caps it at 128,000. Anthropic's Python SDK guide says to avoid a large
  `max_tokens` without streaming, because some networks drop idle connections,
  and the SDK refuses a non-streamed request it expects to take over about 10
  minutes unless the timeout is set. The SDK expects an hour per 128,000 output
  tokens. Anthropic's streaming guide says that with thinking not shown, a
  thinking block streams no text, and `ping` events may come, with no stated
  spacing. pydelity sets the SDK client's timeout itself, so today's assembly
  requests go unstreamed, and its agents run with `agent.run`, which streams
  through the model's `request_stream` when given an event stream handler.
  Decision 26 holds the rework, with build step 18 (`AC-114` to `AC-117`).
- Design mode: feature. Assembly and translation are bounded capabilities built
  on established structure.
- No project references exist for any role.

## Decision

1. **Two steps, two folders.** Assembly runs after page-break verification and
   translation after assembly. Assembly's code is in `src/pydelity/assembling/`
   (`schemas.py`, `prompts.py`, `validators.py`, `agents.py`, `llm.py`, the step
   module `assembly.py`, and `chains.py` for the code that follows the verdicts'
   links and copies text). Translation's is in `src/pydelity/translating/`
   (`schemas.py`, `prompts.py`, `validators.py`, `agents.py`, `llm.py`,
   `translation.py`). `assembling` imports `extracting`, `verifying`,
   `surveying.schemas`, `review`, `costs`, `providers` and `utils`.
   `translating` imports `assembling` (for `DocumentFile` and the plain-version
   requests). Nothing upstream imports either step. `pipeline`, `api`, `report`
   and `costs` import them where they need their types or sizes.
2. **Every page's content is counted in atoms.** An atom is the smallest piece
   assembly accounts for: a list entry of a list item, a cell of a table item,
   and every other item whole. A list with no entries and a table with no rows
   count as one atom each. Each atom ends in exactly one place in
   `document.json`: a unit in the reading flow, a page-furniture unit, or a
   `left_out` record that names the verdict that dropped it. Code checks this
   over the whole document before writing it (`AC-012`), reporting missing,
   extra and duplicate atoms together. Every chain answer is checked the same
   way first (decision 6), so a failure of the whole-document check is a
   pydelity defect: the step raises `AssemblyError` naming the atoms and writes
   nothing.
3. **Each break has one effective verdict.** It is the break file's kept
   verdict, except at a break whose verifier ran and whose `differences` are not
   empty. There, assembly makes one request (agent `arbiter`) that shows both
   pages as page-break verification shows them, both judgments and the survey's
   continuation hints, and asks for a decision in the `BreakVerdict` format
   (`AC-027`). Code checks the decision with page-break verification's own
   checks (`pydelity.verifying.validators.run_checks`), sends a failing one back
   within `advanced.assembly.check_retries`, and keeps and lists a final
   decision that still fails. The decision becomes the break's effective verdict
   and is recorded in `document.json` with its reason. Decisions are made before
   any chain is formed, since they decide the links.
4. **Code follows the links; it decides nothing about content.** From the
   effective verdicts, `chains.py` builds:

   - **Chains.** A chain is a connected group of items. Each piece links its
     earlier and later item. Each two-form box links its table to every item
     inside the containers it pairs with: a box group (the containers the
     container rule below merges) that holds a table item named in
     `mismatched_boxes` links that table to every item inside each of the
     group's containers, nested containers included. A chain also holds the
     items its pieces name in `repeated_items`. Every link is between
     consecutive pages, so a chain covers consecutive pages. A `no_content`
     verdict has no pieces, so it ends every chain (`AC-020`).
   - **Containers.** Page containers linked by an effective verdict's
     `containers`, or by `mismatched_boxes` entries that name two containers,
     merge into one document container (`AC-025`). Its parent is the document
     container of its first piece's parent.
   - **Drops.** The items in `repeated_items`, the first `repeated_header_rows`
     rows of the later table, each cell of the later page's merged row whose
     cell join is `repeat`, and each later cell of a continuing cell whose text
     join is `repeat` (decision 23) are left out (`AC-080`, `AC-022`). Each
     becomes a `left_out` record with its page, the break and whether the kept
     verdict or a decision named it.
   - **Markers.** Each continuation marker is recorded with its item, row and
     cell, its break, and the unit that ends up holding it.
   - **Offered figures.** On each page of a chain, the figure items that follow
     a table piece of the chain directly in reading order, up to the first item
     that is not a figure, are offered to that chain's request, except a figure
     its page file places in a table cell (decision 25), which counts as a
     figure for this rule but is not offered. The model may show an offered
     figure in a cell of the joined table (`AC-024`). A figure is offered to at
     most one chain, since it follows one item. Offering moves nothing: an
     offered figure stays its own unit.

   A verdict value code cannot apply is skipped and listed as a
   `verdict_not_applied` review issue: an ID missing from its page, a link or
   drop that names page furniture, an item named both as a link end and as a
   repeat (it is kept), more repeated header rows than the table has (the rows
   that exist are dropped), a `cell_joins` list whose length does not match the
   merged row (the joins for cells that exist apply), a `repeat` text join on a
   `continue_text` or `continue_entry` piece, a continuing cell whose earlier
   cell is not a cell of the earlier table or whose later cell is not a cell of
   the later table's first row after the repeated header rows, a continuing cell
   naming an earlier or later cell that an earlier continuing cell of the piece
   names, and a `cell_joins` value that is not null for a later cell a
   continuing cell names (the continuing cell's text join applies). The `repeat`
   text join's piece still links its ends but has no text join, so both texts
   are kept and joined by the slot's separator (**Joining text**). This keeps
   assembly running on files that kept failing their checks without losing text
   (`AC-012`, `AC-018`).

5. **One request per chain, showing its pages, its items and its links.** Each
   chain gets one request (agent `joiner`, `AC-021`). Its content, in order: for
   each page of the chain, a text part and the page's upright image (rendered as
   page-break verification renders it, `AC-017`); then a text part with each
   break's effective verdict as it concerns the chain, the pieces the verdicts
   leave out, and the markers; then a cache point, so check retries and the
   verifier read it from the provider's cache. A page's text gives its index and
   number, the turn applied to its image, its writing direction and column
   order, the containers that hold the chain's items, the chain's items as JSON
   lines in the format page-break requests use (boxes on the 0–1000 grid of the
   upright image, list entries with IDs, table rows and cells numbered from 0),
   and the figures offered to the chain. The request carries no other item, no
   text layer and no other step's instructions. Single-page units need no
   request.
6. **The chain answer points at page content, and code copies and joins it.**
   The answer (`ChainAnswer`) says whether the chain could be joined, gives a
   reason, and lists one or more units in reading order. Units refer to page
   content with references and hold none of its text (`AC-095`): an item
   (`p0003-007`), a list entry (`p0003-007.2`), a table row (`p0003-007/r2`) or
   a table cell (`p0003-007/r2/c1`), rows and cells numbered from 0 as the
   request shows them. A text slot (a unit's text, one list entry, one table
   cell) lists the references whose text it joins, in order, and a separator
   (`space`, `no_space` or `newline`) for neighbors no verdict joins. Code
   copies each referenced text from the page files and joins neighbors with the
   verdict's text join or cell join where one applies, else with the slot's
   separator (`AC-022`). A table row either copies a page row whole by
   reference, cells and spans as extracted, or lists its cells, each with its
   references, spans and the offered figures it shows, and code adds to each
   cell the figures page extraction placed in the page cells it holds (decision
   25). The model gives the joined table's rows, header row count and spans, and
   code builds no grid (`AC-078`). Figure, field and formula units name their
   item whole. The model lines up tables of different widths, joins a two-form
   box and places offered figures (`AC-024`). Checks (decision 15) send a
   failing answer back. When retries run out, or the answer says the chain
   cannot be joined, every item of the chain stays its own unit as its page file
   gives it, nothing is left out, and one `chain_split` issue is listed
   (`AC-026`).
7. **Units are copied from the page files, placed by their first piece.** An
   item in no chain becomes one unit as page extraction gave it. Each unit is
   placed where its earliest item is, by page and then by the item's position in
   its page's reading order (`AC-011`). A unit's ID is `u-` and the ID of its
   earliest item, such as `u-p0003-007`. It is the same on every rerun while the
   files it was made from are unchanged (`AC-079`). List entries get IDs
   `<unit id>.<k>` from 1, and each entry lists the page entries or items it
   came from (`AC-015`). A unit copied from one item takes its kind, role and
   label. A unit built from a chain answer takes the answer's kind, and the role
   and label of decision 24. Each text's language is its first source's, except
   a figure's description, which carries the page file's description language
   (decision 21). A unit records each piece's page, item, list entry IDs, page
   container and box as the page file gives them (`AC-013`). `caption_of` names
   the unit that holds the captioned item, or is `None` when that item was left
   out or no item matched. Page furniture (role `artifact`) never joins a chain.
   It goes to `furniture`, outside the flow, unless
   `advanced.assembly.keep_page_furniture` is on, which places each furniture
   unit in the flow where page extraction placed it (`AC-014`).
8. **One request builds the outline.** It (agent `outliner`) carries the whole
   PDF, attached as the survey attaches it (`attach_pdf`, with the upload reused
   from `uploads.json` while usable), and a text part with the heading units
   (role `heading`, in the flow) with their IDs, page indexes and numbers, boxes
   on a 0–1000 grid of the page and text; the contents-page units (role
   `navigation`) with their entries, rows and text; the PDF's bookmarks from
   `pdf_facts.json`, numbered from 0; and the survey's profile under a heading
   that calls everything but the PDF hints (`AC-081`). The answer gives each
   heading unit kept in the outline with its parent (or none), each heading unit
   left out with a reason (such as a box or table title, brief E14), and each
   contents entry or bookmark that matches no heading in the outline, with a
   reason (`AC-082`). Code checks the answer (decision 15) and lists every
   left-out heading and unmatched entry. Code compares no text. A document with
   no heading units gets an empty outline without a request. Each unit's
   `section_path` is the outline ancestors of its section, outermost first: for
   a body unit, the last outline node before it in reading order and that node's
   ancestors; for an outline node, its own ancestors (`AC-031`). Walking parents
   stops at a root, at a parent that is not a node, or at a node seen before, so
   a kept outline that failed its checks still gives every unit a path. In the
   same pass, code gives each unit `section_path_text`, one string per
   `section_path` entry in the same order (`AC-097`): the `text` of that heading
   unit's `Text`, as printed and joined across pages, or the unit's `label` when
   its `Text` is `None` or blank. A path entry that names no unit, which only a
   kept outline failing its `headings` check can produce, gets an empty string,
   so both lists always have the same length. The strings are copied, never
   requested, and are not `Text`s, so they get no plain version or translation.
   `section_path` and `DOCUMENT_SCHEMA_VERSION` (`"1.0"`) do not change.
9. **Plain versions come from their own text-only requests.** After the units
   are final, every text in them (decision 12's `Text`) that has no current
   plain version goes into batch requests (agent `simplifier`) of up to 200
   texts and 12,000 characters, in reading order, identical texts in the same
   language sent once. Each text is a JSON line with a local ID, its language
   and the text. The answer gives each ID a plain version, or `null` when the
   text needs no change, in which case code sets the plain version equal to the
   text. `null` keeps output small, since most texts carry no marks. The
   instructions state the aim in general terms, plain words without the marks
   and notation that annotate them, and list no particular mark and no example
   (`AC-089`, `AC-096`). The user's assembly instructions come last. Code checks
   only that each text sent gets exactly one plain version (`AC-087`). Joining
   in a chain request instead would need a second path for single-page units, so
   one text-only path serves every text.
10. **Translation translates texts, then gives the translations plain versions
    through the same plain-version requests.** With `translate_to` set,
    translation reads `document.json` and sends each text without a current
    translation in batches (agent `translator`) built as in decision 9. A text
    whose language and script match `translate_to` (`langcodes`, comparing the
    maximized tags' language and script) is not sent (`AC-039`). Its translation
    is a copy of the text. The answer gives each ID one translation.
    Translations become texts in the target language, and while `plain_text` is
    on they get plain versions from decision 9's requests made with
    translation's model, settings and instructions, under the agent name
    `simplifier` in step `translation` (`AC-091`). Text joined across pages is
    one text, so it is translated as one unit (`AC-085`). Since each entry and
    cell is its own text, lists and tables keep their entries and cells
    (`AC-040`).
11. **A verifier reviews each answer, all or none.** With a step's verifier on,
    every answer its model gives is reviewed by a second request (agent
    `verifier`) right after it is accepted: assembly's chain answers, decisions,
    outline and plain-version batches (`AC-047`), and translation's batches and
    its plain-version batches (`AC-048`). The request is the answer's own
    request with "The answer to review:" and the answer added, under the step's
    instructions only. The verdict passes the answer or lists problems and may
    give a full correction, kept only when it passes every check, as page
    extraction keeps one. A problem whose correction is not kept becomes a
    `verifier` issue. A decision's verifier runs before chains are formed, so a
    kept correction changes the links.
12. **Answers are saved as they arrive, and `document.json` is built from
    them.** Each step keeps its answers in its own folder, `assembly/` or
    `translation/`, one JSON file per answer, written atomically when the answer
    is accepted and again when its verification arrives (`AC-057`). A file is
    named by its kind and the first 16 hex digits of its fingerprint, such as
    `assembly/chain-3f2a9c41d07b8e65.json`. Its fingerprint covers what the
    answer is made from (**Answer files**). An answer is reused when its file is
    valid, its fingerprint matches, `overwrite` is off, and it holds a
    verification or the step's verifier is off. A matching file without a
    verification, while the verifier is on, keeps its answer and gets only the
    verifier's request (`AC-056`). Plain versions and translations are looked up
    per text, by a key over the text, its language and what the batch was made
    from, so a batch's other texts do not matter (`AC-092`, `AC-094`).
    `overwrite` empties the step's folder before the step's first request. Files
    no longer used stay until then (**Risks and Follow-up**).

    `document.json` is written atomically at the end of the step. Assembly
    reuses it without building it again when it is valid, its assembly
    fingerprint matches, `overwrite` is off, and `assembly.verified` is true or
    assembly's verifier is off (`AC-054`). Otherwise assembly builds it from the
    page files, verdicts and answer files, requesting only what has no current
    answer. A page file or verdict made again changes the inputs of only the
    chains, decisions and texts that depend on it, so only those are requested
    again.

    While `plain_text` is off, assembly makes no plain-version request. Each
    text keeps the plain version the previous `document.json` held for the same
    text and language, unless `overwrite` is on (`AC-092`). The same holds for
    translations whenever assembly builds `document.json`: each text keeps the
    previous file's translation and its plain version for the same text and
    language, unless `overwrite` is on, and `translation` keeps the previous
    language with no fingerprint. With `translate_to` unset, nothing else
    happens to them (`AC-094`). With it set, translation drops every held
    translation in another language, reuses current ones, and requests the rest.
    A damaged or missing previous `document.json` holds nothing.

13. **The run goes survey, page extraction, page-break verification, assembly,
    translation, with a pause after each step that wrote new output.** After
    page-break verification, a run that wrote at least one verdict file stops
    `paused` before assembly when `pause` is on (`AC-005`). Assembly is skipped,
    with no request, when page-break verification was skipped for a page without
    a current page file (`AC-003`). The existing `missing_page_files` warning
    names those pages and says that page-break verification and assembly need a
    page file for every page. A one-page PDF skips page-break verification and
    runs assembly (`AC-004`). With `translate_to` set, a run in which assembly
    requested a chain, a decision or the outline stops `paused` before
    translation when `pause` is on (`AC-041`). New plain versions alone do not
    pause it. Translation is recorded in `run.json` only when `translate_to` is
    set. The cost estimate, the spending question, the `max_cost` check on it
    and the API-key checks stay once per run, in the first step that makes a
    request, now one of five (`AC-052`). Every step the run does not reach is
    recorded `skipped`.
14. **Settings follow page-break verification's.** `advanced.assembly` and
    `advanced.translation` hold `check_retries`, `concurrent_requests`,
    `effort`, `instructions`, `max_output_tokens`, `model`,
    `request_timeout_seconds` and `verify`, and assembly also holds
    `keep_page_furniture`. `Config` gains `plain_text` and `translate_to`, and
    the properties `assembly_model`, `translation_model`, `verify_assembly` and
    `verify_translation`. Default models are new constants
    `DEFAULT_ASSEMBLY_MODEL` and `DEFAULT_TRANSLATION_MODEL`
    (`anthropic:claude-opus-5-5`) in `providers/profiles.py`. The CLI gains
    `--translate-to`/`-t` and `--no-plain-text`/`-npt`. No `advanced.*` setting
    is a CLI option (`AC-008`, `AC-009`, `AC-043`, `AC-044`, `AC-046`, `AC-092`,
    `AC-085`).
15. **Assembly and translation have checks and no hints.** Every comparison is
    of an answer with itself, the page files, the verdicts or the request.
    Nothing compares an answer with the survey's findings, the contents pages or
    the bookmarks. Those reach only the model, and the outline answer's own
    findings about them are listed as issues. So no hint difference exists to
    send back or fail anything (`AC-050`). Checks, in run order:

    - chain answers: `references`, `kinds`, `coverage`, `verdict_joins`;
    - decisions: page-break verification's `ids`, `continues`, `duplicates`,
      `joins`, `furniture`, `header_rows`, `repeats`, `markers`;
    - the outline: `tree`, `order`, `headings`, `navigation`;
    - plain-version batches: `plain_versions`;
    - translation batches: `translations`.

    A chain answer still failing a check when retries run out is not kept
    (decision 6). Every other final answer still failing a check is kept and
    listed, and the run goes on (`AC-030`, `AC-040`, `AC-087`).

16. **The ledger names what each request was about.** `cost.jsonl` lines gain
    `target`: the chain's unit ID for a chain request and its verifier,
    `batch <n>` for a plain-version or translation batch, and `None` otherwise.
    `page_index` is a chain's first page and a decision's earlier page, and
    `None` for the outline and batches (`AC-051`).
17. **A failed request stops the run, and answers already saved stay.** A
    provider error after the provider retries, a timeout, a refusal, used-up
    output tokens or no answer in the format, from any assembly or translation
    agent, raises `ProviderError`, or the new `AssemblyError` or
    `TranslationError` naming the agent and what the request was about. The
    step's other requests are canceled, the step and the run end `failed`, the
    CLI shows the error and exits `FAILED` (1), and Python raises it (`AC-058`).
    No `document.json` is written by the failed step, and the next run reuses
    every saved answer.
18. **The report gets a document section.** After the breaks, the report shows
    the outline as a nested list linked to its units, then every unit in reading
    order with its kind, role, ID, pages, text, plain version and translation,
    tables as HTML tables with their spans, and units joined across pages marked
    with the pages they join. It also shows page furniture, the pieces left out
    and the markers, each decision with its reason, and each step's verifier
    outcomes or that none ran. Each assembly and translation issue links to its
    unit's card, or to its page when no unit applies (`AC-059`).
19. **Python functions and `load`.** `assemble()`/`aassemble()` and
    `translate()`/`atranslate()` take what `verify_breaks()` takes, run or reuse
    every earlier step, never pause, write no `run.json` and no report, and
    return the `DocumentFile`, or `None` with the warning when a page lacks a
    current page file (`AC-006`, `AC-042`). `translate()` raises `ConfigError`
    when `translate_to` is unset. `RunResult` gains `document`, and `load()`
    returns `document.json` only when its inputs name the bytes of the page
    files and verdict files `load` returns, for every page and break (`AC-007`).
20. **PDF uploads follow the step's provider.** `attach_pdf` and
    `replace_missing_upload` take the step's model choice instead of reading
    `config.survey_model`, so the outline's upload is made, reused and recorded
    for assembly's provider. With the survey's provider, the survey's upload is
    reused.
21. **A figure's description carries its own language.** The extractor's answer
    gives each figure `description_language`, the BCP-47 tag of the language it
    wrote the description in. The item's `language` stays the language of the
    item's text, which for a figure is the text printed inside it. The
    extraction rules ask for the description's tag in their paragraph on
    languages, with the same tag rules as an item's (`mul`, `und`, `zxx`), and
    name no language. The extraction verifier gets the same rules. The
    `languages` check also fails a description language that is not a valid tag,
    so the answer goes back within extraction's check retries, and a final one
    still failing is kept and listed, as for an item's language. Code puts a
    valid tag in standard form, as it does an item's, and the page file's
    `Figure` holds it (`AC-098`). Assembly gives the description's `Text` that
    language and the figure's printed text the item's. Translation needs no
    change. It compares each `Text`'s own language with `translate_to`, so a
    description in a language other than the target is sent, whatever the
    language of the text inside the figure, and gets a translation and, while
    `plain_text` is on, a plain version of it (`AC-099`). Extraction's
    `PROMPT_VERSION` and `PAGE_SCHEMA_VERSION` do not change (a non-goal of the
    scope). A page file that holds a figure without the new field fails to load,
    so the run warns `damaged_output` and extracts the page again, and
    page-break verification and assembly follow through their fingerprints over
    page-file bytes. A page file with no figure still loads and is reused, since
    the new rule changes nothing it holds.
22. **Assembly's expected cost rests on measured sizes, and its maximum does not
    change.** The default real runs of 2026-12-01 (six PDFs, 35 pages, 29
    breaks, 3 chains) measured every assembly request: a chain answer took 130
    to 1,370 output tokens, an outline 200 to 1,480, a batch of plain versions
    70 to 1,850, and the PDF in the outline request about 1,900 to 6,100 input
    tokens a page, 2,700 on average. The estimate built so far assumed 4,000,
    8,000, 4,000 and 7,784, and one chain at every break before the verdicts
    exist. Its expected cost now uses:

    - `TYPICAL_CHAIN_OUTPUT_TOKENS` 1,000, `TYPICAL_OUTLINE_OUTPUT_TOKENS` 1,500
      and `TYPICAL_PLAIN_OUTPUT_TOKENS` 1,500. `TYPICAL_DECISION_OUTPUT_TOKENS`
      stays 4,000, since no real run made a decision.
    - A new `TYPICAL_PDF_TOKENS_PER_PAGE` of 3,000 for each PDF page a request
      carries, or the provider profile's `pdf_tokens_per_page` when that is
      lower. The maximum and `SpendGuard`'s reservation keep the profile's
      figure, and the survey's estimate does not change (a non-goal of the
      scope).
    - Before the verdicts exist, the one two-page chain per break goes to
      `estimate_assembly` as `possible_chains`, beside `possible_decisions`.
      Each counts in the expected cost at a new `TYPICAL_CHAIN_BREAK_SHARE` of
      0.25 of its cost, its verifier request included, and in full in the
      maximum and the request count. Once the verdicts exist, the plan gives the
      real chains, which count in full, as now.

    With these rules the six PDFs' assembly estimates total $1.91 before their
    page files exist and $1.43 once their page files and verdicts exist,
    computed from the 2026-12-01 output folders against $1.55 spent (`AC-100`).
    Before page files exist, a share of 0 gives $1.27, a third $2.12 and a half
    $2.54. The share is a round figure above these runs' 3 chains in 29 breaks,
    since the W-9 instructions had 5 chains in 6 breaks in the verifier run.
    Every other part of the estimate stays as it is: the request sizes, the
    plain-version batches before page files exist, the decisions, the verifier
    rule and the maximum.

23. **A verdict names the cells that go on past a break, and assembly keeps each
    one cell.** `ContinuingPiece` gains `continuing_cells`, a list for
    `append_rows` and `merge_split_row` (empty when no cell goes on) and null
    for every other join, as `cell_joins` is (`AC-106`). Each `ContinuingCell`
    names a cell of the earlier table whose rows reach that table's last row, by
    `earlier_row` and `earlier_cell`, and, in `later_cell`, the cell under it in
    the later table's first row after the repeated header rows, or null when
    that row has no cell there. Its `text_join` says how the later cell's text
    joins the earlier cell's, with the values and meanings of `cell_joins`:
    `space`, `no_space`, `dehyphenate`, `newline`, `repeat` when the later cell
    only repeats the earlier cell's text, or null when either has no text or
    there is no later cell. The piece's join still says what the first row after
    the break is: a new row (`append_rows`) or the split row's continuation,
    merged cell by cell (`merge_split_row`). In `merge_split_row`, a later cell
    that a continuing cell names gets null in `cell_joins`, so one value joins
    it. The later row is implied, so a verdict cannot name a later cell in the
    wrong row.

    Page-break verification's checks treat the field as they treat the others.
    `joins` fails a continuing cell whose earlier cell is not in the earlier
    table or does not reach its last row (its row plus `row_span` is less than
    the number of rows), whose later cell is not in the later table's first row
    after the repeated header rows, whose text join is not null when it has no
    later cell, and an earlier or later cell named twice, and, in
    `merge_split_row`, a named later cell whose `cell_joins` value is not null.
    `repeats` fails a `repeat` later cell whose text is empty or does not match
    the earlier cell's text, as it does a `repeat` cell join. The verifier's
    comparison gives one `verdicts_differ` difference for each earlier cell that
    one verdict names and the other does not, or names with another later cell
    or text join. The decision at a break whose judgments differ answers in the
    same format and is checked with the same checks (`AC-027`). The verdict
    rules explain the field in their paragraph on tables, with a label that
    spans the rows beside it as the example. They also say that when a page
    gives such a label's column as one cell per row, such as its text over empty
    cells or only empty cells, the continuing cell names the cell in the table's
    last row, even when it is empty, since that is the cell that reaches the
    last row.

    Assembly applies the field (`AC-107`). The later cell of a `repeat` is left
    out (decision 4). Each continuing cell stands on an earlier cell: its own,
    or, when the verdicts leave its own out as the `repeat` later cell of a
    continuing cell at the break before, the earlier cell that one stands on. So
    a label reprinted on a middle page goes on from the cell that printed it
    first. A continuing cell whose earlier cell is left out in any other way,
    such as a split row's `repeat` cell, stands on none, and its spanning cell
    is the answer cell that holds its later cell when the verdicts keep one
    (**Checks**). The pair of the earlier cell a continuing cell stands on and
    its later cell joins by the continuing cell's text join (**Joining text**).

    The chain request lists `continuing_cells` with each piece. Its rules say
    that a label that goes on past a break is one cell, the spanning cell, in
    the table unit that holds both tables. Its sources take the label's cells
    page by page, each page's from top to bottom: on the page before a break,
    any cells above the earlier cell that the page gives for the same label,
    such as its text over an empty earlier cell, then the earlier cell; on the
    page after it, the later cell when one is named and not left out, then any
    cells under it that its span covers, such as empty cells. A label that goes
    on past several breaks is one spanning cell over all its pages, whether a
    middle page gives its column as one cell or as one cell per row, and a label
    inside another label keeps a spanning cell of its own. The spanning cell's
    `row_span` covers its rows on every page, and every other cell stays in its
    own row. A label that also sits in a row split at a break, before or after
    the break where it goes on, is still one spanning cell. It holds the label's
    cells in the earlier table's last row and the later table's merged row with
    its cells on the other pages, its rows include the merged row, and the
    merged row's other cells hold the rest of the split row. So a row split at
    one break whose label goes on past the next, or a label that goes on into a
    row split at the next break, is one table with one label cell over every
    page it covers (CAPS Grade 3 PDF pages 31–33). `verdict_joins` checks this
    page by page (**Checks**), so the rules hold for any number of breaks, and
    `coverage` still sends back an answer that loses, repeats or adds a piece.

24. **A joined unit takes its role and label from a piece of its own kind.** A
    unit built from a chain answer takes its role and label from its first
    piece, in reading order, whose item has the unit's kind, or from its first
    piece when none has (`AC-108`). A table joined across pages whose first
    piece is a heading item, a text item, is a table unit with its first table
    piece's role and label, so the outline request never sees it as a heading
    and no `section_path` names it. A list joined from a text item and a list
    item takes the list's role and label. The unit's ID, container and each
    text's language still come from its earliest piece and its first source, as
    decision 7 says.

25. **Page extraction places each picture in its table cell, and a hint lists
    the images inside a table that no figure covers.** The extractor's
    `AnswerFigure` gains `cell`: the table cell that shows the figure, as an
    `AnswerFigureCell` with the table item's `table` ref and the `row` and
    `cell` positions in that table, from 0, or null when no table cell shows it
    (`AC-103`). The page file's `Figure` gains `cell`, a `FigureCell` with the
    table's item ID, mapped from the ref as `caption_of` is; a ref that names no
    item gives null. The extraction rules say, in the figure line of their
    paragraph on content, that each picture shown inside a table cell is a
    figure item of its own, after its table in reading order, with its
    description, its description's language and the text printed in it, and its
    `cell` set; and that every other figure has `cell` null. The verifier gets
    the same rules. The `content` check fails a `cell` whose `table` names no
    table item on the page or whose row or cell that table does not have, and
    the answer goes back within extraction's check retries, as for any content
    problem. `item_line` shows a figure's `cell` in its `figure`, so page-break
    and chain requests see where each picture sits. A figure whose `cell` names
    a table item and a cell it has is a placed figure.

    In `document.json` each placed figure stays a figure unit where its item is
    in reading order, and the cell that holds its page cell lists its unit ID in
    `figures` (`AC-104`). For a table copied from one item, that cell is the
    copy of the page cell. For a joined table, it is the answer's cell whose
    sources hold the page cell, or the copy of that cell in a row the answer
    copies whole. A cell lists the figures its answer gives, then the placed
    figures of the page cells it holds, in reading order. A placed figure is
    never offered to a chain (decision 4), and `references` fails a cell's
    `figures` entry that names one, since code places it. A placed figure whose
    page cell a verdict leaves out stays its own unit, and no cell lists it.

    `read_page_text` also reads where the page places images: each image
    placement, inline images included, whose shorter side is at least 18 points
    on the displayed page, as a box on the upright grid, in `PageText.images`.
    Smaller images are taken as icons, bullets, checkboxes or parts of a larger
    picture. A new extraction hint, `images_dropped`, runs last (`AC-112`). For
    each table item of the answer, it takes each such image whose center lies
    inside the table's box, leaves out an image whose box holds the whole
    table's box, such as a scanned page or a background, and gives one
    difference, with the table's ref and the image's box, for each image whose
    center no figure item's box covers. A figure covering several images covers
    each of them. Boxes compare within the tolerance `_CONTAINER_TOLERANCE` that
    the container checks use. As a hint it never sends the answer back. Its
    differences go on the review list with the page and the table's item ID, and
    the verifier's request lists them with the other hints' differences.
    Pictures the PDF draws as vector graphics are not counted (a non-goal of the
    scope).

    Extraction's and page-break verification's `PROMPT_VERSION` and the page and
    break files' `schema_version` stay as they are (the scope's assumptions). A
    page file holding a figure without `cell`, a verdict file with a piece
    without `continuing_cells`, and an assembly decision file or a
    `document.json` holding such a verdict fail to load, so a run warns
    `damaged_output` and makes them again (**Risks and Follow-up**).

26. **Assembly allows the default model's longest answer and streams its
    requests.** `advanced.assembly.max_output_tokens` defaults to 128,000, the
    most Claude Opus 5.5 gives in one answer on the Messages API, thinking
    included, since the request's `max_tokens` bounds thinking and text together
    (`AC-114`). The default is the same with every model. The one setting still
    covers every assembly request (chains, decisions, the outline, plain-version
    batches and their verifiers), so the docs and the error for used-up output
    tokens name one setting, and a long chain gets the same room. Translation's
    and the earlier steps' limits do not change (a non-goal of the scope).

    Every assembly request streams (`AC-115`), as Anthropic's guide asks for a
    large `max_tokens`. When the model's step is assembly, `run_agent` passes
    `agent.run` an event stream handler that ignores the events, so PydanticAI
    sends each request through `LedgerModel.request_stream`, which checks
    `max_cost`, holds the request's reserve and records the answer as `request`
    does. OpenAI's Responses requests stream the same way. The answer, its
    checks and retries, its ledger line and the errors are the same as for an
    unstreamed request with the same reply. A streamed request is recorded once,
    when its stream ends, also when its answer then fails as refused, cut off or
    unusable, as an unstreamed one is. Translation's requests, which also go
    through `run_agent`, stay unstreamed.

    `advanced.assembly.request_timeout_seconds` defaults to 3,600 (`AC-115`). On
    a streamed request the SDK client's timeout bounds connecting, sending and
    each wait for the next part of the answer, not the whole answer. While the
    model thinks, the stream carries no text, since pydelity's requests show no
    thinking, so one wait can last as long as an answer's thinking, up to
    128,000 tokens. 3,600 seconds is the time Anthropic's SDK expects 128,000
    output tokens to take, so with the defaults only `max_output_tokens` ends an
    answer early. The PDF upload on assembly's client gets the same timeout.

    The estimate and `SpendGuard` already count each request's output at
    `max_output_tokens`, so the "at most" figure and the reserve held against
    `max_cost` follow the setting with no code change. At Claude Opus 5.5's $20
    per million output tokens, each assembly attempt now counts $2.56 of output
    in the maximum, against $0.64. The expected cost does not change.
    `max_output_tokens` stays among each assembly answer's inputs (**Answer
    files**), as in the earlier steps.

    With a model that allows fewer output tokens, what happens depends on
    PydanticAI. For a Claude model whose maximum PydanticAI holds below the
    setting, 64,000 for Claude Opus 4.5, Sonnet 4.5 and Haiku 4.5, it lowers
    each request's limit to that maximum, so the request goes out, and an answer
    that uses it up stops the run with `AssemblyError` naming the setting at its
    own value. Every other model gets the setting as it is, and a provider that
    rejects it stops the run with `ProviderError` (`AC-058`). So the scope's
    constraint that the provider rejects the request holds for those other
    models only. Either way, lowering the setting to the model's maximum makes
    the estimate, the reserve and the error match the model, which the docs say
    (`AC-116`). The attribute docstrings of `AssemblyConfig.max_output_tokens`
    and `request_timeout_seconds` state these facts, so the generated
    configuration page carries them.

### Defaults

| Setting                                        | Default  | Range                    |
| ---------------------------------------------- | -------- | ------------------------ |
| `advanced.assembly.check_retries`              | `2`      | 0–5                      |
| `advanced.assembly.concurrent_requests`        | `8`      | 1–32                     |
| `advanced.assembly.effort`                     | `high`   | `low`, `medium`, `high`  |
| `advanced.assembly.instructions`               | `null`   | text; blank is unset     |
| `advanced.assembly.keep_page_furniture`        | `false`  | bool                     |
| `advanced.assembly.max_output_tokens`          | `128000` | > 0                      |
| `advanced.assembly.model`                      | `null`   | `<provider>:<model-id>`  |
| `advanced.assembly.request_timeout_seconds`    | `3600`   | > 0                      |
| `advanced.assembly.verify`                     | `null`   | bool, or `null` (follow) |
| `advanced.translation.check_retries`           | `2`      | 0–5                      |
| `advanced.translation.concurrent_requests`     | `8`      | 1–32                     |
| `advanced.translation.effort`                  | `high`   | `low`, `medium`, `high`  |
| `advanced.translation.instructions`            | `null`   | text; blank is unset     |
| `advanced.translation.max_output_tokens`       | `32000`  | > 0                      |
| `advanced.translation.model`                   | `null`   | `<provider>:<model-id>`  |
| `advanced.translation.request_timeout_seconds` | `600`    | > 0                      |
| `advanced.translation.verify`                  | `null`   | bool, or `null` (follow) |
| `plain_text`                                   | `true`   | bool                     |
| `translate_to`                                 | `null`   | BCP-47 tag               |

Assembly's output limit and timeout follow decision 26. `translate_to` is
checked and put in standard form as `languages` tags are. Batch limits (200
texts, 12,000 characters) are constants in `assembling/prompts.py`, not
settings.

### Names for the user's approval

The scope approved the step nouns, `document.json`, the four functions, the four
`Config` properties, `keep_page_furniture`, `translate_to`, `plain_text`,
`--translate-to`/`-t`, `--no-plain-text`/`-npt`, and the `model`, `effort`,
`instructions` and `verify` settings of each step. Developer gets the user's
approval of each of these before the build step that creates it:

| Kind                  | Proposed names                                                                                                                                     |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Settings              | `check_retries`, `concurrent_requests`, `max_output_tokens`, `request_timeout_seconds` under `advanced.assembly` and `advanced.translation`        |
| Folders and files     | `assembly/`, `translation/`, answer files `chain-`, `decision-`, `outline-`, `plain-`, `translation-` plus 16 hex digits                           |
| Agents (`cost.jsonl`) | `joiner`, `arbiter`, `outliner`, `simplifier`, `translator`, `verifier`                                                                            |
| Checks                | `references`, `kinds`, `coverage`, `verdict_joins`, `tree`, `order`, `headings`, `navigation`, `plain_versions`, `translations`                    |
| Other review issues   | `chain_split`, `contents_unmatched`, `heading_left_out`, `verdict_not_applied`                                                                     |
| Output fields         | `Text.plain`, `Text.translation`, `Text.translation_plain`, `cost.jsonl` `target`, and the other `document.json` fields in **`document.json`**     |
| Page file field       | `description_language` on a figure, in the extractor's answer and the page file (decision 21)                                                      |
| Page file fields      | `cell` on a figure, `AnswerFigureCell` and `FigureCell` with `table`, `row` and `cell`, in the extractor's answer and the page file (decision 25)  |
| Verdict fields        | `continuing_cells` on a piece, `ContinuingCell` with `earlier_row`, `earlier_cell`, `later_cell` and `text_join` (decision 23)                     |
| Extraction hint       | `images_dropped` (decision 25)                                                                                                                     |
| Python names          | `AssemblyError`, `TranslationError`, `DocumentFile`, modules `assembly.py`, `chains.py`, `translation.py`, constants `DEFAULT_ASSEMBLY_MODEL`, ... |

A renamed item changes no decision here. Decision 26 adds no name.

## Acceptance Coverage

- `AC-001`: Decision 13. `run_pipeline` gains assembly after page-break
  verification. The CLI and `arun` share it.
- `AC-002`: Decisions 2 and 13. Assembly runs only after page-break verification
  covered every break in the same run, reused or judged, from `current_pages`,
  which leaves out other PDFs' files and files made from other inputs.
- `AC-003`: Decision 13 and **Warnings**.
- `AC-004`: Decision 13. A PDF with one page has no breaks and no chains.
- `AC-005`: Decision 13 and **Pauses**.
- `AC-006`: Decision 19 and **Python API**.
- `AC-007`: Decision 19 and **`load()`**.
- `AC-008`: Decision 14 and **Settings**.
- `AC-009`: Decision 14, **Requests** (the user's instructions come last in
  every assembly request and its verifier's, and in no other step's).
- `AC-010`: **Settings** (example files).
- `AC-011`: Decision 7 and **`document.json`**.
- `AC-012`: Decision 2 and **Checks**.
- `AC-013`: Decision 7 (`Unit.pieces`).
- `AC-014`: Decision 7.
- `AC-015`: Decision 7 (`UnitEntry`).
- `AC-078`: Decision 6 and **Chain answer**.
- `AC-079`: Decision 7.
- `AC-098`: Decisions 7 and 21, **Page files** and **`document.json`**
  (`UnitFigure`).
- `AC-103`: Decision 25 and **Page files** (`cell`, the extraction rule and the
  `content` check).
- `AC-104`: Decisions 4, 6 and 25 and **`document.json`** (`UnitCell.figures`).
- `AC-112`: Decision 25 and **Review issues** (`images_dropped`).
- `AC-017`: Decisions 5 and 8. Chain and decision requests show upright images
  rendered by `PdfWorker.page_image` with each page file's `rotation`, boxes on
  the upright grid, and the direction and column order. Text joins come from
  verdicts and the model, never from code rules. The outline request carries the
  PDF as the survey sends it, as `AC-081` requires, and its heading boxes are on
  the grid of the upright page. `AC-017`'s last sentence covers the page images
  assembly draws, as the user confirmed on 2026-11-30 (**Risks and Follow-up**).
- `AC-018`: Decision 4 (values code cannot apply), decision 7 (`caption_of` and
  `container` of `None`), decision 8 (parent walk). Assembly reads no profile
  range or artifact mapping. The outline request passes the profile as a hint.
- `AC-019`: Decisions 9 and 10 and **Requests**. Prompts, fields and defaults
  name no document type and no language, and code holds no word list or pattern.
  The only language logic is `langcodes` tag comparison.
- `AC-020`: Decisions 3 and 4.
- `AC-021`: Decision 5.
- `AC-095`: Decision 6 and **Chain answer**.
- `AC-022`: Decisions 4 and 6 and **Joining text**.
- `AC-080`: Decision 4 (drops and markers) and **`document.json`** (`left_out`,
  `markers`). Kept text is copied unchanged.
- `AC-024`: Decisions 4 (two-form boxes, offered figures) and 6.
- `AC-025`: Decision 4 (containers).
- `AC-026`: Decisions 6 and 15 and **Checks**.
- `AC-027`: Decision 3.
- `AC-106`: Decision 23 and **Verdicts**.
- `AC-107`: Decisions 4 and 23, **Joining text** and **Checks**
  (`verdict_joins`, `coverage`).
- `AC-108`: Decision 24.
- `AC-028`: Decision 8 and **`document.json`** (`outline`).
- `AC-081`: Decision 8 and **Outline request**.
- `AC-030`: Decisions 8 and 15 and **Checks**.
- `AC-031`: Decision 8.
- `AC-097`: Decision 8 and **`document.json`** (`Unit.section_path_text`).
- `AC-082`: Decision 8 and **Review issues**.
- `AC-089`: Decision 9 and **`document.json`** (`Text`).
- `AC-096`: Decision 9 and **Plain-version request**.
- `AC-087`: Decisions 9 and 15.
- `AC-092`: Decisions 9 and 12.
- `AC-093`: Decision 13 and **Cost estimate**.
- `AC-085`: Decision 10.
- `AC-039`: Decision 10.
- `AC-099`: Decisions 10 and 21. Translation's code does not change.
- `AC-040`: Decisions 10 and 15.
- `AC-041`: Decision 13.
- `AC-042`: Decision 19.
- `AC-043`, `AC-044`: Decision 14 and **Settings**.
- `AC-091`: Decision 10.
- `AC-045`: Decisions 11 and 12 (`verification` is `None` and
  `assembly.verified` and `translation.verified` are false when no verifier
  ran).
- `AC-046`: Decision 14.
- `AC-047`, `AC-048`: Decision 11 and **Verifier requests**.
- `AC-049`: **Review issues**.
- `AC-050`: Decision 15.
- `AC-051`: Decision 16.
- `AC-052`: Decision 13 and **Cost estimate**.
- `AC-100`: Decision 22 and **Cost estimate**.
- `AC-053`: Every request goes through a `LedgerModel` wrapper, whose
  `SpendGuard.reserve` holds each request's highest cost while it runs, so
  concurrent requests are checked together.
- `AC-054`: Decision 12 and **Answer files**.
- `AC-094`: Decisions 12 and 13.
- `AC-056`: Decision 12.
- `AC-057`: Decisions 12 and 17.
- `AC-058`: Decision 17.
- `AC-059`: Decision 18.
- `AC-064`, `AC-113`: **Test seams**. Tester writes the tests.
- `AC-065`: No architectural impact. CI's matrix and required checks stay as
  they are.
- `AC-066`: **CI and release** (the smoke script runs assembly and translation).
- `AC-067`, `AC-069`: No architectural impact. The build, the metadata check and
  release-please's setup stay as they are, and Developer leaves `release-please`
  configuration alone.
- `AC-068`: **CI and release** (package description).
- `AC-070`, `AC-072`, `AC-073`, `AC-074`: No architectural impact. Documenter
  writes the guides, README and `artifacts/next_cycle_inputs.md`, using this
  design's contracts.
- `AC-071`: **Docs generator**.
- `AC-101`: No architectural impact. Documenter corrects the README and the
  guides to match the code, which the scope leaves unchanged for these
  statements. The final review's L4 cites the code behind each one.
- `AC-102`: Decisions 21 and 22. The field docstrings of **Page files** and
  `UnitFigure` feed the generated reference pages (**Docs generator**), and
  Documenter writes the guides from decisions 21 and 22.
- `AC-110`: Decisions 23 to 25. The docstrings of `ContinuingCell`,
  `AnswerFigureCell`, `FigureCell` and `UnitCell.figures`, and the hint's entry,
  feed the generated reference pages (**Docs generator**), and Documenter writes
  the guides from decisions 23 to 25.
- `AC-075`, `AC-076`, `AC-077`: No architectural impact. They rest on the user's
  review of real runs.
- `AC-111`: No architectural impact. It rests on the user's review of real runs,
  which need page files and verdicts made with decisions 23 and 25 on the pages
  concerned (**Risks and Follow-up**).
- `AC-114`: Decision 26 and **Defaults**.
- `AC-115`: Decision 26, **Defaults** and **Requests**.
- `AC-116`: Decision 26. The attribute docstrings of
  `AssemblyConfig.max_output_tokens` and `request_timeout_seconds` feed the
  generated configuration page (**Docs generator**), and Documenter writes the
  guides from decision 26.
- `AC-117`: No architectural impact beyond decision 26. It rests on the user's
  real run of CAPS Grade 3 (**Risks and Follow-up**).

## Components

- `assembling/chains.py` — pure code over page files and effective verdicts:
  atoms, chains, drops, markers, document containers, offered figures, units
  copied from page files, applying a chain answer (copying and joining text),
  reading order, section paths and the whole-document atom check.
- `assembling/schemas.py` — `ChainAnswer`, `OutlineAnswer`, `PlainAnswer`, their
  verifier verdicts, the answer file models, `DocumentFile` and its parts.
  Decisions reuse `BreakVerdict`.
- `assembling/prompts.py` — the chain, decision, outline and plain-version
  requests and their verifier requests, the batch limits and
  `PROMPT_VERSION = 1`.
- `assembling/validators.py` — the checks of decision 15 for chain, outline and
  plain-version answers. Decision checks call `verifying.validators`.
- `assembling/agents.py`, `assembling/llm.py` — agents with output validators
  that run the checks and send a failing answer back, the runs, and their
  errors, as in `verifying/`.
- `assembling/assembly.py` — the step: loading inputs and the previous
  `document.json`, planning and reusing answers, requests several at a time,
  building and writing `document.json`, and request sizes for the estimate.
- `translating/` — the same split for translation, reusing assembling's
  plain-version requests and `DocumentFile`.
- An answer-file helper shared by both steps (`CANDIDATE`:
  `src/pydelity/utils/answers.py`): naming, atomic saving, loading and
  validating a folder of answer files, and indexing them by fingerprint.
- Existing modules extended: `config/schemas.py`, `providers/profiles.py`,
  `providers/ledger_model.py`, `providers/uploads.py`, `review.py`,
  `costs/schemas.py`, `costs/budget.py`, `schema_versions.py`, `errors.py`,
  `pipeline/runner.py`, `pipeline/schemas.py`, `api.py`, `__init__.py`,
  `cli.py`, `report/html.py`, and `verifying/prompts.py`, whose page text, item
  line and rules become importable by assembling.
- Page extraction, for decision 21: `extracting/schemas.py` (`AnswerFigure`,
  `Figure`), `extracting/prompts.py` (the paragraph on languages),
  `extracting/validators.py` (`check_languages`) and `extracting/extraction.py`
  (copying the tag into the page file in standard form).
- Page extraction, for decision 25: `extracting/schemas.py` (the `cell` models),
  `extracting/prompts.py` (the figure line of the paragraph on content),
  `extracting/validators.py` (`check_content` and the `images_dropped` hint),
  `extracting/text_layer.py` (`PageText.images`), `extracting/extraction.py`
  (mapping the table ref to its ID), and `verifying/prompts.py` (`item_line`).
- Page-break verification, for decision 23: `verifying/schemas.py`
  (`ContinuingCell`), `verifying/validators.py` (`joins`, `repeats` and the
  comparison) and `verifying/prompts.py` (the verdict rules).

## Interfaces and Contracts

### Settings

- `AssemblyConfig` and `TranslationConfig` in `config/schemas.py`, built like
  `PageBreaksConfig` (`extra="forbid"`, attribute docstrings), hold the
  **Defaults**. `AdvancedConfig` gains `assembly` and `translation`.
- `Config.plain_text: bool = True`; `Config.translate_to: str | None = None`,
  validated by `_check_language_tag`.
- `Config.assembly_model` is `advanced.assembly.model`, else `model`, else
  `DEFAULT_ASSEMBLY_MODEL`; `translation_model` likewise. `verify_assembly` is
  `advanced.assembly.verify` when set, else `verify`; `verify_translation`
  likewise.
- `examples/config.json` and `examples/config.yaml` gain every new setting at
  its default (`AC-010`), assembly's `max_output_tokens` and
  `request_timeout_seconds` at decision 26's.
- `AssemblyConfig.max_output_tokens`'s docstring says it is the most tokens one
  assembly answer may hold, thinking included, that its default is the most the
  default model gives in one answer, that a model allowing fewer needs it
  lowered to that model's maximum, and that the cost estimate's maximum and the
  spend held against `max_cost` count this many output tokens for each assembly
  request. `request_timeout_seconds`'s says that assembly's requests stream and
  that it bounds each wait for the provider to connect, take the request or send
  the next part of the answer, not the whole answer (`AC-116`).

### Requests

Every assembly and translation request uses one structured-output mode per
provider (`structured_output`), caches the instructions on Anthropic
(`anthropic_cache_instructions`), and puts a cache point after its images or its
last text part. The user's step instructions come last in the system message
under the heading page-break verification uses, in that step's requests and its
verifier's only. Each request's first text line names it, so logs and the
stand-in provider can route it, and no request contains `Page index <i> (` or
`Page break between page indexes <i> and` (pages are named `page index <i>` in
lower case, as page-break requests name them):

| Request        | First line                                                    |
| -------------- | ------------------------------------------------------------- |
| Chain          | `Chain <unit id> across page indexes <first> to <last>.`      |
| Decision       | `Break to decide between page indexes <i> and <i + 1>.`       |
| Outline        | `Outline of the document's headings.`                         |
| Plain versions | `Plain versions, batch <n> of <m>.`                           |
| Translation    | `Translation into <tag>, batch <n> of <m>.`                   |
| Any verifier   | the request's own first line; "The answer to review:" follows |

Every assembly request, its verifiers' included, is sent streamed, and every
translation request unstreamed (decision 26).

### Chain answer

`ChainAnswer` (fields alphabetical, as in the other answer models; every field
required, `null` where unused, no patterns or bounds):

- `joined: bool` — whether the chain could be joined.
- `reason: str` — how it was joined, or why it could not be, in a sentence or
  two.
- `units: list[ChainUnit]` — the units in reading order; empty when `joined` is
  false.

`ChainUnit`: `kind` (`ItemKind`); `text: Slot | None` for `text` and `code`;
`entries: list[Slot] | None` for `list`; `table: TableAnswer | None` for
`table`; `item: str | None` for `figure`, `field` and `formula`, naming the item
kept whole.

`Slot`: `sources: list[str]` (references whose text joins, in order) and
`separator: Literal["space", "no_space", "newline"] | None`.

`TableAnswer`: `header_rows: int`, `rows: list[RowAnswer]`. `RowAnswer`:
`source: str | None` (a row reference copied whole) or
`cells: list[CellAnswer] | None`, one of the two. `CellAnswer`: `sources`,
`separator`, `col_span: int`, `row_span: int`, `figures: list[str]` (offered
figures, and member figure items that page extraction placed in no table cell,
shown in the cell; code adds the placed figures, decision 25).

References are `<item>`, `<item>.<k>`, `<item>/r<row>` and
`<item>/r<row>/c<cell>`, with page file IDs and positions from 0. A text slot
takes text and code items, list entries and cells.

### Joining text

Code joins the texts of a slot's neighboring sources:

- A pair a piece names (its earlier end and later end, for `continue_text` and
  `continue_entry`) joins by the piece's `text_join` when that is `space`,
  `no_space`, `dehyphenate` or `newline`. When it is `repeat` (skipped and
  listed, decision 4) or `null`, no verdict joins the pair, so it joins by the
  slot's separator like any other pair. A pair made of a cell of the earlier
  table's last row and a cell of the later table's merged row joins by that
  later cell's entry in `cell_joins`, unless a continuing cell of the same piece
  names either cell. So a label's two cells in a split row join by `cell_joins`
  when a continuing cell at the break before or after carries the label on. A
  pair made of the earlier cell a continuing cell stands on and its later cell
  joins by the continuing cell's `text_join` (decision 23), and a `null` one
  joins as a `null` cell join does. Any other pair joins by the slot's
  separator.
- Where two texts meet, the earlier text loses its trailing whitespace. For
  `space`, `no_space` and `dehyphenate`, which join running text, the later text
  loses its leading whitespace. For `newline`, the later text loses only what
  comes before the line holding its first character that is not whitespace
  (blank lines and their line breaks, as `str.splitlines` splits them). The
  spaces and tabs that start that line stay, so code keeps its indentation
  across a page break.
- Then `space` puts one space between them, `no_space` nothing, `newline` one
  line break (`\n`), and `dehyphenate` removes one hyphen (U+002D, U+2010 or
  U+00AD) from the end of the earlier text when it ends with one and puts
  nothing between them. When either side is empty after the removal, nothing
  goes between them. A `null` cell join means one side has no text, so the other
  is kept alone, unchanged. When the slot's text so far and the later text both
  have text, as when an empty earlier cell sits under the label's text in a
  spanning cell, a `null` join uses the slot's separator, or a space when the
  slot has none.
- No other character of a kept text changes: whitespace inside a text, before
  the slot's first text and after its last stays.
- A `repeat` cell is left out (decision 4), so its later text is never a source.

### Page files

`AnswerFigure` (the extractor's answer) and `Figure` (the page file) gain
`description_language: str`, required, between `description` and `text` (fields
alphabetical). Its docstring says it is the BCP-47 tag of the description's
language, which can differ from the item's `language`, the language of the text
printed inside the figure. In the page file it is in standard form when it is a
valid tag, and as the model gave it otherwise. Nothing else in the page file,
its `schema_version` (`"1.0"`) or extraction's `PROMPT_VERSION` (1) changes.
Page-break and chain requests' item lines do not show languages, so they do not
change.

`AnswerFigure` and `Figure` also gain `cell`, required and placed first (fields
alphabetical), for decision 25:

- `AnswerFigure.cell: AnswerFigureCell | None`. `AnswerFigureCell` holds
  `cell: int` (the cell's position in its row, from 0), `row: int` (the row's
  position in the table, from 0) and `table: str` (the table item's ref).
- `Figure.cell: FigureCell | None`. `FigureCell` holds `cell`, `row` and
  `table: str`, the table item's ID, such as `p0003-007`. A ref that names no
  item gives `None`, as `caption_of` does. Positions are kept as the model gave
  them, so a page file whose kept answer failed `content` can name a cell its
  table does not have, and assembly then places the figure in no cell.
- `item_line` writes a figure's `figure` as `description`, `text` and `cell`
  (`{"table", "row", "cell"}` or `null`).

### Verdicts

`ContinuingPiece` gains `continuing_cells: list[ContinuingCell] | None`, placed
after `cell_joins` (fields alphabetical), and `_JOIN_FIELDS` sets it for
`append_rows` and `merge_split_row`. `ContinuingCell` (decision 23):

- `earlier_cell: int` and `earlier_row: int` — the cell of the earlier table, by
  its row's position in the table and its position in that row, from 0.
- `later_cell: int | None` — the cell's position, from 0, in the later table's
  first row after the repeated header rows, or null when that row has no cell
  under it.
- `text_join: TextJoin | None` — as a `cell_joins` value, for the later cell.

The break file's `schema_version` (`"1.0"`) and page-break verification's
`PROMPT_VERSION` (1) do not change. `_break_text` writes each piece's
`continuing_cells` that apply, after `cell_joins`.

### `document.json`

`DocumentFile` (`schema_version` `"1.0"`, `DOCUMENT_SCHEMA_VERSION`). Output
models accept unknown fields, as the other output files do.

- `assembly: AssemblyRecord` — `assembled_at`, `fingerprint`, `inputs`
  (`AssemblyInputs`), `verified` (the verifier reviewed every answer used) and
  `answers` (`AnswerRecord` per answer used: `file`, `kind` (`chain`,
  `decision`, `outline`, `plain`), `page_index`, `target`, `checks`,
  `verification` outcome or `None`).
- `containers: list[DocumentContainer]` — `id` (`c-` and the first page
  container's ID), `label`, `container` (parent), `pages`, `pieces` (page index,
  page container ID, box).
- `decisions: list[BreakDecision]` — `earlier_page_index`, `verdict`
  (`BreakVerdict`, with its reason), `checks`, `file`.
- `furniture: list[Unit]` — page furniture outside the flow; empty with
  `keep_page_furniture`.
- `issues: list[ReviewIssue]` — assembly's issues, then translation's.
- `left_out: list[LeftOut]` — `page_index`, `item`, `row`, `cell`, `reason`
  (`repeated_item`, `repeated_header_row`, `repeat_cell`), `earlier_page_index`
  of the break, `decided` (whether a decision named it).
- `markers: list[MarkerRecord]` — `page_index`, `item`, `row`, `cell`, `text`,
  `earlier_page_index`, `unit` (or `None` when its item was left out).
- `outline: Outline` — `nodes` (`unit`, `parent`), `left_out` (`unit`,
  `reason`), `unmatched` (`ref`, `reason`).
- `page_count`, `pdf_sha256`, `pydelity_version`, `schema_version`.
- `translation: TranslationRecord | None` — `language`, `translated_at`,
  `fingerprint` and `inputs` (`None` while the translations are held from an
  earlier run), `verified`, `answers`.
- `units: list[Unit]` — the reading flow.

`Unit`: `id`, `kind`, `role`, `label`, `container`, `pages`, `joined`, `pieces`
(`page_index`, `item`, `entries` or `None`, `container`, `bbox`),
`section_path`, `section_path_text: list[str]` (decision 8), `caption_of`, and
per kind `text: Text | None`, `latex: str | None`,
`entries: list[UnitEntry] | None`, `table: UnitTable | None`,
`figure: UnitFigure | None`, `field: UnitField | None`.

`Text`: `text`, `language`, `plain`, `translation`, `translation_plain` (`None`
where none is held). Every string of a document's words is a `Text`: a unit's
text, each entry's and cell's text, a figure's description and text, and a
field's prompt, value and options. Markers, labels, IDs, LaTeX and
`section_path_text` are not.

`UnitEntry`: `id`, `level`, `marker` (the first source entry's, or 0 and `None`
for a text item), `text`, `sources`. `UnitTable`: `header_rows`,
`rows: list[list[UnitCell]]`. `UnitCell`: `col_span`, `row_span`,
`text: Text | None`, `sources`, `figures` (the unit IDs of the figures shown in
the cell: those the chain answer gives, then those page extraction placed in its
page cells, decision 25). A `Source` is `page_index`, `item`, `entry`, `row`,
`cell`. `UnitFigure`: `crop`, `description` (a `Text` in the page file's
`description_language`), `text` (a `Text` in the item's `language`).
`UnitField`: the page file's field values with `Text` for prompt, value and
options.

### Answer files

One model per kind, sharing `answered_at`, `attempts`, `checks`, `fingerprint`,
`inputs`, `kind`, `pydelity_version`, `schema_version`
(`ASSEMBLY_ANSWER_SCHEMA_VERSION` and `TRANSLATION_ANSWER_SCHEMA_VERSION`,
`"1.0"`) and `verification` (attempts, the verdict, `correction_applied`,
`correction_failures`). Fingerprints cover `inputs` and the schema version.
Every `inputs` holds the PDF's SHA-256, the model, the step's `check_retries`,
`effort` and `max_output_tokens`, the step's `PROMPT_VERSION` and the step's
instructions, plus:

- chain: each page's index and page file SHA-256, the chain's member and offered
  item IDs, each crossed break's effective verdict, and `RENDERING_SETTINGS`;
- decision: the break file's SHA-256, both pages' indexes and page file
  SHA-256s, and `RENDERING_SETTINGS`;
- outline: the heading and contents-page units as sent, the bookmarks and the
  survey's profile;
- plain versions: per text, a key over the text, its language and the batch's
  other inputs, with the plain version or a mark that the model missed it;
- translation: per text, a key over the text, its language, `translate_to` and
  the other inputs, with the translation or a mark that the model missed it.

`AssemblyInputs` covers every page's and break's file SHA-256, the profile, the
bookmarks, `instructions`, `keep_page_furniture`, `plain_text`, the model,
settings, `PROMPT_VERSION` and `RENDERING_SETTINGS`. `TranslationInputs` covers
the assembly fingerprint, `translate_to`, `plain_text`, and translation's model,
settings, instructions and `PROMPT_VERSION`.

### Decision request

Instructions: page-break verification's rules for a verdict, then a paragraph
saying two judgments of this break differ, both are evidence, and the answer is
the break's verdict in the same format. Content: the decision's first line, each
page's text in page-break verification's format followed by its image, both
judgments as JSON, the survey's continuation notes and start markers as hints, a
cache point.

### Outline request

`OutlineAnswer`: `nodes: list[OutlineNode]` (`unit`, `parent: str | None`),
`left_out: list[OutlineLeftOut]` (`unit`, `reason`) and
`unmatched: list[Unmatched]` (`ref`, `reason`). A `ref` is a contents-page unit
ID, entry ID or row (`<unit id>/r<row>`), or `bookmark-<n>`.

### Plain-version request

`PlainAnswer`: `texts: list[PlainText]`, each `id` and `plain: str | None`. The
instructions say: write each text as plain words without the marks and notation
that annotate them, change nothing else, keep the language, give `null` when the
text needs no change, and give every ID once. They name no mark and no document.
Translation's plain-version requests use the same prompt with translation's
instructions.

### Translation request

`TranslationAnswer`: `texts: list[TranslatedText]`, each `id` and
`translation: str`. The instructions say to translate each text into the
language `translate_to` names, keeping its meaning, numbers and names, with
neighboring texts as context, and to give every ID once.

### Verifier requests

Verdict models per answer kind: `passed: bool`, `problems: list[AnswerProblem]`
(`description`, `ref: str | None`) and `corrected: <answer> | None`, with the
agreement rule of `VerifierVerdict`. The instructions are the answer's rules
plus how to review.

### Checks

- `references`: every reference parses, names a member atom, row or item of the
  chain or an offered figure in the place its kind allows, and names no left-out
  piece. A cell's `figures` entry names no figure that page extraction placed in
  a table cell (decision 25).
- `kinds`: each unit fills the fields its kind uses and no others, and an `item`
  names an item of the unit's kind.
- `coverage`: every member atom not left out is used exactly once across the
  units; copied rows count their cells.
- `verdict_joins`: for each piece, its ends are in one unit as its join says:
  neighbors in one slot, in order, for `continue_text` and `continue_entry`;
  neighboring entries of one list for `new_entry`; the earlier table's rows then
  the later table's rows, no row mixing the two, for `append_rows`. For
  `merge_split_row`, one table unit holds both tables' rows, and exactly one of
  its rows, the merged row, holds cells of both:

  - the merged row, with the spanning cells whose rows include it, holds every
    cell of the earlier table's last row and of the later table's merged row
    that the verdicts do not leave out, and the merged row's other cells hold no
    other cell of either table;
  - in each of its cells whose sources come from both tables, the earlier
    table's sources come first, and the last of them is directly followed by the
    first of the later table's;
  - every other row with cells of the earlier table comes before the merged row,
    and every other row with cells of the later table comes after it.

  When the later table has no merged row left, or each cell of it is left out by
  the verdicts or is the later cell of one of the piece's continuing cells, the
  piece is checked as `append_rows` is.

  The chain's continuing cells that apply (decision 23) add these rules. A
  spanning cell is an answer cell that holds the earlier cell a continuing cell
  stands on, or, for a continuing cell that stands on none, its later cell when
  one is named and not left out. It carries each such continuing cell. Its page
  cells are the cells it holds and the later cells of the continuing cells it
  carries that the verdicts leave out. A cell's page rows are its row and the
  rows its `row_span` covers in its page's table. The rules above, which table
  unit holds both tables, the order of its rows, no row mixing the two for
  `append_rows`, and the merged row, look only at the cells outside spanning
  cells, apart from the merged row's first rule, which also counts the cells of
  the spanning cells whose rows include it. When every kept cell of one of the
  two tables is in spanning cells, the table unit that holds both is the one
  that holds those spanning cells and the other table's rows, and the order
  rules hold for it. Each spanning cell:

  - is a cell of its own, not part of a copied row, in the table unit that holds
    both tables of each piece whose continuing cells it carries, and holds cells
    only of those tables and of the two tables of each `merge_split_row` piece
    whose merged row lies within its rows;
  - holds the later cell of each continuing cell it carries, when one is named
    and not left out;
  - lists its sources one table after another, in page order, and each table's
    page cells, a left-out later cell first, lie one under another: each starts
    on the page row after the last page row of the one before it, so no two
    share a row;
  - spans its rows: for each of its page cells, and for each continuing cell it
    carries that names no later cell, for the later table's first row after the
    repeated header rows, every row of the table unit that holds a cell outside
    spanning cells from those page rows lies within the spanning cell's rows,
    from its own row through `row_span` − 1 rows below. Other spanning cells
    never count, so a label inside another label is checked against the cells
    beside it.

  A continuing cell that stands on no earlier cell and has no later cell the
  verdicts keep is not checked.

  A slot whose neighbors include a pair no verdict joins has a separator.

- `tree`, `order`, `headings`, `navigation`: each parent is a node and no parent
  chain loops; each parent comes before its children in reading order; every
  node and left-out entry is a heading unit and every heading unit is exactly
  one of them; each unmatched `ref` names a contents-page unit, entry or row, or
  a bookmark.
- `plain_versions`, `translations`: every ID sent gets exactly one answer, and
  no answer names an unknown ID.

Retry messages list each failure, as `retry_message` does for the other steps.
Page-break verification's `joins`, `repeats` and comparison gain decision 23's
rules for `continuing_cells`, and page extraction's `content` check gains
decision 25's rule for a figure's `cell`.

### Review issues

`StepName` gains `assembly` and `translation`. `review.py` gains
`AssemblyCheckName`, `AssemblyIssueName` and `TranslationCheckName`, joined in
`IssueName`. Decision check failures keep their `BreakCheckName` with step
`assembly`. `ReviewIssue` is unchanged: for assembly and translation,
`page_index` is the first page involved, `item_id` the item when one applies,
and `details` holds `unit`, `pages` and the answer `kind`, with the failure's
own details. Issues: each kept answer's check failures (decision 15), each
`chain_split`, each outline `contents_unmatched` and `heading_left_out`, each
`verdict_not_applied`, and each `verifier` problem not fixed by a kept
correction. They are saved in `document.json` and listed in `run.json` and the
CLI summary (`AC-049`).

`ExtractionHintName` gains `images_dropped` (decision 25). Its issue has step
`page_extraction`, the page, the table item's ID as `item_id`, and `details`
holding the table ref and the image box, as the other extraction hints'
differences do.

### `cost.jsonl`

`LedgerEntry.target: str | None` (decision 16). `LedgerModel.for_target` wraps a
model for one agent, page and target. `request` numbers count per step, page,
agent and target.

### `run.json` and the summary

Step names `assembly` and `translation`. Their `StepRecord.outputs` are
`assembly/` and `document.json`, and `translation/` and `document.json`.
`pdf_transport` records the outline's transport. The summary line for assembly
gives chains (joined, reused, split), decisions, whether the outline was made or
reused and the plain versions made, and translation's gives the texts translated
and reused. `RunResult.document: DocumentFile | None`.

### Pauses

`_steps` gains assembly and translation and a last step to run, replacing the
`page_breaks` flag. The pause after page-break verification and the pause after
assembly follow decision 13. `_log_pause` names the next step and how to go on.

### Warnings

No new code. `missing_page_files` says that page-break verification and assembly
need a page file for every page. A damaged answer file or `document.json` gives
`damaged_output` and is made again.

### Cost estimate

`estimate_assembly` and `estimate_translation` in `costs/budget.py`, in the
style of `estimate_page_breaks`: expected cost is one request per answer to make
with a typical answer, plus one verifier request per answer when the verifier is
on; the maximum is every check retry of each with `max_output_tokens` and the
earlier answers added to the input. Input is the request's characters over
`PROMPT_CHARS_PER_TOKEN`, plus one image per page for chains and two for
decisions, plus the PDF's pages for the outline. Assembly's expected cost counts
each PDF page at `TYPICAL_PDF_TOKENS_PER_PAGE` (or the profile's
`pdf_tokens_per_page` when lower) and its maximum at the profile's
`pdf_tokens_per_page`, the figure the survey's estimate uses (decision 22). At
assembly's start the sizes come from the page files and verdicts, and every
chain counts in full. Earlier in a run, before they exist, the estimate takes
one two-page chain per break as a possible chain, counted in the expected cost
at `TYPICAL_CHAIN_BREAK_SHARE` of its cost and in full in the maximum, counts
decisions only in the maximum and only when page-break verification's verifier
is on, and sizes texts from the text layer. Translation is left out while
`translate_to` is unset (`AC-093`), plain versions while `plain_text` is off,
and a step the run will not reach is left out. Whether the run reaches assembly
counts every verdict file page-break verification will write, not only those
that need a request: it writes one without a request beside a page with no
content items, and writing any verdict file pauses the run before assembly while
`pause` is on (decision 13). So with `pause` on, `estimate()` leaves out
assembly and translation whenever a break lacks a current verdict file.
`StepEstimate` is unchanged. The CLI line for these steps gives the request
count.

### Python API

`assemble`, `aassemble`, `translate`, `atranslate` in `api.py` with the
signature and docstring style of `verify_breaks`, backed by `run_assembly_step`
and `run_translation_step` in `pipeline/runner.py`. `__init__.py` exports them,
`DocumentFile`, `AssemblyError` and `TranslationError`. The docs list the async
functions first.

### `load()`

`load_run` reads `document.json` and returns it when its PDF SHA-256 matches
`pdf_facts.json`, every page has a page file it returns, and its inputs' page
and break file SHA-256s match those files' bytes; otherwise `document` is
`None`. A damaged file raises `OutputError` as other damaged files do there.

### Errors

`AssemblyError` and `TranslationError` in `errors.py`, subclasses of
`PydelityError`, with messages naming the agent and the chain, break, outline or
batch, and the settings to change for used-up output tokens.

### Test seams

- The first lines in **Requests** let `tests/fixtures/mock_providers.py` route
  each request. Plain-version and translation batches list texts as
  `{"id": ...}` lines, so a stand-in can answer per ID.
- `chains.py` works on page files and verdicts alone, without requests.
- Tester owns the stand-in's changes and the canned answers, including adding
  `description_language` to every canned extractor answer with a figure and the
  page files the tests hold.
- Decisions 23 and 25 make `cell` required on every figure and
  `continuing_cells` required on every verdict piece, so Tester adds them to the
  canned extractor and verifier answers, the decision answers and the page and
  verdict files the tests hold. `read_page_text` works on a PDF alone, so the
  `images_dropped` hint is tested with small PDFs that place images inside and
  outside a table's box.
- Decision 26 makes assembly's requests streamed (`"stream": true`), so the
  stand-in answers a streamed request with server-sent events in the format of
  the installed SDK for each provider (Anthropic's Messages stream and OpenAI's
  Responses stream), with the same answers, refusals, `OUTPUT_LIMIT` cut-offs,
  usage figures and faults as an unstreamed reply. Tester owns this change.

### CI and release

`scripts/smoke_installed_wheel.py` runs every step through assembly and
translation with the stand-in on Linux, macOS and Windows (`AC-066`).
`pyproject.toml`'s description and the README describe assembly and translation
(`AC-068`). release-please's files are unchanged.

### Docs generator

`scripts/generate_reference_docs.py` gains reference pages for `document.json`,
assembly's checks and translation's checks, and adds the new settings, CLI
options, functions and `cost.jsonl` field to the existing pages (`AC-071`). The
page file, verdict and document.json reference pages pick up `cell`,
`continuing_cells` and their models from the schemas' docstrings, and the
page-extraction checks page lists `images_dropped` from `HINTS` (`AC-110`).

## Data and Control Flow

1. Page-break verification ends with every break's verdict in `run.breaks`, or
   the run pauses or skips assembly (decision 13).
2. Assembly reads the previous `document.json`, computes `AssemblyInputs` and
   reuses the file when decision 12 allows. Otherwise it loads its answer files,
   and the run's estimate and question happen here when this is the run's first
   request.
3. Decisions run several at a time, each followed by its verifier.
4. `chains.py` builds chains, drops, markers, containers and offered figures
   from the effective verdicts.
5. Chain requests run several at a time, each followed by its verifier. Each
   accepted answer is saved.
6. `chains.py` builds the units, from page files and kept chain answers.
7. The outline request and the plain-version batches run together, each followed
   by its verifier.
8. Code computes section paths and their texts, carries held plain versions and
   translations, runs the whole-document atom check, collects issues and writes
   `document.json`.
9. With `translate_to` set, the run pauses (decision 13) or translation reads
   `document.json`, translates the texts without a current translation, gives
   translations plain versions, and writes `document.json` again.

All requests of a step share one semaphore of `concurrent_requests`, one
`PdfWorker` and the run's `SpendGuard`.

## Technical Acceptance Criteria

- `AC-001`: `pydelity <pdf>` and `run()` with defaults record an `assembly` step
  after `page_breaks` in `run.json` and reach it under the same conditions.
- `AC-002`, `AC-003`: Assembly makes no request and writes no `document.json`
  when any page lacks a current page file or any break lacks a verdict from this
  run's page-break step; the run ends `completed` with the `missing_page_files`
  warning naming the pages and the steps that need them.
- `AC-004`: A one-page PDF writes `document.json` with one page's units and no
  chain request.
- `AC-005`: A run that writes at least one verdict file ends `paused` before
  assembly with `pause` on, and the next run with unchanged inputs reuses every
  verdict and runs assembly.
- `AC-006`, `AC-042`: `assemble`, `aassemble`, `translate` and `atranslate`
  never pause, return the `DocumentFile`, and make no request for outputs whose
  inputs are unchanged.
- `AC-007`: `load()` returns `document` only when every page and break file it
  returns matches `assembly.inputs`.
- `AC-008`, `AC-043`: `Config.assembly_model` and `Config.translation_model`
  resolve step setting, then `model`, then the step's default constant; effort
  comes from each step's `effort`.
- `AC-009`, `AC-044`: Each step's instructions appear in its requests and its
  verifier's and in no other step's; with none set, no instructions heading is
  sent.
- `AC-010`: Both example files validate as `Config` with every new setting.
- `AC-011`: Units are ordered by their earliest item's page and position.
- `AC-012`: Every atom of every page file is in exactly one unit, furniture unit
  or `left_out` record, checked before writing, and every kept atom's text is in
  its unit's text: no join drops the text of a source.
- `AC-013`, `AC-015`: Each unit's `pieces` and each entry's `sources` name the
  page files' pages, items, entries and boxes.
- `AC-014`: Furniture units are in `furniture` by default and in `units` at
  their place with `keep_page_furniture`.
- `AC-078`: A single-page table keeps its page file's rows and spans; a joined
  table has the answer's; no cell's text is copied into a covered position.
- `AC-079`: Unit IDs are `u-` and the earliest item's ID.
- `AC-098`: Every figure in a page file has a `description_language` from the
  extractor's answer, in standard form when valid, and an invalid one fails the
  `languages` check. In `document.json`, a figure's `description.language` is
  that tag and its `text.language` is the item's `language`, so the two can
  differ. A page file holding a figure without the field is not reused.
- `AC-017`: Every page image sent is rendered upright with the page file's
  rotation.
- `AC-018`: Assembly completes, listing `verdict_not_applied` where needed, on
  verdicts naming missing items, page files with `None` refs, and any profile. A
  kept `continue_text` or `continue_entry` piece whose text join is `repeat`
  keeps both texts, joined by the slot's separator, and is listed
  `verdict_not_applied`.
- `AC-019`: No assembling or translating module holds a document-type, domain or
  language-specific word, pattern or default.
- `AC-020`, `AC-021`: Chains follow only effective verdict links; a chain makes
  one joiner request; a single-page unit makes none.
- `AC-095`: Answer models hold references only; every kept text is copied from a
  page file.
- `AC-022`: Joined text follows **Joining text**. A `newline` join keeps the
  spaces and tabs that indent the later text's first line with content, and a
  join changes no character of either text but the whitespace where they meet.
- `AC-080`: Each left-out piece and each marker is recorded; no kept text is
  edited.
- `AC-024`: The joiner request shows offered figures and both forms of a
  two-form box, and the answer can line up rows, join the box and link figures
  in cells.
- `AC-025`: Containers linked by effective verdicts are one `DocumentContainer`.
- `AC-026`: A chain whose answer fails a check after its retries, or says it
  cannot be joined, leaves its items as single-page units and lists one
  `chain_split` issue. `verdict_joins` fails a `merge_split_row` answer whose
  merged row joins any other row of either table, misses a cell of the two rows
  it joins, puts a later cell's source before or apart from the earlier cell's,
  or puts a row of the later table before it or of the earlier table after it.
- `AC-027`: Each break with verifier differences gets one arbiter request whose
  checked decision drives its links and is recorded with its reason.
- `AC-028`, `AC-031`: `outline.nodes` form the tree, and every unit's
  `section_path` follows decision 8.
- `AC-097`: Every unit's `section_path_text` has one string per `section_path`
  entry, in order: the heading unit's printed text, its label when it has none,
  or an empty string for an entry naming no unit; no request is made for them,
  no plain version or translation holds them, and `schema_version` is `"1.0"`.
- `AC-081`: The outliner request carries the PDF attachment, heading units,
  contents-page units, bookmarks and profile; no headings means no request.
- `AC-030`: A failing outline goes back within retries, and a final failing one
  is kept and listed.
- `AC-082`: Each unmatched entry and left-out heading is listed and kept.
- `AC-089`, `AC-087`, `AC-096`: With `plain_text` on, every `Text` has a plain
  version, or is listed as missed; the prompt states the aim only; code checks
  only the ID count.
- `AC-092`: With `plain_text` off, no simplifier request is made and held plain
  versions stay for unchanged text unless `overwrite` is on; turned on again,
  only texts without a current plain version are sent.
- `AC-093`, `AC-085`, `AC-039`, `AC-040`, `AC-091`: With `translate_to` unset,
  no translator request and no translation estimate; set, each text not already
  in the target language gets one translation, and a plain version while
  `plain_text` is on.
- `AC-099`: With `translate_to` set, a figure description whose language does
  not match the target is sent to the translator and gets a translation, and a
  plain version of it while `plain_text` is on, even when the figure's printed
  text is in the target language.
- `AC-041`: With translation on, a run whose assembly made a joiner, arbiter or
  outliner request ends `paused` before translation with `pause` on.
- `AC-045`–`AC-048`: Verifier requests run only when the step's verifier is on,
  review every answer kind, keep only corrections that pass every check, and
  record each outcome.
- `AC-049`: Every assembly and translation issue names its step, first page and
  unit or item, and appears in `run.json` and the summary.
- `AC-050`: No assembly or translation retry message cites a hint.
- `AC-051`: Every request's ledger line has its step, agent, page and target.
- `AC-052`, `AC-053`: The estimate covers the steps the run will reach, and no
  request is sent past `max_cost` without the decision. With `pause` on and a
  break lacking a current verdict file, including one page-break verification
  writes without a request, `estimate()` leaves out assembly and translation.
- `AC-100`: With default settings and `pause` off, `estimate()`'s assembly
  `expected_usd` summed over the six PDFs of the 2026-12-01 default runs, with
  their facts and surveys, lies between $0.78 and $2.33, both with no page file
  in the output folders and with each folder's page files and verdict files and
  no `assembly/` or `document.json`. In both cases the expected cost counts
  typical outputs of 1,000 (chain), 1,500 (outline), 1,500 (plain-version batch)
  and 4,000 (decision) tokens, and at most 3,000 input tokens per PDF page.
  Before the verdicts exist each break's possible chain counts at 0.25 of its
  cost, and `max_usd` and `requests_max` are what the rules before this change
  give.
- `AC-054`, `AC-094`, `AC-056`: Reruns request only answers whose inputs
  changed, or whose verification is missing while the verifier is on.
- `AC-057`: Each accepted answer is on disk before `document.json` is written,
  and `document.json` is only written atomically.
- `AC-058`: An unusable answer or provider error ends the step and the run
  `failed`, with the CLI exiting 1 and Python raising the error.
- `AC-059`: The report's document section shows decision 18's content and links
  every assembly and translation issue.
- `AC-066`: The smoke script's runs complete through assembly and translation on
  each platform with the stand-in.
- `AC-068`: The package description names assembly and translation.
- `AC-071`: The generated reference pages cover every new setting, option,
  function and field, and CI finds them current.
- `AC-102`: The generated page-file and `document.json` reference pages state
  that a figure's description carries its own language, which can differ from
  the language of the text inside the figure.
- `AC-103`: Every figure in a page file has `cell`. A picture the extractor's
  answer places in a table cell is its own figure item, with its description,
  `description_language` and printed text, and its `cell` names the table item's
  ID and the cell's `row` and `cell`. A `cell` whose `table` ref names no table
  item, or whose `row` and `cell` name no cell of it, fails the `content` check.
  A page file holding a figure without `cell` is not reused.
- `AC-104`: In `document.json`, each figure a page file places in a cell is a
  figure unit, offered to no chain request, and the cell holding that page cell
  lists its unit ID in `figures`, after the figures the chain answer links: for
  a single-page table, a whole copied row and an answer cell whose sources hold
  the page cell alike. A cell answer naming such a figure fails `references`.
- `AC-112`: With page text, a page answer whose table box holds an image of
  shorter side 18pt or more that no figure box covers lists one `images_dropped`
  issue with the page, the table item and the image box; the answer is not sent
  back for it. A figure covering several images lists nothing for any of them,
  an image whose box holds the whole table box is not counted, a page with no
  page text lists nothing, and with the verifier on the verifier request lists
  the issue.
- `AC-106`: A verdict piece has `continuing_cells`, a list for `append_rows` and
  `merge_split_row` and null otherwise. `joins` fails a continuing cell naming
  no cell of the earlier table, an earlier cell that does not reach its last
  row, a later cell outside the first row after the repeated header rows, a text
  join with no later cell, a cell named twice, or a named later cell with a
  `cell_joins` value; `repeats` fails a `repeat` later cell that is empty or
  differs from the earlier cell. The comparison gives one `verdicts_differ`
  difference per earlier cell whose continuing cell differs, and the arbiter's
  decision is checked the same way. A verdict file or decision answer file
  holding a piece without `continuing_cells` is not reused. The verdict rules
  say that, for a label column given as one cell per row, the continuing cell
  names the cell in the last row, even when it is empty.
- `AC-107`: For each continuing cell that applies, the joined table holds one
  spanning cell with the label's text from every page it covers, the later
  cell's text joined by its text join (or left out on `repeat`), whose
  `row_span` covers its rows on every page, while every other cell stays in its
  own row. Empty cells the span covers are its sources and no unit loses them.
  `verdict_joins` accepts, on the first answer:
  - a label over one break, or several labels starting in one row, beside a new
    row or a split row (GPF math PDF pages 21–22);
  - nested labels that start in different rows, each in its own spanning cell
    (GPF math PDF pages 22–23);
  - a label over two or more breaks whose middle pages give its column as one
    cell, as one empty cell per row, or as a reprinted `repeat` label, and a
    first page that gives its text over an empty earlier cell;
  - a later table whose only kept content is in spanning cells;
  - a row split at one break whose label goes on past the next break, its cell
    on the middle page empty, holding more text or a `repeat` cell join, a label
    that goes on past one break into a row split at the next, and a label in two
    split rows in a row that then goes on, each as one spanning cell over all
    its pages beside the merged rows (CAPS Grade 3 PDF pages 31–33).

  It fails an answer whose spanning cell is outside the table unit that holds
  both tables or part of a copied row, holds a cell of a table that neither a
  piece whose continuing cells it carries nor a `merge_split_row` piece whose
  merged row lies within its rows joins, misses a later cell it carries, holds
  two cells of one row of a page's table, lists its cells out of page or row
  order, or does not reach a row that holds cells outside spanning cells from
  its page rows, on the page before a break (a cell placed below its earlier
  rows) or after it (a `repeat` later cell's rows included). It fails a merged
  row that, with the spanning cells over it, misses a kept cell of the split
  row. `coverage` still fails a lost, repeated or added piece.

- `AC-108`: A unit joined across pages takes its role and label from its first
  piece whose item has the unit's kind, else its first piece. A table joined
  across pages whose first piece is a heading item is a table unit with the
  table pieces' role, no outline node and in no `section_path`.
- `AC-110`: The generated page-file, verdict, `document.json` and
  page-extraction checks reference pages describe `cell`, `continuing_cells` and
  `images_dropped`, and CI finds them current.
- `AC-114`: `AssemblyConfig.max_output_tokens` defaults to 128,000 whatever the
  model, and every assembly request, the outline's included, sends the setting
  as its output limit (`max_tokens` on Anthropic, `max_output_tokens` on
  OpenAI).
- `AC-115`: `AssemblyConfig.request_timeout_seconds` defaults to 3,600, and
  assembly's SDK client gets it as its timeout. Every assembly request is sent
  streamed and every translation, survey, extraction and page-break request
  unstreamed. A streamed request gives the same answer, checks, retries, errors,
  `cost.jsonl` line and spend as an unstreamed request with the same reply, and
  is recorded once, also when its answer is refused, cut off at the output limit
  or unusable.
- `AC-116`: The generated configuration page states decision 26's facts on
  `advanced.assembly.max_output_tokens` and `request_timeout_seconds`, and CI
  finds it current.

## Build Plan

1. Contracts: settings and properties, default model constants, `StepName`,
   check and issue names, `LedgerEntry.target` and `LedgerModel.for_target`,
   schema version constants, errors, `assembling/schemas.py` (answers, verdicts,
   answer files, `DocumentFile`), the CLI options and the example config files.
   `MODIFY`: `config/schemas.py`, `providers/profiles.py`, `review.py`,
   `costs/schemas.py`, `providers/ledger_model.py`, `schema_versions.py`,
   `errors.py`, `cli.py`, `examples/config.json`, `examples/config.yaml`.
   `CREATE`: `assembling/__init__.py`, `assembling/schemas.py`.
2. Code-only assembly: `assembling/chains.py` (atoms, effective verdicts,
   chains, drops, markers, containers, offered figures, single-page units,
   applying a chain answer, joining text, reading order, section paths, the atom
   check). This is the critical path; steps 3 and 4 depend on it.
3. Assembly's requests and step: the answer-file helper, `prompts.py`,
   `validators.py`, `agents.py`, `llm.py`, `assembly.py` with decisions, chains,
   the outline and plain versions, reuse and writing `document.json`;
   `verifying/prompts.py` helpers made importable; `attach_pdf` and
   `replace_missing_upload` taking the model choice. `MODIFY`:
   `verifying/prompts.py`, `providers/uploads.py`, `surveying/llm.py`.
4. Assembly's verifier for every answer kind.
5. Pipeline, estimate, API and CLI for assembly: the pause after page-break
   verification, the assembly step, `estimate_assembly`, `run_assembly_step`,
   `assemble`/`aassemble`, `load`, the summary. `MODIFY`: `pipeline/runner.py`,
   `pipeline/schemas.py`, `costs/budget.py`, `api.py`, `__init__.py`, `cli.py`.
6. Translation: `translating/` with its verifier, the pause after assembly,
   `estimate_translation`, `run_translation_step`, `translate`/`atranslate`.
7. The report's document section. `MODIFY`: `report/html.py`.
8. Reference generator, smoke script and package description. `MODIFY`:
   `scripts/generate_reference_docs.py`, `scripts/smoke_installed_wheel.py`,
   `pyproject.toml`, generated pages under `docs/src/content/docs/reference/`.
9. `section_path_text` (`AC-097`), added after steps 1–3 were built: the field
   on `Unit` and its computation beside `section_paths`, with the generated
   `document.json` reference page made again. `MODIFY`: `assembling/schemas.py`,
   `assembling/chains.py`, and every place that builds a `Unit`.
10. Corrections from the implementation review, added after steps 1–9 were
    built, in one step since the request, the checks and the joining must agree:

    - `apply_verdict` skips a `repeat` text join on a `continue_text` or
      `continue_entry` piece and lists it `verdict_not_applied` (decision 4);
      `ChainContext.joins` holds a piece's pair only when its text join applies;
      `_join` removes whitespace as **Joining text** says (findings F-001 and
      F-002);
    - `check_verdict_joins` checks `merge_split_row` as **Checks** says;
    - the chain request's instructions say that a piece with no text join leaves
      its ends to the slot's separator, and give the merged row's three rules;
      `PROMPT_VERSION` stays 1 (the user's choice), since no release has these
      prompts yet;
    - `run_estimate` counts every verdict file page-break verification will
      write when it decides whether the run reaches assembly (**Cost
      estimate**);
    - the generated reference page for assembly's checks is made again.

    `MODIFY`: `assembling/chains.py`, `assembling/validators.py`,
    `assembling/prompts.py`, `pipeline/runner.py`, the generated pages under
    `docs/src/content/docs/reference/`.

11. A figure description's language (decision 21, **Page files**), added after
    steps 1–10 were built: the field on `AnswerFigure` and `Figure`, the rule in
    the paragraph on languages, `check_languages`, the copy in standard form,
    `_figure` giving the description its own language, docstrings, and the
    generated page-file and `document.json` reference pages made again.
    `MODIFY`: `extracting/schemas.py`, `extracting/prompts.py`,
    `extracting/validators.py`, `extracting/extraction.py`,
    `assembling/chains.py`, `assembling/schemas.py` (the `UnitFigure`
    docstring), the generated pages under `docs/src/content/docs/reference/`.
    `CANDIDATE`: `scripts/smoke_installed_wheel.py`, if it builds an extractor
    answer of its own.
12. Assembly's expected cost (decision 22, **Cost estimate**), independent of
    step 11: the measured typical outputs and their comments,
    `TYPICAL_PDF_TOKENS_PER_PAGE`, `TYPICAL_CHAIN_BREAK_SHARE`,
    `possible_chains` in `estimate_assembly`, and `_document_before_verdicts`
    passing the chains before verdicts as possible chains. Docstrings that
    describe the estimate (`estimate_assembly`, the sizing functions,
    `aestimate`) follow. `MODIFY`: `costs/budget.py`, `assembling/assembly.py`,
    `pipeline/runner.py`, and `api.py` where its docstring describes the
    estimate.
13. Cells that go on past a break (decision 23, **Verdicts**, **Joining text**,
    **Checks**), added after steps 1–12 were built:

    - page-break verification: `ContinuingCell` and `continuing_cells` on
      `ContinuingPiece`, its checks in `check_joins` and `check_repeats`, the
      difference in `compare_verdicts`, and the tables paragraph of the verdict
      rules;
    - assembly: `apply_verdict` listing the new `verdict_not_applied` cases,
      `ChainContext.joins` and `_cell_joins` pairing each continuing cell's
      earlier and later cell by its text join and leaving those cells out of the
      split-row pairs, `_row_drops` leaving out a `repeat` later cell,
      `check_verdict_joins` with the spanning-cell rules, and the chain and
      decision requests' rules and `_break_text`;
    - the generated verdict and assembly-checks reference pages made again.

    `MODIFY`: `verifying/schemas.py`, `verifying/validators.py`,
    `verifying/prompts.py`, `assembling/chains.py`, `assembling/validators.py`,
    `assembling/prompts.py`, the generated pages under
    `docs/src/content/docs/reference/`.

14. A joined unit's role and label (decision 24), independent of step 13:
    `_answer_unit` takes them from the first piece whose item has the unit's
    kind. `MODIFY`: `assembling/chains.py`.
15. Pictures in table cells and the `images_dropped` hint (decision 25, **Page
    files**, **Review issues**), after step 13 since both change
    `assembling/chains.py`, `assembling/validators.py` and
    `verifying/prompts.py`:

    - page extraction: `AnswerFigureCell`, `FigureCell` and `cell` on
      `AnswerFigure` and `Figure`, the figure line of the rules for the
      extractor and its verifier, `check_content`'s rule, `PageText.images` in
      `read_page_text`, the hint in `HINTS`, mapping the table ref to its ID in
      `extraction.py`, `item_line` showing `cell`, and `images_dropped` in
      `ExtractionHintName`;
    - assembly: a map from each page cell to the figures placed in it, used by
      `_table` and `_answer_table` to fill `figures`; `_offered_figures` leaving
      out placed figures; `check_references` failing a cell figure that names
      one; the `UnitCell.figures` docstring;
    - the generated page-file, `document.json` and page-extraction checks
      reference pages made again.

    `MODIFY`: `extracting/schemas.py`, `extracting/prompts.py`,
    `extracting/validators.py`, `extracting/text_layer.py`,
    `extracting/extraction.py`, `verifying/prompts.py`, `review.py`,
    `assembling/chains.py`, `assembling/validators.py`, `assembling/schemas.py`,
    the generated pages under `docs/src/content/docs/reference/`. `CANDIDATE`:
    `scripts/smoke_installed_wheel.py`, if it builds an extractor answer or
    verdict of its own.

16. The spanning-cell rules restated page by page (decision 23, **Joining
    text**, **Checks**), added after steps 1–15 were built, for findings F-003
    and F-004 of the fourth implementation re-review, in one step since the
    request, the joins and the check must agree:

    - `ChainContext` gives each continuing cell the earlier cell it stands on,
      and `joins` pairs that cell with the later cell;
    - `check_verdict_joins` and its helpers check the spanning cells as
      **Checks** says: the cells a spanning cell carries, holds and stands for,
      one table after another and one under another, the reach over each page
      cell's rows counting only cells outside spanning cells, and the table unit
      for a table whose kept cells are all in spanning cells; the function
      docstring follows, since the assembly-checks reference page is made from
      it;
    - the chain request's `continuing_cells` rule and the verdict rules'
      paragraph on cells that go on say what decision 23 says; `PROMPT_VERSION`
      stays 1 in both steps, as in steps 10 and 13;
    - the generated assembly-checks reference page made again.

    `MODIFY`: `assembling/chains.py`, `assembling/validators.py`,
    `assembling/prompts.py`, `verifying/prompts.py`, the generated pages under
    `docs/src/content/docs/reference/`.

17. A label in a split row that goes on past another break (decision 23,
    **Joining text**, **Checks**), added after steps 1–16 were built, for the
    final review's F-002, in one step since the request and the check must
    agree:

    - `check_verdict_joins` and its helpers: a continuing cell that stands on no
      cell and has a kept later cell makes the answer cell holding that later
      cell a spanning cell, for the spanning set, `_spanning_cells`,
      `_copied_problems` and the messages that name the cell a spanning cell
      holds; the merged row counts the split row's cells that the spanning cells
      whose rows include it hold, while its other cells still hold no other cell
      of either table, and the exception that checks a piece as `append_rows`
      stays as `_split_cells` has it; a spanning cell may hold cells of the two
      tables of each `merge_split_row` piece whose merged row lies within its
      rows; the function docstring follows;
    - `ChainContext.joins` already leaves out of a split row's pairs only the
      cells the piece's own continuing cells name, so the joins do not change;
    - the chain request's `merge_split_row`, `continuing_cells` and joins rules
      say what decision 23, **Joining text** and **Checks** say;
      `PROMPT_VERSION` stays 1, as in steps 10, 13 and 16;
    - the generated assembly-checks reference page made again.

    Tester covers both orders, the middle cell empty, with more text and as a
    `repeat` cell join, and a label in two split rows in a row, and keeps the
    answers that must still fail.

    `MODIFY`: `assembling/validators.py`, `assembling/prompts.py`, the generated
    pages under `docs/src/content/docs/reference/`.

18. **Assembly's output limit and streamed requests (decision 26).** In one
    step, since the higher limit needs the longer timeout and streaming:

    - `AssemblyConfig`: `max_output_tokens` 128,000 and
      `request_timeout_seconds` 3,600, with the docstrings **Settings** gives;
      the example config files at the new defaults;
    - `run_agent` passes `agent.run` an event stream handler that ignores the
      events when the model's step is assembly;
    - `LedgerModel.request_stream`, unused until now, records the response once
      when its stream ends, also when the run raises while the stream is open,
      and maps provider errors as `request` does;
    - the generated configuration page made again.

    Tester makes the stand-in answer streamed requests for both providers and
    covers streamed chain, decision, outline, plain-version and verifier
    requests, a refusal, a cut-off answer, a fault, their ledger lines and the
    spend guard's reserve, and that translation's requests stay unstreamed.

    `MODIFY`: `src/pydelity/config/schemas.py`,
    `src/pydelity/assembling/llm.py`, `src/pydelity/providers/ledger_model.py`,
    `examples/config.json`, `examples/config.yaml`,
    `docs/src/content/docs/reference/configuration.md`.

Tester updates the stand-in and writes the tests. Documenter writes the guides,
README and `artifacts/next_cycle_inputs.md`.

## Risks and Follow-up

- What stops working: `cost.jsonl` files written by 0.4.0 have no `target`, so
  reading them raises `OutputError`, and 0.4.0 output folders cannot be used
  again without removing `cost.jsonl` (losing their spend record). Use a new
  output folder. `attach_pdf` and `replace_missing_upload` change signature.
  `_steps`' `page_breaks` flag is replaced. A `document.json` written before
  `section_path_text` existed fails to load: a run warns `damaged_output` and
  builds it again from the saved answers with no request, and `load` raises
  `OutputError`. `schema_version` stays `"1.0"`, as `AC-097` requires.
  `PROMPT_VERSION` stays 1 through build step 10, so fingerprints do not change:
  an output folder made with an earlier build reuses its saved answers and its
  `document.json`, which can hold code whose indentation a join removed or text
  a `repeat` text join dropped. Run such a folder again with `overwrite` on.
- What stops working with decision 21: a page file holding a figure, written
  before `description_language` existed, fails to load. A run warns
  `damaged_output` for it and extracts the page again, then verifies its breaks
  and assembles again, and `load` raises `OutputError` on such a folder. A page
  file with no figure is still reused. The scope's assumptions say no page file
  made before is reused. Reusing one without a figure changes no output, since
  it holds nothing the new rule asks for, so the design keeps extraction's
  `PROMPT_VERSION` and page `schema_version`, as the scope's non-goals require,
  rather than invalidate every page. The real runs for `AC-075` to `AC-077` are
  made again either way.
- `AC-100`'s check once page files exist needs page files with
  `description_language`. The 2026-12-01 folders' page files hold figures, so
  they fail to load until the runs are made again. The six PDFs' new runs can
  have different chains, so their estimate can differ from the $1.43 computed
  here.
- Only `merge_split_row` gets the stricter `verdict_joins`. A model answer that
  moves list entries away from a `continue_entry` or `new_entry` boundary while
  keeping the two ends as the check requires still passes; the verifier is the
  guard there.
- `AC-017` and `AC-081`: the outline request carries the PDF as the survey sends
  it, so a page whose content is turned sideways shows sideways there, though
  its headings' text and boxes are given upright. A page with a rotation
  attribute shows upright only if the provider applies the attribute. The user
  chose on 2026-11-30 to keep the PDF as the survey sends it rather than upload
  an upright copy, which would need a second upload of the whole PDF.
- Every chain makes a request, including a sentence that the verdict already
  says how to join. A chain across many pages sends one image per page, and a
  provider can reject a long one as too large, which stops the run with
  `ProviderError`. No windowing exists. A follow-up could join very long chains
  in windows.
- Plain versions cost output tokens for every text, even at `null`, and
  translation's plain versions resend the translated text. Real runs give the
  first numbers. Combining translation and its plain version in one request
  would save input.
- Answer files are never removed except by `overwrite`, so `assembly/` and
  `translation/` grow across reruns with changed inputs.
- Page-break checks' known limits (`repeats` containment, `repeat` cells matched
  against any cell of the split row) can make assembly drop text a wrong verdict
  names. Assembly applies the verdict and records the drop.
- Assembly's typical sizes rest on six default runs with Anthropic's model. A
  PDF where most breaks carry content, such as the W-9 instructions (5 chains in
  6 breaks), spends more on chains than the expected cost counts before the
  verdicts exist. The maximum still counts a chain at every break. OpenAI's
  sizes and a decision's output are unmeasured. The expected cost leaves out
  Anthropic's cache writes, billed at 1.25 times the input price, which nearly
  all of assembly's input was in those runs.
- A model may leave an offered figure unlinked. It stays its own unit in place.
- `document.json` and the report grow with every cell's `Text`; large PDFs make
  large files.
- `verdict_not_applied` cases rest on known input faults; others may exist.
- What stops working with decisions 23 and 25: a page file holding a figure, a
  verdict file holding a piece, an assembly decision file holding a piece, and a
  `document.json` holding such a decision, each written before `cell` or
  `continuing_cells` existed, fail to load. A run warns `damaged_output` and
  makes them again, so such a folder pays again for those pages, breaks and
  decisions, and `load` raises `OutputError` on it. A page file with no figure
  and a verdict file with no piece are still reused, as extraction's and
  verification's `PROMPT_VERSION` stay 1.
- `AC-111`'s reruns need page files and verdicts made with decisions 23 and 25
  on the pages concerned. A page whose old page file has no figure is reused, so
  a picture the old answer left out of a table stays missing, and a break whose
  old verdict has no piece is reused. Run those PDFs with `overwrite` on, or in
  a new output folder, which pays for every page and break again. Build step 16
  keeps page-break verification's and assembly's `PROMPT_VERSION` at 1, so an
  output folder made at `8445816` or later, before step 16, reuses its verdicts,
  made without step 16's sentence on label columns given one cell per row, and
  its chain answers, so a chain whose correct answer the old rules rejected
  stays split. Such a folder needs `overwrite` too.
- The `images_dropped` hint counts only images of shorter side 18pt or more. The
  2026-12-02 measurements put real pictures at 19pt or more and the parts of
  composite pictures at 11–15pt, so a very small picture can go unlisted. A
  picture drawn with vector paths is not an image and is never counted. An image
  whose box holds the whole table box, such as a page scan or a frame, is
  skipped.
- When a continuing cell names no later cell, code cannot tell from the later
  page how far the span should reach, so `verdict_joins` checks the reach
  against the later table's first row after the repeated header rows and the
  later cells the spanning cell holds. A model answer that ends the span early
  below that row then passes, and the verifier is the guard.
- Without a grid, code cannot tell a page table's columns, so `verdict_joins`
  checks a spanning cell's cells by rows only. These model errors pass, keeping
  every piece's text, and the verifier is the guard: a spanning cell that also
  takes the label above it, or a cell of another column that lies right above or
  under its cells, one that takes a cell beside it in the first row after a
  break when its continuing cell names no later cell there, and one that takes a
  cell of another column of a split row within its rows in place of the label's
  cell there.
- When the earlier page gives a label's text over an empty earlier cell, the
  later page's reprinted label cannot be a `repeat`, since page-break
  verification compares it with the empty earlier cell. Its text is then kept
  and the label shows twice in the cell.
- A continuing cell whose earlier cell the verdicts leave out other than as the
  `repeat` later cell of a continuing cell, such as a split row's `repeat` cell
  join, stands on no earlier cell. Its later cell joins the cell before it in
  the spanning cell by the slot's separator, not by its text join, and when the
  verdicts keep no later cell either, it is not checked.
- `AC-111`'s CAPS Grade 3 rerun needs assembly made again with step 17.
  Assembly's `PROMPT_VERSION` stays 1, and `document.json`'s fingerprint holds
  no code version, so a run on the 2026-12-03 folder reuses its `document.json`
  with the overview table split. Removing `document.json` and `assembly/` from a
  copy of that folder makes assembly ask every chain again with step 17's rules
  ($5.58 on 2026-12-03) while it reuses the survey, page files and verdicts.
  Removing only `document.json` checks the saved answers again with no request,
  so the table joins only if its kept answer passes the new rules.
- A placed figure whose page cell the verdicts leave out (a `repeat` cell or a
  dropped repeated header row), or whose page cell an answer puts in a list
  entry, is listed by no cell and stays its own unit in place. A placed figure
  of role `artifact` is listed by its cell and its unit stays in `furniture`
  unless `keep_page_furniture` is on, so the cell names a unit outside the flow.
- A wrong `cell` from the extractor puts the picture in the wrong cell; the
  `content` check catches only a ref or position that names no cell.
- What stops working with decision 26: every saved assembly answer made at the
  32,000 default is asked again once, since `max_output_tokens` is among its
  inputs. `AC-117`'s CAPS Grade 3 run can reuse the 2026-12-03 rerun's survey,
  page files and verdicts and pays for assembly again (about $5 to $8, by the
  scope). A config file that sets the old values keeps them.
- Decision 26 makes assembly's "at most" figure about four times its output part
  before: with check retries at 2, each answer counts three attempts of 128,000
  output tokens, $7.68 at Claude Opus 5.5's price. Before page files exist, that
  is counted for a possible chain at every break, so CAPS Grade 3's 141 breaks
  count over $1,000 of output, against about $270 before. The expected cost does
  not change. With `max_cost` set, the run asks or stops sooner, and up to
  `concurrent_requests` assembly requests each hold their reserve at once.
- A stream that drops after the reply has started is not retried by the SDK,
  which retries only before a reply arrives, so the run stops with
  `ProviderError` and the next run asks that request again. An unstreamed
  request would have been retried.
- A connection that hangs with nothing sent waits up to an hour for each
  attempt, and the SDK retries it `provider_retries` times.
- A model that thinks with nothing sent for longer than an hour, slower than the
  speed Anthropic's SDK expects, times out. Raising `request_timeout_seconds`
  then helps.
- With the default model, the default is already its maximum, so the error's
  advice to raise `max_output_tokens` cannot help, and an outline longer than
  one answer still stops the run (a non-goal of the scope).
- PydanticAI holds the Claude maxima that decision 26 relies on, so a PydanticAI
  release that changes them changes which models get their limit lowered rather
  than rejected.

## Alternatives

- Joining chains in code where the verdicts settle every join: rejected by the
  user's direction and `AC-021`.
- Plain versions written in chain requests: rejected, since single-page units
  would still need their own path.
- Translations and their plain versions in one request: rejected for one
  plain-version path. It costs extra input.
- Answers kept only in `document.json`, or in one JSON Lines file: rejected. The
  first loses answers on an interruption (`AC-057`), and the second adds a new
  file pattern where atomic JSON files already exist.
- Removing unused answer files after each write: rejected as code that serves
  disk space only.
- A `unit_id` field on `ReviewIssue`: rejected. `details` carries the unit, and
  the change would make every page file and verdict file fail to load.
- References to cells only: rejected, since row references keep long tables'
  answers short.
- An upright copy of the PDF for the outline: rejected (see **Risks and
  Follow-up**).
- Translating every figure description whatever its language: rejected. It sends
  descriptions already in the target language for translation, and the scope
  asks for the description's language to be recorded (`AC-098`).
- `description_language` on every item, so that every page file written before
  fails to load: rejected. The field belongs with the description, and only a
  page file with a figure lacks anything.
- Pricing the outline's PDF from the survey request's tokens in `cost.jsonl`:
  rejected. The ledger line is missing when the survey ran in another folder or
  `cost.jsonl` was removed, and another provider counts the PDF differently.
- A chain count before the verdicts from the survey's continuation notes:
  rejected. They are free text, and reading them in code would need language
  rules.
- Pictures in a cell as a `figures` list on `TableCell`: rejected. The
  extractor's answer and the page file share the `Table` model, so every cell of
  every table would carry the field and its tokens, and a picture would lose the
  item ID, reading order and description fields every other figure has.
- A check that sends a page answer back for an image no figure covers: rejected
  by the user's choice (`AC-112`), since composite pictures and decorations make
  false differences.
- Replacing `cell_joins` with links from each earlier cell to a later cell:
  rejected. It would change every split-row verdict to serve the rarer spanning
  cell.
- Checking a spanning cell's cells by column, from each page table's grid laid
  out as page extraction's `content` check lays it: rejected. It would catch the
  model errors **Risks and Follow-up** lists, but adds grid code to assembly's
  checks for errors that lose no text, and a page whose grid fails extraction's
  check would leave the rule without columns.
- Allowing at most one cell with text per page in a spanning cell: rejected. It
  would catch a spanning cell that takes the label above it, but rejects a
  correct answer when a page gives one label's text split over cells one under
  another, which leaves the table split.
- Letting a continuing cell stand on the split row's earlier cell, as it does
  through a `repeat` continuing cell (final review F-002): rejected. A split
  row's verdict names no earlier cell for a later one, since `cell_joins` and
  `repeats` take any cell of the row, so code cannot tell which earlier cell to
  stand on. Letting the spanning cell hold the split row's cells covers both
  orders without that pairing.
- Having page-break verification name a split row's label as a continuing cell:
  rejected. The model sees only the two pages, so it cannot tell that the label
  goes on past the next break, and at a split row every cell goes on.
- Code that extends a cell's `row_span` across the break by itself: rejected.
  `AC-078` keeps a joined table's spans as the answer gives them, and code
  cannot tell which cells go on.
- Offering placed figures to the chain request so the model links them:
  rejected. The page file already says where they go, and offering them costs
  tokens and lets the model move them.
- Unstreamed assembly requests with a 3,600-second timeout: rejected.
  Anthropic's guide says to avoid a large `max_tokens` without streaming,
  because some networks drop idle connections, and the outline's connection
  would carry nothing for its whole answer.
- A separate output limit for the outline: rejected. `AC-116` names one setting,
  the error names one, and a long chain gains the same room. Its only cost is
  the higher maximum the risks above list.
- Streaming translation's and the earlier steps' requests too: rejected. Their
  limits stay at 32,000 (a non-goal of the scope), and streaming them would
  change what their timeouts bound and their docs.
- Taking `max_output_tokens` out of assembly's answer inputs: rejected. The
  earlier steps count it, and the change would alter every fingerprint anyway,
  so the CAPS Grade 3 run would still ask every answer again.
