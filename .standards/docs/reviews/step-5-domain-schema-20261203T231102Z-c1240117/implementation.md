<!-- STANDARDS
Artifact: REVIEW
Cycle: step-5-domain-schema-20261203T231102Z-c1240117
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-5-domain-schema-20261203T231102Z-c1240117` `ReviewKind`:
`IMPLEMENTATION` `Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry for this pass: `Handoff.Kind: FORWARD` from `TESTING`, a
  rerun inside recovery frame 1 (`From` `REVIEWING_FINAL`, `Owner` `SCOPING`,
  `FailureType` `SCOPING`, the user's rework of 2026-12-04 after the real runs,
  `ResumeAt` `REVIEWING_FINAL`, `RerunThrough` `DOCUMENTING`). This review does
  not own the frame. No outstanding obligations, `BlockedOn: NONE`,
  `BaselineReconciliation` and `PendingVerificationCadence` `NONE`.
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
- User style `tony`: the rework adds no alias, migration, fallback or default
  kept for older files. Answer files and notes from this cycle's earlier builds
  stop reading, which the design states and no release wrote. Nothing to report
  under the style.
- Session: this conversation started as Reviewer and holds no authoring history
  of the artifacts under review. Reviewer model: Claude Opus 5.5; the models
  that wrote the artifacts are not recorded, so whether this one differs is
  unknown.

## Contract and Evidence Assessment

Tester's results are formal evidence; Developer self-checks are not counted;
Reviewer probes are diagnostics (**Checks and Results**). Rows unchanged by the
rework keep the last pass's reasoning, which still applies: the code they rest
on changed only where the checks now take `document` in place of `outline`, and
the suite covering them passes.

