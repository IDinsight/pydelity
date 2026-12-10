<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Development Plan

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b`
`Mode`: `STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`COMPLETE` `Verification Cadence`: `AFTER_IMPLEMENTATION`
`Current Increment`: `NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
- `Architecture`:
  `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
- `Request`: projection, the step after the domain schema: fill the schema in
  use from `document.json` and `schema_notes.json`, write `domain.json` and the
  coverage report, wired into the pipeline, Python API, CLI, estimate, spend
  control, `run.json` and `report.html`.

## Build Steps

### DEV-001 — Projection settings, names and output models

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-003, AC-006, AC-007, AC-017, AC-019, AC-020, AC-021, AC-023, AC-029`

**Goal**

Add every contract the rest of the step builds on: settings, model default,
review names, error type, schema versions, the answer record's new kind and
check result, the shared request machinery's projection case, and the projection
package's output models.

**Affected Area**

- `MODIFY` `src/pydelity/config/schemas.py`: `ProjectionConfig` at
  `advanced.projection` (`check_retries`, `concurrent_requests`, `effort`,
  `instructions`, `max_output_tokens`, `model`, `request_timeout_seconds`,
  `verify`), `Config.schema_only`, `Config.projection_model`,
  `Config.verify_projection`.
- `MODIFY` `src/pydelity/providers/profiles.py`: `DEFAULT_PROJECTION_MODEL`.
- `MODIFY` `src/pydelity/review.py`: `projection` in `StepName`,
  `ProjectionCheckName`, `ProjectionIssueName`, both in `IssueName`.
- `MODIFY` `src/pydelity/errors.py`: `ProjectionError`.
- `MODIFY` `src/pydelity/schema_versions.py`: versions for `domain.json`,
  `domain_coverage.json` and the answer files in `projection/`.
- `MODIFY` `src/pydelity/assembling/schemas.py`: `window` in `AnswerKind`,
  `ProjectionCheckResult`, `AnswerRecord.checks` and the other unions that list
  check results.
- `MODIFY` `src/pydelity/assembling/llm.py`: `StepModel` takes
  `ProjectionConfig` (step `projection`, its `concurrent_requests`), and
  `run_agent` raises `ProjectionError` for it.
- `CREATE` `src/pydelity/projecting/__init__.py`,
  `src/pydelity/projecting/schemas.py`: `WindowAnswer`, `WindowVerifierVerdict`,
  `WindowInputs`, `WindowAnswerFile`, `Citation`, the `objects` and `strings`
  entries, `DomainFile`, the coverage report's parts and `DomainCoverageFile`.
- `MODIFY` `examples/config.json`, `examples/config.yaml`: `advanced.projection`
  and `schema_only` at their defaults, since the examples hold every setting.

**Expected Outcome**

`Config` loads `advanced.projection` and `schema_only` from a config file or
Python, rejects unknown keys under `advanced.projection`, and resolves
`projection_model` and `verify_projection` by the design's fallbacks. The output
models build and give JSON schemas. Nothing runs projection yet. `schema_only`
is stored but has no effect until DEV-006.

**Self-Check**

From the repository root: `uv run ruff check src`,
`uv run ruff format --check src`, `uv run ty check`, `uv run interrogate src`,
the existing tests for the changed packages
(`uv run pytest tests/pydelity/config tests/pydelity/assembling tests/pydelity/proposing tests/pydelity/test_package.py -q`),
and a Python call that prints `Config().projection_model`,
`Config(verify=True).verify_projection` and
`DomainFile.model_json_schema()["properties"].keys()`.

Evidence (2026-12-07, working tree on `0c02fc7` with this step's changes
uncommitted; tools run from `.venv/bin` in the repository root because the
sandbox blocks uv's cache):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
- `interrogate scripts src tests`: 100.0%, passed.
- `pytest -q -n 8 -p no:randomly`: 495 passed. `pytest --doctest-modules src`:
  61 passed, 1 skipped. The first run of the changed packages' tests failed 4:
  two because `examples/config.*` lacked the new settings (fixed by adding
  them), and two domain schema reload tests because a saved `verbatim` check
  result loaded as projection's (fixed, see the notes below).
- Python call: `projection_model` is `anthropic:claude-opus-5-5` by default and
  follows `model`; `verify_projection` follows `verify`; an unknown key under
  `advanced.projection` is rejected at `('advanced', 'projection', 'windows')`;
  `DomainFile` and `DomainCoverageFile` give their JSON schemas; a window
  record's `verbatim` check reloads as `ProjectionCheckResult` and a proposal's
  as `SchemaCheckResult`.
- Limitation: generated reference pages built from the changed models, such as
  the configuration page, are stale until Documenter regenerates them, so CI's
  stale-page check would fail on this tree. `just lint` was not run, since it
  regenerates them.

**Implementation Notes**

- `domain.json`'s answer records and a window's answer file read their check
  results as `ProjectionCheckResult` through `mode="before"` validators, because
  the domain schema and projection both have a `verbatim` check and the
  check-result unions cannot tell them apart by value. `ProjectionCheckResult`
  is last in those unions so the other steps' files load as before.
- The `verify`, `pause` and `document_only` docstrings and example comments are
  updated with the behavior they describe, in DEV-005 and DEV-006.
- The project uses a strict editable install, so a new package needs
  `uv sync --locked` (or `just install`) before it can be imported.

### DEV-002 — Places, placement and windows

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`:
`AC-001, AC-007, AC-012, AC-016`

**Goal**

Code that reads `document.json` and the notes and decides, with no request,
which content each request gets.

**Affected Area**

- `CREATE` `src/pydelity/projecting/places.py`: place references (unit, list
  entry, table row, cell), each place's printed texts, `Text`s, pages and
  reading-order position; the placement rule and each unit's outcome (`placed`,
  `left_out`, `not_placed`, `unknown_path`); windows with `WINDOW_CHARS` chunks
  and their context headings.
- `MODIFY` `src/pydelity/proposing/validators.py`: `_schema_nodes` becomes the
  public `schema_nodes`, with no behavior change, so placement can tell an
  unknown path (moved here from DEV-003, which needs it too).

**Expected Outcome**

For any `document.json` and notes, every unit of the reading flow gets one
outcome, every placed unit is in one window, windows come in reading order, and
notes that give a section twice or name an unknown path do not raise.

**Self-Check**

Lint, format, `ty` and `interrogate` as in DEV-001. Then make `document.json`
and `schema_notes.json` with no spending, by a run of
`tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` against the stand-in server
(`python -m tests.fixtures.mock_providers` with the form's canned answers), and
print each unit's outcome and each window's ID, units and size from a Python
call on that output folder.

Evidence (2026-12-07, working tree on `0c02fc7` with DEV-001 and DEV-002
uncommitted; tools from `.venv/bin`, new modules imported with `PYTHONPATH=src`
because the strict editable install predates them):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate scripts src tests`: 100.0%.
- `pytest -q -n 8 -p no:randomly`: 495 passed. `pytest --doctest-modules src`:
  62 passed, 1 skipped.
- Stand-in run (no real spend): `python -m tests.fixtures.mock_providers` with
  the form's survey, extraction, break and assembly answers, then
  `pydelity tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf -d <folder> --no-pause --yes`
  wrote `document.json` (31 units) and `schema_notes.json` (the stand-in's
  `other_text` schema, 2 sections).
- Scratch script on that folder: all 31 units `placed`; windows
  `section:u-p0000-001` (24 units, 1,674 characters) and `section:u-p0001-005`
  (7 units, 680 characters, context `u-p0000-001`); 52 places, table rows and
  cells with pages, positions and holders. With edited notes: a left-out section
  gives 24 `left_out` units with the entry's reason, a part entry with an
  unknown path gives `unknown_path`, a repeated section entry is ignored, and
  with no `before_first_heading` nothing breaks. With the limit lowered to 300
  characters the windows split into `#1`… chunks in reading order, a unit over
  the limit stands alone, and later chunks get the section's heading as context.
- Box rule on an edited copy: a unit in a box inside a box with an entry goes to
  that entry, a heading unit in a box keeps its section, and a unit in two boxes
  that hold each other falls back to its section without looping.
- Limitation: the form has no boxes, so the box rule was checked only on an
  edited copy.

**Implementation Notes**

- DEV-009 replaces this step's window grouping (one window per entry) with the
  revised design's windows by record, unit nodes and keyed-record context.

### DEV-003 — Answer form and per-answer checks

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`:
`AC-002, AC-003, AC-004, AC-005, AC-015, AC-035`

**Goal**

Turn the schema in use into the answer form the model fills, and check an answer
against it with the `shape`, `places`, `citations` and `verbatim` checks.

**Affected Area**

- `CREATE` `src/pydelity/projecting/prompts.py` (first part):
  `PROMPT_VERSION = 1` and the answer form transform (citation property, copy
  and quote forms, key sentences, `x-` annotations removed), on a deep copy of
  the schema.
- `CREATE` `src/pydelity/projecting/validators.py`: the subset instance
  validator, the comparison form, and the four checks with retry messages.
- `MODIFY` `src/pydelity/proposing/validators.py`: make public only the private
  helpers projection reuses (`$ref` following, JSON Pointer escaping, types),
  with no behavior change. `schema_nodes` is already public from DEV-002.

**Expected Outcome**

The answer form for a recursive schema, one with `anyOf` beside `type` and one
with `"x-key": "position"` keeps recursion and `anyOf`, and the notes' schema
dict is unchanged afterward. A hand-written answer that cites a missing place,
leaves out a citation or misquotes a text fails the matching check with a
message naming the pointer and places.

**Self-Check**

Lint, format, `ty` and `interrogate`; the existing domain schema tests
(`uv run pytest tests/pydelity/proposing -q`) after the helpers become public;
and a Python call on DEV-002's output folder that prints the answer form and the
check failures of one passing and one failing hand-written answer.

Evidence (2026-12-07, working tree on `20ed03d` with DEV-003 uncommitted; tools
from `.venv/bin`; `uv sync --locked` run once so the new modules import from the
installed tree):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate scripts src tests`: 100.0%.
- `pytest tests/pydelity/proposing -q` after the helpers became public: 44
  passed. `pytest -q -n 8 -p no:randomly`: 495 passed.
  `pytest --doctest-modules src`: 68 passed, 1 skipped. A run with
  `PYTHONPATH=src` failed only `test_package_loads_from_installed_tree_not_src`,
  which checks that the package is not loaded from `src`; it passed after the
  sync.
- Python call on DEV-002's stand-in folder: the answer form of the stand-in's
  `other_text` schema has `$cites` first in each object's properties and
  `required`, `text` as a choice of copy and quote, the key sentence on
  `other_text`, and no `x-` annotations. A recursive schema keeps `$ref` and
  `$defs`; a schema with `anyOf` beside `type` keeps both and, since it names a
  property `$cites`, gets `$cites2`; a position-keyed array gets the "places
  they cite" sentence, a verbatim `["string", "null"]` with `enum` keeps `null`
  as a third choice and states the enum in its description, and a property named
  `x-note` stays. Each schema dict, and the notes' schema, is unchanged
  afterward.
- Checks on window `section:u-p0001-005`: a hand-written answer with copies and
  a quote passes all four. A failing answer gets 4 `shape` failures (a number
  for a string, a plain string for a verbatim field, an extra property, a
  missing required field), 1 `places` (an unknown place), 1 `citations` (an
  empty `$cites` at the target) and 1 `verbatim` (a quote not in its place's
  text, with that text in the message); details give `window`, `pointer` and
  `places`. Other cases: a place from another window that is not context fails
  `places`; a copy of a unit with 6 texts fails `verbatim`; `anyOf` takes the
  first fitting choice (3, `"n/a"`, null pass, and `"other"` names each choice's
  problem); with the target at `/$defs/node/properties/title`, an item above it
  needs only its key field and no citation, and with the target at
  `/$defs/node/properties/children`, items below it need every required field
  and a citation; a `null` answer passes every check. The comparison form drops
  `•`, a recorded `2.` and whitespace but keeps `-5` (no space after the dash).
- Limitation: the stand-in document records no list markers, so markers from
  `document.json` were checked only through `comparison_form`'s arguments.

**Implementation Notes**

- Public names in `proposing/validators.py`: `escape`, `node_types`,
  `ref_pointer` and `ref_target`, moved among the public functions.
  `_follow_refs` stays private, since projection follows each `$ref` itself to
  see every node of a chain. Behavior is unchanged.
- The checks walk the schema in use, not the answer form, so `x-key` and
  `x-verbatim` stay visible. A node with `$ref` beside other keywords is checked
  against both. A value is at the target when any node of its `$ref` chain is
  the window's path.
- `shape` does not report a missing citation property, though the answer form
  lists it in `required`. `citations` reports it, so one problem is named once.
- A verbatim node's `enum` applies to the text a copy or quote gives, so the
  per-answer checks leave it to the whole-tree validation after the merge
  (DEV-004). An `anyOf` on a verbatim node, which the subset allows but no
  sensible schema uses, is replaced in the answer form and left to that
  validation too.
- `check_results`, `entry_markers` and `retry_message` are in
  `projecting/validators.py` for DEV-005's requests.
- DEV-008 replaces this step's object node rule (by `type` only) and `anyOf`
  rule (first fitting choice) with the revised design's **Walking an answer**.
- DEV-010 replaces `required` on answers and the `verbatim` rule with the
  revised design's **Checks**.

### DEV-004 — Merge, domain.json content and coverage report

`Status`: `DONE` `Depends On`: `DEV-003` `Acceptance`:
`AC-002, AC-003, AC-005, AC-006, AC-007, AC-009, AC-010, AC-011, AC-012, AC-013, AC-014, AC-016`

**Goal**

Code that turns the kept window answers into `domain.json`'s content and the
coverage report, deciding no content.

**Affected Area**

- `CREATE` `src/pydelity/projecting/merging.py`: resolving copies and quotes,
  removing citation properties into the `objects` and `strings` tables, the
  merge by key path (keyed arrays, position keys by shared places, conflicts as
  `values_differ` issues), key paths and IDs, array order by earliest citation,
  whole-tree validation as `domain_invalid` issues, and the coverage report.

**Expected Outcome**

Merging two hand-written answers that share a parent record gives one record
with merged arrays; a differing scalar gives one kept value and a
`values_differ` issue; IDs and order repeat byte for byte on the same input; an
answer that fails its checks merges without raising; uncited places are listed
by section with their reasons.

**Self-Check**

Lint, format, `ty` and `interrogate`, and a Python call on DEV-002's output
folder that merges hand-written answers and prints `value`, the `objects` IDs,
the issues and the coverage report, run twice to compare the output.

Evidence (2026-12-07, working tree on `f2c28dd` with DEV-004 uncommitted; tools
from `.venv/bin`; `uv sync --locked` run so the new module imports from the
installed tree):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate scripts src tests`: 100.0%.
- `pytest -q -n 8 -p no:randomly`: 495 passed. `pytest --doctest-modules src`:
  69 passed, 1 skipped. DEV-003's scratch check gives the same results after the
  walk changes.
- Python call on DEV-002's stand-in folder, with a hand-made schema (a record
  holding a year, an array keyed by `number`, an array keyed by position and an
  array of verbatim strings) and four hand-made windows: two answers that share
  the parent record give one `return` with merged `items`. The same key from two
  answers is one item, with a `values_differ` issue naming the object, property
  and both values with windows and citations. Keys `"5"`, `" 5"` and `"5 "` are
  one item with ID `["return","items",{"number":"5"}]`. Items sort by earliest
  citation (`5`, `6`, `7`, `8`, `15`), not by answer order. Position-keyed items
  citing the same cell in two answers are one item; one citing two cells joins
  the items of both, transitively. An item with no citation and an unresolvable
  copy gets `{"$index":3}`, a `null` value and sorts last. A string in the place
  of a number, a missing required field and that `null` give `domain_invalid`
  issues with instance and schema pointers. Copies of a place with one text are
  `whole` with the text's plain version; quotes of part of a text are not.
  Citations carry pages. The answers are unchanged, and two runs give
  byte-identical output. No answers give `value` `None`.
- Coverage with the stand-in's own schema and windows: an `other_text` item
  given in both windows is one item with a `values_differ` issue on `kind`.
  Cited units are not listed; the table with one cited cell lists its other
  cells of that row, and rows with no printed text are skipped. Uncited units
  are `uncited` with path and window. With the first section's entry removed and
  the second left out, the report lists 24 `not_placed` and 7 `left_out` places
  with the entry's reason. `verbatim_retries` lists the projector and verifier
  answers sent back with `verbatim` failures only.
- Limitation: the stand-in has no list entries or boxes, so entries in coverage
  were checked only through the same rule as cells.

Correction for recovery frame 1
(`Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).`),
2026-12-07, working tree on `8b1fbe8` with only
`src/pydelity/projecting/validators.py` and this plan changed; tools from
`.venv/bin`:

- Change: `validate_value` no longer returns early for a `None` value. It walks
  `None` like any other value, so a root that needs an object gives one
  `domain_invalid` problem at pointer `""`. `merge_answers` already passed the
  `None` value to it, so no other code changed.
- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate scripts src tests`: 100.0%.
- `pytest -q -p no:randomly tests/pydelity/projecting`: 12 passed, including
  `test_a_window_that_fills_nothing_leaves_an_invalid_domain_on_the_review_list`.
- `pytest -q -n 8 -p no:randomly tests`: 506 passed, 4 failed. The 4 are in
  `verifying/test_verification.py`
  (`test_a_box_in_two_forms_both_judgments_record_is_listed_once_and_drawn`,
  `test_a_failed_check_is_sent_back_then_the_last_verdict_is_kept_for_review`,
  `test_the_verifier_judges_the_break_again_unseen_and_lists_each_difference[agrees]`
  and `[differs]`). Each fails only because the run's review list now has the
  root issue `domain_invalid: at the root, expected an object, got null` from
  the stand-in's null window answers, as the verification report expects. These
  tests are Tester's to update. `pytest --doctest-modules src`: 70 passed, 1
  skipped.
- Python call: `validate_value(None, ...)` gives `expected an object, got null`
  at `""` for `{"type": "object"}`, at schema path `/$defs/r` for a root `$ref`
  to an object, and nothing for `{"type": ["object", "null"]}`.
- Not rerun: `just lint`, `just test` and `just build`. The change touches one
  function body and its docstring and no packaging, and the suite above covers
  `just test`'s tests. The verification report's next action runs all three.

**Implementation Notes**

- `projecting/validators.py` now gives the walk's findings to the merge
  (`walk_answer`, with `AnswerWalk`, `ArrayItems`, `Cited` and `Problem`) and
  validates the merged value (`validate_value`): every `required` holds, no
  citation property is accepted, verbatim strings are strings and their `enum`
  is checked. A `None` value is validated too, so an empty `domain.json` with an
  object root gives a `domain_invalid` issue at the root. Each problem keeps the
  schema node that found it, which `domain_invalid` issues give as
  `schema_path`.
- Items keyed by fields merge only with items of equal key; items missing a key
  field merge only with other such items by shared places, so two records with
  different keys are never joined through a place they share. Items grouped by
  key keep the first item's key values, so key values that differ only in
  whitespace raise no conflict.
- An object's own places for position keys include those of its verbatim strings
  in its properties and in its arrays of strings.
- A copy is `whole` only when its place has exactly one printed text, since the
  plain version and translation come from that one text.
- A copy that resolves to `null` is not in `strings`.
- `merge_answers`, `coverage_sections` and `verbatim_retries` give the parts of
  `domain.json` and `domain_coverage.json`; DEV-005 writes the files around
  them.
- DEV-008 replaces how this step reads an answer (objects only at nodes typed
  `object`, arrays merged item by item only when their items are typed objects,
  `null` conflicting with a value) with the revised design's record, array and
  `null` rules.
- DEV-011 replaces the grouping of items by shared places, the conflict on lists
  of other values and the `$index`-only fallback key with the revised design's
  identifying places, combined lists, fill and `$n`.

### DEV-005 — Projector and verifier requests, answer files and reuse

`Status`: `DONE` `Depends On`: `DEV-004` `Acceptance`:
`AC-001, AC-004, AC-005, AC-008, AC-015, AC-016, AC-017, AC-020, AC-021, AC-026`

**Goal**

The step module: plan the windows, send projector requests concurrently with
check retries, run the verifier when on, save and reuse answers by fingerprint,
merge, and write `domain.json` and `domain_coverage.json`.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/prompts.py` (second part): projector and
  verifier instructions, window lines with `place` references, and request text
  starting `Projection window <window id>.`.
- `CREATE` `src/pydelity/projecting/agents.py`,
  `src/pydelity/projecting/llm.py`: the `projector` and `verifier` agents with
  `WindowAnswer` as output type and the checks as the output validator, as in
  `proposing/`.
- `CREATE` `src/pydelity/projecting/projection.py`: `plan_projection`,
  `make_projection`, `ProjectionPlan`, `ProjectionResult`; the folder
  `projection/` with `window-<16 hex>.json` answer files, `sent_back` records,
  reuse of answers and outputs, `overwrite`, and atomic writes.

**Expected Outcome**

`plan_projection` on DEV-002's output folder lists windows, their fingerprints
and which ones need a request, with no request sent. Changing only a plain
version or translation keeps every fingerprint. `make_projection` sends only the
windows with no saved answer. Requests first run end to end through the pipeline
in DEV-006.

**Self-Check**

Lint, format, `ty` and `interrogate`; a Python call printing `plan_projection`'s
windows and reuse decisions on DEV-002's output folder, before and after editing
one plain version in its `document.json`.

Evidence (2026-12-07, working tree on `9d27875` with DEV-005 uncommitted; tools
from `.venv/bin`; `uv sync --locked` run so the new modules import from the
installed tree):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate scripts src tests`: 100.0%.
- `pytest -q -n 8 -p no:randomly`: 495 passed. `pytest --doctest-modules src`:
  69 passed, 1 skipped.
- Python call on a copy of DEV-002's stand-in folder, with a local PydanticAI
  `FunctionModel` standing in for the provider, so no request left the machine
  and nothing was spent:
  - `plan_projection` lists `section:u-p0000-001` (24 units) and
    `section:u-p0001-005` (7 units, context `u-p0000-001`), each with its
    fingerprint, no saved answer and a pending request. Every window shares one
    instructions string, ending with the answer form. The request text starts
    `Projection window section:u-p0001-005.`, then the target, the heading path,
    the context heading and the units, with `place` on rows and cells.
  - After editing one unit's plain version in `document.json`, both window
    fingerprints are unchanged and only `inputs.document_sha256` changes.
  - `make_projection` sent only projector requests. A first answer with a
    misquote and a place outside the window was sent back once and recorded in
    `sent_back` with its `places` and `verbatim` failures. An answer still
    failing `verbatim` at the last attempt was kept with its failure as a review
    issue. `domain.json` holds the merged value, records with
    `projection/window-<16 hex>.json`, strings with the edited plain version;
    `domain_coverage.json` lists 22 and 5 uncited places and the three
    `verbatim` retries.
  - A second run reused `domain.json` and made no request. With one answer file
    and `domain.json` removed, only that window was asked. With the verifier
    turned on, only two verifier requests were sent and `verified` became true.
    A further plain-version edit merged `domain.json` again with no request and
    the new plain version. `overwrite` emptied `projection/` and asked every
    window again.
- Not yet run: a real provider request, which comes with the pipeline in
  DEV-006.

**Implementation Notes**

- Each window's request is a `PromptPair`, as in the domain schema: the
  instructions end with the answer form and its citation property, so they are
  the same for every window and the provider caches them, and the window's text
  follows with a cache point. The instructions are built once per run and
  shared. The verifier's instructions hold the projector's, answer form
  included, and its text is the window's text, then `review_text` and a cache
  point.
- `projecting/agents.py` has its own verifier agent rather than assembly's,
  since it records each correction sent back in the answer file's `sent_back`.
- A projector answer holding `NaN` or an infinity is sent back, as the domain
  schema's proposer does, and is unusable on the last attempt. A verifier
  correction holding one fails `shape`, so it is not kept.
- `plan_projection` reads `document.json`'s bytes from the output folder for
  `inputs.document_sha256`, so the runner calls it after `document.json` is
  written.
- `ProjectionPlan.pending` lists the windows a request is planned for, for the
  estimate in DEV-006: a window with no saved answer, or with the verifier on, a
  saved answer no verifier reviewed.
- Verifier issues carry the window ID in `details` besides the answer file, kind
  and `ref`.

### DEV-006 — Pipeline, Python API and CLI

`Status`: `DONE` `Depends On`: `DEV-005` `Acceptance`:
`AC-018, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028, AC-029`

