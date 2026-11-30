<!-- STANDARDS
Artifact: SYNCHRONIZATION
Cycle: build-step-3-page-break-verification-of-20261122T170208Z-00fe2896
-->

# Synchronization Record

`Cycle`: `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`
`Status`: `IN_PROGRESS` `User Style`: `NONE`

## Assessed Inputs

- Workflow context: `STANDARD`, `FULL_DELIVERABLE`, project mode `BROWNFIELD`.
  The cycle entered `SYNCHRONIZING` on 2026-11-29 by `RESUME` from
  `REVIEWING_FINAL`, which popped recovery frame 1. Recovery and outstanding
  obligations were inactive, and `BaselineReconciliation`, `BlockedOn` and
  `PendingVerificationCadence` were `NONE`. No synchronization record existed
  before this one: the fourth rework interrupted the first synchronization
  before it wrote one (`git log --all -- .standards/docs/synchronization` is
  empty).
- Baseline: `main...HEAD`, merge base `7dc2cba` (0.2.0 as merged, the baseline
  the request names). HEAD `992865f`, clean tree, equal to
  `origin/tz6/pipeline-step-3`. `63272a8..992865f` changes only
  `final-deliverable.md` and `STATE.md`, so the content the final review's sixth
  pass assessed at `63272a8` is the current deliverable. No staged, unstaged,
  untracked, moved or deleted file.
- Records, first 16 hex digits of SHA-256, each equal to the final review's
  sixth-pass list:
  - scope `.standards/docs/scope/<cycle>.md` `83f6b2494421460e`
  - design `.standards/docs/specs/<cycle>.md` `bcaef8618a72118a`
  - plan `.standards/docs/development/<cycle>.md` `47aa02e052e7c726`
    (`COMPLETE`, DEV-001 to DEV-022 `DONE`)
  - context `.standards/CONTEXT.md` `0e940ffe605aecff`
  - verification `.standards/docs/verification/<cycle>.md` `56ac42dcaf03ed31`
    (`REVERIFY`, `COMPLETE`)
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `f24f7d0b1d35272c` (`IMPLEMENTATION`, `COMPLETE`)
  - documentation record `.standards/docs/documentation/<cycle>.md`
    `8268e004d0acedcc` (`COMPLETE`)
  - final review `.standards/docs/reviews/<cycle>/final-deliverable.md`
    `b77b382d9f34d42c` (`FINAL_DELIVERABLE`, `COMPLETE`, as committed in
    `992865f`)
  - Every record's provenance block and visible `Cycle` (and `ReviewKind`) match
    the active cycle and its path.
- Deliverable files the fifth rework changed, each equal to the hash the final
  review lists: `src/pydelity/extracting/{prompts,llm,extraction}.py`,
  `costs/budget.py`, `verifying/{schemas,prompts,validators,verification}.py`,
  `review.py`, `report/html.py`, `scripts/generate_reference_docs.py`, the five
  test files, the eight guides and pages, `artifacts/next_cycle_inputs.md`
  `52606ab0676af0cd` and `README.md` `619edeafa74b140c`. Nothing under `src/`,
  `scripts/`, `tests/`, `examples/`, `pyproject.toml`, `uv.lock` or `.github/`
  changed after the final review's reruns.
- Evidence assumptions: CI on pull request 20 at `63272a8` (final review C59)
  applies, because HEAD's content outside `.standards/` equals `63272a8`. The
  real-run folders under `pydelity-output/` are local and untracked, read by the
  final review (C64 to C66) and outside this reconciliation.
- Project references: `NONE` (`.standards/project-references/synchronizer/` does
  not exist). User style: `NONE`, none selected.
- Not assessed again: soundness of the code, tests and docs, which the review
  reports own. This record checks that their conclusions apply to the current
  content.

## Completion and Evidence References

- Acceptance inventory: 67 current IDs (`AC-001` to `AC-024`, `AC-027`,
  `AC-028`, `AC-031` to `AC-035`, `AC-037` to `AC-049`, `AC-052` to `AC-074`)
  and 7 retired (`AC-025`, `AC-026`, `AC-029`, `AC-030`, `AC-036`, `AC-050`,
  `AC-051`). A scripted search found every current ID in the design's
  **Acceptance Coverage** and **Technical Acceptance Criteria**, the
  verification report's **Acceptance Evidence**, both review reports and the
  documentation record.
- The final review's **Contract and Evidence Assessment** table supports every
  current ID on the content above, and it still applies because no input
  changed. The implementation review (`COMPLETE` on `9ea00a5`) and the
  verification report (`FULL`, Execution Evidence 18 on `cafa54b`) still apply,
  because nothing they assessed under `src/` or `tests/` changed after them.
- Earlier later-role dependencies, resolved under the same IDs:
  - `AC-042`: CI on pull request 20 at `63272a8` (final review C59, G-1 closed).
  - `AC-044`, `AC-046` to `AC-049`, `AC-074`: the documentation record's fifth
    rerun, rechecked by the final review (C57, C58, C62).
  - `AC-061`, `AC-062`: the user's real runs, accepted on 2026-11-29 (final
    review C64 to C66, G-2 closed).
  - `AC-045`: release readiness, as the scope limits in-cycle evidence. The
    release pull request follows the merge.
- `AC-049` held for the content the final review assessed. The user's decision
  recorded in that same review makes part of it stale. See D-001.
