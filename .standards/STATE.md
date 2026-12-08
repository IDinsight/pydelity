# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `SCOPING` `CycleMode`: `STANDARD` `PendingCycleMode`: `UNSET`
`PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Request`:
`Step 6 (projection): fill the domain schema from document.json and schema_notes.json, and write domain.json and a coverage report. Inputs: artifacts/next_cycle_inputs.md (newer) and artifacts/design_brief.md, including the "Pushed to later steps" items for projection. Also, added by the user during final review: a run finishes on a PDF whose request passes the model's context window (over 1M tokens on Anthropic), such as the domain schema's request that carries the whole PDF and the evidence pack.`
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

`Kind`: `USER_REWORK` `From`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`User decision: add to this cycle a fix so a run finishes on a PDF whose request passes the model's context window. The guide_enseignant_lecture_tome1_ci_pulaar run (204 pages) stopped at the domain schema with 1,128,854 tokens > 1,000,000. The survey, its verifier, assembly's outline and the schema verifier also carry the whole PDF. next_cycle_inputs.md lists the case under Pushed to later steps and lists splitting or a chunked survey as a non-goal.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_FINAL` `Owner`: `ARCHITECTING` `FailureType`: `ARCHITECTURE`
`Reason`:
`Final review on the real runs: the merge folds position-keyed items that share any cited place (final-deliverable.md#F-001, AC-011); no verbatim quote of a leading list marker or section number can pass (F-002, AC-005); a required property nothing fills is left out (F-003, AC-002); lists from several windows are not combined, so an earlier empty or partial list replaces the rest (F-004, AC-010); a record split over several windows is dropped or copied into the wrong field (F-005, AC-001).`
`ResumeAt`: `REVIEWING_FINAL` `RerunThrough`: `NONE`

### Frame 2

`From`: `ARCHITECTING` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`User decision: AC-037 no longer requires each real run's estimate; the user has none for the eleven runs made so far. Spend stays reported, from each run's cost.jsonl.`
`ResumeAt`: `ARCHITECTING` `RerunThrough`: `NONE`

## Outstanding Obligations

`Active`: `false`
