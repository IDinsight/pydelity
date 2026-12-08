<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Technical Design: projection

## Context

- Scope:
  `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (`AC-001` to `AC-037`). Design mode: feature. Projection is a new step after
  the domain schema. It reads `document.json` (`DocumentFile`) and
  `schema_notes.json` (`SchemaNotesFile`) from the output folder, fills the
  schema in use, and writes `domain.json` and a coverage report.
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
  type name.
- Project references: none (`.standards/project-references/` does not exist).
- User style for this design: `tony` (no backwards compatibility). What stops
  working is listed under **Risks and Follow-up**.

## Decision

1. **One window per placing entry.** Code places every unit of the reading flow
   by the notes' rule and groups the units each entry places into one window,
   split at unit boundaries above `WINDOW_CHARS` (60,000) printed characters.
   One projector request fills each window. Windows are independent, so they run
   concurrently and resume one by one.
2. **Text only.** A request carries document.json's printed text, with a place
   reference on every unit, list entry, table row and cell. It carries no PDF,
   page image, plain version or translation. Values copy document.json's text,
   so its text is the evidence, and leaving the PDF out keeps windows cheap.
3. **A fixed answer envelope, with the domain's answer form in the prompt.** The
   provider's output type is one fixed Pydantic model whose `value` is free
   JSON, as the proposal's `domain_schema` already is: prompted on Anthropic,
   native with `strict` off on OpenAI (PydanticAI sends `strict: false` for free
   JSON). The domain-specific shape travels as text in the request: the "answer
   form", which code derives from the schema in use. Code checks the answer
   against it. This works for every schema the accepted subset allows
   (recursion, `anyOf` beside `type`, `x-` annotations) on both providers, with
   no strict-mode rewrite and no dependence on provider grammar limits.
4. **Model points, code copies.** In the answer form, each `x-verbatim` string
   becomes a choice of `{"copy": "<place>"}`, where code copies that place's
   printed text, or `{"quote": "...", "from": ["<place>", ...]}` for part of a
   text. Every other JSON object of an answer is a record and carries a citation
   property listing the places it comes from. Copies cut output tokens and
   remove most verbatim retries (the brief's E18).
5. **Each answer holds the root, with keys on the way down.** An answer is the
   domain's root object holding the window's content at its target node, with
   each enclosing record giving only its key fields, its citations and the
   property that leads down. Code merges every answer by key path, so no request
   waits for another and no request resolves parents.
6. **Code checks, merges and reports; it decides no content.** Per answer: the
   `shape`, `places`, `citations` and `verbatim` checks, with retries within
   `check_retries`. After the merge: validation of the whole tree against the
   schema in use, merge conflicts and the coverage report, all listed and never
   sent back. A JSON Schema validator for the accepted subset is written in
   `projecting/validators.py`; no runtime dependency is added. The checks, the
   merge and the validation walk each value with every schema node that applies
   to it, every `anyOf` choice it fits included, so no part of an answer escapes
   them.
7. **Provenance beside the value.** `domain.json` holds the filled instance in
   `value`, which validates against the schema, and side tables keyed by JSON
   Pointer into `value` for each object's ID, key path, schema node and
   citations, and for each copied string's citations, plain version and
   translation. Citations carry pages. The coverage report is a separate file.
8. **The usual step contract.** Per-step settings, verifier, pause before
   projection, a setting to end the run after the domain schema, estimate,
   `max_cost`, reuse by fingerprint, review list, `run.json`, `report.html`, CLI
   and a sync/async Python pair, wired as the domain schema step is.

Names this design proposes need the user's approval before the build step that
creates them (scope **Constraints**): the step noun `projection`; the settings
`advanced.projection.*` and `schema_only` (`--schema-only`/`-so`); the files
`domain.json` (named by the scope) and `domain_coverage.json`; the folder
`projection/` with answer files `window-<16 hex digits>.json`; `project` and
`aproject`; `Config.projection_model` and `Config.verify_projection`; the agent
`projector`; `ProjectionError`; and the check and issue names below.

## Acceptance Coverage

- `AC-001`: **Placement and windows** under Interfaces and Contracts; the code
  rule matches `SchemaNotesFile`'s docstring, and only placed units of
  `document.units` are sent.
- `AC-002`: the `shape` check per answer with retries; whole-tree validation
  with `domain_invalid` issues, a value under `anyOf` that fits no choice being
  reported where its closest choice fails (**Walking an answer**); `domain.json`
  is written in either case.
- `AC-003`: every JSON object of an answer other than a copy or a quote is a
  record with the citation property, which the answer form gives every object
  node (**Answer form**, **Walking an answer**); copy/quote citations on every
  verbatim string; the `objects` and `strings` tables of `domain.json`; the
  `citations` check.
- `AC-004`: place references and the `places` check (exists, and is in the
  window or its context) on every citation, copy and quote the walk finds,
  whichever node or `anyOf` choice describes it, with retries and kept failures
  listed.
- `AC-005`: copy and quote forms, read wherever a verbatim string node applies
  to a value; the `verbatim` check and its comparison form.
- `AC-006`: `strings[].whole` with `plain`, `translation` and
  `translation_plain` copied from the place's `Text`, `null` otherwise.
- `AC-007`: `Citation.pages` from the place's sources.
- `AC-008`: window fingerprints cover printed text only; `domain.json` is merged
  again from saved answers when `document.json` changes, with no request.
- `AC-009`: key paths and IDs under **Merge**.
- `AC-010`: keyed array merge, arrays holding records merged item by item
  whatever node describes their items, `null` giving way to a value, and
  `values_differ` issues under **Merge**.
- `AC-011`: position keys by shared cited places for the records of an array
  keyed by position or with no usable `x-key`, under **Merge**.
- `AC-012`: array order by earliest citation under **Merge**.
- `AC-013`, `AC-014`: `domain_coverage.json` under **Coverage report**, with
  `sent_back` records in answer files for verbatim retries.
- `AC-015`: the fixed envelope (Decision 3); the answer form transform, which
  works on a deep copy and gives the citation property to every object node; and
  **Walking an answer**, which applies every node and every fitting `anyOf`
  choice, so untyped object nodes, nullable records, records of several kinds
  and open choices work. Projection never writes a schema file.
- `AC-016`: tolerant placement (first entry wins, unknown paths are reported),
  no special property names, keyword values the subset does not allow ignored,
  merge that never raises on a kept failing answer, and `null` copies for
  missing plain versions and translations.
- `AC-017`: `run_agent` maps refusals, used-up output tokens and unusable
  answers to `ProjectionError`; walking, checks and the merge never stop a run,
  whatever keyword values the schema holds.
- `AC-018`: freshness rule under **Pipeline**: projection reads only notes whose
  `inputs.evidence_sha256` matches `evidence_pack(document).sha256`, and every
  path into projection runs the domain schema step first.
- `AC-019`, `AC-021`: `ProjectionConfig` and `Config.projection_model` under
  **Settings**; instructions reach the projector and its verifier only.
- `AC-020`: per-window verifier under **Requests**, `Config.verify_projection`,
  `--verify`/`-vf`.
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
- `AC-037`: no architectural impact; the user's acceptance of real runs in a
  later phase.

## Components

- `src/pydelity/projecting/` (new package, the step's folder):
  - `places.py`: place references, each place's printed texts, `Text`s, pages
    and reading-order position; the placement rule; windows and their context.
  - `prompts.py`: `PROMPT_VERSION = 1`, the answer form transform, window lines,
    projector and verifier instructions, request text.
  - `schemas.py`: the answer envelope, verifier verdict, answer file,
    `DomainFile`, `DomainCoverageFile` and their parts.
  - `validators.py`: the subset instance validator, the comparison form, and the
    `shape`, `places`, `citations` and `verbatim` checks.
  - `merging.py`: resolving copies and quotes, stripping citations, the merge,
    key paths and IDs, ordering, whole-tree validation and the coverage report.
  - `agents.py`, `llm.py`: the projector and verifier agents and requests, as in
    `proposing/`.
  - `projection.py`: `plan_projection`, `make_projection`, `ProjectionPlan`,
    `ProjectionResult`; reuse, concurrency, answer files and writing outputs.
- Existing modules changed: `config/schemas.py`, `providers/profiles.py`,
  `review.py`, `errors.py`, `schema_versions.py`, `assembling/schemas.py`
  (`AnswerKind`, `ProjectionCheckResult`, `AnswerRecord.checks`),
  `assembling/llm.py` (`StepModel`, `run_agent`'s error type),
  `pipeline/runner.py`, `pipeline/schemas.py`, `costs/budget.py`, `api.py`,
  `__init__.py`, `cli.py`, `report/html.py`,
  `scripts/generate_reference_docs.py`, docs and `README.md`.
- Reused without behavior change: `proposing/prompts.py` (`evidence_pack`,
  `heading_paths`, line helpers), `proposing/validators.py` (schema walking,
  `$ref` following, JSON Pointer escaping, `_types`, `POSITION_KEY`; private
  helpers projection needs become public), `assembling/chains.py::unit_texts`,
  `utils/answers.py`, `utils/files.py`, `utils/fingerprints.py`.

## Interfaces and Contracts

### Places

- A place is a reading-flow unit, or a list entry, table row or table cell
  within one. References: a unit by its ID (`u-p0003-007`); a list entry by its
  `UnitEntry.id` (`u-p0003-007.2`); a table row as `<unit id>/r<row>`; a cell as
  `<unit id>/r<row>/c<cell>`. Rows count from 0 in `table.rows`, and a cell is
  its position in its row's list of cells, from 0, as assembly numbers them.
- A place's printed texts, in order: a text, code or formula unit's `text`; a
  list's entry texts; a table's cell texts row by row; a row's cell texts; a
  cell's or entry's text; a figure's `figure.text` (never its description); a
  field's `prompt`, `value` and `options`. `null` texts are skipped. A place's
  text is its printed texts joined by line breaks.
- A place's pages: a unit's `pages`; an entry's or cell's sources' page indexes;
  a row's cells' sources' page indexes; each falls back to the enclosing place's
  pages when it has no sources. Pages are 0-based, as in every pydelity output.
- Reading-order position: the unit's index in `document.units`, then the entry's
  or row's index, then the cell's index; a whole unit sorts before its parts.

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
  its reason or `null`); `not_placed` (no entry applies, including a section
  with no entry and `before_first_heading` of `null`); or `unknown_path` (the
  entry's path names no node of the schema in use). Only placed units are sent.
  Page furniture outside the reading flow is never sent and is not in coverage.
- A window is the units one entry places, in reading order. Its ID is
  `section:<heading unit id>`, `part:<id>` or `before_first_heading`. When its
  printed characters pass `WINDOW_CHARS`, it is cut at unit boundaries into
  consecutive chunks of at most `WINDOW_CHARS` (a larger unit is a chunk by
  itself, and no unit is split); chunk IDs append `#<n>` from 1. Windows are
  ordered by their first unit's reading-order position.
