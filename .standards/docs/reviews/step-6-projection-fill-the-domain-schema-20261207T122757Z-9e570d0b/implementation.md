<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `IMPLEMENTATION`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

This is the third pass. It runs inside recovery frame 1 (the final review's
F-001 to F-005), whose rerun goes through `DOCUMENTING`. The second pass's
conclusion no longer stands: the scope, design, plan and verification report
changed, 44 files under `src`, `tests` and `scripts` changed, and AC-038 and
AC-041 to AC-050 are new.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: AC-001 to AC-036, AC-038, AC-041 to
  AC-050. Retired: AC-037 (replaced by AC-038), AC-039 (by AC-047), AC-040 (by
  AC-049).
- Contract (git blob, first 12 characters):
  - Scope
    `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `482815d293b4`.
  - Design
    `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `a24954c946f8`.
  - Plan
    `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `1a04c4be9906` (DEV-009 to DEV-017 `DONE`).
  - Verification report
    `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `e9d694b4d8bc` (`COMPLETE`).
  - Final review `final-deliverable.md` in this folder `8a8aa1a5cbca`; context
    `.standards/CONTEXT.md` `f1ed59cd42a7` (unchanged).
- Range: `401eb30..47fd2e8` on `tz6/step6` (the second pass ended on
  `291a2cd`; `401eb30` is the commit the final review assessed). Ten commits:
  `ad963f1` (context-window flag, `PromptPair`), `5a62e5a`, `a03e9f2`, `6f72019`
  (projection corrections), `a6b78be` (text form), `08cbf73` and `2abfc9c`
  (survey ranges), `324b19a` (chain windows), `53d0b91` (report), `47fd2e8`
  (tests). The whole branch is `main...HEAD`, merge base `477d215`. The tree is
  clean apart from this report.
- Key source blobs at HEAD: `surveying/survey.py` `4da1f4f750da`,
  `projecting/merging.py` `8e7e29a4a2cd`, `projecting/validators.py`
  `adcafe9be9b2`, `assembling/llm.py` `e6d35d2b3a07`.
- User style `.standards/user-styles/reviewer/tony.md` (`f522cb51e7db`): no
  backwards compatibility. Breaks with earlier files are not findings. No
  compatibility code was found in the parts read.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. Three helper agents in this chat reviewed survey ranges, chain
  windows and the text form, with scripts under
  `/private/tmp/claude-501/s/800780108514/scratchpad/` (`survey/`, `chains/`,
  `textform/`). I reran each defect they claimed and read the code myself
  before relying on it. The authoring sessions' models are not known.
- Inspected by me: the projection corrections (`places.py`, `validators.py`,
  `merging.py`, `projection.py`, `prompts.py`), the survey's range code, the
  chain window stop, and the report's survey and chain rows. Not re-inspected:
  code outside the range above, whose second-pass conclusions stand because it
  did not change and the full suite passes.
- The scope's review rule: only defects that make delivered output wrong, lose
  money, fail a run, or break a function the acceptance review relies on, on
  input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence in the verification report. "Repro" are
