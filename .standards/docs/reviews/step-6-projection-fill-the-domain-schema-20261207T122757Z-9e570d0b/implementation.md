<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `IMPLEMENTATION`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the fourth pass. Recovery frame 2 (this review's F-006 and F-007) is
closed, and the review resumes inside recovery frame 1 (the final review's F-001
to F-005), whose rerun goes through `DOCUMENTING`. The third pass ended on
`47fd2e8` with F-006 and F-007 open. Since then the design, plan, verification
report and five source and test files changed. The scope did not.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: AC-001 to AC-036, AC-038, AC-041 to
  AC-050. Retired: AC-037 (replaced by AC-038), AC-039 (by AC-047), AC-040 (by
  AC-049).
- Contract (git blob, first 12 characters):
  - Scope
    `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `482815d293b4` (unchanged).
  - Design
    `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `f3ab1cedc2d2` (was `a24954c946f8`). `e18ec52` adds the array-key rule to
    **Walking an answer** and **Merge**, a technical criterion for AC-010,
    AC-011 and AC-015, and two risks.
  - Plan
    `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `09308c5c9549`: `COMPLETE`, cadence `AFTER_IMPLEMENTATION`, increment
    `NONE`, DEV-001 to DEV-017 `DONE`.
  - Verification report
    `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `07ef9563bc34`: `COMPLETE`, `REVERIFY`, purpose `FULL`, target `NONE`.
  - Final review `final-deliverable.md` in this folder `8a8aa1a5cbca`; context
    `.standards/CONTEXT.md` `f1ed59cd42a7` (both unchanged).
- Range: `47fd2e8..1f5f866` on `tz6/step6`, five commits after this report's
  own `637c8df`: `26c25cf` (F-006), `e18ec52` (design, recovery frame 3 under
  Architect), `36e5787` (array keys), `55354b7` (F-007), `1f5f866` (tests). The
  workflow moves in `STATE.md` across these commits are legal: frame 3 pushed
  and popped by Architect, frame 2's rerun through `TESTING`, then `RESUME`
  here. The whole branch is `main...HEAD`, merge base `477d215`. The tree is
  clean apart from this report.
- Changed source blobs at HEAD: `projecting/merging.py` `209694eb7713`,
  `projecting/validators.py` `acec01d1577a`, `surveying/survey.py`
  `2b085c205850`, `surveying/schemas.py` `a48920fe80da`. Tests:
  `tests/pydelity/projecting/test_projection.py` `ebe382e37407`,
  `tests/pydelity/test_context_window.py` `a543ad22e015`, the blobs the
  verification report names. `assembling/llm.py` `e6d35d2b3a07` is unchanged.
- User style `.standards/user-styles/reviewer/tony.md` (`f522cb51e7db`): no
  backwards compatibility. Breaks with earlier files are not findings. No
  compatibility code was found in the added lines.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. No helper agents were used in this pass. The third pass's scripts
  were copied to `/private/tmp/claude-501/s/125279355374/scratchpad/` (`proj/`,
  `survey/`) and rerun there. The authoring sessions' models are not known.
- Inspected by me: every source and test change in the range, the design
  change, the proposing step's `x-key` rule (`proposing/validators.py`
  `check_keys`), the survey's other joins (`_range_request`, `_joined`), and the
  merge's other array paths (`_settle`, `_groups`, `_segment`). Not
  re-inspected: code outside the range, whose third-pass conclusions stand
  because it did not change and the full suite passes.
- The scope's review rule: only defects that make delivered output wrong, lose
  money, fail a run, or break a function the acceptance review relies on, on
  input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence in the verification report. "Repro" are
