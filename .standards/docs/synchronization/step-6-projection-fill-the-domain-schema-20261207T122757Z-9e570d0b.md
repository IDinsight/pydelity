<!-- STANDARDS
Artifact: SYNCHRONIZATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Synchronization Record

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b`
`Status`: `COMPLETE` `User Style`: `NONE`

## Assessed Inputs

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, project mode `BROWNFIELD`. Entered
  by a `FORWARD` handoff from `REVIEWING_FINAL` (final review pass 4 on
  `3879d62`). Recovery and outstanding obligations inactive, `BlockedOn` `NONE`,
  `BaselineReconciliation` `NONE`, `PendingVerificationCadence` `NONE`.
- Range: `main...HEAD` on `tz6/step6`, merge base `477d215` (`main`'s tip, the
  0.6.0 release plus the package-summary fix). HEAD `65ea295`. Working tree
  clean: no staged, unstaged or untracked files. Since `3879d62`, the commit
  final review assessed, only `final-deliverable.md` and `STATE.md` changed
  (`git diff --stat 3879d62..HEAD`), and
  `git diff --quiet 3879d62 HEAD -- src tests scripts docs pyproject.toml uv.lock justfile .github`
  reports no change.
- Cycle records (git blob at HEAD, first 12 hex digits; each matches the
  identity its consumer recorded):
  - scope
    `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `45b1d59fc25c` (`SCOPE`, this cycle)
  - design
    `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `70548bf48cac` (`ARCHITECTURE`, this cycle)
  - plan
    `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `cc6842e44ad8` (`DEVELOPMENT`, `COMPLETE`, DEV-001 to DEV-029 `DONE`,
    cadence `AFTER_IMPLEMENTATION`, increment `NONE`)
  - verification
    `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `65cc97399134` (`VERIFICATION`, `COMPLETE`, `REVERIFY`, `FULL`, on
    `b06ee86`)
  - implementation review
    `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md`
    `24803688c7f7` (`REVIEW`, kind `IMPLEMENTATION`, `COMPLETE`, pass 8 on
    `817557b`)
  - documentation record
    `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `b869e08e8532` (`DOCUMENTATION`, `COMPLETE`, pass 4)
  - final review
    `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md`
    `e14e0489b481` (`REVIEW`, kind `FINAL_DELIVERABLE`, `COMPLETE`, pass 4 on
    `3879d62`; committed in `65ea295`)
  - context `.standards/CONTEXT.md` `f1ed59cd42a7` (Auditor, recorded at the
    start of this cycle in `e1c73e2`; unchanged since)