my diagnostics (see **Checks and Results**).

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 windows by record, unit nodes, keyed-record context | Placement, "record window", "keyed-record context" tests; `places.py` read | Supported |
| AC-002 validation; the fill of required properties | "fill", "nothing filled", nullable-record tests; repro `p3_fill.py`; fuzz | Supported |
| AC-003 citations on objects and strings | Grades, open-record, untyped, "fill" tests | Supported. The objects' `schema_path` is wrong for some unions: F-006 |
| AC-004 places check | Failing-answer, open-record, "keyed-record context" tests | Supported |
| AC-005 verbatim, entry markers in quotes | "markers" and verbatim tests; `validators.py` forms read | Supported |
| AC-006 plain and translation | Grades merge test | Supported |
| AC-007 pages | Grades, nullable, open-record, "combined lists" tests | Supported |
| AC-008 translation change | Grades merge test; translation test | Supported |
| AC-009 key-path IDs, `$n` | "identifying places", two-record-kinds tests | Supported |
| AC-010 merge, combined lists, `null` gives way | "combined lists", null test, grades test | Supported |
| AC-011 position keys by identifying places | "identifying places" test; repro `p1_bridge.py` | Supported. A bridging record is a limitation (below) |
| AC-012 order | Grades, "identifying places", "combined lists" tests | Supported |
| AC-013 coverage | Placement, nullable tests | Supported |
| AC-014 retries and conflicts in coverage | Failing-answer, grades, null tests | Supported |
| AC-015 every schema the subset allows | Recursion/`anyOf` test on both providers; repro `p2_union.py`, `p2b_blocks.py` | Finding F-006 (`schema_path` of `anyOf` record kinds) |
| AC-016 runs to the end; `window_uncited` | Tests listed by Tester; `_window_uncited` read | Supported |
| AC-017 stops only on unusable answers | Refusal, cut-off, unknown-type tests; fuzz | Supported |
| AC-018 to AC-028 | Second pass (code unchanged in this range); suite passes | Supported |
| AC-029 `run.json` and `cost.jsonl` | Runner tests; survey and chain `target` text in helpers' probes | Supported for projection. Survey range failures never reach `run.json`: F-007 |
| AC-030 `report.html` | Report tests; `report/html.py` read | Supported. Shows F-006's wrong schema path and omits F-007's failures |
| AC-031 reference pages | `just lint` | Permitted later dependency: Documenter. `scripts/generate_reference_docs.py:1472` raises `ValueError` on the new `places.py` docstring; the pages must be regenerated and committed, and CI's changed-file check pass |
| AC-032 projection guide | None in this phase | Permitted later dependency: Documenter. Guide updated for the corrected rules; `just docs-build` passes |
| AC-044 docs for requests too long | None in this phase | Permitted later dependency: Documenter. Guides and reference pages describe ranges, windows, the text form, the review list and the stop |
| AC-033 mocked providers | Suite run below | Supported |
| AC-045 too-long tests on both providers | Long-PDF tests; test files read | Supported: each kind of request, the AC-041 entries, the AC-043 hold and reuse, and the AC-042 stop are tested. Depth gaps are limitations |
| AC-034 quality gates | Suite, doctests, ruff, ty, interrogate, prek below | Supported for this phase. `just lint` waits on AC-031's generator fix |
| AC-035 neutrality | Search of added `src` lines | Supported (one doctest example with `rtl`, a survey field value) |
| AC-036 no process terms | Search of added lines in `src`, `tests`, `scripts`, `examples`, `docs`, `README.md` | Supported, no match |
| AC-038 real runs | None in this phase | Permitted later dependency: the user, at sign-off, with spend from `cost.jsonl` |
| AC-046 Pulaar run | None in this phase | Permitted later dependency: the user, at sign-off |
| AC-041 pages seen as text on the review list | "long run", "mapping as text" tests; text-form helper probes P4, P7 | Supported |
| AC-042 text too long stops | "text too long" tests; probe P8 | Supported |
| AC-043 `max_cost` and reuse | "range max_cost", "long run" rerun; helpers' hold probes (`s6_holds.py`, `test_holds.py`) | Supported |
| AC-047 survey in page ranges | "long run" on both providers, "survey verifier ranges", "one-page range"; repro `s3_out_of_range_kept.py`, `s7_cut_hides_failures.py` | Finding F-007. The verifier-cut case is a limitation |
| AC-048 text in place of PDF pages | "long run", "mapping as text"; probes P1 to P11 | Supported |
| AC-049 chain windows | "long run"; repro `test_stop.py` | Supported. The stop after a failing window is a limitation |
| AC-050 `PromptPair` | Inspection; byte comparisons with `401eb30` | Supported |

Technical criteria in the design: the projection rules (**Windows by record**,
**Walking an answer**, **Merge**, **Fill**, **`domain.json`**) hold except the
objects' `schema_path` (F-006). **Survey in page ranges** holds except that a
kept range answer is joined unclipped and its failures are dropped from the
review list (F-007). **Text in place of PDF pages**, **Chains in windows of
pages** and **Spend and reuse of split requests** hold, with the limitations
below. Requests that fit are byte-identical to `401eb30`'s on both providers
(survey, chain and text-form helpers each compared them).

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `47fd2e8`, clean
tree apart from this report, macOS, Python 3.13.9 from `.venv`, 2026-12-08. No
provider or network call was made.

- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: exit 0, 529
  passed.
- `.venv/bin/pytest --doctest-modules src -q -p no:randomly`: passed.
- `ruff check`, `ruff format --check`, `ty check`, `interrogate src` (100%):
  passed.
- `just lint`: fails at the docs-reference step:
  `scripts/generate_reference_docs.py:1472` (`projection_checks_page`) splits
  the `projecting/places.py` module docstring and raises `ValueError`. Owned by
  Documenter under AC-031, as the verification report says.
