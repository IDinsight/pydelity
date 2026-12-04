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
  `BROWNFIELD`. Entry: `Handoff.Kind: FORWARD` from `TESTING`, recovery
  inactive, no outstanding obligations, `BlockedOn: NONE`.
- Contract, by SHA-256 (first 16 hex digits) at `76f5ad6`: scope
  `.standards/docs/scope/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`438834fa9c1a54a5`), design
  `.standards/docs/specs/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`cebfbb2d91a9e42b`), context `.standards/CONTEXT.md` (`448c1eaa06ef8cf9`).
  Current acceptance set: `AC-001` to `AC-031`, `AC-033`, `AC-034`, `AC-036` to
  `AC-061`; `AC-032` and `AC-035` retired.
- Development plan
  `.standards/docs/development/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`e08b7549ed12e236`, `COMPLETE`, DEV-001 to DEV-008 `DONE`, cadence
  `AFTER_IMPLEMENTATION`). Verification report
  `.standards/docs/verification/step-5-domain-schema-20261203T231102Z-c1240117.md`
  (`40df65f8f0a8d322`, `COMPLETE`, `FULL`, target `NONE`).
- Repository: branch `tz6/step5` at `76f5ad6`, clean tree. Baseline `ef8fe81`
  (the STANDARDS install on top of `478c814`, `v0.5.1`, the merge base with
  `main`); `ef8fe81` changes only STANDARDS files. Range `ef8fe81..76f5ad6`: 68
  project files outside `.standards/`, 9,584 insertions and 743 deletions, in
  `src/`, `tests/`, `scripts/`, `examples/`, `docs/src/content/docs/reference/`
  and `pyproject.toml`. `src/pydelity/pipeline/runner.py` (`86889d8c…0e93`),
  `src/pydelity/translating/translation.py` (`76650091…6256`) and
  `tests/pydelity/translating/test_translation.py` (`00ba9d9f…51b0`) match the
  identities the verification report records; `76f5ad6` added only that test
  file and workflow records to `4fb9719`.
  `src/pydelity/proposing/domain_schema.py` is `f5f1cac0cb3920ae`.
- Environment: macOS (Darwin 25.6.0), Python 3.13.9 in `.venv`.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Inspected in depth: `proposing/domain_schema.py` (whole),
  `proposing/validators.py` (whole), `proposing/agents.py` and
  `proposing/llm.py` (the proposer's output validator and the verifiers),
  `proposing/prompts.py` (instructions and the evidence pack),
  `pipeline/runner.py` (`_document_steps`, `_schema`, `_ask_schema_model`,
  `_schema_ahead`, `_schema_before_document`, `_schema_estimate`,
  `_planned_schema_estimate`, `_load_schema_notes`, the start of `run_estimate`,
  `run_schema_step`), `costs/budget.py` (`estimate_schema`), the CLI's new
  options, and the test harness of
  `tests/pydelity/proposing/test_domain_schema.py`. Read for consistency only:
  report, generated reference pages, smoke script, example configs.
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

| Obligation / criterion                 | Assessed evidence                                                                                 | Current disposition                                                                                                                                                                |
| -------------------------------------- | ------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004         | Verification report; `_document_steps`, `_schema`, `run_pipeline` start inspected                 | Supported.                                                                                                                                                                         |
| AC-005, AC-006                         | Verification report; `run_schema_step`, `_load_schema_notes` inspected                            | Supported.                                                                                                                                                                         |
| AC-007, AC-008, AC-009                 | Verification report; prompts and verifier instructions inspected                                  | Supported.                                                                                                                                                                         |
| AC-010, AC-058                         | Verification report; `evidence_pack`, `run_with_pdf` use inspected                                | Supported. `keep_page_furniture: true` not run by Tester; the pack walks `units` then `furniture`, so placed furniture appears in the flow, which matches the design.              |
| AC-011, AC-012, AC-013, AC-014, AC-015 | Verification report; every check in `validators.py` inspected                                     | Supported.                                                                                                                                                                         |
| AC-016                                 | `ACCEPTED_KEYWORDS`, `check_keywords`; both providers' structured-output pages read on 2026-12-04 | Supported at the keyword level. Limitation L1 (recursion through `$ref`) is for projection's cycle.                                                                                |
| AC-017, AC-018                         | Verification report; proposer output validator, `_write_proposed`, notes inspected                | Supported.                                                                                                                                                                         |
| AC-019                                 | `grep` of `src/pydelity/proposing/`                                                               | Supported. Limitation L2 (the example pointer `/properties/grades/items`).                                                                                                         |
| AC-020, AC-021, AC-022                 | Verification report; `check_sections`, `check_paths`, `heading_paths` inspected                   | Supported.                                                                                                                                                                         |
| AC-023, AC-024, AC-025, AC-026, AC-028 | Verification report; `resolve_schema_source`, `check_user_schema`, `read_schema_file` inspected   | Supported.                                                                                                                                                                         |
| AC-027                                 | Verification report; Reviewer probe 3                                                             | Finding F-001: after an `overwrite` run with `schema` set, removing `schema` maps pydelity's earlier proposal as the user's edit instead of proposing.                             |
| AC-029, AC-030                         | Verification report; fingerprints and `_current` inspected                                        | Supported.                                                                                                                                                                         |
| AC-031                                 | Verification report; Reviewer probes 1 to 3                                                       | Finding F-001: an unedited proposal counts as edited after an `overwrite` that empties `schema/` without replacing `schema_proposed.json`, so it is kept and never proposed again. |
| AC-060                                 | Verification report; atomic writes inspected; Reviewer probes 1 and 2                             | Partly supported: no partly written file. Finding F-001: an interrupted or failed `overwrite` leaves a state the next run misreads as an edit.                                     |
| AC-061                                 | Verification report; `read_schema_file`, `_unusable` inspected                                    | Supported.                                                                                                                                                                         |
| AC-033, AC-034, AC-059                 | Verification report; `make_schema`, `_review`, `verify_proposal` inspected                        | Supported.                                                                                                                                                                         |
| AC-036, AC-037, AC-039, AC-040, AC-041 | Verification report; `_issues`, `_verifier_issues`, `_ask_schema_model` inspected                 | Supported.                                                                                                                                                                         |
| AC-038                                 | Verification report (F1, F2 resolved); `_schema_estimate`, `estimate_schema` inspected            | Supported.                                                                                                                                                                         |
| AC-042                                 | Verification report; 473 tests pass                                                               | Supported for the behavior tested. No test covers F-001's sequences; Tester adds them on the rerun.                                                                                |
| AC-043                                 | Verification report                                                                               | Permitted later dependency: CI on Python 3.13 and 3.14 with the required checks, on the pull request (Synchronizer reconciles).                                                    |
| AC-044, AC-045                         | Verification report (smoke 13 of 13 on macOS; build and `twine check --strict`)                   | AC-045 supported for the 0.5.1-numbered build. AC-044 on Linux and Windows: permitted later dependency, CI's smoke job (Synchronizer).                                             |
| AC-046, AC-047                         | `pyproject.toml` description and keywords                                                         | Permitted later dependency: README (Documenter) and the 0.6.0 release.                                                                                                             |
| AC-048 to AC-053                       | Generated pages exist; generator stale check passed for Tester                                    | Permitted later dependency: Documenter.                                                                                                                                            |
| AC-054 to AC-057                       | None                                                                                              | Permitted later dependency: the user's real runs.                                                                                                                                  |

Retired `AC-032` and `AC-035` are history only.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-04 at `76f5ad6`,
clean tree:

- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 473 passed, 70
  warnings (the existing `missing_page_files` warnings), exit 0. Matches
  Tester's result.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 58 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `.venv/bin/interrogate scripts src tests`: 100%.
- Reviewer probes, a scratch pytest file run with
  `PYTHONPATH=. .venv/bin/pytest -p tests.conftest -p no:cacheprovider -q -s --rootdir . <scratchpad>/probe_review.py`,
  using the suite's `canned_answers`, `mock_providers` and `pdf_path` fixtures
  on `irs_form_1040a_1965_scan.pdf`, no network. Each passed and printed:
  1. `run(pause=False)` proposes (source `proposed`). Then
     `run(overwrite=True, pause=False)` with the proposer answering `REFUSAL`
     raises `SchemaError`; `schema/` is empty and `schema_proposed.json` is
     unchanged. The next `run(pause=False)` resolves the source as `edited` and
     sends one `mapper` request.
  2. As 1, but the first proposal is kept failing `keys` (its `x-key`s removed,
     every attempt). After the failed `overwrite`, the next run raises
     `ConfigError` "The domain schema in …/schema_proposed.json cannot be used:
     … pydelity keeps an edited schema_proposed.json as your schema and never
     replaces it…", with no model request.
  3. `run(pause=False)` proposes;
     `run(overwrite=True, pause=False, schema="my.json")` succeeds with source
     `user`; the next `run(pause=False)` without `schema` resolves `edited` and
     sends one `mapper` request.
- Provider documentation for AC-016 (Tester's observation), read through a
  fetching agent: Anthropic's structured-outputs page (JSON Schema limitations)
  and OpenAI's (Supported schemas). Both accept `type`, `properties`,
  `required`, `additionalProperties: false`, `items`, `enum`, `anyOf`, `$ref` to
  `$defs` and root `$defs`. Anthropic lists recursive schemas as unsupported,
  and `anyOf` beside `type` or `properties` in one object; OpenAI accepts
  recursion with `#`. The Anthropic section reached the agent as a summary, not
  verbatim text.
