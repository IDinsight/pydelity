<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `IMPLEMENTATION`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: AC-001 to AC-037, no retired IDs.
- Scope
  `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `f395c36de2b8`). Design
  `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `5ffd42c34383`). Plan
  `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `c62c04e948a3`, `COMPLETE`, DEV-001 to DEV-007 `DONE`). Verification
  report
  `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `6022a08db67a`, `COMPLETE`, `FULL`). Context `.standards/CONTEXT.md`
  (blob `f1ed59cd42a7`).
- Range: `main...HEAD`, merge base `477d215`, HEAD `11331f8` on `tz6/step6`,
  clean tree. `11331f8` commits the two Tester changes the verification report
  lists as uncommitted (`tests/pydelity/verifying/test_verification.py`,
  `scripts/smoke_installed_wheel.py`) and touches no source. The last source
  change is `83d46b9` (`projecting/validators.py`).
- Inspected: all of `src/pydelity/projecting/` (`places.py`, `projection.py`,
  `llm.py`, `agents.py`, `prompts.py`, `schemas.py`; `validators.py` and
  `merging.py` by targeted reading and reproducers), the branch diffs of
  `pipeline/runner.py`, `pipeline/schemas.py`, `api.py`, `cli.py`,
  `config/schemas.py`, `costs/budget.py`, `assembling/llm.py`,
  `assembling/schemas.py`, `errors.py`, `providers/factory.py`,
  `report/html.py` (escaping), and `proposing/validators.py`'s accepted subset
  (`check_keywords`, `ACCEPTED_KEYWORDS`). Tests read:
  `tests/pydelity/projecting/test_projection.py` (test list and the grades
  merge test). Not inspected line by line: the report section's layout, the
  examples' comments, and the test changes outside `projecting/`.
- User style `.standards/user-styles/reviewer/tony.md` (blob `f522cb51e7db`):
  no backwards compatibility. No compatibility code the contract did not ask
  for was found.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. Two helper subagents in this session searched `merging.py` and
  `validators.py`/`prompts.py` for defects; every finding below was rerun and
  checked by Reviewer, and their claims were not taken as evidence on their
  own. The authoring sessions' models are not known.
- The scope's review rule applies: only defects that make delivered output
  wrong, lose money, fail a run, or break a function the acceptance review
  relies on, on input the release targets. The release targets every schema
  the accepted subset allows, from any of the three sources (scope
  **Constraints**, AC-015, AC-016).