- A window's context is the heading units named in its units' `section_path`s
  that are in the reading flow and not in the window, in reading order. Context
  lets the model cite the places that ancestor keys come from.

### Requests

- Projector (agent `projector`, one request per window, streamed). The shared
  prefix is the projector instructions, `advanced.projection.instructions`
  through `with_user_instructions`, and the answer form, identical for every
  window of a run, followed by a cache point where the provider uses one. The
  window's text follows: a first line `Projection window <window id>.`, the
  target node's JSON Pointer, the window's heading path (from the notes'
  `heading_path`, `[]` before the first heading), which chunk it is when split,
  the context lines and the window lines. Lines are JSON as in `evidence_pack`,
  with `place` on each entry, row and cell, and printed text only.
- Answer envelope (`WindowAnswer`): `value: JsonValue`, the domain's root in the
  answer form with the window's content at the target node, or `null` when
  nothing in the window fills it.
- Verifier (agent `verifier`, one request per window answer while
  `Config.verify_projection` is on). It sends the same request with the answer
  and the checks it still fails, and returns `WindowVerifierVerdict`
  (`AnswerVerdict` with `corrected: WindowAnswer | None`). A correction is kept
  only when it passes every check. As in every other step, the verifier's
  problems go on the review list as `verifier` issues when its correction is not
  kept. Problem `ref`s name a JSON Pointer into the answer or a place.
