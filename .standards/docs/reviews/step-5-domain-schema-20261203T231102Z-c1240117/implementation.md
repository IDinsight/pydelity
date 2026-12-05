<!-- STANDARDS
Artifact: REVIEW
Cycle: step-5-domain-schema-20261203T231102Z-c1240117
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-5-domain-schema-20261203T231102Z-c1240117` `ReviewKind`:
`IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry for this pass: `Handoff.Kind: RESUME` from `TESTING`.
  Recovery frame 2 (`From` and `ResumeAt` `REVIEWING_IMPLEMENTATION`, `Owner`
  `DEVELOPING`, F-004 below, `RerunThrough` `TESTING`) reached its boundary and
  was popped. Its nested frame 3 (`Owner` `ARCHITECTING`, the user's rework of
  2026-12-05 for L7 below) was popped before it. Frame 1 is active (`From`
  `REVIEWING_FINAL`, `Owner` `SCOPING`, `FailureType` `SCOPING`, the user's
  rework of 2026-12-04 after the real runs, `ResumeAt` `REVIEWING_FINAL`,
  `RerunThrough` `DOCUMENTING`), so this review is a rerun on its route and does
  not own it. No outstanding obligations, `BlockedOn: NONE`,
  `BaselineReconciliation` and `PendingVerificationCadence` `NONE`.
- This pass's inputs, at `613d0a3`, clean tree apart from this report. Since the
  last pass (`1839201`): `b251709` (this report and the route for F-004),
  `571e2e7` (the user's rework for L7, routed to Architect), `fde8a44` (design),
  `1f75ef0` (`proposing/prompts.py` and the plan), `d639806`
  (`proposing/domain_schema.py`, `proposing/schemas.py`, `report/html.py`, the
  generated `reference/schema-notes-json.md` and the plan), `613d0a3` (three
  test files and the verification report). By SHA-256 (first 16 hex digits):
  scope `956c74b3ee8e32d6` (unchanged), design `d0e1d1683ef4bd8b`, context
  `448c1eaa06ef8cf9` (unchanged), plan `e66fc228ab7f24e2` (`COMPLETE`, DEV-001
  to DEV-013 `DONE`, DEV-010 reopened and closed for F-004, cadence
  `AFTER_IMPLEMENTATION`, `Current Increment: NONE`), verification report
  `dacc5e1ed5a95f2c` (`REVERIFY`, `COMPLETE`, `FULL`, target `NONE`),
  `proposing/prompts.py` `61c611570eaf44e0`, `proposing/domain_schema.py`
  `a026ea5bacd0bcad`, `proposing/schemas.py` `2df8c4d3a56e8c8a`,
  `report/html.py` `0330ffd6a224a81c`, `proposing/validators.py`
  `fd79de5152c21a10` (unchanged), `reference/schema-notes-json.md`
  `99d6b326266b92d0`, `tests/pydelity/proposing/test_domain_schema.py`
  `a0e45a579f5cda83`, `tests/pydelity/proposing/test_validators.py`
  `a3f797435fd942b7`, `tests/pydelity/report/test_html.py` `7a6f713d329a0f7e`.
  Each matches the plan and the verification report. No other file under `src`,
  `scripts`, `docs`, `examples`, `.github`, `pyproject.toml` or `uv.lock`
  changed. `1f75ef0` also rewrapped this report (whitespace only, the Markdown
  hook); its content is as this review wrote it.
- The bullets below describe the last pass's inputs at `1839201`, which this
  pass reuses where the changes above leave them as they were.
- The rework: the final review's Q-1 and Q-2, its
  [F-004](final-deliverable.md#F-004), [F-005](final-deliverable.md#F-005) and
  L11, scoped as `AC-062` to `AC-065` and `AC-067` to `AC-074`. Retired since
  the last pass: `AC-012`, `AC-020`, `AC-021`, `AC-022`, `AC-024`, `AC-026`,
  `AC-041` and `AC-066`, with `AC-032` and `AC-035` from before. Current
  acceptance set: `AC-001` to `AC-011`, `AC-013` to `AC-019`, `AC-023`,
  `AC-025`, `AC-027` to `AC-031`, `AC-033`, `AC-034`, `AC-036` to `AC-040`,
  `AC-042` to `AC-065`, `AC-067` to `AC-074`.
- Contract, by SHA-256 (first 16 hex digits) at `1839201`: scope
  `.standards/docs/scope/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`956c74b3ee8e32d6`, changed at `127ba33` and `54a1801`), design
  `.standards/docs/specs/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`c7043e1ef9de9a87`, changed at `2e94f4e`), context `.standards/CONTEXT.md`
  (`448c1eaa06ef8cf9`, unchanged).
- Development plan
  `.standards/docs/development/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`12143f67f693eca3`, `COMPLETE`, DEV-001 to DEV-012 `DONE`, cadence
  `AFTER_IMPLEMENTATION`, `Current Increment: NONE`). Verification report
  `.standards/docs/verification/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`fb0012b9f35a6be9`, `REVERIFY`, `COMPLETE`, `FULL`, target `NONE`). Final
  review report read for its Q-1, Q-2, findings and L11.
