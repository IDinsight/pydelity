<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `IMPLEMENTATION`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the seventh pass, the last rerun state of recovery frame 2 (the user's
rework from `DOCUMENTING`, now owned by `ARCHITECTING`, `FailureType`
`ARCHITECTURE`, `RerunThrough` `REVIEWING_IMPLEMENTATION`, `ResumeAt`
`DOCUMENTING`). Frame 1 stays below it (the final review's
`final-deliverable.md#F-005` to `#F-008`, in this folder, `RerunThrough`
`DOCUMENTING`, `ResumeAt` `REVIEWING_FINAL`). The sixth pass ended on `2dfadf7`
with no open finding. Since then the user asked for whole-record windows that
fill the schema from the root; the design was revised, Developer built DEV-027
and DEV-028, and Tester reverified.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: AC-001 to AC-036, AC-038, AC-041 to
  AC-050, AC-052 to AC-056. Retired: AC-037, AC-039, AC-040, AC-051. The scope
  did not change since the sixth pass.
- Contract (git blob, first 12 characters; each equals HEAD):
  - Scope
    `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `45b1d59fc25c` (unchanged).
  - Design
    `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `fbeacfdc6819` (was `e16afcc1f8c2`, revised in `3f17d9f`): windows by
    top-level section cut at the size limit, context of headings above and
    furniture, every answer filled from the root, the small-window rules
    (record sections, record headings, way down, holding records) dropped,
    identifying and ordering places, `shape` and `citations` rewritten, the
    estimate with cache reads, and build steps 11 and 12.
  - Plan
    `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `4868e18ee32e`: `COMPLETE`, cadence `AFTER_IMPLEMENTATION`, increment
    `NONE`, DEV-001 to DEV-028 `DONE`.
  - Verification report
    `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `a679b3e1c961`: `COMPLETE`, `REVERIFY`, purpose `FULL`, target `NONE`, on
    `8f01c90` with the tests later committed in `b57c550`.
  - Final review `final-deliverable.md` in this folder `e1396726d262`;
    documentation record
    `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `ff31a941ee1d`; context `.standards/CONTEXT.md` `f1ed59cd42a7`. All three
    unchanged since the sixth pass.
- Range: `2dfadf7..b57c550` on `tz6/step6`. `3f17d9f` (design and `STATE.md`),
  `8a91c3d` (DEV-027), `8f01c90` (DEV-028), `b57c550` (tests, verification
  report, `STATE.md`). The `STATE.md` moves are legal: frame 2 pushed by the
  user's rework from `DOCUMENTING`, Architect forward to `DEVELOPING`, the
  stepwise pause between DEV-027 and DEV-028, `TESTING`, then here.
  `artifacts/next_cycle_inputs.md` gained the four items the design leaves
  unfixed, under "Pushed to later steps".
- Source blobs at HEAD: `projecting/places.py` `857ed76ca895`,
  `projecting/prompts.py` `c82b0f24fe31`, `projecting/validators.py`
  `b9159c0aa6e6`, `projecting/merging.py` `89a1ba14f312`,
  `projecting/projection.py` `4c1b6a44e21f`, `projecting/schemas.py`
  `79d1326e8ad9`, `projecting/agents.py` `c7b704d0e614`, `projecting/llm.py`
  `28e5f8cdb3e8`, `costs/budget.py` `a6201d09e128`, `costs/pricing.py`
  `b64506397fa9`, `pipeline/runner.py` `80d4e0b9ba98`. Tests:
  `tests/pydelity/projecting/test_projection.py` `718386aeda08`,
  `tests/pydelity/projecting/conftest.py` `2e9f8a3166a3`,
  `tests/pydelity/costs/test_budget.py` `b40eb49e4ae0`,
  `tests/pydelity/test_cli.py` `3e6671b6cabe`,
  `tests/pydelity/pipeline/test_runner.py` `58d015ff0746`,
  `tests/pydelity/report/test_html.py` `27b4d86ba32d`, fixture
  `projection_answers/irs_form_1040a_1965_scan.json` `c921448b948c`. Each
  matches the verification report.
- Dirty tree apart from this report: `docs/src/content/docs/reference/cost-jsonl.md`
  and `reference/projection-checks.md`, changed at 12:34 on 2026-12-10 before
  my checks, not by me (likely a `just lint` run regenerating them). They are
  what `scripts/generate_reference_docs.py` writes for HEAD, after Prettier.
  They are Documenter's files; left as found (AC-031 below).
- Real-run data, read only, gitignored: the eleven runs with a `document.json`
  under `pydelity-output/real-0.6.0d/default/` (afrikaans, bls, caps,
  gpf_reading, pulaar, imnci, w9, arabic, chinese, gazette, wolof) and
  `records/`. Their answers were made for the old small windows, so they show
  the new windows, checks and merge on old answers only.
- User style `.standards/user-styles/reviewer/tony.md` (`f522cb51e7db`): no
  backwards compatibility. Old window answer files no longer load (the inputs
  lost `heading_path` and `target`); `load_answers` gives a `damaged_output`
  warning and asks again. That is a break with the earlier build, not a
  finding. No compatibility code was found in the added lines.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. No helper agents were used. Scripts are in
  `/private/tmp/claude-501/s/202023057134/scratchpad/`. The authoring
  sessions' models are not known.
- Inspected by me: every source change in `2dfadf7..HEAD`. `places.py`:
  `make_windows`, `_cut`, `_pack`, `_context`, `_top_section`,
  `place_furniture`, `place_units`, `unit_positions`, `Window`. `prompts.py`:
  `_ANSWER`, `_CITING`, `_EVIDENCE`, `_FILLING`, `_VERBATIM`, `window_request`.
  `validators.py`: `_required_problems`, the `citations` rule, `_place_failures`,
  `walk_answer`. `merging.py`: `_Context` (identifying and ordering places).
  `projection.py`: `_window_limit`, `WindowInputs`, `window_request_sizes`,
  `window_request_sizes_before_notes`. `costs/budget.py`: `WindowRequestSize`,
  `estimate_projection`, `_price`. `costs/pricing.py`: `price_usage`,
  `_config_price`. Their callers (`run_projection`, the runner, the CLI
  estimate, the report) and every changed or new test. A search of `src` for
  each removed name found none left.
- The scope's review rule: only defects that make delivered output wrong, lose
  money, fail a run, or break a function the acceptance review relies on, on
  input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence in the verification report (E1, W1, W2
are its new scenarios; N1, N3, N4, N9, V1, M2/M3 and scenarios 1, 6 and 17
were rewritten for the new windows). "Probe" are my diagnostics on the real
runs' saved data (see **Checks and Results**).

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001, AC-016 windows by top-level section wherever the reading order prints it; size limit `max_output_tokens // 2`; cuts before a section heading, a run over the limit cut between units (design criterion) | W1, W2, scenario 3, N9; `make_windows`, `_cut`, `_pack`, `_top_section` read; probes `probe_old.py`, `probe_new.py` | Supported. In all eleven runs each placed unit is in exactly one window, IDs are unique, every window holds one top-level section in reading order, every cut starts at a heading, and no window passes 64,000 printed characters unless it is one unit. 479 of HEAD's 501 windows hold the same units as a window the test built from the old code (bls, imnci, arabic, chinese and gazette all of them) |
| AC-001 each unit line gives its node, left out at the root; furniture by its own entry, other furniture on the pages as context | Placement test, N1; `place_furniture`, `_context` read | Supported. Sent furniture in a window with no flow unit on its pages is only the page-0 mastheads and logos of arabic, chinese and gazette, which go to `before_first_heading` and fill root fields |
| AC-001, AC-016 context: headings above the first unit not held, then furniture on its pages (design criterion) | W2, scenario 1; `_context` read; `probe_new.py` | Supported. Every window equal by units to the old one has the same context and nodes |
| AC-002 missing required property not sent back; filled after merge | N3, scenario 6; `_required_problems` read | Supported: only key fields of keyed-array items are sent back |
| AC-003, AC-007 the root may cite nothing; any other record must cite | Scenario 17, V1; the `citations` rule read | Supported |
| AC-004, AC-005, AC-006, AC-008, AC-009, AC-010 | Suite; saved answers re-checked (`probe_new.py`) | Supported. The saved answers of every window equal by units pass the new checks |
| AC-011 identifying places: window units and context headings, never furniture (design criterion) | Scenario 1, page-tab test, N9; `_Context` read; probe re-merge | Supported. Merging the saved answers over the test's windows gives each run's saved `domain.json` value and issues, except Pulaar `/sessions` 338 to 336 and activities 488 to 487, the context-heading joins the design expects |
| AC-012 order by ordering unit from the window's own units; context never sets it (design criterion) | M2/M3, page-tab test; `_Context.units` read | Supported |
| AC-013, AC-014, AC-015, AC-018 | Suite; N1; fuzz probe `fuzz.py` | Supported. Mutated saved answers of all eleven runs raise nothing in the checks or the merge |
| AC-017 no walk, check, merge, fill or validation raises; default limit 64,000 printed characters | Suite, W2, `fuzz.py`; `_window_limit` read | Supported |
| AC-019, AC-020, AC-021, AC-022, AC-023, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030 | Suite with the CLI, runner and report tests updated for one IRS window | Supported |
| AC-024 estimate: answer from printed characters, shared part as a cache read after the first `concurrent_requests` windows, capped at `max_output_tokens` (design criterion) | E1 (2 rows); `estimate_projection`, `_price`, `price_usage` read; probe `probe_estimate.py` | Supported. Default settings over the eleven runs: estimate 51.55 USD against 54.70 USD spent, per run 0.57 to 1.48 of spend, as Developer reported. The scope sets no accuracy target |
| AC-031 reference pages | Generator run on a scratch clone of HEAD; the two dirty pages | Permitted later dependency: Documenter (see below) |
| AC-032 projection and costs guides | `guides/projection.md` unchanged (line 311 still describes the way down) | Permitted later dependency: Documenter |
| AC-033 mocked providers | Suite | Supported |
| AC-034 quality gates | Suite, doctests, ruff, ty, interrogate below; Tester's `just lint`, `just test`, `just build`, `prek` on the same `src` and tests | Supported for this phase |
| AC-035 neutrality | Search of added `src` lines | Supported, no match |
| AC-036 no process terms | Search of added `src` lines | Supported, no match |
| AC-038, AC-046 real runs | None in this phase | Permitted later dependency: the user, in final review |
| AC-041, AC-042, AC-043, AC-044 (code side), AC-045, AC-047, AC-048, AC-049, AC-050 | Earlier passes; code unchanged; suite passes | Supported. AC-044's docs are below |
| AC-044 docs for requests too long | Final review checked them on `0a7ac34` | Permitted later dependency: Documenter's rerun and final review |
| AC-052, AC-053 proposal rules | P1, P2, P3; `proposing/` unchanged | Supported |
| AC-054 domain schema guide | None in this phase | Permitted later dependency: Documenter |
| AC-055 real runs with the default instructions | None in this phase | Permitted later dependency: the user, in final review |
| AC-056 a heading copied into the holding record's `x-verbatim` field passes and cites it; projector instructions (design criterion) | V1; `_ANSWER` read | Supported |