- Requests run under an `asyncio.Semaphore` of
  `advanced.projection.concurrent_requests` through `StepModel` and `run_agent`,
  with `retries={"output": check_retries}`. `run_agent` raises `ProjectionError`
  for projection's model.

### Answer form

Built from a deep copy of `notes.domain_schema`, which projection never mutates
or writes:

- An object node is a node whose `type` is or includes `object`, or a node with
  no `type` that has `properties`, `required` or `additionalProperties`. `anyOf`
  choices and `$defs` entries are nodes like any other, so an untyped choice
  with `properties` under a typed object node is an object node too. Each object
  node gains the citation property, an array of place references, in
  `properties` and `required`. Its name is `$cites`, or when the schema names a
  property `$cites`, the first of `$cites2`, `$cites3`, … it does not name.
- Each node with `"x-verbatim": true` whose `type` is or includes `string`
  takes, in place of `string`, `anyOf` of `{"copy": <place>}` and
  `{"quote": <string>, "from": [<place>, ...]}` (both closed objects with every
  property required); its other types, such as `null`, stay. An `enum` on such a
  node applies to the resolved string and is stated in its `description`.
- Each array with `x-key` gets a sentence in `description` naming its key
  fields, or saying that its items are told apart by the places they cite.
- Every `x-` annotation is removed. Every other keyword, `$ref` and `$defs`
  stays, so recursion and `anyOf` beside `type` reach the model as written.
