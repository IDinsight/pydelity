# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `DEVELOPING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b` `Request`:
`Investigate the 23 issues in artifacts/issues_to_fix.md, then fix the ones the user picks during scoping. Each entry gives what was seen, the cause with file and line, a proposed fix, any workaround, and the tests and check that would show it fixed; confirm each cause against the code (unchanged since release 0.7.1) before relying on it. Evidence: PDFs in data/ (gitignored) and tests/fixtures/pdfs/; saved runs in pydelity-output/<pdf name>/ (gitignored) with settings in pydelity-output/<pdf name>_config.yaml, some of which are the entries' workarounds. Issues by step: Survey 14, 21; Page extraction 2, 3, 4, 5, 8, 15, 19, 20, 22; Page breaks 18, 23; Domain schema 9, 10, 11, 13, 16, 17; Projection 1, 6, 7, 12. Design decisions needed for 2, 5, 6, 10, 11, 12, 15, 16, 17, 19, and two parts of 4 (formulas and ruby); the rest propose a single fix. Settled, do not reopen: tables and figures stay under the heading before them in reading order; whether the document title heads the whole outline varies by run and both outlines are fine; for 22, caption_of becomes a list of refs, not a caption pointing at a box. Points to check in scoping: the fix for 22 raises PROMPT_VERSION in page extraction and assembly, while artifacts/next_cycle_inputs.md says every PROMPT_VERSION stays at 1; overlaps with "Pushed to later steps" in next_cycle_inputs.md (box snapping and the two box rules for 19, judging each page's stored text for 2 and 8, the stage that fixes review issues); next_cycle_inputs.md was last updated with projection (0.7.0) but its title still says "inputs for projection". Real runs spend the user's API keys: ask before making any.`
`Scope`:
`.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
`Architecture`:
`.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
`Development`: `NONE` `PromotionReason`: `NONE` `AuditTarget`: `NONE`
`BlockedOn`: `NONE` `PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `ARCHITECTING` `FailureType`: `NONE` `Reason`:
`Design complete: 37 acceptance conditions covered, 7 proposed names await approval.`

## Recovery

`Active`: `false`

## Outstanding Obligations

`Active`: `false`
