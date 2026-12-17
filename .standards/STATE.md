# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `ARCHITECTING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb` `Request`:
`Fix the three problems under Open issues in artifacts/decisions_and_backlog.md. All three were seen in the run on data/machakos_county_2026_cfsp.pdf, whose outputs are in pydelity-output/machakos_county_2026_cfsp/; both folders are git-ignored and exist only on this machine. (1) Section titles that also name a table: page extraction labeled the titles of Annex I to III (page indexes 106 to 108) and Annex V's Development Expenditure sub-title (page index 118) as captions, while titles with the same layout elsewhere came out as headings. The outline takes only heading units, so these sections are missing from document.json's outline and their tables sit under the wrong section; that carries into schema_notes.json and domain.json. (2) A caption on one page and its figure on the next: Figure 2's title is the last line of page index 17 and its chart is at the top of page index 18. caption_of can name only items on its own page and no page-break join links a caption to a figure, so document.json has no link between them; domain.json happened to put them back together in this run. (3) A sub-list whose lead-in ends the page before: entry 10's lead-in ends page index 9 and its sub-list i. to iv. opens page index 10 at level 0; no list join can nest it under entry 10. Keep to the rules in the decisions file, including the settled rule that tables and figures stay under the heading before them in reading order. Places to start looking, not conclusions: the caption rule in src/pydelity/extracting/prompts.py, the outline request in src/pydelity/assembling/prompts.py, and the join types in src/pydelity/verifying/schemas.py and src/pydelity/verifying/prompts.py.`
`Scope`:
`.standards/docs/scope/fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb.md`
`Architecture`:
`.standards/docs/specs/fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb.md`
`Development`:
`.standards/docs/development/fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `FAILURE` `From`: `TESTING` `FailureType`: `ARCHITECTURE` `Reason`:
`Machakos acceptance run: at break 74-75 a heading ended a new_entry piece, so assembly made it a list entry and it lost its section; the design does not settle whether a heading may end a new_entry.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `TESTING` `Owner`: `ARCHITECTING` `FailureType`: `ARCHITECTURE`
`Reason`:
`Machakos acceptance run: at break 74-75 a heading ended a new_entry piece, so assembly made it a list entry and it lost its section; the design does not settle whether a heading may end a new_entry.`
`ResumeAt`: `TESTING` `RerunThrough`: `NONE`

## Outstanding Obligations

`Active`: `false`
