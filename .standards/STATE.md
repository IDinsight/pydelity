# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `TESTING` `CycleMode`: `STANDARD` `PendingCycleMode`: `UNSET`
`PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b` `Request`:
`Investigate the 23 issues in artifacts/issues_to_fix.md, then fix the ones the user picks during scoping. Each entry gives what was seen, the cause with file and line, a proposed fix, any workaround, and the tests and check that would show it fixed; confirm each cause against the code (unchanged since release 0.7.1) before relying on it. Evidence: PDFs in data/ (gitignored) and tests/fixtures/pdfs/; saved runs in pydelity-output/<pdf name>/ (gitignored) with settings in pydelity-output/<pdf name>_config.yaml, some of which are the entries' workarounds. Issues by step: Survey 14, 21; Page extraction 2, 3, 4, 5, 8, 15, 19, 20, 22; Page breaks 18, 23; Domain schema 9, 10, 11, 13, 16, 17; Projection 1, 6, 7, 12. Design decisions needed for 2, 5, 6, 10, 11, 12, 15, 16, 17, 19, and two parts of 4 (formulas and ruby); the rest propose a single fix. Settled, do not reopen: tables and figures stay under the heading before them in reading order; whether the document title heads the whole outline varies by run and both outlines are fine; for 22, caption_of becomes a list of refs, not a caption pointing at a box. Points to check in scoping: the fix for 22 raises PROMPT_VERSION in page extraction and assembly, while artifacts/next_cycle_inputs.md says every PROMPT_VERSION stays at 1; overlaps with "Pushed to later steps" in next_cycle_inputs.md (box snapping and the two box rules for 19, judging each page's stored text for 2 and 8, the stage that fixes review issues); next_cycle_inputs.md was last updated with projection (0.7.0) but its title still says "inputs for projection". Real runs spend the user's API keys: ask before making any. Added during development (user rework): when a code check sends an answer back, the model should have the final say, because code cannot foresee every PDF layout and the model sees the page image. If the model gives the same decision again after a check retry, keep its answer instead of forcing it to change the answer just to pass the check. Points from the discussion for scoping: today the last answer is already kept with its failures listed, but only after every one of check_retries is used and while the retry message tells the model to fix each problem; same decision could mean the next answer fails the same checks on the same items, rather than an identical whole answer; failures the model keeps could be listed for review apart from failures left when retries ran out; structural checks that are wrong in every PDF (refs to missing items, boxes off the page, NaN) may need to stay strict, and which checks the model may override is a design choice; the scope currently says checks may send an answer back within check_retries and a final failing answer is kept and listed. Added in final review recovery (user decisions in scoping): fix issues 24 to 26, recorded after implementation review. For 26, a row whose only cell spans the whole table stays one cell in the schema prompt as in projection. For 24, the guide rules say every symbol the image shows is written even when the stored text lacks it, and a page with no guide lines gets the guide-off rules. For 25, widen issue 13's whole-text field to any text a record splits by language, a figure's text included. Added during recovery (user rework): fix issue 27, projection failing on every OpenAI model before its first answer. The user chose native output sent with strict off for the projector and the projection verifier, as the schema step already is. Added after final review (user rework, from real runs of this cycle's fixes): issue 25 was updated in artifacts/issues_to_fix.md and issue 28 was added, both for this cycle. For 25, the Afrikaans rerun passes its check, but only the shared bilingual text record and table cells get the whole-text field; headings, week titles and day labels and titles still give a text one field per language with none. Its proposed fix (needs a scope decision) names a heading and a title among the schema prompt's examples. For 28, a page that sends no guide lines (a scan, unreadable stored text, or the guide off) gets no rule to write symbols drawn as graphics, so pointers on the 1965 Form 1040A scan come and go from run to run, and three pointers on page index 0 of the 1950 Form 1040 are kept in one run of two. Its proposed fix (needs a scope decision) moves the general symbol sentence into the Text rule every page gets, with an optional field-prompt rule that a prompt keeps its printed symbols.`
`Scope`:
`.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
`Architecture`:
`.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
`Development`:
`.standards/docs/development/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FORWARD` `From`: `DEVELOPING` `FailureType`: `NONE` `Reason`:
`DEV-025 (symbol rule on every page, field prompts keep their symbols) and DEV-026 (heading, title and label in the whole-text sentence) are done; the plan is complete again for the rerun of AC-044, AC-045, AC-050 to AC-052 and AC-036.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `SYNCHRONIZING` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`User added issue 28 and updated issue 25 for this cycle; both need scope decisions.`
`ResumeAt`: `SYNCHRONIZING` `RerunThrough`: `REVIEWING_FINAL`

## Outstanding Obligations

`Active`: `false`
