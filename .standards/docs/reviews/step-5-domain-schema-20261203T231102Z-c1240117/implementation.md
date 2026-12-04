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
  `BROWNFIELD`. Entry for this pass: `Handoff.Kind: RESUME` from `TESTING`,
  which closed recovery frame 1 (F-001); recovery inactive, no outstanding
  obligations, `BlockedOn: NONE`.
- Contract, by SHA-256 (first 16 hex digits) at `d860748`: scope
  `.standards/docs/scope/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`438834fa9c1a54a5`, unchanged since the first pass), design
  `.standards/docs/specs/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`a481846a49ec1f33`, changed at `6bfdc0d`), context `.standards/CONTEXT.md`
  (`448c1eaa06ef8cf9`, unchanged). Current acceptance set: `AC-001` to `AC-031`,
  `AC-033`, `AC-034`, `AC-036` to `AC-061`; `AC-032` and `AC-035` retired.
- Development plan
  `.standards/docs/development/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`12eee78fbcfb89b5`, `COMPLETE`, DEV-001 to DEV-008 `DONE`, cadence
  `AFTER_IMPLEMENTATION`). Verification report
  `.standards/docs/verification/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`569f14c150f2e1a6`, `REVERIFY`, `COMPLETE`, `FULL`, target `NONE`).
- Repository: branch `tz6/step5` at `d860748`, clean tree. Baseline `ef8fe81`
  (the STANDARDS install on top of `478c814`, `v0.5.1`, the merge base with
  `main`). The first pass assessed `ef8fe81..76f5ad6`. This pass adds
  `76f5ad6..d860748`: `7fb58aa` (this report), `6bfdc0d` (design), `10903cd`
  (`src/pydelity/proposing/domain_schema.py`, now `817b3d3f6495d3e2`, and the
  plan) and `d860748` (`tests/pydelity/proposing/test_domain_schema.py`, now
  `168750e1b9e1905d`, and the verification report and `STATE.md`). Both project
  files match the identities the verification report records. No other project
  file changed; `src/pydelity/pipeline/runner.py` is still `86889d8cb6dfff79`.
- Environment: macOS (Darwin 25.6.0), Python 3.13.9 in `.venv`.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Inspected in depth this pass: the design's decisions 2 and 14, the **Data and
  Control Flow** step, the `schema_proposed.json` file section, **Risks and
  Follow-up**, **Alternatives** and the technical criteria for AC-027, AC-031
  and AC-060; in `domain_schema.py`, `_proposed_schemas`,
  `_remove_unedited_proposed`, `_review`, `_current`, `make_schema`,
  `plan_schema` and `resolve_schema_source`; `read_schema_file`, `clear_answers`
  and `load_answers`; the seven new test cases and `_stop_first_proposal`.
  Everything inspected in the first pass, listed in its table below, is
  unchanged and its conclusions stand.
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

