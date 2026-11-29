# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `DOCUMENTING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`

`Request`:
`Start a new standard cycle on tz6/pipeline-step-3 for step 3 of the pipeline, page-break verification. pydelity 0.2.0 (the survey and page extraction, with opt-in verifiers) is merged to main through pull request 14 and published to PyPI; the code on main is the baseline, so establish project context for 0.2.0 as merged. Step 3 reads the page files and gives each break between consecutive pages a verdict on whether content continues and how it joins, as "Pipeline outcomes for steps 3–6" in artifacts/next_cycle_inputs.md describes. Assembly (step 4) and the later steps are out of scope. Inputs, in this order: artifacts/next_cycle_inputs.md in full (the user decisions that apply to later steps, "What step 3 builds on", "Open for step 3's Scoper and Architect", and the entries under "Pushed to later steps" for step 3 and for each later step); the step 3 section, evidence E1–E10 and the open questions in artifacts/design_brief.md; the earlier cycles' records in git history (commit 83743ef for the survey, and af1b2d1 for page extraction and the verifier cycle, where the file's <N> is pull request 14); and KGForEdGlobal's step 3 sources, read-only. Scoper settles with the user the points under "Open for step 3's Scoper and Architect", including which release the cycle ships and whether reviews keep the major-issues-only bar. Rework requested by the user on 2026-11-28 during final review, after real Anthropic runs (.standards/docs/reviews/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896/final-deliverable.md, C12 and R-1 to R-4): (1) verdict format: let new_entry start from a text item that is the first entry of a list carrying on at the next page, and add a cell join value meaning the later cell only repeats the earlier cell's text, such as a split row's label "PHONICS (contd)"; (2) prompt: continue_text and continue_entry need the text itself to be cut off, and a complete entry followed by a new number is a new entry; (3) the start_markers hint skips append_rows pieces, and Scoper settles with the user whether it also skips a piece whose own continuation marker is in that text; (4) replace the page-break verifier's review of the judge's verdict with a second, independent judgment that does not see the first, where code compares the two on whether anything continues and each piece's items, join, text join, cell joins and header rows, keeps the first when they match, and lists a review issue naming the difference when they do not, with Scoper settling with the user whether a third request chooses between them. Scoper also settles with the user whether AC-050 and AC-051 still need OpenAI runs. Second rework requested by the user on 2026-11-28 during final review, after real Anthropic runs on GPF math and GPF reading (final-deliverable.md, C25, C26 and R-5): at GPF reading pages 107–108 both judgments joined two separate paragraphs as continue_text, so page-break verification's instructions to its model gain a cue that a sentence ending on a short last line, with room left for the next word, ends the paragraph, so nothing continues; PROMPT_VERSION stays at 1, as the scope already says before 0.3.0, so real runs on the changed prompt use new output folders or --overwrite. Third rework requested by the user on 2026-11-28 during final review, after real Anthropic runs on the changed prompt (final-deliverable.md, C34, C35 and R-6): at CAPS pages 5–6 both judgments gave merge_split_row, reading page 6's first row, labelled "READING AND VIEWING (contd)", as the resumed last row of page 5, though that row ends with the rest of page 5 blank and page 6 starts a new row of the same strand; so page-break verification's instructions to its model gain a cue that a table row ending on the earlier page with blank space below it, before the foot of the page, is finished, so the first row on the later page is a new row (append_rows), even when its label carries a continuation marker for the section it belongs to; PROMPT_VERSION stays at 1, as the scope already says before 0.3.0, so real runs on the changed prompt use new output folders or --overwrite. Fourth rework requested by the user on 2026-11-29 after final review passed, during synchronization, after real Anthropic runs on the whole CAPS PDF, data/caps_english_hl_grade_3_fs.pdf, without and with all verifiers (local output folders pydelity-output/caps_english_hl_grade_3_fs and pydelity-output/caps-verify): (1) verdict format: in every text cell join of the 17 merge_split_row pieces in the run with verifiers, and in both of the cycle's CAPS excerpt runs (pages 2-3 and 4-5 of tests/fixtures/pdfs/caps_english_hl_pages_28_35.pdf), the earlier part of the split cell ends with a finished line and the later part starts a new bullet or sub-heading, as in "Reads with increasing fluency and expression" followed by "• Continues to build a sight vocabulary...", but a cell join can only be space, no_space, dehyphenate or repeat, and the joins check rejects newline in cell_joins, so the judge gives space and the merged cell's lines run together; so cell joins gain a value meaning the later cell's text carries on, on a new line, with the instructions to the model, the checks, the docs and the tests to match; (2) prompt: page-break verification's hints from the survey say that their page numbers are page indexes, which start at 0, because the survey writes page indexes in its continuation notes (imnci's "page 53 to page 54" is pages 54-55 as the judge counts them), and the hint heading becomes exactly "Hints from the survey, which read the whole PDF. They describe the whole PDF, can be wrong, and the pages override them. Their page numbers are page indexes, which start at 0." followed by a newline; PROMPT_VERSION stays at 1, as the scope already says before 0.3.0, so real runs on the changed prompt use new output folders or --overwrite. (3) page extraction (step 2), added by the user later the same day: in both whole-CAPS runs the requirement tables are one-column bordered boxes divided by lines and shaded bands, such as ASSESSMENT and Group Guided Reading, and page extraction gave this layout as a table on pages where grid lines show but as a container of headings and lists on pages that carry only the rest of the box (page indexes 40 and 131), and it also flipped between the two forms on pages with grid lines (the ASSESSMENT band sat in a table cell on 40 pages and was a heading in a box on 8 in the run with verifiers, 12 and 34 without); so at about 16 breaks with verifiers and 29 without a table meets a container, which no join can express, and the verdict says nothing continues; so the extraction instructions gain a rule that gives this layout one form, the rule recommended in the session being that a table has cells lined up in two or more columns, and a bordered or shaded box whose content runs down the page as headings, paragraphs and lists is a container, even when lines or shaded bands divide it into sections, so that both sides of such a break are containers, which page-break verification already records as a continuing container with list joins inside it; the extraction prompt is shared by every PDF, so the rule is general, and Scoper settles with the user its exact wording; the user decided that extraction's PROMPT_VERSION stays at 1, though it was released at 1 in 0.2.0, so saved page files are not extracted again on their own and real runs on the changed prompt use new output folders or --overwrite. The user also chose on 2026-11-29, after the design revision, that page extraction's verifier review list checks the table-versus-container mistake both ways (a table given as a figure, text or a container, and a container given as a table), so that the verifier corrects by the new rule instead of leaning toward tables, as the whole-CAPS run with verifiers suggests it did.`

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

`Kind`: `FORWARD` `From`: `REVIEWING_IMPLEMENTATION` `FailureType`: `NONE`
`Reason`:
`Implementation review of the fourth rework passed with no material findings (AC-065 to AC-068 supported). Documenter reruns for the newline cell join, the page-index hints and the boxed one-column rule, then final review, before synchronization resumes.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `SYNCHRONIZING` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`The user asked for a cell join that carries a split cell's text on a new line, after the whole-CAPS runs gave space between bullets in every split cell, and for the hint heading to say the survey's page numbers are page indexes from 0; PROMPT_VERSION stays at 1.`
`ResumeAt`: `SYNCHRONIZING` `RerunThrough`: `REVIEWING_FINAL`

## Outstanding Obligations

`Active`: `false`
