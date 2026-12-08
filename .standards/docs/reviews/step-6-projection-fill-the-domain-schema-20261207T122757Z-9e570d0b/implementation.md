<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `IMPLEMENTATION`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the second pass, after recovery frame 1 (design rules for object nodes
and `anyOf`) reran Architect, Developer and Tester and returned here.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: AC-001 to AC-037, no retired IDs.
- Scope
  `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `f395c36de2b8`, unchanged since the first pass). Design
  `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `3d5cc8cd714c`, was `5ffd42c34383`; changed by `4b422ec`). Plan
  `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `a8c84a100398`, `COMPLETE`, DEV-001 to DEV-008 `DONE`, cadence
  `AFTER_IMPLEMENTATION`, `Current Increment` `NONE`). Verification report
  `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `d2f6470afea5`, `COMPLETE`, `REVERIFY`, `FULL`). Context
  `.standards/CONTEXT.md` (blob `f1ed59cd42a7`, unchanged). This report before
  this pass: blob `6610356883df`.
- Range: `main...HEAD`, merge base `477d215`, HEAD `291a2cd` on `tz6/step6`,
  clean tree. Since the first pass (HEAD `11331f8`): `4c9875a` (this report),
  `4b422ec` (design), `7dde2b1` (DEV-008 source:
  `projecting/validators.py` blob `8e3eae74f65b`, `projecting/merging.py`
  `8f212599ffba`, `projecting/prompts.py` `8799f1fdacbe`,
  `projecting/schemas.py` `5774f2c4cceb`, `report/html.py` `3a7904c1805d`),
  `291a2cd` (Tester's six tests in
  `tests/pydelity/projecting/test_projection.py`, blob `c7a211c88257`). No
  other source, test, dependency or configuration change.
- Inspected in this pass: `projecting/validators.py` in full (the new walk),
  the `merging.py` diff with `_combine`, `_groups`, `_merge_items`, `_read`,
  `_resolve`, `_settle` and `merge_answers` read, the `prompts.py`,
  `schemas.py` and `report/html.py` diffs, `answer_form`,
  `citation_property` and the projector rules on `null` and citations, the six
  new tests, and every other user of `schema_path` and `ArrayItems`. The first
  pass's inspection of the rest of the branch stays valid: no file it covered
  changed apart from those above.
- User style `.standards/user-styles/reviewer/tony.md` (blob `f522cb51e7db`):
  no backwards compatibility. The fix removes `ArrayItems.objects` and makes
  `DomainObject.schema_path` nullable outright, with no alias, migration or
  fallback. No compatibility code was found.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. No helper agent was used in this pass. The authoring sessions'
  models are not known.
