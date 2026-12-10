<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Verification Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b`
`Mode`: `REVERIFY` `Status`: `COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Reason: REVERIFY as the rerun through `TESTING` on recovery frame 2 (user
  rework from `DOCUMENTING`, owner `ARCHITECTING`, `RerunThrough`
  `REVIEWING_IMPLEMENTATION`, `ResumeAt` `DOCUMENTING`), above frame 1 (final
  review `../reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005`
  to `#F-008`, `ResumeAt` `REVIEWING_FINAL`). The rework replaced the
  per-section windows with whole-record windows that fill the schema from the
  root (DEV-027) and reworked projection's estimate (DEV-028). The next state is
  a Reviewer state, so the purpose is `FULL`. This conversation began with the
  Tester invocation and holds no Developer history; the assessment is
  reconstructed from persisted files and the repository.
- Scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `45b1d59fc25c`, unchanged): AC-001 to AC-036, AC-038, AC-041 to AC-050,
  AC-052 to AC-056; AC-037, AC-039, AC-040 and AC-051 retired.
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `fbeacfdc6819`, revised in `3f17d9f`): **Placement and windows** (groups
  by top-level section, size limit of half of `max_output_tokens`, cuts before
  section headings, context), **Requests**, **Checks** (`shape` sends back only a
  missing key field among missing properties; every record but the root cites a
  place), **Merge** (a context heading identifies, page furniture never; ordering
  only from the window's units), estimate rules under **Pipeline**, and the
  technical acceptance criteria under AC-001, AC-002, AC-003, AC-011, AC-012,
  AC-016, AC-017, AC-024 and AC-056.
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `4868e18ee32e`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-028 `DONE`. This pass assesses
  DEV-027 and DEV-028.
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`), reviews and
  documentation record: inputs only. User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`).
- Source: branch `tz6/step6` at HEAD `8f01c90`. Since the last Tester pass
  (`0822570`), `src` changed in `projecting/merging.py` `89a1ba14f312`,
  `projecting/places.py` `857ed76ca895`, `projecting/projection.py`
  `4c1b6a44e21f`, `projecting/prompts.py` `c82b0f24fe31`,
  `projecting/schemas.py` `79d1326e8ad9`, `projecting/validators.py`
  `b9159c0aa6e6` (DEV-027 in `8a91c3d`), `costs/budget.py` `a6201d09e128` and
  `costs/pricing.py` `b64506397fa9` (DEV-028 in `8f01c90`).
