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
  to `#F-008`, `ResumeAt` `REVIEWING_FINAL`). After the implementation review
  passed on the whole-record windows, the user's rework added two merge defects:
  records one answer gives apart merged by equal key fields (the Afrikaans video
  cards), and windows holding page furniture of an earlier page sorted out of
  reading order (the gazette). Architect revised the design and Developer built
  DEV-029. The next state is a Reviewer state, so the purpose is `FULL`. This
  conversation began with the Tester invocation and holds no Developer history;
  the assessment is reconstructed from persisted files and the repository.
- Scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `45b1d59fc25c`, unchanged): AC-001 to AC-036, AC-038, AC-041 to AC-050,
  AC-052 to AC-056; AC-037, AC-039, AC-040 and AC-051 retired.
- Architecture `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `70548bf48cac`, revised in `9f13966`): **Placement and windows**
  (windows ordered by their first unit of the reading flow, a window of furniture
  only by its first unit), **Merge** (items one answer gives are never one item;
  keyed records join the first group with equal key values holding no item from
  their windows), decisions 1, 6 and 12, and the technical acceptance criteria
  under AC-009, AC-010, AC-011 and AC-012. The criterion that kept apart records
  of `anyOf` kinds keying an array differently was folded into the general rule.
- Development plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
  (blob `cc6842e44ad8`), `COMPLETE`, cadence `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, DEV-001 to DEV-029 `DONE`. This pass assesses
  DEV-029.
- Context `.standards/CONTEXT.md` (blob `f1ed59cd42a7`), reviews and
  documentation record: inputs only. User style
  `.standards/user-styles/tester/tony.md` (blob `445769c80e26`).
- Source: branch `tz6/step6` at HEAD `b06ee86`. Since the last Tester pass
  (`8f01c90`, tests committed in `b57c550`), `src` changed only in
  `projecting/merging.py` `4d081492b2c5` (`_groups` keeps one answer's keyed
  records apart; `_settle` removed) and `projecting/places.py` `bcf5daa723e6`
  (`_window_position`, the window sort), both in `b06ee86`. The generated
  reference pages `docs/src/content/docs/reference/projection-checks.md` and
  `reference/cost-jsonl.md` were committed in `4894f4f` and `b06ee86`.
- Tests: every test file as committed in `b57c550`, except
  `tests/pydelity/projecting/test_projection.py` (`718386aeda08` to
  `3eeaf34a12ff`, uncommitted: the two new scenarios below).
- Environment: macOS (Darwin 27.2.0), Python 3.13.9 from `.venv`, Node v23.10.0,
  uv with the locked environment. Every model request goes to the local stand-in
  server; no provider call.
- Project references: `NONE` (`.standards/project-references/` does not exist).

## Acceptance Evidence

