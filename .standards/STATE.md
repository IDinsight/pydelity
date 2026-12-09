# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `REVIEWING_FINAL` `CycleMode`: `STANDARD` `PendingCycleMode`:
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
`Final review needs the user's real runs for AC-038 and AC-046 on the current code (HEAD 0a7ac34 or a successor with no change in src, pyproject.toml or uv.lock): runs through projection on Anthropic models covering a two-column right-to-left PDF, a Chinese or Japanese PDF, a tax or fillable form, a slide deck or image-heavy PDF, and CAPS (AC-038), and the Pulaar guide or another PDF whose whole-PDF request passes the context window (AC-046). Which run folders hold them, and does the user accept each run?`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `RESUME` `From`: `DOCUMENTING` `FailureType`: `NONE` `Reason`:
`Docs updated for the user's rework: the FAQ answer on a PDF too long for the model lists every case that stops the run, Large PDFs matches it and quotes the full stop message, and the costs.md chain-window example uses page indexes 3 to 5. Documenter gate passed; no rerun needed, frame 1 popped.`

## Recovery

`Active`: `false`

## Outstanding Obligations

`Active`: `false`
