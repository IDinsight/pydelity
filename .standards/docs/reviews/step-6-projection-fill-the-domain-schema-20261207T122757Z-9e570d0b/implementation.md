<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `IMPLEMENTATION`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the eighth pass, the last rerun state of recovery frame 2 (the user's
second rework from `DOCUMENTING`, owner `ARCHITECTING`, `FailureType`
`ARCHITECTURE`, `RerunThrough` `REVIEWING_IMPLEMENTATION`, `ResumeAt`
`DOCUMENTING`). Frame 1 stays below it (the final review's
`final-deliverable.md#F-005` to `#F-008`, in this folder, `RerunThrough`
`DOCUMENTING`, `ResumeAt` `REVIEWING_FINAL`). The seventh pass ended on
`b57c550` with no open finding, and the workflow resumed `DOCUMENTING`. Before
Documenter worked, the user reworked two merge defects found in the
`real-0.6.0f` runs: records one answer gives apart merged by equal key fields
(the Afrikaans video cards 1.13 and 1.16), and windows holding page furniture of
an earlier page sorted out of reading order (the gazette's 告示 before 政令).
Architect revised the design, Developer built DEV-029, and Tester reverified.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: AC-001 to AC-036, AC-038, AC-041 to
  AC-050, AC-052 to AC-056. Retired: AC-037, AC-039, AC-040, AC-051. The scope
  did not change since the seventh pass.
- Contract (git blob, first 12 characters; each equals HEAD `817557b`):
  - Scope
    `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `45b1d59fc25c` (unchanged).
  - Design
    `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `70548bf48cac` (was `fbeacfdc6819`, revised in `9f13966`): **Placement and
    windows** (windows ordered by their first unit of the reading flow, a window
    of furniture only by its first unit), **Merge** (items one answer gives are
    never one item; a keyed record joins the first group with equal key values
    that holds no item from its windows), decisions 1, 6 and 12, the criteria
    under AC-009, AC-010, AC-011 and AC-012, Build Plan step 13, and the new
    risks and rejected alternatives.
  - Plan
    `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `cc6842e44ad8`: `COMPLETE`, cadence `AFTER_IMPLEMENTATION`, increment
    `NONE`, DEV-001 to DEV-029 `DONE`.
  - Verification report
    `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `65cc97399134`: `COMPLETE`, `REVERIFY`, purpose `FULL`, target `NONE`, on
    `b06ee86` with K1 and W3, committed in `817557b`.
  - Final review `final-deliverable.md` in this folder `e1396726d262`;
    documentation record
    `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `ff31a941ee1d`; context `.standards/CONTEXT.md` `f1ed59cd42a7`. All three
    unchanged since the seventh pass.
- Range: `b57c550..817557b` on `tz6/step6`. `4894f4f` (seventh-pass report,
  the two regenerated reference pages, `STATE.md` to `DOCUMENTING`), `b3bf045`
  and `8b8f2f7` (the user's rework: `STATE.md` request and frame 2), `9f13966`
  (design, `STATE.md` to `DEVELOPING`), `b06ee86` (DEV-029: `merging.py`,
  `places.py`, regenerated `reference/projection-checks.md`, plan, `STATE.md`
  to `TESTING`), `817557b` (tests, verification report, `STATE.md` here). Each
  `STATE.md` move is legal: the resume to `DOCUMENTING` popped the earlier
  frame 2; the user's rework pushed the current frame 2 from `DOCUMENTING`
  (`USER_REWORK`, `ARCHITECTURE`); Architect set `RerunThrough`
  `REVIEWING_IMPLEMENTATION` and went forward to `DEVELOPING`; then `TESTING`
  and here. The working tree is clean.
- Source blobs at HEAD: `projecting/merging.py` `4d081492b2c5`,
  `projecting/places.py` `bcf5daa723e6`. No other `src` file changed since the
  seventh pass. Tests: `tests/pydelity/projecting/test_projection.py`
  `3eeaf34a12ff` (K1 and W3 added); every other test file as in the seventh
  pass. Generated pages: `reference/projection-checks.md` `298fcf7bc96b`,
  `reference/cost-jsonl.md` `377d9425f460`.
- Real-run data, read only, gitignored: the 12 runs under
  `pydelity-output/real-0.6.0f/default/` (afrikaans, bls, caps, gpf_math,
  gpf_reading, pulaar, imnci, w9, arabic, chinese, gazette, wolof), made with
  the whole-record windows, so their saved answers match HEAD's windows.
- User style `.standards/user-styles/reviewer/tony.md` (`f522cb51e7db`): no
  backwards compatibility. A run folder made before DEV-029 keeps its
  `domain.json` until it is deleted, unless a moved window changes
  `domain.json`'s fingerprint; the design says so. That is a break with the
  earlier build, not a finding. No compatibility code is in the added lines.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. No helper agents were used. Scripts are in
  `/private/tmp/claude-501/s/767309485379/scratchpad/`. The authoring
  sessions' models are not known.
- Inspected by me: every `src` change in `b57c550..HEAD` (`_groups`, `_Group`,
  `_merge_items`, the removed `_settle` and its call in `merge_answers`, the
  module docstring in `merging.py`; `_window_position`, `make_windows` and the
  module docstring in `places.py`), their callers and neighbors (`_combine`,
  `_merge_objects`, `_merged_rule`, `_place_group`, `_read`, `_emit`,
  `_segment`, `_numbered`, `_sorted`, `merge_answers`, `plan_projection`,
  `_write_outputs`), K1, W3 and the generator's use of `places.py`'s docstring.
  A search of `src` finds no `_settle` in `projecting/` and no other sort of
  windows.
- The scope's review rule: only defects that make delivered output wrong, lose
  money, fail a run, or break a function the acceptance review relies on, on
  input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence in the verification report (K1 and W3 are
its new scenarios). "Probe" is my re-merge of the real runs' saved answers (see
**Checks and Results**). Rows not named below keep the seventh pass's
disposition: the code they rest on did not change, and the full suite passes on
HEAD.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-009, AC-010 two records one answer gives with equal key values are two objects with `$n` IDs, each with its own values and citations, no `values_differ` compares them; another answer's record with those key values merges into the first; one answer alone gives every record it holds (design criterion) | K1; `_groups`, `_numbered`, `_segment` read; probe | Supported. K1 fails on `9f13966` and passes on HEAD. On the Afrikaans run, weeks 4 and 5 now hold cards 1.12 and 1.13, and 1.15 and 1.16, each with its own series label, code and citations (`u-p0083-007`/`u-p0084-003`, `u-p0083-014`/`u-p0084-010`, `u-p0105-012`/`u-p0106-010`, `u-p0105-018`/`u-p0106-018`), IDs `$n` 1 and 2 under the shared title, 893 objects to 895, the 4 `values_differ` issues gone |
| AC-009, AC-010 records with equal key values from different answers still one item; key paths unique | Scenario 2 and earlier merge tests; probe | Supported. Every other run re-merges to its saved value, object IDs and issues |
| AC-010, AC-011, AC-015 items of one answer never one item, keyed or told apart by places; keys only where every array node gives the same `x-key` | K1; the two `anyOf` steps tests; `_place_group` read | Supported. Every group now tracks the windows of all its records; `_settle` is gone, so the first answer's arrays are kept as given |
| AC-012 windows, answer records and the merge in the order of each window's first unit of the reading flow; a window of furniture only by its first unit (design criterion) | W3; N1; `_window_position` read; probe | Supported. W3 fails on `9f13966` and passes on HEAD. Gazette: windows go `before_first_heading`, `section:u-p0000-004`, `section:u-p0000-016`, and the root's properties `issue`, `cabinet_order_category`, `notice_category`, `other_text`. W-9: `before_first_heading` now goes before `section:u-p0000-044` |
| AC-012 array order: ordering unit from the window's own units; ties keep the merge order, which across answers is the windows' order | M2/M3; K1; probe | Supported. Week 5's cards sort 1.15 (`u-p0105-012`), 16.4.B (`u-p0105-013`), 1.16 (`u-p0105-018`), in reading order |
| AC-017 no merge raises | Suite with K1 and W3; probe over 12 runs | Supported |
| AC-031 reference pages | Generator on an archive of HEAD; `reference/projection-checks.md` | Generated pages current (same words as HEAD's). Content still a permitted later dependency: Documenter (see below) |
| AC-032 projection guide | `guides/projection.md` unchanged | Permitted later dependency: Documenter |
| AC-034 quality gates | Suite, doctests, ruff, ty, interrogate below; Tester's `just lint`, `just test`, `just build`, `prek` on `b06ee86` with the same tests | Supported for this phase |
| AC-035 neutrality, AC-036 no process terms | Search of the 88 added `src` lines and the added test lines | Supported, no match |
| AC-038, AC-046, AC-055 real runs | None in this phase | Permitted later dependency: the user, in final review |
| AC-044, AC-054 docs | None in this phase | Permitted later dependency: Documenter |
| AC-001, AC-016 windows by top-level section, the size limit, cuts, each unit's node, context | W1, W2, W3, scenarios 1 and 3, N1, N9; `make_windows` read | Supported as in the seventh pass. DEV-029 changes only the sort of the windows `make_windows` builds |
| AC-002, AC-003, AC-004, AC-005, AC-006, AC-007, AC-008 | Suite; seventh pass | Supported as in the seventh pass (`validators.py`, `prompts.py` and fingerprints unchanged) |
| AC-013, AC-014, AC-018 | Suite; N1; seventh pass | Supported as in the seventh pass |
| AC-019, AC-020, AC-021, AC-022, AC-023, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030 | Suite with the CLI, runner and report tests | Supported as in the seventh pass |
| AC-024 estimate | E1; seventh pass | Supported as in the seventh pass (`costs/` unchanged) |
| AC-033 mocked providers | Suite; K1 and W3 use the stand-in only | Supported |
| AC-041, AC-042, AC-043, AC-044 (code side), AC-045, AC-047, AC-048, AC-049, AC-050 | Earlier passes; code unchanged; suite passes | Supported |
| AC-052, AC-053 proposal rules | P1, P2, P3; `proposing/` unchanged | Supported |
| AC-056 a heading copied into the holding record's `x-verbatim` field passes and cites it | V1; `prompts.py` unchanged | Supported |

Technical criteria in the design changed by this revision: **Placement and
windows** (window order), **Merge** (items of one answer never one item; keyed
records join the first group with equal key values holding none of their
windows; `_settle` gone) and the AC-009 to AC-012 criteria. The code follows
each as written. The other criteria hold as in the seventh pass.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `817557b`, clean
tree, macOS, Python 3.13.9 from `.venv`, 2026-12-10. No provider or network
call was made.

- `node .standards/bin/check.mjs` before starting: passed.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly -p no:cacheprovider tests`:
  550 passed.
- `.venv/bin/pytest --doctest-modules src -q -p no:randomly -p no:cacheprovider`:
  84 passed, 1 skipped (the new `_groups` example included).
- `ruff check scripts src tests`, `ruff format --check scripts src tests` (148
  files), `ty check`, `interrogate src` (100%): passed.
- Test validity: `src` of `9f13966` (before DEV-029, `git archive` into the
  scratchpad, first on `PYTHONPATH`, import path checked): K1 and W3 both fail
  (K1 gets one grade; W3 asks `section:u-p0000-003` first).
- Probe `remerge.py`: for each of the 12 runs in
  `pydelity-output/real-0.6.0f/default/`, links its `document.json`,
  `schema_notes.json` and `projection/` into the scratchpad, plans projection
  with the run's own settings (`plan_projection`, quiet; every window finds its
  saved answer) and writes `domain.json` with `_write_outputs`, no request.
  - With `9f13966`'s `src`: every run gives its saved `domain.json` value,
    object IDs and answer order.
  - With HEAD: Afrikaans, gazette and W-9 change as in the table above, as the
    plan's DEV-029 evidence says. The other 9 runs give the same windows, value,
    object IDs and issues. W-9's value is equal as JSON; its `/form` key order
    now follows the windows (`catalog_number` after `issuing_agency`).
  - `diffruns.py` compares the two merges path by path: Afrikaans differs only
    at `/weeks/3/video_cards` and `/weeks/4/video_cards`; gazette and W-9 only
    in key order.