- Reused without rerunning: Tester's reference generator stale check,
  `uv build`, `twine check --strict` and the smoke script on `4fb9719`.
  `76f5ad6` changed only a test file and workflow records, so their inputs are
  unchanged.
- Not run: CI on Python 3.14, Linux and Windows (later dependencies).

## Findings

### F-001 — An `overwrite` that empties `schema/` makes pydelity's own proposal count as the user's edit

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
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
- **Evidence:** Reviewer probes 1 to 3 (**Checks and Results**) reproduce each
  case against the stand-in. The design's risks name deleting `schema/` by hand
  but not `overwrite` doing it. No test covers these sequences.
- **Smallest correction:** The design decides how `overwrite` and edit detection
  work together, so that neither a failed or interrupted `overwrite` nor an
  `overwrite` with `schema` set leaves pydelity's own `schema_proposed.json`
  counted as the user's edit, while a real edit is still kept as decision 2 and
  AC-031 require. Developer then implements it and Tester covers cases (a) and
  (b).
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

- Done: input reconstruction, the inspection listed above, the full suite,
  doctests and lint, three probes, and the AC-016 documentation check.
- Gate: not passed. F-001 is open and routed to Architect (`FAILURE`,
  `ARCHITECTURE`), with recovery frame 1 resuming at `REVIEWING_IMPLEMENTATION`.
- Next action on resume: reconcile the changed design, plan, source and tests
  against the identities above; recheck F-001 against probes 1 to 3 and the edit
  cases of AC-031 and AC-061; rerun the suite, doctests and lint; then apply the
  gate again.
- Plain-language summary: the step cannot move forward yet. Everything else
  checked holds up, but one sequence breaks a promise the scope makes. When a
  run with the "redo everything" setting fails partway through the schema, or
  runs with the user's own schema, pydelity forgets that it wrote
  `schema_proposed.json` itself. The next run then treats that file as the
  user's edit: it pays to map the old schema, keeps it forever, and may even
  stop the run asking the user to fix a file they never touched. The design
  decides how this should work, so the Architect fixes the design first, then
  the Developer and Tester follow.
