<!-- STANDARDS
Artifact: SYNCHRONIZATION
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Synchronization Record

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`Status`: `COMPLETE` `User Style`: `NONE`

## Assessed Inputs

- Workflow at entry: `SYNCHRONIZING`, `STANDARD`, `FULL_DELIVERABLE`,
  `BROWNFIELD`, after a `RESUME` from `REVIEWING_FINAL` that popped recovery
  frame 1 (the user's rework for issue 25's update and issue 28, opened from
  `SYNCHRONIZING` before any synchronization record existed). Recovery inactive,
  outstanding obligations inactive, `BlockedOn`, `BaselineReconciliation` and
  `PendingVerificationCadence` all `NONE`. `STATE.md` at entry: blob
  `9f1f0916475b`. No synchronization record existed for this cycle, so this is
  the first pass.
- Records, all with provenance for this cycle and the right type and kind (blob
  prefixes at `HEAD` `b8b0658`):
  - Scope
    `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
    `df258a2ff572`: 50 current conditions, `AC-001` to `AC-053` without the
    retired `AC-024`, `AC-025` and `AC-047`.
  - Technical design
    `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
    `f0d4ae79e2d1`.
  - Development plan
    `.standards/docs/development/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
    `2041023b55e6` (`COMPLETE`, `AFTER_IMPLEMENTATION`,
    `Current Increment: NONE`, `DEV-001` to `DEV-026` all `DONE`).
  - Verification report
    `.standards/docs/verification/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
    `2aa4f44467ee` (`REVERIFY`, `COMPLETE`, `Assessment Purpose: FULL`).
  - Implementation review
    `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/implementation.md`
    `fabb538259ac` (`IMPLEMENTATION`, `COMPLETE`).
  - Documentation record
    `.standards/docs/documentation/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
    `035b8f46d35d` (`COMPLETE`).
  - Final review
    `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/final-deliverable.md`
    `ef5761cd4c68` (`FINAL_DELIVERABLE`, `COMPLETE`).
  - Context `.standards/CONTEXT.md` `3fb5c1416883`, unchanged through the cycle.
- Each of those blobs is the one the final review recorded as assessed, apart
  from the final review itself, written in `b8b0658`.
- Comparison range `e36f414..HEAD`, as the other records use it. `e36f414` is
  the last of the user's issue-recording commits before the cycle. Its `src/`,
  `scripts/`, `tests/`, `docs/`, `examples/`, `pyproject.toml`, `uv.lock`,
  `justfile` and `.github/` equal `v0.7.1` (empty diff), so the range covers the
  whole change from release 0.7.1. `main` (`c6cb169`, the merge base) has no
  `.standards/`; `main..e36f414` adds only the STANDARDS installation and
  `artifacts/issues_to_fix.md` entries.
- Deliverable in the range: 100 files outside `.standards/`, under `src/`,
  `tests/`, `scripts/generate_reference_docs.py`, `examples/config.*`, the
  guides and `faq.md`, and the generated reference pages. Also in the range,
  outside the deliverable: `artifacts/issues_to_fix.md` (the user's issue file
  and real-run notes) and `.template.env` (the user's empty `GOOGLE_API_KEY=`
  line, which the implementation review and documentation record checked changes
  no behavior). `pyproject.toml`, `uv.lock`, `justfile` and `.github/` are
  unchanged.
- Since the last deliverable change (`48f732f`), only `.standards/STATE.md` and
  the final review report changed (`b8b0658`). `src/`, `tests/`, `scripts/`,
  `examples/` and the dependency and CI files are unchanged since `48ae3e7`, the
  revision implementation review assessed. The working tree was clean at entry;
  nothing staged, unstaged or untracked.
- Environment for the checks below: macOS (Darwin 27.2, arm64), the repository's
  `.venv` (Python 3.13.9 from the unchanged `uv.lock`).
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent). User style: `NONE`, since none was selected and
  `.standards/user-styles/synchronizer/` is absent.
- Excluded: this record and the coordination update to `STATE.md` written at the
  end of this pass; both are workflow writes, not deliverable inputs.

## Completion and Evidence References

Every current condition and technical criterion is accounted for below by
reference. All of the evidence was produced on content that `HEAD` still holds,
so it applies without rework.

- The IDs below are `VERIFIED` in the verification report's Acceptance Evidence,
  by tests or executed inspection on `9d2c6d4` plus the test change later
  committed unchanged in `48ae3e7` (test file blob `902719fa29a8`, the same at
  `HEAD`). The design's Technical Acceptance Criteria for these IDs are the ones
  those rows check. Implementation review rows for the same IDs are `Supported`
  on `48ae3e7`, and final review rows are `Supported` on `48f732f`. Applicable:
  no source or test file changed after `48ae3e7`.
  - Survey: `AC-001`, `AC-002`, `AC-003`.
  - Stored text, symbols and notation: `AC-004`, `AC-005`, `AC-044`, `AC-050`,
    `AC-051`, `AC-006`, `AC-045`, `AC-007`, `AC-008`, `AC-009`, `AC-010`.
  - Extraction checks and hints: `AC-011`, `AC-012`, `AC-013`, `AC-014`,
    `AC-015`.
  - Captions: `AC-016`, `AC-017`, `AC-018`.
  - Page breaks: `AC-019`, `AC-020`.
  - Domain schema: `AC-021`, `AC-022`, `AC-023`, `AC-046`, `AC-052`, `AC-026`,
    `AC-027`.
  - Projection: `AC-028`, `AC-029`, `AC-030`, `AC-031`, `AC-032`, `AC-033`,
    `AC-034`, `AC-035`, `AC-049`.
  - The retry rule: `AC-038`, `AC-039`, `AC-040`, `AC-041`, `AC-042`.
- `AC-036`: verification report (`just lint` and `just test` exit 0 on the same
  content), implementation review reruns on `48ae3e7`, and final review reruns
  on `48f732f` (suite, doctests, ruff, `ty`, interrogate, reference pages,
  markdownlint, docs build and link check). Applicable: `HEAD` differs from
  `48f732f` only in workflow records.
- `AC-037`, `AC-043`, `AC-048`, `AC-053`: the verification report and the
  implementation review left these as pending dependencies on Documenter. The
  documentation record marks each met (Acceptance conditions), with the guides
  `page-extraction.md` `438bf960ba90` and `domain-schema.md` `774e45922f02`
  changed in Documenter's latest pass and the rest kept from earlier passes. The
  final review checked each against the code and marks the dependency resolved.
  All four dependencies are resolved under the same IDs.
- Design coverage: the design's Acceptance Coverage section accounts for all 50
  current IDs, with `AC-036`, `AC-037`, `AC-043`, `AC-048` and `AC-053` marked
  as having no architectural impact. Every current ID appears in the plan, the
  verification report, both reviews and the documentation record. Mentions of
  the retired `AC-024`, `AC-025` and `AC-047` in those records sit in history
  notes or retired-ID lines only.
- Scope constraints: the final review's grep of added lines since `bcea2ce`, and
  this pass's grep of `git diff e36f414 HEAD -U0 -- src scripts examples`, show
  no change to any `PROMPT_VERSION`, `PROBE_VERSION` or `schema_version` line. A
  grep of added lines under `src`, `scripts`, `examples` and the guides for
  workflow IDs, "STANDARDS", the issues file, "legacy", "deprecat" and "alias"
  finds nothing; "backward" matches only a local variable in a trigram helper.
- Implementation review applicability: assessed `48ae3e7`; every later change is
  to guides or workflow records, which the final review covered. Its two
  findings stay `RESOLVED`, and its only open items were the four Documenter
  dependencies above.
- Final review applicability: assessed `48f732f` with the blobs above and
  records no open finding, dependency or blocking question. Its own commit
  `b8b0658` changed only the report and `STATE.md`.
- Inspections run in this pass, from the repository root on `b8b0658`, clean
  tree:
  - `git rev-parse HEAD:<path>` for every record, the two changed guides, the
    two changed prompt modules and the issues file: blobs as listed above.
  - Grep of `src/pydelity/extracting/prompts.py`: "Write every symbol the image
    shows, with the character the image shows" (line 163), "The prompt keeps the
    symbols printed with it" (line 197), "Ignore drawn lines and rules"
    (line 244) and "A symbol the stored text lacks" (line 258). In
    `src/pydelity/proposing/prompts.py`: "a heading, a title, a label, a table
    cell or a figure's text" (line 520) and the full-width row sentence (lines
    545-546). That sentence is also in `_TABLE_ROWS` in
    `src/pydelity/projecting/prompts.py`.
  - Guide text read: `page-extraction.md` "What you get" (symbols on every page,
    a field's `prompt` keeps its symbols) and `domain-schema.md` (whole-text
    field with the five examples). Both match the prompt text above.
  - `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 585 passed,
    71 warnings, exit 0, the same count as the final review's run. `git status`
    afterward: clean.
  - After writing this record and `STATE.md`:
    `uv run --locked --offline prek exec prettier-markdown -- node scripts/format_markdown.mjs`
    and `prek run markdownlint-cli2 --all-files`, both outside the sandbox,
    which blocks `~/.cache/prek/prek.log`. The formatter changed only whitespace
    in this record and `STATE.md` and left every other file as it was.
    markdownlint: Passed. The first formatter run's STANDARDS check reported
    this record `COMPLETE` without naming each AC, since it gave ranges. The
    record now names every ID, and the check passes (result under Resume and
    Synchronization Conclusion).
