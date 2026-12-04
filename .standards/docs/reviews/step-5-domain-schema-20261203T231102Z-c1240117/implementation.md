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
  `BROWNFIELD`. Entry for this pass: `Handoff.Kind: FORWARD` from `TESTING`, a
  rerun inside recovery frame 1 (`From` `REVIEWING_FINAL`, `Owner`
  `ARCHITECTING`, `ARCHITECTURE`, final review's
  [F-003](final-deliverable.md#F-003), `ResumeAt` `REVIEWING_FINAL`,
  `RerunThrough` `DOCUMENTING`). This review does not own the frame. No
  outstanding obligations, `BlockedOn: NONE`.
- Contract, by SHA-256 (first 16 hex digits) at `ddccf51`: scope
  `.standards/docs/scope/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`438834fa9c1a54a5`, unchanged since the first pass), design
  `.standards/docs/specs/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`88dae51d5ce76475`, changed at `5e56902`), context `.standards/CONTEXT.md`
  (`448c1eaa06ef8cf9`, unchanged). Current acceptance set: `AC-001` to `AC-031`,
  `AC-033`, `AC-034`, `AC-036` to `AC-061`; `AC-032` and `AC-035` retired.
- Development plan
  `.standards/docs/development/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`b59317cfef4678af`, `COMPLETE`, DEV-001 to DEV-008 `DONE`, cadence
  `AFTER_IMPLEMENTATION`, `Current Increment: NONE`). Verification report
  `.standards/docs/verification/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`4e00bbeb3a1b23a6`, `REVERIFY`, `COMPLETE`, `FULL`, target `NONE`).
  Documentation record `626316379e817c84` and final review report
  `38d0b26421853fcf` read for context only.
- Repository: branch `tz6/step5` at `ddccf51`, clean tree. Baseline `ef8fe81`
  (the STANDARDS install on top of `478c814`, `v0.5.1`, the merge base with
  `main`). Earlier passes assessed `ef8fe81..76f5ad6`, `76f5ad6..d860748` and
  `d860748..9a68c51`. This pass adds `9a68c51..ddccf51`: `5bed8a9` (this
  report), `0893e63` (docs and the `LedgerEntry.agent` docstring in
  `src/pydelity/costs/schemas.py`, now `e0c86eb702060341`, prose only),
  `52bafb4` (final review), `5e56902` (design), `087c63b`
  (`src/pydelity/proposing/domain_schema.py`, now `222680f3e0cd4ef3`, the text
  of `_EDITED_WAYS_ON` only, and the plan) and `ddccf51` (tests:
  `tests/pydelity/proposing/test_domain_schema.py` `849f850eba4297cf`,
  `tests/pydelity/test_api.py` `eb8eafac0c6cf742`, `tests/pydelity/test_cli.py`
  `92193a4dbc06b10d`, and the verification report). Every identity matches the
  plan and verification report. No other file under `src`, `scripts`,
  `examples`, `.github`, `pyproject.toml` or `uv.lock` changed;
  `src/pydelity/pipeline/runner.py` is still `86889d8cb6dfff79`.
- Environment: macOS (Darwin 25.6.0), Python 3.13.9 in `.venv`.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Inspected in depth this pass: the design diff `52bafb4..ddccf51` (decision 2,
  decision 16, **Schema source**, the AC-031 and AC-061 coverage and technical
  criteria, build-order step 4, the new risk and two new alternatives);
  `_EDITED_WAYS_ON`, `_unusable` and `resolve_schema_source` in
  `domain_schema.py`; the runner's pause message for `overwrite` and its
  estimate helpers that read `overwrite`; the `--overwrite` and `--no-pause` CLI
  help; every other source line that mentions `overwrite` with an edit; the five
  new or changed test cases; the plan's DEV-004 entry and the verification
  report's AC-031, AC-061, execution and handoff sections. Everything inspected
  in earlier passes is unchanged and its conclusions stand.
- Not inspected line by line: `report/html.py`,
  `scripts/generate_reference_docs.py` and the generated pages, which Tester's
  tests and the generator's stale check cover; the shared widening in
  `assembling/` beyond the verifier agent; the user docs, which Documenter
  corrects next on this rerun and final review assesses.
- Session: this conversation started as Reviewer and holds no authoring history
  of the artifacts under review. Reviewer model: Claude Opus 5.5; the models
  that wrote the artifacts are not recorded, so whether this one differs is
  unknown.

## Contract and Evidence Assessment

