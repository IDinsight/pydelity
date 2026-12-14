# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `TESTING` `CycleMode`: `STANDARD` `PendingCycleMode`: `UNSET`
`PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b` `Request`:
`Investigate the 23 issues in artifacts/issues_to_fix.md, then fix the ones the user picks during scoping. Each entry gives what was seen, the cause with file and line, a proposed fix, any workaround, and the tests and check that would show it fixed; confirm each cause against the code (unchanged since release 0.7.1) before relying on it. Evidence: PDFs in data/ (gitignored) and tests/fixtures/pdfs/; saved runs in pydelity-output/<pdf name>/ (gitignored) with settings in pydelity-output/<pdf name>_config.yaml, some of which are the entries' workarounds. Issues by step: Survey 14, 21; Page extraction 2, 3, 4, 5, 8, 15, 19, 20, 22; Page breaks 18, 23; Domain schema 9, 10, 11, 13, 16, 17; Projection 1, 6, 7, 12. Design decisions needed for 2, 5, 6, 10, 11, 12, 15, 16, 17, 19, and two parts of 4 (formulas and ruby); the rest propose a single fix. Settled, do not reopen: tables and figures stay under the heading before them in reading order; whether the document title heads the whole outline varies by run and both outlines are fine; for 22, caption_of becomes a list of refs, not a caption pointing at a box. Points to check in scoping: the fix for 22 raises PROMPT_VERSION in page extraction and assembly, while artifacts/next_cycle_inputs.md says every PROMPT_VERSION stays at 1; overlaps with "Pushed to later steps" in next_cycle_inputs.md (box snapping and the two box rules for 19, judging each page's stored text for 2 and 8, the stage that fixes review issues); next_cycle_inputs.md was last updated with projection (0.7.0) but its title still says "inputs for projection". Real runs spend the user's API keys: ask before making any. Added during development (user rework): when a code check sends an answer back, the model should have the final say, because code cannot foresee every PDF layout and the model sees the page image. If the model gives the same decision again after a check retry, keep its answer instead of forcing it to change the answer just to pass the check. Points from the discussion for scoping: today the last answer is already kept with its failures listed, but only after every one of check_retries is used and while the retry message tells the model to fix each problem; same decision could mean the next answer fails the same checks on the same items, rather than an identical whole answer; failures the model keeps could be listed for review apart from failures left when retries ran out; structural checks that are wrong in every PDF (refs to missing items, boxes off the page, NaN) may need to stay strict, and which checks the model may override is a design choice; the scope currently says checks may send an answer back within check_retries and a final failing answer is kept and listed.`
`Scope`:
`.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
`Architecture`:
`.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
`Development`:
`.standards/docs/development/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `DEVELOPING` `FailureType`: `NONE` `Reason`:
`Code already matches the corrected AC-030 and design (no src change since f719a2c); plan stays COMPLETE with the recheck recorded in DEV-013 and DEV-015; rerun Tester for AC-030 (and AC-033, AC-034 design wording), then resume implementation review.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_IMPLEMENTATION` `Owner`: `SCOPING` `FailureType`: `SCOPING`
`Reason`:
`AC-030 says a record citing only the window's own units is sent back when it lacks a required string, but the user chose to exempt fixed-location objects and items of keyed arrays (review F-001).`
`ResumeAt`: `REVIEWING_IMPLEMENTATION` `RerunThrough`: `TESTING`

## Outstanding Obligations

`Active`: `false`