- The scope's review rule applies as in the first pass: only defects that make
  delivered output wrong, lose money, fail a run, or break a function the
  acceptance review relies on, on input the release targets (every schema the
  accepted subset allows, from any of the three sources).

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence in the verification report. "Repro" are
Reviewer diagnostics (see **Checks and Results**).

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 placement and windows | Placement test; first-pass reading of `places.py` (unchanged) | Supported |
| AC-002 validation, `domain.json` always written; no-fit `anyOf` value reported where its closest choice fails | Nullable-record test (`shape` and `domain_invalid` at `/grade/level`); repro t1 and n1 case 2 (`/school/head/role`) | Supported. F-001 resolved |
| AC-003 citations on records and verbatim strings; every JSON object resolved or recorded, `value` free of citation and copy forms | Nullable, untyped and open-record tests; repro t5, n1 case 1 (4,095 records, no `$cites` or `"copy"` left) | Supported. F-001 and F-003 resolved |
| AC-004 every citation, copy and quote checked whatever node describes it | Open-record test (missing place under the second choice sent back); repro t6 | Supported. F-004 resolved |
| AC-005 verbatim copies resolved and compared | Failing-answer, verifier, nullable, two-kinds, untyped and open-record tests | Supported. F-001, F-003, F-004 resolved |
| AC-006 plain and translation beside whole copies | Grades merge test; `_resolve` read | Supported |
| AC-007 pages on citations | Grades, nullable and open-record tests | Supported |
| AC-008 plain or translation change, no request | Grades test second run; fingerprint code unchanged | Supported |
| AC-009 key-path IDs | Grades, position and two-kinds tests (`{"$place":…}` IDs for `anyOf` items) | Supported |
| AC-010 merge, `values_differ`; `null` gives way | Grades test; null-gives-way test; repro t4 (earlier window's `null` no longer hides a later value) | Supported. The `null` rule matches the projector rule "set it to null when … the window does not give a field's value", so it hides no disagreement |
| AC-011 position keys by shared places, whatever node describes the items | Position-key and two-kinds tests; repro t3 | Supported. F-002 resolved |
| AC-012 order by reading order | Grades, position and two-kinds tests | Supported |
| AC-013 coverage by section | Placement and nullable-record tests (places under a record in `anyOf` not listed as uncited) | Supported |
| AC-014 verbatim retries and conflicts in coverage | Failing-answer and grades tests; null test (no conflict) | Supported |
| AC-015 every schema the subset allows, both providers | Recursion/`anyOf` test on both providers; five new schema-shape tests; repro t1, t3, t5, t6, n1 cases 1 to 3 | Supported. The answer form reaches both providers as prompt text inside the fixed `WindowAnswer` envelope, so the default-provider runs of the new shapes stand for both |
| AC-016 imperfect inputs | Tests listed by Tester; unknown-type test | Supported. F-005 resolved |
| AC-017 stops only on unusable answers or provider errors; nothing raises whatever the keyword values | Refusal and cut-off tests; unknown-type test; Tester's 32-value crash probe; repro t7 and the merge fuzz | Supported |
| AC-018 fresh notes | First pass (unchanged code); Tester's rerun test | Supported |
| AC-019 model and effort | First pass: `ProjectionConfig`, `projection_model`; settings test (code unchanged) | Supported |
| AC-020 verifier | First pass: `verify_window`, `_verification`; verifier test (code unchanged) | Supported |
| AC-021 instructions | First pass: settings test, `plan_projection` (code unchanged) | Supported |
| AC-022 pause | First pass: `_document_steps`, `_schema`; CLI test (code unchanged) | Supported |
| AC-023 `schema_only` | First pass: config, CLI and runner; `-so` test (code unchanged) | Supported |
| AC-024 estimate | First pass: `estimate_projection`, `_projection_estimate`; budget tests (code unchanged) | Supported (accuracy has no target) |
| AC-025 `max_cost` | First pass: `_step_model`, `SpendGuard.reserve`; max_cost test (code unchanged) | Supported |
| AC-026 reuse and resume | First pass: `plan_projection`, `_reused`, `_answer_window`; refusal resume test (code unchanged) | Supported |
| AC-027 Python API | First pass: `run_projection_step`, `project`/`aproject`, `load_run`; tests and wheel smoke test (code unchanged) | Supported |
| AC-028 CLI | First pass: `cli.py` diff; CLI tests (code unchanged) | Supported |
| AC-029 `run.json` and `cost.jsonl` | First pass: `_projection` outputs; runner test (code unchanged) | Supported |
| AC-030 `report.html` | Report tests; open-record run writes a `null` schema path; `report/html.py` diff read (`-` shown, else escaped as before) | Supported |
| AC-031 reference pages | Verification report | Permitted later dependency: Documenter. Projection's reference pages generated (including `DomainObject.schema_path` now `str \| None`), every regenerated page committed, and CI's changed-file check after `just lint` passing |
| AC-032 docs guide | Verification report | Permitted later dependency: Documenter. The guide, sidebar entry, README and docs updates, and `just docs-build` passing |
| AC-033 mocked providers | Suite run below | Supported |
| AC-034 quality gates | Suite, doctests, ruff, ty, interrogate below; Tester's `just lint`, `just test`, `just build`, wheel smoke test and `prek` on `7dde2b1` with the test change `291a2cd` commits | Supported for this phase; CI's changed-file check waits on AC-031 |
| AC-035 neutrality | Search of the added `projecting/` lines | Supported (only "Examples" docstring headings matched) |
| AC-036 no process terms | Search of every added line in `src`, `scripts`, `tests`, `examples`, `docs`, `README.md` since `11331f8` | Supported, no match |
| AC-037 real runs | None in this phase | Permitted later dependency: the user's real runs at sign-off, with estimate and spend reported |

Technical acceptance criteria in the revised design all hold: AC-002 (no-fit
value reported at its closest choice's failing locations), AC-003/AC-007,
AC-003/AC-015 (every JSON object resolved or recorded; no citation property or
copy/quote form in `value`), AC-004 (every citation, copy and quote checked),
AC-005, AC-010/AC-011 (records merge by key or shared places whatever node
describes the items; `null` never displaces a value), AC-006, AC-008/AC-026,
AC-015 (`WindowAnswer` for every schema; notes' schema unchanged), AC-017 (no
walk, check, merge or validation failure raises), AC-018, AC-024.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `291a2cd`, clean
tree, macOS, Python 3.13.9 from `.venv`, on 2026-12-08.

- `node .standards/bin/check.mjs`: passed (before and after this pass).
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: exit 0, 516
  passed.
- `.venv/bin/pytest --doctest-modules src -q -p no:randomly`: 72 passed, 1
  skipped.
- `.venv/bin/ruff check src scripts tests`, `.venv/bin/ruff format --check src scripts tests`,
  `.venv/bin/ty check`: all passed. `.venv/bin/interrogate src`: 100%, tree
  left clean.
- Test validity: `tests/pydelity/projecting/test_projection.py` run with
  `PYTHONPATH` set to the source of `11331f8` (extracted with `git archive`,
  `pydelity.__file__` confirmed): the six new tests fail, the other 12 pass.
  This confirms the Tester's claim that each new test observes its fix.
- Reproducers: the first pass's 14 scripts, copied to
  `/private/tmp/claude-501/s/427220629949/scratchpad/rev/` and run against both
  the `11331f8` source and HEAD. Output differs only for the five findings'
  cases (t1, t3, t5, t1-no-type, t6, t7) and the `null` case (t4), each now as
  the revised design says; the other seven (baseline, nested keys, coverage,
  `anyOf` variants, `$cites` collision, comparison form, target rule) are
  unchanged.
- New probes, `n1_probe.py` in the same folder:
  1. A recursive document tree of six record kinds under `anyOf`, three of
     them holding child blocks, depth 6, 4,095 records: `walk_answer` 2.1 s,
     `run_projection_checks` 2.1 s, `merge_answers` with validation 3.9 s;
     4,096 objects, 4,095 strings, no issue, no `$cites` or copy form in
     `value`. The cost grows with records × depth × choices, not
     exponentially.
  2. Nested nullable records with an `enum` miss two levels down: one `shape`
     failure and one `domain_invalid` at `/school/head/role`, text resolved,
     every record recorded.
  3. A nullable union of two record kinds (`anyOf` inside an `anyOf` choice):
     resolved, `schema_path` `/$defs/org`, no issue.
  4. A string under `anyOf` of a record and `null`: one "fits none of the
     `anyOf` choices" problem naming each choice's first problem, in the checks
     and in validation.
- The first pass's merge fuzz (`fuzz.py`: random, often malformed answers over
  keyed, positional, nested and recursive arrays): no exception, no duplicate
  object ID, deterministic.
- Process-term and neutrality searches as in the table above.
- Not run by Reviewer: `just lint`, `just test`, `just build`, the wheel smoke
  test and `prek`. Tester ran them on `7dde2b1` with the test change that
  `291a2cd` commits; `291a2cd` changes only that test file and workflow
  records, and the suite, ruff and ty pass on it here. Not run anywhere:
  Python 3.14, real providers (AC-037).
- Superseded: the first pass's results on `11331f8`.

## Findings

No open findings. The five findings of the first pass are resolved.

### F-001 — A value under `anyOf` stays in answer form when anything inside it fails a check

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** first pass at HEAD `11331f8`:
  `src/pydelity/projecting/validators.py:784-833` (`_walk_choices`),
  `src/pydelity/projecting/merging.py:808-862`. AC-002, AC-003, AC-005,
  AC-013, AC-015.
- **Failure case:** `school` is `anyOf` of a `$ref` to a closed record and
  `null`; a kept answer gives `"level": "Primary"` (an `enum` miss) or leaves
  `level` out.
- **Impact:** `value` held `$cites` and `{"copy": …}` under `/school`, nothing
  under it had IDs or citations, the coverage report listed its places as
  uncited, and the only issue was a misleading one at `/school`.
- **Evidence:** reproducer `t1_anyof_raw.py`.
- **Smallest correction:** walk a value that fits no choice with its closest
  choice and report failures where they are found.
- **Reassessment:** resolved at HEAD `291a2cd`. `_choose` in
  `validators.py:453-529` picks every fitting choice, else the closest
  admitting choice, and `_walk` reads the value with it. `t1_anyof_raw.py`
  now gives resolved text, objects `/school` and both classes, three strings
  and one `domain_invalid` at `/school/level`; a missing `level` is reported at
  `/school` as "the object has no "level""; with two windows the second
  window's class is kept and the only conflict is `level`. Probe n1 case 2
  shows the same two levels down. Tester's nullable-record test fails on
  `11331f8` and passes on HEAD.

### F-002 — Arrays whose items are an `anyOf` of objects are merged as plain values, so later windows' items are lost

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** first pass at HEAD `11331f8`:
  `src/pydelity/projecting/validators.py:768` (`ArrayItems.objects`),
  `src/pydelity/projecting/merging.py:269` and `:963`. AC-010, AC-011,
  AC-013, AC-015.
- **Failure case:** `blocks` items are `anyOf` of two closed record kinds;
  window A gives two items, window B a third.
- **Impact:** B's item was dropped with a `values_differ`, and its place was
  reported uncited.
- **Evidence:** reproducer `t3_anyof_items.py`.
- **Smallest correction:** merge arrays holding records item by item whatever
  node describes their items.
- **Reassessment:** resolved at HEAD `291a2cd`. `ArrayItems.objects` is gone;
  `_combine` and `_settle` in `merging.py` merge arrays item by item when
  either holds a record (`_holds_records`). `t3_anyof_items.py` now keeps all
  three items, each with its own `{"$place":…}` ID, and no conflict. Tester's
  two-record-kinds test fails on `11331f8` and passes on HEAD.

### F-003 — Object nodes without `"type": "object"` are not treated as objects

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Answer form** (object nodes by `type`
  only), blob `5ffd42c34383`; code at HEAD `11331f8`. AC-003, AC-005, AC-015.
- **Failure case:** (a) a nested record node with `properties` and no `type`;
  (b) untyped `anyOf` choices under a typed object item of a position-keyed
  array.
- **Impact:** (a) `value` kept `{"copy": …}` with no issue but a type
  mismatch; (b) no answer could pass, so every such window spent all its
  retries.
- **Evidence:** reproducers `t5_untyped_object.py`,
  `t1_anyof_choice_no_type.py`.
- **Smallest correction:** define object nodes to include untyped nodes with
  object keywords and untyped choices, then apply it.
- **Reassessment:** resolved. The design (blob `3d5cc8cd714c`, **Answer
  form**, **Walking an answer**) defines an object node as one whose `type`
  includes `object` or an untyped node with `properties`, `required` or
  `additionalProperties`, choices and `$defs` included, and makes every
  non-copy JSON object a record. `object_node` in `prompts.py` and the walk
  apply it. `t5_untyped_object.py`: the answer form gives `school` `$cites`,
  the copy resolves, and an answer without `school`'s citations now fails
  `citations`. `t1_anyof_choice_no_type.py`: each choice gets `$cites`, and
  the answer with citations passes all four checks. Tester's untyped-records
  test fails on `11331f8` and passes on HEAD.

### F-004 — Only the first `anyOf` choice a value fits is walked, so properties of later open choices are never checked or resolved

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Checks** ("at an `anyOf` it takes the
  first branch the value fits"), blob `5ffd42c34383`. AC-004, AC-005, AC-015.
- **Failure case:** `contact` is `anyOf` of two open records naming `phone`
  and `email`; the answer copies `email` from a missing place.
- **Impact:** every check passed and `value` kept `{"copy": "u-9"}` with no
  issue.
- **Evidence:** reproducer `t6_anyof_open_choices.py`.
- **Smallest correction:** walk every property with a choice that defines it,
  and define the no-fit case.
- **Reassessment:** resolved. The design's **Walking an answer** chooses every
  fitting choice and defines the closest-choice and fits-none cases; `_walk`
  applies every chosen node. `t6_anyof_open_choices.py`: the copy of `u-9`
  fails `places` and resolves to `null`; a copy of `u-2` resolves to its text.
  Tester's open-record test (sent back once, then filled) fails on `11331f8`
  and passes on HEAD.

### F-005 — An unknown type name in a kept proposal makes the checks raise `KeyError`

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** first pass at HEAD `11331f8`:
  `src/pydelity/projecting/validators.py:657` and `:519`. AC-016, AC-017.
- **Failure case:** a kept proposal with `"date": {"type": "date"}`.
- **Impact:** `run_projection_checks` and `validate_value` raised `KeyError`,
  failing the run.
- **Evidence:** reproducer `t7_unknown_type.py`.
- **Smallest correction:** treat type names outside the subset without
  raising.
- **Reassessment:** resolved. `_types` in `validators.py:1034-1053` drops names
  outside the subset, and every other keyword read checks its value's shape.
  `t7_unknown_type.py`: all checks pass and validation reports nothing, with no
  exception. The merge fuzz and Tester's 32-value crash probe raise nothing.
  Tester's unknown-type test (a full run with the kept proposal) fails on
  `11331f8` and passes on HEAD.

## Questions, Limitations, and Later Dependencies

- First-pass observations, rechecked:
  - A nullable field that one window gives as `null` and a later window fills:
    resolved by the revised design (`null` gives way). It hides no
    disagreement, since the projector is told to give `null` only where the
    window does not give the value.
  - The comparison form drops a list marker only at a line start, so a quote
    joining two places with a space, where the second starts with a marker
    character, fails `verbatim` and costs retries. Unchanged; it follows the
    design and is not a finding under the scope's review rule.
  - The verifier prompt's example pointer `/grades/0/name` is an example only.
- Not findings under the scope's review rule (each follows the revised design
  and is listed in its **Risks and Follow-up**):
  - Walking cost: about 2 s per walk for 4,095 records in a recursive union of
    six kinds (probe n1 case 1), growing with records × depth × choices. A
    window's answer is bounded by `WINDOW_CHARS`, so the checks stay small;
    the merge and validation of a very large document can take several seconds
    of CPU once per merge. No input found makes it grow faster.
  - Records of two different kinds that windows give at one location merge
    property by property; the result is listed as `domain_invalid`, not as a
    `values_differ`.
  - A schema whose `anyOf` choice leads back to itself at the same value is
    treated as fitting there (Developer's loop guard). Only self-referring
    unions do this; no schema the release targets was found to.
- Permitted later dependencies:
  - AC-031 (Documenter): projection's reference pages generated by
    `scripts/generate_reference_docs.py`, including the nullable
    `DomainObject.schema_path`, every regenerated page committed, and CI's
    changed-file check after `just lint` passing.
  - AC-032 (Documenter): the projection guide in the sidebar, README and docs
    updates, and `just docs-build` passing.
  - AC-037 (the user): real runs on Anthropic models reviewed at sign-off, with
    estimate and spend reported.
- No blocking user question.

## Progress and Conclusion

- Second pass complete. Inputs changed since the first pass were reconciled:
  the scope and context are unchanged; the design, plan, verification report,
  five source files and the projection test file changed, as listed above. The
  first pass's conclusions for ACs whose code did not change are kept, since
  their supporting code, tests and contract are unchanged and the full suite
  passes on HEAD.
- Each finding was rechecked against its original failure case and its
  affected boundaries (answer form, the four checks, merge, coverage,
  validation, report). All five are resolved; no new material finding.
- Gate: passed. Every current AC and relevant technical criterion is supported
  or is a permitted later dependency (AC-031, AC-032 with Documenter; AC-037
  with the user). Recovery is inactive. Normal forward handoff to
  `DOCUMENTING`.
- Plain-language summary: the work can move forward to documentation. The
  problems found last time are fixed: schemas that use "a record or nothing",
  "one of several record kinds", open records, or inner records without
  `"type": "object"` now give `domain.json` the document's real text, keep
  every window's items, check every citation, and list a wrong value where it
  is wrong. A proposal with an unknown type name no longer crashes the run.
  New tests prove each fix, and a large nested test document ran correctly in
  a few seconds. Still to come: the reference pages and guide (Documenter),
  and the real runs with Anthropic models at sign-off. Passing this review does
  not finish the cycle.