- Repository: branch `tz6/step5` at `1839201`, clean tree apart from this
  report. Baseline `ef8fe81` (the STANDARDS install on `478c814`, `v0.5.1`).
  Earlier passes assessed up to `ddccf51`. This pass adds `74860a2..1839201`:
  `6523399` (Documenter's docs), `d982010` and `951e3ce` (final review),
  `127ba33` and `54a1801` (scope), `2e94f4e` (design), `e9dfb98` (plan),
  `461f34e`, `06d71f5` and `c88b5b5` (source), `1839201` (tests, the generator
  and generated pages, the verification report). Changed source, by SHA-256:
  `proposing/validators.py` `fd79de5152c21a10`, `proposing/domain_schema.py`
  `66f9c9d6d7e6ee78`, `proposing/prompts.py` `cf18bea5355adafe`,
  `proposing/schemas.py` `6f6329835e2f4f36`, `proposing/agents.py`
  `22c197bd39d54c8a`, `proposing/llm.py` `b4328592cf1c734a`, `report/html.py`
  `9ed964c6fca242e2`, `costs/budget.py` `eed98f711a1a6528` (docstring only),
  `pipeline/runner.py` `a487a7b125ec5232` (the summary line), `review.py`
  `1c894eed3b7e0b05`, `scripts/generate_reference_docs.py` `060d7b55190b9261`.
  Changed tests: `tests/pydelity/proposing/test_validators.py`
  `11e8ec682bd6722e`, `tests/pydelity/proposing/test_domain_schema.py`
  `ddcde393db320b8e`, `tests/pydelity/report/test_html.py` `bbad8c46c5b84799`,
  `tests/pydelity/test_cli.py` `9700879482d5c60f`,
  `tests/fixtures/mock_providers.py` `f2452adc2ac1614c` and the canned scan
  answer. Every identity matches the plan and the verification report. No other
  file under `src`, `examples`, `.github`, `pyproject.toml` or `uv.lock`
  changed.
- Real-run folders read as evidence for probes, with no model request:
  `pydelity-output/real-0.6.0/default/*` (11 documents) and
  `pydelity-output/real-0.6.0/second/caps_english_hl_grade_3_fs`.
- Environment: macOS (Darwin 25.6.0), Python 3.13.9 in `.venv`, Node for the
  Markdown formatter.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Inspected in depth this pass: the scope and design diffs for the rework;
  `proposing/validators.py` (both `x-key` forms, `check_printed_keys`,
  `_before_first_heading`, `check_sections`, `check_parts`, `check_paths`,
  `_links`, `_linked`, `_record_types`, `_follow_refs`, `_ref_pointer`,
  `check_reach`, `run_proposal_checks`, `run_mapping_checks`, `CHECKS`);
  `proposing/schemas.py`; `proposing/domain_schema.py` (`_part_notes`,
  `_write_notes`, `asks_answer`); the agents and requests passing `document`;
  `proposing/prompts.py` (box lines, `_ENTRIES`, keys, reach, `_REVIEW`, the
  rendered proposer instructions); `report/html.py` (`_schema_section`,
  `_schema_entry`, `_schema_path`, `_schema_place`, `_unit_or_box`, the verifier
  line); `estimate_schema`'s docstring; `_schema_summary`; the generator diff
  and the regenerated `schema-checks` and `schema-notes-json` pages; the new and
  changed tests; the plan's DEV-009 to DEV-012 and the verification report.
- Not inspected line by line: the parts of `report/html.py` and the generator
  the rework did not change; the user docs, which Documenter updates next on
  this frame's rerun.
- Inspected in depth this pass: the design diff for L7 (decision 11's part
  heading paths, `PartNote`, **Report**, `AC-062` and `AC-068` criteria, the
  build step, the risk and the rejected alternatives); `_ENTRIES` as rendered in
  the proposer's and mapper's instructions and as quoted by
  `verifier_instructions` from `proposing/llm.py`; `_part_notes`,
  `heading_paths`, assembly's `section_paths`, `_heading_text` and `_heading`;
  `PartNote.heading_path`; the report's place cell; every reader of
  `heading_path` in `src` and `scripts`; `check_parts`; the generated
  `schema-notes-json` page diff; the plan's DEV-010 and DEV-013 records; the
  verification report; the three changed test files.
- User style `tony`: the rework adds no alias, migration, fallback or default
  kept for older files. Answer files and notes from this cycle's earlier builds
  stop reading, which the design states and no release wrote. Nothing to report
  under the style. This pass: `PartNote.heading_path` becomes nullable with no
  default, conversion or reader kept for notes written before, as the design's
  risk states. Nothing to report.
- Session: this pass's conversation started as Reviewer and holds no authoring
  history of the artifacts under review. Reviewer model: Claude Opus 5.5; the
  models that wrote the artifacts are not recorded, so whether this one differs
  is unknown.

## Contract and Evidence Assessment

Tester's results are formal evidence; Developer self-checks are not counted;
Reviewer probes are diagnostics (**Checks and Results**). Rows unchanged by the
rework keep the last pass's reasoning, which still applies: the code they rest
on changed only where the checks now take `document` in place of `outline`, and
the suite covering them passes. This pass changed the rows for `AC-019`,
`AC-042`, `AC-062`, `AC-063`, `AC-067`, `AC-068` and `AC-048` to `AC-053`; the
others rest on code the corrections did not touch (`validators.py` unchanged,
`prompts.py` changed only in `_ENTRIES`), and the suite covering them passes
again at `613d0a3`.

| Obligation / criterion                         | Assessed evidence                                                                                                                                     | Current disposition                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004                 | Verification report; earlier passes' inspection                                                                                                       | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-005, AC-006                                 | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-007, AC-008, AC-009                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-010                                         | Verification report (cover and box test); `evidence_pack`, `_box_line` inspected; probe 11                                                            | Supported. The pack lists every box of `containers` with its container, label and pages, nested boxes included, and still no plain versions, translations, places on the page or sources.                                                                                                                                                                                                                                                               |
| AC-058                                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-011                                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-072                                         | Verification report; `_key_problems`, `check_keys`, `POSITION_KEY`, the "Keys" instructions inspected                                                 | Supported. `"position"` passes on any array of objects; any other string, an empty list or a list holding a non-string fails once, and both messages name the two forms. A field list keeps the required-property rule.                                                                                                                                                                                                                                 |
| AC-073                                         | Verification report; `check_printed_keys`, `_printed_key_problems` inspected; probe 10                                                                | Supported. On proposals only, each listed key field, after `$ref`, fails for no `type`, a `null` type, a `null` in its enum, or neither `x-verbatim: true` nor an enum. Probe 10 finds the real runs' `sequence`, `row_number`, `slide_number` and description keys. The design's risk about enums of numbers stands as written.                                                                                                                        |
| AC-013, AC-014, AC-015, AC-016                 | Verification report; earlier passes                                                                                                                   | Supported. Limitation L1 (AC-016) unchanged.                                                                                                                                                                                                                                                                                                                                                                                                            |
| AC-017, AC-018                                 | Verification report (ten checks in order, final failure kept)                                                                                         | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-019                                         | `grep` of `src/pydelity/proposing/`; rendered instructions, again at `613d0a3`                                                                        | Supported. The new paragraphs, the corrected one on the text before the first heading included, name no document type, language or writing direction. Limitation L2 unchanged.                                                                                                                                                                                                                                                                          |
| AC-062                                         | Verification report (box place test, cover and box test); `_part_notes`, `heading_paths`, `section_paths`, `PartNote` inspected; probes 11, 12 and 14 | Supported. The notes hold `sections`, `before_first_heading` and `parts` with heading paths and pages. A part's heading path follows decision 11: probe 14 finds all 417 boxes of the 11 real documents as designed (160 open with a heading, 6 of them top-level, none without a unit of the reading flow), no `[]` after the first heading, and `null` for an unknown ID. F-004 resolved; L7 settled by the user's rework. L9 is a non-material edge. |
| AC-063                                         | Verification report; `check_sections`, `_before_first_heading_failures`, `check_parts`, `check_paths` inspected; probes 11 and 15                     | Supported. `_before_first_heading` matches decision 11 on all 11 real documents, and the instructions now define the text as the check counts it (F-004 resolved).                                                                                                                                                                                                                                                                                      |
| AC-064                                         | Verification report; `asks_answer`, `_before_first_heading` inspected                                                                                 | Supported. With no outline sections every unit of the reading flow is the text before the first heading, and a mapping is asked for whenever the reading flow has units.                                                                                                                                                                                                                                                                                |
| AC-065                                         | Verification report; `_links`, `_linked`, `_record_types`, `check_reach` inspected; probe 10                                                          | Supported. Reach follows `$ref` both ways, the root reaches none, and on the real proposals it finds exactly the record types the final review's Q-1 named (CAPS's cover and skills overview, six of the W-9's top-level properties, the gazette's masthead, GPF reading's Table 1, the Afrikaans checklists, the covers). Not run on mappings.                                                                                                         |
| AC-023                                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-074                                         | Verification report; `check_user_schema` inspected                                                                                                    | Supported. Either `x-key` form passes; `printed_keys`, `enums`, `other_text` and `reach` are not run on user or edited schemas.                                                                                                                                                                                                                                                                                                                         |
| AC-025                                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-067                                         | Verification report; `ask_mapper`, `mapper_instructions`, `verifier_instructions` inspected                                                           | Supported. One mapper request gives the three kinds of entry, checked by `sections`, `parts` and `paths`, and the mapper's and its verifier's instructions carry the corrected definition (F-004 resolved).                                                                                                                                                                                                                                             |
| AC-027, AC-028, AC-029, AC-030                 | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-031, AC-060, AC-061                         | Verification report; `_proposed_schemas`, `resolve_schema_source`, `_remove_unedited_proposed`, `_EDITED_WAYS_ON` unchanged since `087c63b`           | Supported. F-001 and F-002 stay resolved. Limitations L4 and L6 unchanged.                                                                                                                                                                                                                                                                                                                                                                              |
| AC-033, AC-034, AC-059                         | Verification report                                                                                                                                   | Supported. The verifiers check corrections with the same `document`-based checks.                                                                                                                                                                                                                                                                                                                                                                       |
| AC-036                                         | Verification report; `_failure`, `_issues`, `_schema_summary` inspected                                                                               | Supported. Details carry `section`, `part`, `before_first_heading` and `path` where they apply.                                                                                                                                                                                                                                                                                                                                                         |
| AC-037, AC-039, AC-040                         | Verification report                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| AC-038                                         | Verification report; `costs/budget.py` diff (docstring only)                                                                                          | Supported. Limitation L5 unchanged.                                                                                                                                                                                                                                                                                                                                                                                                                     |
| AC-070                                         | `estimate_schema`'s docstring and the `budget.py` diff                                                                                                | Supported. It says the estimate "can come out lower or higher than what the step pays" and no longer says it overestimates; no code line changed.                                                                                                                                                                                                                                                                                                       |
| AC-068                                         | Verification report (report test, cover and box test, box place test); `_schema_section`, `_schema_entry`, `_schema_place` inspected; probe 13        | Supported. Every entry shows with its path as code or its reason, the root as "the root" and no empty cell (resolves [F-004](final-deliverable.md#F-004) of the final review in code). A part's place reads "Before the first heading" only for `[]`, the heading path for a box that opens with a heading, and "-" for `null` (L7 settled).                                                                                                            |
| AC-069                                         | Verification report; the "Verifier" fact and `_answers_verifier` inspected                                                                            | Supported. "no verifier ran" without an answer record or review, otherwise reviewed, passed, corrected and listed counts (resolves [F-005](final-deliverable.md#F-005) of the final review in code).                                                                                                                                                                                                                                                    |
| AC-042                                         | Verification report; 495 tests pass                                                                                                                   | Supported. Tester showed the new cases fail on the code before the corrections and on 8 of 8 mutants.                                                                                                                                                                                                                                                                                                                                                   |
| AC-043                                         | Verification report                                                                                                                                   | Permitted later dependency: CI on Python 3.13 and 3.14 with the required checks, on the pull request (Synchronizer reconciles).                                                                                                                                                                                                                                                                                                                         |
| AC-044, AC-045                                 | Verification report (smoke 13 of 13 on macOS; build and `twine check --strict`)                                                                       | AC-045 supported for the 0.5.1-numbered build. AC-044 on Linux and Windows: permitted later dependency, CI's smoke job (Synchronizer).                                                                                                                                                                                                                                                                                                                  |
| AC-046, AC-047                                 | `pyproject.toml`                                                                                                                                      | Permitted later dependency: README (Documenter) and the 0.6.0 release.                                                                                                                                                                                                                                                                                                                                                                                  |
| AC-048, AC-049, AC-050, AC-051, AC-052, AC-053 | Tester's generator and hook run at `d639806` (no change under `docs/`); the `schema-notes-json` diff read against `PartNote`'s docstring              | Permitted later dependency: Documenter, on this frame's rerun. AC-050's generated pages match the code they are made from.                                                                                                                                                                                                                                                                                                                              |
| AC-071                                         | None                                                                                                                                                  | Permitted later dependency: Documenter's estimate wording in the docs.                                                                                                                                                                                                                                                                                                                                                                                  |
| AC-054, AC-055, AC-056, AC-057                 | None for the corrected code                                                                                                                           | Permitted later dependency: the user's real runs on the corrected code.                                                                                                                                                                                                                                                                                                                                                                                 |

Retired `AC-012`, `AC-020`, `AC-021`, `AC-022`, `AC-024`, `AC-026`, `AC-032`,
`AC-035`, `AC-041` and `AC-066` are history only.

## Checks and Results

This pass, all from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-05 at
`613d0a3`, clean tree apart from this report, macOS (Darwin 25.6.0), Python
3.13.9 in `.venv`:

- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 495 passed, 70
  warnings (the existing `missing_page_files` warnings), exit 0. Matches
  Tester's count.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 61 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `.venv/bin/interrogate scripts src tests`: 100%.
- `node .standards/bin/check.mjs`: passed, before this pass's work and again
  before the handoff.
- Rendered instructions: `proposer_instructions(None)` printed and read; the
  mapper's carry the same `_ENTRIES`, and `verifier_instructions` quotes the
  proposer's or mapper's instructions whole (`proposing/llm.py` lines 396 and
  489). `_REVIEW` restates no definition of the text before the first heading.
- Probe 14, `scratchpad/probe_l7.py` on the 11 documents of
  `pydelity-output/real-0.6.0/default`, no model request: `_part_notes` with a
  part for every box, every unit and furniture unit that is not a section's
  heading, and an unknown ID. All 417 boxes get the path decision 11 gives: 160
  open with a section's heading (6 top-level) and get `heading_paths`' path for
  it, which equals that heading's `section_path_text` plus its own heading text;
  the rest get their first reading-flow unit's `section_path_text`; none holds
  no unit of the reading flow. No box or unit gets `[]` when its first unit
  comes after the first heading. Every unit keeps its own `section_path_text`
  and pages; the unknown ID gets `null` and no pages. The boxes L7 named now
  read `['INHOUD ⋮ CONTENTS']`, the two `imnci` top-level headings, and the
  Arabic and Chinese titles. 0 failures.
- Probe 15, inline script on the same documents: the units the corrected wording
  describes (reading-flow units with an empty section path that are no section's
  heading) equal `_before_first_heading`'s list on all 11, so the instructions
  ask for the entry on the same 8 documents the check requires it for.
  `irs_pub1_arabic` and `irs_pub1_chinese_simplified` still hold one furniture
  unit with no section each, and the wording now asks for `null` there.
- Reused: Tester's generator and `prek` run at `d639806` (no change under
  `docs/`), since no generator input changed after it; this pass read the
  `schema-notes-json` diff against `PartNote`'s docstring instead of rerunning,
  because the formatter script reformats every tracked Markdown file (below).
- Not run: CI on Python 3.14, Linux and Windows (later dependencies); any real
  model request.

The last pass, at `1839201`, superseded by the results above where they overlap
(suite, doctests, lint) and otherwise still describing code the corrections did
not change:

- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 493 passed, 70
  warnings (the existing `missing_page_files` warnings), exit 0. Matches
  Tester's count.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 61 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `.venv/bin/interrogate scripts src tests`: 100%.
- Reference pages: `.venv/bin/python scripts/generate_reference_docs.py` (18
  pages), then
  `node scripts/format_markdown.mjs docs/src/content/docs/reference/*.md`.
  `docs/` is unchanged against `1839201`, so the committed pages are what the
  generator makes. Side effect: the formatter also reformatted seven Markdown
  files outside its arguments (`.standards/CONTEXT.md`, the design, the final
  review report, `AGENTS.md`, `CLAUDE.md`, `artifacts/design_brief.md`,
  `artifacts/next_cycle_inputs.md`), with damage such as joined code spans. The
  diff was saved to the scratchpad and reversed; the tree was then clean apart
  from this report.
- Probe 10, `scratchpad/probe_real_checks.py`: `run_proposal_checks` over the
  kept proposals of the 12 real proposal runs, with each folder's
  `document.json`, empty `parts` and no `before_first_heading`, no model
  request. Failure counts match DEV-009's record. `reach` names the record types
  Q-1 described, `printed_keys` the keys Q-2 described plus printed-but-unmarked
  numbers (`slide_number`, a right's `number`, `palier_number`), and `sections`
  fails each document with text before its first heading.
- Probe 11, `scratchpad/probe_rework.py` and `scratchpad/probe_edges.py`: on all
  11 real documents, no unit after the first heading lies outside every section,
  so `_before_first_heading` gives only the cover-like text. `irs_pub1_arabic`
  and `irs_pub1_chinese_simplified` have no reading-flow text before the first
  heading and one furniture line with no `section` (`u-p0000-001`, a figure
  artifact on page 0), which is F-004's case. Boxes whose first unit is a
  top-level heading (`imnci` `c-p0007-c01` on page 7 and `c-p0021-c02`,
  `afrikaans_math_grade_1_term_1` `c-p0002-c01`, and the Arabic and Chinese
  `c-p0000-c01`) get `heading_path: []` from `_part_notes` (L7). Superseded for
  boxes by probe 14 after DEV-013.
- Probe 12, `_part_notes` on those documents: a unit's heading path and pages
  are its own; a box's come from the first reading-flow unit it holds, through
  nested boxes; an unknown ID gets empty lists. Superseded by probe 14: a box
  that opens with a heading now gets that heading's own path, and an unknown ID
  `null`.
- Probe 13, `_schema_place` on hand-made issues: `before_first_heading` as a
  detail and as a verifier `ref`, a box `ref`, a unit `ref`, the root, a `null`
  `ref`, a `part` and an escaped path each render as the design says. These are
  the lines Tester's coverage leaves unrun.
- Not run: CI on Python 3.14, Linux and Windows (later dependencies); any real
  model request.
- Superseded: the last pass's results at `ddccf51` (486 passed, probe 9),
  replaced by the results above. Probes 1 to 9 still describe code the rework
  did not change.

## Findings

### F-004 — The instructions count page furniture as text before the first heading, which the check rejects

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/proposing/prompts.py` (`cf18bea5355adafe`),
  `_ENTRIES`, the paragraph "The text before the first heading. The unit lines
  with no section that are not a section's heading are the text before the first
  heading ..." and, in the next paragraph, "Page furniture follows the same
  rule." The proposer's and mapper's instructions both carry `_ENTRIES`, and the
  verifier's carry theirs. Against: design decision 11 (the text before the
  first heading is "every unit of the reading flow (`units`) whose
  `section_path` is empty"), **Accepted schemas** `sections`, the rejected
  alternative "Counting `before_first_heading` from page furniture too", and
  `_before_first_heading` in `proposing/validators.py` (`fd79de5152c21a10`),
  which counts only `document.units`. `AC-062`, `AC-063`, `AC-067`.
- **Failure case:** `irs_pub1_arabic.pdf` and `irs_pub1_chinese_simplified.pdf`
  (real-run folders, probe 11). The reading flow starts with the first heading,
  so the check requires `before_first_heading: null`. The pack's furniture
  section holds
  `{"unit": "u-p0000-001", "kind": "figure", "role": "artifact", ...}` with no
  `section`. By the instructions' definition that line is text before the first
  heading, so they tell the model to give the entry. A model that does gets
  `sections: before_first_heading is given, but the document has no text before its first heading. Set it to null`.
  The same holds for any document with a logo, running header or page number
  above its first heading and no other text there, and for a mapping and a
  verifier's correction.
- **Impact:** The instructions and the check the answer is held to disagree. A
  model following the instructions pays for a retry (`check_retries`, 2 by
  default). If it keeps the entry through the retries, the kept answer carries a
  `sections` issue on the review list and an entry that decision 21 would use to
  place page furniture. A verifier that reviews against the instructions can add
  the entry as a correction, which the check then rejects and lists. Two of the
  11 real test documents, among them the right-to-left one `AC-054` names, have
  this shape.
- **Evidence:** the rendered `proposer_instructions(None)` text; the Arabic and
  Chinese packs (probe 11); `_before_first_heading`. No test can show what a
  model does with the text, and none checks that the instructions exclude
  furniture: the stand-in computes its entries from the document, not the
  instructions.
- **Smallest correction:** Developer words the instructions as decision 11
  defines the text: only the lines of the units in reading order with no
  `section` that are not a section's heading, never the page furniture lines,
  and says what page furniture with no section does (it goes where
  `before_first_heading` puts it when there is one, else nowhere), so no
  sentence tells the model to give the entry for furniture alone. The design's
  **Requests** bullet says "unit lines" loosely; decision 11 and the rejected
  alternative settle the meaning, so no design change is needed unless Developer
  judges otherwise. Tester then covers it, for example by a check of the
  rendered instructions, as the scenario budget allows.
- **Reassessment:** Resolved at `1f75ef0` and still resolved at `613d0a3`
  (`proposing/prompts.py` `61c611570eaf44e0`). `_ENTRIES` now defines the text
  before the first heading as "the units in reading order that have no section
  and are not a section's heading", which is the pack's list of the reading
  flow, says "Page furniture is never part of it", asks for `null` "even when
  some page furniture has no section", and sends furniture with no section where
  `before_first_heading` puts it, or nowhere when it is `null`. That is decision
  11, the rejected alternative and `_before_first_heading` as written. The
  proposer's and mapper's instructions carry it, and both verifiers quote them
  whole. On the original failure case, probe 15 shows the wording now asks for
  `null` on `irs_pub1_arabic` and `irs_pub1_chinese_simplified`, and on all 11
  real documents asks for the entry exactly where the check requires it.
  `test_the_instructions_leave_furniture_out_of_the_text_before_any_heading`
  fails on `fde8a44`'s `prompts.py` (Tester's run) and passes now; the checks'
  test document now puts its furniture outside every section, so the
  `before_first_heading` test shows the check keeps not counting it. No sentence
  elsewhere in `_ENTRIES` or `_REVIEW` counts furniture. What a model does with
  the wording is for the real runs (`AC-054` to `AC-057`).

### F-001 — An `overwrite` that empties `schema/` makes pydelity's own proposal count as the user's edit

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design decision 2 (an unedited `schema_proposed.json` is
  recognized only by comparison with the proposals saved in `schema/`), the
  **Data and Control Flow** step `overwrite -> clear schema/` and the AC-060
  technical criterion (`overwrite` clears `schema/`), at `cebfbb2d91a9e42b`.
  Implemented as designed in `src/pydelity/proposing/domain_schema.py`
  (`f5f1cac0cb3920ae`): `make_schema` lines 987-989 clear `schema/` before the
  request, and `resolve_schema_source` lines 1165-1181 with `_proposed_schemas`
  lines 443-472 call any `schema_proposed.json` matching no saved proposal
  `edited`. AC-027, AC-031, AC-060.
- **Failure case:** (a) A folder holds an unedited proposal. An `overwrite` run
  empties `schema/` and then fails before the new proposal is saved: a refusal,
  no usable answer, a provider error, a timeout, or Ctrl+C during the long
  streamed proposal. `schema_proposed.json` still holds the old proposal. (b) An
  `overwrite` run with `schema` set succeeds: it empties `schema/` and, by
  decision 2, leaves `schema_proposed.json` as it is. In both cases the next run
  without `schema` finds no saved proposal matching `schema_proposed.json` and
  treats pydelity's own file as the user's edit.
- **Impact:** The next run pays for a mapping request against the old schema,
  even though `overwrite` may have rebuilt `document.json`. From then on the old
  proposal is kept as the user's schema, reported as "edited by you", and never
  proposed again when the inputs change, against AC-031. Removing `schema` after
  (b) does not go back to a proposal, against AC-027. When the old proposal was
  a kept proposal failing `keywords`, `keys` or `verbatim` (AC-017 keeps such
  proposals), every run that includes the step stops with `ConfigError` telling
  the user to fix "your" edit, until they delete the file or run `overwrite`
  again, which redoes every paid step.
- **Evidence:** Reviewer probes 1 to 3 of the first pass reproduced each case at
  `76f5ad6`. The design's risks named deleting `schema/` by hand but not
  `overwrite` doing it. No test covered these sequences.
- **Smallest correction:** The design decides how `overwrite` and edit detection
  work together, so that neither a failed or interrupted `overwrite` nor an
  `overwrite` with `schema` set leaves pydelity's own `schema_proposed.json`
  counted as the user's edit, while a real edit is still kept as decision 2 and
  AC-031 require. Developer then implements it and Tester covers cases (a) and
  (b).
- **Reassessment:** Resolved at `d860748` and still resolved at `1839201` and
  `613d0a3` (the corrections of 2026-12-05 touch none of these functions).
  `overwrite` removes `schema_proposed.json`, when it is a proposal pydelity
  saved, just before it empties `schema/`, with or without `schema`, and keeps a
  file that does not read cleanly or holds any other schema. The rework did not
  change `make_schema`'s removal, `_remove_unedited_proposed`,
  `_proposed_schemas` or `resolve_schema_source`, and Tester's cases for them
  pass in this pass's run.

### F-002 — Undoing the verifier's correction by hand is not kept as the user's edit

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design decision 2, rule "`schema_proposed.json` is a proposal
  pydelity saved" ("the model's schema, or the verifier's correction when the
  step kept it. Both count"), and the AC-031 technical criterion ("not when it
  holds the model's schema of an answer whose kept schema is the verifier's
  correction"), at `a481846a49ec1f33`. Implemented as designed in
  `src/pydelity/proposing/domain_schema.py` (`817b3d3f6495d3e2`):
  `_proposed_schemas` lines 448-482 hash both `answer.domain_schema` and
  `kept.domain_schema` (line 476); `resolve_schema_source` line 1212 and
  `_remove_unedited_proposed` line 502 use that set. Codified by
  `tests/pydelity/proposing/test_domain_schema.py::test_a_proposed_file_holding_the_model_s_schema_counts_as_pydelity_s`
  (line 363). AC-031, with AC-059's verifier.
- **Failure case:** With the verifier on, it corrects a proposal and its
  correction is kept (AC-059), so `schema_proposed.json` holds the correction.
  The user disagrees with the correction and undoes it by hand. When the
  correction was small, such as a shortened description, an added annotation or
  a renamed property, undoing it gives JSON equal to the model's schema apart
  from spacing and key order. The next run takes the file for pydelity's
  (`proposed`), finds the notes not current because the file differs from the
  kept schema, and writes the correction over the user's file with no request
  (probe 4). Once `document.json` changes, a new proposal replaces it (probe 5).
  An `overwrite` run removes it as pydelity's, so one that fails or has `schema`
  set loses the edit too.
- **Impact:** The user's edit is replaced without a warning, and they are told
  nothing: `run.json` and the report record the source as `proposed`, not as
  edited by the user. Each time they undo the correction again, the next run
  puts it back. This is against AC-031 ("never replaces it") and the design's
  own statement that an edit stays until a new proposal replaces it.
- **Evidence:** probes 4 and 5 at `d860748` reproduced it; the same probes on
  the source of `76f5ad6` kept the file and mapped it as `edited`, so the
  regression came from `10903cd`. The test at line 363 wrote the model's schema
  into the file by hand, which is the user's undo, and asserted it is replaced.
  The case decision 2 added this rule for, "a run stopped after the verifier's
  correction was saved but before the file was written again", needs the
  verifier turned on after a run without it and then a stop between two
  synchronous writes. Neither the design's risks nor its alternatives weighed
  the user's undo.
- **Smallest correction:** The design decides how a `schema_proposed.json` that
  holds a saved proposal's model schema is told apart from the user undoing the
  verifier's correction, so that the undo is kept and mapped as an edit under
  AC-031, including through `overwrite`'s removal. Developer then implements it,
  and Tester replaces the test at line 363 and covers the undo.
- **Reassessment:** Resolved at `9a68c51` and still resolved at `1839201` and
  `613d0a3`. Design decision 2 counts only each saved proposal's kept schema as
  pydelity's; `_proposed_schemas` hashes only `answer_file.kept.domain_schema`,
  which neither the rework nor the corrections changed. Tester's three cases for
  it pass in this pass's run.

## Questions, Limitations, and Later Dependencies

- L1 (non-material), AC-016: the accepted subset allows `$ref` to `#` and
  `$defs` entries that refer to themselves, and `anyOf` beside `type`, which
  Anthropic's native structured output does not accept. pydelity sends Anthropic
  prompted output, and sending a domain schema as a native output schema is
  projection's work. Unchanged.
- L2 (non-material), AC-019: the instructions' example pointer
  `/properties/grades/items`, now in `_ENTRIES`. It names no document type,
  language or writing direction. Unchanged.
- L3 (non-material): the parts of `report/html.py` and the reference generator
  the rework did not change were checked through Tester's tests and the
  generator rerun, not line by line.
- L4 (non-material), AC-031: setting `schema_proposed.json` back by hand to an
  earlier saved proposal is taken for pydelity's file, as the design's risks
  say. Unchanged.
- L5 (non-material), AC-038: `has_saved_translations`'s `overwrite` branch is
  not reachable with `pause` on, and `_remove_unedited_proposed`'s return for a
  missing file is run by no test. Unchanged.
- L6 (non-material), AC-061: the edited file's error is shared by the CLI and
  Python. Unchanged.
- L7, settled: the user's rework of 2026-12-05 had it fixed in this cycle.
  Design decision 11 now gives a box that opens with a section's heading that
  section's own path, `[]` only before the first heading and `null` for a box
  with no unit of the reading flow or an ID that names nothing; DEV-013 built
  it, Tester verified it (`AC-062`, `AC-068`), and probe 14 confirms it on the
  real documents. The `schema-notes-json` page says when the path is empty and
  when `null`. Its original text, for history: a box whose first reading-flow
  unit is a top-level heading gets `heading_path: []` (design: "for a box that
  of the first unit of the reading flow it holds"), and the report's "Where"
  column shows an empty heading path as "Before the first heading" (design
  **Report**). Probe 11 finds such boxes in four real documents, such as
  `imnci`'s `c-p0007-c01` on page 7. If a model gives one of them an entry in
  `parts`, its row says "Before the first heading" for a box that is not, and
  `reference/schema-notes-json.md`'s "Empty before the first heading, and for a
  box that holds no unit of the reading flow or an ID that names nothing" leaves
  that case out. It does not block this gate: no acceptance condition or
  technical criterion asks for the "Where" column or a part's heading path
  (`AC-062` names a part by ID with its path, and `AC-068`'s criterion is the
  path or reason, which the row shows correctly); projection reads `id` and
  `path`, not `heading_path`; the row's box ID names its page; and the
  instructions ask for parts for tables and boxes without a heading of their
  own, which such a box has. Final review can watch for it in the real runs;
  projection's cycle, which reads the notes, is where a box's place is best
  settled.
- L8 (non-material), AC-068: the review column's lines for a verifier `ref` and
  for an issue about the text before the first heading are run by no test
  (Tester's coverage note). Probe 13 shows them rendering as designed.
- L9 (non-material), AC-062 and AC-068: a part that names a section's heading
  unit gets that unit's `section_path_text`, which assembly gives as its
  parent's path (`section_paths`). For a top-level heading that is `[]`, so its
  row would read "Before the first heading", and `PartNote.heading_path`'s
  "empty only for a unit or box before the first heading" would not hold for it.
  It does not block this gate: decision 11 states the unit rule as built, and
  only a kept answer that fails `parts` can hold such an entry, since
  `check_parts` rejects it, the retry asks again, and a kept failure lists the
  `parts` issue naming the unit on the review list. Projection reads `id` and
  `path`, not the heading path.
- Permitted later dependencies, each under its AC: AC-043 and AC-044 on Linux
  and Windows (CI on the pull request; Synchronizer reconciles); AC-046, AC-048,
  AC-049, AC-050, AC-051, AC-052, AC-053 and AC-071 (Documenter, on this frame's
  rerun); AC-047 (the 0.6.0 release after sign-off); AC-054, AC-055, AC-056 and
  AC-057 (the user's real runs on the corrected code).
- No blocking user question.

## Progress and Conclusion

- First pass, at `76f5ad6`: F-001 routed to Architect. Second pass, at
  `d860748`: F-001 resolved; F-002 routed to Architect. Third pass, at
  `9a68c51`: F-002 resolved; gate passed. Fourth pass, at `ddccf51`: the rerun
  for [F-003](final-deliverable.md#F-003) of the final review passed.
- Fifth pass, at `1839201`, the rerun for the user's rework of 2026-12-04:
  changed inputs reconciled (scope, design, plan, verification report, ten
  source files, the generator and pages, five test files; context unchanged).
  Retired ACs dropped and every current AC accounted for. The new checks, notes
  entries, pack, instructions, report and docstring inspected; suite, doctests,
  lint, `ty`, interrogate and the generator rerun; probes 10 to 13. Gate not
  passed: F-004 (P2) routed to Developer as recovery frame 2. The user then
  asked for L7 to be fixed in this cycle (frame 3, Architect, popped).
- Sixth pass, this one, at `613d0a3`, on frame 2's `RESUME` from `TESTING`:
  changed inputs reconciled (design, plan, verification report, four source
  files, the generated `schema-notes-json` page, three test files; scope and
  context unchanged). Full Verification Boundary checked: the plan is `COMPLETE`
  with every step `DONE` and `Current Increment: NONE`, and the verification
  report is `COMPLETE` with `Assessment Purpose: FULL` for the current source.
  F-004's fix and the L7 rule rechecked against the original failure cases and
  the real documents (probes 14 and 15); every reader of a part's heading path
  handles `null`; suite, doctests, lint, `ty`, interrogate and `check` rerun.
  Every current AC still accounted for.
- Gate: passed. F-001, F-002 and F-004 are resolved, with no open finding and no
  material gap or user question. Remaining items are the permitted later
  dependencies above, each under its AC. The final review's
  [F-004](final-deliverable.md#F-004) and [F-005](final-deliverable.md#F-005)
  are fixed in code (`AC-068`, `AC-069`); that report closes them when frame 1
  resumes `REVIEWING_FINAL`. `COMPLETE` here is this gate only, not the cycle.
- Next: frame 1's rerun continues to `DOCUMENTING` (its `RerunThrough`).
  Documenter updates the guides for the notes' entries, a part's heading path,
  the corrected wording's effect and the estimate (`AC-046`, `AC-048` to
  `AC-053`, `AC-071`), then frame 1 is popped and the final review resumes.
- Plain-language summary: the work can move on to the docs. Both fixes asked for
  after the last review are in and hold up. The model is no longer told that a
  logo or page number above the first heading counts as text before the first
  heading, so on the Arabic and Chinese test PDFs it is now told the same thing
  the code checks. And a box that starts with a heading, such as a bordered
  chapter opening, now shows that heading as where it sits instead of "Before
  the first heading". I checked these on all 11 real test documents without
  paying for any model calls, and all 495 tests pass. One small edge remains: if
  the model wrongly names a heading itself as a part, its row can still say
  "Before the first heading", but the check already rejects that answer and
  lists the problem. Not yet checked: CI on Linux, Windows and Python 3.14, the
  docs, and real runs on the corrected code.
