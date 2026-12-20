# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `ARCHITECTING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Request`:
`Improve PDF extraction fidelity and preserve information across the pipeline for all nine Open issues in graveyard/decisions_and_backlog.md. Address separately drawn overlays, verifier visibility of proposed boxes, handwriting crossing printed boundaries, figures in table cells with independent citations, omitted outline headings, nested boxes, coverage of marks and other non-text content without hiding missing cells, form field types, and GPT-6.3 Astra support and pricing including upstream versions, estimates, spend and all three providers across steps. Read the entire decisions file before auditing. Trace evidence, transformations, omissions, safeguards, assumptions, dependencies and regression risks through models and verifiers using data/ and pydelity-output/ (especially handwritten, handwritten_indic_astra, imnci and get_photo). Separate systematic limitations from model variability and deliberate choices. Evaluate suggestions and alternatives. Remain document-type, language and provider agnostic. Models decide meaning, code prepares evidence, keeps records and checks consistency. Respect settled decisions and user choices. Account for privacy, intentional redactions, tokens, cost, caching, resumability and compatibility. Exclude Postponed work absent a genuine dependency. No live model calls without explicit user approval. Auditor establishes context and hands off to Scoper. Later live acceptance runs use Claude Opus 5.5 only, still subject to explicit approval. Check all three providers offline across every step. Keep the major-only review bar and record smaller issues as limitations. Recover retained content obscured by overlays, including intentional concealment, only with explicit authorization for that PDF. Default to no recovery and state that in the log and report. Offer the choice via CLI, configuration and Python function arguments. This supersedes the backlog restriction on intentional concealment only for authorized recovery. Active recovery expansion at 11491c6. Address all 32 open Developer findings F-012 through F-043 with F-012 first, and the 27 additional user-requested cases I-08, I-14, I-16, I-27, I-29, I-34, I-35, I-41, I-44, I-45, I-47, I-48, I-53, I-55, I-57, I-58, I-59, I-61, I-67, I-68, I-72, I-78, I-80, I-81, I-83, I-85, I-86. Use the 18 batches and source mapping in Developer Plan Notes, Suspended Assignment 1. Cover all 77 open catalogue entries exactly once, 50 represented by the review plus 27 supplementary. Keep F-034 together across batches 7 and 15. Preserve F-001 through F-011 and I-12 as resolved controls. Retain I-11 and I-51 as duplicate controls only. Preserve the exclusions and settled decisions. Current formal status and evidence govern. Read the decisions file and both issue reports in full. Preserve the reports, source PDFs and saved runs. Use only isolated offline stand-ins, approved fixtures, and non-disclosing local evidence. No live calls, recovery of obscured content, implementation or automatic commit in this assignment. Settle the consequential design gaps documented in the suspended assignment first. On return, Developer must reconcile the existing plan with all findings, dependencies, alternatives, risks, names, self-checks and independent verification scenarios and present the material revision as PROPOSED for explicit approval before implementation. Developer collaboration is STEPWISE per clarification, with locked tony and AFTER_IMPLEMENTATION. Preserve the independent verification and review gates.`
`Scope`:
`.standards/docs/scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
`Architecture`:
`.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
`Development`:
`.standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `USER_REWORK` `From`: `DEVELOPING` `FailureType`: `ARCHITECTURE`
`Reason`:
`The requested rework needs design decisions on durable spend uncertainty, request bounds, record IDs and continued box ancestry before Developer can revise the plan.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_IMPLEMENTATION` `Owner`: `DEVELOPING` `FailureType`:
`IMPLEMENTATION` `Reason`:
`F-012. With recovery off, the extractor and verifier receive a concealed checkbox state. See the implementation review for the other open findings.`
`ResumeAt`: `REVIEWING_IMPLEMENTATION` `RerunThrough`: `NONE`

### Frame 2

`From`: `DEVELOPING` `Owner`: `ARCHITECTING` `FailureType`: `ARCHITECTURE`
`Reason`:
`The requested rework needs design decisions on durable spend uncertainty, request bounds, record IDs and continued box ancestry before Developer can revise the plan.`
`ResumeAt`: `DEVELOPING` `RerunThrough`: `NONE`

## Outstanding Obligations

`Active`: `false`