- A copy resolves to its place's text, and a quote to its `quote` as given.

### Walking an answer

The checks, the merge and the validation of `domain.json` all walk a value with
the schema in use by these rules, through one walk in
`projecting/validators.py`.

- A value's nodes are the node it sits at, each node its `$ref` leads to, and
  the chosen choices of each `anyOf` among them, each with its own `$ref` chain
  and `anyOf` in turn. The value is checked against the keywords of each of its
  nodes. A property of an object is walked with every node that the object's
  nodes name it with in `properties`, and an item of an array with its nodes'
  `items`. A value that no node describes, such as a property that no node of
  its open object names, or an item of an array whose nodes have no `items`,
  fits any value and is read by the record rule below like any other.
- An `anyOf` choice fits when walking the value with that choice alone finds
  nothing wrong. Every choice that fits is chosen, so a value can take
  properties from several open choices.
- When no choice fits, the closest choice is chosen: of the choices whose `type`
  along their `$ref` chain admits the value's JSON type (a node with no `type`
  admits any; a verbatim string node admits an object as a copy or quote), the
  one whose walk finds the fewest problems, the earliest when tied. Its problems
  are reported where they are found, such as an `enum` miss at `/school/level`,
  and its records are kept. When no choice admits the value's JSON type, one
  problem at the value says that it fits none of the choices, naming each
  choice's first problem, and the value's contents are read as values no node
  describes.
- At a location where a chosen node is an `x-verbatim` string node, a JSON
  object is a copy or a quote, never a record. Every other JSON object of an
  answer is a record, wherever it sits. Its citation property holds its own
  citations and is never checked against `properties`, `required` or
  `additionalProperties`; its other properties are its content.
- A record's schema node is its innermost object node: the earliest chosen
  `anyOf` choice that is or leads through `$ref` to an object node, else the
  last object node along its `$ref` chain, else none.
- An array's keys come from the first `x-key` among its nodes.
- The target is the outermost location where one of the value's nodes is the
  window's path; "at or below the target" covers it and everything inside it. A
  value no node describes is at or below the target when the value holding it
  is.
- A keyword value the subset does not allow, such as an unknown type name, an
  `additionalProperties` other than `false`, or a `required` that is not a list
  of names, is ignored as keywords outside the subset are. Walking never raises.

### Checks

`ProjectionCheckName = Literal["shape", "places", "citations", "verbatim"]`, in
that order, on every projector answer and verifier correction. Each check reads
what **Walking an answer** finds.

- `shape`: every value fits its nodes in the answer form (types, `enum`,
  `properties` with `additionalProperties: false`, `items`, `anyOf` by the
  choice rules, `$ref`, copy and quote forms). `required` is enforced at or
  below the target; above it, a record that is an item of a keyed array needs
  only its key fields.
- `places`: every place the answer names (citations, `copy`, `from`) exists in
  `document.json` and is in the window or its context.
- `citations`: every record at or below the target, and every record that is an
  item of an array keyed by position, cites at least one place.
- `verbatim`: a copy names a place with exactly one printed text. A quote's
  comparison form is not empty and is a substring of the comparison form of its
  cited places' texts joined by line breaks in reading order. Its message shows
  the quote and the cited text, so the model can see the difference.
- Comparison form: Unicode NFC; at the start of the text and after each line
  break, leading whitespace and then one list marker followed by whitespace are
  dropped, a marker being a `UnitEntry.marker` that `document.json` records or
  one character of Unicode category `Pd`, `Po`, `Sm` or `So`; then all
  whitespace is dropped. No case folding.
- A kept answer still failing a check is used, and each failure is a review
  issue with `step="projection"` and details naming the window, the JSON Pointer
  in the answer and the places.

### Merge