- Deliverable identities checked at HEAD against the records that assessed them,
  all equal:
  - Docs (Documenter pass 4 and final review): `guides/projection.md`
    `8c123bf06597`, `guides/domain-schema.md` `0f0dbd81fe99`, `guides/costs.md`
    `2ef88a2b75d4`, `guides/models-and-providers.md` `f388333024c5`,
    `guides/command-line.md` `7c70c7902ca3`, `guides/reruns.md` `9364bfd30c10`,
    `guides/verifiers.md` `fb47ae7e370b`, `guides/configuration.md`
    `5d030a829d45`, `start/first-survey.md` `c7a3c9c588cf`, `faq.md`
    `4e3310308436`, `reference/projection-checks.md` `4de698d6af83`,
    `reference/python-api.md` `65f31d2a353f`, `reference/configuration.md`
    `796fb4eb23bd`, all under `docs/src/content/docs/`;
    `scripts/generate_reference_docs.py` `42a1a995c2a0`.
  - Source: `projecting/places.py` `b022c4cc1c79`, `projecting/merging.py`
    `4d081492b2c5`, `projecting/prompts.py` `c82b0f24fe31`,
    `projecting/projection.py` `4c1b6a44e21f`, `projecting/validators.py`
    `b9159c0aa6e6`, `projecting/schemas.py` `79d1326e8ad9`, `costs/budget.py`
    `a6201d09e128`, `costs/pricing.py` `b64506397fa9`, `proposing/prompts.py`
    `c66dad5e08c4`, `api.py` `4bd04a5f0b99`, `config/schemas.py` `312dcc83d8ff`,
    all under `src/pydelity/`.
  - Tests: `tests/pydelity/projecting/test_projection.py` `3eeaf34a12ff` (K1 and
    W3, the verification report's uncommitted file, committed in `817557b`).
- Source since the verification and implementation-review assessments
  (`git diff b06ee86 HEAD -- src tests scripts pyproject.toml uv.lock justfile .github`):
  `3879d62` changed three docstrings in `src` (`api.py` `aproject`,
  `config/schemas.py` `ProjectionConfig.max_output_tokens`, `places.py`'s module
  docstring), prose only and with no doctest example, plus the generator script;
  `817557b` committed the tests Tester assessed.
- Real-run data, read only, gitignored: the 12 folders under
  `pydelity-output/real-0.6.0f/default/`. No file in them is newer than the
  branch's last commit, and each `run.json` is `completed` with the `run_id` the
  final review lists.
- Dependencies and configuration: `pyproject.toml` and `uv.lock` unchanged since
  the final review's `just test`, `just build` and `just docs-build` runs;
  `pyproject.toml`'s `description` is 269 characters, as DEV-019 and the final
  review record.
- Project references loaded: `NONE`
  (`.standards/project-references/synchronizer/` does not exist). User style:
  `NONE`, none selected (`.standards/user-styles/synchronizer/` does not exist).
- Boundary: the cycle's deliverable is everything in `main...HEAD` outside
  `.standards/`, plus the cycle records. Excluded: run folders under
  `pydelity-output/` (gitignored real-run evidence, read only) and earlier
  cycles' records (none under `.standards/docs/`). This record and the
  `STATE.md` handoff it precedes are this role's own writes and legal
  coordination, not deliverable inputs.

## Completion and Evidence References

Acceptance inventory: the scope defines AC-001 to AC-036, AC-038, AC-041 to
AC-050 and AC-052 to AC-056 (52 current); AC-037, AC-039, AC-040 and AC-051 are
retired and history only. The design's **Acceptance Coverage** names every
current AC, and its **Technical Acceptance Criteria** cover AC-001 to AC-013,
AC-015 to AC-018, AC-024, AC-026, AC-041 to AC-043, AC-047 to AC-050, AC-052,
AC-053 and AC-056. The verification report, implementation review, documentation
record and final review each account for the same 52 IDs under the same
identifiers.

- Behavior and tests, with their technical criteria: AC-001, AC-002, AC-003,
  AC-004, AC-005, AC-006, AC-007, AC-008, AC-009, AC-010, AC-011, AC-012,
  AC-013, AC-014, AC-015, AC-016, AC-017, AC-018, AC-019, AC-020, AC-021,
  AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030,
  AC-033, AC-035, AC-041, AC-042, AC-043, AC-045, AC-047, AC-048, AC-049,
  AC-050, AC-052, AC-053 and AC-056. Evidence: the verification report's
  **Acceptance Evidence** (on `b06ee86`), the implementation review's **Contract
  and Evidence Assessment** (pass 8 on `817557b`) and the final review's table
  (pass 4 on `3879d62`). Applicable to HEAD because `src` changed after
  `b06ee86` only in docstring prose, the tests are the ones assessed, and the
  full suite passes on HEAD (see checks below).
- Implementation review's later dependencies, now resolved by their owners under
  the same IDs:
  - AC-031 (generator and reference pages), AC-032 (guides, README, package
    description), AC-044 (requests too long), AC-054 (domain schema guide):
    documentation record pass 4, **Documentation Work and Evidence** and
    **Checks and Applicability**; final review rows AC-031, AC-032, AC-044 and
    AC-054, with `just lint` leaving the generated pages unchanged and
    `just docs-build` passing on `3879d62`. The doc blobs are unchanged at HEAD.
  - AC-038, AC-046, AC-055 (the user's real runs): final review rows and
    **Questions, Limitations, and Later Dependencies**, the user's acceptance on
    2026-12-10 of the 12 `real-0.6.0f` runs with spend from each `cost.jsonl`.
    Checked here: the folders are unchanged since that review;
    `irs_pub1_arabic`'s survey describes page 0 as two columns read right to
    left, so the run covers AC-038's two-column right-to-left kind; the four
    AC-055 runs' `run.json` set no `advanced.schema.instructions` or
    `advanced.projection.instructions`; the Afrikaans `cost.jsonl` totals $11.37
    over 26 proposer and projector requests, as reported.
- AC-034 (quality gates): final review's `just lint`, `just test`, `just build`
  and `just docs-build` on `3879d62`, all exit 0, coverage badge unchanged;
  Tester's `prek` on `b06ee86`. Applicable because nothing those recipes read
  changed since. CI's Python 3.14 job was not run by any role.
- AC-036 (no process terms): Tester's and implementation review's searches of
  the code changes, and the final review's search of the 281 lines `3879d62`
  added. No deliverable line was added since.
- Earlier findings: every finding in
  `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md`
  (eight, all `RESOLVED` with reassessment on the current runs) and in
  `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md`
  (seven, all `RESOLVED`). No open finding in either report.
- Reconciliation checks run here (repository root, HEAD `65ea295`, clean tree,
  macOS, Python from `.venv`, 2026-12-10, no provider call):
  - `node .standards/bin/check.mjs` on entry: "STANDARDS check passed", exit 0.
    After this record and the move to `AWAITING_USER_SIGNOFF`: passed, exit 0 (a
    first run flagged AC ranges and finding IDs written without their record in
    this record; both fixed).
  - `git rev-parse HEAD:<path>` against every identity listed under **Assessed
    Inputs**: all equal to the recorded values.
  - `git status --porcelain=v1 -uall`: empty.
  - `.venv/bin/pytest --numprocesses auto -q -p no:randomly -p no:cacheprovider tests`:
    exit 0, 550 passed.
  - `.venv/bin/pytest --doctest-modules src -q -p no:randomly -p no:cacheprovider`:
    exit 0, 84 passed, 1 skipped.
  - Read the Arabic, Afrikaans, gpf_reading, gpf_math and Wolof run folders'
    `pdf_survey.json`, `run.json` and `cost.jsonl` for the AC-038 and AC-055
    points above.
- Retained evidence: the final review's gate runs on `3879d62` (no deliverable
  change since), Documenter's checks on the same doc blobs, Tester's and
  implementation Reviewer's results on `b06ee86` and `817557b` (only docstring
  prose and committed tests differ). Superseded: the documentation record's note
  that its changes were uncommitted (they are committed in `3879d62` with the
  recorded blobs) and the implementation review's input identities for
  `places.py` (`bcf5daa723e6`) and the documentation record (`ff31a941ee1d`),
  replaced by the docstring and record changes reconciled above.

