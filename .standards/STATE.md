# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `DEVELOPING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8` `Request`:
`Standard cycle on tz6/step4, before step 4 (assembly), for three changes to the survey and page extraction. Baseline: pydelity 0.3.0 as merged to main through pull request 21 and released through pull request 22. (1) The survey check in "A check of the survey's profile in code" under "Pushed to later steps" in artifacts/next_cycle_inputs.md: when the survey found page furniture (proposal.artifacts in pdf_survey.json is not empty), at least one profile label must have the role artifact. (2) The prompt change in "Layout rules before label descriptions" in the same list: a sentence in page extraction's label instructions (_LABELS_HEADING in src/pydelity/extracting/prompts.py), such as "An item's kind follows the rules above, never a label's description." (3) A setting for how many neighboring pages each page extraction request shows, settable from Python and config files: one number N applying equally on both sides, so a request shows up to N pages before the page and N after it, default 1 (0.3.0's behavior). The extractor's and the extraction verifier's requests, the "Neighboring pages." paragraph of the extraction instructions, cost estimates, what makes a saved page file current, and the docs follow the setting. Scoper settles with the user: whether the survey check sends the survey's or its verifier's answer back as the other checks do, or only lists it for review; the setting's name and allowed range, including whether 0 turns neighboring pages off and the upper limit; page extraction's PROMPT_VERSION, still 1 though 0.2.0 and 0.3.0 changed the prompt; which release the cycle ships; and whether reviews keep the major-issues-only bar. Out of scope: assembly and the other entries under "Pushed to later steps"; the two entries this cycle completes leave that list. Inputs, in order: artifacts/next_cycle_inputs.md in full (the two entries, "User decisions that apply to later steps", and the risks and observations about the survey's labels, page extraction's neighboring pages and its cost); then the step 3 cycle's records at commit 5dd1686 (git fetch origin pull/21/head), for how the neighboring pages were built and measured. Rework on 2026-11-30: the survey's instructions, the surveyor's and its verifier's, also state the new check's rule that an answer listing page furniture has a label with role artifact.`
`Scope`:
`.standards/docs/scope/survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8.md`
`Architecture`:
`.standards/docs/specs/survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8.md`
`Development`:
`.standards/docs/development/survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`:
`Continue with DEV-003 (neighbor_pages reaches each page's context and requests)?`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `ARCHITECTING` `FailureType`: `NONE` `Reason`:
`Technical design complete: C8 artifact_label, label sentence, and neighbor_pages in PageContext.`

## Recovery

`Active`: `false`

## Outstanding Obligations

`Active`: `false`
