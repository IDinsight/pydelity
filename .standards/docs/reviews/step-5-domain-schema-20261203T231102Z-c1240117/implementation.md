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
  `BROWNFIELD`. Entry for this pass: `Handoff.Kind: RESUME` from `TESTING`,
  which closed recovery frame 1 (F-002); recovery inactive, no outstanding
  obligations, `BlockedOn: NONE`.
- Contract, by SHA-256 (first 16 hex digits) at `9a68c51`: scope
  `.standards/docs/scope/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`438834fa9c1a54a5`, unchanged since the first pass), design
  `.standards/docs/specs/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`b356423f29cb50d2`, changed at `7df4727`), context `.standards/CONTEXT.md`
  (`448c1eaa06ef8cf9`, unchanged). Current acceptance set: `AC-001` to `AC-031`,
  `AC-033`, `AC-034`, `AC-036` to `AC-061`; `AC-032` and `AC-035` retired.
- Development plan
  `.standards/docs/development/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`4e372aeb99d7886c`, `COMPLETE`, DEV-001 to DEV-008 `DONE`, cadence
  `AFTER_IMPLEMENTATION`, `Current Increment: NONE`). Verification report
  `.standards/docs/verification/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`32281ad1ccf9a0e1`, `REVERIFY`, `COMPLETE`, `FULL`, target `NONE`).
- Repository: branch `tz6/step5` at `9a68c51`, clean tree. Baseline `ef8fe81`
  (the STANDARDS install on top of `478c814`, `v0.5.1`, the merge base with
  `main`). Earlier passes assessed `ef8fe81..76f5ad6` and `76f5ad6..d860748`.
  This pass adds `d860748..9a68c51`: `85881d6` (this report and `STATE.md`),
  `7df4727` (design), `88263f7` (`src/pydelity/proposing/domain_schema.py`, now
  `93a4035a9590fd95`, and the plan) and `9a68c51`
  (`tests/pydelity/proposing/test_domain_schema.py`, now `e97bb0dea635be8f`, the
  verification report and `STATE.md`). Both project files match the identities
  the plan and verification report record. No other project file changed;
  `src/pydelity/pipeline/runner.py` is still `86889d8cb6dfff79`.
- Environment: macOS (Darwin 25.6.0), Python 3.13.9 in `.venv`.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Inspected in depth this pass: the design's decision 2, the AC-031 coverage and
  technical criterion, step 4 of the build order, the two new **Risks and
  Follow-up** entries and the two new **Alternatives**; in `domain_schema.py`,
  the module docstring, `_current`, `_proposed_schemas`,
  `_remove_unedited_proposed`, `_review`, `make_schema`, `plan_schema` and
  `resolve_schema_source`; `kept` on `ProposalAnswerFile` and
  `MappingAnswerFile` in `proposing/schemas.py`; the three new test cases, the
  `_shortening_verdict` and `_undo_correction` helpers and the removed case.
  Everything inspected in earlier passes is unchanged and its conclusions stand.
- Not inspected line by line: `report/html.py`,
  `scripts/generate_reference_docs.py` and the generated pages, which Tester's
  tests and the generator's stale check cover; the shared widening in
  `assembling/` beyond the verifier agent.
- Session: this conversation started as Reviewer and holds no authoring history
  of the artifacts under review. Reviewer model: Claude Opus 5.5; the models
  that wrote the artifacts are not recorded, so whether this one differs is
  unknown.

## Contract and Evidence Assessment

Tester's results are formal evidence; Developer self-checks are not counted;
Reviewer probes are diagnostics (**Checks and Results**).