- Superseded evidence: none of this cycle's evidence was invalidated after the
  final review. The earlier passes' runs that the records already mark as
  superseded stay history.

## Discrepancies and Dispositions

`NONE`. One observation, checked and not a discrepancy:

- The documentation record says Documenter restored `artifacts/issues_to_fix.md`
  after the Markdown formatter reflowed it, and warns that the commit hook
  reflows the file too. `48f732f` does carry that reflow (`3f116defe864` to
  `fbdc2a884e45`). With line breaks and runs of spaces collapsed, the two
  versions are identical, so only the wrapping changed. The final review
  recorded the reflow. The file is the user's and outside the deliverable, so
  this changes no evidence.

## Limitations and Remaining Work

- Remaining work: `NONE`.
- Not run in this pass: `just lint`, doctests, the docs build and the reference
  page regeneration. The final review ran each of them on `48f732f`, and nothing
  they read has changed since. Not run by any role: the wheel build,
  `scripts/smoke_installed_wheel.py` and Python 3.14, which CI runs. Not
  material, since no packaging, dependency or entry-point file changed in the
  cycle.
- No request to a provider, as the scope requires. Model behavior on real PDFs
  is outside acceptance. The user's own runs for issues 25 and 28 are noted in
  `artifacts/issues_to_fix.md`, including four single-language texts the user
  kept without a whole-text field. Not acceptance evidence.