- Kept answers (the verifier's correction where kept) are merged in window
  order. Each value is read as **Walking an answer** finds it: a record as an
  object, its citation property removed and recorded as its own citations; a
  copy or quote resolved to its string with its citations; an array item by
  item; any other value as given. A copy of a place that is not in
  `document.json`, and a JSON object at a verbatim string node that is neither a
  copy nor a quote, resolve to `null`.
- Objects at the same location merge property by property.
- Two arrays at one location merge item by item when either holds a record, and
  so do the items of one array, whatever node describes the items (typed,
  untyped, `$ref` or `anyOf`). An item that is not a record stays an item of its
  own.
- Records of an array whose `x-key` names fields merge when their key values are
  equal. String keys compare by key form (NFC, whitespace runs as one space,
  trimmed); other values by canonical JSON.
- Records of an array keyed by `"position"` or with no usable `x-key`, and any
  record missing a key field: records whose own citations (citation property
  plus own verbatim strings) share a place are one item, transitively, within
  and across answers.
- `null` and another value at one location are one: the other value is kept,
  with its citations, and no conflict is raised. The instructions ask for `null`
  only where a window does not give a required field's value.
- Any other two values at one location (scalars, arrays holding no record,
  differing types) are one when equal (canonical JSON). Otherwise the earliest
  window's value is kept, with its citations, and a `values_differ` issue names
  the object ID, the property, and each value with its window and citations.
- An object's citations in `domain.json` are its merged own citations plus its
  verbatim strings', in reading order; when that is empty, those of the objects
  inside it.
- Every array whose items carry citations is sorted by each item's earliest
  citation in reading order (stable; items without citations go last).
- Key path: from the root, each property name, then for an array item a key
  object, `{field: value}` with key-form values for `x-key` fields, or
  `{"$place": <earliest own citation>}` for position keys, or `{"$index": <n>}`
  for an item with no citation. ID: canonical JSON of the key path
  (`utils/fingerprints.canonical_json`: sorted keys, no spaces, non-ASCII kept),
  such as `["grades",{"grade":"Grade 3"},"terms",{"$place":"u-p0042-003/r2"}]`;
  the root is `[]`.
- The merged `value` is validated against the schema in use by the subset
  validator through the same walk, `x-` annotations ignored. Keywords outside
  the subset, and keyword values it does not allow, are ignored, since the
  domain schema step already listed them. Each failure is a `domain_invalid`
  issue with the instance and schema pointers.
- The merge never raises on a kept answer that fails its checks; what cannot be
  placed is a `values_differ` or `domain_invalid` issue. `value` never holds a
  citation property or a copy or quote form.

### `domain.json` (`DomainFile`, `schema_version` `"1.0"`)

- `value`: the filled instance.
- `objects`: one per object in `value`, in pre-order: `id`, `key_path`,
  `pointer` (JSON Pointer into `value`), `schema_path` (the record's schema node
  under **Walking an answer**, after `$ref`; `null` when no object node
  describes it), `citations`.
- `strings`: one per `x-verbatim` string: `pointer`, `citations`, `whole`, and
  `plain`, `translation`, `translation_plain`. `whole` is true for a copy, or a
  quote citing one place with one printed text whose comparison form it equals;
  only then are the three copied from that place's `Text`, else `null`.
- `Citation`: `place`, `pages`.
- Also `translation_language` (`document.translation.language` or `null`),
  `domain_schema` and `schema_source` from the notes, `answers`
  (`AnswerRecord`s, kind `window`, `target` the window ID), `issues`,
  `verified`, `inputs` (`document_sha256` of `document.json`'s bytes,
  `notes_fingerprint`, each window answer's fingerprint in window order,
  `prompt_version`), `fingerprint`, `pydelity_version`, `projected_at`.

### Coverage report (`domain_coverage.json`, `DomainCoverageFile`)

- `domain_fingerprint`: the fingerprint of the `domain.json` it describes.
- `sections`: one per section with listed places, in reading order, then the
  text before the first heading: the heading unit ID (`null` before the first
  heading), `heading_path` and `places`. A unit belongs to its section by
  placement rules 1, 4 and 5.
- A listed place: `place`, `pages`, `text`, `reason` (`left_out`, `not_placed`,
  `unknown_path` or `uncited`), the entry's `reason` for `left_out`, the entry
  `path` for `unknown_path` and `uncited`, and the `window` for `uncited`.
- A place counts as cited when a value cites it or a place holding it. For each
  uncited unit, the report lists the unit when nothing in it is cited, else its
  uncited entries, or for a table its uncited rows and, in a row with a cited
  cell, its uncited cells. Places with no printed text are skipped.
- `verbatim_retries`: each answer sent back (projector or verifier correction)
  whose failures include `verbatim`: window, agent, attempt and the `verbatim`
  failures.
- `conflicts`: each `values_differ` issue's object ID, pointer, property and
  values.

### Answer files and reuse

- `projection/window-<16 hex>.json` (`WindowAnswerFile`, kind `window`) through
  `utils/answers.py`: `answer`, `answered_at`, `attempts`, `checks`
  (`ProjectionCheckResult`), `sent_back` (each answer sent back: agent, attempt
  and failures by check), `fingerprint`, `inputs`, `verification` and `kept`.
- Window fingerprint (`WindowInputs`): target path, heading path, the window and
  context text as sent (printed text only, without the window ID line), the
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
  `request_timeout_seconds` 3,600 (each wait of a streamed request), `verify`
  `null`.
- `DEFAULT_PROJECTION_MODEL = "anthropic:claude-opus-5-5"` in
  `providers/profiles.py`; `Config.projection_model`
  (`advanced.projection.model`, else `model`, else the default);
  `Config.verify_projection` (`advanced.projection.verify`, else `verify`).
- `Config.schema_only: bool = False`: end the run once the domain schema is
  made. With `document_only` also set, the run ends after `document.json`.
  `project`/`aproject` ignore both.

### Pipeline

- Step order ends `…, schema, projection`; `_TITLES` gains `Projection`;
  `StepName` gains `projection`; `IssueName` gains `ProjectionCheckName` and
  `ProjectionIssueName = Literal["values_differ", "domain_invalid"]`. The last
  step is `projection` by default, `schema` with `schema_only`, and as today
  with `document_only`.
- Pause: with `pause` on, the run stops before projection when the domain schema
  asked its proposer or mapper in this run; its verifier alone does not pause. A
  pause before the domain schema also skips projection.
- Freshness: projection is `skipped` when the run has no current
  `document.json`, or no notes whose `inputs.evidence_sha256` equals
  `evidence_pack(document).sha256`. Every entry point runs the domain schema
  step (reuse or remake) before projection, so in a completed step the notes
  always match.
- Estimate: projection is included when it follows with no pause before it, as
  the domain schema is today: in earlier steps' "ahead" estimates when `pause`
  is off, in projection's own estimate when it makes the run's first request,
  and in `run_estimate`, which leaves it out when the run would pause before
  projection or end before it. `estimate_projection` in `costs/budget.py`: input
  is each request's characters over `PROMPT_CHARS_PER_TOKEN`; expected output is
  each window's printed characters over `TEXT_CHARS_PER_OUTPUT_TOKEN` plus a
  typical overhead, capped at `max_output_tokens`; the verifier is priced only
  when it runs, as a request with the answer added and an answer-sized output.
  The request count is each window's first request and every check retry,
  doubled with the verifier. Before the notes exist, windows are counted as the
  reading flow's printed characters (or the text layer's before `document.json`)
  over a typical window size, and the answer form is the user's schema's size or
  a typical schema size. Constants are Developer's, unmeasured.
