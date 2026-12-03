# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `TESTING` `CycleMode`: `STANDARD` `PendingCycleMode`: `UNSET`
`PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204` `Request`:
`Remove the maximum cost estimate, both its calculation and every place it is shown: the "at most $X" in each step's cost estimate line before a run, max_usd on CostEstimate and StepEstimate from estimate() and aestimate(), and the docs and notes that describe it. The user's reason (2026-12-03): the maximum is too inaccurate and more likely to give users sticker shock than to help. The other cost estimates stay, the expected cost ("about $X") included. Standard cycle on branch tz6/max-cost-removal, before step 5. Baseline: pydelity 0.5.0 as merged to main through pull request 31 (06be310) and released through pull request 32 (73be7ed, tag v0.5.0), plus the dependency updates of pull requests 26 to 29 (1f47420). Scoper settles with the user: whether "at most N requests" (requests_max) goes too; what happens to the max_cost spend limit, whose check before each model request holds that request's highest possible cost (keep it as it is, change it, or remove it); whether this cycle also brings artifacts/next_cycle_inputs.md up to date for 0.5.0 (the 0.5.0 entry's pull requests and records commit, and the CAPS Grade 3 result its "Loose ends" asks for) or leaves that to step 5; which release the cycle ships, which is not a breaking change (the user, 2026-12-03). Out of scope: step 5 (the domain schema) and any other change to how costs are estimated.`
`Scope`:
`.standards/docs/scope/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
`Architecture`:
`.standards/docs/specs/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
`Development`:
`.standards/docs/development/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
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
`Implementation complete: max_usd and its calculation removed, priced estimate lines drop "at most", reference pages regenerated; tests reading max_usd await Tester.`

## Recovery

`Active`: `false`

## Outstanding Obligations

`Active`: `false`