- Checks run here, from the repository root on 2026-11-29, macOS:
  - `shasum -a 256` of every file listed above: all equal to the final review's
    list.
  - `git diff --stat 63272a8 HEAD`: two files, the final review and `STATE.md`.
  - `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
  - No test, lint or docs build rerun: no code or docs changed after the final
    review's reruns (C56 to C58).

## Discrepancies and Dispositions

### D-001 — The user's step 4 decision is in neither the scope nor the next-cycle notes

`Status`: `OPEN` `Owner`: `SCOPER` `FailureType`: `SCOPING`

- **Reference:** the scope's non-goal that ends "That pass goes under 'Pushed to
  later steps' in `artifacts/next_cycle_inputs.md` (the user's choice on
  2026-11-29)" (scope `83f6b2494421460e`) and `AC-049`.
  `artifacts/next_cycle_inputs.md` `52606ab0676af0cd`: "Pushed to later steps"
  entry "Extracting a box's pages again (before assembly, step 4)", and "User
  decisions that apply to later steps". The final review
  (`.standards/docs/reviews/<cycle>/final-deliverable.md`, **Questions,
  Limitations, and Later Dependencies**): "The step 4 direction", L17 and L19.
- **Evidence and impact:** after reading the runs, the user decided on
  2026-11-29 ("ship 0.3.0 and record the step 4 direction") that step 4 joins
  what crosses pages with one model call per chain of joined pieces, checked by
  code, and that no pass extracts pages again before assembly. The final review
  recorded this and asked for it to go into `next_cycle_inputs.md` in place of
  the repair-pass entry. That has not happened: `992865f` changed only the
  review and `STATE.md`. So the next-cycle notes still push a pass the user
  dropped, and they don't hold a decision that departs from
  `artifacts/design_brief.md` "Step 4 (assembly) design points". The scope still
  sends that pass to "Pushed to later steps", so Documenter cannot replace the
  entry without contradicting the scope. STANDARDS records leave the tree before
  the merge, and `next_cycle_inputs.md` is what the step 4 cycle reads, so the
  decision would be lost there. The shipped code, tests and user docs are not
  affected.
- **Required correction:** Scoper brings the scope in line with the user's step
  4 direction, so the non-goal no longer sends the dropped repair pass to
  "Pushed to later steps". The smallest change is that sentence, which leaves
  every AC as it is. Scoper decides, with the user if needed, whether `AC-049`
  or another condition should require recording the direction. Scoper then plans
  the reruns. The expected route is Documenter updating `next_cycle_inputs.md`,
  then final review, then a return here. That update would hold:
  - the direction under "User decisions that apply to later steps";
  - an entry for step 4's chain joins (a box in two forms from
    `mismatched_boxes`, tables of different widths, a repeated header row,
    figures after a table) in place of the repair-pass entry;
  - the final review's L17 (the survey's verifier dropping `page_furniture`) and
    L19 under "Observations left for later" or "Risks", including the measured
    extraction cost (69% more without verifiers, 86% with them) in place of the
    risk's "about 60% ... The first real runs with them report the actual cost".

  The design also names the repair pass in its **Build Plan** note and in a
  **Risks and Follow-up** line ("until a later repair pass extracts the pages
  again"). No design decision depends on either, and whether Architect updates
  them is for Scoper's rerun plan.

- **Disposition:** open, routed to Scoper on 2026-11-29.

## Limitations and Remaining Work

- D-001 blocks the gate. The final review's closing note asked Synchronizer to
  carry the step 4 direction, L17 and L19 into `next_cycle_inputs.md`.
  Synchronizer owns only this record, so that edit goes to its owners through
  D-001.
- Non-blocking, for Documenter while the file is open, with no AC behind them:
  the file's title still says it holds inputs for step 3 (the final review's
  L4), and "User decisions that apply to later steps" still says each step is
  accepted on runs with Anthropic and OpenAI models and asks whether step 3's
  reviews keep the major-issues bar. This cycle settled both for itself
  (Anthropic runs only, bar kept).
- Blocking question: `NONE`.

## Resume and Synchronization Conclusion

Not ready for sign-off. Every other input reconciles: identities match the final
review, every current AC has applicable evidence, and every earlier dependency
is resolved. D-001 remains: the user's step 4 decision is not in the scope or in
`next_cycle_inputs.md`, and the scope contradicts it. The full Synchronizer gate
has not passed.

D-001 goes to `SCOPING` as a `SCOPING` failure, with a recovery frame whose
`ResumeAt` is `SYNCHRONIZING`. See `.standards/STATE.md` for routing.

On return: recompute every hash above and reconcile each change. Check D-001
against the corrected scope, the updated `next_cycle_inputs.md` and the final
review's recheck. Recheck every current AC if Scoper changed the acceptance set.
Then apply the full gate.

2026-11-30: synchronization resumed from `REVIEWING_FINAL` at `084d311`, and
before any reconciliation ran the user asked for a twelfth rework of two "Pushed
to later steps" entries in `next_cycle_inputs.md` (see `Active Work.Request`).
Neither entry already said it. The scope and design name neither idea, so the
rework goes to `DOCUMENTING` as a `DOCUMENTATION` rework, with a recovery frame
whose `ResumeAt` is `SYNCHRONIZING`. Nothing above was reconciled again; on
return, do it as the paragraph above says, against the reworked file and any
review rerun Documenter plans.
