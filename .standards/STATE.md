# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `DOCUMENTING` `CycleMode`: `STANDARD` `PendingCycleMode`:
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
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `USER_REWORK` `From`: `REVIEWING_FINAL` `FailureType`: `DOCUMENTATION`
`Reason`:
`The user asked, during final review, to update the docs, including the two limitations in final-deliverable.md: the FAQ answer "What if my PDF is too long for the model?" (faq.md:315-318) says the run stops "only" in two cases, and guides/costs.md:276-277 gives a chain-window target with page indexes that cannot occur. Corrections under AC-044 and AC-032.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_FINAL` `Owner`: `DOCUMENTING` `FailureType`: `DOCUMENTATION`
`Reason`:
`User rework during final review: update the docs, including the FAQ answer on a PDF too long for the model (faq.md:315-318), which must list every case that stops the run (AC-044), and the chain-window target example in guides/costs.md:276-277, which must use page indexes the target can hold (AC-032).`
`ResumeAt`: `REVIEWING_FINAL` `RerunThrough`: `NONE`

## Outstanding Obligations

`Active`: `false`