- `prek run --all-files` on a scratch clone of HEAD (the uv cache is outside
  the sandbox): every hook passes except `check` on this report while it was
  mid-edit; the plan's earlier reflow problem is gone (`47fd2e8`).
- Python 3.14: not run (`uv sync --offline` lacks the 3.14 wheels). CI runs
  it.
- Test validity: the new projection tests fail on the `401eb30` source and pass
  on HEAD.
- Projection repros (`/private/tmp/claude-501/s/800780108514/scratchpad/proj/`):
  - `p2b_blocks.py`: blocks are `anyOf` of `heading` (requires `text` and
    `level`) and `paragraph` (requires `text`). The paragraph's object gets
    `schema_path` `/$defs/heading`; at `401eb30` it got `/$defs/paragraph`. The
    value and its validation are right. `p2_union.py` shows the same with open
    records.
  - `p1_bridge.py`: a record citing the identifying places of two kept items
    joins the first, and at the next answer to the array the two earlier items
    merge, with a `values_differ`.
  - `p3_fill.py` and `fuzz2.py` (900 random answers): the fill gives `null`,
    `[]` or empty objects as designed; nothing raises, no duplicate ID, output
    deterministic.
- Survey repros (`…/scratchpad/survey/`, rerun by me):
  - `s3_out_of_range_kept.py`: shown under F-007.
  - `s7_cut_hides_failures.py`: a whole answer kept with rotation 5-99 and a
    region on page 99 of an 8-page PDF lists `regions` and `rotation` when the
    verifier reviews it whole; cut into ranges, the rotation becomes 5-7, the
    region is dropped and nothing is listed.
  - Helper's other probes found correct: indexes and directions across ranges,
    halves review, holds counting the range's pages, temporary files removed,
    cut PDFs keep rendering, only a context-window rejection starts ranges.
- Chain repro (`…/scratchpad/chains/run.sh test_stop.py`, rerun by me): a
  5-page chain in windows 0-2 and 2-4 whose first window still fails
  `verdict_joins` stays split with `chain_split`; without the stop the next
  window fixes it and the chain joins.
- Text-form probes (`…/scratchpad/textform/`): no defect; limitations below.
- `node .standards/bin/check.mjs` after writing this report: see **Progress
  and Conclusion**.
- Superseded: the second pass's results on `291a2cd`.

## Findings

Two open findings, both for Developer. F-001 to F-005 below are the first
pass's findings, resolved in the second pass; they are kept for history.

### F-006 — Objects of an `anyOf` record kind get the first choice's `schema_path`