- The stray `vvvvvvv` at the end of issue 28's "After the fix" note is in the
  user's file, as the documentation record and final review say. Left for the
  user.
- The estimate's guide sizing in `request_sizes` has no test, as Tester and both
  reviews record. Not an acceptance condition.
- Blocking question: `NONE`.

## Resume and Synchronization Conclusion

- The work can go to user sign-off. Every current acceptance condition and
  technical criterion has current evidence from its owner. The Documenter
  dependencies are resolved. Both reviews still apply to the content `HEAD`
  holds, and the records agree on cycle, kinds, paths and completion.
- Full Synchronizer gate: passed. The recovery stack is empty and no return is
  needed. The **Standard Cycle Completion** requirements for `FULL_DELIVERABLE`
  hold: every role's full gate has passed for the current work, context is
  valid, and `BaselineReconciliation`, `PendingVerificationCadence`, `BlockedOn`
  and outstanding obligations are all clear.
- Inputs rechecked just before handoff: `HEAD` still `b8b0658`, and only this
  record and `STATE.md` changed. `node .standards/bin/check.mjs`: "STANDARDS
  check passed.", exit 0.
- Next: `AWAITING_USER_SIGNOFF`. If anything under `src/`, `tests/`, `docs/`,
  `scripts/`, `examples/` or the dependency files changes before sign-off,
  compare it with the blobs above and route the change to its owner.
- Readiness is not acceptance. The user signs off, asks for rework or cancels.
