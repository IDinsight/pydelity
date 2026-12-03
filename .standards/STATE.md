# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `DEVELOPING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4` `Request`:
`Standard cycle on branch tz6/step4 for step 4, assembly. Baseline: pydelity 0.4.0 as merged to main through pull request 24 (9fc81bd) and released through pull request 25 (6875199, tag v0.4.0). Assembly reads the page files (pages/<NNNN>.json) and the page-break verdicts (page_breaks/<NNNN>-<NNNN>.json) and writes document.json, as "Pipeline outcomes for steps 4–6" in artifacts/next_cycle_inputs.md describes for assembly and for KGForEdGlobal compatibility. The cross-cutting outcomes extend to it: configuration, CLI and Python use, cost estimate and spend control, resume, both providers, the review list, the HTML report and the docs. It includes the two assembly entries under "Pushed to later steps": joining each chain of pieces with one model call, with code checking each answer against the page files, and applying the verdicts. It also includes the per-step settings that list names (a pause, including one after page-break verification, model and effort, an opt-in verifier, instructions). Already decided by the user (2026-11-29): assembly joins what crosses pages with the model, one call per chain the verdicts link, and no pass extracts pages again before assembly; Scoper and Architect revise the brief's step table and "Step 4 (assembly) design points" to match. Scoper settles with the user: whether a unit around a no_content break is joined across it; what assembly does at a break whose two verdicts differ (verdicts_differ); whether a "continued on the next page" note is dropped in this cycle; whether translation is in this cycle or later; the outline and section_path, list item IDs, table spans and the filled-down view; how far the KGForEdGlobal mapping goes (document.json fields and a written mapping, with no change to KGForEdGlobal); the names of new settings, options, files and folders, keep_headers_footers and fill_down included; which providers the real runs use; whether reviews keep the major-issues-only bar; which release the cycle ships. Out of scope: the domain schema (step 5), projection (step 6), the entries under "Pushed to later steps" marked not yet scheduled, and any change to KGForEdGlobal. Inputs, in order: (1) artifacts/next_cycle_inputs.md in full; (2) artifacts/design_brief.md for assembly: "Agreed design directions", "Step 4 (assembly) design points", evidence E1–E23 and the KGForEdGlobal consumer contract; (3) KGForEdGlobal's assembly code, read-only, where "KGForEdGlobal sources" points; (4) the 0.4.0 cycle's records at c8b8701 (git fetch origin pull/24/head), including its final review's notes on the 0.4.0 real runs, which next_cycle_inputs.md does not hold yet; they end at the final review: synchronization then passed with no discrepancies and the user signed off on 2026-11-30, but neither the synchronization record nor the sign-off was committed, so STATE.md there still reads SYNCHRONIZING; (5) the step 3 cycle's records at 5dd1686 (git fetch origin pull/21/head), for how the verdicts were designed. Documenter updates the 0.4.0 entry in next_cycle_inputs.md, which still says its records are "in the last commit of branch tz6/step4 before STANDARDS is uninstalled": records at c8b8701 (pull request 24), released through pull requests 24 and 25. User rework after the first scope (2026-11-30): push the decisions on how to assemble document.json to the model, with code only gathering inputs, following the verdicts' links, checking each answer against the page files and keeping records; the model handles tables itself, grouping and fill-down included, with no table rebuilding in code; pydelity is for general PDF use, so this cycle builds no KGForEdGlobal mapping or KGForEdGlobal-specific fields, and any adapter comes later on KGForEdGlobal's side. Second user rework (2026-11-30): document.json also holds a plain text version of the PDF's text, for example "Digraphs that make the /f/ sound (e.g. 'ph' as in elephant, 'gh' as in laugh)" becomes "Digraphs that make the f sound (e.g. 'ph' as in elephant, 'gh' as in laugh)". Third user rework (2026-11-30): a setting turns plain versions off, set in the config file, from Python or on the CLI. Fourth user rework (2026-11-30): turning plain_text off keeps the plain versions document.json already holds, and turning it on reuses them unless overwrite is on or their inputs changed. Fifth user rework (2026-11-30): turning translation off likewise keeps the translations document.json already holds. Sixth user rework (2026-11-30): grouping and filled-down tables leave this cycle and move to later steps. Seventh user rework (2026-11-30): assembly's model points at page content and code copies the text, so the model never retypes text it keeps. Eighth user rework (2026-11-30): the plain-version prompts state the general aim and carry neither the /f/ example nor a list of particular marks. Ninth user rework (2026-12-01): each unit in document.json also holds section_path_text, a list of strings in the same order and of the same length as section_path, giving each heading's printed text, or the heading's label when it has no text; section_path stays; no version changes, DOCUMENT_SCHEMA_VERSION included. Tenth user rework (2026-12-01), during implementation review: fix the review's F-001 (a repeat text join on a continue_text or continue_entry piece drops the later text with no record) and F-002 (joining code across a break trims the indentation of the later page's first line); make estimate() leave out assembly and translation when the next run will pause because page-break verification writes only verdicts that need no request; and tighten verdict_joins for merge_split_row so that the row holding both tables joins the earlier table's last row with the later table's merged row, in each cell holding both the earlier cell comes first and next to the later one, and the earlier table's rows come before that row and the later table's after it. Prompt versions do not change for this rework (the user, 2026-12-01). Eleventh user rework (2026-12-01), during the final review, after reading the real runs: fix in this cycle three items the final review recorded as limitations. (1) L6, fixed properly: assembly gives a figure's description the item's language, which follows the text printed inside the figure, while the extractor writes the description in the document's language, so translation copies such a description as its own translation and lists nothing (the IRS logo's Arabic and Chinese descriptions in the English translations). (2) L4: the twelve guide statements true only in some cases. (3) L7: a closer cost estimate for assembly; before page files exist it assumes one chain across every page break, and the default runs spent $1.55 on assembly against $7.76 estimated, with 3 chains in 32 breaks. Twelfth user rework (2026-12-02), during synchronization, after the extra real runs on imnci, gpf_math, gpf_reading, CAPS Grade 3 and the Afrikaans Grade 1 maths guide: fix in this cycle the three entries added that day at the end of "Pushed to later steps" in artifacts/next_cycle_inputs.md, which now belong to this cycle. (1) Table cells that span rows across a page break: page-break verification can say that only the spanning cells go on, and assembly's prompt and check let the later text join such a cell and keep its span (gpf_math PDF pages 21-23, gpf_reading 5 of 56 split rows). (2) A joined unit's role and label: a table joined across pages whose first piece is a heading item no longer becomes a heading unit or an outline node (Afrikaans PDF pages 10-11, CAPS Grade 3 PDF pages 89-90). (3) Pictures inside table cells: page extraction no longer drops them without notice (Afrikaans PDF pages 8, 11 and 212).`
`Scope`:
`.standards/docs/scope/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4.md`
`Architecture`:
`.standards/docs/specs/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4.md`
`Development`:
`.standards/docs/development/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`:
`Approve the development plan's new step DEV-020 (build step 16, the spanning-cell checks restated page by page) and its name ChainContext.stands_on.`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `ARCHITECTING` `FailureType`: `NONE` `Reason`:
`Design restates decision 23's spanning-cell rules page by page (F-003 nested labels, F-004 middle pages given one cell per row, and the review's limitations on those rules) with build step 16; Developer builds step 16 and Tester reverifies under frame 2.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `SYNCHRONIZING` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`Twelfth user rework: fix row-spanning cells across page breaks, a joined table's heading role and pictures dropped from table cells.`
`ResumeAt`: `SYNCHRONIZING` `RerunThrough`: `REVIEWING_FINAL`

### Frame 2

`From`: `REVIEWING_IMPLEMENTATION` `Owner`: `ARCHITECTING` `FailureType`:
`ARCHITECTURE` `Reason`:
`The verdict_joins spanning-cell rules reject correct answers, so the chain stays split, for nested labels that start in different rows (implementation review F-003, GPF math PDF pages 22-23) and for a label over more than one break whose middle page gives its column as one empty cell per row (F-004).`
`ResumeAt`: `REVIEWING_IMPLEMENTATION` `RerunThrough`: `TESTING`

## Outstanding Obligations

`Active`: `false`
