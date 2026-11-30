# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `SCOPING` `CycleMode`: `STANDARD` `PendingCycleMode`: `UNSET`
`PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4` `Request`:
`Standard cycle on branch tz6/step4 for step 4, assembly. Baseline: pydelity 0.4.0 as merged to main through pull request 24 (9fc81bd) and released through pull request 25 (6875199, tag v0.4.0). Assembly reads the page files (pages/<NNNN>.json) and the page-break verdicts (page_breaks/<NNNN>-<NNNN>.json) and writes document.json, as "Pipeline outcomes for steps 4–6" in artifacts/next_cycle_inputs.md describes for assembly and for KGForEdGlobal compatibility. The cross-cutting outcomes extend to it: configuration, CLI and Python use, cost estimate and spend control, resume, both providers, the review list, the HTML report and the docs. It includes the two assembly entries under "Pushed to later steps": joining each chain of pieces with one model call, with code checking each answer against the page files, and applying the verdicts. It also includes the per-step settings that list names (a pause, including one after page-break verification, model and effort, an opt-in verifier, instructions). Already decided by the user (2026-11-29): assembly joins what crosses pages with the model, one call per chain the verdicts link, and no pass extracts pages again before assembly; Scoper and Architect revise the brief's step table and "Step 4 (assembly) design points" to match. Scoper settles with the user: whether a unit around a no_content break is joined across it; what assembly does at a break whose two verdicts differ (verdicts_differ); whether a "continued on the next page" note is dropped in this cycle; whether translation is in this cycle or later; the outline and section_path, list item IDs, table spans and the filled-down view; how far the KGForEdGlobal mapping goes (document.json fields and a written mapping, with no change to KGForEdGlobal); the names of new settings, options, files and folders, keep_headers_footers and fill_down included; which providers the real runs use; whether reviews keep the major-issues-only bar; which release the cycle ships. Out of scope: the domain schema (step 5), projection (step 6), the entries under "Pushed to later steps" marked not yet scheduled, and any change to KGForEdGlobal. Inputs, in order: (1) artifacts/next_cycle_inputs.md in full; (2) artifacts/design_brief.md for assembly: "Agreed design directions", "Step 4 (assembly) design points", evidence E1–E23 and the KGForEdGlobal consumer contract; (3) KGForEdGlobal's assembly code, read-only, where "KGForEdGlobal sources" points; (4) the 0.4.0 cycle's records at c8b8701 (git fetch origin pull/24/head), including its final review's notes on the 0.4.0 real runs, which next_cycle_inputs.md does not hold yet; they end at the final review: synchronization then passed with no discrepancies and the user signed off on 2026-11-30, but neither the synchronization record nor the sign-off was committed, so STATE.md there still reads SYNCHRONIZING; (5) the step 3 cycle's records at 5dd1686 (git fetch origin pull/21/head), for how the verdicts were designed. Documenter updates the 0.4.0 entry in next_cycle_inputs.md, which still says its records are "in the last commit of branch tz6/step4 before STANDARDS is uninstalled": records at c8b8701 (pull request 24), released through pull requests 24 and 25.`
`Scope`: `NONE` `Architecture`: `NONE` `Development`: `NONE` `PromotionReason`:
`NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE` `PendingVerificationCadence`:
`NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `AUDITING` `FailureType`: `NONE` `Reason`:
`Project context for assembly written to .standards/CONTEXT.md; Scoper settles the open questions with the user.`

## Recovery

`Active`: `false`

## Outstanding Obligations

`Active`: `false`
