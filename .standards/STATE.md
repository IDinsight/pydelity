# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `REVIEWING_IMPLEMENTATION` `CycleMode`: `STANDARD`
`PendingCycleMode`: `UNSET` `PendingCycleRequest`: `UNSET`
`PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`

`Request`:
`Start a new standard cycle on tz6/pipeline-step-3 for step 3 of the pipeline, page-break verification. pydelity 0.2.0 (the survey and page extraction, with opt-in verifiers) is merged to main through pull request 14 and published to PyPI; the code on main is the baseline, so establish project context for 0.2.0 as merged. Step 3 reads the page files and gives each break between consecutive pages a verdict on whether content continues and how it joins, as "Pipeline outcomes for steps 3–6" in artifacts/next_cycle_inputs.md describes. Assembly (step 4) and the later steps are out of scope. Inputs, in this order: artifacts/next_cycle_inputs.md in full (the user decisions that apply to later steps, "What step 3 builds on", "Open for step 3's Scoper and Architect", and the entries under "Pushed to later steps" for step 3 and for each later step); the step 3 section, evidence E1–E10 and the open questions in artifacts/design_brief.md; the earlier cycles' records in git history (commit 83743ef for the survey, and af1b2d1 for page extraction and the verifier cycle, where the file's <N> is pull request 14); and KGForEdGlobal's step 3 sources, read-only. Scoper settles with the user the points under "Open for step 3's Scoper and Architect", including which release the cycle ships and whether reviews keep the major-issues-only bar. Rework requested by the user on 2026-11-28 during final review, after real Anthropic runs (.standards/docs/reviews/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896/final-deliverable.md, C12 and R-1 to R-4): (1) verdict format: let new_entry start from a text item that is the first entry of a list carrying on at the next page, and add a cell join value meaning the later cell only repeats the earlier cell's text, such as a split row's label "PHONICS (contd)"; (2) prompt: continue_text and continue_entry need the text itself to be cut off, and a complete entry followed by a new number is a new entry; (3) the start_markers hint skips append_rows pieces, and Scoper settles with the user whether it also skips a piece whose own continuation marker is in that text; (4) replace the page-break verifier's review of the judge's verdict with a second, independent judgment that does not see the first, where code compares the two on whether anything continues and each piece's items, join, text join, cell joins and header rows, keeps the first when they match, and lists a review issue naming the difference when they do not, with Scoper settling with the user whether a third request chooses between them. Scoper also settles with the user whether AC-050 and AC-051 still need OpenAI runs. Second rework requested by the user on 2026-11-28 during final review, after real Anthropic runs on GPF math and GPF reading (final-deliverable.md, C25, C26 and R-5): at GPF reading pages 107–108 both judgments joined two separate paragraphs as continue_text, so page-break verification's instructions to its model gain a cue that a sentence ending on a short last line, with room left for the next word, ends the paragraph, so nothing continues; PROMPT_VERSION stays at 1, as the scope already says before 0.3.0, so real runs on the changed prompt use new output folders or --overwrite. Third rework requested by the user on 2026-11-28 during final review, after real Anthropic runs on the changed prompt (final-deliverable.md, C34, C35 and R-6): at CAPS pages 5–6 both judgments gave merge_split_row, reading page 6's first row, labelled "READING AND VIEWING (contd)", as the resumed last row of page 5, though that row ends with the rest of page 5 blank and page 6 starts a new row of the same strand; so page-break verification's instructions to its model gain a cue that a table row ending on the earlier page with blank space below it, before the foot of the page, is finished, so the first row on the later page is a new row (append_rows), even when its label carries a continuation marker for the section it belongs to; PROMPT_VERSION stays at 1, as the scope already says before 0.3.0, so real runs on the changed prompt use new output folders or --overwrite.`

`Scope`:
`.standards/docs/scope/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md`
`Architecture`:
`.standards/docs/specs/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md`
`Development`:
`.standards/docs/development/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `TESTING` `FailureType`: `NONE` `Reason`:
`Full reverification of the finished-row cue complete (AC-064): 262 tests pass on Python 3.13 and 3.14, the 17,000 instructions allowance covers the longest measured, 16,273, and the wheel installs on Linux, macOS and Windows in CI. Implementation review next, then documentation before final review resumes.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_FINAL` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`The user asked for a prompt cue after both judgments on the changed prompt merged a new table row into the row above at CAPS pages 5-6 (R-6): a row ending with blank space below it is finished; PROMPT_VERSION stays at 1.`
`ResumeAt`: `REVIEWING_FINAL` `RerunThrough`: `DOCUMENTING`

## Outstanding Obligations

`Active`: `false`
