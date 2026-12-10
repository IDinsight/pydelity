<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Verification Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Mode`: `REVERIFY` `Status`:
`IN_PROGRESS` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Reason: REVERIFY as a rerun through `TESTING` on recovery frame 2 (user
  rework from `DOCUMENTING`, owner `SCOPING`, `RerunThrough`
  `REVIEWING_IMPLEMENTATION`, `ResumeAt` `DOCUMENTING`), above frame 1 (final
  review `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005` to `#F-008`, `ResumeAt` `REVIEWING_FINAL`). The next
  state is a Reviewer state, so the purpose is `FULL`. This conversation began
  with the Tester invocation and holds no Developer history; the assessment is
  reconstructed from persisted files and the repository.
- Scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `45b1d59fc25c`): AC-001 to AC-036, AC-038, AC-041 to AC-050, AC-052 to
  AC-056; AC-037, AC-039, AC-040 and AC-051 retired. New since the last pass:
  AC-052 to AC-056 (work item 12 and the heading's field).
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `e16afcc1f8c2`; revised in `b640c37` to `0c46867`): decision 6 (the
  holding record takes a heading of the window; above the node an item is
  identified by its record's heading), decision 12 (array order from the units
  each item gives, then the model's order), decision 13 (two proposal rules);
  record sections and record headings under **Placement and windows**; the
  heading exception of `shape` and the record-heading rule of `citations`
  under **Checks**; identifying places above the target and **Order** under
  **Merge**; **Proposal rules**. New technical acceptance criteria under
  AC-001, AC-011, AC-012, AC-056, AC-052 and AC-053.
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `d08751f1ebff`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-026 `DONE`. This pass assesses
  DEV-023 to DEV-026.
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`), reviews and
  documentation record: inputs only. User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`).
- Source: branch `tz6/step6` at HEAD `27ddc55`, `src` clean. Since the last
  Tester pass (`1a3570b`, tests in `fc7ad25`), `src` changed in
  `projecting/places.py` `00a5125a572f`, `projecting/validators.py`
  `4de0be36bdb8`, `projecting/merging.py` `7db1862995c0`,
  `projecting/prompts.py` `418acb774f21` (DEV-023 in `80d42da`, DEV-024 in
  `376501e`, DEV-025 in `d56c87e`) and `proposing/prompts.py` `c66dad5e08c4`
  (DEV-026 in `27ddc55`). `projecting/projection.py` is unchanged
  (`4dea03d26a97`).
