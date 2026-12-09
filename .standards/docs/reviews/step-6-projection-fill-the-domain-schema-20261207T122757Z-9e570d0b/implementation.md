<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `IMPLEMENTATION`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the fifth pass, a rerun inside recovery frame 1: the final review's
`final-deliverable.md#F-005` to `final-deliverable.md#F-008` (in this folder),
routed to Architect, with `RerunThrough` `DOCUMENTING` and `ResumeAt`
`REVIEWING_FINAL`. The fourth pass ended on `1f5f866` with no open
finding. Since then the user's rework (DEV-018, DEV-019) and Documenter's docs
landed, the final review ran the real runs, and Architect, Developer and Tester
corrected projection for those four findings. The scope did not change.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: AC-001 to AC-036, AC-038, AC-041 to
  AC-050. Retired: AC-037, AC-039, AC-040.
- Contract (git blob, first 12 characters):
  - Scope
    `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `482815d293b4` (unchanged).
  - Design
    `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `5768498b8ec7` (was `f3ab1cedc2d2`). `6885da5` and `04f71e5` change
    **Places**, **Placement and windows**, **Requests**, **Checks** (`shape`'s
    way-down rule and records-only-the-window-gives rule) and **Merge** (the
    places that can identify an item), with new technical criteria under AC-001,
    AC-002, AC-011, AC-013 and AC-016.
  - Plan
    `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `3e2e9436c82c`: `COMPLETE`, cadence `AFTER_IMPLEMENTATION`, increment
    `NONE`, DEV-001 to DEV-022 `DONE`.
  - Verification report
    `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `afed926913d8`: `COMPLETE`, `REVERIFY`, purpose `FULL`, target `NONE`.
  - Final review `final-deliverable.md` in this folder `e1396726d262` (findings
    `final-deliverable.md#F-005` to `final-deliverable.md#F-008` read as the defects being corrected); documentation record
    `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `ff31a941ee1d`; context `.standards/CONTEXT.md` `f1ed59cd42a7` (unchanged).
- Range: `1f5f866..fc7ad25` on `tz6/step6`. Code changes: `bcf4aa9` (DEV-018,
  stop messages), `f2e9f39` (DEV-019, package description), `98ef642`
  (DEV-020), `eab2622` (DEV-021), `1a3570b` (DEV-022), `fc7ad25` (tests, and the
  regenerated `reference/projection-checks.md`). The rest are docs, design and
  review records. The `STATE.md` moves since `816b368` are legal: frame 1 pushed
  by the final review, Architect's forward to `DEVELOPING` with `RerunThrough`
  `DOCUMENTING`, frame 2 pushed and popped by Architect during DEV-021, then
  `DEVELOPING` to `TESTING` to here. The whole branch is `main...HEAD`. The tree
  is clean apart from this report.
- Changed source blobs at HEAD: `projecting/places.py` `9320d5adfb31`,
  `projecting/merging.py` `7b38358a63f2`, `projecting/validators.py`
  `131d54ef2cbe`, `projecting/prompts.py` `da1d8042007d`,
  `projecting/projection.py` `4dea03d26a97`. Tests:
  `tests/pydelity/projecting/test_projection.py` `5ab1eed14968`,
  `tests/pydelity/projecting/conftest.py` `c639dd936314`, the blobs the
  verification report names. DEV-018's `assembling/llm.py`,
  `surveying/survey.py` and DEV-019's `pyproject.toml` were assessed by the
  final review on `b9d5751` and are unchanged since.
- Real-run data: `pydelity-output/real-0.6.0c/default/` (gitignored), the ten
  runs the final review checked, read only (`document.json`,
  `schema_notes.json`, `domain.json`, `projection/*.json`).
- User style `.standards/user-styles/reviewer/tony.md` (`f522cb51e7db`): no
  backwards compatibility. Saved answers and `domain.json` from earlier builds
  changing is not a finding. No compatibility code was found in the added
  lines.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. No helper agents were used. Scripts are in
  `/private/tmp/claude-501/s/997862350909/scratchpad/`. The authoring sessions'
  models are not known.
- Inspected by me: every source change in `b9d5751..fc7ad25` (`places.py`,
  `merging.py`, `validators.py`, `prompts.py`, `projection.py`), the callers and
  readers of `Window`, `Place.position`, `AnswerWalk` and `_identify`
  (`_window_entries`, `_context`, `_read`, `_resolve`, `_choose`, `_trial`,
  `_window_uncited`, `_write_outputs`), `UnitFigure.description`, and the new
  tests. Not re-inspected: code unchanged since the fourth pass or the final
  review, whose conclusions stand because it did not change and the full suite
  passes.
- The scope's review rule: only defects that make delivered output wrong, lose
  money, fail a run, or break a function the acceptance review relies on, on
  input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence in the verification report (N1 to N9 are
its new scenarios). "Probe" are my diagnostics on the real runs' saved data (see
**Checks and Results**).

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 windows by record, unit nodes | Placement, "record window" tests; earlier passes | Supported |
| AC-001 page furniture sent and as context (design criterion) | N1, N2; `place_furniture`, `_context` read; probe `probe_runs.py`, `probe_ctx.py` | Supported. Gazette: `part:u-p0000-001` at `/properties/issue` holds `u-p0000-001` to `-003`; furniture sent per run as DEV-020 claims; no sent furniture lands in a section's window in any of the ten runs |
| AC-001 way down (design criterion) | N4; 1040A fixture in CLI, runner, report tests; `_answer_value` read | Supported. Probe: 607 way-down failures on Pulaar's old answers, 5 on the slide deck, none elsewhere |
| AC-002 fill, validation, `domain.json` always written | "fill", "nothing filled" tests; earlier passes | Supported |
| AC-002 records only the window gives; figure descriptions (design criterion) | N3, N9, "kind by required"; `_unfilled_failures`, `_required_problems`, `_content` read | Supported. Probe: 17 such failures on Pulaar's old answers (16 illustrations without `description`, one lesson block without `subject`), none elsewhere |
| AC-003 citations, `objects`, `strings` | Earlier tests; suite passes | Supported |
| AC-004 places check, furniture included | N2 | Supported |
| AC-005, AC-006, AC-007, AC-008 | Earlier passes; code unchanged; suite passes | Supported. Window text now holds figure descriptions, which are neither plain versions nor translations |
| AC-009 IDs | "identifying places" (`$n`), earlier tests | Supported |
| AC-010 merge, array keys | Earlier tests; `_merged_rule` unchanged | Supported |
| AC-011 identifying places (design criterion) | "identifying places", N5, N6, N9; `_identify`, `_place_unit`, `_unit_ids` read; probe re-merge | Supported. IMNCI's saved answers re-merge to 182 `chart_sections` (was 11), objects 1,876 to 2,065, `values_differ` 22 to 0; the other nine runs keep every object and issue count |
| AC-012 order, furniture at its page's start | N1, N6; `unit_positions` read | Supported |
| AC-013 coverage without furniture | N1; `coverage_sections` reads the reading flow's placements only | Supported |
| AC-014 retries and conflicts in coverage | Earlier tests | Supported |
| AC-015 any schema | Earlier tests; "kind by required"; the two array-key tests | Supported |
| AC-016 runs to the end; keyed-record context through `$ref` and for key-field arrays | N7, N8; `_holding_items`, `_defs_items`, `_keyed_items` read; probe (Pulaar `part:u-p0046-004` has `u-p0046-005` in context) | Supported |
| AC-017 stops | Earlier tests; walk and merge never raise (citations are filtered to existing places before `_place_unit`) | Supported |
| AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028 | Earlier passes; code unchanged; suite passes | Supported |
| AC-029, AC-030 | Earlier passes; suite passes | Supported |
| AC-031 reference pages | Generator and Prettier run on a scratch clone of HEAD: no drift | Permitted later dependency: Documenter (see below) |
| AC-032 projection guide; package description | `guides/projection.md` unchanged since `b9d5751`; description assessed by the final review | Permitted later dependency: Documenter |
| AC-033 mocked providers | Suite | Supported |
| AC-034 quality gates | Suite, doctests, ruff, ty, interrogate below; Tester's `just lint`, `just test`, `just build`, `prek` on the same tree | Supported for this phase |
| AC-035 neutrality | Search of added `src` lines | Supported. Only doctest example data names lessons; the prompts name generic page furniture |
| AC-036 no process terms | Search of added `src`, `tests`, `scripts` lines | Supported, no match |
| AC-038 real runs | None in this phase | Permitted later dependency: the user, in final review, on the fixed code |
| AC-041, AC-042, AC-043, AC-045, AC-047, AC-048, AC-049, AC-050 | Earlier passes; code unchanged; suite passes | Supported |
| AC-044 docs for requests too long | Final review checked them on `0a7ac34` | Permitted later dependency: Documenter's rerun and final review |
| AC-046 Pulaar run | None in this phase | Permitted later dependency: the user, in final review |

Technical criteria in the design: **Places** (furniture places and positions),
**Placement and windows** (furniture rules 2 and 3, one copy per printed text
per path, furniture context by page, keyed-record context through `$ref` and
always for key-field arrays), **Requests** (figure descriptions, instructions),
**Checks** (`shape`'s two new rules, chunked windows exempt), and **Merge**
(identifying places from the window entry's units, context headings only above
the target, furniture never) all hold in the code as written. The earlier
criteria hold as in the fourth pass.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `fc7ad25`, clean
tree apart from this report, macOS, Python 3.13.9 from `.venv`, 2026-12-09. No
provider or network call was made.

- `node .standards/bin/check.mjs` before starting: passed.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: exit 0, 542
  passed.
- `.venv/bin/pytest --doctest-modules src -q -p no:randomly`: 90 passed, 1
  skipped.
- `ruff check`, `ruff format --check scripts src tests` (148 files formatted),
  `ty check`, `interrogate src` (100%): passed.
- Test validity: `src` of `b9d5751` extracted with `git archive` to
  `…/scratchpad/oldb9/src` and put first on `PYTHONPATH`. Of the seven new and
  three replaced tests, seven fail there (N1, N2 and N6, N3, N4, N5 and N7, N8,
  and "identifying places"), and three pass (N9, which guards against a
  regression, and the two replaced tests whose assertions do not depend on the
  replaced rules), as the verification report says. All pass on HEAD.
- Reference pages: a scratch clone of HEAD (`…/scratchpad/clone`), then
  `scripts/generate_reference_docs.py` and `scripts/format_markdown.mjs` with
  the pinned Prettier from prek's hook environment: exit 0, and the tree is
  unchanged, so the committed pages are what the generator gives. What the
  generator gives is wrong in places (AC-031 below).
- Real-run probes, no model request:
  - `probe_runs.py` rebuilds every run's placements and windows with
    `place_units`, `place_furniture` and `make_windows`, re-merges the saved kept
    answers by window ID with `merge_answers`, and runs
    `run_projection_checks` on each. Results above (furniture, way-down and
    records-only-the-window-gives counts, IMNCI 182 sections, the nine other
    runs' object and issue counts equal to their saved `domain.json`). Windows
    with no saved answer are the new furniture windows (gazette 2, Arabic 2,
    Chinese 2, W-9 1, slide deck 15).
  - `probe_ctx.py`: the gazette's `section:u-p0000-004` has the order heading
    `u-p0000-009` in its context, then the page's furniture; Pulaar's
    `part:u-p0046-004` has the next lesson's heading `u-p0046-005` and the
    page's tabs and footer; the step window `section:u-p0144-027` has its
    lesson's and activity's headings.
  - `probe_dup.py`: a missing key field that is also required, on an item inside
    a record only the window gives, gives two `shape` failures for the one field
    (limitation below).
- `just lint`, `just test`, `just build`, `prek run --all-files`: not run here
  (uv's cache is outside the sandbox). Tester ran each on the same `src` and test
  blobs, exit 0; only this report changed since.
- Python 3.14: not run (`uv sync --offline` lacks the 3.14 wheels). CI runs it.
- `node .standards/bin/check.mjs` after writing this report: see **Progress and
  Conclusion**.
- Superseded: the fourth pass's results on `1f5f866`.

## Findings

No material findings in this pass. F-006 and F-007 were resolved in the fourth
pass, and F-001 to F-005 in the second; all are kept for history.

### F-006 — Objects of an `anyOf` record kind get the first choice's `schema_path`

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** third pass at HEAD `47fd2e8`:
  `src/pydelity/projecting/merging.py:1126` (`_read` takes `schema_path` from
  the answer's walk), `:580` (`_emit`); `src/pydelity/projecting/validators.py:1103`.
  Design **Walking an answer** and **`domain.json`** (`objects`). AC-003,
  AC-015, AC-030.
- **Failure case:** a schema whose `blocks` are `anyOf` of `heading` (requires
  `text` and `level`) and `paragraph` (requires `text`). An answer gives a
  heading and a paragraph.
- **Impact:** `domain.json` `objects` and `report.html` labeled the paragraph
  `/$defs/heading`.
- **Evidence:** `p2b_blocks.py` and `p2_union.py`.
- **Smallest correction:** take each object's `schema_path` from the walk of
  the filled value, where `required` counts, and check that an array's `x-key`
  is read from the right choice.
- **Reassessment:** resolved at HEAD `1f5f866`. `merge_answers` now validates
  the filled value once and `_domain_objects` (`merging.py:528`) takes each
  object's `schema_path` from that walk (`validate_value` returns the whole
  walk). `_Object.schema_path` and the fill's `objects` map are gone.
  `p2b_blocks.py` gives `/$defs/heading` and `/$defs/paragraph`; `p2_union.py`
  gives each record its own kind; `fuzz_kinds.py` finds no object labeled with
  a kind it does not validate against. The `x-key` part went to Architect as
  recovery frame 3: the design now tells an array apart by key fields only when
  all its array nodes give the same `x-key` naming fields, and `_array_items`
  (`validators.py:423`) and `_merged_rule` (`merging.py:955`) apply it within
  and across answers. Tester's "kind by required", "kinds key differently" and
  "kept apart" tests fail on `47fd2e8` and pass on HEAD.

### F-007 — A survey range answer kept with pages outside its range is joined as is, and its failures are dropped

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** third pass at HEAD `47fd2e8`:
  `src/pydelity/surveying/survey.py:163` (`_InRanges._keep`), `:641`
  (`_joined`), `:1410` (`build_survey`). Design **Survey in page ranges**.
  AC-047, AC-029, AC-030.
- **Failure case:** an 8-page PDF surveyed in ranges 0-3 and 4-7. Range 4-7's
  answer gives its regions, rotation and direction range in the cut PDF's own
  indexes (0-3) on every attempt, and is kept with those failures.
- **Impact:** `pdf_survey.json` gave pages 0-3 the regions of pages 4-7,
  turned pages 0-1 and made pages 0-3 `rtl`, with nothing on the review list.
- **Evidence:** `s3_out_of_range_kept.py`.
- **Smallest correction:** clip a kept range answer's page-tied fields to its
  range before joining it, and put each range's remaining failures on the
  review list.
- **Reassessment:** resolved at HEAD `1f5f866`. `_keep` (`survey.py:180`) cuts
  the kept answer to its own pages with `_range_answer` before `_joined`, and
  `build_survey` adds `_range_issues` (`survey.py:945`): each range's
  `regions`, `rotation`, `page_numbering` and `writing_direction` failures not
  already listed. The range's own checks still see the unclipped answer
  (`_range_request` joins it unclipped for checking), so the failures are
  found. `s3_out_of_range_kept.py` now keeps pages 0-3 as range 0-3 gave them
  and lists six failures naming range 4-7. Tester's "range answer off its
  pages" test checks the survey, `run.json`'s review list and `report.html`,
  fails on `47fd2e8` and passes on HEAD.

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

- Limitations (not findings under the scope's review rule):
  - **Sent furniture joins its section's window** (new): a furniture unit placed
    by its own entry joins windows by its own `section_path`, as the design's
    **Placement and windows** says. So if the notes placed a page tab by its own
    entry at a field inside the items that its page-break section is placed at
    (say `/properties/lesson_blocks/items/properties/week`), the tab would join
    the previous record's window and fill that record. None of the ten runs'
    notes does this: every sent furniture unit lands in its own window or in a
    furniture window at the same path. Worth checking in the final review's real
    runs.
  - **One failure reported twice** (new, `probe_dup.py`): in a record only the
    window gives, a missing key field that is also required and has no empty
    value gives two `shape` failures, one from each walk. The answer is sent back
    once either way, and both name the field.
  - **Slide-deck footers** (design **Risks**): footers that differ only by page
    number are each sent, one window per slide (15 new windows, 16 footers in
    `other_text` when the model fills them).
  - **A required value in another section's window** (design **Risks**): a record
    only the window gives is sent back for a required value that a nested window
    in another section gives through `$ref`, a paid retry that cannot succeed
    and a kept `shape` failure. The merge still joins the value.
  - **Ancestor headings above the target**: a record above its target that
    cites an ancestor's context heading as well as its own record's can join two
    records that share that ancestor. This is the bridging-record limitation
    below in another form; the instructions ask for the record's own heading,
    and the re-merged real runs show no such join.
  - The fourth pass's limitations stand: bridging records, arrays that change to
    places, the survey verifier cut, chain windows stopping after a failing
    window, other chain-window and text-form details, survey range details,
    AC-045 depth, and old run folders (no compatibility asked).
  - The commit `eab2622` has a doubled subject line. History only; nothing to
    fix in the deliverable.
- Permitted later dependencies:
  - AC-031 (Documenter): the generated `reference/projection-checks.md`
    **Places and windows** section is wrong as generated from the new `places.py`
    docstring. The context list's three items run together as one bullet ("…
    that it does not hold; - the headings of …"), the function name
    `place_furniture` is left in the text in parentheses, and the paragraphs on
    `$defs` entries and on holding paths are left out. The docstrings of `merging.py`,
    `validators.py` and `prompts.py` changed too. Fix the generator
    (`scripts/generate_reference_docs.py`, `projection_checks_page` and
    `_CHECK_REFERENCES`), regenerate, and pass `just lint` and CI's changed-file
    check (also AC-034).
  - AC-032 (Documenter): `guides/projection.md` describes the corrected rules:
    furniture sent and as context, figure descriptions, the way down, records
    only the window gives, and identifying places; `just docs-build` passes.
  - AC-044 (Documenter): unchanged by this frame's code; Documenter confirms in
    its rerun.
  - AC-038 and AC-046 (the user): real runs on the fixed code, reviewed in final
    review, with spend from `cost.jsonl`. Nearly every projection window is
    asked again.
- No blocking user question.

## Progress and Conclusion

- Fifth pass complete. Every input changed since the fourth pass was
  reconciled. Conclusions for code outside `b9d5751..fc7ad25`'s projection
  changes are kept because that code did not change since the fourth pass or
  the final review and the full suite passes on HEAD.
- The full Developer gate (plan `COMPLETE`, DEV-001 to DEV-022 `DONE`, increment
  `NONE`) and the full Tester gate (report `COMPLETE`, `FULL`, 542 passed) hold
  for the current implementation, as the protocol's **Full Verification
  Boundary** requires.
- The code follows the revised design for `final-deliverable.md#F-005` to `final-deliverable.md#F-008`, and the saved real-run
  data shows each correction: the gazette's issue window and order-heading
  context, the Pulaar contents table's next-lesson context and page tabs in
  context, the 17 records only their window gives sent back for a required
  value, and IMNCI's 182 chart sections. Whether the model now answers as the
  rules expect shows only in the real runs (AC-038, AC-046).
- Gate: passed. No open finding or material gap. AC-031, AC-032 and AC-044 wait
  on Documenter, and AC-038 and AC-046 on the user in final review.
- `node .standards/bin/check.mjs` after writing this report: passed. Inputs
  rechecked just before the handoff: HEAD `fc7ad25`, only this report changed.
- Next: recovery frame 1 continues its rerun. Forward to `DOCUMENTING`, which is
  its `RerunThrough`; then the frame returns to `REVIEWING_FINAL`.
- Plain-language summary: the work can move on to documentation. The four
  problems from the real runs are fixed in the code and tested: header and
  footer text can now reach `domain.json`, each window sees its page's headers
  and tabs, the model is asked again when it leaves out a required value only
  its window has, and IMNCI's sections no longer collapse into their chapters
  (182 again, not 11). One reference page is generated wrong and the projection
  guide is out of date; Documenter fixes those next. The real runs on the fixed
  code are still yours to make in the final review.