my diagnostics (see **Checks and Results**).

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 windows by record, unit nodes, keyed-record context | Third pass; code unchanged | Supported |
| AC-002 validation; the fill of required properties | "fill", "nothing filled" tests; repro `p3_fill.py`; fuzz | Supported. Filled objects now take their schema node from validation, and `p3_fill.py` gives the same paths as before |
| AC-003 citations on objects and strings | "kind by required", "citations without `x-key`" tests; repros `p2b_blocks.py`, `p2_union.py`; `fuzz_kinds.py` | Supported. F-006 resolved |
| AC-004 places check | Third pass; code unchanged | Supported |
| AC-005 verbatim, entry markers in quotes | Third pass; code unchanged | Supported |
| AC-006 plain and translation | Third pass; code unchanged | Supported |
| AC-007 pages | Third pass; code unchanged | Supported |
| AC-008 translation change | Third pass; code unchanged | Supported |
| AC-009 key-path IDs, `$n` | "kinds key differently" and "kept apart" tests (`$place` IDs) | Supported |
| AC-010 merge, combined lists, `null` gives way | "kept apart" test; `_merged_rule` read; fuzz | Supported, with the new key rule. Re-grouping kept items is a limitation (below) |
| AC-011 position keys by identifying places | "kinds key differently", "kept apart" tests; repro `p1_bridge.py` | Supported. A bridging record is a limitation (below) |
| AC-012 order | "kept apart" test (reading order) | Supported |
| AC-013, AC-014 coverage, retries and conflicts | "citations without `x-key`" test (sent back once); third pass | Supported |
| AC-015 every schema the subset allows | "kind by required", "kinds key differently", "kept apart" tests; `fuzz_kinds.py` | Supported. F-006 resolved; the design's array-key criterion holds |
| AC-016 runs to the end; `window_uncited` | Fuzz (3,000 answers, nothing raises); third pass | Supported |
| AC-017 stops only on unusable answers | Third pass; code unchanged | Supported |
| AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028 | Second pass (code unchanged since); suite passes | Supported |
| AC-029 `run.json` and `cost.jsonl` | "range answer off its pages" test (`record.review`); repro `s3_out_of_range_kept.py` | Supported. F-007 resolved |
| AC-030 `report.html` | "range answer off its pages" test (failure text in the report); objects' paths from F-006's fix | Supported |
| AC-031 reference pages | Generator run on a scratch clone | Permitted later dependency: Documenter. `scripts/generate_reference_docs.py:1472` still raises `ValueError` on the `places.py` docstring. The pages must be regenerated for the changed `validators.py` and `merging.py` docstrings too, and `just lint` and CI's changed-file check must pass |
| AC-032 projection guide | None in this phase | Permitted later dependency: Documenter. Guide covers the corrected rules, including the array keys and `citations` on every array told apart by places; `just docs-build` passes |
| AC-044 docs for requests too long | None in this phase | Permitted later dependency: Documenter. Guides and reference pages describe ranges, windows, the text form, the review list (now with a range's off-range failures) and the stop |
| AC-033 mocked providers | Suite run below | Supported |
| AC-045 too-long tests on both providers | Long-PDF tests, plus "range answer off its pages" | Supported. Depth gaps are limitations |
| AC-034 quality gates | Suite, doctests, ruff, ty, interrogate below; Tester's `prek` and `just lint-*` runs | Supported for this phase. `just lint` waits on AC-031's generator fix |
| AC-035 neutrality | Search of added `src` lines | Supported, no match |
| AC-036 no process terms | Search of added lines in `src`, `tests`, `scripts` | Supported, no match |
| AC-038 real runs | None in this phase | Permitted later dependency: the user, at sign-off, with spend from `cost.jsonl` |
| AC-046 Pulaar run | None in this phase | Permitted later dependency: the user, at sign-off |
| AC-041, AC-042, AC-043, AC-048, AC-049, AC-050 | Third pass; code unchanged; suite passes | Supported |
| AC-047 survey in page ranges | "range answer off its pages" test; repros `s3_out_of_range_kept.py`, `s1`, `s2`, `s2c`, `s6`, `s7` | Supported. F-007 resolved. The verifier-cut case is a limitation |

Technical criteria in the design: the projection rules (**Windows by record**,
**Walking an answer**, **Merge**, **Fill**, **`domain.json`**) hold, including
the new rule that an array is told apart by key fields only when all its array
nodes, and every array merged at its location, give the same `x-key` naming
fields. `domain.json`'s `objects` take their schema node from the walk of the
filled value, which the design's "one per object in `value`" and the walk rules
support. **Survey in page ranges** holds: a kept range answer joins on its own
pages only. **Text in place of PDF pages**, **Chains in windows of pages** and
**Spend and reuse of split requests** hold as in the third pass.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `1f5f866`, clean
tree apart from this report, macOS, Python 3.13.9 from `.venv`, 2026-12-09. No
provider or network call was made.

- `node .standards/bin/check.mjs` before starting: passed.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: exit 0, 534
  passed.
- `.venv/bin/pytest --doctest-modules src -q -p no:randomly`: 87 passed, 1
  skipped (includes the new `_array_items`, `_array_node` and `validate_value`
  examples).
- `ruff check`, `ruff format --check scripts src tests` (148 files formatted),
  `ty check`, `interrogate src` (100%): passed. A bare `ruff format --check`
  also lists Python blocks in `.agents/` skill files and
  `docs/src/content/docs/guides/verifiers.md`. No hook or recipe formats those,
  and none changed in this range.
- `just lint`: not runnable here (the uv cache is outside the sandbox). The
  generator run directly on a scratch clone of HEAD
  (`…/scratchpad/clone`, `.venv/bin/python scripts/generate_reference_docs.py`)
  still raises `ValueError` at `scripts/generate_reference_docs.py:1472`
  (`projection_checks_page`). Owned by Documenter under AC-031.
- `prek run --all-files`: not run (its log and the uv cache are outside the
  sandbox). Tester's run on `55354b7` with the committed tests passed, and only
  this report changed since.
- Python 3.14: not run (`uv sync --offline` lacks the 3.14 wheels). CI runs it.
- Test validity: `src` of `47fd2e8` extracted with `git archive` to
  `…/scratchpad/old47/src` and put first on `PYTHONPATH`. The five new tests all
  fail there for the defect each targets: wrong kind on the paragraphs, the two
  "Grade" steps merged into one, a missing second request with the
  `citations` failure, and region pages `[1, 0, 2]` in place of `[1, 2]`. All
  pass on HEAD.
- Projection repros (`…/scratchpad/proj/`), on HEAD:
  - `p2b_blocks.py`: `/blocks/0` `/$defs/heading`, `/blocks/1`
    `/$defs/paragraph`, no issue. `p2_union.py`: `/$defs/lesson` and
    `/$defs/activity`, all checks pass.
  - `p3_fill.py`: same value and paths as the third pass; filled `meta` gets
    `/properties/grades/items/properties/meta`.
  - `p1_bridge.py`: unchanged (the bridging limitation).
  - `fuzz2.py` (900 random answers): no problem.
  - `fuzz_kinds.py` (new; seeds 1 to 4, 400 iterations each): a schema whose
    plans are `anyOf` of a lesson keying steps by `name` and an activity keying
    them by position, and whose blocks are headings or paragraphs differing by
    `required`. Nothing raises, IDs are unique, output is deterministic, and
    every object without a `domain_invalid` issue validates against the kind
    its `schema_path` names (seed 4: 1,359 steps, 585 lessons, 228 activities,
    439 headings, 368 paragraphs).
- Survey repros (`…/scratchpad/survey/`, paths updated to this scratchpad), on
  HEAD:
  - `s3_out_of_range_kept.py`, with `check_retries` 0 and 2: pages 0-3 keep
    their own regions and `ltr`, no rotation, and `issues` lists four `regions`
    failures, one `rotation` and one `writing_direction`, each naming the range
    4-7.
  - `s1_ranges_indexes.py`, `s2_verifier_ranges.py`, `s2c_nested.py`,
    `s6_holds.py`: same results as the third pass (indexes, directions,
    verifier ranges, nested halves, holds).
  - `s7_cut_hides_failures.py`: unchanged (the verifier-cut limitation).
- `node .standards/bin/check.mjs` after writing this report: see **Progress
  and Conclusion**.
- Superseded: the third pass's results on `47fd2e8`.

## Findings

No open findings. F-006 and F-007 are resolved in this pass. F-001 to F-005 are
the first pass's findings, resolved in the second pass and kept for history.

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
  - **Bridging record** (`p1_bridge.py`): a record citing the identifying
    places of two kept items merges them at the next answer to that array,
    because the merge re-groups kept items each time. The design's **Risks**
    says it "joins the first of them only". Needs an answer that spans two
    items; the merge lists a `values_differ`.
  - **Arrays that change to places** (new): when a later answer makes an array
    told apart by places, the kept items are grouped again by places, as the
    design's **Merge** says ("the kept ones included"). Two kept items with
    different key values that came from different windows and cite the same
    place then merge, with a `values_differ`. Needs record kinds that key one
    array differently and two distinct records citing one place. The proposing
    step's schemas put `x-key` only on array nodes, so they meet this rule as
    designed.
  - **Verifier on a whole survey answer cut into ranges**
    (`s7_cut_hides_failures.py`): clipping hides failures on pages past the end
    of the PDF. Needs a whole answer kept with such a failure and a verifier
    request too long. The verifier's ranges are cut from the whole answer, so no
    range check fails and F-007's `_range_issues` lists nothing for this case
    (`s7` on HEAD). It differs from AC-047's technical
    criterion ("lists the same checks a whole answer would"); recorded for the
    final review.
  - **Chain windows stop after a failing window** (`assembling/llm.py:307`):
    the chain stays split, listed as `chain_split`, even when the next window
    would fix a failure in a continued unit. Nothing is lost and the result is
    flagged.
  - **Chain windows, other:** turning the verifier on reruns the windows at full
    cost; the run summary counts a windowed chain as one review; a window's
    verifier request that is too long, or a two-page window's retry that is too
    long, stops the run after paid answers.
  - **Text form:** a check retry whose conversation passes the window falls to
    the text form and pays the first attempt again; a text-form retry that is
    too long gives the AC-042 message; `pdf_transport` says `upload` for a
    text-form answer; two system sentences still say "a PDF" before "There is
    no PDF".
  - **Survey:** when a range's verifier is too long, `ranges` lists only the
    halves; the range prompt's "page indexes start at 0" still invites F-007's
    mistake, which is now caught and listed. A range failure inside its own
    pages whose message differs from the joined answer's may be listed twice.
  - **AC-045 depth:** no test covers indexes or directions joined across survey
    ranges, the halves review, a window's `max_cost` hold, cutting two levels
    deep, the two-page stop, a window sent back, or the report's
    `chain window` rows. The probes show the code right on each.
  - **Old run folders** (no compatibility asked): a 0.6.0 survey file fails
    validation and is surveyed again; old answer files with a verifier review
    no longer load; when `domain.json` is merged again, arrays that their kinds
    key differently get `$place` IDs.
- Permitted later dependencies:
  - AC-031 (Documenter): fix `scripts/generate_reference_docs.py:1472` for the
    new `places.py` docstring, regenerate and commit the reference pages
    (including the changed `validators.py` and `merging.py` docstrings), and
    pass `just lint` and CI's changed-file check (also AC-034).
  - AC-032 (Documenter): projection guide updated for the corrected rules,
    including the array keys and `citations` rule; `just docs-build` passes.
  - AC-044 (Documenter): guides and reference pages describe requests too long
    for the context window, including a range's off-range failures on the
    review list.
  - AC-038 and AC-046 (the user): real runs reviewed at sign-off, with spend
    from `cost.jsonl`.
- No blocking user question.

## Progress and Conclusion

- Fourth pass complete. Every input changed since the third pass was
  reconciled. Conclusions for code outside `47fd2e8..1f5f866` are kept because
  it did not change and the full suite passes on HEAD.
- The full Developer gate (plan `COMPLETE`, every step `DONE`) and the full
  Tester gate (report `COMPLETE`, `FULL`, 534 passed) hold for the current
  implementation, as the protocol's **Full Verification Boundary** requires.
- F-006 and F-007 are resolved and their tests fail on `47fd2e8`. The frame 3
  array-key rule matches the design, and the new fuzz finds nothing.
- Gate: passed. No open finding or material gap. AC-031, AC-032, AC-044 wait on
  Documenter, and AC-038, AC-046 on the user at sign-off.
- `node .standards/bin/check.mjs` after writing this report: passed. Inputs
  rechecked just before the handoff: HEAD `1f5f866`, only this report changed.
  Prettier 3.10.1 would change this report's table delimiters, so
  `scripts/format_markdown.mjs` leaves it unformatted with a warning, as with
  the earlier passes.
- Next: recovery frame 1 continues its rerun. Forward to `DOCUMENTING`, which is
  its `RerunThrough`; then the frame returns to `REVIEWING_FINAL`.
- Plain-language summary: the work can move on to documentation. Both problems
  from the last pass are fixed and tested: mixed lists like headings and
  paragraphs now get the right kind in `domain.json`, and a long PDF surveyed
  in parts no longer lets one part's details land on another part's pages.
  Those mistakes now show on the review list. Still waiting: the docs and the
  reference-page generator (Documenter), then the final review, and the real
  runs (you, at sign-off).