## Contract and Evidence Assessment

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 placement and windows | `places.py` read in full; placement test; design rule order matches `SchemaNotesFile` | Supported |
| AC-002 validation, `domain.json` always written | F-1 fix `83d46b9`; reproducers | Finding: F-001 (a failing value under `anyOf` yields a misleading root-of-subtree issue and raw answer form) |
| AC-003 citations on objects and verbatim strings | reproducers | Finding: F-001, F-002, F-003, F-004 |
| AC-004 places check | reproducer for open `anyOf` choices | Finding: F-004 (a missing place under a later choice passes) |
| AC-005 verbatim copies resolved and compared | reproducers | Finding: F-001, F-003, F-004 (copies left as `{"copy": ...}` objects) |
| AC-006 plain and translation beside whole copies | grades merge test; `_resolve` read | Supported where copies resolve; see F-001 and F-003 |
| AC-007 pages on citations | grades merge test | Supported |
| AC-008 plain or translation change, no request | `_text_sha256`, `window_request` (printed text only); grades test second run | Supported |
| AC-009 key-path IDs | grades and position tests; nested keyed arrays rerun | Supported |
| AC-010 merge and `values_differ` | grades test | Supported, apart from F-002 (whole arrays compared) |
| AC-011 position keys by shared places | position test | Supported for typed object items; F-002 for `anyOf` items |
| AC-012 order by reading order | grades and position tests | Supported |
| AC-013 coverage by section | placement test; coverage code path | Supported, but F-001 and F-002 make cited places count as uncited |
| AC-014 verbatim retries and conflicts in coverage | failing-answer and grades tests | Supported |
| AC-015 every schema the subset allows, both providers | subset read; reproducers on `anyOf`, untyped object nodes | Finding: F-001 to F-004. Tester's evidence covers recursion and `anyOf` beside `type` with typed object choices only |
| AC-016 imperfect inputs | tests listed by Tester; reproducer | Finding: F-005 (a kept proposal failing `keywords` can crash projection) |
| AC-017 stops only on unusable answers or provider errors | `run_agent` mapping read; refusal and cut-off tests | Finding: F-005 (`KeyError` from a check) |
| AC-018 fresh notes | `_projection` freshness test in `runner.py`; reruns test | Supported |
| AC-019 model and effort | `ProjectionConfig`, `projection_model` read; settings test | Supported |
| AC-020 verifier | `verify_window`, `_verification`; verifier test | Supported |
| AC-021 instructions | settings test; `plan_projection` | Supported |
| AC-022 pause | `_document_steps`, `_schema` (`schema_asked`) read; CLI test | Supported |
| AC-023 `schema_only` | config, CLI and runner read; `-so` test | Supported |
| AC-024 estimate | `estimate_projection`, `_projection_estimate`, `_schema_ahead` read; budget tests | Supported (accuracy has no target) |
| AC-025 `max_cost` | `_step_model` on the run's guard; `SpendGuard.reserve` read; max_cost test | Supported |
| AC-026 reuse and resume | `plan_projection`, `_reused`, `_answer_window` read; refusal resume test | Supported |
| AC-027 Python API | `run_projection_step`, `project`/`aproject`, `load_run`/`_load_domain` read; tests | Supported |
| AC-028 CLI | `cli.py` diff; CLI tests | Supported |
| AC-029 `run.json` and `cost.jsonl` | `_projection` outputs, `for_target(agent=..., target=window.id)`; runner test | Supported |
| AC-030 `report.html` | report tests; escaping checked | Supported |
| AC-031 reference pages | Tester report | Permitted later dependency: Documenter, generated pages committed and CI's changed-file check passing |
| AC-032 docs guide | Tester report | Permitted later dependency: Documenter, guide in sidebar, README and docs, `just docs-build` passing |
| AC-033 mocked providers | test suite run below | Supported; coverage gaps for F-001 to F-005 go to Tester in the rerun |
| AC-034 quality gates | suite, ruff, ty below; Tester's `just` runs on `83d46b9` | Supported for this phase |
| AC-035 neutrality | grep of `projecting/` | Supported; the verifier prompt's example pointer `/grades/0/name` is a limitation, not a finding |
| AC-036 no process terms | grep of the branch's added lines in `src`, `scripts`, `examples`, `tests`, `docs`, `README.md` | Supported, no match |
| AC-037 real runs | none in this phase | Permitted later dependency: the user's real runs at sign-off |

Technical acceptance criteria: the design's AC-015 criterion (output type
`WindowAnswer` for every schema; notes' schema unchanged) holds. The AC-017
criterion ("no check, merge or validation failure raises") fails by F-005. The
AC-003 and AC-005 criteria fail by F-001, F-003 and F-004.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `11331f8`, clean
tree, macOS, Python 3.13.9 from `.venv`, on 2026-12-08.

- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: exit 0, 510
  passed.
- `.venv/bin/ruff check src scripts tests`, `.venv/bin/ruff format --check src scripts tests`,
  `.venv/bin/ty check`: all passed.
- `node .standards/bin/check.mjs`: passed.
- `git diff main...HEAD` added lines searched for AC/DEV/F IDs, dates, role
  names, `KGForEd`, step numbers and "cycle": no match. `projecting/*.py`
  searched for document types, languages and directions: only example pointers.