`Severity`: `P2` `Status`: `OPEN` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/projecting/merging.py:1126` (`_read` takes
  `schema_path` from the answer's walk), `:580` (`_emit`);
  `src/pydelity/projecting/validators.py:1103` (an answer's records need only
  their key fields). Design **Walking an answer** ("A record's schema node is
  its innermost object node: the earliest chosen `anyOf` choice…") and
  **`domain.json`** (`objects`). AC-003, AC-015, AC-030. Regression since
  `401eb30`.
- **Failure case:** a schema whose `blocks` are `anyOf` of `heading`
  (requires `text` and `level`) and `paragraph` (requires `text`). An answer
  gives a heading and a paragraph.
- **Impact:** `domain.json` `objects` and `report.html` label the paragraph
  `/$defs/heading`. Any schema whose record kinds differ by required fields
  (a common shape for document trees) gets the wrong kind for every record that
  fits a later choice. The value and its validation are right, so nothing
  flags it.
- **Evidence:** `p2b_blocks.py` and `p2_union.py` (output under **Checks and
  Results**). Since `required` no longer counts in an answer's walk (the final
  review's F-005 correction), every choice that allows the record's properties
  fits, and the earliest wins.
- **Smallest correction:** take each object's `schema_path` from the walk of
  the filled value, where `required` counts, as validation already does. Check
  that an array's `x-key` is also read from the right choice.

### F-007 — A survey range answer kept with pages outside its range is joined as is, and its failures are dropped

`Severity`: `P2` `Status`: `OPEN` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/surveying/survey.py:163` (`_InRanges._keep`
  joins the kept answer unclipped), `:641` (`_joined`), `:1410`
  (`build_survey` builds `issues` from the combined answer's checks only).
  Design **Survey in page ranges** ("Its page-tied fields … cover only its
  pages, in document indexes"; "Each page keeps the writing direction the range
  that covered it gave"). AC-047, AC-029, AC-030.
- **Failure case:** an 8-page PDF surveyed in ranges 0-3 and 4-7. Range 4-7's
  answer gives its regions, rotation and direction range in the cut PDF's own
  indexes (0-3) on every attempt. The prompts say "page indexes start at 0",
  so this is a likely model mistake. The checks send it back twice, then keep
  it.
- **Impact:** `pdf_survey.json` gives pages 0-3 the regions of pages 4-7, turns
  pages 0-1, and changes pages 0-3's writing direction from `ltr` to `rtl`.
  Later steps read those pages wrong. The failures stay only in
  `ranges[1].checks`; `issues`, `run.json` and `report.html` list nothing.
- **Evidence:** `s3_out_of_range_kept.py`: `ranges[4-7] attempts 3 failed
  checks [('regions', 4), ('rotation', 1), ('writing_direction', 1)]`,
  directions `['rtl', 'rtl', 'rtl', 'rtl', 'ltr', …]`, rotation
  `[(180, 0, 1)]`, whole-PDF checks all passed, `issues` empty.
  `report/html.py:2273` shows only the ranges' spans.
- **Smallest correction:** clip a kept range answer's page-tied fields to its
  range before joining it, and put each range's remaining failures on the
  review list.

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
  - **Verifier on a whole survey answer cut into ranges**
    (`s7_cut_hides_failures.py`): clipping, as the design asks, hides failures
    on pages past the end of the PDF. Needs a whole answer kept with such a
    failure and a verifier request too long. The clipped rotation is a fair
    reading of the answer. It differs from AC-047's technical criterion
    ("lists the same checks a whole answer would"); recorded for the final
    review.
  - **Chain windows stop after a failing window** (`assembling/llm.py:307`):
    the chain stays split, listed as `chain_split`, even when the next window
    would fix a failure in a continued unit. The design lets the full checks
    decide. Nothing is lost, the result is flagged, and the stop saves spend
    when the failure is not carried forward.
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
    halves; the range prompt's "page indexes start at 0" invites F-007's
    mistake.
  - **AC-045 depth:** no test covers indexes or directions joined across survey
    ranges, the halves review, a window's `max_cost` hold, cutting two levels
    deep, the two-page stop, a window sent back, or the report's
    `chain window` rows. The helpers' probes show the code right on each.
    F-006 and F-007 have no test yet; their corrections need one.
  - **Old run folders** (no compatibility asked): a 0.6.0 survey file fails
    validation and is surveyed again; old answer files with a verifier review
    no longer load.
- Permitted later dependencies:
  - AC-031 (Documenter): fix `scripts/generate_reference_docs.py:1472` for the
    new `places.py` docstring, regenerate and commit the reference pages, and
    pass `just lint` and CI's changed-file check (also AC-034).
  - AC-032 (Documenter): projection guide updated; `just docs-build` passes.
  - AC-044 (Documenter): guides and reference pages describe requests too long
    for the context window.
  - AC-038 and AC-046 (the user): real runs reviewed at sign-off, with spend
    from `cost.jsonl`.
- No blocking user question.

## Progress and Conclusion

- Third pass complete. Every input changed since the second pass was
  reconciled; conclusions for AC-018 to AC-028 are kept because their code did
  not change in `401eb30..47fd2e8` and the suite passes.
- The final review's F-001 to F-005 corrections hold: the new tests observe
  each one and fail on `401eb30`. One of them, leaving `required` out of an
  answer's walk, caused F-006.
- Gate: not passed. F-006 and F-007 are open. Route `REVIEWING_IMPLEMENTATION`
  to `DEVELOPING` (`IMPLEMENTATION`), pushing frame 2 above frame 1. After
  Developer's corrections and Tester's tests, this review resumes.
- Next action: on resume, rerun `p2b_blocks.py`, `p2_union.py` and
  `s3_out_of_range_kept.py`, read the new tests, and recheck the survey's and
  the merge's boundaries.
- Plain-language summary: not ready for documentation yet. The fixes from the
  final review work, and long PDFs now get through the survey, assembly and the
  domain schema. Two things put wrong data in the outputs without warning:
  1. In `domain.json`, a record in a list of mixed kinds, like headings and
     paragraphs, can be labeled as the wrong kind.
  2. When a long PDF is surveyed in parts and the model keeps giving the second
     part's details under the wrong page numbers, those details land on the
     first pages (wrong rotation and reading direction), and nothing is listed
     for review.

  Developer fixes both; Tester adds tests. Still waiting on later phases: the
  docs and the reference-page generator (Documenter), and the real runs (you,
  at sign-off).
