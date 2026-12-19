# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `TESTING` `CycleMode`: `STANDARD` `PendingCycleMode`: `UNSET`
`PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Request`:
`Improve PDF extraction fidelity and preserve information across the pipeline for all nine Open issues in graveyard/decisions_and_backlog.md. Address separately drawn overlays, verifier visibility of proposed boxes, handwriting crossing printed boundaries, figures in table cells with independent citations, omitted outline headings, nested boxes, coverage of marks and other non-text content without hiding missing cells, form field types, and GPT-6.3 Astra support and pricing including upstream versions, estimates, spend and all three providers across steps. Read the entire decisions file before auditing. Trace evidence, transformations, omissions, safeguards, assumptions, dependencies and regression risks through models and verifiers using data/ and pydelity-output/ (especially handwritten, handwritten_indic_astra, imnci and get_photo). Separate systematic limitations from model variability and deliberate choices. Evaluate suggestions and alternatives. Remain document-type, language and provider agnostic. Models decide meaning, code prepares evidence, keeps records and checks consistency. Respect settled decisions and user choices. Account for privacy, intentional redactions, tokens, cost, caching, resumability and compatibility. Exclude Postponed work absent a genuine dependency. No live model calls without explicit user approval. Auditor establishes context and hands off to Scoper. Later live acceptance runs use Claude Opus 5.5 only, still subject to explicit approval. Check all three providers offline across every step. Keep the major-only review bar and record smaller issues as limitations. Recover retained content obscured by overlays, including intentional concealment, only with explicit authorization for that PDF. Default to no recovery and state that in the log and report. Offer the choice via CLI, configuration and Python function arguments. This supersedes the backlog restriction on intentional concealment only for authorized recovery.`
`Scope`:
`.standards/docs/scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
`Architecture`:
`.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
`Development`:
`.standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`:
`Tester needs CI on the current source for AC-033: commit the four new tests, push tz6/evals and open or reopen a pull request to main so CI runs (Windows, macOS and Ubuntu wheel installs, 3.13 lint and tests, 3.14 tests), then tell Tester when it has finished.`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `DEVELOPING` `FailureType`: `NONE` `Reason`:
`Run full verification of the four corrections and their affected dependencies before resuming implementation review.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_IMPLEMENTATION` `Owner`: `DEVELOPING` `FailureType`:
`IMPLEMENTATION` `Reason`:
`Fix F-001 through F-004 in the implementation review. A new PDF inherits a generated schema, a stopped language change exposes stale results, one number hides another missing value, and invisible text reaches ordinary prompts.`
`ResumeAt`: `REVIEWING_IMPLEMENTATION` `RerunThrough`: `TESTING`

## Outstanding Obligations

`Active`: `false`