- Reproducers, scratch scripts calling `merge_answers`, `run_projection_checks`,
  `validate_value` and `answer_form` directly with hand-built places, windows,
  schemas and answers, rerun by Reviewer with `.venv/bin/python`
  (`/tmp/claude-501/mrev/t1_anyof_raw.py`, `t3_anyof_items.py`;
  `/tmp/claude-501/projrev/t1_anyof_choice_no_type.py`,
  `t5_untyped_object.py`, `t6_anyof_open_choices.py`, `t7_unknown_type.py`).
  These folders are temporary; each finding states its input so it can be
  rebuilt. Every schema used passes `check_keywords`, `check_keys` and
  `check_verbatim` except F-005's, which is a kept proposal failing `keywords`
  on purpose.
- Not run: `just lint`, `just test`, `just build` (the Tester ran them on
  `83d46b9`; `11331f8` adds no source change), Python 3.14, real providers.

## Findings

### F-001 — A value under `anyOf` stays in answer form when anything inside it fails a check

`Severity`: `P1` `Status`: `OPEN` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/projecting/validators.py:784-833`
  (`_walk_choices`), `src/pydelity/projecting/merging.py:808-862` (`_read`
  falls back to `_Plain`), HEAD `11331f8`. AC-002, AC-003, AC-005, AC-013,
  AC-015; design **Merge** ("Each copy or quote is resolved ... each citation
  property is removed").
- **Failure case:** schema with `"school": {"anyOf": [{"$ref": "#/$defs/school"}, {"type": "null"}]}`,
  the usual way to write a nullable record. `school` is a closed object with a
  verbatim `name`, `level` with `enum ["primary", "secondary"]` and a
  position-keyed `classes` array of objects with a verbatim `label`. A kept
  answer gives `"level": "Primary"` (or leaves `level` out) and is otherwise
  correct.
- **Impact:** `domain.json`'s `value` holds the raw answer form under
  `/school`: `$cites` arrays and `{"copy": "u1"}` objects instead of text.
  `objects` holds only the root and `strings` is empty, so nothing under
  `/school` has an ID or citations. The coverage report lists `u2` and `u3` as
  uncited. The only issue is a misleading `domain_invalid` at `/school`
  ("`$cites` is not a property of this object") instead of one at
  `/school/level`. With two windows, the second window's new class is dropped
  as a `values_differ`. A kept answer with a failure is an expected outcome of
  real runs, so one small miss can ruin a whole subtree, up to the whole
  document when the root's main record is nullable.
- **Evidence:** `t1_anyof_raw.py`: the same bad answer with `school` as a
  plain `$ref` (control) gives resolved text, four objects, three strings and
  one `domain_invalid` at `/school/level`. Cause: `_walk_choices` keeps a
  choice's walk only when it has no problem at all, so with any failure below
  it nothing in the subtree is recorded, and `_read` writes unrecorded values
  as given.
- **Smallest correction:** when no choice fits, still walk the value with the
  choice it fits best (for example the one whose type matches and with the
  fewest problems), so copies resolve, citation properties are removed,
  objects and strings are recorded, and the failure is reported at the leaf
  that fails. Tester adds a regression test.
- **Reassessment:** not yet.

### F-002 — Arrays whose items are an `anyOf` of objects are merged as plain values, so later windows' items are lost

`Severity`: `P1` `Status`: `OPEN` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/projecting/validators.py:768`
  (`ArrayItems.objects` looks only at `type` along the items' `$ref` chain),
  `src/pydelity/projecting/merging.py:269` (`_combine`) and `:963`
  (`_settle`), HEAD `11331f8`. AC-010, AC-011, AC-013, AC-015; design
  **Merge** ("An array keyed by `"position"`, one with no usable `x-key` ...
  items whose own citations ... share a place are one item").
- **Failure case:** `"blocks": {"type": "array", "items": {"anyOf": [{"$ref": "#/$defs/paragraph"}, {"$ref": "#/$defs/note"}]}}`,
  both closed objects with a verbatim field. The schema passes every
  user-schema check; `check_keys` needs no `x-key` for it. Window A gives a
  paragraph citing `u1` and a note citing `u2`; window B gives a paragraph
  citing `u3`. The same applies to `items: {"anyOf": [{"$ref": ...}, {"type": "null"}]}`.
- **Impact:** `value` keeps only window A's two items, with a `values_differ`
  at `/blocks`. B's "Second paragraph." is lost and `u3` is reported uncited
  although B cited it. Every window filling such an array after the first
  loses its items.
- **Evidence:** `t3_anyof_items.py` output: `{"blocks": [{"text": "First paragraph."}, {"note": "A note."}]}`
  and one `values_differ`.
- **Smallest correction:** treat an array as an array of objects when its
  items' choices are objects (following `$ref` and `anyOf`, ignoring `null`
  choices), so its items merge by key or shared places as the design says.
  Tester adds a regression test.
- **Reassessment:** not yet.

### F-003 — Object nodes without `"type": "object"` are not treated as objects

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design **Answer form** ("Each object node (one whose `type`
  is or includes `object`) gains the citation property"); code following it at
  `src/pydelity/projecting/prompts.py:448-451` and
  `src/pydelity/projecting/validators.py:969` and `:995`, HEAD `11331f8`.
  AC-003, AC-005, AC-015.
- **Failure case:** the accepted subset requires `type` only at the root. (a)
  A nested node `"school": {"properties": {"name": {"type": "string", "x-verbatim": true}}, "required": ["name"], "additionalProperties": false}`
  with no `type`; answer `{"$cites": ["u-1"], "school": {"name": {"copy": "u-1"}}}`.
  (b) Items `{"type": "object", "anyOf": [{"properties": {"name": ...}, "required": ["name"], "additionalProperties": false}, {...org...}]}`
  in a position-keyed array: the choices carry no `type`.
- **Impact:** (a) every check passes, yet `domain.json` holds
  `{"school": {"name": {"copy": "u-1"}}}`, `strings` is empty, and the only
  issue is `domain_invalid` "expected a string, got an object": wrong output.
  (b) no answer can pass: with `$cites` each closed choice rejects it
  (`shape`), without it `citations` fails. Every such window spends all its
  check retries, each a request holding up to 128,000 output tokens, and a
  false failure is listed.
- **Evidence:** `t5_untyped_object.py` and `t1_anyof_choice_no_type.py`
  outputs as above; `check_keywords`, `check_keys` and `check_verbatim` report
  nothing for either schema. Choices that carry `"type": "object"` work.
- **Smallest correction:** Architect defines which nodes are object nodes for
  the answer form, the checks and the merge so that every schema the subset
  allows works: at least nodes with object keywords (`properties`,
  `required`, `additionalProperties`) and no `type`, and `anyOf` choices under
  an object node, which must accept the citation property. Developer then
  applies it.
- **Reassessment:** not yet.

### F-004 — Only the first `anyOf` choice a value fits is walked, so properties of later open choices are never checked or resolved

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design **Checks** ("at an `anyOf` it takes the first branch
  the value fits"); code at `src/pydelity/projecting/validators.py:784-833`,
  HEAD `11331f8`. AC-004, AC-005, AC-015.
- **Failure case:** `"contact": {"anyOf": [{"type": "object", "properties": {"phone": V}, "required": ["phone"]}, {"type": "object", "properties": {"email": V}, "required": ["email"]}]}`
  with `V` a verbatim string and no `additionalProperties: false` on the
  choices. Answer gives both `phone` (copy of `u-1`) and `email` (copy of
  `u-9`, a place that does not exist, or of `u-2`, a real one).
- **Impact:** every check passes, including `places` with a missing place.
  `domain.json` holds `"email": {"copy": "u-9"}` (or `{"copy": "u-2"}`)
  unresolved, with no issue at all: silent wrong output.
- **Evidence:** `t6_anyof_open_choices.py` output as above.
- **Smallest correction:** Architect revises the `anyOf` rule so that every
  property a value holds is walked with a choice that defines it (for
  example, walk every choice the value fits, or prefer the choice that
  defines the most of the value's properties), and so that F-001's no-fit
  case is defined. Developer then applies it.
- **Reassessment:** not yet.

### F-005 — An unknown type name in a kept proposal makes the checks raise `KeyError`

`Severity`: `P2` `Status`: `OPEN` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/projecting/validators.py:657` (and `:519`),
  `_TYPE_NAMES[name]`, HEAD `11331f8`. AC-016, AC-017; design criterion
  "AC-017: no check, merge or validation failure raises".
- **Failure case:** a proposed schema the proposer never fixed, still failing
  `keywords` with `"date": {"type": "date"}`, is kept with its issue, as the
  domain schema step allows for proposals (user and edited schemas must pass
  `keywords`). An answer gives `"date": "1 May 2026"`.
- **Impact:** `run_projection_checks` and `validate_value` raise `KeyError:
  'date'`, an unexpected error rather than a listed failure, so the run fails
  after spending on the earlier steps and on the window request.
- **Evidence:** `t7_unknown_type.py`: both calls raise `KeyError 'date'`.
- **Smallest correction:** treat a type name outside the subset as one no
  value fits, or skip it, without raising, so the value is listed as a check
  failure or `domain_invalid`. Tester adds a regression test.
- **Reassessment:** not yet.

## Questions, Limitations, and Later Dependencies

- Not findings under the scope's review rule (each costs at most retries or
  is listed, or follows the approved design):
  - A nullable field that an earlier window answers `null` and a later window
    fills is kept as `null`, with a `values_differ` listing the real value.
    This follows the design's "earliest window's value is kept" and AC-010.
    Architect may want to treat `null` as "nothing here" while revising
    F-003 and F-004.
  - The comparison form drops a list marker only at a line start, so a quote
    that joins two cited places with a space, where the second starts with a
    marker character, fails `verbatim` and costs retries. It follows the
    design's comparison form.
  - The verifier prompt's example pointer `/grades/0/name` hints at a
    document type; it is an example only.
- Test coverage: Tester's AC-015 evidence covers `anyOf` beside `type` with
  typed object choices and recursion only. Tests for F-001 to F-005 belong to
  the rerun through `TESTING`.
- Permitted later dependencies: AC-031 and AC-032 (Documenter: generated
  reference pages committed with CI's changed-file check passing; the guide,
  sidebar, README and docs updates with `just docs-build` passing). AC-037
  (the user's real runs on Anthropic models at sign-off, with estimate and
  spend reported).
- No blocking user question.

## Progress and Conclusion

- Inspection of the active contract and branch is complete for this pass.
  Five findings are open: F-001, F-002 and F-005 (Developer), F-003 and F-004
  (Architect).
- Gate: not passed. Routed as an `ARCHITECTURE` failure to `ARCHITECTING`,
  since F-003 and F-004 come from design rules (object nodes by `type`,
  first-fitting `anyOf` choice) and the same rules shape the fixes for F-001
  and F-002. The rerun through `DEVELOPING` covers all open Developer
  findings, then `TESTING`, then a return here.
- Next action on resume: recheck each finding against its failure case and
  its affected boundaries (merge, coverage, checks, answer form), reconcile
  changed inputs, rerun the suite and the reproducers, and reassess AC-002 to
  AC-005, AC-010, AC-011, AC-013, AC-015 to AC-017.
- Plain-language summary: the work cannot move forward yet. Projection works
  well on the schemas the tests use, and the step's wiring (settings, pause,
  cost estimate, spend limit, reuse, CLI, Python, report) checked out. But
  schemas that use `anyOf` (for example "a record or nothing", or "one of
  several record kinds"), or that leave out `"type": "object"` on inner
  records, can produce a `domain.json` with unfinished placeholders instead of
  the document's text, drop content from later sections, or waste retries on
  answers that can never pass. One rare bad proposal can crash the run. The
  design needs to say how these schema shapes are handled, then the code and
  tests follow.
