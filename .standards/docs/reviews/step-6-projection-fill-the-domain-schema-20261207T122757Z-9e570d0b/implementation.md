<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `IMPLEMENTATION`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the sixth pass, the last rerun state of recovery frame 2 (the user's
rework from `DOCUMENTING`, owner `SCOPING`, `RerunThrough`
`REVIEWING_IMPLEMENTATION`, `ResumeAt` `DOCUMENTING`). Frame 1 stays below it
(the final review's `final-deliverable.md#F-005` to `#F-008`, in this folder,
`RerunThrough` `DOCUMENTING`, `ResumeAt` `REVIEWING_FINAL`). The fifth pass
ended on `fc7ad25` with no open finding. Since then the scope added work item
12 and AC-052 to AC-056 and retired AC-051, the design added decisions 12 and 13
and build steps 9 and 10, and Developer built DEV-023 to DEV-026 (with DEV-024's
frame 3 correction).

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: AC-001 to AC-036, AC-038, AC-041 to
  AC-050, AC-052 to AC-056. Retired: AC-037, AC-039, AC-040, AC-051.
- Contract (git blob, first 12 characters):
  - Scope
    `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `45b1d59fc25c` (was `482815d293b4`): work item 12, AC-056 under work item 1,
    two new non-goals, AC-051 retired.
  - Design
    `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `e16afcc1f8c2` (was `5768498b8ec7`): decision 6 (the holding record's
    heading, identifying places above the node), decisions 12 and 13, record
    sections and record headings under **Placement and windows**, the heading
    exception of `shape` and the record-heading rule of `citations` under
    **Checks**, **Order** under **Merge**, **Proposal rules**, and technical
    criteria under AC-001, AC-011, AC-012, AC-056, AC-052 and AC-053.
  - Plan
    `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `2e9481dbee4d`: `COMPLETE`, cadence `AFTER_IMPLEMENTATION`, increment
    `NONE`, DEV-001 to DEV-026 `DONE`.
  - Verification report
    `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `985fee4537f8`: `COMPLETE`, `REVERIFY`, purpose `FULL`, target `NONE`, on
    `0822570`.
  - Final review `final-deliverable.md` in this folder `e1396726d262`;
    documentation record
    `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `ff31a941ee1d`; context `.standards/CONTEXT.md` `f1ed59cd42a7`. All three
    unchanged since the fifth pass.
- Range: `fc7ad25..5412135` on `tz6/step6`. Code changes: `80d42da` (DEV-023),
  `376501e` (DEV-024), `d56c87e` (DEV-025), `27ddc55` (DEV-026), `0822570`
  (DEV-024's frame 3 correction). Tests: `b97964d`. The rest are scope, design,
  plan, verification and `STATE.md` commits. `5412135` changes only the
  verification report and `STATE.md`, so `src` and `tests` at HEAD are those of
  `0822570`, the tree Tester verified. The `STATE.md` moves since `14a3c00` are
  legal: frame 2 pushed by the user's rework from `DOCUMENTING`, frames 3 and 4
  pushed and popped through Scoper and Architect, frame 2 given `RerunThrough`
  `REVIEWING_IMPLEMENTATION`, Architect's frame 3 corrections popped with no
  rerun, `DEVELOPING` to `TESTING`, frame 3 from `TESTING` to `DEVELOPING` and
  back, then here. The tree is clean apart from this report.
- Source blobs at HEAD: `projecting/places.py` `00a5125a572f`,
  `projecting/validators.py` `7f6fdcce0d5d`, `projecting/merging.py`
  `7db1862995c0`, `projecting/prompts.py` `418acb774f21`,
  `proposing/prompts.py` `c66dad5e08c4`; `projecting/projection.py`
  `4dea03d26a97` (unchanged). Tests: `tests/pydelity/projecting/test_projection.py`
  `f3b1f1d5efe0`, `tests/pydelity/projecting/conftest.py` `d7c935989775`,
  `tests/pydelity/proposing/test_domain_schema.py` `797bb8b09005`.
- Real-run data, read only, gitignored: the twelve runs under
  `pydelity-output/real-0.6.0d/default/` (`document.json`,
  `schema_notes.json`, `domain.json`, `projection/*.json`). Their answers were
  made before DEV-023 to DEV-026, so they show the new windows, checks and merge
  on the old answers only.
- User style `.standards/user-styles/reviewer/tony.md` (`f522cb51e7db`): no
  backwards compatibility. Saved answers and proposals from earlier builds
  being reused under the new instructions (design **Risks**) is not a finding.
  No compatibility code was found in the added lines.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. No helper agents were used. Scripts are in
  `/private/tmp/claude-501/s/387959762364/scratchpad/`. The authoring
  sessions' models are not known.
- Inspected by me: every source change in `fc7ad25..HEAD` (`places.py`:
  `_record_headings`, `_record_nodes`, `_window_records`, `_context`'s
  `belongs`, `Window.headings` and `record_headings`; `validators.py`:
  `_heading_failures`, `_holder_headings`, `_holding_records`, `_leads_to`,
  `array_record_headings`, the walk's `targets`, `holders` and `item_nodes`;
  `merging.py`: `_identify`, `_ordering_unit`, `_combined`, `_merge_objects`,
  `merge_answers`' context; both `prompts.py` modules), their callers
  (`_read`, `_emit`, `run_projection_checks`, `make_windows`,
  `projector_instructions`, `verifier_instructions`), and the new tests. Not
  re-inspected: code unchanged since the fifth pass, whose conclusions stand
  because it did not change and the full suite passes.
- The scope's review rule: only defects that make delivered output wrong, lose
  money, fail a run, or break a function the acceptance review relies on, on
  input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence in the verification report (T1, V1 to V3,
M1 to M3, P1 to P3 are its new scenarios). "Probe" are my diagnostics on the
real runs' saved data (see **Checks and Results**).

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 windows by record, unit nodes, page furniture, way down | Earlier passes; N1, N2, N4; code unchanged apart from the rules below | Supported |
| AC-001, AC-011 record sections and record headings; `citations`' record-heading rule (design criterion) | T1, V3; `_record_headings`, `_record_nodes`, `_window_records`, `_heading_failures` read; probes `probe_rh2.py`, `probe_pulaar.py` | Supported. Pulaar `part:u-p0046-004` has `u-p0045-016` and `u-p0046-005` for `/properties/lesson_blocks/items`; `section:u-p0145-005` has `u-p0144-023` for it and `u-p0144-025` for the activities. Their saved answers fail the new rule and no other saved answer in the twelve runs does. Citing the record heading instead passes every check and re-merges to 335 lesson blocks (was 337) with no `domain_invalid` (was 3) |
| AC-001, AC-016 keyed-record context on record sections through `$ref` and `anyOf` (design criterion) | V3; `_record_nodes` doctest; `_context` read | Supported |
| AC-011 above the node, only the record headings it cites identify an item (design criterion) | M1; `_identify` read | Supported |
| AC-012 order by ordering unit, then merge order (design criterion) | M2, M3, the grades merge test, "identifying places"; `_ordering_unit`, `_identify`, `_combined` read; probes `probe_order.py`, `probe_toc.py` | Supported. Re-merging every run's saved answers: IMNCI `chart_sections`, Pulaar `lesson_blocks` and W-9 `instructions` no longer step back in reading order (10, 1 and 1 steps back with `fc7ad25`'s code). IMNCI's first table of contents now lists pages 15 to 20 before 67 to 89 (the Annex entries came between 69 and 15 before). Object and merge-issue counts equal each saved `domain.json` in all twelve runs |
| AC-056, AC-001 the holding record takes a heading of the window; nothing further up (design criterion) | V1, V2, N4; `_holder_headings`, `_holding_records`, `_leads_to` read; probes `probe_wolof.py`, `probe_gpf.py` | Supported. Wolof `section:u-p0016-001`: a copy or quote of `u-p0016-001` in the domain's `punctual_learning_heading` passes, with or without a value at the target; a plain string fails `shape`; a copy on the cover's title fails `shape`; the re-merge gives `strings` `/domains/0/punctual_learning_heading` citing `u-p0016-001`. gpf_reading `section:u-p0030-001` with a root field added for "TABLE 5…": a heading-only answer passes, fills that field, and Grade 1 keeps its own title with no `values_differ` |
| AC-056 projector and verifier instructions (design criterion) | Inspection of `projecting/prompts.py`; `projector_instructions` and `verifier_instructions` printed | Supported: both hold the heading sentences and the record-heading sentence |
| AC-002, AC-003, AC-004, AC-005, AC-006, AC-007, AC-008, AC-009, AC-010 | Earlier passes; suite passes | Supported |
| AC-013, AC-014, AC-015, AC-016, AC-017, AC-018 | Earlier passes; suite passes; crash probe `fuzz_new.py` | Supported. Mutated saved answers of six runs (citations swapped to window and context places, copies dropped into record fields, items shuffled) raise nothing in the checks or the merge |
| AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030 | Earlier passes; code unchanged; suite passes | Supported |
| AC-031 reference pages | Generator run on a scratch clone of HEAD (unformatted); Tester's `just lint` run | Permitted later dependency: Documenter (see below) |
| AC-032 projection guide | `guides/projection.md` unchanged since the fifth pass | Permitted later dependency: Documenter |
| AC-033 mocked providers | Suite | Supported |
| AC-034 quality gates | Suite, doctests, ruff, ty, interrogate below; Tester's `just lint`, `just test`, `just build`, `prek` on the same `src` and tests | Supported for this phase |
| AC-035 neutrality | Search of added `src` lines | Supported. Only doctest example data names lessons; the proposal paragraphs name no language, document type or writing direction |
| AC-036 no process terms | Search of added `src` lines | Supported, no match |
| AC-038, AC-046 real runs | None in this phase | Permitted later dependency: the user, in final review |
| AC-041, AC-042, AC-043, AC-044 (code side), AC-045, AC-047, AC-048, AC-049, AC-050 | Earlier passes; code unchanged; suite passes | Supported. AC-044's docs are below |
| AC-044 docs for requests too long | Final review checked them on `0a7ac34` | Permitted later dependency: Documenter's rerun and final review |
| AC-052, AC-053 proposal rules | P1, P2, P3; `proposer_instructions` read | Supported: both paragraphs sit between "Text to copy." and "Other text." in the PDF and text forms, the verifier's rules are `proposer_instructions(None, as_text=…)`, the mapper's are unchanged, and the words are the ones the user approved with DEV-026 |
| AC-054 domain schema guide | None in this phase | Permitted later dependency: Documenter |
| AC-055 real runs with the default instructions | None in this phase | Permitted later dependency: the user, in final review |

Technical criteria in the design: **Placement and windows** (record sections
through `$ref` and `anyOf`, the keyed-record context on them, a window's record
headings), **Checks** (`shape`'s heading exception on the nearest record above
each target, the way-down message's sentence, `citations`' record-heading rule
and its message), **Merge** (identifying places above the target, ordering
places and ordering units, stable sort from the merge order), **Requests** (the
projector's and verifier's sentences) and **Proposal rules** all hold in the code
as written. The earlier criteria hold as in the fifth pass.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `5412135`, clean
tree apart from this report, macOS, Python 3.13.9 from `.venv`, 2026-12-10. No
provider or network call was made.

- `node .standards/bin/check.mjs` before starting: 5 problems, all in this
  report (`COMPLETE` from the fifth pass without AC-052 to AC-056). Fixed by
  reopening it.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly -p no:cacheprovider tests`:
  exit 0, 548 passed.
- `.venv/bin/pytest --doctest-modules src -q -p no:randomly -p no:cacheprovider`:
  94 passed, 1 skipped.
- `ruff check scripts src tests`, `ruff format --check scripts src tests` (148
  files), `ty check`, `interrogate src` (100%): passed. The tree stayed clean.
- Test validity: `src` of `fc7ad25` extracted with `git archive` to
  `…/scratchpad/oldfc7/src` and put first on `PYTHONPATH`. The nine new or
  changed tests for this rerun (T1, V3, M1, M2 and M3, V1 and V2, N4, the grades
  order test, P1, P2 and P3) all fail there and pass on HEAD.
- Real-run probes, no model request:
  - `probe_rh2.py`: in all twelve runs, the only window whose record headings
    for an array told apart by places above its node come from neighboring
    records alone is Pulaar's `part:u-p0046-004`, the case the rule is for. The
    only saved answers failing the record-heading rule are Pulaar's two.
  - `probe_pulaar.py`: those two answers citing `u-p0046-005` and `u-p0144-023`
    pass every check; the re-merge has 335 lesson blocks and no
    `domain_invalid` (337 and 3 with the saved answers).
  - `probe_order.py`: re-merge of every run with HEAD's code and with
    `fc7ad25`'s; results in the table above.
  - `probe_toc.py`: IMNCI's first table of contents, pages in order on HEAD.
  - `probe_wolof.py`, `probe_gpf.py`: the AC-056 cases in the table above.
  - `fuzz_new.py`: three rounds on each of imnci, Wolof, gpf_reading, the
    gazette, the W-9 and Pulaar; no exception.
- Reference pages: `scripts/generate_reference_docs.py` on a scratch clone of
  HEAD (`…/scratchpad/clone`), exit 0, not formatted with Prettier. The
  projection checks page's **Places and windows** still runs the context list's
  three items together as one bullet, leaves `place_furniture` in the text in
  parentheses, and leaves out the paragraphs on `$defs` entries, record sections
  and holding paths (AC-031 below). Tester's `just lint` run regenerated the
  committed page with 45 insertions and 22 deletions, so the committed page is
  stale.
- `just lint`, `just test`, `just build`, `prek run --all-files`: not run here
  (uv's cache is outside the sandbox). Tester ran each on the same `src` and test
  blobs, exit 0.
- Python 3.14: not run. CI runs it.
- `node .standards/bin/check.mjs` after writing this report: see **Progress and
  Conclusion**.
- Superseded: the fifth pass's results on `fc7ad25`.

## Findings

No material findings in this pass. F-001 to F-007 were resolved in earlier
passes and are kept for history.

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
  - **A holding record when the answer gives no target** (Developer's open point
    under DEV-024, assessed by Tester): with no value at the target, as for a
    window that holds only a heading, every record whose own property leads to
    the window's node may take the heading. In a schema where one `$defs` type is
    held by two records on one path (a lesson's steps and its activity's steps),
    either may take it. No real run's schema does this, the copy must still be
    of a heading unit of the window, and the design's **Risks** already accept a
    heading of the window in a holding record's field that is not that heading's.
  - **A record whose own section is placed inside it** (new): when the notes
    place a record's own section at a node inside the record rather than at the
    array's items, while other sections of the array are placed at its items,
    the window gets only the neighboring records' headings, and `citations` makes
    the record above cite one of them, so its content joins a neighbor. In the
    twelve runs the only window with neighbor-only record headings above its node
    is the Pulaar contents table, the case the rule is for (`probe_rh2.py`).
  - **Recursive schemas**: where one `$defs` record type nests in itself, a
    record above the node may cite a record heading of another level and pass,
    and then stays apart from its record. The design's **Risks** name this ("one
    of its array's record headings, not the right one").
  - The fifth pass's limitations stand: sent furniture joining its section's
    window, one failure reported twice, slide-deck footers, a required value in
    another section's window, ancestor headings above the target (now only for
    arrays with no record headings), bridging records, arrays that change to
    places, the survey verifier cut, chain windows stopping after a failing
    window, other chain-window and text-form details, survey range details,
    AC-045 depth, and old run folders (no compatibility asked).
  - Saved proposals and window answers are reused under the new instructions,
    which no fingerprint holds (design **Risks**); the real runs for AC-055 need
    fresh output folders or `overwrite`, as the plan says.
- Permitted later dependencies:
  - AC-031 (Documenter): fix the generator (`scripts/generate_reference_docs.py`,
    `projection_checks_page` and `_CHECK_REFERENCES`) so the projection checks
    page keeps the context list's three bullets apart, drops the parenthesized
    function name, and keeps the paragraphs on `$defs` entries, record sections,
    record headings and holding paths from `places.py`'s docstring; regenerate
    from the changed docstrings of `places.py`, `validators.py` and `merging.py`;
    pass `just lint` and CI's changed-file check (also AC-034).
  - AC-032 (Documenter): `guides/projection.md` describes the corrected rules:
    a heading of the window copied or quoted into an `x-verbatim` field of the
    record holding its node (and a non-`x-verbatim` field not filled that way),
    record headings and the `citations` rule above the node, and array order by
    the first unit each item gives, then the model's order. `just docs-build`
    passes.
  - AC-044 (Documenter): unchanged by this frame's code; Documenter confirms in
    its rerun.
  - AC-054 (Documenter): the domain schema guide says how a proposal treats text
    printed in more than one language or place and a heading printed above a
    list or table, as the design's **Docs** lists.
  - AC-038, AC-046 and AC-055 (the user): real runs on the fixed code with the
    default instructions, in fresh output folders or with `overwrite`, reviewed
    in final review with spend from `cost.jsonl`.
- No blocking user question.

## Progress and Conclusion

- Sixth pass complete. Every input changed since the fifth pass was reconciled:
  the scope's new and retired IDs, the design's new rules and criteria, DEV-023
  to DEV-026, the tests in `b97964d`, and the verification report. Conclusions
  for code outside `fc7ad25..HEAD`'s changes are kept because that code did not
  change and the full suite passes on HEAD.
- The full Developer gate (plan `COMPLETE`, DEV-001 to DEV-026 `DONE`, increment
  `NONE`) and the full Tester gate (report `COMPLETE`, `FULL`, 548 passed on
  `0822570`, whose `src` and tests HEAD keeps) hold for the current
  implementation, as the protocol's **Full Verification Boundary** requires.
- The code follows the revised design for the user's three projection
  corrections and the heading's field, and the saved real-run data shows each
  one: the two Pulaar answers that split lessons are now sent back and, once
  they cite their lesson's heading, join it; IMNCI's chart sections and table of
  contents, Pulaar's lessons and the W-9's instructions are in reading order;
  the Wolof domain takes its "Apprentissages ponctuels" heading. The proposal
  rules are in the proposer's and its verifier's instructions. Whether the models
  follow them shows only in the real runs (AC-038, AC-046, AC-055).
- Gate: passed. No open finding or material gap. AC-031, AC-032, AC-044 and
  AC-054 wait on Documenter, and AC-038, AC-046 and AC-055 on the user in final
  review.
- `node .standards/bin/check.mjs` after writing this report: passed. Inputs
  rechecked just before the handoff: HEAD `5412135`, only this report changed.
  After the move to `DOCUMENTING` in `STATE.md`, `check` reports 5 problems, all
  in Documenter's record (`COMPLETE` from before AC-052 to AC-056); Documenter
  reopens it in its rerun.
- Next: frame 2 reaches its `RerunThrough`, so it is popped and the workflow
  resumes `DOCUMENTING` (`RESUME`). Frame 1 stays, with `RerunThrough`
  `DOCUMENTING` and `ResumeAt` `REVIEWING_FINAL`.
- Plain-language summary: the work can go back to documentation. The fixes you
  asked for are in the code and tested: a lesson piece printed before its
  lesson's heading, or a step under an activity, must now name its lesson's
  heading, so it joins that lesson; lists stay in the order the PDF prints them;
  a heading printed above a list can fill its own field on the record that
  holds the list; and the schema proposal now asks for a field per language and
  a field for each list or table heading. Replaying your saved runs shows each
  fix where the runs went wrong. Documenter still has to fix one generated
  reference page and update the projection and domain schema guides, and the
  real runs for AC-038, AC-046 and AC-055 are still yours to make in final
  review.