- Spend: projection's model comes from `_step_model` on the run's guard with no
  PDF, so `max_cost` holds each request's input plus `max_output_tokens`.
- `run.json`: step `projection`, outputs `projection/` (when any answer exists),
  `domain.json`, `domain_coverage.json`; status `reused` when `domain.json` is
  reused. `cost.jsonl`: agents `projector` and `verifier`, `target` the window
  ID. `_review` adds `domain.json`'s issues after the domain schema's.
- `RunResult` gains `domain: DomainFile | None` and
  `domain_coverage: DomainCoverageFile | None`. `load_run` returns them only
  when `inputs.document_sha256` matches the current `document.json`,
  `inputs.notes_fingerprint` matches the current notes, and the coverage
  report's `domain_fingerprint` matches.
- The `missing_page_files` warning names projection among the skipped steps.

### Python API and CLI

- `project`/`aproject(pdf=None, *, allow_over_max_cost=False, config=None, **settings) -> DomainFile | None`
  through `run_projection_step`, which runs or reuses every earlier step and
  projection with `pause` off and never asks. `run`/`arun` include projection.
  `ProjectionError`, `DomainFile` and `DomainCoverageFile` are exported.
- CLI: a default run includes projection; `--schema-only`/`-so`; the summary
  names projection's outputs and a line such as
  `(12 windows, 3 asked, 9 reused; 140 objects; 6 uncited places; 2 issues)`;
  `ProjectionError` is shown like the other step errors, with an exit code
  beside `SchemaError`'s.

### Report

- `report.html` gains a projection section after the domain schema's: windows,
  objects, and the coverage report (uncited places by section with reasons,
  verbatim retries, conflicts). Projection's review issues are placed under it.

### Docs