## Discrepancies and Dispositions

`NONE`. Every cycle ID, artifact type and kind, active reference, recorded
identity and completion claim agrees with the repository at HEAD.

## Limitations and Remaining Work

- Not run by any role: CI's Python 3.14 job; real providers outside the user's
  12 runs. Neither blocks: CI runs Python 3.14 on the pull request, and the
  scope's acceptance rests on the user's runs on Anthropic plus mocked OpenAI
  tests.
- `just lint`, `just build` and `just docs-build` were not rerun here; their
  inputs are byte-identical to the final review's runs.
- The reviews' recorded limitations stand as accepted non-findings under the
  scope's review rule (for example the Pulaar page-47 lesson, CAPS's one
  `values_differ`, the "1 windows" log line).
- Blocking question: `NONE`.

## Resume and Synchronization Conclusion

- The work can go to user sign-off. The final review, implementation review,
  verification and documentation evidence all apply to the deliverable at HEAD:
  the only change since the final review's assessed commit is that review's own
  report and `STATE.md`, and the only source change since verification is
  docstring prose. Every current AC and technical criterion has current evidence
  from its owner, the earlier later-role dependencies are resolved under the
  same IDs, and no discrepancy, finding, obligation or blocking question is
  open.
- Full Synchronizer gate: passed. Recovery is inactive with an empty stack, so
  no return is required. **Standard Cycle Completion** for `FULL_DELIVERABLE`
  holds: all role gates passed, context valid, `BaselineReconciliation` and
  `PendingVerificationCadence` `NONE`, obligations inactive.
- Inputs rechecked just before this conclusion: HEAD `65ea295`, clean tree,
  identities as listed. On resume or at sign-off, reconcile any change to `src`,
  `tests`, `scripts`, `docs`, `pyproject.toml`, `uv.lock`, the cycle records or
  the 12 run folders since `65ea295`.
- Next: `AWAITING_USER_SIGNOFF`. Readiness is not user acceptance.
