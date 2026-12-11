# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `DEVELOPING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb` `Request`:
`Start a new STANDARD cycle for this request: (1) Add a complete Jupyter notebook example to examples/ that walks through every pydelity step (survey, page extraction, page-break verification, assembly, translation, the domain schema and projection), so users can easily see how to use pydelity. (2) Update the PyPI deployment now that pydelity is moving into the IDinsight organization on PyPI (https://pypi.org/org/IDinsight/). The user is an owner in that organization. Moving the project and changing PyPI settings are things the user does on pypi.org themselves. The repository changes cover whatever the release workflow, Trusted Publishing setup, package metadata and release docs need for the move. (3) After Developer and Tester finish and the implementation review finds the code and tests sound, the user runs the notebook against real PDFs with a live model, and Reviewer verifies that run.`
`Scope`:
`.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
`Architecture`:
`.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
`Development`:
`.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FAILURE` `From`: `TESTING` `FailureType`: `IMPLEMENTATION` `Reason`:
`Notebook display cells crash on valid pydelity output: an outline heading with no text or no unit, and an empty section heading path.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `TESTING` `Owner`: `DEVELOPING` `FailureType`: `IMPLEMENTATION`
`Reason`:
`Notebook display cells crash on valid pydelity output: an outline heading with no text or no unit, and an empty section heading path.`
`ResumeAt`: `TESTING` `RerunThrough`: `NONE`

## Outstanding Obligations

`Active`: `false`