| Obligation / criterion                 | Assessed evidence                                                                                        | Current disposition                                                                                                                                                                                    |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| AC-001, AC-002, AC-003, AC-004         | Verification report; `_document_steps`, `_schema`, `run_pipeline` start inspected                        | Supported.                                                                                                                                                                                             |
| AC-005, AC-006                         | Verification report; `run_schema_step`, `_load_schema_notes` inspected                                   | Supported.                                                                                                                                                                                             |
| AC-007, AC-008, AC-009                 | Verification report; prompts and verifier instructions inspected                                         | Supported.                                                                                                                                                                                             |
| AC-010, AC-058                         | Verification report; `evidence_pack`, `run_with_pdf` use inspected                                       | Supported. `keep_page_furniture: true` not run by Tester; the pack walks `units` then `furniture`, so placed furniture appears in the flow, which matches the design.                                  |
| AC-011, AC-012, AC-013, AC-014, AC-015 | Verification report; every check in `validators.py` inspected                                            | Supported.                                                                                                                                                                                             |
| AC-016                                 | `ACCEPTED_KEYWORDS`, `check_keywords`; both providers' structured-output pages read on 2026-12-04        | Supported at the keyword level. Limitation L1 (recursion through `$ref`) is for projection's cycle.                                                                                                    |
| AC-017, AC-018                         | Verification report; proposer output validator, `_write_proposed`, notes inspected                       | Supported.                                                                                                                                                                                             |
| AC-019                                 | `grep` of `src/pydelity/proposing/`                                                                      | Supported. Limitation L2 (the example pointer `/properties/grades/items`).                                                                                                                             |
| AC-020, AC-021, AC-022                 | Verification report; `check_sections`, `check_paths`, `heading_paths` inspected                          | Supported.                                                                                                                                                                                             |
| AC-023, AC-024, AC-025, AC-026, AC-028 | Verification report; `resolve_schema_source`, `check_user_schema`, `read_schema_file` inspected          | Supported.                                                                                                                                                                                             |
| AC-027                                 | Verification report; `::test_overwrite_with_a_user_schema_removes_only_pydelity_s_proposal`; probe 3     | Supported. F-001 resolved: after an `overwrite` run with `schema` set, removing `schema` proposes.                                                                                                     |
| AC-029, AC-030                         | Verification report; fingerprints and `_current` inspected                                               | Supported.                                                                                                                                                                                             |
| AC-031                                 | Verification report; `_proposed_schemas`, `_remove_unedited_proposed` inspected; probes 1 to 5           | F-001 resolved. Finding F-002: a user who undoes the verifier's correction by hand has the undo replaced with the correction, silently, and the edit is never mapped.                                  |
| AC-060                                 | Verification report; the three `::test_an_overwrite_stopped_during_its_proposal...` rows; probes 1 and 2 | Supported. F-001 resolved: an `overwrite` that fails, is refused or is interrupted during its proposal leaves no file of pydelity's, and the next run proposes.                                        |
| AC-061                                 | Verification report; `read_schema_file`, `_unusable` inspected                                           | Supported. `_remove_unedited_proposed` leaves a file that does not read cleanly in place.                                                                                                              |
| AC-033, AC-034, AC-059                 | Verification report; `make_schema`, `_review`, `verify_proposal` inspected                               | Supported.                                                                                                                                                                                             |
| AC-036, AC-037, AC-039, AC-040, AC-041 | Verification report; `_issues`, `_verifier_issues`, `_ask_schema_model` inspected                        | Supported.                                                                                                                                                                                             |
| AC-038                                 | Verification report (F1, F2 resolved); `_schema_estimate`, `estimate_schema` inspected                   | Supported.                                                                                                                                                                                             |
| AC-042                                 | Verification report; 480 tests pass                                                                      | Supported for the behavior tested. F-001's sequences are now covered. `::test_a_proposed_file_holding_the_model_s_schema_counts_as_pydelity_s` asserts the behavior F-002 reports and changes with it. |
| AC-043                                 | Verification report                                                                                      | Permitted later dependency: CI on Python 3.13 and 3.14 with the required checks, on the pull request (Synchronizer reconciles).                                                                        |
| AC-044, AC-045                         | Verification report (smoke 13 of 13 on macOS; build and `twine check --strict`)                          | AC-045 supported for the 0.5.1-numbered build. AC-044 on Linux and Windows: permitted later dependency, CI's smoke job (Synchronizer).                                                                 |
| AC-046, AC-047                         | `pyproject.toml` description and keywords                                                                | Permitted later dependency: README (Documenter) and the 0.6.0 release.                                                                                                                                 |
| AC-048 to AC-053                       | Generated pages exist; generator stale check passed for Tester                                           | Permitted later dependency: Documenter.                                                                                                                                                                |
| AC-054 to AC-057                       | None                                                                                                     | Permitted later dependency: the user's real runs.                                                                                                                                                      |

Retired `AC-032` and `AC-035` are history only.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-04 at `d860748`,
clean tree before and after:

- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 480 passed, 70
  warnings (the existing `missing_page_files` warnings), exit 0. Matches
  Tester's count.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 58 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `.venv/bin/interrogate scripts src tests`: 100%.
- Reviewer probes, a scratch pytest file run with
  `PYTHONPATH=. .venv/bin/pytest -p tests.conftest -p no:cacheprovider -q -s --rootdir . <scratchpad>/probe_review.py`,
  using the suite's `canned_answers`, `mock_providers` and `pdf_path` fixtures
  and its `_stop_first_proposal` and `_page_changed_later` helpers on
  `irs_form_1040a_1965_scan.pdf`, no network. All five passed and printed:
  1. Propose, then `overwrite` with the proposer refusing (`SchemaError`):
     `schema_proposed.json` is gone; the next run resolves `proposed` and sends
     one `proposer` request. (First pass: `edited`, one `mapper` request.)
  2. A proposal kept failing `keys` (its `x-key` removed on every attempt), then
     an `overwrite` interrupted by Ctrl+C during its proposal: the file is gone;
     the next run resolves `proposed` and sends `proposer` requests. (First
     pass: `ConfigError` asking the user to fix "your" edit.)
  3. Propose, then `overwrite` with `schema` set: source `user` and the file is
     gone; the next run without `schema` resolves `proposed` and sends one
     `proposer` request. (First pass: `edited`, one `mapper` request.)
  4. Verifier on (`advanced.schema.verify: true`); the verifier shortens the
     proposal's `description` and its correction is kept, so
     `schema_proposed.json` holds the correction. The user puts the model's
     description back by hand (re-indented, so the bytes differ from anything
     pydelity wrote). The next run resolves `proposed`, sends no request, and
     writes the correction over the user's file.
  5. As 4, then page 2 is extracted again with other text
     (`_page_changed_later`, `out/pages/0001.json` deleted). The next run
     resolves `proposed` and sends `proposer` and `verifier` requests; a new
     proposal replaces the user's file.
- Probes 4 and 5 against the source before the fix: `git archive 76f5ad6 src`
  into the scratchpad, run with that `src` first on `PYTHONPATH` (confirmed by
  `pydelity.__file__`) and the current tests. Probe 4 resolved `edited`, sent
  `mapper` and `verifier` requests and left the user's file unchanged; probe 5
  resolved `edited`, mapped again after the document changed, and left the file
  unchanged. The change in `10903cd` causes F-002.