| Obligation / criterion                         | Assessed evidence                                                                                                                                                                                                                                                                                  | Current disposition                                                                                                                                                                                                                                        |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004                 | Verification report; `_document_steps`, `_schema`, `run_pipeline` start inspected                                                                                                                                                                                                                  | Supported.                                                                                                                                                                                                                                                 |
| AC-005, AC-006                                 | Verification report; `run_schema_step`, `_load_schema_notes` inspected                                                                                                                                                                                                                             | Supported.                                                                                                                                                                                                                                                 |
| AC-007, AC-008, AC-009                         | Verification report; prompts and verifier instructions inspected                                                                                                                                                                                                                                   | Supported.                                                                                                                                                                                                                                                 |
| AC-010, AC-058                                 | Verification report; `evidence_pack`, `run_with_pdf` use inspected                                                                                                                                                                                                                                 | Supported. `keep_page_furniture: true` not run by Tester; the pack walks `units` then `furniture`, so placed furniture appears in the flow, which matches the design.                                                                                      |
| AC-011, AC-012, AC-013, AC-014, AC-015         | Verification report; every check in `validators.py` inspected                                                                                                                                                                                                                                      | Supported.                                                                                                                                                                                                                                                 |
| AC-016                                         | `ACCEPTED_KEYWORDS`, `check_keywords`; both providers' structured-output pages read on 2026-12-04                                                                                                                                                                                                  | Supported at the keyword level. Limitation L1 (recursion through `$ref`) is for projection's cycle.                                                                                                                                                        |
| AC-017, AC-018                                 | Verification report; proposer output validator, `_write_proposed`, notes inspected                                                                                                                                                                                                                 | Supported.                                                                                                                                                                                                                                                 |
| AC-019                                         | `grep` of `src/pydelity/proposing/`                                                                                                                                                                                                                                                                | Supported. Limitation L2 (the example pointer `/properties/grades/items`).                                                                                                                                                                                 |
| AC-020, AC-021, AC-022                         | Verification report; `check_sections`, `check_paths`, `heading_paths` inspected                                                                                                                                                                                                                    | Supported.                                                                                                                                                                                                                                                 |
| AC-023, AC-024, AC-025, AC-026, AC-028         | Verification report; `resolve_schema_source`, `check_user_schema`, `read_schema_file` inspected                                                                                                                                                                                                    | Supported.                                                                                                                                                                                                                                                 |
| AC-027                                         | Verification report; `::test_overwrite_with_a_user_schema_removes_only_pydelity_s_proposal`; probes 3 and 6                                                                                                                                                                                        | Supported. After an `overwrite` run with `schema` set, removing `schema` proposes when the file was pydelity's (probe 3) and maps when it was the user's undo (probe 6).                                                                                   |
| AC-029, AC-030                                 | Verification report; fingerprints and `_current` inspected                                                                                                                                                                                                                                         | Supported.                                                                                                                                                                                                                                                 |
| AC-031                                         | Verification report; `::test_undoing_the_verifier_s_correction_by_hand_is_mapped_as_the_user_s_edit`, `::test_an_undone_correction_is_kept_and_mapped_after_a_refused_overwrite`, `::test_a_kept_correction_left_as_it_is_is_reused_with_no_request`; `_proposed_schemas` inspected; probes 1 to 8 | Supported. F-001 and F-002 resolved. The undo of the verifier's correction is mapped as `edited`, kept through the document changing and through a failed or `schema`-set `overwrite`. Limitation L4 (setting the file back to an earlier saved proposal). |
| AC-060                                         | Verification report; the three `::test_an_overwrite_stopped_during_its_proposal...` rows; probes 1, 2, 7 and 8                                                                                                                                                                                     | Supported. An `overwrite` that fails, is refused or is interrupted during its proposal leaves no file of pydelity's. A stop during the verifier's review leaves a file the next run takes for pydelity's (probe 8).                                        |
| AC-061                                         | Verification report; `read_schema_file`, `_unusable` inspected                                                                                                                                                                                                                                     | Supported. `_remove_unedited_proposed` leaves a file that does not read cleanly in place.                                                                                                                                                                  |
| AC-033, AC-034, AC-059                         | Verification report; `make_schema`, `_review`, `verify_proposal` inspected                                                                                                                                                                                                                         | Supported.                                                                                                                                                                                                                                                 |
| AC-036, AC-037, AC-039, AC-040, AC-041         | Verification report; `_issues`, `_verifier_issues`, `_ask_schema_model` inspected                                                                                                                                                                                                                  | Supported.                                                                                                                                                                                                                                                 |
| AC-038                                         | Verification report (F1, F2 resolved); `_schema_estimate`, `estimate_schema` inspected                                                                                                                                                                                                             | Supported.                                                                                                                                                                                                                                                 |
| AC-042                                         | Verification report; 482 tests pass                                                                                                                                                                                                                                                                | Supported. The case that asserted F-002's behavior is replaced by cases that assert the undo is kept, and Tester showed they fail on the source before the fix.                                                                                            |
| AC-043                                         | Verification report                                                                                                                                                                                                                                                                                | Permitted later dependency: CI on Python 3.13 and 3.14 with the required checks, on the pull request (Synchronizer reconciles).                                                                                                                            |
| AC-044, AC-045                                 | Verification report (smoke 13 of 13 on macOS; build and `twine check --strict`)                                                                                                                                                                                                                    | AC-045 supported for the 0.5.1-numbered build. AC-044 on Linux and Windows: permitted later dependency, CI's smoke job (Synchronizer).                                                                                                                     |
| AC-046, AC-047                                 | `pyproject.toml` description and keywords                                                                                                                                                                                                                                                          | Permitted later dependency: README (Documenter) and the 0.6.0 release.                                                                                                                                                                                     |
| AC-048, AC-049, AC-050, AC-051, AC-052, AC-053 | Generated pages exist; generator stale check passed for Tester                                                                                                                                                                                                                                     | Permitted later dependency: Documenter.                                                                                                                                                                                                                    |
| AC-054, AC-055, AC-056, AC-057                 | None                                                                                                                                                                                                                                                                                               | Permitted later dependency: the user's real runs.                                                                                                                                                                                                          |

