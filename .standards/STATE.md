# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `ARCHITECTING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Request`:
`Step 6 (projection): fill the domain schema from document.json and schema_notes.json, and write domain.json and a coverage report. Inputs: artifacts/next_cycle_inputs.md (newer) and artifacts/design_brief.md, including the "Pushed to later steps" items for projection. Also, added by the user during final review: a run finishes on a PDF whose request passes the model's context window (over 1M tokens on Anthropic), such as the domain schema's request that carries the whole PDF and the evidence pack. The survey reads such a PDF in page ranges and combines the answers; the outline and the domain schema send text in place of PDF pages; assembly joins a chain too long for one request in overlapping windows of pages. Also added by the user: each prompts.py module uses PromptPair from utils/prompts.py where it can.`
`Scope`:
`.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`Architecture`:
`.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`Development`:
`.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `RESUME` `From`: `SCOPING` `FailureType`: `NONE` `Reason`:
`Scope revised: AC-037 retired for AC-038 (spend only); work item 10 lets a run finish on a PDF too long for one request: AC-047 survey in page ranges, AC-048 outline and schema send text, AC-049 chains joined in overlapping windows (AC-039 and AC-040 retired), plus AC-041 to AC-043, AC-044 docs, AC-045 tests and AC-046 a real long-PDF run; work item 11 (AC-050) has each prompts.py module use PromptPair where a request fits it. Frame 2 popped. The new ACs make every downstream record stale; frame 1's owner plans the reruns.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_FINAL` `Owner`: `ARCHITECTING` `FailureType`: `ARCHITECTURE`
`Reason`:
`Final review on the real runs: the merge folds position-keyed items that share any cited place (final-deliverable.md#F-001, AC-011); no verbatim quote of a leading list marker or section number can pass (F-002, AC-005); a required property nothing fills is left out (F-003, AC-002); lists from several windows are not combined, so an earlier empty or partial list replaces the rest (F-004, AC-010); a record split over several windows is dropped or copied into the wrong field (F-005, AC-001).`
`ResumeAt`: `REVIEWING_FINAL` `RerunThrough`: `NONE`

## Outstanding Obligations

`Active`: `false`
