# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `DEVELOPING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Request`:
`Step 6 (projection): fill the domain schema from document.json and schema_notes.json, and write domain.json and a coverage report. Inputs: artifacts/next_cycle_inputs.md (newer) and artifacts/design_brief.md, including the "Pushed to later steps" items for projection. Also, added by the user during final review: a run finishes on a PDF whose request passes the model's context window (over 1M tokens on Anthropic), such as the domain schema's request that carries the whole PDF and the evidence pack. The survey reads such a PDF in page ranges and combines the answers; the outline and the domain schema send text in place of PDF pages; assembly joins a chain too long for one request in overlapping windows of pages. Also added by the user: each prompts.py module uses PromptPair from utils/prompts.py where it can. Also added by the user before final review: the errors that stop a run on a request too long for the model's context window name a setting the user can set (model or advanced.<step>.model) in place of survey_model, assembly_model or schema_model; and pyproject.toml's description names projection, within PyPI's 512-character limit. Also added by the user during final review: update the docs, including the FAQ answer on a PDF too long for the model, which must list every case that stops the run, and the chain-window target example in guides/costs.md, which must use page indexes the target can hold. The user makes the real runs for AC-038 and AC-046 as part of final review, after this docs update.`
`Scope`:
`.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`Architecture`:
`.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`Development`:
`.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`:
`DEV-020 is done. Continue with DEV-021?` `PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `ARCHITECTING` `FailureType`: `NONE` `Reason`:
`Design revised for final-deliverable.md#F-005 to F-008: page furniture placed by its own entry or a box's is sent (one copy of repeated text) and every window gets its pages' furniture as context; figure descriptions in window lines; keyed-record headings through $ref and for arrays told apart by key fields; shape keeps content at or below the window's node and requires required values with no empty value on records only the window gives; at a window's node only its entry's units identify an item, context headings only above it, furniture never. Frame 1 reruns Developer, Tester, implementation Reviewer and Documenter, then resumes final review.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_FINAL` `Owner`: `ARCHITECTING` `FailureType`: `ARCHITECTURE`
`Reason`:
`Final review's real runs show four architecture defects in projection: F-005 (records split when a window cannot give or join its record: the Japanese gazette's promulgation keyed by a heading, two Pulaar lesson blocks), F-006 (page furniture is never sent, so content the schema asks for is lost: the gazette's issue, IRS labels, Pulaar week/day/lesson, Afrikaans week labels), F-007 (shape never sends back an answer missing a required property with no empty value, so domain.json fails its schema with no retry), F-008 (records from different windows citing the same context heading merge: IMNCI's 182 chart sections become 11). See the final-deliverable review.`
`ResumeAt`: `REVIEWING_FINAL` `RerunThrough`: `DOCUMENTING`

## Outstanding Obligations

`Active`: `false`