**Goal**

Make projection a step of every run: after the domain schema, with its pause,
`schema_only`, freshness rule, estimate, spend control, `run.json` record,
review list, `RunResult` fields, `load`, Python pair and CLI.

**Affected Area**

- `MODIFY` `src/pydelity/pipeline/runner.py`: step order, `_TITLES`, pause
  before projection, `schema_only`, skip when the notes do not match the
  document, estimate rules, the step model on the run's `SpendGuard`, `run.json`
  outputs and status, `_review`, `run_projection_step`, `load_run`, and the
  `missing_page_files` message.
- `MODIFY` `src/pydelity/pipeline/schemas.py`: `RunResult.domain` and
  `RunResult.domain_coverage`.
- `MODIFY` `src/pydelity/costs/budget.py`: `estimate_projection` and its
  constants.
- `MODIFY` `src/pydelity/api.py`, `src/pydelity/__init__.py`:
  `project`/`aproject`, `run`/`arun` through projection, exports
  `ProjectionError`, `DomainFile` and `DomainCoverageFile`.
- `MODIFY` `src/pydelity/cli.py`: `--schema-only`/`-so`, the summary line and
  `ProjectionError` handling.
- `MODIFY` `src/pydelity/projecting/projection.py`: `window_request_sizes` and
  `window_request_sizes_before_notes`, which size the estimate's requests, with
  their constants, as the other steps' modules size theirs.
- `MODIFY` `src/pydelity/providers/factory.py`: `build_model` takes
  `ProjectionConfig`.
- `MODIFY` `src/pydelity/errors.py`: `ExitCode.FAILED` names projection errors.

**Expected Outcome**

A default run goes on through projection and writes `domain.json` and
`domain_coverage.json`; `--schema-only` ends after the domain schema; with
`pause` on, a run that writes new notes stops before projection; a rerun with
unchanged inputs makes no projection request; the estimate has a projection line
only when projection runs with no pause before it.

**Self-Check**

Lint, format, `ty` and `interrogate`; the existing test suite
(`uv run pytest -q -p no:randomly`) with its failures recorded, since existing
tests that expect a run to end at the domain schema, and the stand-in, which has
no projection route yet, are Tester's to update; a stand-in run with
`--schema-only`; and, only with the user's go-ahead, one real run on Anthropic
of `irs_form_1040a_1965_scan.pdf` with its estimate and spend recorded.