- Tests: uncommitted Tester changes to
  `tests/pydelity/projecting/test_projection.py` (HEAD blob `5ab1eed14968`,
  working blob `f9ade6fd83f1`), `tests/pydelity/projecting/conftest.py`
  (`c639dd936314` to `d7c935989775`: the lessons fixture takes a mapping or an
  outline in place of its own) and
  `tests/pydelity/proposing/test_domain_schema.py` (`7c1e35888d68` to
  `797bb8b09005`); every other test file as committed in `fc7ad25`.
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local stand-in
  server; no provider call.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`; "long-PDF tests" means
`test_context_window.py`. Scenario names in quotes or with an ID are listed
under **Scenario Budget**. Rows marked "reused" rely on the pass on `1a3570b`
and on code this rerun does not change; every listed test passes on `27ddc55`
with the Tester changes except V2, the reproducer below.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 each placed unit fills its node; page furniture; way down | Placement test; "record window"; "keyed-record context"; N1; N2; N4 | Verified (reused) for the rules this rerun keeps. |
| AC-001, AC-011 record-heading rule of `citations` (design criterion) | T1; V3 | Verified. T1: a lesson above an activity's window citing only the page tab is sent back naming "Lesson 2" with its text, and the retry joins Lesson 2. V3: the same for contents printed before a lesson's heading, naming both lesson headings. Both fail on `0c46867` (before DEV-023). |
| AC-001, AC-016 record sections through `$ref` and keyed-record context on them (design criterion) | V3; `_record_nodes` doctest (`anyOf`, run by `just test`) | Verified: with lessons placed at `/$defs/lesson`, the contents' window has both lesson headings as context. `anyOf` choices are covered only by the doctest. |
| AC-011 above the node, only the record headings it cites identify a record (design criterion) | M1 | Verified: lessons citing a shared parent heading each join their own lesson. Fails on `0c46867` (the activities join Lesson 1 through the shared heading). |
| AC-056, AC-001 the holding record takes a heading of the window (design criterion) | V1; N4 (a quote of a body line on the holding record is sent back with the new sentence) | Verified for the copy that passes, fills `domain.json` and cites the heading (V1), and the body-line boundary (N4). |
| AC-056, AC-001 a heading on a record further up fails `shape` (design criterion) | V2 | **Failed: implementation defect**, see **Open Findings and Dependencies**. |
| AC-056 projector instructions (design criterion) | Inspection of `projecting/prompts.py` `418acb774f21` | Verified by inspection: the instructions say that a heading of the window goes, copied or quoted, in the field the holding object has for it and in no item of the list, that no item is made only to hold it, that the window's other content still fills its item with key fields from a context heading when printed there, and that above the node an item of an array told apart by places cites one of that array's record headings in the context. |
| AC-002 to AC-010 | Tests as in the last pass | Verified (reused); the suite passes. |
| AC-012 order: ordering unit, then merge order (design criterion) | Grades merge test and "identifying places" (items starting in one table keep the answer's order); M2; M3 | Verified. M2: one answer's items of two units are sorted by unit. M3: an item citing a context heading sorts at its own line. The changed tests fail on `376501e` (before DEV-025), M3 with the old order. |
| AC-013 to AC-030 | Tests as in the last pass | Verified (reused). |
| AC-031 reference pages | `just lint` | Pending Documenter's rerun, then final review: `just lint` regenerates `docs/src/content/docs/reference/projection-checks.md` with changes from the new docstrings (restored to HEAD, not Tester's file). |
| AC-032 docs guide; package description | `just build` | Guide pending Documenter; description passes the length check. |
| AC-033 mocked providers | All projection, proposal and long-PDF tests | Verified. |
| AC-034 quality gates | `just lint`, `just test`, `just build`, `prek` | Verified before the V2 reproducer: each exits 0. With V2, `just test` fails on that test only. |
| AC-035 neutrality | Added lines of `git diff 1a3570b HEAD -- src` and the test diff | Verified: no language, document type or writing direction is named. |
| AC-036 no process terms | The same lines | Verified: no plan, acceptance or finding IDs, role or cycle terms, step numbers or decision notes. |
| AC-038, AC-046 real runs | None in this phase | Pending the user. |
| AC-041 to AC-045, AC-047 to AC-050 | Long-PDF tests; earlier inspection | Verified (reused: their code is unchanged since the last pass). |
| AC-044 docs for requests too long | None in this phase | Pending Documenter and final review. |
| AC-052 field per language; value printed in two places | P1; P2; P3 | Verified. P1 and P2 fail on `d56c87e` (before DEV-026). The paragraphs name no language, document type or writing direction (inspection). |
| AC-053 heading of a list or table gets its own field | P1; P2; P3 | As AC-052. |
| AC-054 domain schema guide | None in this phase | Pending Documenter (design **Docs**), then final review. |
| AC-055 real runs with the default instructions | None in this phase | Pending the user's real runs and acceptance, with spend from `cost.jsonl`. |

## Scenario Budget

Allocations from earlier passes stand (scenarios 1 to 19, N1 to N9 and the
earlier ones in the table).

Replaced within their allocations on this pass, because DEV-025 replaced the
sort by earliest citation (old evidence asserted the old order):

- Grades merge (an earlier `merging.py` allocation): the table's answer gives
  Grade 4 before Grade 3, both in one table, so `domain.json` keeps that order.
  Renamed `test_answers_for_one_grade_merge_and_rows_of_one_table_keep_the_answer_s_order`.
- 1, "identifying places": the table's items keep the answer's order (Reading,
  Maths, then the two "Grade" cell quotes).
- `test_project_fills_the_schema_without_pausing_and_load_drops_a_stale_domain`,
  `test_the_verifier_s_correction_is_kept_only_when_it_passes_every_check`,
  `test_a_unit_placed_inside_its_section_s_record_joins_the_section_s_window`
  and N4 (`test_a_value_above_the_window_s_node_is_sent_back_with_the_way_down`):
  the same order change only; N4 also asserts the way-down message's new
  sentence on the holding record's heading.

New on this pass, within the default limit of `proposing/prompts.py` (no
earlier allocation):

| # | Scenario | Criterion | Files charged |
| --- | --- | --- | --- |
| P1 | The proposer's and its verifier's requests hold both rules, in order, between "Text to copy." and "Other text." | AC-052, AC-053 | `proposing/prompts.py` |
| P2 | The text form of the proposer's instructions holds both rules in order | AC-052, AC-053 | `proposing/prompts.py` |
| P3 | Neither form of the mapper's instructions holds either rule | AC-052, AC-053 | `proposing/prompts.py` |

P1 is `proposing/test_domain_schema.py::test_the_proposal_and_its_verifier_ask_for_a_field_per_language_and_per_heading`;
P2 and P3 are `test_the_proposer_s_text_form_holds_both_rules_and_the_mapper_s_holds_neither`.

Targeted increase the user approved on 2026-12-10 for these scenarios:

| # | Scenario | Criterion | Files charged |
| --- | --- | --- | --- |
| T1 | Replaces N6 on its setup: the windows of Activity B and C give their lesson citing only the page tab; `citations` sends each back naming "Lesson 2" with its text; the retries cite it and both join Lesson 2 | AC-001, AC-011 | `validators.py` (+1); `merging.py` (N6's allocation) |
| V3 | Lessons placed at `/$defs/lesson`: the contents printed before Lesson 2's heading get both lessons' headings as context through `$ref`; their lesson citing only the contents is sent back naming both; the retry cites Lesson 2 and joins it | AC-001, AC-011, AC-016 | `places.py` (+1) |
| M1 | With the teacher notes as Lesson 2's parent heading, the contents' lesson cites the notes' heading and Lesson 1, and the activities' lessons cite it and Lesson 2; each joins its own lesson | AC-011 | `merging.py` (+1), `places.py` (+1) |
| M2 | One answer gives a table row before the heading above it; they are sorted by unit | AC-012 | `merging.py` (+1) |
| M3 | The notes' item cites the "Grades" heading from its context and its own line; it sorts at its own line, after the table's row | AC-012 | `merging.py` (+1) |
| V1 | Each grade, the nearest record above the notes, takes a copy of the notes' heading in its `x-verbatim` field: it passes, fills `domain.json` and cites the heading | AC-056, AC-001 | `validators.py` (+1) |
| V2 | The same heading copied into the root's title, a record further up whose own list of notes also leads to the note's node, is sent back with the way-down message | AC-056, AC-001 | `validators.py` (+1) |

Tests: T1 is `test_a_page_tab_fills_a_week_but_a_lesson_above_a_window_must_cite_its_heading`
(N2 kept in it); V3 `test_contents_before_a_lesson_s_heading_must_cite_a_lesson_heading_from_ref`;
M1 `test_a_lesson_above_a_window_joins_by_its_own_heading_not_a_parent_heading_cited`;
M2 and M3 `test_items_follow_the_units_they_start_in_and_not_a_heading_cited_from_context`;
V1 and V2 `test_the_record_holding_a_list_takes_its_heading_and_a_record_above_it_does_not`.
V2 first used a root with no list of notes, which passed on HEAD. Its setup was
changed within its allocation so that the root also leads to the note's node,
which tells the nearest record above the target from any record whose property
leads to the node; with that setup it fails on HEAD (the reproducer).

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 22: the 19 of the last pass (N6 replaced by T1); M1; M2; M3 | +17 (to 22): +14 approved 2026-12-08 and 2026-12-09; +3 approved 2026-12-10 for M1, M2, M3 |
| `projecting/validators.py` | none | 21: the 18 of the last pass; T1; V1; V2 | +16 (to 21): +13 approved earlier; +3 approved 2026-12-10 for T1, V1, V2 |
| `projecting/places.py` | none | 13: the 11 of the last pass; V3; M1 | +8 (to 13): +6 approved earlier; +2 approved 2026-12-10 for V3, M1 |
| `projecting/projection.py` | none | 7 (unchanged code) | +2 (to 7) approved earlier |
| `projecting/prompts.py` | none | 7; this rerun's instruction sentences by inspection, no new scenario | +2 (to 7) approved earlier |
| `proposing/prompts.py` | existing instruction tests | 3: P1, P2, P3 | NONE |
| `assembling/llm.py` | existing assembly tests | 7 | +2 (to 7) approved earlier |
| `surveying/survey.py` | existing survey tests | 6 | +1 (to 6) approved earlier |
| `providers/ledger_model.py` | existing ledger tests | 5 | NONE |
| `proposing/llm.py` | existing domain schema tests | 4 | NONE |
| `assembling/assembly.py`, `assembling/chains.py`, `assembling/prompts.py` | existing assembly tests | 3 each | NONE |
| `surveying/prompts.py`, `surveying/schemas.py`, `utils/pdf.py` | existing survey tests | at most 4 each | NONE |
| `review.py`, `report/html.py` | existing report tests | `review.py` 3; `report/html.py` 4 | NONE |
| `errors.py` | existing error tests | 3 | NONE |
| `pyproject.toml` (description) | `just build` checks | none | NONE |

Earlier allocations in detail are as recorded in the pass on `1a3570b`
(scenarios 1 to 19 and N1 to N9; see that pass's report in `fc7ad25`).
Scenario names 1 to 19: 1 "identifying places"
(`test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`),
2 "fill", 3 "combined lists", 4 "markers", 5 "record window", 6 "keyed-record
context", 7 "nothing filled", 8 "long run", 9 "mapping as text", 10 "text too
long", 11 "one-page range", 12 "survey verifier ranges", 13 "range max_cost",
14 "kind by required", 15 "kinds key an array differently", 16 "keys differ
across answers", 17 "citations without `x-key`"
(`test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place`),
18 "range answer off its pages", 19 "two-page window". N1 to N9 are as named in
that report (N2 and N6:
`test_a_value_copied_from_a_page_tab_cites_it_and_records_citing_a_tab_stay_apart`;
N4: `test_a_value_above_the_window_s_node_is_sent_back_with_the_way_down`).

## Execution Evidence

All commands from `/Users/tzz/Projects/private/idi/pydelity` on `27ddc55`,
2026-12-10.

- `node .standards/bin/check.mjs` before any change: 5 problems, all in this
  report (it was `COMPLETE` without AC-052 to AC-056). Fixed by reopening it.
- Baseline before any Tester change: `.venv/bin/pytest --numprocesses auto -q -p
  no:randomly tests`: 535 passed, 7 failed, the seven tests the development
  plan's DEV-023 and DEV-025 evidence lists, each asserting a replaced rule
  (six on the grades table's order, one on records citing only a page tab).
- Test mistakes corrected while writing: the mapper's instructions have no
  "Text to copy." paragraph (P3); a list of two headings in the `citations`
  message is joined by "or" (V3).
- Test validity, each test run with `src` from an earlier commit
  (`git archive <commit> src` into the scratchpad, `PYTHONPATH`), command
  `.venv/bin/pytest -q -p no:randomly -p no:cacheprovider <file> -k ...`:
  - `0c46867` (before DEV-023): T1, V3 and M1 fail (no record-heading
    `citations` failure; no lesson headings in the contents' context; the
    activities join Lesson 1 through the shared heading). So do the order tests
    and V1/V2.
  - `80d42da` (DEV-023 only): T1, V3 and M1 pass. N4 fails on the way-down
    message's new sentence, and V1/V2 on the grade's heading copy being sent
    back too (more requests than expected).
  - `376501e` (before DEV-025): the six order tests and M2/M3 fail on order
    only (M2/M3 give the old order Grades, notes' item, table row); V1/V2 fail
    on order only, so the heading rule holds there.
  - `d56c87e` (before DEV-026): P1 and P2/P3 fail.
- Full suite before the V2 reproducer: `.venv/bin/pytest --numprocesses auto -q
  -p no:randomly tests`: 548 passed.
- Quality gates before the V2 reproducer, outside the session's command sandbox
  (uv's cache):
  - `just lint`: exit 0 (ruff, ty, interrogate 100%, markdownlint, zizmor; three
    STANDARDS records left unformatted by Prettier, as before). It regenerated
    `docs/src/content/docs/reference/projection-checks.md` from the changed
    docstrings; that Documenter file was restored to HEAD.
  - `just test`: exit 0. 548 passed; the docstring examples 94 passed, 1
    skipped; coverage 95%.
  - `just build`: exit 0. `twine check --strict` passed for the wheel and the
    sdist, and the description length check passed.
  - `uv run --locked prek run --all-files --show-diff-on-failure`: exit 0.
- Searches on the 1195 added lines of `git diff 1a3570b HEAD -- src` and
  `git diff HEAD -- tests`: process terms, and named languages, document types
  or writing directions: none.
- V2 reproducer on HEAD: `.venv/bin/pytest -q -p no:randomly -p no:cacheprovider
  --basetemp=<scratchpad>/bt tests/pydelity/projecting/test_projection.py -k
  holding_a_list_takes`: 1 failed (one projector request for the notes' window,
  where two are expected). The run's `domain.json` has `"title": "Notes"` on the
  root, cited from the notes' heading, and every check of both answers passed.
  `walk_answer` on a lesson, activity and step schema (scratch script, no
  request) gives `holders` `('/lessons/0', '/lessons/0/activities/0')` for a
  step window under an activity, so the lesson's title passes there too.
- `node .standards/bin/check.mjs` after this report and the routing in `STATE.md`: passed, exit 0.
- Still-valid evidence reused: the earlier passes' results for every AC marked
  "reused" (`1a3570b..27ddc55` changes `src` only in the five files above, and
  every other module's tests pass on HEAD). Developer's self-checks and scratch
  runs on the real runs' saved outputs were read as claims only.

## Open Findings and Dependencies

- Implementation defect, owner Developer (DEV-024; AC-056, AC-001; design
  **Checks**, "Headings on the holding record", and **Risks**): `shape` lets a
  heading of the window stand on every record above the target that has a
  property leading to the window's node, not only on the nearest record above
  the target. `_walk_record` adds each such record to `AnswerWalk.holders`
  (`projecting/validators.py`), so where a record further up also leads to the
  node's type, a heading copied there passes. The design says a heading on a
  record further up still fails, and that only the nearest record above the
  target can take a heading. Reproducer: V2,
  `projecting/test_projection.py::test_the_record_holding_a_list_takes_its_heading_and_a_record_above_it_does_not`
  (the root's title takes the notes' heading). The same holds for a lesson
  above an activity when both have steps of one `$defs` type. DEV-024's note
  that `holders` covers the nearest record above a target does not hold for
  these schemas. For a window whose answer gives no value at the target (a
  window that holds only a heading), the design does not say which of several
  such records holds the node; if the correction needs that settled, it is
  Architect's.
- AC-031 (the regenerated reference page), AC-032 (guide), AC-044, AC-054:
  pending Documenter's rerun, then final review. AC-038, AC-046, AC-055: pending
  the user's real runs.

## Resume or Handoff

Routed: `IMPLEMENTATION` failure to Developer (`TESTING` to `DEVELOPING`,
recovery frame 3, `ResumeAt` `TESTING`). Frames 1 and 2 stay below it.

Next action on the `RESUME`: restore Suspended Assignment 2, reconcile the
corrected `validators.py` (and any other changed file), rerun V1/V2 and N4 and
the full suite, rerun `just lint` (restoring any regenerated Documenter page),
`just test`, `just build` and `prek`, then complete this report and hand off
forward to implementation Reviewer (`REVIEWING_IMPLEMENTATION`).

History: the passes on `1a3570b`, `f2e9f39`, `55354b7`, `53d0b91` and `7dde2b1`
completed earlier.

### Suspended Assignment 2

`Recovery Frame`: `3` `Recovery Reason`: `shape lets a heading of the window stand on every record above the target whose property leads to the window's node, not only the nearest record above the target, so a heading copied onto a record further up passes (verification report, Open Findings and Dependencies; AC-056, AC-001).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD 27ddc55; scope 45b1d59fc25c; spec e16afcc1f8c2; plan d08751f1ebff; validators.py 4de0be36bdb8, merging.py 7db1862995c0, places.py 00a5125a572f, projecting/prompts.py 418acb774f21, proposing/prompts.py c66dad5e08c4; tests test_projection.py f9ade6fd83f1, conftest.py d7c935989775, test_domain_schema.py 797bb8b09005 (uncommitted)` `Next Action`: `Reconcile the corrected source, rerun V1/V2, N4 and the full suite, run just lint (restore any regenerated Documenter page), just test, just build and prek, then complete this report and hand off forward to Reviewer (IMPLEMENTATION) under frame 2.`

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`

Restored on 2026-12-08 after Developer's `RESUME` for that earlier frame 1
(`TESTING` to `DEVELOPING`, F-1) and completed. That frame was popped; the
current frames 1 and 2 are different frames.