- Reused without rerunning: Tester's reference generator stale check,
  `uv build`, `twine check --strict` and the smoke script (13 of 13) on
  `10903cd` with the test file `d860748` committed. `d860748` changed only that
  test file and workflow records, so their inputs are unchanged.
- Not run: CI on Python 3.14, Linux and Windows (later dependencies).
- Superseded: the first pass's suite (473 passed) and probes 1 to 3 at
  `76f5ad6`, replaced by the results above.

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
- **Reassessment:** Resolved at `d860748`. Design `a481846a49ec1f33` (decisions
  2 and 14) has `overwrite` remove `schema_proposed.json`, when it is a proposal
  pydelity saved, just before it empties `schema/`, with or without `schema`,
  and keep a file that does not read cleanly or holds any other schema.
  `make_schema` calls `_remove_unedited_proposed` before `clear_answers`
  (`domain_schema.py` `817b3d3f6495d3e2`, lines 1023-1028), and
  `_remove_unedited_proposed` (lines 485-507) uses the same comparison as source
  resolution and leaves an unreadable file alone. A run stopped before the step
  removes and empties nothing; one stopped between the two leaves no file and
  `schema/` whole, which the next run proposes from. Probes 1 to 3 now propose
  (**Checks and Results**). Tester's new cases cover (a) as a refusal, a
  provider error and Ctrl+C, (b) for pydelity's file and for an edit, and an
  edit kept and mapped after a refused `overwrite`, its bytes and modification
  time unchanged. The second change in the same commits, counting a saved
  proposal's model schema as pydelity's, is not part of this correction and is
  F-002.

### F-002 — Undoing the verifier's correction by hand is not kept as the user's edit

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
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
- **Evidence:** probes 4 and 5 at `d860748` reproduce it; the same probes on the
  source of `76f5ad6` keep the file and map it as `edited`, so the regression
  comes from `10903cd`. The test at line 363 writes the model's schema into the
  file by hand, which is the user's undo, and asserts it is replaced. The case
  decision 2 adds this rule for, "a run stopped after the verifier's correction
  was saved but before the file was written again", needs the verifier turned on
  after a run without it and then a stop between two synchronous writes:
  `_review` saves the answer file (line 576) and returns, and `make_schema` then
  calls `_write_proposed` with no `await` between them. Under `asyncio.run` a
  first Ctrl+C cancels the task at its next `await`, so only a failed second
  write, a second Ctrl+C or a hard kill reaches that window. Neither the
  design's risks nor its alternatives weigh the user's undo.
- **Smallest correction:** The design decides how a `schema_proposed.json` that
  holds a saved proposal's model schema is told apart from the user undoing the
  verifier's correction, so that the undo is kept and mapped as an edit under
  AC-031, including through `overwrite`'s removal. Dropping the model-schema
  rule and naming the narrow stopped-write window under **Risks and Follow-up**
  is the simplest option; the choice is Architect's. Developer then implements
  it, and Tester replaces the test at line 363 and covers the undo.
- **Reassessment:** Open.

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
- Permitted later dependencies, each under its AC: AC-043 and AC-044 on Linux
  and Windows (CI on the pull request; Synchronizer reconciles); AC-046 and
  AC-048 to AC-053 (Documenter); AC-047 (the 0.6.0 release after sign-off);
  AC-054 to AC-057 (the user's real runs).
- No blocking user question.

## Progress and Conclusion

- First pass, at `76f5ad6`: input reconstruction, the inspection listed above,
  the suite, doctests and lint, probes 1 to 3 and the AC-016 documentation
  check. F-001 routed to Architect as recovery frame 1.
- This pass, at `d860748`: changed inputs reconciled (design, plan, verification
  report, `domain_schema.py`, the test file; scope, context and every other
  project file unchanged, so the first pass's other conclusions stand). F-001
  rechecked against its original cases and resolved. The fix's second change was
  checked for regressions, giving F-002. Suite, doctests, lint, `ty` and
  interrogate rerun.
- Gate: not passed. F-002 is open and routed to Architect (`FAILURE`,
  `ARCHITECTURE`), with a new recovery frame 1 resuming at
  `REVIEWING_IMPLEMENTATION`.
- Next action on resume: reconcile the changed design, plan, source and tests
  against the identities above; recheck F-002 against probes 4 and 5, F-001
  against probes 1 to 3, and the edit cases of AC-031 and AC-061; rerun the
  suite, doctests and lint; then apply the gate again.
- Plain-language summary: the step cannot move forward yet. The first problem is
  fixed: a "redo everything" run that fails, or runs with the user's own schema,
  no longer makes pydelity mistake its own `schema_proposed.json` for the user's
  edit. But the same fix added a rule that causes a new problem. When the
  checking request (the verifier) changes a proposal and the user changes it
  back by hand, pydelity now treats the file as its own and quietly puts the
  verifier's change back on every run, without a word. Before the fix, pydelity
  kept the user's version, as the scope promises. The rule was added for a crash
  in a very small window between two file writes. The Architect decides how to
  handle both, then the Developer and Tester follow.