- Generated reference pages: `domain-json`, `domain-coverage-json` and
  `projection-checks`, plus the regenerated CLI, configuration and Python API
  pages, by `scripts/generate_reference_docs.py`.
- Guide `docs/src/content/docs/guides/projection.md` in the sidebar
  (`docs/astro.config.mjs`), and projection added wherever README and the docs
  list the pipeline's steps.

### Test seams

- The projector's user message starts `Projection window <window id>.`, so the
  stand-in routes by window. The verifier uses the existing
  `The answer to review:` text. Canned answers for `irs_form_1040a_1965_scan` go
  under `tests/fixtures/projection_answers/`. With no canned answer, the
  stand-in can answer `{"value": null}`.

## Data and Control Flow

1. The runner reaches projection after the domain schema unless paused or ended
   (`schema_only`, `document_only`); it skips when the notes do not match the
   document.
2. `plan_projection(document, notes, config)`: place units, build windows and
   context, render requests, compute fingerprints, load saved answers, and
   decide reuse.
3. If any request is needed: the estimate when none was made, then the spend
   question, then concurrent projector requests (each answer saved when
   accepted), then verifier requests when on.
4. Merge in window order, validate, build `domain.json` and the coverage report,
   write both atomically.
5. The runner records the step, adds issues to the review list, logs the summary
   and writes `run.json` and `report.html`.

An interrupted run keeps every saved answer; the next run asks only for the
rest.

## Technical Acceptance Criteria

- `AC-001`: each unit gets exactly one outcome by the placement rule; each
  placed unit appears in exactly one window's request; no `left_out`,
  `not_placed` or `unknown_path` unit appears in a request except as context.
- `AC-002`: `domain.json` is written whenever projection completes, whatever
  checks fail; each whole-tree validation failure is a `domain_invalid` issue. A
  value under `anyOf` that fits no choice is reported at the locations its
  closest choice finds wrong.
- `AC-003`, `AC-007`: every entry of `objects` and `strings` has at least one
  citation when its answer passed `citations`, and every citation has `pages`.
- `AC-003`, `AC-015`: for every schema the subset allows, untyped object nodes
  and records under `anyOf` included, every JSON object of a kept answer is
  either resolved as a copy or quote or recorded in `objects`; `value` holds no
  citation property and no copy or quote form.
- `AC-004`: no citation in `domain.json` names a place missing from the
  `document.json` read; out-of-window places fail `places`. Every citation, copy
  and quote of an answer is checked, whichever node or `anyOf` choice describes
  it.
- `AC-005`: every quote kept without a `verbatim` failure meets the comparison
  rule against its cited places only; every copy equals its place's text.
- `AC-010`, `AC-011`: records in arrays merge by key or by shared places
  whatever node describes the items; a `null` never displaces another value.
- `AC-006`: `plain`, `translation` and `translation_plain` are non-`null` only
  when `whole` is true and the `Text` holds them.
- `AC-008`, `AC-026`: window fingerprints exclude plain versions, translations,
  concurrency, timeouts and `verify`; a rerun with only those changed makes no
  projection request.
- `AC-009`: the same answers and inputs give byte-identical `domain.json`
  content apart from `projected_at`.
- `AC-015`: the provider output type is `WindowAnswer` for every schema; the
  schema dict in the notes is unchanged after projection.
- `AC-017`: no walk, check, merge or validation failure raises, whatever keyword
  values the schema holds.
- `AC-018`: projection never reads notes whose evidence hash differs from the
  document's.
- `AC-024`: the estimate has a projection line exactly when projection will run
  in this run without a pause before it.

## Build Plan

Developer works `STEPWISE` and gets the user's approval of the names above
before the step that creates them. Critical path: 1 → 2 → 3 → 4 → 5.

1. Contracts: `MODIFY` `config/schemas.py` (`ProjectionConfig`,
   `advanced.projection`, `schema_only`, `projection_model`,
   `verify_projection`), `providers/profiles.py`, `review.py`, `errors.py`,
   `schema_versions.py`, `assembling/schemas.py`, `assembling/llm.py`; `CREATE`
   `projecting/__init__.py`, `projecting/schemas.py`.
2. Code-only core: `CREATE` `projecting/places.py`, `projecting/validators.py`,
   `projecting/merging.py`, and the answer form in `projecting/prompts.py`;
   `MODIFY` `proposing/validators.py` only to make shared helpers public.
3. Requests and step: `CREATE` `projecting/agents.py`, `projecting/llm.py`,
   `projecting/projection.py`; finish `projecting/prompts.py`.