Evidence (2026-12-07, working tree on `134dff3` with DEV-006 uncommitted; tools
from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate src`: 100.0%. `pytest --doctest-modules src`: 69 passed, 1
  skipped.
- `pytest -q -n 8 -p no:randomly`: 325 passed, 170 failed, all for the Tester as
  this step expected. 152 fail with `ProjectionError` because the stand-in
  answers a projection request with its survey answer (it has no projection
  route). 18 assert the step list, the estimate lines or the mock provider's
  message as they were before projection: `projection` now follows `schema` in
  `run.json` and the estimate (in `test_budget`, `test_cli`, `test_extraction`,
  `test_assembly`, `test_translation`, `test_verification`, `test_reruns`).
- Stand-in run, no spend: `python -m tests.fixtures.mock_providers` with the
  form's canned answers, then
  `pydelity tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf -d <folder> --schema-only --no-pause --yes`:
  completed after `schema`, with no projection step in `run.json` and no
  projection line in the estimate.
- A scratch copy of the stand-in with a projection route (each window's answer
  copies its first two units into `other_text`; the verifier passes), no spend:
  - On a copy of that folder, a default run (pause on) reused the notes, made
    projection's own estimate
    (`Projection cost estimate: about $0.20, up to 6 requests`), sent 4
    projector requests (one window sent back twice for a `verbatim` copy of a
    unit with six texts, then kept with the issue) and completed with
    `projection completed (2 windows, 2 asked, 0 reused; 5 objects; 27 uncited places; 1 issue)`.
    `run.json` lists `projection/`, `domain.json` and `domain_coverage.json`,
    and the review list has the projection issue after the domain schema's.
    `cost.jsonl` records agent `projector`, target the window ID and no page for
    each request.
  - A rerun made no projection request; the step is `reused`.
  - With the notes and `schema/` removed and pause on, the estimate had only the
    domain schema, and the run paused after it:
    `Paused after the domain schema wrote a new proposal. Check schema_proposed.json, schema_notes.json and report.html, then run pydelity again to fill the domain schema`,
    with projection `skipped`. The next run went on to projection.
  - A fresh folder with `--no-pause` had a projection line in the first estimate
    and completed through projection. `--pages 1 --no-pause` on a fresh folder
    warned that page-break verification, assembly, the domain schema and
    projection need every page, and skipped all four.
  - `-t fr --no-pause` after `--schema-only`: translation's estimate covered
    projection (planned from the saved notes) and the run completed. `-t fr`
    with pause on paused after translation with the domain schema and projection
    skipped; the next run reused translation and the notes and merged
    `domain.json` again with no request, since window fingerprints leave
    translations out.
  - Python: `project(..., schema_only=True)` filled the schema anyway, returned
    a `DomainFile` and left `run.json` alone. `load` returned the domain and
    coverage report, and neither once the report named another domain or
    `document.json`'s bytes changed. `estimate` had a projection line when it
    would run, none with `schema_only`, `document_only`, or pause on with notes
    still to make, and priced the verifier only with it on (12 requests).
- Not yet run: the real Anthropic run, which waits for the user's go-ahead.

**Implementation Notes**

- The design keeps these modules in one step so the package stays buildable.
- Pause before projection: with `pause` on, the run stops after the domain
  schema when it asked for a proposal or a mapping (`_Run.schema_asked`); a
  verifier review alone does not stop it.
- Projection in earlier steps' estimates follows the domain schema's rule. With
  `pause` off it is always counted. With `pause` on, an estimate made before
  `document.json` exists (assembly's) leaves projection out, since the domain
  schema's estimate there counts a new proposal or mapping, which would stop the
  run before projection. Translation's and the domain schema's own estimates
  know from the domain schema's plan. So with `pause` on, a run whose assembly
  asks only for plain versions or reviews and whose domain schema then reuses
  its notes reaches projection without a projection line in the estimate; its
  requests are still held to `max_cost`.
- Projection's estimate comes from its plan when the domain schema would reuse
  its notes. Before the notes exist, the reading flow's printed characters (the
  text layer's before `document.json`) are split into windows of about 4,000
  characters, each window's text counted at 4 characters a printed one (the
  scanned form gives 3.8), and the answer form is the user's schema's or 8,000
  characters. Output is the window's printed characters at 2 a token plus 4,000
  tokens. None of these is measured on a real run yet.
- `load` returns `domain` and `domain_coverage` together or not at all.
- `ProjectionError` exits with `ExitCode.FAILED`, as `SchemaError` does.
- The scratch stand-in with a projection route lives outside the repository; the
  Tester owns the fixture's projection route (`AC-033`).

### DEV-007 — Projection section in report.html

`Status`: `DONE` `Depends On`: `DEV-006` `Acceptance`: `AC-030`

**Goal**

Show projection in `report.html` after the domain schema: windows, objects, the
coverage report (uncited places by section with reasons, verbatim retries,
conflicts), and projection's review issues under it.

**Affected Area**

- `MODIFY` `src/pydelity/report/html.py`: a projection section and issue
  placement for `step="projection"`.
- `MODIFY` `src/pydelity/pipeline/runner.py`: the report gets the run's domain
  and coverage report.

**Expected Outcome**

The `report.html` of a run that reached projection has the projection section; a
run that ended before projection has none.

**Self-Check**

Lint, format, `ty` and `interrogate`; the existing report tests
(`uv run pytest tests/pydelity/report -q`); and opening `report.html` of
DEV-006's run.

Evidence (2026-12-07, working tree on `928ebac` with DEV-007 uncommitted; tools
from `.venv/bin` unless named):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate src`: 100.0%. McCabe (`C901`) on `report/html.py` and
  `pipeline/runner.py`: passed.
- `pytest tests/pydelity/report -q -p no:randomly`: 7 passed, 6 failed, each
  with `ProjectionError` because the stand-in has no projection route (the same
  cause as DEV-006's 152). `pytest --doctest-modules src/pydelity/report`: 8
  passed.
- Stand-in output folder from DEV-006 (projection completed, 2 windows, 5
  objects, 27 uncited places, 2 verbatim retries, 1 `verbatim` issue), rerun
  with the scratch projection stand-in and `--yes`: every step reused and
  `report.html` rewritten. Opened in the browser pane:
  - "Projection" follows "Domain schema" with the counts (`Uncited places` reads
    `27 sent in a window and not cited`; `Verifier` reads `no verifier ran`),
    the filled domain as JSON, the windows table (`section:u-p0000-001` passed,
    `section:u-p0001-005` `failed: verbatim`, each with its answer file), the
    objects table (pointer, schema node, cited places linked to unit cards,
    pages), one uncited-places table per section captioned with its heading
    path, and "Answers sent back for a verbatim string" with both retries. No
    conflicts table, since the run had none.
  - Review issues has a "Projection" table, headed
    `Check | Window, value or place | Issue`, whose `verbatim` row shows the
    window, `/other_text/1/text` and a link to `u-p0001-006`.
- Rendered directly: the conflicts table with a made-up conflict (kept value
  first, then `not kept`, values as escaped JSON, cited places linked), and the
  issue placement for a verifier issue whose `ref` is a pointer
  (`... in its answer`), a place (linked), or `""` (the root), a `values_differ`
  issue (pointer only), and an issue with no details (`-`).
- Not run end to end: a report for a run that ends before projection. By the
  code, only the projection step sets the run's domain, so with `--schema-only`
  or a document-only run `ReportInputs.domain` stays `None` and the section is
  left out.

**Implementation Notes**

- Uncited places are grouped by section, one table each, since a heading path
  repeated on every row was hard to read.
- A verifier issue's `ref` is shown as a pointer into the window's answer when
  it is `""` or starts with `/`, and otherwise as a place.

### DEV-008 — Walk every schema node and `anyOf` choice

`Status`: `DONE` `Depends On`: `DEV-007` `Acceptance`:
`AC-002, AC-003, AC-004, AC-005, AC-010, AC-011, AC-013, AC-015, AC-016, AC-017`

**Goal**

Apply the revised design's object node rule, **Walking an answer**, and the
merge's record, array and `null` rules, so that untyped object nodes, nullable
records, records of several kinds, open `anyOf` choices and unknown keyword
values work in the answer form, the checks, the merge and the validation of
`domain.json`. Findings, in the implementation review:

- `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-001`
- `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-002`
- `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-003`
- `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-004`
- `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-005`

**Affected Area**

- `MODIFY` `src/pydelity/projecting/prompts.py`: `object_node`, a node whose
  `type` includes `object` or that has no `type` and has `properties`,
  `required` or `additionalProperties`; the answer form gives every such node
  the citation property. Module docstring.
- `MODIFY` `src/pydelity/projecting/validators.py`: one walk of a value with all
  its nodes: the node it sits at, each `$ref` chain, and the chosen choices of
  each `anyOf`. Every choice that fits alone is chosen. When none fits, the
  closest choice that admits the value's JSON type is chosen and its problems
  are reported where found, or one "fits none" problem is reported when no
  choice admits it. A property is walked with every node that names it, and an
  item with every node's `items`. Every JSON object is a record unless a chosen
  node is a verbatim string node, where it is a copy or quote; a malformed one
  is recorded so the merge gives `null`. A record's schema node is its innermost
  object node, or none. An array's keys come from the first `x-key`. The target
  counts chosen choices. Unknown type names and other keyword values outside the
  subset are ignored, so nothing raises. A choice's trial walk is reused for the
  same location, choice, target and array, and a choice that leads back to
  itself at one location adds nothing. `ArrayItems.objects` goes, since the
  merge now asks whether items are records. `run_projection_checks` and
  `validate_value` read this walk. Module docstring.
- `MODIFY` `src/pydelity/projecting/merging.py`: read every record as an object,
  wherever it sits; a malformed copy or quote and a copy of a missing place give
  `null`; arrays at one location, and the items of one array, merge item by item
  when either holds a record; `null` gives way to another value with no
  conflict. Module docstring.
- `MODIFY` `src/pydelity/projecting/schemas.py`: `DomainObject.schema_path` is
  `str | None`.
- `MODIFY` `src/pydelity/report/html.py`: the objects table shows `-` for an
  object with no schema node.

**Expected Outcome**

On the review's failure cases, rebuilt as scratch scripts: a nullable record
with an `enum` miss gives resolved text, its objects and strings, and one
problem at `/school/level`; a later window's item of an array of `anyOf` records
is kept; an untyped object node and untyped choices take citations and resolve
their copies, and a passing answer exists for each; a property of a second open
choice is checked by `places` and resolved; an unknown type name gives no
`KeyError`. `value` holds no citation property and no copy or quote form for any
schema the subset allows; a `null` filled by a later window keeps the filled
value with no conflict. Existing schemas give the same output as before, apart
from `null` giving way.

**Self-Check**

From the repository root, tools from `.venv/bin`: `ruff check src`,
`ruff format --check src`, `ty check`, `interrogate src`;
`pytest -q -n 8 -p no:randomly tests` and `pytest --doctest-modules src`, with
any failure that only reflects the revised design recorded for Tester; the
review's reproducers, rebuilt in the scratchpad from the findings' failure
cases, run before and after the change; and a stand-in run of
`tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` (`--no-pause --yes`, no
spend) to see that projection still completes.

Evidence (2026-12-08, working tree on `4b422ec` with DEV-008 and this plan
uncommitted; tools from `.venv/bin`, which the strict editable install links to
`src`):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate src`: 100.0%. McCabe (`C901`) passed with the rest of `ruff`.
- `pytest -q -n 8 -p no:randomly tests`: 510 passed, none failing.
  `pytest --doctest-modules src`: 72 passed, 1 skipped.
- The review's 14 reproducer scripts, copied to the session scratchpad and run
  before and after the change (`python <script>`, no request sent):
  - Nullable record (`school` is `anyOf` of a `$ref` and `null`) with
    `"level": "Primary"`: before, `value` held `$cites` and `{"copy": ...}`
    under `/school` with one misleading issue at `/school`; after, resolved
    text, objects `/school` and both classes, three strings, and one
    `domain_invalid` at `/school/level` (`"Primary" is not one of ...`). With
    `level` left out, the issue is `the object has no "level"` at `/school`.
    With two windows, window B's new class is kept and the only conflict is at
    `/school/level`.
  - Array of `anyOf` records (paragraph or note): window B's `Second paragraph.`
    is now a third item citing `u3`, with no conflict.
  - Untyped choices under a position-keyed array: the answer form gives each
    choice `$cites` in `properties` and `required`, and the answer with
    citations passes all four checks (before: `shape` failed whatever the
    answer).
  - Untyped `school` with `properties`: the answer form gives it `$cites`, the
    copy resolves to `Hill Primary School` with a string record and no issue,
    and an answer without `school`'s own citations now fails `citations`.
  - Open choices `phone` and `email`: a copy of the missing place `u-9` under
    the second choice fails `places` and gives `null`; a copy of `u-2` resolves
    to `office@example.org`.
  - Unknown type name `"date"`: every check passes and `validate_value` gives no
    problem, with no `KeyError`.
  - A `null` that a later window fills keeps the filled value with no conflict
    (`grades` and `teacher`).
  - The other seven scripts (baseline, nested keys, coverage, `anyOf` variants,
    `$cites` collision, comparison form, target rule) give the same output as
    before.
- Extra scratch cases: a window path at an `anyOf` choice enforces that choice's
  `required`; `additionalProperties: {}`, `required: "x"`, `items: []`,
  `x-key: 5`, `anyOf: {...}` and `enum: "x"` are ignored with no error; a
  malformed copy gives `null` and a `shape` failure; a record no node describes
  gets `schema_path` `null` and needs citations at the target; a choice that
  leads back to its own holder does not loop.
- Timing on recursive `anyOf` trees of two record kinds: a binary tree of depth
  10 (4,094 records and copies) walks in 0.67 s, a chain of depth 120 in 0.32 s,
  growing with size times depth.
- Stand-in run, no spend: a scratch script ran `irs_form_1040a_1965_scan.pdf`
  through every step with `pause=False` against `MockProviders` with every
  fixture answer, the projection answers included. Projection completed with 14
  objects, 26 strings, no `$cites` or copy form in `value`, one `domain_invalid`
  at the root and 18 uncited places. The same run with this step's source
  changes stashed gives the same `value`, `objects`, `strings`, `issues` and
  coverage sections; only `document_sha256`, `fingerprint` and `projected_at`
  differ, since `document.json` is rewritten.
- Not run: `just lint` (regenerates the reference pages, which are
  Documenter's), `just build` (no packaging change) and a real provider run. The
  suite above covers `just test`'s tests.
- Limitation: generated reference pages built from `DomainObject`, whose
  `schema_path` may now be `null`, are stale until Documenter regenerates them.

**Implementation Notes**

- Each value is walked once with all its nodes together, so a property named by
  two chosen choices is read one way. Choosing a choice needs a walk of the
  value with that choice alone. These trial walks are cached by location,
  choice, target and array, which keeps nested `anyOf` from multiplying work.
- A choice already being applied at one location fits and adds nothing when it
  comes up again there, so a schema such as `a: anyOf [$ref a, string]` accepts
  any value instead of looping.
- A type mismatch no longer stops the walk. Every JSON object is still read as a
  record, so its copies resolve and its citation property is removed, and the
  mismatch is a `shape` problem or a `domain_invalid` issue.
- Where one of a value's nodes is a verbatim string node, every node's `string`
  type means the copy or quote form and every `enum` is left to the validation
  of `domain.json`.
- A missing key field above the target, and a malformed citation property, name
  the record's schema node, else its first node, else the root.
- `_combine` in `merging.py` returns the value to keep, so `null` can give way
  to a later value at a property, an array item or the root.

### DEV-009 — Windows by record, unit nodes and keyed-record context

`Status`: `DONE` `Depends On`: `DEV-008` `Acceptance`: `AC-001, AC-016`

**Goal**

Send one record's content in one window, tell the model where each unit's
content goes, and give it the keys of the records around content that sits
outside them (design **Placement and windows** and **Requests**). Finding:
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005`.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/places.py`: each placed unit's window entry
  (among the entries that place units of its section, the one with the shortest
  path that holds the unit's own entry's path; ties go to the section's own
  entry, then to the entry whose first unit comes first); per-unit nodes on
  `Window`; the keyed-record context (for each `/items` prefix of the window's
  node with no window unit in a section placed there, the nearest such section's
  heading unit before the window and after it). Module docstring.
- `MODIFY` `src/pydelity/projecting/prompts.py`: `node` on each unit line whose
  node differs from the window's; the instruction sentences the design adds (a
  line's `node`, the records around the window in context, leaving out fields
  the window does not give except an item's key fields, quotes and list
  markers). `PROMPT_VERSION` stays 1.
- `MODIFY` `src/pydelity/projecting/projection.py`: the window fingerprint
  covers unit nodes through the window text it hashes.

**Expected Outcome**

`plan_projection` on a stand-in output folder whose notes split a record over
part entries gives one window for the record's units, with `node` on each part
unit's line. Part entries of one section at one path share a window. A window
inside an array's items whose units sit in no record of that array has the
nearest records' headings as context. Windows with nothing joined keep their
units. Answers are not yet checked or merged by the new rules (DEV-010,
DEV-011), so a run shows the change only in the requests and window IDs.

**Self-Check**

From the repository root, tools from `.venv/bin`: `ruff check src`,
`ruff format --check src`, `ty check`, `interrogate src`;
`pytest -q -n 8 -p no:randomly tests` and `pytest --doctest-modules src`, with
failures that only reflect the revised design recorded for Tester; a Python call
on a stand-in output folder of
`tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` with edited notes (no spend)
that prints each window's units, unit nodes and context, and one joined window's
request text.

Evidence (2026-12-08, working tree on `ad963f1`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check` and `interrogate src`
  (100%) pass. `pytest --doctest-modules src`: 77 passed, 1 skipped.
- `pytest -q -n 8 -p no:randomly tests`: 515 passed, 1 failed. For Tester, the
  failure only reflects the revised design:
  `tests/pydelity/projecting/test_projection.py::test_each_unit_goes_to_its_most_specific_entry_and_the_report_says_why_it_is_left`
  expects a window `part:u-p0001-002` for a part entry at `/properties/grades`,
  the same path as its section's entry. Under the window entry rule, that part
  joins `section:u-p0000-002`, so the section's window now holds `u-p0000-002`,
  `u-p0000-003` and `u-p0001-002`, and there is no `part:u-p0001-002` window.
- Scratch script (no spend): a stand-in run of
  `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` on
  `anthropic:claude-opus-5-5`, then `plan_projection` with its notes given five
  part entries (the section `u-p0000-001` places `/properties/lines/items`, the
  section `u-p0001-005` places `/properties/dependents/items`):
  - `u-p0000-012` and `u-p0000-018` at
    `/properties/lines/items/properties/prompt` join `section:u-p0000-001` (23
    units). Its `nodes` give both that path, and their request lines carry
    `"node": "/properties/lines/items/properties/prompt"`.
  - `u-p0000-002` at `/properties/dependents/items/properties/name` sits in no
    dependents record. Its window `part:u-p0000-002` has context `u-p0000-001`
    (the heading above it) and `u-p0001-005`, the nearest dependents record
    after it, and its request gives both heading lines.
  - `u-p0001-010` and `u-p0001-011`, both at `/properties/other_text/items` in
    section `u-p0001-005`, share the window `part:u-p0001-010`.
  - `section:u-p0001-005` keeps its other units (`u-p0001-005` to
    `u-p0001-009`), with context `u-p0000-001` only, since its units sit in a
    dependents record.
  - Without the two prompt part entries, `section:u-p0000-001` has the same
    units and another fingerprint, so the fingerprint covers unit nodes through
    the window text.
- Limitation: answers are not yet checked or merged by the new rules (DEV-010,
  DEV-011).

**Implementation Notes**

- The candidates for a unit's window entry are the entries that place units of
  its section, and the section's own entry, or `before_first_heading`, when its
  path names a schema node. A section entry that leaves its content out never
  gathers a window.
- A window's units are in the window entry's group in reading order, across
  sections when a part entry for a box spans them.
- The keyed-record context counts a window's unit as inside a record when any
  section it sits under, its own included, is placed at those items.
- The context line in the request now reads
  `The window's context, the headings above its units and those of the records around it, one per line:`.
- Replaced in part by DEV-020: page furniture is sent and given as context, and
  the keyed-record headings reach arrays through `$ref` and, for arrays told
  apart by key fields, every window.

### DEV-010 — Answer checks: `required` left to the merge, markers in quotes

`Status`: `DONE` `Depends On`: `DEV-009` `Acceptance`: `AC-002, AC-005, AC-015`

**Goal**

Let a window leave out what it does not hold, and let a quote keep, leave out or
be a list marker or leading number (design **Checks**). Findings:
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-002`,
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005`.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/places.py`: a place's printed lines, each
  list entry's line starting with its recorded `marker` and a space.
- `MODIFY` `src/pydelity/projecting/validators.py`: `shape` no longer enforces
  `required` on answers, but every item of an array told apart by key fields
  gives those fields above, at or below the target; `verbatim` passes a quote
  whose whitespace-free form is in the whitespace-free form of its cited printed
  lines, or whose non-empty comparison form is in their comparison form, with
  "holds no text" tested on the whitespace-free form; its message shows the
  cited lines. `validate_value` keeps `required` for `domain.json`. Module
  docstring.

**Expected Outcome**

On hand-written answers: a quote `•` from an entry whose marker is `•`, a quote
`3.1` from a heading `3.1 GRADE R`, and a quote with and without its entry's
marker all pass `verbatim`, and a misquote fails with the cited lines in its
message. An answer that leaves out a required array passes `shape`, and a keyed
item missing its key field fails it above, at and below the target.

**Self-Check**

Lint, format, `ty` and `interrogate` as in DEV-009; the suite with failures
recorded for Tester; a Python call on hand-written answers for each case above.

Evidence (2026-12-08, working tree on `5a62e5a`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check` and `interrogate src`
  (100%) pass. `pytest --doctest-modules src`: 78 passed, 1 skipped.
- `pytest -q -n 8 -p no:randomly tests`: 515 passed, 1 failed, the same failure
  DEV-009 records for Tester. No other test changed result.
- Scratch script (no spend): `run_projection_checks` on hand-written answers,
  with places built by hand (a list unit `u1` with entries `• Mathematics` and
  `(a) Reading`, a heading `u2` printing `3.1 GRADE R`) and a schema whose
  `grades` items are keyed by `name` and hold `subjects` keyed by `title`:
  - The quotes `•`, `• Mathematics` and `Mathematics` from `u1.0`, `(a) Reading`
    from `u1`, `Reading` from `u1.1`, and `3.1` from `u2` pass every check.
  - The quote `Maths` fails `verbatim` with
    `the quote "Maths" is not word for word in the printed lines of its places, ["• Mathematics"]. ...`,
    and a quote of two spaces fails with
    `the quote "  " holds no text once whitespace is left out`.
  - A root answer leaving out the required array `grades`, and a grade window's
    grade with its `name` and no `subjects` or `tips`, pass `shape`.
  - A grade without `name` fails `shape` at the target (window
    `/properties/grades/items`) and above it (window
    `/properties/grades/items/properties/subjects`). A subject without `title`
    fails below the target. Each reads `the object has no "<field>"`.
  - `validate_value` on `{"grades": [{"name": "3.1 GRADE R"}]}` still lists the
    missing `subjects`, `tips` and `title`.
- Limitation: the merge does not yet fill what answers leave out (DEV-011), so a
  run can now list more `domain_invalid` issues until then.

**Implementation Notes**

- `Place.lines` holds the printed lines. Rows, cells and units with no list
  entries have lines equal to their texts. A copy still gives the place's text,
  without the marker.
- A quote's message shows the cited printed lines as a JSON list.
- The key-field message is the one `shape` gave before for a missing required
  property.
- Replaced in part by DEV-021: `shape` also holds the way down above the
  window's node and the required values of records only the window gives.

### DEV-011 — Merge: identifying places, combined lists, the fill and `window_uncited`

`Status`: `DONE` `Depends On`: `DEV-010` `Acceptance`:
`AC-002, AC-003, AC-009, AC-010, AC-011, AC-012, AC-013, AC-016`

**Goal**

Keep apart the items the model gave apart, combine lists from several windows,
give required properties nothing filled their empty value, and list answers that
cite none of their window's units (design **Merge** and **Checks**). Findings:
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-001`,
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-003`,
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-004`,
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005`.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/merging.py`: each value remembers its
  windows; two arrays at one location merge item by item when either holds a
  record, else are combined (kept items, then each new item that equals none,
  `[]` adding nothing, no conflict); items told apart by places by their
  identifying places, items of one answer never merged, the group rule; the fill
  of required properties after the merge (`null`, `[]`, or an empty object by
  the same rule, the first that validates; empty objects in `objects` with no
  citations); key paths with the earliest identifying place, else the earliest
  own place, and `$n` on equal key objects. Module docstring.
- `MODIFY` `src/pydelity/projecting/projection.py`: a `window_uncited` issue for
  each kept answer that cites none of its window's units, `null` answers
  included.
- `MODIFY` `src/pydelity/review.py`: `window_uncited` in `ProjectionIssueName`.
- `MODIFY` `src/pydelity/projecting/schemas.py` and
  `src/pydelity/report/html.py` only as the new issue and keys need them.

**Expected Outcome**

Scratch cases from the final review: three rows of one answer that share a label
place stay three items, each identified by its own row; several list items
citing one cell stay apart with `$n` IDs; the same item from two answers is one;
a required root array no unit is placed in is `[]` and a required object nothing
fills is an empty object, with no `domain_invalid` issue; a later window's list
after an earlier `[]`, and parts of one list from three windows, are combined in
reading order with no `values_differ` issue; a `null` answer gives a
`window_uncited` issue. The same answers give byte-identical output twice.

**Self-Check**

Lint, format, `ty` and `interrogate`; the suite with failures recorded for
Tester; the review's scratch reproducers and the cases above as Python calls;
and a stand-in run of `irs_form_1040a_1965_scan.pdf` through projection
(`pause=False`, no spend).

Evidence (2026-12-08, working tree on `a03e9f2`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check` and `interrogate src`
  (100%) pass. `pytest --doctest-modules src`: 80 passed, 1 skipped.
- `pytest -q -n 8 -p no:randomly tests`: 507 passed, 9 failed. For Tester, each
  failure only reflects the revised design:
  - `tests/pydelity/projecting/test_projection.py::test_each_unit_goes_to_its_most_specific_entry_and_the_report_says_why_it_is_left`:
    as DEV-009 records.
  - `tests/pydelity/projecting/test_projection.py::test_a_window_that_fills_nothing_leaves_an_invalid_domain_on_the_review_list`:
    expects `value` `None`. The root's empty value is now `{"grades": []}`.
  - `tests/pydelity/projecting/test_projection.py::test_items_keyed_by_position_are_told_apart_by_the_places_they_cite`:
    `value` now also holds the required `grades` as `[]`.
  - `tests/pydelity/projecting/test_projection.py::test_a_kept_proposal_with_an_unknown_type_name_is_filled_without_an_error`
    and
    `tests/pydelity/projecting/test_projection.py::test_a_nullable_record_with_a_wrong_value_is_resolved_and_listed_where_it_fails`:
    the second window's stand-in answer is `null`, so a `window_uncited` issue
    is listed (the second test reads `details["pointer"]`, which this issue does
    not have).
  - `tests/pydelity/pipeline/test_runner.py::test_run_json_records_each_step_its_pages_cost_and_review_issues`,
    `tests/pydelity/report/test_html.py::test_report_shows_projection_s_domain_coverage_and_review_issues`,
    `tests/pydelity/test_cli.py::test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment`
    and
    `tests/pydelity/verifying/test_verification.py::test_a_box_in_two_forms_both_judgments_record_is_listed_once_and_drawn`:
    each expected one `domain_invalid` for the IRS form's required root
    `other_text`, which the fill now gives as `[]`. Each run now lists one
    `window_uncited` for `section:u-p0001-005`, whose stand-in answer is
    `{"dependents": []}`.
- Scratch script (no spend): `merge_answers` on eight hand-written window
  answers, with places built by hand (a label `u1`, table rows `u2/r1` to
  `u2/r3`, one cell `u3/r0/c0` holding three questions, paragraphs `u4` to `u6`)
  and a schema that requires `rows` and `questions` (keyed by position),
  `paragraphs` (strings), `meta` (an object requiring `tags` and `note`) and
  `other_text`:
  - Three rows of one answer that each cite `u1` and their own row stay three
    items. A later answer giving row 2 alone joins it, so `rows` holds 3 items.
  - Three questions that cite only `u3/r0/c0` stay apart, with IDs
    `["questions",{"$n":1,"$place":"u3/r0/c0"}]` to `"$n":3`.
  - `paragraphs` from four windows (`[]`, then paragraph 5, then 4, then 6 and 4
    again) is `["Paragraph 4", "Paragraph 5", "Paragraph 6"]`.
  - `meta` is `{"tags": [], "note": null}`, listed in `objects` with no
    citations, and `other_text` is `[]`.
  - The merge lists no issue: no `values_differ` and no `domain_invalid`.
    Merging the same answers twice gives byte-identical value, objects, strings
    and issues, and every object ID is unique.
  - `window_uncited` is listed for the `[]` answer and the `null` answer, and
    for no other.
- Stand-in run of `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` on
  `anthropic:claude-opus-5-5` (`pause=False`, no spend): `domain.json` holds 13
  `lines`, `dependents` `[]` and `other_text` `[]`, 14 objects with unique IDs,
  and one issue, `window_uncited` for `section:u-p0001-005`. The run before this
  step listed a `domain_invalid` for the missing `other_text`.

**Implementation Notes**

- `empty_values` in `projecting/validators.py` finds each missing required
  property through the same walk as `validate_value`, and gives the merge the
  schema node of each empty object, so `objects` names it.
- Replaced in part by DEV-022: the places that can identify an item are the
  window entry's units at or below the target, and context headings too above
  it; page furniture never.
- Within one answer, records with equal key fields merge when the answer is
  read. Records told apart by places are grouped only as each later answer is
  combined, in one pass over the kept items and then the given ones.
- A merged item's identifying places are its items'. So when a later answer
  gives one row alone, that row's shared label is identifying in that answer,
  and the merged row's ID can name the label (in the scratch case,
  `["rows",{"$place":"u1"}]`). IDs stay unique through `"$n"`.
- An empty value the fill adds has no window and never conflicts.
- A place inside one of the window's units (an entry, row or cell) counts as
  citing that unit for `window_uncited`.

**Correction (recovery frame 2,
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-006`)**

- `MODIFY` `src/pydelity/projecting/validators.py`: `validate_value` returns the
  whole walk (`AnswerWalk`), so its `cited` gives each object's schema node from
  a walk where `required` counts; a doctest shows an object under an `anyOf`
  that lacks the first choice's required field taking the second choice. Its
  second docstring paragraph, which `scripts/generate_reference_docs.py` reads,
  is unchanged. `EmptyValue.objects` is gone, `_empty_value` returns the value
  alone in a tuple, and `_validated` returns a `bool`. Module docstring.
- `MODIFY` `src/pydelity/projecting/merging.py`: `_emit` records each object
  with its JSON Pointer and key path, and `_domain_objects` builds `objects`
  after `validate_value` walks the filled, sorted value, taking `schema_path`
  from that walk. The same walk gives the `domain_invalid` problems.
  `_Object.schema_path` and `_from_json`'s pointer map are gone. Module
  docstring.

Evidence (2026-12-09, working tree on `637c8df`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check` and `interrogate src`
  (100%) pass. `pytest --doctest-modules src -q -p no:randomly`: 85 passed, 1
  skipped.
- `pytest --numprocesses auto -q -p no:randomly tests`: 529 passed.
- The review's repros, rerun from
  `/private/tmp/claude-501/s/800780108514/scratchpad/proj/`: `p2b_blocks.py` now
  gives `/blocks/0 /$defs/heading` and `/blocks/1 /$defs/paragraph` (HEAD gave
  `/$defs/heading` for both); `p2_union.py` gives `/$defs/lesson` and
  `/$defs/activity` (HEAD gave `/$defs/lesson` for both). Values and issues are
  unchanged. `fuzz2.py`: `done, problems: 0`. `p3_fill.py`: the same fill as
  before, with `meta` at `/properties/grades/items/properties/meta`.
- Scratch cases
  (`/private/tmp/claude-501/s/244150010750/scratchpad/f006_cases.py`, no spend):
  a heading that leaves out its `level` is labeled `/$defs/paragraph`, since
  only the paragraph's `required` holds, and no issue is listed.
- `x-key` check asked for by the finding: the array keys the merge groups by
  come from the walk of each answer, before any fill, by the design's rule (the
  first `x-key` among the array's nodes). A schema whose `blocks` are `anyOf`
  `lesson` (requires `title` and `level`, `steps` keyed by `name`) and
  `activity` (requires `title`, `steps` keyed by position), and an answer giving
  one activity with two steps both named `Step A` from `u3` and `u4`: the answer
  walk chooses both kinds, so `steps` takes the lesson's `name` key and the two
  steps merge into one item citing `u3` and `u4`. With the activity kind alone
  they stay two items, `{"$place":"u3"}` and `{"$place":"u4"}`. HEAD gives the
  same merge. The design leaves no other reading, so this goes to Architect
  (recovery frame 3).

**Correction (recovery frame 3, design `e18ec52`)**

- `MODIFY` `src/pydelity/projecting/validators.py`: `_array_node` (a `type` that
  includes `array`, or no `type` and `items`) and `_array_items`: an array's
  items are told apart by key fields only when every array node among its nodes
  gives the same `x-key` and it is a non-empty list of field names, else by
  places. `ArrayItems.positional` and `Cited.positional` become `by_places`,
  which the `citations` check reads, so every record of an array told apart by
  places must cite (before, only records of arrays with `"x-key": "position"`;
  the design's **Checks** has named every array told apart by places since
  `3550fcb`). `POSITION_KEY` is no longer imported. Module docstring.
- `MODIFY` `src/pydelity/projecting/merging.py`: `_merged_rule`: two arrays
  merged at one location keep key fields only when both hold records and give
  the same key fields; when one holds no record, the other's rule applies;
  otherwise the items, the kept ones included, are told apart by places from
  then on. `_combine` sets the kept array's rule before merging the items, so
  key paths use `$place`. Module docstring.

Evidence (2026-12-09, working tree on `e18ec52`: `merging.py` `209694eb7713`,
`validators.py` `acec01d1577a`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check` and `interrogate src`
  (100%) pass. `pytest --doctest-modules src -q -p no:randomly`: 87 passed, 1
  skipped (two new doctests, `_array_items` and `_array_node`).
- `pytest --numprocesses auto -q -p no:randomly tests`: 529 passed.
- Scratch cases
  (`/private/tmp/claude-501/s/746711948470/scratchpad/xkey_cases.py`, no spend),
  compared with HEAD's `src` (`git archive e18ec52`):
  1. Open `anyOf` kinds `lesson` (`steps` keyed by `name`) and `activity`
     (`steps` keyed by position); one answer's record fits both and gives two
     steps named `Step A` citing `u3` and `u4`: two items, `{"$place":"u3"}` and
     `{"$place":"u4"}` (HEAD: one item `{"name":"Step A"}` citing both).
  2. Closed kinds (`level` only in `lesson`, `minutes` only in `activity`), a
     lesson in each of two answers: `steps` stay keyed by `name`, `Step A`
     merges across answers (same as HEAD).
  3. A lesson, then an activity: `steps` are told apart by places from then on,
     so `Step A` (`u3`), `Step A` (`u4`) and `Step B` (`u5`) are three items
     with `$place` IDs (HEAD: `Step A` merged by `name`).
  4. A lesson, then an activity giving `steps: []`: keys stay, IDs
     `{"name":"Step A"}` (same as HEAD).
  5. `citations` on a grade record above the window (path
     `/$defs/grade/properties/terms`) that cites nothing: a failure when
     `grades` has no `x-key` (HEAD: none) or `"x-key": "position"` (same as
     HEAD), none for `"x-key": ["grade"]`. The script's output is byte-identical
     on a second run.
- The review's repros from
  `/private/tmp/claude-501/s/800780108514/scratchpad/proj/` give the same output
  as at DEV-011's `#F-006` correction: `p2b_blocks.py` `/$defs/heading` and
  `/$defs/paragraph`, `p2_union.py` all checks pass with `/$defs/lesson` and
  `/$defs/activity`, `p3_fill.py` the same fill, `fuzz2.py` `done, problems: 0`.
- Stand-in run of `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` on
  `anthropic:claude-opus-5-5` with Tester's `MockProviders` and fixture answers
  (`pause=False`, no spend,
  `/private/tmp/claude-501/s/746711948470/scratchpad/irs_run.py`):
  `domain.json`'s `value`, `objects`, `strings` and `issues` are identical to
  HEAD's (13 `lines` keyed by `number`, 14 unique IDs, one `window_uncited`).
- For Documenter: `scripts/generate_reference_docs.py` reads both module
  docstrings. Their paragraph layout is unchanged, so only the walk, check and
  merge wording on the reference page changes. The generator already fails at
  HEAD on `places.py`'s docstring (implementation review, `AC-031`), so the page
  was not built.
- For Tester: no test covers an array that `anyOf` kinds key differently, the
  switch to places when merged arrays' keys differ, or `citations` on records of
  an array with no `x-key` above the target.

### DEV-012 — Shared `PromptPair` for the outline, plain-version and translation requests

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-050`

**Goal**

Hand the messages of every request that has one system message and one user text
over as `PromptPair` (design **Prompt classes**).

**Affected Area**

- `MODIFY` `src/pydelity/assembling/prompts.py`: `outline_request` and
  `plain_request` return `PromptPair`; `OutlinePrompts` and `PlainPrompts` go.
- `MODIFY` `src/pydelity/translating/prompts.py`: `translation_request` returns
  `PromptPair`; `TranslationPrompts` goes.
- `MODIFY` callers in `src/pydelity/assembling/llm.py`,
  `src/pydelity/assembling/assembly.py`, `src/pydelity/translating/llm.py` and
  `src/pydelity/translating/translation.py`: `user_message` where they read
  `text`.

**Expected Outcome**

No `prompts.py` module defines a class of `PromptPair`'s shape. Each outline,
plain-version and translation request sends the same text, byte for byte, as
before.

**Self-Check**

Lint, format, `ty` and `interrogate`; the suite; a Python call that renders each
of the three requests for a stand-in output folder before the change (stashed)
and after, and compares them.

Evidence (2026-12-08, working tree on `3550fcb` with DEV-012 and DEV-013
uncommitted; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate src`: 100.0%.
- `pytest -q -n 8 -p no:randomly tests`: 516 passed.
  `pytest --doctest-modules src`: 72 passed, 1 skipped.
- A scratch script ran `irs_form_1040a_1965_scan.pdf` through every step on the
  stand-in (`MockProviders` with every fixture answer, no spend), on
  `anthropic:claude-opus-5-5` and then `openai:gpt-6.2-astra`, with `pause` off,
  `translate_to` `fr` and the verifiers of assembly, translation, the domain
  schema and projection on, and saved every model request's texts (upload IDs
  masked). Run before the change and after: 36 requests each time (outline 2,
  plain versions 4, translation 2, their verifiers 8, the other steps' 20), and
  the two sets are identical.
- `OutlinePrompts`, `PlainPrompts` and `TranslationPrompts` no longer exist; no
  `prompts.py` module defines a class with a system message and one user text
  other than `PromptPair`.
- Generated reference pages: `scripts/generate_reference_docs.py` gives the same
  pages with and without the changes to `src` (DEV-012 and DEV-013 together).

### DEV-013 — Detect a context-window rejection and cut a page range

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-043, AC-047, AC-048, AC-049`

**Goal**

Know when a provider rejects a request as too long, and cut a PDF of some of its
pages, which DEV-014 to DEV-016 build on (design **Too long for the context
window** and **Survey in page ranges**).

**Affected Area**

- `MODIFY` `src/pydelity/errors.py`: `ProviderError.context_window_exceeded`.
- `MODIFY` `src/pydelity/providers/ledger_model.py`: `_provider_error` sets it
  for PydanticAI's `ModelContextWindowExceededError`; a ledger context for a
  request that attaches a page range, so its hold and error messages count the
  range's own pages and name the source PDF and the range.
- `MODIFY` `src/pydelity/utils/pdf.py`: cut a page range to a temporary PDF on
  the `PdfWorker` (PyMuPDF).

**Expected Outcome**

A request that a local stand-in model rejects with a context-window error raises
`ProviderError` with `context_window_exceeded` true and records nothing in
`cost.jsonl`; any other rejection has it false. Pages 2 to 4 of a fixture PDF
cut to a 3-page PDF, and a hold for a request attaching it counts 3 pages.
Nothing catches the error yet, so no run changes until DEV-014.

**Self-Check**

Lint, format, `ty` and `interrogate`; the suite; a Python call through
`LedgerModel` with a local server that rejects requests with each provider's
context-window error, and one that cuts a range of
`tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`.

Evidence (2026-12-08, working tree on `3550fcb` with DEV-012 and DEV-013
uncommitted; tools from `.venv/bin`):

- Lint, format, `ty`, `interrogate`, the suite and the doctests: as in DEV-012.
- Scratch script with a local HTTP server that answers every request with HTTP
  400 (no spend), through `build_model` and real PydanticAI provider models on
  `anthropic:claude-opus-5-5` and `openai:gpt-6.2-astra`:
  - Anthropic's `invalid_request_error` with `prompt is too long: ...` and
    OpenAI's error with code `context_length_exceeded` raise `ProviderError`
    with `context_window_exceeded` true and status 400, for the whole PDF and
    for a range. Another 400 on each provider gives false. No `cost.jsonl` is
    written for any of them.
  - A request through `for_range` for page index 1 reads:
    `... The request was for survey, surveyor, page 2 (index 1). The request carried those pages of irs_form_1040a_1965_scan.pdf as a PDF of their own (1 page, 38,542 bytes).`
  - `cut_pages` on the `PdfWorker`: indexes 0 to 1 give a 2-page PDF, index 1
    alone a 1-page PDF labeled `page 2 (index 1)`, and indexes 1 to 2 raise
    `ValueError` naming the PDF and its 2 pages.
  - The hold for one request with a PDF part and no output tokens: $0.062276
    with the whole 2-page PDF, $0.03114 through `for_range` with the 1-page
    range. Its `cost.jsonl` target is `page 2 (index 1)`.
- Limitation: nothing catches the error yet, so no run changes until DEV-014.

**Implementation Notes**

- `ProviderError(context_window_exceeded=...)` defaults to false, since upload
  errors also build a `ProviderError` and are never about the context window.
- A range request's `LedgerContext` keeps the step's PDF in `pdf` and the range
  in `pdf_range`, so messages name the source PDF and holds count the range's
  pages. `for_range` sets the target to the range's label, such as
  `pages 3 to 5 (indexes 2 to 4)`.
- `cut_pages` takes the open PyMuPDF document, so it runs through
  `PdfWorker.call` without a second open of the source.

### DEV-014 — Text in place of PDF pages for the outline and the domain schema

`Status`: `DONE` `Depends On`: `DEV-012, DEV-013` `Acceptance`:
`AC-041, AC-042, AC-043, AC-048`

**Goal**

When the outline's, the proposal's, the mapping's or either verifier's request
with the PDF is too long, send it again with the document's text and no PDF,
list the pages the model saw as text, and stop with a clear error when the text
alone is too long (design **Text in place of PDF pages**).

**Affected Area**

- `MODIFY` `src/pydelity/assembling/prompts.py`: the outline's text form (every
  unit of the joined document after its hints, one JSON line each, printed text
  only) and its instruction sentences; one unit-line renderer shared with
  `proposing/prompts.py`.
- `MODIFY` `src/pydelity/assembling/llm.py`,
  `src/pydelity/assembling/assembly.py`: the outline and its verifier resend in
  text form; saved answers looked up by the PDF form's fingerprint, then the
  text form's; `pages_as_text` issues in `document.json`'s `issues`, rebuilt
  from the answer files when reused.
- `MODIFY` `src/pydelity/assembling/schemas.py`,
  `src/pydelity/proposing/schemas.py`: `OutlineInputs.pdf_sha256` and
  `ProposalInputs.pdf_sha256` (so `MappingInputs`) and the verifiers' records
  take `null` for the text form.
- `MODIFY` `src/pydelity/proposing/prompts.py`, `src/pydelity/proposing/llm.py`,
  `src/pydelity/proposing/domain_schema.py`: the same for the proposal, mapping
  and verifier; notes current when they match either form's fingerprint;
  `pages_as_text` in the notes' `issues`.
- `MODIFY` `src/pydelity/review.py`: `pages_as_text`.
- The text form too long raises `AssemblyError` or `SchemaError` naming the step
  and the model.

**Expected Outcome**

With a scratch stand-in that rejects every request carrying a PDF as too long, a
run of `irs_form_1040a_1965_scan.pdf` completes; the outline and domain schema
answer files hold `pdf_sha256` `null`; the review list has one `pages_as_text`
issue per text-form answer or review with its step, agent and pages `[0, 1]`; a
rerun sends no request. A stand-in that rejects the text form too stops with the
error naming the step and the model. With no rejection, every request is as
before.

**Self-Check**

Lint, format, `ty` and `interrogate`; the suite; scratch stand-in runs (no
spend) for each case above.

Evidence (2026-12-08, working tree on `6f72019`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check` and `interrogate src`
  (100%) pass. `pytest --doctest-modules src`: 80 passed, 1 skipped.
- `pytest -q -n 8 -p no:randomly tests`: 507 passed, 9 failed, the same nine
  DEV-011 records. No new failure.
- Stand-in runs of `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` on
  `anthropic:claude-opus-5-5` (`pause=False`, no spend). A scratch patch of the
  stand-in answers chosen requests with Anthropic's HTTP 400
  `prompt is too long: ...`:
  - Every outline and domain schema request with the PDF rejected: the outliner
    and proposer each get 400 with the PDF, then 200 with no PDF. The run
    completes. `assembly/outline-*.json` and `schema/proposal-*.json` hold
    `inputs.pdf_sha256` `null`, as do the notes' `inputs`. `document.json` lists
    `pages_as_text` with step `assembly`, details
    `{"agent": "outliner", "pages": [0, 1]}` and the message
    `pages_as_text: the outliner saw pages 1 to 2 as text, not as PDF pages, because the request with the PDF was longer than the model's context window`;
    `schema_notes.json` lists one for the `proposer`. `run.json` has both and
    `report.html` shows them in the assembly and domain schema tables.
  - Rerun of that folder: 0 model requests. With `document.json` and
    `schema_notes.json` deleted: the outline and the proposal are found by the
    text form's fingerprint (`outline of 3 heading units; answer reused`,
    `the saved proposal reused`), 0 model requests.
  - Then with assembly's and the domain schema's verifiers on: each verifier
    gets 400 with the PDF, then 200 with no PDF; the log says
    `Outline, verifier: the request with the PDF is too long for the assembly model, anthropic:claude-opus-5-5, so it goes again with the document's text in place of the PDF`
    and the same for `Domain schema, verifier`. Each review holds `pdf_sha256`
    `null`, and each step lists a second `pages_as_text`, for the `verifier`.
  - The outline's text form also rejected: the run stops with
    `AssemblyError: Outline, outliner: the document's text is too long for one request to the assembly model, anthropic:claude-opus-5-5, even with no PDF. Set assembly_model to a model with a larger context window.`
  - The proposal's text form also rejected: the outline goes as text, and the
    run stops with the same `SchemaError` for `Domain schema, proposer` and
    `schema_model`. `run.json` records the run as failed with that error.
  - No rejection, verifiers on: the 12 model requests' texts (system and user)
    are byte for byte those of `6f72019`, and the outline and proposal answer
    files keep their names. Each review now holds the PDF's `pdf_sha256`.
- `with_upload_error` keeps `context_window_exceeded`, so a request that carried
  the PDF inside it after a failed upload still falls back (Python call).

**Implementation Notes**

- `run_with_pdf_or_text` in `assembling/llm.py` takes a function that makes the
  agent and text parts of either form, so the text form's instructions and text
  are built only when needed. The outline, both proposal and mapping requests
  and the three verifiers use it.
- The unit-line renderer moved from `proposing/prompts.py` to
  `assembling/prompts.py` as `unit_line`. `OutlineContext.units` holds every
  unit passed to `outline_context`, page furniture included.
- `PdfAnswerVerification` extends `AnswerVerification` with `pdf_sha256`. Only
  the outline's and the domain schema's answer files use it, since the other
  verifiers never carry the PDF.
- The outline's text-form inputs carry the text-form text, so a change in any
  unit gives the text form a new fingerprint. The domain schema's inputs hold
  the evidence pack's hash, so its two forms differ only in `pdf_sha256`.
- `PlannedOutline.fingerprint` and `SchemaPlan.fingerprint` are gone. Each
  answer file is named by the fingerprint of the inputs it was saved with.
- For Tester: the new paths need tests (text form on a context-window rejection,
  the stop when the text form is too long, reuse by the text form's fingerprint,
  the `pages_as_text` issues and the reviews' `pdf_sha256`). The stand-in has no
  switch for a too-long rejection by request kind; the scratch runs patched
  `MockProviders._model_reply`.

### DEV-015 — Survey in page ranges

`Status`: `DONE` `Depends On`: `DEV-013` `Acceptance`: `AC-043, AC-047`

**Goal**

When the survey's request with the whole PDF is too long, survey the PDF in page
ranges in reading order, carrying the survey so far forward, and combine them
into one `pdf_survey.json` (design **Survey in page ranges**).

**Affected Area**

- `MODIFY` `src/pydelity/surveying/survey.py`, `src/pydelity/surveying/llm.py`:
  halving rejected ranges, range requests with their own PDF, the survey so far,
  checks and send-backs per range, the verifier per range and on a whole-PDF
  answer cut into ranges.
- `MODIFY` `src/pydelity/surveying/prompts.py`: a range request's text (its
  pages, their facts, the repeated lines of pages 0 to its last, and the
  document-wide fields so far).
- `MODIFY` `src/pydelity/surveying/validators.py`,
  `src/pydelity/surveying/facts.py`: checks and facts bounded to a range.
- `MODIFY` `src/pydelity/surveying/schemas.py`: `PdfSurvey.ranges`.

**Expected Outcome**

With a scratch stand-in that rejects survey requests over a set number of PDF
pages, the survey of a multi-page fixture PDF runs its ranges in order, writes
one `pdf_survey.json` with `ranges` and the combined checks, and the run goes
on; with the verifier on, each range is reviewed; a one-page range that is too
long raises `ProviderError`; `cost.jsonl` targets name each range's pages; a
rerun sends no survey request.

**Self-Check**

Lint, format, `ty` and `interrogate`; the suite; scratch stand-in runs (no
spend).

**Evidence**

Evidence (2026-12-08, working tree on `a6b78be`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src` and `interrogate src` (100%) pass.
  `ty check` reports one diagnostic, in Tester's
  `tests/pydelity/surveying/test_survey.py:736`, which calls `build_survey`
  without the new `ranges`. `pytest --doctest-modules src`: 83 passed, 1
  skipped.
- `pytest -q -n 8 -p no:randomly tests`: 506 passed, 10 failed: the nine DEV-011
  records and
  `tests/pydelity/surveying/test_survey.py::test_profile_owns_other_dedupes_kinds_and_converts_region_boxes`
  (`build_survey() missing 1 required keyword-only argument: 'ranges'`).
- Stand-in survey runs on `anthropic:claude-opus-5-5` (no spend). A scratch
  patch of the stand-in rejects survey requests over a set page count with
  Anthropic's HTTP 400 `prompt is too long: ...` and answers each range with an
  answer for its pages:
  - `caps_english_hl_pages_28_35.pdf` (8 pages), surveyor limit 3 pages,
    verifier off: requests 0-7 (400), 0-3 (400), 0-1, 2-3, 4-7 (400), 4-5, 6-7.
    `pdf_survey.json` has four `ranges` (0-1, 2-3, 4-5, 6-7), each passing every
    check with `attempts` 1; the combined checks pass with `attempts` 4. The
    page numbering and regions of every range are joined; the first two ranges
    answered `ltr` and the last two `rtl`, so the profile has default `rtl` and
    a direction range `ltr` on pages 0-3. `cost.jsonl` targets are
    `pages 1 to 2 (indexes 0 to 1)` and so on. The range 4-5 request says
    `The PDF holds pages 5 to 6 of a document of 8 pages, with the document's indexes 4 to 5.`,
    gives the facts of pages 4-5, the repeated lines of pages 0 to 5 and the
    survey so far as one line of JSON.
  - The same with the verifier on, correcting every range after the first: each
    range is reviewed right after it is accepted (11 requests). Range 0-1
    passed; 2-3, 4-5 and 6-7 have `correction_applied` true, and the kept notes
    carry the last correction. 0 review issues.
  - Surveyor limit 8, verifier limit 5: the survey's whole-PDF answer is kept,
    the verifier's whole-PDF request gets 400, and the verifier reviews 0-3 and
    4-7 with the answer cut to each. `ranges` has the two reviews, top-level
    `verification` is `null`, the page numbering is clipped to 0-3 and 4-7, and
    every check passes.
  - Surveyor limit 3, verifier limit 1, correcting every range after the first:
    each two-page range is surveyed once, its verifier request gets 400, and the
    verifier reviews that range's kept answer in two one-page halves; no range
    is surveyed again (requests 0-7, 0-3, 0-1, then verifier 0-1 (400), 0-0,
    1-1, and so on). `ranges` has eight one-page reviews, `attempts` 1 each; the
    combined checks pass with `attempts` 4, and each correction carries the
    earlier ones' notes.
  - Surveyor whole PDF, verifier limit 1: the verifier's review of the whole
    answer halves down to one page (0-7, 0-3, 0-1 rejected, then 0-0, 1-1, ...),
    eight reviews in `ranges`.
  - Surveyor limit 3, verifier limit 0: the verifier's one-page request 0-0 gets
    400 and the survey stops with the one-page `ProviderError` for the verifier;
    no range is surveyed again and no `pdf_survey.json` is written.
  - Reruns of the folders above with the same settings: `Survey reused`, 0 model
    requests.
  - `irs_form_1040_1950.pdf` (4 pages), limit 0: requests 0-3, 0-1 and 0-0 get
    400, and the survey stops with
    `ProviderError: ... The request was for survey, surveyor, page 1 (index 0). The request carried those pages of irs_form_1040_1950.pdf as a PDF of their own (1 page, 41,219 bytes). One page is the smallest range the survey can send. Set survey_model to a model with a larger context window.`
    No `pdf_survey.json` is written. The one-page
    `japan_official_gazette_2019_extra_9.pdf` stops the same way after its
    whole-PDF request.
  - A full run of `irs_form_1040a_1965_scan.pdf` with the whole-PDF survey
    request rejected: the survey goes in two one-page ranges, each answered with
    the fixture's answer clipped to it, and every step completes.
- With no rejection the survey's and verifier's texts are those of `a6b78be`:
  `survey_pdf`, `verify_survey` and the facts summary, against HEAD's modules,
  give the same system and user messages for the facts of every run above (13
  `pdf_facts.json` of four PDFs), with and without instructions and languages
  (52 pairs).

**Implementation Notes**

- `SurveyRequest` in `surveying/llm.py` holds what one request is about: its
  checks, hints, pages (`None` for the whole PDF) and messages. `ask_model` and
  `ask_verifier` take one; `ask_verifier` also takes the answer and how its PDF
  is attached, so it can review an answer cut from the whole PDF's. The agents
  take a checks function in place of the facts. `ModelSurvey.prompts` is gone.
- Range requests are cut on the `PdfWorker` into a temporary folder and attached
  with `attach_pdf`; uploads of range PDFs are recorded in `uploads.json` by
  their own SHA-256 like any PDF. Their ledger wrapper is
  `LedgerModel.for_range`, so holds count the range's pages.
- When the verifier's request about a range is too long, the verifier reviews
  that range's kept answer in two halves, as it does for the whole PDF's answer,
  and the range is not surveyed again (the user's choice, 2026-12-08). The
  design names this case only for the whole PDF. Each reviewed half has its own
  entry in `ranges`, with the range survey's `attempts`.
- A range cut from a larger answer for the verifier lists the repeated lines up
  to that answer's last page, since the answer accounts for them, and its text
  leaves out the survey so far, which the answer holds.
- `validators.run_range_checks` and `PageSpan` bound C2, C3, C4 and C6 to the
  range and run C1, C5, C7 and C8 on the survey so far. `compare_with_hints`
  takes the PDF's page count when given a range's facts. `facts.range_facts`
  keeps a range's facts, with the repeated lines of pages 0 to its last.
- `PdfSurvey.ranges` (`SurveyRange`) is new. A saved survey counts as reviewed
  when its `verification` or any range's is set.
- For Tester: `test_survey.py:736` needs `ranges=[]`; the new paths need tests
  (ranges in order with halving, the survey so far and joined directions, range
  checks and hints, the verifier per range and on a cut answer, the one-page
  stop, reuse). The stand-in has no switch for a too-long rejection by page
  count; the scratch runs patched `MockProviders._model_reply`, `_survey_answer`
  and `_survey_verdict`.
- For DEV-017: `report.html` shows the survey's verifier from
  `survey.verification` only, so a survey reviewed in ranges reads as having no
  verifier there.

**Correction (recovery frame 2,
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-007`)**

- `MODIFY` `src/pydelity/surveying/survey.py`: `_InRanges._keep` runs the
  range's checks on the answer as kept, then joins only its pages:
  `_range_answer` (its first parameter renamed `answer`, since it now also cuts
  a range's own answer) drops regions, rotation, page numbering and
  writing-direction ranges outside the range before `_joined`. `_range_issues`
  lists each range's `regions`, `rotation`, `page_numbering` and
  `writing_direction` failures (`_PAGE_TIED_CHECKS`) that are not listed yet,
  and `build_survey` puts them after the joined answer's check failures. The
  document-wide checks of a range (`labels`, `artifacts`, `languages`,
  `artifact_label`) run on the survey so far, which later ranges change, so only
  the joined answer's results for them are listed. Module docstring.
- `MODIFY` `src/pydelity/surveying/schemas.py`: the `issues` and `ranges` field
  docs of `PdfSurvey`.

Evidence (2026-12-09, working tree on `36e5787`: `survey.py` `2b085c205850`,
`schemas.py` `a48920fe80da`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check` and `interrogate src`
  (100%) pass. `pytest --doctest-modules src -q -p no:randomly`: 87 passed, 1
  skipped.
- `pytest --numprocesses auto -q -p no:randomly tests`: 529 passed.
  `KEEP_GOING=1 just test`: 529 passed; doctests 87 passed, 1 skipped.
  `just build`: passed (`twine check --strict`). Both ran outside the sandbox,
  which blocks uv's cache.
- The review's `s3_out_of_range_kept.py`
  (`/private/tmp/claude-501/s/800780108514/scratchpad/survey/`), with
  `check_retries` 0 and 2: `ranges[4-7]` keeps its failed checks (`regions` 4,
  `rotation` 1, `writing_direction` 1). Directions are `ltr` on all eight pages,
  rotation is `[]` and the regions are the four of pages 0-3 only (HEAD: pages
  0-3 `rtl`, rotation `(180, 0, 1)`, and range 4-7's regions on pages 0-3).
  `issues` lists the six failures, such as
  `regions: a region is on page index 0, but this request's page indexes are 4-7`
  (HEAD: none). The whole-PDF checks pass.
- `s1_ranges_indexes.py`, `s2_verifier_ranges.py`, `s2c_nested.py` and
  `s7_cut_hides_failures.py` from the same folder give the same output as HEAD's
  `src` (`git archive e18ec52`, the same survey code as `36e5787`).
- Stand-in run of `irs_form_1040a_1965_scan.pdf` on `anthropic:claude-opus-5-5`
  (no spend,
  `/private/tmp/claude-501/s/746711948470/scratchpad/irs_ranges_run.py`): the
  whole-PDF survey request is rejected as too long, so the survey asks about
  page 0, then page 1, whose answer gives its region, rotation and page
  numbering at index 0 on all three attempts. `pdf_survey.json` has no region
  and one rotation and numbering range (page 0), and lists the three failures,
  which `run.json` and `report.html` also show. HEAD's run put page 1's region
  on page 0, gave page 0 two rotation and numbering ranges, and listed only
  their overlaps.
- For Tester: no test covers a range answer kept with page-tied fields outside
  its range, or the range failures on the review list.

### DEV-016 — Chains in windows of pages

`Status`: `DONE` `Depends On`: `DEV-013` `Acceptance`: `AC-043, AC-049`

**Goal**

When a chain's request with all its page images is too long, join the chain in
windows of pages that share one page, in reading order, carrying the continued
units forward (design **Chains in windows of pages**).

**Affected Area**

- `MODIFY` `src/pydelity/assembling/assembly.py`,
  `src/pydelity/assembling/chains.py`, `src/pydelity/assembling/llm.py`: halving
  rejected windows, window requests, the chain so far, checks and send-backs per
  window, the verifier per window.
- `MODIFY` `src/pydelity/assembling/prompts.py`: a window's request with its
  continued units.
- `MODIFY` `src/pydelity/assembling/validators.py`: chain checks limited to the
  pages up to a window's last page.
- `MODIFY` `src/pydelity/assembling/schemas.py`: chain answer files' `windows`.

**Expected Outcome**

With a scratch stand-in that rejects chain requests over a set number of images,
a multi-page chain is joined in overlapping windows, a unit that crosses the
shared page is given whole once, the combined chain passes the full chain checks
or stays split, and the answer file lists its `windows`; a two-page window that
is too long raises `ProviderError`; a rerun sends no chain request.

**Self-Check**

Lint, format, `ty` and `interrogate`; the suite; scratch stand-in runs (no
spend).

**Evidence**

Evidence (2026-12-08, working tree on `2abfc9c`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src` and `interrogate src` (100%) pass.
  `ty check` reports only the DEV-015 diagnostic in Tester's
  `tests/pydelity/surveying/test_survey.py:736`. `pytest --doctest-modules src`:
  83 passed, 1 skipped.
- `pytest -q -n 8 -p no:randomly tests`: 506 passed, 10 failed, the same ten as
  at DEV-015.
- Stand-in runs of the whole pipeline on `anthropic:claude-opus-5-5` (no spend),
  on a blank five-page PDF whose pages hold one sentence, each page's text item
  joined to the next by a `continue_text` verdict. A scratch patch of the
  stand-in rejects chain requests (joiner and verifier) with more than a set
  number of images with Anthropic's HTTP 400 `prompt is too long: ...`, and
  answers each window from its request: the continued units' references, then
  the window's items.
  - Limit 3 images: requests 0-4 (400), 0-2, 2-4. The answer file has two
    `windows`, each passing every check with `attempts` 1; the combined answer
    is one text unit of the five items, passes the full checks with `attempts`
    2, and `verification` is null. The document has the joined unit. The
    `cost.jsonl` targets are `u-p0000-001, page indexes 0 to 2` (page 0) and
    `u-p0000-001, page indexes 2 to 4` (page 2). The window 2-4 request names
    the chain's and the window's page indexes on its first text, and carries the
    continued unit (`p0000-001` to `p0002-001`) after the pages and before the
    links.
  - Limit 2, the first answer of a later window leaving out the continued unit's
    earlier references: requests 0-4 (400), 0-2 (400), 0-1, 1-2, 1-2 again, 2-4
    (400), 2-3, 3-4. The retry names the `coverage` and `verdict_joins` failures
    (`p0000-001 is in no unit`, the break after page index 0). Four `windows`,
    window 1-2 with `attempts` 2, combined `attempts` 5; the chain is joined.
  - Limit 3, verifier on, correcting each window with its own answer and one
    problem: joiner 0-2, verifier 0-2, joiner 2-4, verifier 2-4, each window's
    review with `correction_applied` true; 0 review issues.
  - Limit 3, verifier on, listing a problem on `p0001-001` with no correction:
    one `verifier` issue per window, on page 2 (index 1).
  - Limit 2, the window starting on page index 2 saying it cannot join: windows
    0-1, 1-2 and 2-3 are asked and 3-4 is not; the combined answer cannot join,
    with that window's reason, and the chain stays split with a `chain_split`
    issue.
  - Limit 1: requests 0-4, 0-2 and 0-1 get 400, and the run stops with
    `ProviderError: ... The request was for assembly, page 1 (index 0), joiner, u-p0000-001, page indexes 0 to 1. Two pages are the smallest window of a chain's pages. Set assembly_model to a model with a larger context window.`
  - Reruns: the limit-2 folder with `document.json` moved aside logs
    `1 chain, 1 reused, 0 to ask about` and sends 0 chain requests; with
    `document.json` in place assembly is reused. A chain joined in windows with
    the verifier off and run again with it on is planned as `1 to ask about`,
    and its windows are asked again, each reviewed; a further rerun reuses it
    with 0 chain requests.
- Scratch calls on that run's page and break files: with a chain so far of a
  unit on pages 0-1 and one on page 2, window 2-4 continues only the second; a
  window answer that names `p0001-001` again fails `coverage`
  (`named more than once`); a first window 0-2 that names `p0003-001` fails
  `references`; the right first-window answer passes the window checks and fails
  the full chain checks (`coverage`, `verdict_joins`).
- With no rejection, the joiner's and the verifier's request texts for the
  five-page chain are those of `2abfc9c`, byte for byte (HEAD's `src` on
  `PYTHONPATH`, the same stand-in run).

**Implementation Notes**

- `chains.WindowContext` and `window_context` hold a window: its pages, the
  units of the chain so far it continues (those with a reference on its first
  page) and the earlier ones it keeps. `WindowContext.through` cuts the chain's
  context to its pages up to the window's last page: items, offered figures,
  breaks, content left out and markers.
- `validators.run_window_checks` runs the chain checks on the window's units
  followed by the earlier units, against `through`, so a failure numbers the
  window answer's own units. The chain so far keeps the design's order, the
  earlier units then the window's.
- `prompts.join_window` writes a window's request, and `ChainPrompts` gains
  `continued_text` (`None` for a whole chain and a first window). The window's
  paragraph follows the chain's line on its first page text. `join_chain`'s text
  is unchanged.
- `llm._ChainRequest` holds one request (label, checks, images, ledger page and
  target, prompts). `ask_joiner`, `verify_chain` and the windows share
  `_ask_chain` and `_review_chain`; `create_chain_agent` takes a checks function
  and a label in place of the context. `join_in_windows` and `_InWindows` cut
  and ask the windows, the first half taking the extra page.
- The combined answer's reason joins the windows' reasons; `attempts` counts the
  joiner's answers over the windows; `checks` are the full chain checks;
  `verification` is null and each window's review is in `windows`. `_join_units`
  lists each window's verifier problems that no correction fixed.
- Three cases the design leaves open:
  - Once a window's kept answer cannot join the chain or still fails a check
    after its retries, no more windows are asked. The chain stays split either
    way: the combined answer cannot join, with that window's reason, or fails
    the full checks.
  - A window's verifier request that is too long raises the `ProviderError`, as
    the whole chain's verifier request does when the joiner's fits.
  - A chain joined in windows with the verifier off is joined again when the
    verifier is turned on, since windows are reviewed one by one as they are
    joined and the file keeps no window answers. `_plan_chains` drops such a
    saved answer, so the plan logs and counts the chain as asked.
- For Tester: the new paths need tests (window halving, continued units, window
  checks and send-backs, the verifier per window, the stop when a window cannot
  join, the two-page stop, reuse, joining again with the verifier). The stand-in
  has no switch to reject a chain request by image count; the scratch runs
  patched `MockProviders._model_reply` and `_step_answer`.
- For DEV-017: a chain joined in windows has a `run.json` answer record with
  `verification` null, so the report's verifier row should read its windows'
  reviews, as for survey ranges.

### DEV-017 — Runner and report for the new issues, ranges and windows

`Status`: `DONE` `Depends On`: `DEV-011, DEV-014, DEV-015, DEV-016`
`Acceptance`: `AC-029, AC-030, AC-041`

**Goal**

Carry `pages_as_text` and `window_uncited` to `run.json` and `report.html`, and
keep the runner and report working with survey ranges and chain windows (design
build plan, item 7).

**Affected Area**

- `MODIFY` `src/pydelity/pipeline/runner.py` and `src/pydelity/report/html.py`
  only where the new issues, `ranges` and `windows` need them.

**Expected Outcome**

The `run.json` and `report.html` of the scratch runs from DEV-011 and DEV-014 to
DEV-016 list `pages_as_text` under assembly and the domain schema and
`window_uncited` under projection, and the report renders for runs with survey
ranges and chain windows.

**Self-Check**

Lint, format, `ty` and `interrogate`; the suite; `report.html` of those runs
opened in the browser pane; then `KEEP_GOING=1 just test` and `just build`
before the handoff to Tester.

**Evidence**

Evidence (2026-12-08, working tree on `324b19a`; tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src` and `interrogate src` (100%) pass.
  `ty check` reports only the DEV-015 diagnostic in Tester's
  `tests/pydelity/surveying/test_survey.py:736`. `pytest --doctest-modules src`:
  84 passed, 1 skipped (one new doctest, `_page_span`).
- `pytest -q -n 8 -p no:randomly tests`: 506 passed, 10 failed, the same ten as
  at DEV-016.
- `KEEP_GOING=1 just test`: 506 passed, 10 failed (the same ten); doctests 84
  passed, 1 skipped. `just build`: passed (`twine check --strict`). Both ran
  outside the sandbox, which blocks uv's cache.
- `run.json` already carried the new issues before this step: the runner's
  review list reads `document.json`'s `issues`, the notes' `issues` and
  projection's issues. In the earlier scratch runs: DEV-014's run with every PDF
  request rejected lists `pages_as_text` twice under `assembly` (outliner,
  verifier) and twice under `schema` (proposer, verifier); the DEV-011, DEV-014,
  DEV-015 and DEV-016 runs list `window_uncited` under `projection`. That run's
  `report.html` shows them in the review section under Assembly, Domain schema
  and Projection, the projection row with the window and its units' links.
- New stand-in runs (no spend), since DEV-015's full runs had no survey verifier
  and its survey-only runs write no `run.json` or report:
  - The IRS form end to end with the survey verifier on, the whole-PDF survey
    request rejected so the survey runs in one-page ranges, the verifier passing
    page 1 and correcting page 2: the profile shows
    `Page ranges: page 1, page 2` and
    `Verifier: page 1: passed; page 2: found 1 problem and its correction was kept`.
    With the verifier listing a problem on page 2 and no correction:
    `page 2: found 1 problem, listed for review`.
  - DEV-016's five-page chain run: with limit 3 and the verifier on, the
    document's `Verifier` reads
    `3 of 3 answers reviewed: 3 passed, 0 corrected, 0 listed for review` (the
    outline and two windows), and the model answers table has the chain's row
    (`Verifier`: `in its windows below`) followed by a `chain window` row for
    pages 1 to 3 and pages 3 to 5, each with its checks and review. Correcting
    each window: `1 passed, 2 corrected`; listing a problem:
    `1 passed, 0 corrected, 2 listed for review`. Limit 2 with no verifier: four
    window rows, `no verifier ran`. No limit with the verifier on: one chain
    row, `passed`, `2 of 2 answers reviewed`.
- The browser pane opened a report as a static snapshot; its page tools cannot
  read a local file, so the checks above parsed the written HTML.

**Implementation Notes**

- `runner._chain_windows` reads the answer file of each chain answer with no
  `verification` and keeps the windows of those joined in windows, by the file's
  path; `ReportInputs.chain_windows` carries them to the report. A missing or
  damaged file is left out, so the report shows the answer record alone.
- The model answers table follows a chain joined in windows with a
  `chain window` row for each window: its first page, the chain's unit and
  pages, its checks and its review. When the verifier reviewed the windows, the
  chain's own `Verifier` cell reads `in its windows below`. The document's
  `Verifier` count takes each window's review in place of the chain answer's.
- The profile gains a `Page ranges` row, `none` for a survey in one request, and
  its `Verifier` row gives each reviewed range's outcome when the survey was
  reviewed by range.
- `pages_as_text` and `window_uncited` needed no change: both reach `run.json`
  and the review section from the steps' files.
- For Tester: `test_runner`'s and `test_html`'s failing tests are the ones
  DEV-011 records (`window_uncited` now listed); no test covers the window rows,
  the range rows or the `pages_as_text` rows in the report.

### DEV-018 — Too-long stop messages name a setting the user can set

`Status`: `DONE` `Depends On`: `DEV-014, DEV-015, DEV-016` `Acceptance`:
`AC-042, AC-047, AC-049`

**Goal**

The three errors that stop a run on a request too long for the model's context
window end with a setting the user can change. They now say `Set survey_model`,
`Set assembly_model` or `Set schema_model`, which are `Config` properties, not
settings.

**Affected Area**

- `MODIFY` `src/pydelity/assembling/llm.py`: `_cannot_cut` (a chain window of
  two pages) and `run_with_pdf_or_text`'s text-form stop name
  `advanced.<step>.model`, which sets the step's model whatever `model` holds.
- `MODIFY` `src/pydelity/surveying/survey.py`: `_cannot_cut` (a one-page range)
  names `model`, since the survey has no setting of its own for its model.

**Expected Outcome**

The text-form stop ends with
`Set advanced.assembly.model to a model with a larger context window.` (or
`advanced.schema.model` for the domain schema), the chain's two-page stop with
`Set advanced.assembly.model to ...`, and the survey's one-page stop with
`Set model to a model with a larger context window.` Everything before that
sentence is unchanged, so the tests and docs that quote the messages still
match.

**Self-Check**

Lint, format, `ty` and `interrogate`; `tests/pydelity/test_context_window.py`
and the suite; the three messages printed from stand-in runs that reject each
request (no spend).

Evidence (2026-12-09, working tree on `924efbd` with this step uncommitted;
tools from `.venv/bin`):

- `ruff check src`, `ruff format --check src`, `ty check`: all passed.
  `interrogate src`: 100%, passed.
- `pytest -q -p no:randomly tests/pydelity/test_context_window.py`: 9 passed.
  Its assertions quote the messages only up to the sentence this step changes.
- `pytest -q -n 8 -p no:randomly tests`: 534 passed.
  `pytest --doctest-modules src`: 87 passed, 1 skipped.
- A scratch pytest file outside the repository, loading `tests/conftest.py` and
  `tests/pydelity/conftest.py` as plugins, ran the stand-in with no spend: the
  four-page `long_pdf` with every outliner, proposer or joiner request rejected
  as too long, and a two-page `blank_pdf` with every survey request with a PDF
  rejected. The messages end:
  - outliner, `AssemblyError`:
    `... to the assembly model, anthropic:claude-opus-5-5, even with no PDF. Set advanced.assembly.model to a model with a larger context window.`
  - proposer, `SchemaError`:
    `... to the schema model, anthropic:claude-opus-5-5, even with no PDF. Set advanced.schema.model to a model with a larger context window.`
  - joiner, `ProviderError`:
    `... joiner, u-p0000-002, page indexes 0 to 1. Two pages are the smallest window of a chain's pages. Set advanced.assembly.model to a model with a larger context window.`
  - surveyor, `ProviderError`:
    `... (1 page, 518 bytes). One page is the smallest range the survey can send. Set model to a model with a larger context window.`

**Implementation Notes**

- `advanced.<step>.model` is named for assembly and the domain schema because it
  sets that step's model whatever `model` holds, and changes no other step.
- The docs quote these messages only up to the changed sentence and already name
  `model` and `advanced.<step>.model`, so no page changes.

### DEV-019 — The package description names projection

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-032`

**Goal**

`pyproject.toml`'s `description`, which PyPI shows, lists projection with the
other steps, within PyPI's 512-character limit.

**Affected Area**

- `MODIFY` `pyproject.toml`: `[project] description`.

**Expected Outcome**

The description names filling the domain schema with the document's content,
after proposing or mapping the schema, and is at most 512 characters.

**Self-Check**

The description's length from `tomllib`; `just build`, whose
`twine check --strict` reads the metadata.

Evidence (2026-12-09, working tree on `bcf4aa9`, which holds DEV-018, with this
step uncommitted):

- The description is 269 characters (234 before):
  `Survey any PDF, extract its pages, verify its page breaks, assemble it into one document, translate it, propose a domain schema for it or check and map yours, and fill that schema with its content, with Anthropic or OpenAI models and an optional verifier for each step.`
- `just build`: passed. `twine check --strict` passed for the wheel and the
  sdist, and the recipe's 512-character check passed. The wheel's `METADATA`
  `Summary` line holds the new description. Run outside the sandbox, which
  blocks uv's cache.

**Implementation Notes**

- The wording follows the README's list of steps, where projection fills the
  domain schema with the document's content.

---

### DEV-020 — Page furniture and keyed-record context in windows, figure descriptions in window lines

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-001, AC-002, AC-004, AC-012, AC-013, AC-016`

**Goal**

Send the page furniture that the notes place by its own entry or a box's, one
copy of repeated text per path; give every window the furniture printed on its
pages as context; give the keyed-record headings through `$ref` and, for an
array told apart by key fields, always; and give each figure's description in
window lines (design **Places**, **Placement and windows**, **Requests**).
Findings:
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005`,
`#F-006`, and `#F-007`'s figure descriptions.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/places.py`:
  - `Place` gains whether it is page furniture or inside it. `document_places`
    lists the units of `document.furniture` with their list entries, rows and
    cells too.
  - Reading-order positions: a furniture unit sorts just before the first unit
    of the reading flow whose first page is its own first page or a later one
    (after every unit when there is none), furniture units at one place in
    `document.furniture` order, and a whole unit still before its parts. The
    position tuples change shape so that furniture can sort between two units of
    the reading flow. Window order, window grouping and the keyed-record
    headings read these positions.
  - A new public function places `document.furniture` by rules 2 and 3 only (its
    own `parts` entry, else its innermost box's), and keeps only the units that
    are sent: placed at a schema node, and not a later unit at the same path
    whose whitespace-free printed text equals an earlier one's. `place_units`
    stays the reading flow's, which the coverage report lists.
  - `make_windows` takes the sent furniture with the reading flow. A sent
    furniture unit joins windows by its own `section_path`, like any unit.
    `Window` gains the units of its window entry across every chunk, which
    DEV-021 and DEV-022 read.
  - Window context: the keyed-record headings for each array whose items hold
    the window's node, found also through `$defs` entries (each `items` node
    whose `$ref` chain, or an `anyOf` choice's, leads to the entry, then the
    arrays whose items hold that node, stopping at an entry seen before); for an
    array whose array node's `x-key` names fields, always; then every furniture
    unit that shares a page with the window's units and is not one of them, in
    `document.furniture` order after the headings.
  - The module docstring describes the furniture rules in place of "never sent".
- `MODIFY` `src/pydelity/projecting/prompts.py`: a unit line gives a figure's
  `description` as the evidence pack does. The request's context line names the
  page furniture. The instructions say what **Requests** lists for context and
  figures: the records-around headings are for the record the window's content
  belongs to; the context may hold the page furniture printed on the window's
  pages, from which a field of the window's content may take its value and
  citation; a furniture line is a unit line whose `role` says it is furniture; a
  figure's description is not printed text, so it fills a field that describes
  the figure and is never copied or quoted. The module docstring follows.
  `PROMPT_VERSION` stays 1.
- `MODIFY` `src/pydelity/projecting/projection.py`: `plan_projection` places the
  furniture, gives `make_windows` the sent furniture and `window_request` every
  unit, furniture included. The coverage report keeps reading the reading flow's
  placements only.
- `projecting/validators.py` `places`: no change expected, since furniture
  places are now in `document_places` and in windows or their context. The step
  checks it.

**Expected Outcome**

Built from the ten real runs' `document.json` and `schema_notes.json` under
`pydelity-output/real-0.6.0c/default/` (gitignored), with no model request:

- The Japanese gazette has a window at `/properties/issue` holding `u-p0000-001`
  to `-003` (the running header and masthead). The window of the section "政令"
  (`section:u-p0000-004`) has the heading of "政令第百四十三号" (`u-p0000-009`)
  in its context, since `cabinet_orders` is keyed by `order_number`.
- The Pulaar window `part:u-p0046-004` at
  `/$defs/lesson_block/properties/contents` has the nearest lessons' headings in
  its context, and every window on page index 46 has the tabs `u-p0046-001` to
  `-003` ("Semaine 3", "Jour 1", "Leçon 7") and the footer in its context.
- A figure unit's line gives its `description`; furniture repeated at one path
  is sent once.
- The coverage report built from the plan lists no furniture place.
- Every window's text, and so its fingerprint, changes.

**Self-Check**

From the repository root: `uv run ruff check src`,
`uv run ruff format --check src`, `uv run ty check`, `uv run interrogate src`,
the projection tests and doctests
(`uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`;
failures that assert the windows, context or request text this step replaces are
listed for Tester), and a scratch script, outside the repository, that rebuilds
the placements and windows of the gazette, Pulaar, IMNCI and Afrikaans runs and
prints the windows above, a figure line, the furniture context of a Pulaar
window and the coverage report's furniture places (none).

Evidence (2026-12-09, working tree on `6885da5` with this step uncommitted):

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`,
  `uv run interrogate src` (100%): passed.
- `uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`:
  51 passed. `KEEP_GOING=1 just test`: 535 passed; doctests 90 passed, 1 skipped
  (three new doctests). No existing test asserts the windows, context or request
  text this step changes. Run outside the sandbox, which blocks uv's cache.
- Scratch scripts
  `/private/tmp/claude-501/s/224588661849/scratchpad/dev020_windows.py` and
  `dev020_pulaar.py`, on `pydelity-output/real-0.6.0c/default/` (no model
  request):
  - Gazette: window `part:u-p0000-001` at `/properties/issue` holds
    `u-p0000-001` to `-003`. `section:u-p0000-004`'s context starts with
    `u-p0000-009` ("政令第百四十三号"), then the page's furniture. Of the six
    furniture units, five are sent; `u-p0000-024` ("○" at `other_text`, as
    `u-p0000-022`) is not. 7 windows, 5 before.
  - Pulaar: `part:u-p0046-004` at `/$defs/lesson_block/properties/contents` has
    the next record's heading `u-p0046-005` in its context (through `$ref`),
    then the tabs `u-p0046-001` to `-003` and the footer. All 8 windows on page
    index 46 have the three tabs and the footer in their context. The
    illustration `u-p0033-027`'s line in `section:u-p0033-025` gives
    `"description": "Pictogramme d'un enseignant montrant le tableau"`. The
    notes place no furniture, so none is sent.
  - Afrikaans: `section:u-p0105-014` has `u-p0105-021` ("WEEK 5") in its
    context.
  - Furniture sent per run: gazette 5, Arabic 2, Chinese 2, W-9 1, slide deck 16
    of 32 (footers that differ by page number), 0 in the other five.
  - The coverage report built with nothing cited lists no furniture place in any
    of the ten runs.
  - Every window with a saved answer has a new request text (gazette 5, Pulaar
    1,267, IMNCI 211, Afrikaans 164, Arabic 25, W-9 30, slide deck 34, CAPS 97,
    GPF 51, Chinese 25), so each would be asked again.
  - Furniture in context: up to 87 units for an Afrikaans window that spans many
    pages, 38 for GPF, 33 for CAPS, 15 for Pulaar.

**Implementation Notes**

- Positions: `(i, 1)` for the reading flow's unit at index `i`, `(i, 0, k)` for
  `document.furniture[k]` sorting before it, then the entry's, row's and cell's
  indexes. `unit_positions` gives them; `document_places` returns places in that
  order.
- `place_furniture` returns only the furniture sent. `place_units` and
  `ProjectionPlan.placements` stay the reading flow's, so the coverage report
  never sees furniture.
- A furniture unit with no printed text (a logo figure) has an empty
  whitespace-free text, so a second one at the same path is not sent.
- `whitespace_free_form` moved from `validators.py` to `places.py`, which needs
  it and which `validators.py` imports.
- `Window.entry_units` is not read yet; DEV-021 and DEV-022 read it.
- For Tester: no test covers furniture places and positions, furniture placement
  and its one-copy rule, furniture context, keyed-record context through `$ref`
  or for key-field arrays at a section's own items, or figure descriptions in
  window lines.
- For Documenter: `scripts/generate_reference_docs.py` strips the parenthesized
  names `make_windows` and `place_units`, with the space before each, from
  `places.py`'s docstring. The docstring now also names `place_furniture` that
  way.

---

### DEV-021 — `shape`: the way down above the window's node, and required values on records only the window gives

`Status`: `DONE` `Depends On`: `DEV-020` `Acceptance`: `AC-001, AC-002`

**Goal**

Send back an answer that gives content above its window's node, and one whose
record only that window gives leaves out a required property with no empty value
(design **Checks** `shape`, **Requests** instructions). Findings:
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005`
(content one level too high) and `#F-007`.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/validators.py`:
  - The way-down rule (design `04f71e5`): outside every target, the answer gives
    no content. A string, number, boolean, copy or quote there, other than in a
    record's citation property or a key field of an item told apart by key
    fields, is a `shape` failure at its own JSON Pointer, whose message says
    that the window's content goes at the window's node or inside it and that
    above it the answer cites the context heading of the record the content
    belongs to. `null`, arrays and records pass.
  - Records only the window gives: in a window not cut into chunks, each
    outermost item at or below the target of an array told apart by places is
    walked again, with each property its nodes require that has no empty value
    by the fill's rule (`_empty_value`) counted as required, so an `anyOf`
    choice fits only when it has them. Each property missing in that walk is a
    `shape` failure naming the record and the property. The answer's own walk
    chooses its kinds as before.
  - The check functions learn whether the window is cut into chunks. The merge's
    and `window_uncited`'s walks find the same records and arrays as before.
- `MODIFY` `src/pydelity/projecting/prompts.py`: the instructions add, as
  **Requests** lists: above the window's node, cite the context heading of the
  record the window's content belongs to; give every required field with no
  empty value of an item at or below the window's node of an array told apart by
  places, and of everything inside one, for the kind it is when the form gives
  several. `PROMPT_VERSION` stays 1.
- `MODIFY` `src/pydelity/projecting/projection.py` only if the window's chunk
  count must pass through `WindowRequest.checks`.

**Expected Outcome**

Run on the ten real runs' saved answers with the windows DEV-020 builds (each
answer file found through `domain.json`'s `answers`), with no model request:

- The Pulaar answer `projection/window-f9258de072ee82d7.json` fails `shape` for
  the illustration that lacks its required `description`.
- An answer that gives a parent record's fields above its window's node fails
  `shape` with the way-down message, such as the Pulaar activity window that
  made its heading the lesson block's `subject` (`u-p0144-025`).
- IMNCI answers that give `heading` and `parent_heading` at their target pass
  the way-down rule.
- The IRS 1040A fixture's `{"dependents": []}` and Tester's `anyOf` paragraph
  (`test_a_record_under_any_of_is_labeled_with_the_kind_whose_required_fields_it_has`)
  pass `shape`.
- A count of `shape` failures per run, before and after, shows which windows a
  new run would send back.

**Self-Check**

From the repository root: `uv run ruff check src`,
`uv run ruff format --check src`, `uv run ty check`, `uv run interrogate src`,
`uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`
(failures this step's rules cause are listed for Tester), and a scratch script
that runs `run_projection_checks` on every saved kept answer of the ten runs and
prints the counts and messages above.

Progress (2026-12-09, working tree on `98ef642` with this step uncommitted):
`validators.py` implements both rules as the design states them. `prompts.py` is
not changed yet. The step is interrupted by recovery frame 2 (see Plan Notes and
Suspended Assignment 2).

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`,
  `uv run interrogate src` (100%): passed.
- `KEEP_GOING=1 just test`: 524 passed, 11 failed; doctests 91 passed, 1
  skipped.
  - Nine failures (six in `test_cli.py`, two in `test_runner.py`, one in
    `test_html.py`) come from one fixture answer,
    `tests/fixtures/projection_answers/irs_form_1040a_1965_scan.json`'s
    `{"dependents": []}` for the window at `/properties/dependents/items`. The
    way-down rule counts the empty array as more than the way down, since it
    holds no target, so the answer is sent back twice.
  - `test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place`:
    the second answer gives the grade's `grade` above the window's node, in an
    array told apart by places. The design means this to fail. Tester updates
    the test.
  - `test_a_record_under_any_of_is_labeled_with_the_kind_whose_required_fields_it_has`:
    a paragraph `{"text": ...}` fits both `anyOf` kinds in an answer's walk,
    since `required` does not choose kinds there. So the rule asks it for the
    heading kind's `level`, which has no empty value.
- Scratch script
  `/private/tmp/claude-501/s/224588661849/scratchpad/dev021_shape.py` on the ten
  real runs' saved answers, with no model request: no answer failed `shape`
  before this step.
  - Afterward, 473 of Pulaar's 1,267 answers fail, with 624 failures. 607 are
    way-down failures: activity windows (`/$defs/activity`, 333) and step
    windows (`/$defs/step`, 274) give the lesson block's `subject` (468) or the
    activity's `title` (135) above their node. Among them is
    `section:u-p0144-027`, which made the activity heading `u-p0144-025` the
    lesson block's `subject`. 16 illustrations lack their required
    `description`, among them `projection/window-f9258de072ee82d7.json`
    (`section:u-p0033-025`). One lesson block lacks its `subject`
    (`section:u-p0046-005`, at `/properties/lesson_blocks/items`).
  - In the slide deck, 5 of 34 answers give `slide_title` above their node in
    `program_slides`, whose `x-key` is `position`.
  - The other eight runs have no failure, so IMNCI's answers that give `heading`
    and `parent_heading` at their target pass.
- Implementation notes so far:
  - The walk records each target and every value that holds one.
  - Way-down failures name only the outermost property, since it holds the
    others.
  - Missing required properties are recorded for every record of an answer, and
    the check reads them only for records only the window gives.
  - Neither rule changes `AnswerWalk.problems`, so choosing an `anyOf` choice,
    the merge and `window_uncited` read the answer as before.

Evidence (2026-12-09, working tree on `04f71e5` with this step uncommitted,
after frame 2's revised **Checks**):

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`,
  `uv run interrogate src` (100%): passed.
- `KEEP_GOING=1 just test`: 534 passed, 1 failed; doctests 90 passed, 1 skipped.
  The one failure is
  `test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place`:
  its second answer gives the quote at `/grades/0/grade` above the window's node
  `/properties/grades/items/properties/note`, which the revised way-down rule
  fails at that pointer, so the answer is sent back again. Tester updates the
  test. The IRS 1040A fixture's `{"dependents": []}` and the `anyOf` paragraph
  of
  `test_a_record_under_any_of_is_labeled_with_the_kind_whose_required_fields_it_has`
  now pass, so the other ten tests pass again.
- `dev021_shape.py` on the ten real runs' saved answers, with no model request:
  the same failures as the first version of the rules, in walk order. Pulaar
  fails 473 of 1,267 answers with 624 failures: 607 way-down failures (the
  lesson block's `subject`, 468, and the activity's `title`, 135, given as
  copies above activity and step windows), 16 illustrations without
  `description` (among them `projection/window-f9258de072ee82d7.json`), one
  lesson block without `subject` (`section:u-p0046-005`). The slide deck fails 5
  of 34 answers (`slide_title` above the node in `program_slides`). The other
  eight runs, IMNCI among them, fail none. A new run would send those 478
  answers back once or more.
- `walk_answer` spot checks (scratch, keyed `orders` with the window at
  `/properties/orders/items/properties/body`): a key field's copy above the
  node, a record that gives only citations, an empty array and `null` give no
  content above the target; `title` above the node fails at `/orders/0/title`; a
  string in `tags` fails at `/tags/0`.

**Implementation Notes**

- The answer's walk records each string, number, boolean, copy or quote outside
  every target (`AnswerWalk.outside`), with the key fields of items above the
  target exempt with whatever they hold, and each outermost record at or below
  the target that is an item of an array told apart by places
  (`AnswerWalk.own_items`).
- `_unfilled_failures` walks each such item again with `complete=True`, where a
  record also needs each required property with no empty value (`_allows_empty`,
  cached by node pointers across the items). Its `missing` gives the failures;
  its other problems are dropped.
- `run_projection_checks` reads `window.chunks`, so `projection.py` is
  unchanged.
- For Tester: no test covers the way-down rule at a value's own pointer (copy,
  quote, string, number, boolean above the target; `null`, empty arrays,
  citation-only records and key fields passing), records only the window gives
  (a required property with no empty value missing; one with an empty value
  missing; nested records; a window cut into chunks exempt; an `anyOf` record
  needing one kind's fields), or the two new instructions.
- For Documenter: the projector instructions now say that objects above the node
  cite their own record's context heading, and that required fields with no
  empty value are given on items only the window gives.

---

### DEV-022 — Merge: items identified by the window's own units at its node, context headings above it, furniture never

`Status`: `DONE` `Depends On`: `DEV-020` `Acceptance`: `AC-011, AC-001, AC-012`

**Goal**

Keep apart the records of different windows that cite one context heading at
their targets, let a record above a nested window's target join its record
through the context heading it cites, and let page furniture identify nothing
(design **Merge**, items told apart by places). Findings:
`../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-008`
and `#F-005`'s Pulaar cases.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/merging.py`: reading an answer knows its
  window. An item's places that can identify it are, at or below its answer's
  target, those in the units of its window entry (a unit or a place within one),
  and above the target, those and the window context's heading units; never a
  place of page furniture. Its identifying places are those of its own places
  that can identify it and that no other item of the same array in the same
  answer has. The module docstring follows.
- `projection.py`: no change expected, since `merge_answers` already gets each
  answer's window.

**Expected Outcome**

Re-merging each real run's saved kept answers with the windows DEV-020 builds,
with no model request:

- IMNCI's `chart_sections` holds one record per section its answers give, each
  with its own `heading`, in place of 11 records, one per chapter.
- The gazette's, the Pulaar guide's and the IRS runs' record counts are listed
  before and after; any change is explained.

**Self-Check**

From the repository root: `uv run ruff check src`,
`uv run ruff format --check src`, `uv run ty check`, `uv run interrogate src`,
`uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`,
then `KEEP_GOING=1 just test` and `just build` before the handoff to Tester, and
a scratch script that re-merges the runs above and prints the record counts and
IMNCI's first section headings.

Evidence (2026-12-09, working tree on `eab2622` with this step uncommitted):

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`,
  `uv run interrogate src` (100%): passed. `just build`: passed (wheel and
  sdist, `twine check --strict`, description length).
- `KEEP_GOING=1 just test`: 532 passed, 3 failed; doctests 90 passed, 1 skipped.
  Each failure asserts a rule this revision replaced:
  - `test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`
    and
    `test_items_of_two_record_kinds_from_both_windows_are_merged_in_reading_order`:
    the notes' window gives, at its own target, an item for the "Grades"
    heading, which is in its context. A context heading now identifies only a
    record above the target, so that item no longer joins the first window's and
    "Grades" appears twice.
  - `test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place`:
    DEV-021's way-down failure (DEV-021 evidence).
- Scratch script
  `/private/tmp/claude-501/s/224588661849/scratchpad/dev022_merge.py` re-merges
  each real run's saved kept answers with the windows DEV-020 builds, with no
  model request:
  - IMNCI: `chart_sections` goes from 11 records to 182, one per section its
    answers give. The first headings are "ESSENTIAL NEWBORN CARE ACTIONS",
    "Immediate Newborn Care After Birth", "CHECK THE NEWBORN FOR BIRTH
    ASPHYXIA". Its `other_text` items inside them go from 63 to 81, and its
    `values_differ` issues from 22 to 0, since sections no longer merge into
    their chapter.
  - The other nine runs keep every count. Gazette 8 objects, Pulaar 2,910 (337
    lesson blocks), W-9 143, Arabic 50, Chinese 50, slide deck 43, CAPS 1,152,
    GPF 1,763, Afrikaans 802. Their `domain_invalid` and `values_differ` counts
    are also unchanged. Answers to the new requests may differ.

**Implementation Notes**

- `merge_answers` gives each answer's reading context the window entry's units
  (`Window.entry_units`, every chunk) and the context's heading units, page
  furniture left out of both (`_unit_ids`). `_identify` keeps only own places in
  those units: the entry's units for a record at or below the target
  (`Cited.target` from the answer's walk), and those plus the context headings
  above it. A place inside a unit counts by its unit (`_place_unit`).
- The uniqueness rule still counts every own place among the array's items in
  the answer, as the design says.
- For Tester: no test covers a record at its target that cites a context heading
  staying apart, a record above the target joining by a context heading, a later
  chunk's record joining the first chunk's by the section heading, or page
  furniture identifying nothing.
- For Documenter: the merge's identifying places changed as above.

---

### DEV-023 — Record headings: a record above the window's node cites its record's heading and joins by it

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-001, AC-011`

**Goal**

Make a record above a window's node, in an array told apart by places, cite the
heading of the record the window's content belongs to, and join that record by
it alone (design **Placement and windows** record sections and record headings,
**Checks** `citations`, **Merge** identifying places, **Requests**). This
corrects the Pulaar contents table `part:u-p0046-004` keying a lesson of its own
and the step window `section:u-p0145-005` citing its activity's heading on its
lesson (design build step 9, first part).

**Affected Area**

- `MODIFY` `src/pydelity/projecting/places.py`:
  - An array's record sections: the sections, in reading order, whose entry's
    path is the array's `items` node or a node that node leads to through
    `$ref`, or through an `anyOf` choice and its `$ref` chain in turn, stopping
    at a node seen before. `_Layout.records` holds their heading units by the
    array's `items` node, in place of the sections placed at exactly each path.
  - The keyed-record context reads them: the nearest record section before and
    after the window, when no section a unit of the window belongs to (its own
    or one in its `section_path`) is one of the array's record sections, and
    always for an array told apart by key fields.
  - `Window` gains its record headings: for each `items` node of an array whose
    items hold its node, that array's record headings that are in the window's
    context, in reading order.
  - The module docstring follows.
- `MODIFY` `src/pydelity/projecting/validators.py`: the walk gives each array's
  `items` nodes (one per array node of the array). `citations` also sends back
  each record above every target that is an item of an array told apart by
  places and cites none of the window's record headings for any of its array's
  `items` nodes, when the window has any. The failure names the record's JSON
  Pointer and lists those headings with their text, saying that the record cites
  the heading of the record the window's content belongs to. The module
  docstring follows.
- `MODIFY` `src/pydelity/projecting/merging.py`: for an item above its answer's
  target, the places that can identify it are the window's record headings for
  its array that it cites, when the window has any for that array; otherwise, as
  now, the places in the units of the window's entry and the context's heading
  units. Page furniture never identifies. The module docstring follows.
- `MODIFY` `src/pydelity/projecting/prompts.py`: the answer instructions say
  that above the node, a record of a list told apart by places cites one of the
  headings of that list's records in the context. The module docstring follows
  where it describes the context. `PROMPT_VERSION` stays 1.
- `projection.py`: no change expected, since the checks and the merge get each
  window, which carries its record headings.

**Expected Outcome**

Built from the real runs' `document.json` and `schema_notes.json` under
`pydelity-output/real-0.6.0d/default/` (gitignored), with no model request:

- Pulaar: `part:u-p0046-004` has `u-p0045-016` and `u-p0046-005` as record
  headings for `/properties/lesson_blocks/items`; `section:u-p0145-005` has
  `u-p0144-023` (not `u-p0144-025`) for it, and `u-p0144-025` for the
  activities' `items`.
- The saved kept answers of those two windows fail `citations` with the new
  message, naming the lesson record and those headings.
- For each run: the windows whose context, and so whose request text, changes;
  the kept answers the new `citations` rule would send back; and the record
  counts, `domain_invalid` and `values_differ` counts of a re-merge of the saved
  answers, before and after, each change explained.

**Self-Check**

From the repository root: `uv run ruff check src`,
`uv run ruff format --check src`, `uv run ty check`, `uv run interrogate src`,
`uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`
(failures that assert rules this step replaces are listed for Tester), and a
scratch script, outside the repository, that rebuilds the windows of the real
runs, prints the Pulaar windows' record headings above, re-runs the checks on
their saved kept answers, and re-merges every run's saved answers.

Evidence (2026-12-09, working tree on `0c46867` with this step uncommitted):

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`,
  `uv run interrogate src` (100%): passed. Run outside the sandbox, which blocks
  uv's cache.
- `uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`:
  60 passed, 1 failed (three new doctests). The failure,
  `test_projection.py::test_a_value_copied_from_a_page_tab_cites_it_and_records_citing_a_tab_stay_apart`,
  asserts the rule this step replaces: the windows of Activity B and C give
  their lesson citing only the page tab, while "Lesson 2" (`u-p0001-004`), a
  record heading of `/properties/lessons/items`, is in their context, so
  `citations` now sends both back and the request list has their retries.
- Scratch script `/private/tmp/claude-501/s/601625266135/scratchpad/dev023.py`,
  run on `pydelity-output/real-0.6.0d/default/` with the committed code
  (`git archive HEAD src` on `PYTHONPATH`) and with this step, no model request
  (`dev023_before.txt`, `dev023_after.txt` beside it):
  - Pulaar: `part:u-p0046-004` at `/$defs/lesson_block/properties/contents` has
    `u-p0045-016` and `u-p0046-005` as record headings for
    `/properties/lesson_blocks/items`. `section:u-p0145-005` at `/$defs/step`
    has `u-p0144-023` ("Lecture L1") for `/properties/lesson_blocks/items` and
    `u-p0144-025` for `/$defs/lesson_block/properties/activities/items`.
  - Their saved kept answers now fail `citations` at `/lesson_blocks/0`, with
    the message naming those headings and their text. No other kept answer of
    the twelve runs fails the new rule.
  - No window's request text changes in any of the twelve runs (the record
    sections through `$ref` and `anyOf` add no keyed-record context there), so
    no saved answer is asked again for this step.
  - The re-merge of every run's saved answers is the same before and after:
    objects per schema node, `domain_invalid` (Pulaar's 3, at
    `/lesson_blocks/57`, `/lesson_blocks/220` and
    `/lesson_blocks/220/activities/0`) and `values_differ` (Afrikaans 47,
    gpf_reading 1). The two Pulaar answers above still give records of their
    own, since they cite no record heading; new answers that cite one join their
    lesson.

**Implementation Notes**

- `_Layout.records` holds each array's record headings by its `items` node
  (`_record_headings`, `_record_nodes`); `_Layout.sections` is gone. The
  keyed-record context is given when no section a unit of the window belongs to
  is one of the array's record sections, or the array is keyed.
- `Window.record_headings` keeps only arrays with record headings in the
  context, in context order (`_window_records`).
- The walk records each array's `items` nodes (`AnswerWalk.item_nodes`).
  `array_record_headings` gives the window's record headings for an array of an
  answer; `citations` (`_heading_failures`) and the merge read it. The
  `citations` failure lists the headings as its `places`.
- In the merge, an item above the target with record headings for its array is
  identified only by those it cites; with none, by the window entry's units and
  the context headings, as before.
- For Tester: no test covers record sections through `$ref` or `anyOf`, the
  keyed-record context on them, `Window.record_headings`, the new `citations`
  failure, or a record above the target joining by its record heading and not by
  another heading it cites.
- For Documenter: the projection guide's identifying places above the window's
  node, the `citations` rule and the instructions' sentence on record headings
  change.

---

### DEV-024 — The holding record takes a heading of the window

`Status`: `DONE` `Depends On`: `DEV-023` `Acceptance`: `AC-056, AC-001`

**Goal**

Let the record that holds a window's node take a heading of the window, copied
or quoted, in a field it has for it, so the Wolof guide's
`domains[].punctual_learning_heading` is filled, and tell the model to keep that
heading out of the list's items (design **Checks** `shape` headings on the
holding record, **Requests**). Design build step 9, second part.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/places.py`: `Window` gains its heading
  units: the window's units whose `role` is `heading`.
- `MODIFY` `src/pydelity/projecting/validators.py`: the walk notes each target
  location. In `shape`'s way-down rule, a property of the nearest record above a
  target whose value is a copy or a quote, with every place it names in a
  heading unit of the window, is not a failure. A plain string, a copy of a body
  unit, or a heading on a record further up still fails. The way-down message
  also says that the record holding the window's node takes a heading of the
  window in a field it has for it. The module docstring follows.
- `MODIFY` `src/pydelity/projecting/prompts.py`: the answer instructions say
  that when the form gives the record that holds the window's node a field for a
  heading of the window, such as the heading printed above the list or table the
  window fills, that heading goes there, copied or quoted, and in no item of the
  list; that no item is made only to hold it; and that the window's other
  content still fills the item it belongs to, keyed from a heading in the
  context when that record's key is printed there. The module docstring follows.
  `PROMPT_VERSION` stays 1.
- `merging.py`: no change expected; the copy cites the heading through `strings`
  as any copy does.

**Expected Outcome**

With the Wolof run's notes and schema
(`pydelity-output/real-0.6.0d/default/math_wolof_OA_fixed`), no model request:

- An answer for `section:u-p0016-001` that copies `u-p0016-001` into the
  domain's `punctual_learning_heading` passes `shape`, and a merge of it gives a
  `strings` entry for that field citing `u-p0016-001`.
- The same field given as a plain string, as a copy of a body unit, or the copy
  on the root fails `shape` with the new message.
- The run's saved answers that were sent back for that copy are listed, with the
  checks each fails now.

**Self-Check**

As DEV-023's, with a scratch script that builds the Wolof windows, runs the
checks on the answers above, and re-merges one of them.

Evidence (2026-12-09, working tree on `0c46867` with DEV-023 and this step
uncommitted):

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`,
  `uv run interrogate src` (100%): passed, run outside the sandbox.
- `uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`:
  61 passed (two new doctests), 1 failed: the same test as in DEV-023, for the
  same reason.
- Scratch script `/private/tmp/claude-501/s/601625266135/scratchpad/dev024.py`
  on `pydelity-output/real-0.6.0d/default/math_wolof_OA_fixed`, no model request
  (`dev024_after.txt` beside it). `section:u-p0016-001` fills
  `/properties/domains/items/properties/punctual_learning` and its heading units
  are `u-p0016-001`. Answers that give the domain (`name` copied from
  `u-p0003-002`) with:
  - `punctual_learning_heading` copied from `u-p0016-001`, or quoted from it:
    pass every check.
  - a plain string there: fails `shape` (not a copy or quote, and the way-down
    rule).
  - a copy of `u-p0016-002` there: fails `shape` (way down) and `places`.
  - the copy on the root: fails `shape` (not a property of the root).
  - the copy in `cover.title`, or in a palier's `jeego_label`: fails `shape`
    (way down).
- The run's saved answers re-merged with the passing answer in place of
  `section:u-p0016-001`'s: `strings` has `/domains/0/punctual_learning_heading`
  citing `u-p0016-001` on page 16; 4 domains, 0 `domain_invalid`, 0
  `values_differ`.
- Saved answers sent back for a value above the target: `section:u-p0026-001`
  and `section:u-p0047-001`, each at `/domains/0/punctual_learning_heading` on
  attempt 1, then kept as `null`. Sent-back answers are not saved, so they
  cannot be checked again. Their windows hold only the heading, as
  `section:u-p0016-001` does, so the copy above now passes for them.
- `shape` on every saved kept answer of the twelve runs, committed code against
  this step (`dev021_shape.py` from the earlier scratchpad): no failure before
  or after in any run.

Recovery frame 3 correction (2026-12-10, working tree on `b97964d` with
`validators.py` `7f6fdcce0d5d` uncommitted): the holding record is the nearest
record above each target in the answer, not every record above it with a
property leading to the window's node.

- `.venv/bin/ruff check src`, `.venv/bin/ruff format --check src`,
  `.venv/bin/ty check`, `.venv/bin/interrogate src` (100%): passed.
- Tester's reproducer
  `.venv/bin/pytest -q -p no:randomly -p no:cacheprovider tests/pydelity/projecting/test_projection.py -k 'holding_a_list_takes or heading'`:
  8 passed (it failed on `b97964d` with one projector request where two are
  expected).
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: 548 passed.
  `.venv/bin/pytest -q --doctest-modules src/pydelity/projecting`: 28 passed.
- `just test` (outside the sandbox, which blocks uv's cache): exit 0, 548
  passed, coverage 95%, doctests 94 passed and 1 skipped. `just build`:
  `twine check --strict` passed for the wheel and the sdist, and the description
  length check passed.
- Scratch script `/private/tmp/claude-501/s/575057521048/scratchpad/frame3.py`
  (output `frame3.txt` beside it), no model request. On a schema whose lessons
  and activities both hold steps of one `$defs` type, with the window at
  `/$defs/step`, `holders` is:
  - a step under an activity: `/lessons/0/activities/0` only (was the lesson and
    the activity);
  - a step on the lesson: `/lessons/0`;
  - two activities, one with a step: the activity with the step only;
  - no target, a heading on the lesson's title and the activity's
    `steps_heading`: both, as before.
- With the Wolof run's notes and schema
  (`pydelity-output/real-0.6.0d/default/math_wolof_OA_fixed`), the answer for
  `section:u-p0016-001` that copies `u-p0016-001` into the domain's
  `punctual_learning_heading`, which gives no value at the target, still passes
  every check, and the same copy on the cover's title still fails `shape`.

**Implementation Notes**

- `Window.headings` holds the window's units whose role is `heading`, in reading
  order.
- The holding record is found from the schema, not from the target's value: a
  window that holds only a heading gives no value at the target. The walk notes
  each record above the target with a property whose node, through `$ref`,
  `anyOf` and one `items`, is the window's node (`_leads_to`,
  `AnswerWalk.holders`). This covers the plan's "nearest record above a target".
- `_holder_headings` lets pass a value above the target that is a property of
  such a record and a copy or quote whose places all lie in the window's heading
  units. Every other value above the target still fails with the way-down
  message, which now ends with the heading sentence.
- For Tester: no test covers a heading copied or quoted on the holding record, a
  heading in another record, a plain string or a body copy there, or a holding
  record reached through `$ref` or `items`.
- For Documenter: the projection guide's `shape` rule above the window's node
  and the instructions' sentence on a list's heading change.
- Frame 3 correction: `_Walk.targets` notes each target of an answer (the
  outermost value whose nodes include the window's node). `_holding_records`
  gives `AnswerWalk.holders`: the nearest record above each target, found by
  walking up the target's JSON Pointer to the first record, so a record further
  up no longer takes a heading. `_Walk.holders` keeps every record above the
  target with a property leading to the window's node, and is used only when the
  answer gives no target, as for a window that holds only a heading (the Wolof
  window above, which the design's `AC-056` criterion requires to pass).
- Open point for Tester and Reviewer, not changed by this correction: the
  design's **Checks** define the holding record from a target in the answer, and
  do not say which record holds the node when the answer gives none. There the
  implementation keeps DEV-024's rule, so in a schema where two records on one
  path both lead to the node (a lesson and its activity), a heading-only answer
  may put the heading on either. If that needs a rule, it is Architect's.
- For Documenter: the module docstring of `validators.py` changes, so
  `just lint` regenerates
  `docs/src/content/docs/reference/projection-checks.md`. This correction did
  not run `just lint` and left that page unchanged.

---

### DEV-025 — Array order from the units each item gives, then the model's order

`Status`: `DONE` `Depends On`: `DEV-023` `Acceptance`: `AC-012`

**Goal**

Order each array of `domain.json` by the first unit of the content its windows
gave each item, keeping the merge order within one unit, in place of the sort by
earliest citation (design **Merge** order, decision 12). This corrects IMNCI's
chart sections and table of contents and the Pulaar lesson blocks out of reading
order (design build step 9, third part).

**Affected Area**

- `MODIFY` `src/pydelity/projecting/merging.py`:
  - Reading an answer gives each record and verbatim string its ordering places:
    its own places there that can identify it (DEV-023's rule, for records and
    verbatim strings alike), and the places of page furniture among the window
    entry's units that it cites. Merging an item into another adds them.
  - Each array is sorted, stably from its merge order, by its items' ordering
    unit: the earliest unit, in reading order, holding one of its ordering
    places, else the earliest unit holding one of its citations. Items with no
    citation go last, in merge order. This replaces `_earliest` and `_sorted`.
  - The module docstring follows.

**Expected Outcome**

Re-merging the saved kept answers of the real runs, with no model request:

- IMNCI: the 182 chart sections follow their headings' reading order (121 out of
  it before), and the table of contents keeps the model's order, the left column
  then the right, with the Annex entries after those for pages 15 to 20.
- Pulaar: the 337 lesson blocks follow their headings' reading order (4 out of
  it before).
- For each other run, the arrays whose order changes are counted and explained.

**Self-Check**

As DEV-023's, with a scratch script that re-merges every run's saved answers and
counts, for each array of records, the items out of their headings' or first
units' reading order, before and after.

Evidence (2026-12-09, working tree on `0c46867` with DEV-023 to this step
uncommitted):

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`,
  `uv run interrogate src` (100%): passed, run outside the sandbox.
- `uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`:
  55 passed, 7 failed. One is DEV-023's. The six others assert the order this
  step replaces, all on the grades fixture: its table answer lists Grade 4's row
  before Grade 3's, and both rows are in the one table `u-p0000-002`, so they
  now keep the model's order (design **Merge** order, and its risk that a model
  listing one table's rows out of order is kept). The same holds for the
  "Reading", "Maths", "Gra" and "de" items of
  `test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`,
  which all cite cells of that table. The six:
  `test_project_fills_the_schema_without_pausing_and_load_drops_a_stale_domain`,
  `test_the_verifier_s_correction_is_kept_only_when_it_passes_every_check`,
  `test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`,
  `test_a_value_above_the_window_s_node_is_sent_back_with_the_way_down`,
  `test_a_unit_placed_inside_its_section_s_record_joins_the_section_s_window`
  and `test_answers_for_one_grade_merge_into_one_object_in_reading_order`.
- Scratch scripts `dev025_merge.py` and `dev025_compare.py` in
  `/private/tmp/claude-501/s/601625266135/scratchpad/` re-merge every run's
  saved kept answers on `pydelity-output/real-0.6.0d/default/` with the
  committed code (`git archive HEAD src` on `PYTHONPATH`; DEV-023 and DEV-024
  leave these merges unchanged) and with this step, no model request
  (`dev025_compare.txt` beside them). An item's start is the earliest unit cited
  by its first verbatim string, such as its heading. Items not at their place
  when sorted by start:
  - IMNCI chart sections: 121 of 182 before, 0 after.
  - Pulaar lesson blocks: 4 of 337 before, 0 after.
  - IRS W-9 instructions: 8 of 21 before, 0 after.
  - Wolof domains: 2 of 4 before and after, the same order. The first verbatim
    string is `part_heading`, which copies a part heading printed once for two
    domains, and the domains follow their `name` headings.
- IMNCI table of contents, both groups: the model's order, the left column then
  the right. In the first, the entries for pages 4 to 20 (left), then 20 to 69
  (right), then the Annex entries (pages 84 to 89). Before, the Annex entries
  came between the pages 14 and 15 entries.
- Other arrays reordered, each holding items of one table, now in the model's
  order: CAPS `skills_overview` (one array, row by row in place of the first row
  then the first column) and gpf_reading `descriptors` (two arrays, each code's
  P, M and E together in place of every P first). No array's order changes in
  the other runs.
- Objects, `domain_invalid` and `values_differ` are the same before and after in
  every run.

**Implementation Notes**

- `_identify` gives every item of an array of one answer its ordering places,
  records and verbatim strings alike: its own places that can identify it, and
  the places in page furniture among the window entry's units
  (`_Context.furniture`) that it cites. `_Object.ordering` and
  `_String.ordering` hold them. Merging objects adds them, and a verbatim string
  equal to a kept one in an array of strings adds its own.
- `_ordering_unit` replaces `_earliest`. `_sorted` sorts stably by it, so items
  in one unit keep their merge order. Items with neither ordering places nor
  citations go last.
- For Tester: the six tests above need their expected order changed, or a
  fixture whose answer lists the rows in order. No test covers items of
  different units out of the model's order, items of one unit kept in the
  model's order, page furniture of the window ordering an item and of the
  context not, a record above the target sorting at its record heading, or items
  with no citation last.
- For Documenter: the projection guide's array order changes.

---

### DEV-026 — Proposal rules for text printed twice and headings of lists and tables

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-052, AC-053`

**Goal**

Add the two rules to the domain schema proposal's default instructions, which
its verifier also follows (design **Proposal rules**, decision 13). Design build
step 10.

**Affected Area**

- `MODIFY` `src/pydelity/proposing/prompts.py` (`proposer_instructions`): two
  paragraphs after "Text to copy." and before "Other text.", in both the PDF and
  the text form. `mapper_instructions` does not change. `PROMPT_VERSION` stays
  as it is. Proposed wording, for the user's review with this plan:
  - "Text printed more than once. When the document prints the same content in
    more than one language, give each language its own field for every text it
    prints in that language, such as one field per language named for the
    language. This holds for every field, list and record, not only for titles,
    so that no field holds the text of two languages. When the same value is
    printed in more than one place, say in the field's description which printed
    place fills it and whether a printed label before or around the value is
    part of the value. This does not take a field away. A value printed in more
    than one place keeps a field in each record type it belongs to, such as a
    label printed on each page of a record and again in an overview table."
  - "Headings of lists and tables. Give each heading printed above a list or
    table a field of its own on the object that holds the list or table, outside
    the list's or table's items, so that no item has to hold the heading. Make
    it a string with "x-verbatim": true. A heading that already fills a field
    outside the items, such as the title of the record that holds the list or
    table, gets no second field. A heading whose section prints text of its own
    before its list, table or subsections, such as an introduction, titles a
    record of its own. It stays that record's title and gets no field on the
    object that holds the list or table."

**Expected Outcome**

`proposer_instructions(None)` and `proposer_instructions(None, as_text=True)`
hold both paragraphs between "Text to copy." and "Other text.", so the
proposal's verifier rules hold them too. `mapper_instructions(None)` is
unchanged. Neither paragraph names a language, document type or writing
direction.

**Self-Check**

From the repository root: `uv run ruff check src`,
`uv run ruff format --check src`, `uv run ty check`, `uv run interrogate src`,
`uv run pytest tests/pydelity/proposing --doctest-modules src/pydelity/proposing -q`,
and
`uv run python -c "from pydelity.proposing.prompts import proposer_instructions as p; print(p(None))"`
to read the paragraphs in place. Then `KEEP_GOING=1 just test` and `just build`
before the handoff to Tester.

Evidence (2026-12-10, working tree on `d56c87e` with this step uncommitted):

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`,
  `uv run interrogate src` (100%): passed, run outside the sandbox.
- `uv run pytest tests/pydelity/proposing --doctest-modules src/pydelity/proposing -q`:
  53 passed.
- Printing `proposer_instructions(None)` and
  `proposer_instructions(None, as_text=True)`: each holds "Text printed more
  than once." and "Headings of lists and tables." once, in that order, between
  "Text to copy." and "Other text.", word for word as approved.
  `mapper_instructions(None)` holds neither. The proposal's verifier takes its
  rules from `proposer_instructions(None, as_text=as_text)`
  (`proposing/llm.py`), so it holds both. Neither paragraph names a language,
  document type or writing direction.
- `KEEP_GOING=1 just test`: 535 passed and 7 failed in the tests, 94 passed and
  1 skipped in the docstring examples. The 7 are the tests DEV-023 and DEV-025
  list as asserting the rules they replace
  (`test_a_value_copied_from_a_page_tab_cites_it_and_records_citing_a_tab_stay_apart`,
  and the six on the grades fixture's order). No other test fails.
- `just build`: the wheel and sdist built, `twine check --strict` passed and the
  description is within 512 characters.

**Implementation Notes**

- The module docstring says the instructions ask for a field per language and a
  field outside a list's or table's items for its heading.
- For Tester: no test checks either paragraph. The real runs for `AC-055` use
  fresh output folders or `overwrite`, since the instructions are in no
  fingerprint and a folder made before this step reuses its saved proposal.
- For Documenter: the domain schema guide's description of the default
  instructions gains both rules.

---

### DEV-027 — Whole-record windows that fill the schema from the root

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-001, AC-002, AC-003, AC-004, AC-008, AC-011, AC-012, AC-016, AC-017, AC-026, AC-056`

**Goal**

Replace per-section windows with one window per top-level outline section, cut
by the size limit, each filling the schema from its root, and remove every rule
that served only the small windows (design **Placement and windows**,
**Requests**, **Checks**, **Merge**, decisions 1, 5, 6 and 12; Build Plan step
11). The files change together so that the package keeps working.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/places.py`:
  - `make_windows` groups the sent units, of the reading flow and of page
    furniture, by top-level section (the first ID of `section_path`, a top-level
    heading's own ID, or none before the first heading), wherever the reading
    order puts them. A group within `max_output_tokens // 2` printed characters
    is one window. A larger group is cut into runs that start at its first unit
    and at each section's heading unit (an outline node's unit), runs fill
    windows in order, and a run over the limit on its own is cut between units,
    a unit over the limit being a piece by itself. It takes the limit as a
    parameter and no longer reads the notes.
  - Window IDs: `section:<top-level heading unit id>` or `before_first_heading`,
    with `#<n>` when the group is cut. Windows are ordered by their first unit.
  - Context: the reading flow's heading units named in the `section_path` of the
    window's first unit of the reading flow that the window does not hold, in
    reading order, then the page furniture on its units' pages that it does not
    hold.
  - `Window` keeps `chars`, `chunk`, `chunks`, `context`, `id`, `nodes` (each
    unit's node, left out for the root) and `units`.
  - Removed: `_window_entries`, `_own_entry`, `_holds`, `_record_headings`,
    `_record_nodes`, `_window_records`, `_nearest_records`, `_keyed_items`,
    `_holding_items`, `_items_paths`, `_defs_items`, `_defs_entry`,
    `_ref_entries`, `_ref_links`, `_Layout` (or its `keyed` and `records`),
    `_chunks`, `WINDOW_CHARS`, `_Entry.heading_path`, the `Window` fields
    `entry`, `entry_units`, `heading_path`, `headings`, `path` and
    `record_headings`, and the module docstring's paragraphs on them.
- `MODIFY` `src/pydelity/projecting/prompts.py`: the window text loses the node
  and heading path lines; the piece line names the top-level section's windows;
  `_ANSWER`, `_CITING`, `_EVIDENCE` and `_FILLING` say what design **Requests**
  lists and drop the way down, neighboring records' headings, record headings
  above the node and the required fields of records only the window gives; the
  module docstring follows.
- `MODIFY` `src/pydelity/projecting/validators.py`: one walk from the root with
  no target. `shape` reports the walk's problems and the missing key fields of
  items of arrays told apart by key fields. `citations` covers every record but
  the root. Removed: `_answer_value`, `_leads_to`, the `target` parameter of
  `_walk`, `_tree`, `_trial`, `_choose`, `_walk_record`, `_walk_array` and
  `_copy_or_quote`, `Cited.target`, `_Walk`'s `path`, `targets`, `outside`,
  `key_fields`, `holders`, `complete` and `own_items`, `AnswerWalk`'s `outside`,
  `holders` and `own_items`, `_holding_records`, `_holder_headings`,
  `_heading_failures`, `array_record_headings`, `_unfilled_failures`,
  `_OwnItem`, and the docstring passages on them. `walk_answer` loses `path`.
  The fill keeps `EmptyValue`, `empty_values`, `_empty_value`, `_empty_objects`,
  `_required_object` and `_Walk.missing`. `_allows_empty` and `_Walk.empty` go
  too if the required send-back was their only use.
- `MODIFY` `src/pydelity/projecting/merging.py`: an item's identifying places
  are its own places in the window's units or the heading units of its context,
  never page furniture. Its ordering places are those in the window's units and
  the page furniture among them that it cites. `_Context`'s `own_units`,
  `headings` and `record_headings` become one set of identifying units; the
  `array_record_headings` import and the docstring's passages on the target go.
- `MODIFY` `src/pydelity/projecting/schemas.py`: `WindowInputs` without
  `heading_path` and `target`; `WindowAnswer.value` described as the root filled
  from the window.
- `MODIFY` `src/pydelity/projecting/projection.py`, `agents.py` and `llm.py` as
  these need: `make_windows` with the limit, `walk_answer` without `path`,
  `WindowInputs` without the removed fields, the `WINDOW_CHARS` import gone.
  `window_request_sizes_before_notes` keeps its current rule until DEV-028.
- `MODIFY` `artifacts/next_cycle_inputs.md`: the user's four items this rework
  does not fix (design **Context**) under **Pushed to later steps**.

**Expected Outcome**

Projection plans whole-record windows from a run's saved `document.json` and
`schema_notes.json`, sends each with the instructions for filling the schema
from the root, checks and merges the answers by the new rules, and nothing in
`src/` names a removed function, field or constant. On the 11 runs of the
record-window test (`pydelity-output/real-0.6.0e/records/`), with no model
request:

- every window holds units of one top-level section, at most 64,000 printed
  characters unless it is one unit, and is cut only before a heading unit except
  inside a run over the limit;
- the windows match the test's, except where the test grouped only consecutive
  windows (design **Risks**: Afrikaans, Pulaar, W-9);
- for each window whose units equal a test window's, the test's saved answer
  passes or fails the new checks as listed, and re-merging those answers gives
  the test's `domain.json` objects and issues, with the two Pulaar sessions of
  PDF pages 54 and 55 joined (338 to 336).

The step's effect shows on a real run, which the user makes (`AC-038`,
`AC-055`). The estimate's projection line still uses the old pricing until
DEV-028, with the new window count.

**Self-Check**

From the repository root: `uv run ruff check src`,
`uv run ruff format --check src`, `uv run ty check`, `uv run interrogate src`,
`uv run pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`
(Tester's tests of the removed rules and per-section windows are expected to
fail and are listed), a search of `src/` for every removed name and for private
names with no caller, and a scratch script (outside the repository) that plans
the windows of the 11 test runs, compares them with the test's windows (rebuilt
with the test script on the committed code), and runs the new checks and merge
on the test's saved answers for the windows that match.

Evidence (2026-12-10, working tree on `3f17d9f` with this step uncommitted; the
tools run from `.venv/bin`, since the sandbox blocks uv's cache):

- `ruff check src tests`, `ruff format --check src` (92 files), `ty check` and
  `interrogate src` (100%): passed.
- `pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`:
  39 passed, 16 failed. `pytest --doctest-modules src`: 83 passed, 1 skipped.
  The whole suite: 522 passed, 26 failed. Each failure asserts a removed rule or
  the per-section windows:
  - Removed rules (10, `test_projection.py`): the way down
    (`test_a_value_above_the_window_s_node_is_sent_back_with_the_way_down`), the
    holding record's heading
    (`test_the_record_holding_a_list_takes_its_heading_and_a_record_above_it_does_not`),
    the record-heading citation and the nearest records' headings in context
    (`test_a_page_tab_fills_a_week_but_a_lesson_above_a_window_must_cite_its_heading`,
    `test_a_record_above_a_nested_window_joins_its_record_through_the_heading_it_cites`,
    `test_contents_before_a_lesson_s_heading_must_cite_a_lesson_heading_from_ref`,
    `test_a_lesson_above_a_window_joins_by_its_own_heading_not_a_parent_heading_cited`,
    `test_a_section_before_its_keyed_record_s_heading_gets_it_as_context_and_joins_it`,
    `test_a_window_inside_keyed_records_sees_the_records_around_it_and_gives_their_key`),
    the required send-back
    (`test_an_illustration_only_its_window_gives_is_sent_back_for_its_description`)
    and chunk windows
    (`test_records_of_a_window_cut_into_chunks_are_not_sent_back_and_join_by_its_heading`,
    which also patches the removed `WINDOW_CHARS`).
  - Per-section or `part:` windows and answers keyed by their IDs (6,
    `test_projection.py`):
    `test_each_unit_goes_to_its_most_specific_entry_and_the_report_says_why_it_is_left`,
    `test_lists_of_values_from_several_windows_are_combined_in_reading_order`,
    `test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`,
    `test_items_follow_the_units_they_start_in_and_not_a_heading_cited_from_context`,
    `test_a_unit_placed_inside_its_section_s_record_joins_the_section_s_window`
    and
    `test_furniture_placed_by_its_own_entry_is_sent_once_and_is_context_on_its_pages`
    (the masthead's window is now `before_first_heading`, as the furniture's
    `section_path` is empty).
  - Request or window counts that fall as sections share a window (10):
    `test_cli.py`
    (`test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment`,
    `test_overwrite_with_no_pause_replaces_a_proposed_schema_that_is_not_json`,
    both cases of
    `test_no_plain_text_makes_no_plain_versions_and_leaves_them_out_of_the_estimate`
    and of
    `test_verify_adds_a_verifier_request_for_each_step_and_to_the_estimate`),
    `pipeline/test_runner.py`
    (`test_run_json_records_each_step_its_pages_cost_and_review_issues`,
    `test_a_rerun_with_unchanged_inputs_reuses_everything`) and
    `report/test_html.py`
    (`test_report_shows_projection_s_domain_coverage_and_review_issues`,
    `test_a_page_no_verifier_reviewed_says_so_in_the_report`).
- A search of `src/` finds no removed function, field or constant
  (`heading_path` remains only on `CoverageSection` and in `proposing/`), and no
  private name in `projecting/` without a caller.
- The scratch scripts (outside the repository) rebuilt the test's windows with
  `pydelity-output/experiments/record_windows.py` on `git archive HEAD src`,
  then planned the 11 runs with this step's code (limit 64,000):
  - Every run: each placed unit, of the reading flow and of page furniture, is
    in one window; window IDs are unique; no context holds a window's unit; no
    window of more than one unit passes the limit; CAPS's and gpf_reading's cuts
    start at heading units (`u-p0059-006`, `u-p0131-005`).
  - New windows equal to a test window in units, context and nodes, of the new
    count (the test's count): BLS 16 of 16 (16), IMNCI 16 of 16 (16), Arabic 2
    of 2 (2), Chinese 2 of 2 (2), gazette 3 of 3 (3), Afrikaans 24 of 26 (32),
    CAPS 7 of 9 (9), gpf_reading 14 of 16 (16), Pulaar 388 of 400 (397), W-9 3
    of 4 (5), Wolof 4 of 7 (6). The others differ for four reasons, each the
    design's rule against a shortcut of the test: the reading order returns to
    an earlier top-level section (Afrikaans; Pulaar, PDF pages 53 to 55); the
    test grouped neighboring top-level sections whose headings print the same
    text (Pulaar's "Lecture L1" on PDF pages 145 and 159, Wolof's three
    "PLANIFICATION DES APPRENTISSAGES"); the limit is 64,000 where the test used
    60,000 (CAPS, gpf_reading); and W-9's form furniture with its own entry
    joins its top-level section's window in place of a `part:` window.
  - The new checks on the test's saved answer for each of the 479 equal windows:
    no failure.
  - Merging every run's saved answers with this step's merge over the test's
    windows: 10 runs give the test's `domain.json` value with the same conflicts
    (none) and `domain_invalid` issues (Wolof's one, none elsewhere). The five
    runs whose windows all equal the test's give the same value over the new
    windows too. Pulaar's sessions go from 338 to 336 and its activities from
    488 to 487: "Séance 3" of "Lecture L1 : Compréhension à l'audition (L1)"
    takes its activity's continuation from the next window, and "Séance 1" of
    "Lecture L2" joins its other part, each through the heading both cite.

**Implementation Notes**

- `_allows_empty` and `_Walk.empty` went with the required send-back, their only
  use. `Placement.entry`, `_Entry.id` and `_Entry.heading_path` went too, as
  they served only the window entries.
- The window's text and `WindowInputs` change, so every saved answer of an
  earlier run is asked again. `PROMPT_VERSION` stays 1, as the design says.
- For Tester: the 26 tests above assert the replaced behavior. A unit's
  top-level section comes from its own `section_path`, so a furniture unit with
  an empty one goes to `before_first_heading`.
- For Documenter: the projection guide's description of windows, the answer and
  the merge's identifying and ordering places changes with this step.

---

### DEV-028 — Projection's estimate for whole-record windows

`Status`: `DONE` `Depends On`: `DEV-027` `Acceptance`: `AC-024`

**Goal**

Price projection's windows the way their requests are sent: each answer from its
window's printed characters, and the part every window sends alike as a cache
read after the first wave of concurrent requests (design **Pipeline** estimate,
decision 14; Build Plan step 12).

**Affected Area**

- `MODIFY` `src/pydelity/costs/pricing.py`: `price_usage` takes
  `cache_read_tokens` and prices them as `genai-prices` does, or at
  `advanced.models`' `cache_read_usd_per_mtok` (the input price when unset).
- `MODIFY` `src/pydelity/costs/budget.py`: `WindowRequestSize` gives a window's
  shared characters and its own characters apart, with its printed characters
  and whether its answer is saved. `estimate_projection` prices the shared part
  at the input price for the first `concurrent_requests` windows asked and as a
  cache read for the others, the window's own text at the input price, and the
  output at one token per printed character plus `TYPICAL_WINDOW_OUTPUT_TOKENS`
  (1,000), up to `max_output_tokens`. The verifier, when on, is priced the same
  way with the answer added to its input and an answer as long. The request
  count is unchanged. `TEXT_CHARS_PER_OUTPUT_TOKEN` stays for extraction.
- `MODIFY` `src/pydelity/projecting/projection.py`: `window_request_sizes` gives
  the shared and own parts. `window_request_sizes_before_notes` counts windows
  from `document.json` by the window rules, with every unit of the reading flow
  placed and no page furniture sent, and before `document.json` exists cuts the
  text layer's printed characters into windows of `_TYPICAL_WINDOW_CHARS`
  (6,400, from the test's runs). `_TYPICAL_FORM_CHARS` and
  `_WINDOW_TEXT_CHARS_PER_PRINTED_CHAR` stay only if this rule still uses them.
- `MODIFY` `src/pydelity/pipeline/runner.py` only as the new signatures need.

**Expected Outcome**

`pydelity.estimate` gives a projection line priced by the new rule. On the 11
test runs, with no model request, each run's estimate is compared with its
projection spend in its `cost.jsonl` (54.70 USD in all); the design expects
about 58 USD in all, between 0.69 and 1.69 of each run's spend. The estimates
before the notes and before `document.json` exist give a plausible window count
for each run.

**Self-Check**

The DEV-027 checks, `uv run pytest tests/pydelity/costs -q` and the pipeline
tests that read the estimate (failures that assert the old pricing listed), the
doctests of `costs/`, and a scratch script that runs the estimate on copies of
the 11 test runs (whole, without `schema_notes.json`, and without
`document.json`) and prints each estimate beside the run's projection spend.

Evidence (2026-12-10, working tree on `8a91c3d`, DEV-027's commit, with this step
uncommitted; the tools run from `.venv/bin`, and `just` outside the sandbox, which
blocks uv's cache):

- `ruff check src tests`, `ruff format --check src` (92 files), `ty check` and
  `interrogate src` (100%): passed.
- `pytest tests/pydelity/costs tests/pydelity/projecting --doctest-modules src/pydelity/costs src/pydelity/projecting -q`:
  66 passed, 16 failed, the 16 DEV-027 lists. The new `price_usage` example
  (1,000,000 cache-read tokens on `anthropic:claude-opus-5-5`, 0.2 USD) passes.
- `KEEP_GOING=1 just test`: 522 passed, 26 failed, the same 26 DEV-027 lists;
  docstring examples 83 passed, 1 skipped. No test asserts projection's old
  pricing, so none fails for this step.
- `just build`: the wheel and sdist built, `twine check --strict` passed and the
  description is within 512 characters.
- A scratch script (outside the repository) estimated projection on the 11
  record-window test runs with the default settings (Opus 5.5, 8 concurrent
  requests, no verifier), from an empty output folder holding only
  `document.json`, and set each beside the run's projection spend in its
  `cost.jsonl` (54.70 USD in all):

  | Run | Spent | Estimate (windows) | Before notes (windows) | Before `document.json` (windows) | No schema yet |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | Afrikaans | 11.55 | 6.63 (26) | 6.60 (27) | 4.79 (18) | 4.00 |
  | BLS slides | 0.73 | 0.70 (16) | 0.68 (16) | 0.17 (1) | 0.18 |
  | CAPS | 5.54 | 6.96 (9) | 6.95 (10) | 7.05 (32) | 6.93 |
  | gpf_reading | 7.51 | 9.76 (16) | 9.88 (17) | 9.77 (43) | 9.21 |
  | Pulaar | 17.96 | 18.40 (400) | 18.14 (400) | 8.26 (37) | 8.03 |
  | IMNCI | 6.60 | 5.03 (16) | 4.96 (16) | 4.34 (20) | 4.41 |
  | W-9 | 0.98 | 1.15 (4) | 1.14 (4) | 1.16 (5) | 1.08 |
  | Arabic | 0.21 | 0.32 (2) | 0.27 (1) | 0.30 (2) | 0.34 |
  | Chinese | 0.19 | 0.18 (2) | 0.13 (1) | 0.13 (1) | 0.16 |
  | Gazette | 0.27 | 0.17 (3) | 0.12 (2) | 0.06 (1) | 0.07 |
  | Wolof | 3.17 | 2.25 (7) | 2.24 (7) | 2.15 (9) | 2.14 |
  | All | 54.70 | 51.55 | 51.10 | 38.17 | 36.57 |

  The estimate is 0.57 to 1.48 of each run's spend, 0.94 in all, where the
  design expected about 58 USD, 0.69 to 1.69. Pricing the test's own windows
  (rebuilt as in DEV-027) by the new rule gives 51.66, so the gap with the
  design's figure comes from counting input at `PROMPT_CHARS_PER_TOKEN`, not from
  the new windows. The runs spent more than the estimate where their answers
  took more than one output token per printed character (Afrikaans 1.38, Wolof
  1.36, IMNCI 1.19), where answers were sent back (Afrikaans 7), and on cache
  writes, which Anthropic charges at 1.25 times the input price and the estimate
  prices at the input price. They spent less where answers took about half a
  token per printed character (CAPS, gpf_reading, W-9).
- The same estimate with the verifier on: IMNCI 10.86 USD for 5.03 and 96
  requests at most for 48; Pulaar 39.72 for 18.40, and 2,400 for 1,200.
- Before the notes, the windows follow the run's within one or two (an entry
  that leaves units out, or page furniture with its own entry, changes the
  count). Before `document.json`, the count comes from the text layer, and is
  far off for documents of many small top-level sections (BLS 1 for 16, Pulaar
  37 for 400) and for long ones (gpf_reading 43 for 16).

**Implementation Notes**

- `price_usage` and the budget's `_price` take `cache_read_tokens`, 0 unless
  given, counted inside `input_tokens` as `genai-prices` and `_config_price`
  count it. No cache write is priced.
- The verifier's request is priced with the projector's shared length; its
  instructions run about 1,350 characters longer (Pulaar, IMNCI, W-9).
- Constants: `TYPICAL_WINDOW_OUTPUT_TOKENS` is 1,000 (design). Measured on the
  11 runs' new windows: `_TYPICAL_WINDOW_CHARS` is 7,800, the middle of the
  runs' average window (the design's 6,400 came from the test's windows);
  `_TYPICAL_FORM_CHARS` is 40,000 (forms ran from 13,000 to 133,000 characters,
  about 41,000 in the middle; it was 8,000); `_WINDOW_TEXT_CHARS_PER_PRINTED_CHAR`
  stays 4 (2.2 to 19, about 3.8 in the middle), now used only before
  `document.json` exists. Before the notes, each window's text is measured with
  `window_request`.
- `_window_limit` gives `max_output_tokens // 2` to both `plan_projection` and
  the count before the notes.
- For Tester: no test checks projection's estimate by amount. The estimate tests
  can use `price_usage` with cache reads, the first `concurrent_requests` windows
  asked at the input price, and one output token per printed character plus
  1,000.
- For Documenter: the costs guide's description of projection's estimate
  changes, with its cache reads.

---

### DEV-029 — Records one answer gives apart stay apart, and windows follow the reading flow

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-009, AC-010, AC-011, AC-012`

**Goal**

Keep apart the records one answer gives apart, keyed or not, and order windows,
and so the merge, by their first unit of the reading flow (design **Placement
and windows**, **Merge**, decisions 1, 6 and 12; Build Plan step 13). No
prompt, answer form, fingerprint, answer file or estimate changes, so no saved
answer is asked again.

**Affected Area**

- `MODIFY` `src/pydelity/projecting/merging.py`:
  - `_groups`: a record told apart by key fields joins the first group whose
    key values equal its own and that holds no item from a window the record
    came from, else it starts a group. The `keyed` map holds every group with a
    key, in order, and each group tracks its windows, keyed or told apart by
    places.
  - `_settle` and its call in `merge_answers` go: merging one answer alone joins
    nothing, so the first answer's arrays are kept as given.
  - The module docstring and the docstrings of `_Group`, `_groups` and
    `_merge_items` say that items one answer gives apart are never one item, for
    every array, and drop "within and across answers".
- `MODIFY` `src/pydelity/projecting/places.py`: `make_windows` sorts windows by
  the reading-order position of their first unit of the reading flow, or of
  their first unit when they hold none. Its docstring and the module docstring
  say so.
- `MODIFY` `docs/src/content/docs/reference/projection-checks.md`, regenerated
  with `just docs-reference` from the changed docstrings, so CI's check for
  stale generated pages passes. No other page changes.

**Expected Outcome**

Re-merging the saved answers of the real runs in
`pydelity-output/real-0.6.0f/default/` offline, with no model request:

- Afrikaans: both video cards of week 4 (1.12 and 1.13) and of week 5 (1.15 and
  1.16) are objects in `domain.json`, with `$n` IDs where their titles are
  equal; objects go from 893 to 895 and the four `values_differ` issues on the
  cards go (4 conflicts to 0).
- Japanese gazette: window `section:u-p0000-004` sorts before
  `section:u-p0000-016`, so `domain.json`'s root lists 政令 before 告示.
- W-9: its window order changes and its `domain.json` value stays the same.
- Every other run: the same `domain.json` value, objects and issues as now.

A run folder made before this step keeps its `domain.json` until it and
`domain_coverage.json` are deleted (Afrikaans), or until a moved window changes
`domain.json`'s fingerprint (gazette, W-9); the next run then merges the saved
answers again with no request.

**Self-Check**

From the repository root: `ruff check src tests`, `ruff format --check src`,
`ty check`, `interrogate src`,
`pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`
(any test asserting the merge of equal keys within one answer, or the old
window order, listed), `just docs-reference` with a diff showing only the
changed docstring passages, a search of `src/` for `_settle` in `projecting/`
and for private names with no caller, and a scratch script (outside the
repository) that plans the windows of each run in
`pydelity-output/real-0.6.0f/default/` from its `document.json` and
`schema_notes.json`, merges its saved window answers with this step's code and
compares the window order, `domain.json` value, object count and issues with
the run's saved `domain.json`.

Evidence (2026-12-10, working tree on `9f13966` with this step uncommitted; the
tools run from `.venv/bin`, and uv outside the sandbox, which blocks uv's
cache):

- `ruff check src tests`, `ruff format --check src` (92 files), `ty check` and
  `interrogate src` (100%): passed.
- `pytest tests/pydelity/projecting --doctest-modules src/pydelity/projecting -q`:
  54 passed. The whole suite (`pytest -q`): 548 passed. `pytest --doctest-modules
  src -q`: 84 passed, 1 skipped (the new `_groups` example included). No test
  asserts the merge of equal keys within one answer or the old window order, so
  none fails.
- `python scripts/generate_reference_docs.py`, then
  `uv run --locked prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (the `docs-reference` and `lint-markdown` recipes' commands): only
  `docs/src/content/docs/reference/projection-checks.md` changes, with the new
  merge bullet, the reworded key-field bullet and the window-order paragraph.
  `prek run markdownlint-cli2` on it: passed.
- `src/pydelity/projecting/` names `_settle` nowhere. No private name there is
  left without a caller (`_holds_records` and `_merge_items` keep theirs in
  `_combine`; `_window_position` is called by `make_windows`). Removed:
  `_settle` and its call in `merge_answers`. Added: `_window_position`.
- A scratch script (outside the repository) copied each run of
  `pydelity-output/real-0.6.0f/default/` (12 runs, gpf_math included) with its
  `document.json`, `schema_notes.json` and `projection/`, planned projection
  with the run's own settings (every window found its saved answer, no request)
  and merged the saved answers, once with `9f13966`'s code and once with this
  step's. The merge with `9f13966`'s code gives each run's saved `domain.json`
  (value, object IDs, answer order). This step's code changes three runs:
  - Afrikaans: 893 objects to 895 and 4 `values_differ` issues to 0. Week 4's
    cards 1.12 (`u-p0083-007`) and 1.13 (`u-p0083-014`) and week 5's 1.15
    (`u-p0105-012`) and 1.16 (`u-p0105-018`) are each their own object, with
    `$n` 1 and 2 under the title they share, each with its own series label,
    code and citations.
  - Gazette: windows go `before_first_heading`, `section:u-p0000-004`,
    `section:u-p0000-016` (`section:u-p0000-016` was second), and the root's
    properties go `issue`, `cabinet_order_category`, `notice_category`,
    `other_text`, so 政令 comes before 告示. Its 10 objects and value are the
    same.
  - W-9: windows go `before_first_heading`, `section:u-p0000-002`,
    `section:u-p0000-044`, `section:u-p0002-014` (`section:u-p0000-044` was
    first). Its value, objects and issues are the same.
  - The other 9 runs: the same windows, value, objects and issues.

**Implementation Notes**

- `_groups` keeps, for each key, the groups with that key in order, and a record
  with key fields joins the first of them that holds no item from its windows.
  Every group now records the windows of all its records, keyed or not.
- For Tester: the design's tests for this step are the Afrikaans case (two
  records with equal key values in one answer, and a later answer's record
  joining the first of them) and a window whose page furniture lies on a page
  before its first unit of the reading flow. The `_groups` doctest shows the
  first case on bare objects.
- For Documenter: `guides/projection.md` should say that items whose key fields
  are equal merge only across answers, and that windows merge in reading order.
  The generator's `projection_checks_page` takes paragraphs 1 to 4 of
  `places.py`'s module docstring. Since DEV-027 the fourth was the lead-in
  "A window's context is what its request gives besides its units:" with its
  list cut off, and the page already showed it with nothing after it. With this
  step the fourth is the window-order paragraph, so the page shows that and no
  longer shows the dangling lead-in. The context list is still left off the page.

---

## Plan Notes

- Names to approve with this plan (scope **Constraints**, design **Decision**):
  the step noun `projection`; the settings `advanced.projection.*` and
  `schema_only` (`--schema-only`/`-so`); the files `domain.json` and
  `domain_coverage.json`; the folder `projection/` with answer files
  `window-<16 hex digits>.json`; `project`/`aproject`; `Config.projection_model`
  and `Config.verify_projection`; the agent `projector`; `ProjectionError`; the
  checks `shape`, `places`, `citations`, `verbatim` and the issues
  `values_differ`, `domain_invalid`.
- Out of this plan: the reference pages, guide, sidebar and README (`AC-031`,
  `AC-032`) are Documenter's, including the generator script's new pages; the
  tests, the stand-in's projection route and canned answers (`AC-033`) are
  Tester's; `AC-037` is the user's acceptance of real runs. `AC-034`, `AC-035`
  and `AC-036` apply to every step.
- Self-checks run `ruff`, `ty` and `interrogate` directly rather than
  `just lint`, because `just lint` regenerates the reference pages, which are
  Documenter's. `just test` and `just build` are run before the handoff to
  Tester.
- Real runs use the user's API keys only with their go-ahead and record estimate
  and spend.
- Completion (2026-12-07, working tree on `928ebac` with DEV-007 uncommitted):
  every step is `DONE`. `KEEP_GOING=1 just test`: 325 passed, 170 failed, the
  same failures DEV-006 records (152 `ProjectionError` from the stand-in's
  missing projection route, 18 asserting the step list, estimate lines or the
  stand-in's message from before projection); doctests 70 passed, 1 skipped.
  `just build`: passed (`twine check --strict`). `just test` and `just build`
  ran outside the sandbox, which blocks uv's cache. Not run: the real Anthropic
  run of `irs_form_1040a_1965_scan.pdf` (estimated about $1.24 for a fresh
  `--no-pause` run), which waits for the user's go-ahead, so the sizing
  constants in DEV-006's notes are unmeasured. For Tester: the stand-in needs a
  projection route and canned window answers (`AC-033`); the scratch stand-in
  used here answers a window by copying its first two units into `other_text`
  and passes every verifier request.
- Recovery frame 1
  (`Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).`,
  from `TESTING`): corrected within DEV-004's approved intent, so no reapproval.
  DEV-004 was reopened, fixed and is `DONE` again with its evidence; every step
  is `DONE` and the plan is `COMPLETE`. No rerun is needed before `TESTING`,
  since no other completed work depends on the change; the frame is popped and
  Tester resumes its suspended full assessment.
- Recovery frame 1 (design rules for object nodes and `anyOf`, from
  `REVIEWING_IMPLEMENTATION`, owner `ARCHITECTING`, rerun through `TESTING`):
  Developer reruns against the revised design. The design changes behavior
  (every fitting `anyOf` choice, the closest choice, records wherever they sit,
  `null` giving way, a nullable `schema_path`), so DEV-008 is added and the plan
  is `PROPOSED` again. DEV-001 to DEV-007 keep their status and evidence. Their
  notes on the replaced rules point to DEV-008.
- Recovery frame 1 (final review
  `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-001`
  to `#F-005`, from `REVIEWING_FINAL`, owner `ARCHITECTING`, rerun through
  `DOCUMENTING`): Developer reruns against the revised design, which changes
  projection's windows, checks and merge and adds work items 10 and 11 (`AC-041`
  to `AC-050`). DEV-009 to DEV-017 are added and the plan is `PROPOSED` again.
  DEV-001 to DEV-008 keep their status and evidence; their notes on the replaced
  rules point to the new steps. DEV-012 and DEV-013 depend on no new step, so
  they may run before DEV-009 to DEV-011 if the user prefers.
- Names to approve with this revision (design **Decision**): the issue names
  `window_uncited` (DEV-011) and `pages_as_text` (DEV-014), the output fields
  `ranges` in `pdf_survey.json` (DEV-015) and `windows` in chain answer files
  (DEV-016), and `ProviderError.context_window_exceeded` (DEV-013). No setting,
  CLI option, file or folder is added.
- No step of this revision sends a real model request. Self-checks use local
  stand-ins. Real runs for `AC-038` and `AC-046` are the user's, with their API
  keys and go-ahead.
- Approval (2026-12-08): the user approved this revision and its new names, and
  asked for DEV-012 and DEV-013 first, together in one stepwise pause, then
  DEV-009 onward. Every `PROMPT_VERSION` and output `schema_version` stays at 1
  for every step of this revision.
- Project references loaded: `NONE` (`.standards/project-references/developer/`
  does not exist).
- Completion of this revision (2026-12-08, working tree on `324b19a` with
  DEV-017 uncommitted): DEV-009 to DEV-017 are `DONE` and the plan is
  `COMPLETE`. `KEEP_GOING=1 just test`: 506 passed, 10 failed; doctests 84
  passed, 1 skipped. `just build`: passed. The ten failures are Tester's tests
  that assert the rules this revision replaced: five in `test_projection.py`,
  and `test_runner`'s, `test_html`'s, `test_cli`'s and `test_verification`'s
  runs, which now list a `window_uncited` issue (DEV-011's notes), and
  `test_survey.py::test_profile_owns_other_dedupes_kinds_and_converts_region_boxes`,
  which calls `build_survey` without `ranges` (DEV-015's notes, also the one
  `ty` diagnostic). Each step's Implementation Notes list the new paths that
  need tests, and the stand-in switches the scratch runs patched in place of a
  stand-in option. Not run: real model requests (`AC-038`, `AC-046`), which are
  the user's, with their API keys and go-ahead. Recovery frame 1 stays active
  with `RerunThrough` `DOCUMENTING`, so Developer hands off forward to Tester.
- Recovery frame 2 (implementation review, third pass,
  `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-006`
  and `#F-007`, from `REVIEWING_IMPLEMENTATION`, owner `DEVELOPING`, resume at
  `REVIEWING_IMPLEMENTATION`): both defects fall within approved steps, so no
  reapproval. DEV-011 is reopened for `#F-006`: `domain.json` `objects` take
  each object's `schema_path` from the walk of the filled value, where
  `required` counts, as validation does. DEV-015 is reopened for `#F-007`: a
  range's kept answer is clipped to its pages before it joins the survey so far,
  and the failures clipping hides go on the review list. Stepwise pauses apply:
  DEV-011 first, then DEV-015. Every other step keeps its status and evidence.
  Tester then adds tests for both (the review notes neither has one) before the
  frame can resume Reviewer.
- DEV-011's `#F-006` correction is `DONE` (2026-12-09). The finding also asked
  to check that an array's `x-key` is read from the right choice. It is not, for
  `anyOf` record kinds that key one array differently, and the design's
  **Walking an answer** fixes that rule, so it goes to Architect as recovery
  frame 3 (DEV-011's correction evidence holds the case). DEV-015 stays
  `PENDING` and resumes after the frame returns.
- Recovery frame 3 returned (2026-12-09, `RESUME` from `ARCHITECTING`, design
  commit `e18ec52`): Suspended Assignment 1 is restored. The revised **Walking
  an answer** and **Merge** change how DEV-011's merge keys arrays, so DEV-011
  is reopened for its frame 3 correction within its approved intent (keep apart
  the items the model gave apart), with no reapproval. The walk keys an array by
  fields only when all its array nodes give the same `x-key` naming fields, and
  every other array item is told apart by places, which the `citations` check
  also reads. The merge keeps key fields for arrays merged at one location only
  while every one that holds a record has the same key fields. DEV-015 stays
  `PENDING` for `#F-007` after DEV-011, under stepwise pauses.
- DEV-015's `#F-007` correction is `DONE` (2026-12-09). Every step is `DONE` and
  the plan is `COMPLETE` (full completion: `KEEP_GOING=1 just test` 529 passed,
  doctests 87 passed and 1 skipped, `just build` passed). Recovery frame 2's
  corrections are done. Tester must rerun before Reviewer resumes: neither
  `#F-006` nor `#F-007` has a test, and DEV-011's frame 3 correction changes
  array keys, the merge and `citations` (each correction's notes list what is
  untested). So frame 2's `RerunThrough` is `TESTING`, and Developer hands off
  forward to Tester. Frame 1 stays below it with `RerunThrough` `DOCUMENTING`.
- Recovery frame 1 (user rework before final review, from `REVIEWING_FINAL`,
  owner `DEVELOPING`, resume at `REVIEWING_FINAL`), 2026-12-09: the user asked
  for two corrections from the documentation record's observations. DEV-018
  makes the too-long stop messages name `model` or `advanced.<step>.model` in
  place of the `Config` properties `survey_model`, `assembly_model` and
  `schema_model` (`AC-042`). DEV-019 adds projection to `pyproject.toml`'s
  description (`AC-032`). Both are new steps, since no step's approved outcome
  covers the setting a message names or the package description, and both carry
  out the user's own rework request word for word, so they need no separate
  approval. DEV-001 to DEV-017 keep their status and evidence; the messages
  quoted in DEV-014's, DEV-015's and DEV-016's evidence are the ones before
  DEV-018. Stepwise pauses apply: DEV-018, then DEV-019.
- Completion of this rework (2026-12-09, working tree on `bcf4aa9` with DEV-019
  uncommitted): every step is `DONE` and the plan is `COMPLETE`.
  `KEEP_GOING=1 just test`: 534 passed; doctests 87 passed, 1 skipped.
  `just build`: passed. Both ran outside the sandbox, which blocks uv's cache.
  Reruns before final review resumes, frame 1's `RerunThrough` `TESTING`:
  - Tester reruns, since the implementation changed (three messages in
    `assembling/llm.py` and `surveying/survey.py`, and `pyproject.toml`'s
    description), and Tester's full gate must hold for the current
    implementation before a return to Reviewer. `test_context_window.py` asserts
    the messages only up to the changed sentence, and no test reads the
    description.
  - The implementation review is not rerun. None of its findings or conclusions
    concern the changed sentences or the description, and the change alters no
    control flow, data, interface or file. Final review assesses the current
    messages under `AC-042` and the description under `AC-032`.
  - Documentation is not rerun. The guides quote these messages only up to the
    changed sentence and already name `model`, `advanced.assembly.model` and
    `advanced.schema.model`, and no page quotes the package description. The
    documentation record's two Developer observations are what DEV-018 and
    DEV-019 correct, and its conclusion still applies.
- Recovery frame 1 (final review
  `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005`
  to `#F-008`, from `REVIEWING_FINAL`, owner `ARCHITECTING`, rerun through
  `DOCUMENTING`), 2026-12-09: Developer reruns against the design revised in
  `6885da5`, which changes projection's placement, windows, requests, `shape`
  and merge (its Build Plan step 8). DEV-020 to DEV-022 are added and the plan
  is `PROPOSED` again. The design adds no setting, option, file, output field or
  issue name, so no new name needs approval. DEV-001 to DEV-019 keep their
  status and evidence; DEV-009's, DEV-010's and DEV-011's notes point to the new
  steps for the rules they replace. Stepwise pauses apply: DEV-020, then
  DEV-021, then DEV-022. Every `PROMPT_VERSION` and output `schema_version`
  stays 1.
- No step of this revision sends a model request. Self-checks read the ten real
  runs' saved outputs under `pydelity-output/real-0.6.0c/default/` (gitignored),
  whose answers predate the new requests, so they show the new windows, checks
  and merge on the old answers only. Every window's text changes, so the real
  runs the user makes again (`AC-038`, `AC-046`) ask nearly every projection
  window again (design **Risks**).
- Approval (2026-12-09): the user approved DEV-020 to DEV-022 and asked to start
  DEV-020.

- Recovery frame 2 (2026-12-09, from `DEVELOPING`, owner `ARCHITECTING`, resume
  at `DEVELOPING`): DEV-021 shows two gaps in the design's `shape` rules.
  - Records only the window gives: a record that fits several `anyOf` kinds is
    asked for every property any chosen kind requires.
  - The way down: a property that leads to the window's node but holds no
    target, such as `{"dependents": []}`, counts as content above the node,
    though the instructions call it the property that leads down.
  - DEV-021's progress notes give the evidence. DEV-020 stays `DONE`. DEV-021
    stays `IN_PROGRESS` with its code uncommitted, and DEV-022 waits.
- Frame 2 closed (2026-12-09, design `04f71e5`, `RESUME` to `DEVELOPING`):
  DEV-021's Affected Area and Expected Outcome now follow the revised
  **Checks**. The step's files, dependencies and purpose are unchanged, so this
  is bookkeeping with no reapproval. DEV-021 resumes from Suspended
  Assignment 2.
- Completion of this revision (2026-12-09, working tree on `eab2622` with
  DEV-022 uncommitted): DEV-020 to DEV-022 are `DONE` and the plan is
  `COMPLETE`. `KEEP_GOING=1 just test`: 532 passed, 3 failed; doctests 90
  passed, 1 skipped. `just build`: passed. The three failures are Tester's tests
  that assert rules this revision replaced (DEV-021's and DEV-022's evidence).
  Not run: real model requests (`AC-038`, `AC-046`), which are the user's.
  Re-running every real run asks nearly every projection window again, and the
  saved answers show 478 answers the new `shape` rules would send back. Recovery
  frame 1 stays active with `RerunThrough` `DOCUMENTING`, so Developer hands off
  forward to Tester.

- Recovery frame 2 (user rework from `DOCUMENTING`, owner `SCOPING`, rerun
  through `REVIEWING_IMPLEMENTATION`), 2026-12-09: Developer reruns against the
  scope's `AC-052` to `AC-056` and the design revised through `0c46867` (its
  Build Plan steps 9 and 10). DEV-023 to DEV-026 are added and the plan is
  `PROPOSED` again. Design step 9 is split in three: record headings (DEV-023),
  the holding record's heading (DEV-024) and array order (DEV-025), since each
  changes a different check or merge rule and shows on different runs. DEV-026
  is design step 10 and depends on no other step. The design adds no setting,
  option, file, output field or issue name; DEV-026's paragraph wording is
  Developer's and is shown in the step for review. DEV-001 to DEV-022 keep their
  status and evidence; DEV-022's identifying places above the target and
  DEV-011's sort by earliest citation are replaced by DEV-023 and DEV-025.
  Stepwise pauses apply: DEV-023, DEV-024, DEV-025, DEV-026. Every
  `PROMPT_VERSION` and output `schema_version` stays 1.
- No step of this revision sends a model request. Self-checks read the real
  runs' saved outputs under `pydelity-output/real-0.6.0d/default/` (gitignored).
  The instructions are in no fingerprint, so a folder made before this revision
  reuses its saved answers; the real runs for `AC-055` use fresh output folders
  or `overwrite` (design **Risks**).

- Approval (2026-12-09): the user approved DEV-023 to DEV-026, DEV-026's wording
  included, and asked to start DEV-023.
- DEV-023 is `DONE` (2026-12-09). The user asked to start DEV-024.
- DEV-024 is `DONE` (2026-12-09). The user asked to start DEV-025.
- DEV-025 is `DONE` (2026-12-09). The user asked to start DEV-026.
- DEV-026 is `DONE` (2026-12-10). Every approved step is `DONE` and the plan is
  `COMPLETE`. Frame 2's rerun continues with full verification in `TESTING`,
  then `REVIEWING_IMPLEMENTATION`, before it resumes `DOCUMENTING`.
- Recovery frame 3 (2026-12-10, from `TESTING`, owner `DEVELOPING`, resume at
  `TESTING`): `shape` lets a heading of the window stand on every record above
  the target with a property leading to the window's node, not only on the
  nearest record above the target (verification report, **Open Findings and
  Dependencies**; Tester's
  `test_the_record_holding_a_list_takes_its_heading_and_a_record_above_it_does_not`).
  DEV-024's approved outcome says a heading on a record further up fails, so
  DEV-024 is reopened for the correction within its approved intent, with no
  reapproval. Every other step keeps its status and evidence.
- Frame 3 correction `DONE` (2026-12-10): DEV-024's evidence and notes give it.
  Every approved step is `DONE` and the plan is `COMPLETE` again. No rerun is
  needed before `TESTING`: no state lies between `DEVELOPING` and the frame's
  `ResumeAt`, so frame 3 is popped and Tester resumes its suspended full
  assessment. Frames 1 and 2 stay below it.

- Recovery frame 2 (user rework from `DOCUMENTING`, owner `ARCHITECTING`, rerun
  through `REVIEWING_IMPLEMENTATION`), 2026-12-10: Developer reruns against the
  design revised in `3f17d9f` (its Build Plan steps 11 and 12), which replaces
  per-section windows with whole-record windows and removes the way down,
  neighboring records' headings, the record-heading citation rule, the holding
  record's heading and the required send-back. DEV-027 (step 11) and DEV-028
  (step 12) are added and the plan is `PROPOSED` again. DEV-001 to DEV-026 keep
  their status and evidence. The window, context and identifying rules of
  DEV-002, DEV-009, DEV-020 and DEV-022, the way down and required send-back of
  DEV-021, DEV-023's record headings, DEV-024's holding record's heading and
  DEV-025's ordering places from context headings are replaced by DEV-027;
  DEV-006's and DEV-017's estimate rules for projection by DEV-028. The design
  adds no setting, option, file, output field or issue name. Stepwise pauses
  apply: DEV-027, then DEV-028. Every `PROMPT_VERSION` and output
  `schema_version` stays 1.
- No step of this revision sends a model request. Self-checks read the
  record-window test's saved runs under `pydelity-output/real-0.6.0e/records/`
  (gitignored), whose answers were made by the test's windows and request text,
  so they show the new windows, checks and merge on those answers only. The real
  runs for `AC-038`, `AC-046` and `AC-055` ask every projection window again
  (design **Risks**).
- Approval (2026-12-10): the user approved DEV-027 and DEV-028 and asked to
  start DEV-027.
- Continue (2026-12-10): after DEV-027's stepwise pause, the user asked to start
  DEV-028.
- DEV-028 is `DONE` (2026-12-10). Every approved step is `DONE` and the plan is
  `COMPLETE`. Frame 2's rerun continues with full verification in `TESTING`, then
  `REVIEWING_IMPLEMENTATION`, before it resumes `DOCUMENTING`.

- Recovery frame 2 (user rework from `DOCUMENTING`, owner `ARCHITECTING`, rerun
  through `REVIEWING_IMPLEMENTATION`), 2026-12-10, second correction: Developer
  reruns against the design revised in `9f13966` (its Build Plan step 13), which
  keeps apart the records one answer gives apart, keyed or not, and orders
  windows by their first unit of the reading flow. DEV-029 is added and the plan
  is `PROPOSED` again, since it changes merge behavior. DEV-001 to DEV-028 keep
  their status and evidence: DEV-011's and DEV-027's merge of equal key fields
  within one answer (`_settle`) and DEV-027's window order by first unit are
  replaced by DEV-029. The design adds no setting, option, file, output field or
  issue name, and changes no prompt, answer form or fingerprint; every
  `PROMPT_VERSION` and output `schema_version` stays 1.
- DEV-029's self-check sends no model request. It re-merges the saved answers of
  the real runs in `pydelity-output/real-0.6.0f/default/` (gitignored).
- Approval (2026-12-10): the user approved DEV-029 and asked to start it.
- DEV-029 is `DONE` (2026-12-10). Every approved step is `DONE` and the plan is
  `COMPLETE` (full completion: `pytest -q` 548 passed, doctests 84 passed and 1
  skipped). Frame 2's rerun continues with full verification in `TESTING`, then
  `REVIEWING_IMPLEMENTATION`, before it resumes `DOCUMENTING`. Tester's earlier
  full assessment does not cover the merge and window-order change, which has
  no test yet. The implementation review must assess the change. Not run: real
  model requests, which this step does not need, since it changes no request.

### Suspended Assignment 1

`Recovery Frame`: `3` `Recovery Reason`:
`Walking an answer takes an array's keys from the first x-key among its nodes, and a record in an answer takes every anyOf choice whose properties it fits, required aside. Under anyOf record kinds that key one array differently, the earlier kind's x-key applies, so distinct items merge and one is lost (development plan, DEV-011 correction; AC-010, AC-015).`
`Purpose`: `CORRECTION` `Target`:
`Recovery frame 2: ../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-007 in DEV-015, after DEV-011's ../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-006 correction`
`Assessed Inputs`:
`Working tree on 637c8df with DEV-011's ../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-006 correction uncommitted: merging.py 97256d4bdbd2, validators.py 03012ab0ffb5; design a24954c946f8; scope 482815d293b4`
`Next Action`:
`Reconcile DEV-011 with the revised x-key rule (reopen it if the merge changes), then correct DEV-015 for ../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md#F-007 under stepwise pauses, then plan frame 2's rerun through TESTING.`

### Suspended Assignment 2

`Recovery Frame`: `2` `Recovery Reason`:
`The design's shape rules (Checks) leave two cases unsettled, shown by DEV-021 (development plan, DEV-021 progress). Records only the window gives: required does not choose anyOf kinds in an answer's walk, so a record that fits several kinds is asked for every property any of them requires; a paragraph that also fits the heading kind is sent back for the heading's level, against a record being labeled with the kind whose required fields it has (test_a_record_under_any_of_is_labeled_with_the_kind_whose_required_fields_it_has). The way down: only a property that is or holds a target passes, so {"dependents": []} for a window at /properties/dependents/items is sent back twice (the 1040A fixture), though the instructions call it the property that leads down.`
`Purpose`: `DEVELOPMENT` `Target`: `NONE` `Assessed Inputs`:
`Working tree on 98ef642 (DEV-020 committed) with DEV-021 uncommitted: validators.py 5112eaaa4379; design 57b45f8e50df; scope 482815d293b4`
`Next Action`:
`Reconcile DEV-021 with the Architect's frame 2 correction of the shape rules (which anyOf kinds a record only the window gives must satisfy; whether an empty array or object on the way down passes), finish DEV-021's validators.py and prompts.py changes and self-checks, then DEV-022 under stepwise pauses, then hand off forward to Tester under frame 1.`