- Tests, uncommitted Tester changes on `8f01c90`: `tests/pydelity/projecting/test_projection.py`
  (`f3b1f1d5efe0` to `718386aeda08`), `tests/pydelity/projecting/conftest.py`
  (`d7c935989775` to `2e9f8a3166a3`, docstring only),
  `tests/pydelity/costs/test_budget.py` (`f1c0e8b4df11` to `b40eb49e4ae0`),
  `tests/pydelity/test_cli.py` (`70042bc3d4d8` to `3e6671b6cabe`),
  `tests/pydelity/pipeline/test_runner.py` (`8ae6edc536b8` to `58d015ff0746`),
  `tests/pydelity/report/test_html.py` (`06d6e4a888c6` to `27b4d86ba32d`) and
  `tests/fixtures/projection_answers/irs_form_1040a_1965_scan.json`
  (`7ae7987821a5` to `c921448b948c`). Every other test file as committed.
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local stand-in
  server; no provider call.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`; "long-PDF tests" means
`test_context_window.py`. Scenario names are listed under **Scenario Budget**.
Rows marked "reused" rely on earlier passes and on code this rerun does not
change; every listed test passes on `8f01c90` with the working tree above.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 one outcome per unit; each placed unit in one window, its line giving its node (left out only for the root) | Placement test; "unit inside its section's record" | Verified: the placement test's one window gives every unit's node (`/properties/grades` for section units, `/properties/other_text` for the box's unit) and the coverage report gives each uncited unit's window and path; the other test gives the section's node on the notes' lines and the part's node on its own. Both fail on `3f17d9f`. |
| AC-001 page furniture among a window's units only by its own entry, sent once; other furniture on its pages is context | N1 | Verified: the header and masthead are the `before_first_heading` window's units, the repeated header is not sent, and each window's context lists the other furniture on its pages. Fails on `3f17d9f` (window `part:u-p0000-001`). |
| AC-001, AC-016 windows by top-level section wherever the reading order prints them; limit only passed by one unit; cuts only before a section heading, except inside a run over the limit; context: headings above the first unit not held, then furniture on its pages | W1; W2; scenario 3; scenario 1 (context of the notes' window); N9; report test (`max_output_tokens` 4000) | Verified. W1: unit A's subsection on page 2, after unit B, is in unit A's window; windows are asked in the order of their first units; each context holds its pages' tabs. W2: 115 printed characters at limit 42 give windows of 24, 42 and 49 characters, cut before "Part A" and inside Part B; contexts `[]`, `[Unit one]`, `[Unit one, Part B]`; the second request says "cut into 3 windows ... this is window 2". W1 and W2 fail on `3f17d9f`. |
| AC-001, AC-002 content at another node not sent back; missing required property not sent back; a missing key field fails `shape`; a figure's line gives its description | N4 replacement; N3 replacement; scenario 6 replacement; N9 | Verified: a subject from the notes' window, which fills a note, is kept and conflicts with the table's; a missing required description is not sent back; a missing key `grade` is sent back as `shape: at /grades/0, the object has no "grade"` without naming the missing subject. Each fails on `3f17d9f`. |
| AC-002 `domain.json` always written; nullable required properties filled; other validation failures listed | N3 replacement (`caption` null, `description` listed); N9 (`minutes`); page-tab test (`title`) | Verified: each lists exactly the expected `domain_invalid` issue. |
| AC-003, AC-007 the root may cite nothing; any other record must cite | Scenario 17; the heading test (V1) | Verified: roots without citations pass across the projection tests; scenario 17 sends back a grade with no citation. While rewriting V1 its grades, which cited nothing, were sent back by `citations` until they cited their lines (test mistake corrected). |
| AC-004, AC-005, AC-006, AC-008, AC-009, AC-010 | Tests as in the last pass | Verified: every projection test passes on HEAD; the merge, check and file code they cover is changed only where the rows above say. |
| AC-011 identifying places: window units and context headings, never furniture | Scenario 1 replacement; page-tab test (N6 setup); N9 | Verified: the table's and the notes' items for the "Grades" heading, a unit of the first window and the context of the second, are one item; two lessons on page 2 citing only the same page tab stay apart; the cut activity joins through its heading. Each fails on `3f17d9f`. |
| AC-012 order: ordering unit from the window's own units; context headings and furniture outside the window never set it | M2/M3 replacement; page-tab test | Verified: a row given before its heading in one answer sorts after it; the notes' item citing the context heading sorts at its own line after the table's row; the contents' lesson sorts between Lesson 1 and Lesson 2. |
| AC-013 no furniture in the coverage report | N1 | Verified. |
| AC-014, AC-015, AC-016, AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030 | Tests as in the last pass, with the CLI, runner and report tests updated for one IRS window | Verified: the suite passes; the updated tests assert one projector request, its estimate (3 requests) and summary line, its verifier request and the report's counts. |
| AC-017 no walk, check, merge, fill or validation raises; default limit 64,000 printed characters | Suite; inspection of `config/schemas.py` (`max_output_tokens` default 128,000) and `projection.py` `_window_limit`; W2 | Verified: no projection test raises; the limit is `max_output_tokens // 2`, which W2 runs at 84 (42 exactly fills its second window), so the default gives 64,000. |
| AC-024 estimate: projection line exactly when projection runs; answer from printed characters; shared part as a cache read after the first `concurrent_requests` | E1 (2 rows); `costs/test_budget.py::test_the_estimate_covers_the_later_steps_and_their_verifiers_only_when_they_run` | Verified: E1 gives exactly 0.143 USD and 9 requests, and with the verifier 0.404 USD and 21, from prices under `advanced.models`. Pricing the shared part of the third window asked at the input price would give 0.152, and not capping the third window's answer at `max_output_tokens` 0.153. |
| AC-031 reference pages | `just lint` | Pending Documenter's rerun, then final review: `just lint` regenerates `docs/src/content/docs/reference/projection-checks.md` and `reference/cost-jsonl.md` (the new `TYPICAL_WINDOW_OUTPUT_TOKENS` of 1,000) from the changed docstrings; both were restored to HEAD (Documenter's files). |
| AC-032 docs guide; package description | `just build` | Guide pending Documenter; description passes the length check. |
| AC-033 mocked providers | All projection, proposal and long-PDF tests | Verified. |
| AC-034 quality gates | `just lint`, `just test`, `just build`, `prek` | Verified on `8f01c90` with the working tree above: each exits 0. |
| AC-035 neutrality | 1,033 added lines of `git diff 2dfadf7 HEAD -- src` and `git diff HEAD -- tests` | Verified: no language, document type or writing direction is named. |
| AC-036 no process terms | The same lines | Verified: no plan, acceptance or finding IDs, role or cycle terms, step numbers, dates or decision notes. |
| AC-038, AC-046 real runs | None in this phase | Pending the user. |
| AC-041, AC-042, AC-043, AC-045, AC-047, AC-048, AC-049, AC-050 | Long-PDF tests; earlier inspection | Verified (reused: their code is unchanged since the last pass). |
| AC-044 docs for requests too long | None in this phase | Pending Documenter and final review. |
| AC-052, AC-053 proposal rules | P1; P2; P3 | Verified (reused: `proposing/` unchanged). |
| AC-054 domain schema guide | None in this phase | Pending Documenter, then final review. |
| AC-055 real runs with the default instructions | None in this phase | Pending the user's real runs and acceptance, with spend from `cost.jsonl`. |
| AC-056 a heading copied into the holding record's `x-verbatim` field passes and cites the heading | V1 (heading test) | Verified: each grade's `notes_heading` and the root's `title`, copied from the notes' heading, pass every check with no request sent back, and each `strings` entry cites the heading on page 2. Fails on `3f17d9f` (the root's title is sent back). |
| AC-056 projector instructions | Inspection of `projecting/prompts.py` `c82b0f24fe31` (`_ANSWER`) | Verified by inspection: the heading goes, copied or quoted, in the field the holding object has for it and in no item of the list, and no item is made only to hold it. |

## Scenario Budget

Allocations from earlier passes stand (scenarios 1 to 19, N1 to N9, T1, V1 to
V3, M1 to M3, P1 to P3 and the earlier ones in the table), including the
scenarios this pass removes.

Replaced within their allocations, because DEV-027 replaced the behavior their
old evidence asserted:

- Placement test: one window now holds the box's units, and every line gives
  its node (the old test asserted a separate `part:` window).
- "unit inside its section's record": section units' lines now give the
  section's node (the old test asserted none).
- N1: the furniture window is `before_first_heading` (was `part:u-p0000-001`).
- 3 "combined lists": the nested sections are now one group, so the test cuts
  it into one window per section with `max_output_tokens` 26.
- 1 "identifying places" and M2/M3: the nested notes are cut into their own
  window with `max_output_tokens` 100. A context heading now identifies, so the
  two "Grades" items are one (the old test asserted two). M3's notes item moved
  to `other_text`, so the array it sorts in has no heading item to join.
- 6 "keyed-record context": neighboring records' headings are no longer
  context, and a missing required field is no longer sent back; the note quotes
  its key from its own line, and only the missing key is sent back.
- N6's setup (T1 replaced it): the record-heading `citations` rule is removed.
  The test now shows that two lessons citing only the same page tab stay apart,
  with N2's week copied from a tab kept. It uses N6's `merging.py` allocation;
  T1's `validators.py` allocation stays spent.
- N3: a missing required description is no longer sent back; it is listed as
  `domain_invalid`.
- N4: the way-down rule is removed; content at another node than its unit's is
  kept and merged.
- V1/V2: V2's send-back of a heading on the root is removed; the root's title is
  now kept beside the grades' heading fields.
- N9: `WINDOW_CHARS` is removed; the cut comes from `max_output_tokens` 80.
- CLI, runner and report tests (earlier allocations of `pipeline/runner.py`,
  `report/html.py` and the CLI): the IRS form's dependents are a subsection, so
  the canned answers are one window. The run.json test answers it with only the
  dependents' empty table, so a projection issue is still recorded. The report
  test cuts the form with `max_output_tokens` 4000 into the two windows it had.

Removed, as their rules no longer exist (allocations stay spent): V3
(`$ref` record headings as context), M1 (a parent heading cited by two
lessons), N5/N7 (a record above a nested window joins through the heading it
cites) and N8 (a keyed record's next heading as context).

New on this pass, within the default limit (no earlier allocation):

| # | Scenario | Criterion | Files charged |
| --- | --- | --- | --- |
| E1 (2 rows) | Four windows, one answer saved, two requests at once, prices under `advanced.models`: exact expected cost and request count without and with the verifier | AC-024 | `costs/budget.py` (2), `costs/pricing.py` (2) |

Targeted increase the user approved on 2026-12-10 for these scenarios:

| # | Scenario | Criterion | Files charged |
| --- | --- | --- | --- |
| W1 | A top-level section whose subsection is printed after another top-level section is one window; windows in order of their first units; context is the furniture of its pages | AC-001, AC-016 | `places.py` (+1) |
| W2 | A section of 115 printed characters at limit 42: cut before a section heading, packed in order, a run over the limit cut between units, contexts of the headings above, and the piece line | AC-001, AC-016, AC-017 | `places.py` (+1), `projection.py` (+1), `projecting/prompts.py` (+1) |

Tests: E1 is `costs/test_budget.py::test_the_projection_estimate_reads_the_shared_part_from_the_cache_after_the_first`;
W1 `test_a_section_is_one_window_wherever_the_reading_order_prints_its_parts`;
W2 `test_a_section_over_the_size_limit_is_cut_before_its_headings_and_packed_in_order`.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `projecting/merging.py` | none | 22 (unchanged count; replacements above) | +17 (to 22) approved earlier |
| `projecting/validators.py` | none | 21 (unchanged count; replacements above) | +16 (to 21) approved earlier |
| `projecting/places.py` | none | 15: the 13 of the last pass; W1; W2 | +10 (to 15): +8 approved earlier; +2 approved 2026-12-10 for W1, W2 |
| `projecting/projection.py` | none | 8: the 7 of the last pass; W2 | +3 (to 8): +2 approved earlier; +1 approved 2026-12-10 for W2 |
| `projecting/prompts.py` | none | 8: the 7 of the last pass; W2; the instruction sentences by inspection | +3 (to 8): +2 approved earlier; +1 approved 2026-12-10 for W2 |
| `projecting/schemas.py` | existing projection tests | none | NONE |
| `costs/budget.py` | existing estimate tests | 2: E1 | NONE |
| `costs/pricing.py` | existing pricing tests and doctest | 2: E1 | NONE |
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
(scenarios 1 to 19 and N1 to N9; that pass's report is in `fc7ad25`) and the
pass on `0822570` (T1, V1 to V3, M1 to M3, P1 to P3; that report is in
`2dfadf7`).

## Execution Evidence

### Rerun on `8f01c90` (current)

All commands from `/Users/tzz/Projects/private/idi/pydelity` on `8f01c90` with
the working tree above, 2026-12-10. Scratch files under
`/private/tmp/claude-501/s/347870652056/scratchpad/`.

- `node .standards/bin/check.mjs` on entry: passed.
- Baseline before any Tester change: `.venv/bin/pytest --numprocesses auto -q -p
  no:randomly -p no:cacheprovider tests`: 522 passed, 26 failed, the 26 tests
  the development plan's DEV-027 evidence lists (16 projection tests, 6 CLI
  cases, 2 runner and 2 report tests), each asserting replaced behavior.
- Test mistakes corrected while writing: the lessons' requests run at once, so
  their order is compared sorted; V1's grades cited nothing and were sent back
  by `citations` until they cited their lines; the CLI summary counts reviewed
  windows as "1 reviewed by the verifier".
- Test validity, each run with `src` from an earlier commit (`git archive
  <commit> src` into the scratchpad, `PYTHONPATH`):
  - `3f17d9f` (before DEV-027), the projection, CLI, runner and report tests:
    22 failed, 72 passed. Every replaced or new projection test fails (W1 gets
    a third window for unit A's subsection, W2 one window with no cut, N4 and
    N3 are sent back, the heading test sends back the root's title, the furniture
    window is `part:u-p0000-001`), and so do the 10 CLI, runner and report cases.
  - `8a91c3d` (before DEV-028), E1: fails on the old `WindowRequestSize` fields.
    The amounts pin each rule, as the AC-024 row shows.
- Full suite: `.venv/bin/pytest --numprocesses auto -q -p no:randomly -p
  no:cacheprovider tests`: 548 passed.
- `.venv/bin/ruff check tests`, `.venv/bin/ruff format --check tests` and
  `.venv/bin/ty check tests`: passed.
- Quality gates, outside the session's command sandbox (the sandbox denies
  uv's cache, `~/.cache/uv`):
  - `just lint`: exit 0 (ruff, ty, interrogate 100%, markdownlint, zizmor; four
    STANDARDS records left unformatted by Prettier, this report among them). It
    regenerated `docs/src/content/docs/reference/projection-checks.md` (112
    lines changed) and `reference/cost-jsonl.md` (12); both Documenter files
    were restored to HEAD.
  - `just test`: exit 0. 548 passed; the docstring examples 83 passed, 1
    skipped; coverage 95%.
  - `just build`: exit 0. `twine check --strict` passed for the wheel and the
    sdist, and the description length check passed.
  - `uv run --locked prek run --all-files --show-diff-on-failure`: exit 0.
- Searches on the 1,033 added lines of `git diff 2dfadf7 HEAD -- src` and
  `git diff HEAD -- tests` for process terms, and named languages, document
  types or writing directions: none.
- `node .standards/bin/check.mjs` after this report and the handoff in
  `STATE.md`: see **Resume or Handoff**.
- Developer's claims: the plan's DEV-027 list of 26 failing tests matches the
  baseline; its self-checks and scratch runs were read as claims only.

Superseded by this rerun: the full-suite, gate and validity results on
`0822570` and earlier, which ran the replaced tests on the replaced code.

## Open Findings and Dependencies

- No implementation, upstream or verification defect is open.
- The open point of the last pass (which records may take a heading when an
  answer gives no target) no longer applies: DEV-027 removed the holding
  record's heading exception, and `shape` no longer sends back content above the
  unit's node.
- AC-031 (the two regenerated reference pages), AC-032 (guide), AC-044, AC-054:
  pending Documenter's rerun, then final review. AC-038, AC-046, AC-055:
  pending the user's real runs, owner the user during final review, evidence the
  runs' outputs and `cost.jsonl`.

## Resume or Handoff

Conclusion: full verification `COMPLETE` on `8f01c90` with the Tester changes
above (purpose `FULL`, target `NONE`). Every current AC and design criterion is
verified or pending a later role as listed above; no implementation, upstream
or verification defect is open, and no Tester-owned obligation or user question
remains (the targeted increase was asked in `Active Work.BlockedOn`, approved
and cleared).

Handoff: forward to implementation Reviewer (`TESTING` to
`REVIEWING_IMPLEMENTATION`, review kind `IMPLEMENTATION`), the last rerun state
of recovery frame 2, whose `ResumeAt` is `DOCUMENTING`; frame 1 stays below it
with `ResumeAt` `REVIEWING_FINAL`. For Reviewer: DEV-027 (`8a91c3d`) and DEV-028
(`8f01c90`) are the changed implementation; the test changes are uncommitted on
`8f01c90` until the user commits them; the evidence is under **Execution
Evidence**. Documenter's rerun must regenerate the two reference pages with
`just lint` (AC-031).

History: the passes on `1a3570b`, `f2e9f39`, `55354b7`, `53d0b91`, `7dde2b1` and
`0822570` completed earlier.

### Suspended Assignment 2

`Recovery Frame`: `3` `Recovery Reason`: `shape lets a heading of the window stand on every record above the target whose property leads to the window's node, not only the nearest record above the target, so a heading copied onto a record further up passes (verification report, Open Findings and Dependencies; AC-056, AC-001).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD 27ddc55; scope 45b1d59fc25c; spec e16afcc1f8c2; plan d08751f1ebff; validators.py 4de0be36bdb8, merging.py 7db1862995c0, places.py 00a5125a572f, projecting/prompts.py 418acb774f21, proposing/prompts.py c66dad5e08c4; tests test_projection.py f9ade6fd83f1, conftest.py d7c935989775, test_domain_schema.py 797bb8b09005 (uncommitted)` `Next Action`: `Reconcile the corrected source, rerun V1/V2, N4 and the full suite, run just lint (restore any regenerated Documenter page), just test, just build and prek, then complete this report and hand off forward to Reviewer (IMPLEMENTATION) under frame 2.`

Restored on 2026-12-10 after Developer's `RESUME` for frame 3 (popped, no
rerun) and completed on `0822570`, as recorded above.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `Empty domain.json value skips validation, so no domain_invalid issue (F-1, AC-002).` `Purpose`:
`FULL` `Target`:
`NONE` `Assessed Inputs`:
`HEAD e6eaec0; scope f395c36de2b8; spec 5ffd42c34383; plan 3e0156a52b3c; uncommitted Tester test changes listed in Assessed Inputs` `Next Action`: `Reconcile the fixed source, rerun the F-1 reproducer and the full suite, update stand-in tests that gain the root domain_invalid issue, run just lint, just test and just build, then complete this report and hand off to Reviewer (IMPLEMENTATION).`

Restored on 2026-12-08 after Developer's `RESUME` for that earlier frame 1
(`TESTING` to `DEVELOPING`, F-1) and completed. That frame was popped; the
current frames 1 and 2 are different frames.