Retired `AC-032` and `AC-035` are history only.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-04 at `9a68c51`,
clean tree before and after:

- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 482 passed, 70
  warnings (the existing `missing_page_files` warnings), exit 0. Matches
  Tester's count.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 58 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `.venv/bin/interrogate scripts src tests`: 100%.
- Reviewer probes, a scratch pytest file run with
  `PYTHONPATH=. .venv/bin/pytest -p tests.conftest -p no:cacheprovider -q -s --rootdir . <scratchpad>/probe_review.py`,
  using the suite's `canned_answers`, `mock_providers` and `pdf_path` fixtures
  and its `_stop_first_proposal`, `_page_changed_later` and `_write_user_schema`
  helpers on `irs_form_1040a_1965_scan.pdf`, no network. All eight passed and
  printed:
  1. Propose, then `overwrite` with the proposer refusing: the file is gone; the
     next run resolves `proposed` and sends one `proposer` request.
  2. A proposal kept failing `keys`, then an `overwrite` interrupted by Ctrl+C
     during its proposal: the file is gone; the next run resolves `proposed`.
  3. Propose, then `overwrite` with `schema` set: the file is gone; the next run
     without `schema` resolves `proposed` and sends one `proposer` request.
  4. Verifier on; its shortened `description` is kept. The user puts the model's
     description back by hand, re-indented. The next run resolves `edited`,
     sends `mapper` and `verifier` requests, and leaves the file's bytes
     unchanged. (Last pass: `proposed`, no request, file overwritten.)
  5. As 4, then page 2 is extracted again with other text. The next run resolves
     `edited`, maps again, and leaves the file unchanged. (Last pass: a new
     proposal replaced it.)
  6. As 4, then `overwrite` with `schema` set: the undo is kept, bytes
     unchanged; the next run without `schema` resolves `edited` and maps it.
     This is the case Tester's AC-031 row rests on the shared check for.
  7. The design's accepted risk: a run with the verifier off, then a run with it
     on whose `_write_proposed` fails once (`OSError`) after the correction was
     saved. The file holds the model's schema; the next run resolves `edited`
     and maps it. After deleting the file, the next run resolves `proposed`,
     sends no request, and writes the kept correction.
  8. The wider window: a run with the verifier off, then a run with it on
     interrupted by Ctrl+C during the verifier's request. The next run resolves
     `proposed`, sends only the `verifier` request, and writes the correction.
