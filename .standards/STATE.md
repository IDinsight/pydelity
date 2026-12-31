# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `ARCHITECTING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`simplify-pydelity-architectural-20261231T122338Z-d32f8ca1` `Request`:
`Examine and simplify pydelity's architectural complexity after the 0.11.0 release, which added about 28,000 net lines of production code while improving PDF extraction fidelity, evidence preservation, coverage, cost accounting and resumability. Establish whether the same guarantees can be achieved with a substantially simpler, leaner and more maintainable architecture that reduces the code, state, coordination and knowledge needed to understand, maintain and safely extend pydelity. Use the released 0.11.0 implementation as the baseline. Read graveyard/decisions_and_backlog.md in full, respect settled user decisions, distinguish them from revisitable architectural choices, and leave its Postponed work out unless it is a genuine dependency. Areas: (1) src/pydelity/pipeline/current.py: responsibilities, dependencies, implicit session state, caches, private interfaces, bidirectional dependencies; the lifecycle of saved work from creation through validation, publication, withdrawal, reuse, reconstruction, interruption and resumption; how PDF identity, recovery authorization, output ownership, file integrity, request fingerprints, dependency tracking, verifier evidence, retry exhaustion, schema edits, reports and spending records interact; information stored, derived, checked or maintained in several places, and which distinctions protect different guarantees. (2) src/pydelity/utils/visibility.py: the full path from PDF measurements and rendering through visible text, graphics, form controls, page hints and downstream model evidence; repeated page processing, rendering passes, callbacks, clipping, masking, opacity, widgets, evidence attribution and failure handling; inherent versus chosen complexity; privacy, uncertain measurements and the separation of ordinary extraction from explicitly authorized recovery. (3) src/pydelity/projecting/support.py: representation and attribution of evidence from model answers through validation, conflict resolution, merging, coverage and reporting; words, numbers, punctuation, marks, field states, figures, copies, quotations, partial matches and ambiguous evidence; overlapping representations, repeated traversals, special cases and dependencies, and the incorrect result each distinction prevents. (4) The surrounding codebase, including pipeline/runner.py, utils/answers.py, utils/files.py, utils/fingerprints.py, costs/budget.py, costs/accounting.py and the pipeline stages: dependencies in both directions; duplicated decisions or parallel state across planning, estimation, execution, verification, inspection, loading and resumption; unnecessary abstractions, excessive defensive programming, redundant state, indirect control flow, circular dependencies, unclear ownership, repeated computation, and complexity for scenarios outside the established contract. For each material area establish current behavior and guarantees, why the complexity exists, coupled responsibilities, what an explicit user decision or public contract requires versus discretionary choice, failure scenarios prevented, protecting evidence and tests, incomplete, historical, temporary or manual evidence, and measurable maintenance, performance or resource costs. Constraints: preserve extraction fidelity, evidence provenance, citations, coverage accuracy, privacy and spending safeguards; preserve valid paid work and safe resumption after pauses, failures and interruptions; preserve the distinction between model decisions and deterministic consistency checks; stay document-type, language, writing-direction and provider agnostic; respect one writer per output folder, stable inputs during a call and integrity checks between calls; prefer behavior-preserving simplification and raise any trade-off that would change an existing guarantee separately for the user's consideration; no backwards compatibility machinery; no arbitrary line-count targets, cosmetic file splitting, generic frameworks or abstractions that merely relocate complexity; no new product features or unrelated defect resolution; use existing repository evidence and offline stand-ins; no live provider calls, spending, recovery of obscured content or modification of existing PDFs and saved runs without explicit approval. An evidence-backed conclusion that particular complexity is justified and should remain is equally valuable. Auditor establishes the factual baseline in .standards/CONTEXT.md and leaves scope to Scoper and solutions to Architect. Do not commit anything automatically.`
`Scope`:
`.standards/docs/scope/simplify-pydelity-architectural-20261231T122338Z-d32f8ca1.md`
`Architecture`: `NONE` `Development`: `NONE` `PromotionReason`: `NONE`
`AuditTarget`: `NONE` `BlockedOn`: `NONE` `PendingVerificationCadence`: `NONE`
`UserStyle`: `tony.md`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `SCOPING` `FailureType`: `NONE` `Reason`:
`The scope keeps every 0.11.0 guarantee and asks for a simpler design in the five audited areas. The user wants a separate list, before implementation, of places where loosening a guarantee would remove a lot of code, and has approved none so far.`

## Recovery

`Active`: `false`

## Outstanding Obligations

`Active`: `false`
