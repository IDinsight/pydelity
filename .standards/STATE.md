# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `DEVELOPING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb` `Request`:
`Start a new STANDARD cycle for this request: (1) Add a complete Jupyter notebook example to examples/ that walks through every pydelity step (survey, page extraction, page-break verification, assembly, translation, the domain schema and projection), so users can easily see how to use pydelity. (2) Update the PyPI deployment now that pydelity is moving into the IDinsight organization on PyPI (https://pypi.org/org/IDinsight/). The user is an owner in that organization. Moving the project and changing PyPI settings are things the user does on pypi.org themselves. The repository changes cover whatever the release workflow, Trusted Publishing setup, package metadata and release docs need for the move. (3) After Developer and Tester finish and the implementation review finds the code and tests sound, the user runs the notebook against real PDFs with a live model, and Reviewer verifies that run. (4) Added by the user during Documenting, before documentation started: (a) for each step, an expandable section in the notebook that shows the other main useful options that step accepts; (b) show how to run several steps at once and stop after a chosen one, for example the survey through assembly; (c) show how to run every step at once, without pausing, without setting a max cost and so on; (d) a Python script, run from the command line, that does the same as the notebook. (5) Added by the user after the scope revision: (a) each step's options may also show its retries, concurrency, timeouts and output tokens; (b) the script need not repeat the notebook's explanations or option sections, but has a module-level docstring that points to the notebook for more details; (c) the user's live run also covers the script. (6) Added by the user after the design revision: just lint should also lint the files in examples/. (7) Added by the user after the scope revision: the notebook stays out of type checking. (8) Added by the user during Developing: the script parses its command line with typer, as pydelity's own CLI does.`
`Scope`:
`.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
`Architecture`:
`.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
`Development`:
`.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`:
`Continue with DEV-006 (just lint and the hooks cover examples/).`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `RESUME` `From`: `ARCHITECTING` `FailureType`: `NONE` `Reason`:
`Design now gives the script a typer command line built as pydelity's own CLI builds its app; no rerun needed before Developer resumes DEV-005.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `DOCUMENTING` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`User added per-step option sections, multi-step and full runs to the notebook, and a command-line script.`
`ResumeAt`: `DOCUMENTING` `RerunThrough`: `REVIEWING_IMPLEMENTATION`

## Outstanding Obligations

`Active`: `false`