- Reused without rerunning: Tester's reference generator stale check,
  `uv build`, `twine check --strict` and the smoke script (13 of 13) on
  `88263f7` with the test file that `9a68c51` committed (`e97bb0dea635be8f`, the
  identity Tester recorded). `9a68c51` changed only that test file and workflow
  records, so their inputs are unchanged.
- Not run: CI on Python 3.14, Linux and Windows (later dependencies).
- Superseded: the last pass's suite (480 passed) and probes 1 to 5 at `d860748`,
  and the probes on `76f5ad6`'s source, replaced by the results above.

## Findings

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
- **Reassessment:** Resolved at `d860748` and still resolved at `9a68c51`.
  `overwrite` removes `schema_proposed.json`, when it is a proposal pydelity
  saved, just before it empties `schema/`, with or without `schema`, and keeps a
  file that does not read cleanly or holds any other schema. `make_schema` calls
  `_remove_unedited_proposed` before `clear_answers`. Probes 1 to 3 propose at
  both commits. F-002's fix narrows which schemas count as pydelity's; probes 1
  to 3 use no verifier, so the kept schema is the model's and the narrowing does
  not reach them.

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
  synchronous writes: `_review` saves the answer file (line 576) and returns,
  and `make_schema` then calls `_write_proposed` with no `await` between them.
  Under `asyncio.run` a first Ctrl+C cancels the task at its next `await`, so
  only a failed second write, a second Ctrl+C or a hard kill reaches that
  window. Neither the design's risks nor its alternatives weighed the user's
  undo.
- **Smallest correction:** The design decides how a `schema_proposed.json` that
  holds a saved proposal's model schema is told apart from the user undoing the
  verifier's correction, so that the undo is kept and mapped as an edit under
  AC-031, including through `overwrite`'s removal. Dropping the model-schema
  rule and naming the narrow stopped-write window under **Risks and Follow-up**
  is the simplest option; the choice is Architect's. Developer then implements
  it, and Tester replaces the test at line 363 and covers the undo.
- **Reassessment:** Resolved at `9a68c51`. Design `b356423f29cb50d2`
  (decision 2) counts only each saved proposal's kept schema as pydelity's, so
  the undo is an edit; **Risks and Follow-up** names the stopped-write window
  and how to recover, and **Alternatives** records the rejected model-schema
  rule. `_proposed_schemas` (`domain_schema.py` `93a4035a9590fd95`, lines
  449-482) now hashes only `answer_file.kept.domain_schema`; `kept` is the
  correction whenever the answer file records it as used, whatever the current
  verifier setting. `resolve_schema_source` and `_remove_unedited_proposed` use
  the same set. Probes 4 and 5 now keep and map the undo; probe 6 keeps it
  through an `overwrite` with `schema` set. Probe 7 confirms the design's
  accepted window behaves as its risk says (mapped as `edited`, said so, and
  deleting the file writes the correction again with no request). Probe 8
  confirms the wide window, a stop during the verifier's request, still counts
  the file as pydelity's, because the answer file is saved again only after the
  review returns. Tester's three cases replace the one that asserted the defect,
  and Tester showed two of them fail on the source before the fix and the third
  fails on a mutant that stops counting kept corrections.

## Questions, Limitations, and Later Dependencies