Technical criteria in the design: **Placement and windows** (top-level
sections, the limit, `_cut` and `_pack`, window IDs with `#n`, context),
**Requests** (every sentence the design lists is in `_ANSWER`, `_CITING`,
`_EVIDENCE`, `_FILLING` or `_VERBATIM`, and the old way-down and record-heading
paragraphs are gone; the piece line), **Checks** (`shape` on key fields only,
`citations` on every record but the root, `places` within window and context),
**Merge** (identifying and ordering places, fill after merge) and **Costs**
(cache reads, printed characters, `TYPICAL_WINDOW_OUTPUT_TOKENS`, the cap) all
hold in the code as written. The earlier criteria hold as in the sixth pass.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `b57c550`, tree as
above, macOS, Python 3.13.9 from `.venv`, 2026-12-10. No provider or network
call was made.

- `node .standards/bin/check.mjs` before starting: passed.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly -p no:cacheprovider tests`:
  exit 0, 548 passed.
- `.venv/bin/pytest --doctest-modules src -q -p no:randomly -p no:cacheprovider`:
  83 passed, 1 skipped.
- `ruff check scripts src tests`, `ruff format --check scripts src tests` (148
  files), `ty check`, `interrogate src` (100%): passed.
- Test validity: `src` of `3f17d9f` (before DEV-027) first on `PYTHONPATH`:
  the projection, CLI, runner and report tests give 24 failed, 72 passed
  (Tester counted 22; the replaced and new tests all fail either way). `src` of
  `8a91c3d` (before DEV-028): the costs tests give 2 failed (both E1 rows), 24
  passed.
- Real-run probes, no model request:
  - `probe_old.py`: rebuilt the test's windows with `2dfadf7`'s code and found
    every saved answer (504 windows).
  - `probe_new.py`: HEAD's windows, the invariants in the table above, the new
    checks on the saved answers of every window equal by units (no failure),
    and the merge over the test's windows (value and issues as in the table).
  - `probe_estimate.py`: the default-settings estimate for each run against its
    spend.
  - `probe_furniture.py`: where sent furniture with no flow unit on its pages
    goes.
  - `fuzz.py`: three rounds on each of the eleven runs; no exception.
- Reference pages: `scripts/generate_reference_docs.py` on a scratch clone of
  HEAD (`…/scratchpad/clone`), exit 0. Its output matches the two dirty pages
  before Prettier. The projection checks page drops the two context bullets
  after "A window's context is what its request gives besides its units:" and
  leaves `place_furniture` in the text in parentheses (AC-031 below).
- `just lint`, `just test`, `just build`, `prek run --all-files`: not run here
  (uv's cache is outside the sandbox). Tester ran each on the same `src` and
  test blobs, exit 0.
- Python 3.14: not run. CI runs it.
- Superseded: the sixth pass's results on `5412135`.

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
  - **Two items citing the same context heading**: two items of one array that
    cite only the same parent heading from different windows join into one.
    The design's **Risks** accept this.
  - **Sent furniture grouped by its own section path**: a page tab with its own
    entry that labels the next top-level section joins the previous section's
    window, because its `section_path` is where its page broke. No such case in
    the eleven runs (the Pulaar and Afrikaans tabs are context only).
  - **Languages in separate top-level sections**: where a document prints each
    language under its own top-level heading (Afrikaans), the windows follow the
    headings, so each language is its own window.
  - **Answers near the output limit**: a window of 64,000 printed characters
    asks for an answer near `max_output_tokens`; gpf_reading's largest is 63,406
    characters. A truncated answer is retried and reported as before.
  - **The estimate**: 0.57 to 1.48 of spend per run; the scope sets no target.
  - The sixth pass's limitations that still apply stand: one failure reported
    twice, slide-deck footers, a required value in another section's window,
    bridging records, arrays that change to places, the survey verifier cut,
    chain windows stopping after a failing window, other chain-window and
    text-form details, survey range details, AC-045 depth, and old run folders
    (no compatibility asked). The limitations on holding records, record
    sections and recursive record headings went with those rules.
  - Saved proposals and window answers from earlier builds are not reused
    safely under the new instructions, which no fingerprint holds; the real
    runs for AC-038, AC-046 and AC-055 need fresh output folders or
    `overwrite`.
- Permitted later dependencies:
  - AC-031 (Documenter): fix the generator (`scripts/generate_reference_docs.py`)
    so the projection checks page keeps both context bullets and drops the
    parenthesized `place_furniture`; regenerate `reference/projection-checks.md`
    and `reference/cost-jsonl.md` (the new `TYPICAL_WINDOW_OUTPUT_TOKENS`);
    pass `just lint` and CI's changed-file check (also AC-034). The two pages
    are already regenerated, uncommitted, in the working tree.
  - AC-032 (Documenter): `guides/projection.md` describes whole-record windows
    by top-level section and the size limit, context, identifying and ordering
    places, the root needing no citation, and the estimate; the costs guide
    gives the projection estimate with cache reads. `just docs-build` passes.
  - AC-044 (Documenter): unchanged by this frame's code; Documenter confirms in
    its rerun.
  - AC-054 (Documenter): the domain schema guide's proposal rules, as the
    design's **Docs** lists.
  - AC-038, AC-046 and AC-055 (the user): real runs on the fixed code with the
    default instructions, in fresh output folders or with `overwrite`, reviewed
    in final review with spend from `cost.jsonl`.
- No blocking user question.

## Progress and Conclusion

- Seventh pass complete. Every input changed since the sixth pass was
  reconciled: the design's rework, DEV-027 and DEV-028, the tests in
  `b57c550`, and the verification report. The scope did not change, so the
  inventory is the sixth pass's. Conclusions for code outside
  `2dfadf7..HEAD`'s changes are kept because that code did not change and the
  full suite passes on HEAD.
- The full Developer gate (plan `COMPLETE`, DEV-001 to DEV-028 `DONE`, increment
  `NONE`) and the full Tester gate (report `COMPLETE`, `FULL`, 548 passed on
  `8f01c90`, whose `src` HEAD keeps, with the tests HEAD commits) hold for the
  current implementation, as the protocol's **Full Verification Boundary**
  requires.
- The code follows the revised design. On the saved real-run data the new
  windows are nearly all the windows the old code already sent whole, the
  saved answers pass the new checks, and the merge gives the same domain apart
  from the context-heading joins the design expects. Whether the models fill
  the schema well from the root shows only in the real runs (AC-038, AC-046,
  AC-055).
- Gate: passed. No open finding or material gap. AC-031, AC-032, AC-044 and
  AC-054 wait on Documenter, and AC-038, AC-046 and AC-055 on the user in final
  review.
- `node .standards/bin/check.mjs` after writing this report: passed. Inputs
  rechecked just before the handoff: HEAD `b57c550`, only this report and the
  two regenerated reference pages changed. After the move to `DOCUMENTING` in
  `STATE.md`, `check` reports 5 problems, all in Documenter's record
  (`COMPLETE` from before AC-052 to AC-056); Documenter reopens it in its
  rerun.
- Next: frame 2 reaches its `RerunThrough`, so it is popped and the workflow
  resumes `DOCUMENTING` (`RESUME`). Frame 1 stays, with `RerunThrough`
  `DOCUMENTING` and `ResumeAt` `REVIEWING_FINAL`.
- Plain-language summary: the work can go back to documentation. Projection now
  sends each top-level part of the PDF whole, cut only when it is too long, and
  every answer fills the schema from the top. Replaying your saved runs gives
  the same windows almost everywhere, the old answers still pass, and the
  merged result is the same apart from two Pulaar sessions joining the ones
  they belong to. The new estimate comes to 51.55 USD for runs that cost
  54.70 USD. Documenter still has to fix the generated reference page and
  update the projection, costs and domain schema guides, and the real runs for
  AC-038, AC-046 and AC-055 are still yours to make in final review.
