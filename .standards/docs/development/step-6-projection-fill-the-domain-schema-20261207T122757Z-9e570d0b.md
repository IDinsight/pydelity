<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Development Plan

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b`
`Mode`: `STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`COMPLETE` `Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`:
`NONE`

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
- Project references loaded: `NONE` (`.standards/project-references/developer/`
  does not exist).