- L1 (non-material), AC-016: the accepted subset allows `$ref` to `#` and
  `$defs` entries that refer to themselves, and `anyOf` beside `type`.
  Anthropic's native structured output does not accept recursive schemas or that
  `anyOf` placement. It does not block this gate: pydelity sends Anthropic
  prompted output (scope constraint), so no Anthropic request sends a domain
  schema as a native output schema, and sending one is projection's work (scope
  non-goal). Projection's cycle should weigh it beside the design's listed
  OpenAI strict-mode rewrite.
- L2 (non-material), AC-019: the proposer's and mapper's instructions
  (`proposing/prompts.py` `_SECTIONS`) and two docstrings give the example
  pointer `/properties/grades/items`. It names no document type, language or
  writing direction, and no evidence shows it steering a proposal. The user's
  real runs (AC-054) are where a steered property name would show.
- L3 (non-material): `report/html.py` and the reference generator were checked
  through Tester's tests and the stale check, not line by line.
- L4 (non-material), AC-031: a user who sets `schema_proposed.json` back by hand
  to an earlier proposal still saved in `schema/` (one made for other inputs)
  has the file taken for pydelity's and replaced with the proposal for the
  current inputs. The design names this under **Risks and Follow-up** with the
  way around it (copy the earlier proposal to another file and set `schema`). It
  does not block this gate: the file is the same as one pydelity wrote, and it
  cannot be told apart from a run stopped during the verifier's review of a new
  proposal for changed inputs (the window probe 8 stops in, a whole model
  request long), where replacing is right. Telling them apart needs more
  mechanism than this rare case warrants. Documenter should state this limit
  where the docs explain editing `schema_proposed.json`.
- Permitted later dependencies, each under its AC: AC-043 and AC-044 on Linux
  and Windows (CI on the pull request; Synchronizer reconciles); AC-046 and
  AC-048, AC-049, AC-050, AC-051, AC-052 and AC-053 (Documenter); AC-047 (the
  0.6.0 release after sign-off); AC-054, AC-055, AC-056 and AC-057 (the user's
  real runs).
- No blocking user question.

## Progress and Conclusion

- First pass, at `76f5ad6`: input reconstruction, the full inspection, the
  suite, doctests and lint, probes 1 to 3 and the AC-016 documentation check.
  F-001 routed to Architect.
- Second pass, at `d860748`: F-001 resolved; the fix's second change gave F-002,
  routed to Architect.
- This pass, at `9a68c51`: changed inputs reconciled (design, plan, verification
  report, `domain_schema.py`, the test file; scope, context and every other
  project file unchanged, so earlier conclusions stand). F-002 rechecked against
  probes 4 and 5 and resolved; F-001 rechecked against probes 1 to 3; the undo
  through `overwrite` with `schema` set, the accepted stopped-write window and
  the wider verifier window probed (6 to 8). Suite, doctests, lint, `ty` and
  interrogate rerun. `node .standards/bin/check.mjs` passed.
- Gate: passed. Every current AC is supported or a permitted later dependency
  with its owner; F-001 and F-002 are resolved; no material gap, open finding,
  obligation or user question remains. This passes implementation review only;
  documentation, final review and synchronization follow.
- Plain-language summary: the step can move forward. The last problem is fixed:
  when the checking request (the verifier) changes a proposal and the user
  changes it back by hand, pydelity now keeps the user's version and uses it as
  their schema, as the scope promises, including after a "redo everything" run
  that fails or uses another schema. A crash in the tiny gap between two file
  writes can still make pydelity treat its own file as the user's, but it says
  so in the log and report, and deleting the file fixes it with no new request.
  One narrow limit remains: copying an older proposal back into the file by hand
  looks the same as pydelity's own file, so it gets replaced; the docs should
  say to keep such a copy under another name. Not yet checked: CI on Linux,
  Windows and Python 3.14, the docs, and real runs with real models, which come
  later.