- Reference pages: `scripts/generate_reference_docs.py` on an archive of HEAD
  (`…/scratchpad/clone`), exit 0; both pages have the same words as HEAD's.
  Tester's `just lint` on `b06ee86` left them unchanged.
- `just lint`, `just test`, `just build`, `prek run --all-files`: not run here
  (uv's cache is outside the sandbox). Tester ran each on the same `src` and
  test content, exit 0.
- Python 3.14: not run. CI runs it.
- Superseded: the seventh pass's results on `b57c550` and its probes on the
  `real-0.6.0d` runs, which predate DEV-029.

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
  - **A later record whose key values several records share**: a later
    answer's record joins the first of them in merge order, which may not be
    the record it continues. The design's **Risks** accept this.
  - **One record given twice in one answer**: a model that gives one record as
    two items with equal key values gets two objects with `$n` IDs, each with
    part of its content. No answer of the 12 runs did so.
  - **Items citing page furniture**: an item that cites its page's tab among its
    window's units still sorts at the start of that page. Ordering items like
    windows changed no array in the 12 runs; the design keeps the rule.
  - **Old run folders**: a folder made before DEV-029 whose window order does
    not move keeps its `domain.json` until `domain.json` and
    `domain_coverage.json` are deleted (the Afrikaans run); the next run merges
    the saved answers again with no request. No compatibility was asked.
  - The seventh pass's limitations stand: two items citing the same context
    heading, sent furniture grouped by its own section path, languages in
    separate top-level sections, answers near the output limit, the estimate's
    spread, the earlier passes' limitations listed there, and saved answers from
    earlier builds reused under changed instructions.
- Permitted later dependencies:
  - AC-031 (Documenter): fix the generator (`scripts/generate_reference_docs.py`,
    `projection_checks_page` takes paragraphs 1 to 4 of `places.py`'s module
    docstring). Since DEV-029 the page shows the window-order paragraph and
    leaves out both the context lead-in ("A window's context is what its
    request gives besides its units:") and its list. Regenerate, then pass
    `just lint` and CI's changed-file check (also AC-034).
  - AC-032 (Documenter): `guides/projection.md` describes whole-record windows
    by top-level section and the size limit, context, identifying and ordering
    places, the root needing no citation, the estimate, that records whose key
    fields are equal merge only across answers, and that windows are sent and
    merged in reading order; the costs guide gives the projection estimate with
    cache reads. `just docs-build` passes.
  - AC-044 (Documenter): unchanged by this frame's code; Documenter confirms in
    its rerun.
  - AC-054 (Documenter): the domain schema guide's proposal rules, as the
    design's **Docs** lists.
  - AC-038, AC-046 and AC-055 (the user): real runs on the fixed code with the
    default instructions, in fresh output folders or with `overwrite`, reviewed
    in final review with spend from `cost.jsonl`.
- No blocking user question.

## Progress and Conclusion

- Eighth pass complete. Every input changed since the seventh pass was
  reconciled: the design's revision, DEV-029, K1 and W3, and the verification
  report. The scope did not change, so the inventory is the seventh pass's.
  Conclusions for code outside `merging.py` and `places.py` are kept because
  that code did not change and the full suite passes on HEAD.
- The full Developer gate (plan `COMPLETE`, DEV-001 to DEV-029 `DONE`,
  increment `NONE`) and the full Tester gate (report `COMPLETE`, `FULL`, 550
  passed on `b06ee86`, whose `src` HEAD keeps, with the tests HEAD commits) hold
  for the current implementation, as the protocol's **Full Verification
  Boundary** requires.
- The code follows the revised design. Re-merging the saved answers of the 12
  `real-0.6.0f` runs changes only what the user reported: the Afrikaans cards
  are kept, the gazette and W-9 merge in reading order, and the other 9 runs are
  unchanged.
- Gate: passed. No open finding or material gap. AC-031, AC-032, AC-044 and
  AC-054 wait on Documenter, and AC-038, AC-046 and AC-055 on the user in final
  review.
- `node .standards/bin/check.mjs` after writing this report: passed. Inputs
  rechecked just before the handoff: HEAD `817557b`, only this report changed.
  After the move to `DOCUMENTING` in `STATE.md`, `check` reports 5 problems, all
  in Documenter's record (`COMPLETE` from before AC-052 to AC-056), as after the
  seventh pass; Documenter reopens it in its rerun.
- Next: frame 2 reaches its `RerunThrough`, so it is popped and the workflow
  resumes `DOCUMENTING` (`RESUME`). Frame 1 stays, with `RerunThrough`
  `DOCUMENTING` and `ResumeAt` `REVIEWING_FINAL`.
- Plain-language summary: the work can go back to documentation. Two video
  cards that one answer gives with the same title are now kept as two cards,
  and the parts of the PDF are sent and merged in the order the PDF prints them.
  Replaying your saved runs without asking the model again gives back the four
  Afrikaans cards, puts the gazette's 政令 before 告示, and leaves the other
  nine runs as they were. Documenter still has to fix the generated reference
  page and update the guides, and the real runs for AC-038, AC-046 and AC-055
  are still yours to make in final review.