Tester's results are formal evidence; Developer self-checks are not counted;
Reviewer probes are diagnostics (**Checks and Results**).

| Obligation / criterion                         | Assessed evidence                                                                                                                                                                                                                                                                                   | Current disposition                                                                                                                                                                                                                                                                                                                                                             |
| ---------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004                 | Verification report; `_document_steps`, `_schema`, `run_pipeline` start inspected                                                                                                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-005, AC-006                                 | Verification report; `run_schema_step`, `_load_schema_notes` inspected                                                                                                                                                                                                                              | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-007, AC-008, AC-009                         | Verification report; prompts and verifier instructions inspected                                                                                                                                                                                                                                    | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-010, AC-058                                 | Verification report; `evidence_pack`, `run_with_pdf` use inspected                                                                                                                                                                                                                                  | Supported. `keep_page_furniture: true` not run by Tester; the pack walks `units` then `furniture`, so placed furniture appears in the flow, which matches the design.                                                                                                                                                                                                           |
| AC-011, AC-012, AC-013, AC-014, AC-015         | Verification report; every check in `validators.py` inspected                                                                                                                                                                                                                                       | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-016                                         | `ACCEPTED_KEYWORDS`, `check_keywords`; both providers' structured-output pages read on 2026-12-04                                                                                                                                                                                                   | Supported at the keyword level. Limitation L1 (recursion through `$ref`) is for projection's cycle.                                                                                                                                                                                                                                                                             |
| AC-017, AC-018                                 | Verification report; proposer output validator, `_write_proposed`, notes inspected                                                                                                                                                                                                                  | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-019                                         | `grep` of `src/pydelity/proposing/`                                                                                                                                                                                                                                                                 | Supported. Limitation L2 (the example pointer `/properties/grades/items`).                                                                                                                                                                                                                                                                                                      |
| AC-020, AC-021, AC-022                         | Verification report; `check_sections`, `check_paths`, `heading_paths` inspected                                                                                                                                                                                                                     | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-023, AC-024, AC-025, AC-026, AC-028         | Verification report; `resolve_schema_source`, `check_user_schema`, `read_schema_file` inspected                                                                                                                                                                                                     | Supported. A user schema's error has no ways on (`_unusable` with `edited=False`), as before.                                                                                                                                                                                                                                                                                   |
| AC-027                                         | Verification report; `::test_overwrite_with_a_user_schema_removes_only_pydelity_s_proposal`; probes 3 and 6                                                                                                                                                                                         | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-029, AC-030                                 | Verification report; fingerprints and `_current` inspected                                                                                                                                                                                                                                          | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-031                                         | Verification report, including `::test_an_overwrite_with_the_pause_on_keeps_an_edit_for_the_next_run_to_map` and `test_api.py::test_propose_schema_with_overwrite_replaces_a_proposed_schema_that_is_not_json`; `resolve_schema_source` and the runner's `overwrite` pause inspected; probes 1 to 9 | Supported. An edit is replaced only by an `overwrite` run that reaches the step: `pause` off, or `propose_schema` with `overwrite`, which never pauses. An `overwrite` run with `pause` on resolves `proposed` without reading the file, pauses after the survey, and leaves the edit's bytes; the next run maps it. F-001 and F-002 stay resolved. Limitation L4 is unchanged. |
| AC-060                                         | Verification report; the three `::test_an_overwrite_stopped_during_its_proposal...` rows; probes 1, 2, 7 and 8                                                                                                                                                                                      | Supported. `_remove_unedited_proposed` and `clear_answers` run only inside the step, so an `overwrite` run that pauses before it removes nothing.                                                                                                                                                                                                                               |
| AC-061                                         | Verification report: the not-JSON test, `::test_an_overwrite_with_the_pause_on_keeps_a_proposed_schema_that_is_not_json`, the API case and `test_cli.py::test_overwrite_with_no_pause_replaces_a_proposed_schema_that_is_not_json`; `_EDITED_WAYS_ON`, `_unusable` inspected; probe 9               | Supported. The message's last line gives `--overwrite --no-pause`; following it replaces the file on the CLI, in Python and from `propose_schema`; with the pause on the file is left as it is and the next run stops again with no request. The CLI pause message already said `--overwrite --no-pause` redoes every step in one run, so the two messages now agree.           |
| AC-033, AC-034, AC-059                         | Verification report; `make_schema`, `_review`, `verify_proposal` inspected                                                                                                                                                                                                                          | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-036, AC-037, AC-039, AC-040, AC-041         | Verification report; `_issues`, `_verifier_issues`, `_ask_schema_model` inspected                                                                                                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                                                      |
| AC-038                                         | Verification report (F1, F2 resolved); `_schema_estimate`, `estimate_schema` inspected                                                                                                                                                                                                              | Supported. `runner.py` unchanged. Limitation L5 (an `overwrite` branch the pause makes unreachable).                                                                                                                                                                                                                                                                            |
| AC-042                                         | Verification report; 486 tests pass                                                                                                                                                                                                                                                                 | Supported. Tester showed the new cases fail on the source before the fix and on two mutants of rejected or wrong designs.                                                                                                                                                                                                                                                       |
| AC-043                                         | Verification report                                                                                                                                                                                                                                                                                 | Permitted later dependency: CI on Python 3.13 and 3.14 with the required checks, on the pull request (Synchronizer reconciles).                                                                                                                                                                                                                                                 |
| AC-044, AC-045                                 | Verification report (smoke 13 of 13 on macOS; build and `twine check --strict` at `087c63b`)                                                                                                                                                                                                        | AC-045 supported for the 0.5.1-numbered build. AC-044 on Linux and Windows: permitted later dependency, CI's smoke job (Synchronizer).                                                                                                                                                                                                                                          |
| AC-046, AC-047                                 | `pyproject.toml` description and keywords                                                                                                                                                                                                                                                           | Permitted later dependency: README (Documenter) and the 0.6.0 release.                                                                                                                                                                                                                                                                                                          |
| AC-048, AC-049, AC-050, AC-051, AC-052, AC-053 | Generated pages unchanged by the fix (Tester's stale check)                                                                                                                                                                                                                                         | Permitted later dependency: Documenter, who on this rerun corrects the guide and FAQ advice that [F-003](final-deliverable.md#F-003) names; final review then reassesses it.                                                                                                                                                                                                    |
| AC-054, AC-055, AC-056, AC-057                 | None                                                                                                                                                                                                                                                                                                | Permitted later dependency: the user's real runs.                                                                                                                                                                                                                                                                                                                               |

Retired `AC-032` and `AC-035` are history only.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-04 at `ddccf51`,
clean tree before and after:

- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 486 passed, 70
  warnings (the existing `missing_page_files` warnings), exit 0. Matches
  Tester's count.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 58 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `.venv/bin/interrogate scripts src tests`: 100%.
- Probe 9, a scratch pytest file run with
  `PYTHONPATH=. .venv/bin/pytest -p tests.conftest -p no:cacheprovider -q -s --rootdir . <scratchpad>/probe_f003.py`,
  using the suite's `canned_answers`, `mock_providers`, `pdf_path` and `run_cli`
  fixtures on `irs_form_1040a_1965_scan.pdf`, no network; passed. The path a
  user takes on the CLI from final review's R9 (a): after a `--no-pause` run,
  `schema_proposed.json` is broken. A plain run exits 2 with no request, and the
  last line of stderr gives `--overwrite --no-pause`. `-o` with the pause on
  exits 0 after one `surveyor` request, leaves the bytes unchanged, and logs
  "Leave --overwrite off next time ... --overwrite --no-pause redoes every step
  in one run." A plain run again exits 2 with no request.
  `--overwrite --no-pause` exits 0, redoes every step and ends with a `proposer`
  request; the file holds the proposal's schema. The next plain run sends no
  request and resolves `proposed`.
- Reused without rerunning: probes 1 to 8 of the last pass, at `9a68c51`. The
  only source change since is the text of `_EDITED_WAYS_ON` and a docstring, and
  the tests that cover the same sequences pass in the run above, so their
  results still apply. Tester's reference generator stale check, `uv build`,
  `twine check --strict` and the smoke script (13 of 13) at `087c63b`; `ddccf51`
  changed only tests and workflow records, so their inputs are unchanged.
- Not run: CI on Python 3.14, Linux and Windows (later dependencies).
- Superseded: the last pass's suite (482 passed) at `9a68c51`, replaced by the
  results above.

## Findings

No new material findings in this pass. The code and test part of final review's
[F-003](final-deliverable.md#F-003) checks out (AC-031 and AC-061 rows, probe
9). That finding belongs to the final review report, which updates its status
when the frame resumes `REVIEWING_FINAL` after Documenter's correction.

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
- **Reassessment:** Resolved at `d860748` and still resolved at `ddccf51`.
  `overwrite` removes `schema_proposed.json`, when it is a proposal pydelity
  saved, just before it empties `schema/`, with or without `schema`, and keeps a
  file that does not read cleanly or holds any other schema. `make_schema` calls
  `_remove_unedited_proposed` before `clear_answers`. Probes 1 to 3 propose at
  `d860748` and `9a68c51`; the [F-003](final-deliverable.md#F-003) fix changed
  only the error's text, and probe 9 shows an `overwrite` run that pauses before
  the step removes nothing.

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
- **Reassessment:** Resolved at `9a68c51` and still resolved at `ddccf51`.
  Design decision 2 counts only each saved proposal's kept schema as pydelity's,
  so the undo is an edit; **Risks and Follow-up** names the stopped-write window
  and how to recover, and **Alternatives** records the rejected model-schema
  rule. `_proposed_schemas` hashes only `answer_file.kept.domain_schema`; `kept`
  is the correction whenever the answer file records it as used, whatever the
  current verifier setting. `resolve_schema_source` and
  `_remove_unedited_proposed` use the same set. Probes 4 and 5 keep and map the
  undo; probe 6 keeps it through an `overwrite` with `schema` set; probe 7
  confirms the accepted window behaves as the risk says; probe 8 confirms a stop
  during the verifier's request still counts the file as pydelity's. Tester's
  three cases for it pass in this pass's run.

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
  request long), where replacing is right. Documenter states this limit where
  the docs explain editing `schema_proposed.json`.
- L5 (non-material), AC-038: `has_saved_translations` returns `False` when
  `overwrite` is set, and `_schema_estimate` reads it only with `pause` on. With
  `pause` on, an `overwrite` run always pauses after its new survey, so that
  branch is never reached, as Tester notes. It changes no estimate and
  `runner.py` and `translation.py` are unchanged since the passes that supported
  AC-038. `_remove_unedited_proposed`'s return for a missing file is likewise
  run by no test; it is a two-line guard with no other path.
- L6 (non-material), AC-061: the error is shared by the CLI and Python. From
  `propose_schema`, which never pauses, "the pause off" has no effect and
  `overwrite=True` alone replaces the file (Tester's API case). The advice still
  works when followed. The Python guide is where Documenter can say so.
- Permitted later dependencies, each under its AC: AC-043 and AC-044 on Linux
  and Windows (CI on the pull request; Synchronizer reconciles); AC-046 and
  AC-048, AC-049, AC-050, AC-051, AC-052 and AC-053 (Documenter, on this rerun);
  AC-047 (the 0.6.0 release after sign-off); AC-054, AC-055, AC-056 and AC-057
  (the user's real runs).
- No blocking user question.

## Progress and Conclusion

- First pass, at `76f5ad6`: input reconstruction, the full inspection, the
  suite, doctests and lint, probes 1 to 3 and the AC-016 documentation check.
  F-001 routed to Architect.
- Second pass, at `d860748`: F-001 resolved; the fix's second change gave F-002,
  routed to Architect.
- Third pass, at `9a68c51`: F-002 resolved; probes 4 to 8; gate passed.
- This pass, at `ddccf51`, a rerun for final review's
  [F-003](final-deliverable.md#F-003): changed inputs reconciled (design, plan,
  verification report, one string in `domain_schema.py`, a docstring in
  `costs/schemas.py`, three test files; scope, context, `runner.py` and every
  other project file unchanged, so earlier conclusions stand). The new AC-031
  and AC-061 criteria checked against the code, Tester's five cases and probe 9.
  Suite, doctests, lint, `ty` and interrogate rerun.
  `node .standards/bin/check.mjs` passed.
- Gate: passed. Every current AC is supported or a permitted later dependency
  with its owner; F-001 and F-002 stay resolved; no new finding, material gap,
  obligation or user question remains. This passes implementation review only.
  Recovery frame 1 continues to `DOCUMENTING` (its `RerunThrough`), where
  Documenter corrects the guide and FAQ advice, then returns to final review,
  which closes [F-003](final-deliverable.md#F-003).
- Plain-language summary: the fix works. When an edited `schema_proposed.json`
  is broken, the error now tells the user to rerun with
  `--overwrite --no-pause`, and doing so replaces the file. A rerun with only
  `--overwrite` still stops after the survey and leaves the file alone, which is
  the intended behavior and is now tested. The docs still give the old advice;
  Documenter fixes them next. Not yet checked: CI on Linux, Windows and Python
  3.14, and real runs with real models, which come later.