| Obligation / criterion                         | Assessed evidence                                                                                                                                       | Current disposition                                                                                                                                                                                                                                                                                                                                  |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004                 | Verification report; earlier passes' inspection                                                                                                         | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-005, AC-006                                 | Verification report                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-007, AC-008, AC-009                         | Verification report                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-010                                         | Verification report (cover and box test); `evidence_pack`, `_box_line` inspected; probe 11                                                              | Supported. The pack lists every box of `containers` with its container, label and pages, nested boxes included, and still no plain versions, translations, places on the page or sources.                                                                                                                                                         |
| AC-058                                         | Verification report                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-011                                         | Verification report                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-072                                         | Verification report; `_key_problems`, `check_keys`, `POSITION_KEY`, the "Keys" instructions inspected                                                   | Supported. `"position"` passes on any array of objects; any other string, an empty list or a list holding a non-string fails once, and both messages name the two forms. A field list keeps the required-property rule.                                                                                                                             |
| AC-073                                         | Verification report; `check_printed_keys`, `_printed_key_problems` inspected; probe 10                                                                  | Supported. On proposals only, each listed key field, after `$ref`, fails for no `type`, a `null` type, a `null` in its enum, or neither `x-verbatim: true` nor an enum. Probe 10 finds the real runs' `sequence`, `row_number`, `slide_number` and description keys. The design's risk about enums of numbers stands as written.                  |
| AC-013, AC-014, AC-015, AC-016                 | Verification report; earlier passes                                                                                                                     | Supported. Limitation L1 (AC-016) unchanged.                                                                                                                                                                                                                                                                                                         |
| AC-017, AC-018                                 | Verification report (ten checks in order, final failure kept)                                                                                           | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-019                                         | `grep` of `src/pydelity/proposing/`; rendered instructions                                                                                              | Supported. The new paragraphs name no document type, language or writing direction. Limitation L2 unchanged.                                                                                                                                                                                                                                       |
| AC-062                                         | Verification report; `SchemaNotesFile`, `PartNote`, `_part_notes`, `_write_notes` inspected; probes 11 and 12                                           | Code supported: the notes hold `sections`, `before_first_heading` and `parts` with heading paths and pages. Finding F-004: the instructions tell the model to give `before_first_heading` for page furniture, which the check rejects. Limitation L7 (a box's heading path).                                                                     |
| AC-063                                         | Verification report; `check_sections`, `_before_first_heading_failures`, `check_parts`, `check_paths` inspected; probe 11                               | Supported for the checks. `_before_first_heading` matches decision 11 on all 11 real documents (no unit outside every section after the first heading). F-004 is the instructions' side.                                                                                                                                                            |
| AC-064                                         | Verification report; `asks_answer`, `_before_first_heading` inspected                                                                                   | Supported. With no outline sections every unit of the reading flow is the text before the first heading, and a mapping is asked for whenever the reading flow has units.                                                                                                                                                                         |
| AC-065                                         | Verification report; `_links`, `_linked`, `_record_types`, `check_reach` inspected; probe 10                                                            | Supported. Reach follows `$ref` both ways, the root reaches none, and on the real proposals it finds exactly the record types the final review's Q-1 named (CAPS's cover and skills overview, six of the W-9's top-level properties, the gazette's masthead, GPF reading's Table 1, the Afrikaans checklists, the covers). Not run on mappings. |
| AC-023                                         | Verification report                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-074                                         | Verification report; `check_user_schema` inspected                                                                                                      | Supported. Either `x-key` form passes; `printed_keys`, `enums`, `other_text` and `reach` are not run on user or edited schemas.                                                                                                                                                                                                                      |
| AC-025                                         | Verification report                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-067                                         | Verification report; `ask_mapper`, `mapper_instructions` inspected                                                                                      | Code supported: one mapper request gives the three kinds of entry, checked by `sections`, `parts` and `paths`. F-004 applies to the mapper's instructions too.                                                                                                                                                                                       |
| AC-027, AC-028, AC-029, AC-030                 | Verification report                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-031, AC-060, AC-061                         | Verification report; `_proposed_schemas`, `resolve_schema_source`, `_remove_unedited_proposed`, `_EDITED_WAYS_ON` unchanged since `087c63b`             | Supported. F-001 and F-002 stay resolved. Limitations L4 and L6 unchanged.                                                                                                                                                                                                                                                                        |
| AC-033, AC-034, AC-059                         | Verification report                                                                                                                                     | Supported. The verifiers check corrections with the same `document`-based checks.                                                                                                                                                                                                                                                                  |
| AC-036                                         | Verification report; `_failure`, `_issues`, `_schema_summary` inspected                                                                                 | Supported. Details carry `section`, `part`, `before_first_heading` and `path` where they apply.                                                                                                                                                                                                                                                    |
| AC-037, AC-039, AC-040                         | Verification report                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                           |
| AC-038                                         | Verification report; `costs/budget.py` diff (docstring only)                                                                                            | Supported. Limitation L5 unchanged.                                                                                                                                                                                                                                                                                                                  |
| AC-070                                         | `estimate_schema`'s docstring and the `budget.py` diff                                                                                                  | Supported. It says the estimate "can come out lower or higher than what the step pays" and no longer says it overestimates; no code line changed.                                                                                                                                                                                                  |
| AC-068                                         | Verification report (report test, cover and box test); `_schema_section`, `_schema_entry`, `_schema_place` inspected; probe 13                          | Supported. Every entry shows with its path as code or its reason, the root as "the root" and no empty cell (resolves [F-004](final-deliverable.md#F-004) of the final review in code). Limitation L7 concerns the "Where" column, which no criterion asks for.                                                                                                                       |
| AC-069                                         | Verification report; the "Verifier" fact and `_answers_verifier` inspected                                                                              | Supported. "no verifier ran" without an answer record or review, otherwise reviewed, passed, corrected and listed counts (resolves [F-005](final-deliverable.md#F-005) of the final review in code).                                                                                                                                                                                 |
| AC-042                                         | Verification report; 493 tests pass                                                                                                                     | Supported. Tester showed the new cases fail before the rework and on 15 of 15 mutants.                                                                                                                                                                                                                                                               |
| AC-043                                         | Verification report                                                                                                                                     | Permitted later dependency: CI on Python 3.13 and 3.14 with the required checks, on the pull request (Synchronizer reconciles).                                                                                                                                                                                                                      |
| AC-044, AC-045                                 | Verification report (smoke 13 of 13 on macOS; build and `twine check --strict`)                                                                         | AC-045 supported for the 0.5.1-numbered build. AC-044 on Linux and Windows: permitted later dependency, CI's smoke job (Synchronizer).                                                                                                                                                                                                              |
| AC-046, AC-047                                 | `pyproject.toml`                                                                                                                                        | Permitted later dependency: README (Documenter) and the 0.6.0 release.                                                                                                                                                                                                                                                                               |
| AC-048, AC-049, AC-050, AC-051, AC-052, AC-053 | Generator rerun matches the committed pages (Checks)                                                                                                    | Permitted later dependency: Documenter, on this frame's rerun. AC-050's generated pages match the code they are made from.                                                                                                                                                                                                                         |
| AC-071                                         | None                                                                                                                                                    | Permitted later dependency: Documenter's estimate wording in the docs.                                                                                                                                                                                                                                                                               |
| AC-054, AC-055, AC-056, AC-057                 | None for the corrected code                                                                                                                             | Permitted later dependency: the user's real runs on the corrected code.                                                                                                                                                                                                                                                                              |

Retired `AC-012`, `AC-020`, `AC-021`, `AC-022`, `AC-024`, `AC-026`, `AC-032`,
`AC-035`, `AC-041` and `AC-066` are history only.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-05 at `1839201`,
clean tree apart from this report:

- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 493 passed, 70
  warnings (the existing `missing_page_files` warnings), exit 0. Matches
  Tester's count.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 61 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `.venv/bin/interrogate scripts src tests`: 100%.
- Reference pages: `.venv/bin/python scripts/generate_reference_docs.py` (18
  pages), then `node scripts/format_markdown.mjs docs/src/content/docs/reference/*.md`.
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
  `c-p0000-c01`) get `heading_path: []` from `_part_notes` (L7).
- Probe 12, `_part_notes` on those documents: a unit's heading path and pages
  are its own; a box's come from the first reading-flow unit it holds, through
  nested boxes; an unknown ID gets empty lists.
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

`Severity`: `P2` `Status`: `OPEN` `Owner`: `DEVELOPER` `FailureType`:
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
  section holds `{"unit": "u-p0000-001", "kind": "figure", "role": "artifact",
  ...}` with no `section`. By the instructions' definition that line is text
  before the first heading, so they tell the model to give the entry. A model
  that does gets `sections: before_first_heading is given, but the document has
  no text before its first heading. Set it to null`. The same holds for any
  document with a logo, running header or page number above its first heading
  and no other text there, and for a mapping and a verifier's correction.
- **Impact:** The instructions and the check the answer is held to disagree. A
  model following the instructions pays for a retry (`check_retries`, 2 by
  default). If it keeps the entry through the retries, the kept answer carries
  a `sections` issue on the review list and an entry that decision 21 would use
  to place page furniture. A verifier that reviews against the instructions can
  add the entry as a correction, which the check then rejects and lists. Two of
  the 11 real test documents, among them the right-to-left one `AC-054` names,
  have this shape.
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
  alternative settle the meaning, so no design change is needed unless
  Developer judges otherwise. Tester then covers it, for example by a check of
  the rendered instructions, as the scenario budget allows.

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
- **Reassessment:** Resolved at `d860748` and still resolved at `1839201`.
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
  AC-031, including through `overwrite`'s removal. Developer then implements
  it, and Tester replaces the test at line 363 and covers the undo.
- **Reassessment:** Resolved at `9a68c51` and still resolved at `1839201`.
  Design decision 2 counts only each saved proposal's kept schema as pydelity's;
  `_proposed_schemas` hashes only `answer_file.kept.domain_schema`, which the
  rework did not change. Tester's three cases for it pass in this pass's run.

## Questions, Limitations, and Later Dependencies

- L1 (non-material), AC-016: the accepted subset allows `$ref` to `#` and
  `$defs` entries that refer to themselves, and `anyOf` beside `type`, which
  Anthropic's native structured output does not accept. pydelity sends
  Anthropic prompted output, and sending a domain schema as a native output
  schema is projection's work. Unchanged.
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
- L7 (non-material), AC-062 and AC-068: a box whose first reading-flow unit is a
  top-level heading gets `heading_path: []` (design: "for a box that of the
  first unit of the reading flow it holds"), and the report's "Where" column
  shows an empty heading path as "Before the first heading" (design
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
- Permitted later dependencies, each under its AC: AC-043 and AC-044 on Linux
  and Windows (CI on the pull request; Synchronizer reconciles); AC-046,
  AC-048, AC-049, AC-050, AC-051, AC-052, AC-053 and AC-071 (Documenter, on
  this frame's rerun); AC-047 (the 0.6.0 release after sign-off); AC-054,
  AC-055, AC-056 and AC-057 (the user's real runs on the corrected code).
- No blocking user question.

## Progress and Conclusion

- First pass, at `76f5ad6`: F-001 routed to Architect. Second pass, at
  `d860748`: F-001 resolved; F-002 routed to Architect. Third pass, at
  `9a68c51`: F-002 resolved; gate passed. Fourth pass, at `ddccf51`: the rerun
  for [F-003](final-deliverable.md#F-003) of the final review passed.
- This pass, at `1839201`, the rerun for the user's rework of 2026-12-04:
  changed inputs reconciled (scope, design, plan, verification report, ten
  source files, the generator and pages, five test files; context unchanged).
  Retired ACs dropped and every current AC accounted for. The new checks, notes
  entries, pack, instructions, report and docstring inspected; suite, doctests,
  lint, `ty`, interrogate and the generator rerun; probes 10 to 13.
- Gate: not passed. F-004 (P2) is open, owned by Developer. Everything else is
  supported or a permitted later dependency; F-001 and F-002 stay resolved; no
  material gap or user question. The final review's
  [F-004](final-deliverable.md#F-004) and [F-005](final-deliverable.md#F-005)
  are fixed in code (`AC-068`, `AC-069`); that report closes them when the frame
  resumes `REVIEWING_FINAL`.
- Next: Developer corrects F-004 under a new recovery frame (from
  `REVIEWING_IMPLEMENTATION`, resume there), with Tester's coverage on the
  route back. Reviewer then rechecks the instructions against decision 11 and
  the `sections` check, and reconciles any other changed input, before passing
  this gate and handing off to Documenter on frame 1's rerun.
- Plain-language summary: the rework mostly works. The new checks catch the
  problems the user found in the real runs, the report now shows a root mapping
  and what the verifier did, and the estimate no longer claims to err high. One
  thing needs fixing first: the model is told that page furniture, such as a
  logo above the first heading, counts as text before the first heading, while
  the code says it does not. On the Arabic and Chinese test PDFs the model can
  then fail a check it was told to pass, and pay for a retry. Developer fixes
  the wording. Not yet checked: CI on Linux, Windows and Python 3.14, the docs,
  and real runs on the corrected code.