4. Pipeline and interfaces: `MODIFY` `pipeline/runner.py`,
   `pipeline/schemas.py`, `costs/budget.py`, `api.py`, `__init__.py`, `cli.py`,
   `report/html.py`. Keep these in one step so the package stays buildable.
5. Docs: `MODIFY` `scripts/generate_reference_docs.py`, `docs/astro.config.mjs`,
   `README.md` and the docs pages that list steps; `CREATE`
   `docs/src/content/docs/guides/projection.md`; regenerate reference pages.

Tests, the stand-in's routes and canned answers are Tester's (`CANDIDATE`
`tests/pydelity/projecting/`, `tests/fixtures/projection_answers/`).

The object node rule, **Walking an answer**, and the merge's record, array and
`null` rules change step 2's code together: `MODIFY` `projecting/validators.py`
(the one walk the checks, the merge and validation share),
`projecting/prompts.py` (object nodes in the answer form),
`projecting/merging.py` and `projecting/schemas.py` (`DomainObject.schema_path`
may be `null`). Prompt texts and `PROMPT_VERSION` stay as they are.

## Risks and Follow-up

- What stops working (no backwards compatibility): a default run now continues
  past the domain schema into projection and spends more; with `pause` on, a run
  that writes new notes now ends `paused` instead of `completed`; existing
  output folders run projection on their next run; `StepName`, `AnswerKind`,
  `RunResult` and `run.json` gain values, so code that matches them exhaustively
  needs updating. Output folders made by earlier builds of this branch keep
  their `domain.json` on the next run when no window is asked again, since its
  fingerprint does not cover the merge rules; `overwrite` remakes it.
- Walking every choice walks a value once per choice that admits its type at
  each `anyOf`. A recursive schema whose several choices all describe one deep
  property multiplies that work by its depth; Developer may reuse a choice's
  walk of a value.
- An open object lets the model add properties the schema does not name. They
  are kept; records inside them get IDs and citations, with `schema_path`
  `null`.
- `null` gives way to a value, so a field one window sets to `null` on purpose
  and another fills keeps the filled value, with no conflict listed.
- Ancestor keys must be printed in the window or its context headings. A key
  printed elsewhere fails `places` or is typed by the model, and a user schema
  keyed by unprinted fields can give two windows different keys for one record,
  which then stays two records.
- Position merging by shared places can join items that cite a common place,
  such as a shared heading; the instructions ask for the smallest places. A
  window split into chunks can give one position-keyed record twice.
- Conflicts keep the earliest window's value; the other values are only listed.
- The whole answer form is sent with every window. Caching helps once the first
  response has started; concurrent first requests each pay the write.
- OpenAI gets a free JSON envelope with `strict: false`, so no grammar holds the
  domain shape there and retries may rise. Only mocked tests send projection to
  OpenAI.
- Each request holds 128,000 output tokens against `max_cost` ($2.56 at Claude
  Opus 5.5's price), up to 8 at once.
- `WINDOW_CHARS` is a constant, not a setting; one unit above it still goes in
  one request. Estimate constants are unmeasured, with no accuracy target.
- The subset validator ignores keywords outside the accepted subset and keyword
  values it does not allow, so a kept proposal's unknown type name constrains
  nothing.
- No PDF in requests, so the model cannot see styling (the brief's E20); the
  placement from the domain schema step, which saw the PDF, carries that.
- Coverage lists each uncited place's full text, so the file can be large when
  little is cited.
- Pushed item kept for later: plain versions and translations of part of a text.

## Alternatives

- Sending the domain schema as the provider's output schema, rewritten for
  OpenAI's strict mode: Anthropic's native output rejects recursion and `anyOf`
  beside `type`, the strict rewrite needs every property required and every
  annotation removed, and provider grammar limits change; the fixed envelope
  covers every schema on both providers.
- Re-typing every verbatim string: output tokens dominate (E18) and every typo
  costs a retry.
- A flat record list with parent links resolved by code or extra requests
  (KGForEdGlobal's E21): moves structure into code and adds requests.
- Filling parents before children: serializes requests and still needs to match
  children to parents.
- The `jsonschema` package: a new runtime dependency for a small subset.
- Walking only the first `anyOf` choice a value fits, or the one naming most of
  its properties: misses the properties that other open choices name.
- Treating only nodes whose `type` includes `object` as objects: misses the
  untyped object nodes the subset allows.
- Citations inside `value`: breaks validation under
  `additionalProperties: false`.
- The coverage report inside `domain.json`: keeps review material out of the
  file programs read.