Test paths are under `tests/pydelity/`. "Projection tests" means
`projecting/test_projection.py`; "long-PDF tests" means
`test_context_window.py`. Scenario names are listed under **Scenario Budget**.
DEV-029 changes only how `_groups` groups keyed records and the order of
windows, so rows not marked as new on this pass reuse the evidence of the pass on
`8f01c90`: their tests pass unchanged on `b06ee86`, and the full suite passes.
"Fails on" notes give the commit each test was shown to detect a defect on.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 one outcome per unit; each placed unit in one window, its line giving its node (left out only for the root) | Placement test; "unit inside its section's record" | Verified (reused): the placement test's one window gives every unit's node and the coverage report gives each uncited unit's window and path; the other test gives the section's node on the notes' lines and the part's node on its own. Both fail on `3f17d9f`. |
| AC-001 page furniture among a window's units only by its own entry, sent once; other furniture on its pages is context | N1 | Verified (reused): the header and masthead are the `before_first_heading` window's units, the repeated header is not sent, and each window's context lists the other furniture on its pages. Fails on `3f17d9f`. |
| AC-001, AC-016 windows by top-level section wherever the reading order prints them; limit only passed by one unit; cuts only before a section heading, except inside a run over the limit; context: headings above the first unit not held, then furniture on its pages | W1; W2; scenario 3; scenario 1; N9; report test (`max_output_tokens` 4000) | Verified (reused): W1 puts unit A's later subsection in unit A's window; W2 cuts 115 printed characters at limit 42 into windows of 24, 42 and 49 characters with the expected contexts and piece line. W1 and W2 fail on `3f17d9f`. |
| AC-001, AC-002 content at another node not sent back; missing required property not sent back; a missing key field fails `shape`; a figure's line gives its description | N4; N3; scenario 6; N9 | Verified (reused). Each fails on `3f17d9f`. |
| AC-002 `domain.json` always written; nullable required properties filled; other validation failures listed | N3; N9; page-tab test | Verified (reused): each lists exactly the expected `domain_invalid` issue. |
| AC-003, AC-007 the root may cite nothing; any other record must cite | Scenario 17; V1 | Verified (reused). |
| AC-004, AC-005, AC-006, AC-008 | Tests as in earlier passes | Verified (reused): every projection test passes on `b06ee86`. |
| AC-009, AC-010 two records of one array that one answer gives with equal key values are two objects with IDs told apart by `$n`, each with its own values and citations, and no `values_differ` compares them; another answer's record with those key values merges into the first of them; merging one answer alone gives every record it holds | K1 (new) | Verified: the table's answer gives two grades keyed "Grade" (rows 1 and 2), the notes' answer one more. `domain.json` holds two grades, `["grades",{"$n":1,"grade":"Grade"}]` with "Reading" and the note, and `$n` 2 with "Maths", each citing its own row's places (the first also the note's line), with no issue and no conflict. Fails on `9f13966` (before DEV-029): one grade, the first answer's two records already merged. |
| AC-009, AC-010 key paths and IDs unique within each array; keyed merge across answers, `null` giving way, lists combined, `values_differ` for the rest | Scenario 2 and the merge tests of earlier passes | Verified (reused): records with equal keys from different answers still merge (scenario 2's Grade 3 object, with its `values_differ` issue). |
| AC-010, AC-011, AC-015 records merge by key fields only where every array node gives the same `x-key`; items of one answer are never one item | The two `anyOf` steps tests; K1; the position-keyed tests | Verified: the steps of one answer stay two (reused); K1 extends the rule to keyed records of one answer. |
| AC-011 identifying places: window units and context headings, never furniture | Scenario 1; page-tab test; N9 | Verified (reused). Each fails on `3f17d9f`. |
| AC-012 windows, the answer records in `domain.json` and the merge follow each window's first unit of the reading flow; a window holding furniture of a page before its first unit of the reading flow never sorts before an earlier section; a window of furniture only sorts by its first unit | W3 (new); N1 | Verified. W3: one page prints "Orders", "Notices" and layout marks, which their own entry sends and whose section is the notices. The notices' window lists the marks before its heading, yet with `concurrent_requests` 1 the orders' window is asked first, `domain.json`'s answers follow it, and the root's properties are `orders`, `marks`, `notices`. Fails on `9f13966`: the notices' window is asked first. N1 (reused): the furniture-only `before_first_heading` window still comes first. |
| AC-012 array order: ordering unit from the window's own units; context headings and furniture outside the window never set it; ties keep the merge order | M2/M3; page-tab test; scenario 2; K1 | Verified: K1's two grades start in the table's unit and keep the answer's order (reused rows pass unchanged). |
| AC-013 no furniture in the coverage report | N1 | Verified (reused). |
| AC-014, AC-015, AC-016, AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030 | Tests as in the last pass | Verified (reused): the suite passes on `b06ee86`. |
| AC-017 no walk, check, merge, fill or validation raises; default limit 64,000 printed characters | Suite; W2 | Verified (reused): no projection test raises, K1 and W3 included. |
| AC-024 estimate | E1; `costs/test_budget.py` | Verified (reused): `costs/` and the estimate are unchanged by DEV-029. |
| AC-031 reference pages; CI's check for stale generated pages | `just lint` | Generated pages current: `just lint` regenerates `reference/projection-checks.md` and `reference/cost-jsonl.md` with no change from `b06ee86`. Their content stays pending Documenter's rerun, then final review. |
| AC-032 docs guide; package description | `just build` | Guide pending Documenter; the description passes the length check. |
| AC-033 mocked providers | All projection, proposal and long-PDF tests | Verified: K1 and W3 use the stand-in only. |
| AC-034 quality gates | `just lint`, `just test`, `just build`, `prek` | Verified on `b06ee86` with the working tree above: each exits 0. |
| AC-035 neutrality | 275 added lines of `git diff b57c550 HEAD -- src` and `git diff -- tests` | Verified: no language, document type or writing direction is named. |
| AC-036 no process terms | The same lines | Verified: no plan, acceptance or finding IDs, role or cycle terms, step numbers, dates or decision notes. |
| AC-038, AC-046 real runs | None in this phase | Pending the user. |
| AC-041, AC-042, AC-043, AC-045, AC-047, AC-048, AC-049, AC-050 | Long-PDF tests; earlier inspection | Verified (reused: their code is unchanged). |
| AC-044 docs for requests too long | None in this phase | Pending Documenter and final review. |
| AC-052, AC-053 proposal rules | P1; P2; P3 | Verified (reused: `proposing/` unchanged). |
| AC-054 domain schema guide | None in this phase | Pending Documenter, then final review. |
| AC-055 real runs with the default instructions | None in this phase | Pending the user's real runs and acceptance, with spend from `cost.jsonl`. |
| AC-056 a heading copied into the holding record's `x-verbatim` field passes and cites the heading; projector instructions | V1; inspection of `projecting/prompts.py` (unchanged) | Verified (reused). |

## Scenario Budget

Allocations from earlier passes stand (scenarios 1 to 19, N1 to N9, T1, V1 to
V3, M1 to M3, P1 to P3, E1, W1, W2 and the earlier ones in the table), including
removed scenarios.

New on the pass on `b06ee86` (DEV-029), by a targeted increase the user approved
on 2026-12-10 after `projecting/merging.py` and `projecting/places.py` reached
their earlier limits. No existing scenario was replaced: DEV-029 invalidated no
earlier evidence.

| # | Scenario | Criterion | Files charged |
| --- | --- | --- | --- |
| K1 | One answer gives two records with equal key values: two objects with `$n` IDs, own values and citations, no conflict; a later answer's record with that key joins the first | AC-009, AC-010, AC-011 | `merging.py` (+1) |
| W3 | A window holding page furniture that sorts before its first unit of the reading flow is asked and merged after the section the page prints first | AC-012 | `places.py` (+1) |

Tests: K1 is
`test_records_one_answer_gives_with_one_key_stay_two_and_a_later_one_joins_the_first`;
W3 `test_a_window_holding_marks_printed_at_its_page_s_end_follows_the_earlier_section`.

On the pass on `8f01c90`, these were replaced within their allocations, because
DEV-027 replaced the behavior their old evidence asserted:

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

New on the pass on `8f01c90`, within the default limit (no earlier allocation):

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
| `projecting/merging.py` | none | 23: the 22 of earlier passes; K1 | +18 (to 23): +17 approved earlier; +1 approved 2026-12-10 for K1 |
| `projecting/validators.py` | none | 21 (unchanged count; replacements above) | +16 (to 21) approved earlier |
| `projecting/places.py` | none | 16: the 13 of earlier passes; W1; W2; W3 | +11 (to 16): +8 approved earlier; +2 approved 2026-12-10 for W1, W2; +1 approved 2026-12-10 for W3 |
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

### Rerun on `b06ee86` (current)

All commands from `/Users/tzz/Projects/private/idi/pydelity` on `b06ee86` with
the working tree above, 2026-12-10. Scratch files under
`/private/tmp/claude-501/s/954677280028/scratchpad/`.

- `node .standards/bin/check.mjs` on entry: passed.
- Baseline before any Tester change: `.venv/bin/pytest --numprocesses auto -q -p
  no:randomly -p no:cacheprovider tests`: 548 passed. No existing test asserted
  the merge of equal keys within one answer or the old window order, matching
  the plan's DEV-029 evidence.
- Test mistakes corrected while writing: W3's `list(domain.value)` failed `ty`
  until the value was asserted to be a dict, and `ruff format` rewrapped one
  line.
- Test validity: `git archive 9f13966 src` into the scratchpad, run with
  `PYTHONPATH` (`pydelity.__file__` checked to be the archived copy):
  - K1 and W3: both fail. K1 gets one grade (the first answer's two records
    merged); W3 gets `section:u-p0000-003` asked first.
  - Full suite on that code: 2 failed (K1, W3), 548 passed.
- Full suite on `b06ee86`: 550 passed.
- `.venv/bin/ruff check tests`, `.venv/bin/ruff format --check tests` and
  `.venv/bin/ty check tests`: passed.
- Quality gates, outside the session's command sandbox (the sandbox denies
  uv's cache, `~/.cache/uv`; `just lint` inside it failed with "Could not
  acquire lock"):
  - `just lint`: exit 0 (ruff, ty, interrogate 100%, markdownlint, zizmor with
    no findings; four STANDARDS records left unformatted by Prettier, this
    report among them). It left the generated reference pages unchanged.
  - `just test`: exit 0. 550 passed; the docstring examples 84 passed, 1
    skipped (the new `_groups` example included); coverage 95%.
  - `just build`: exit 0. `twine check --strict` passed for the wheel and the
    sdist, and the description length check passed.
  - `uv run --locked prek run --all-files --show-diff-on-failure`: exit 0.
- Searches of the 275 added lines of `git diff b57c550 HEAD -- src` and
  `git diff -- tests` for process terms, and named languages, document types or
  writing directions: none.
- Developer's claims: the plan's DEV-029 evidence (548 passed, no test asserting
  the old behavior, the offline re-merge of the 12 real runs) was read as claims
  only. The real-run re-merge was not repeated; K1 and W3 reproduce the
  Afrikaans and gazette defects on the grades-sized documents.
- `node .standards/bin/check.mjs` after this report and the handoff in
  `STATE.md`: see **Resume or Handoff**.

Superseded by this rerun: the full-suite and gate results on `8f01c90` (548
passed), which ran before DEV-029. Their test-validity results on `3f17d9f` and
`8a91c3d` still stand for the tests they covered, which DEV-029 does not change.

## Open Findings and Dependencies

- No implementation, upstream or verification defect is open.
- The targeted increase for K1 and W3 was asked in `Active Work.BlockedOn`,
  approved by the user on 2026-12-10 and cleared.
- AC-031 (content of the reference pages), AC-032 (guide), AC-044, AC-054:
  pending Documenter's rerun, then final review. AC-038, AC-046, AC-055: pending
  the user's real runs, owner the user during final review, evidence the runs'
  outputs and `cost.jsonl`.

## Resume or Handoff

Conclusion: full verification `COMPLETE` on `b06ee86` with the Tester change
above (purpose `FULL`, target `NONE`). Every current AC and design criterion is
verified or pending a later role as listed above; no implementation, upstream
or verification defect is open, and no Tester-owned obligation or user question
remains.

Handoff: forward to implementation Reviewer (`TESTING` to
`REVIEWING_IMPLEMENTATION`, review kind `IMPLEMENTATION`), the last rerun state
of recovery frame 2, whose `ResumeAt` is `DOCUMENTING`; frame 1 stays below it
with `ResumeAt` `REVIEWING_FINAL`. For Reviewer: DEV-029 (`b06ee86`) is the
changed implementation; the two new tests are uncommitted on `b06ee86` until the
user commits them; the evidence is under **Execution Evidence**.

History: the passes on `1a3570b`, `f2e9f39`, `55354b7`, `53d0b91`, `7dde2b1`,
`0822570` and `8f01c90` completed earlier.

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
