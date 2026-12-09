# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `SCOPING` `CycleMode`: `STANDARD` `PendingCycleMode`: `UNSET`
`PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `Request`:
`Step 6 (projection): fill the domain schema from document.json and schema_notes.json, and write domain.json and a coverage report. Inputs: artifacts/next_cycle_inputs.md (newer) and artifacts/design_brief.md, including the "Pushed to later steps" items for projection. Also, added by the user during final review: a run finishes on a PDF whose request passes the model's context window (over 1M tokens on Anthropic), such as the domain schema's request that carries the whole PDF and the evidence pack. The survey reads such a PDF in page ranges and combines the answers; the outline and the domain schema send text in place of PDF pages; assembly joins a chain too long for one request in overlapping windows of pages. Also added by the user: each prompts.py module uses PromptPair from utils/prompts.py where it can. Also added by the user before final review: the errors that stop a run on a request too long for the model's context window name a setting the user can set (model or advanced.<step>.model) in place of survey_model, assembly_model or schema_model; and pyproject.toml's description names projection, within PyPI's 512-character limit. Also added by the user during final review: update the docs, including the FAQ answer on a PDF too long for the model, which must list every case that stops the run, and the chain-window target example in guides/costs.md, which must use page indexes the target can hold. The user makes the real runs for AC-038 and AC-046 as part of final review, after this docs update. Also added by the user during final review: the domain schema step's default instructions tell the model to give each language its own field for every text a PDF prints in more than one language, and, for a value printed in more than one place, to say in the field's description which place fills it and whether a printed label is part of it. The rule was tested on the Afrikaans guide as advanced.schema.instructions (pydelity-output/real-0.6.0d/schema-rule-test.yaml, run folder pydelity-output/real-0.6.0d/schema-rule-test/afrikaans_math_grade_1_term_1): values_differ conflicts went from 47 to 0 and the English resources and back-cover values are kept, but that proposal dropped the week record's week label, so the WEEK 1 to WEEK 10 page tabs are no longer quoted. Video cards printed on both language pages becoming two records, and bare QR codes becoming records with every field null, follow what the PDF prints and are not defects. Also added by the user during final review: fix two projection defects the reruns show. (1) F-005's Pulaar cases are still split (run 20261209T211616Z-62f6d27c, pydelity-output/real-0.6.0d/default/guide_enseignant_lecture_tome1_ci_pulaar, 3 domain_invalid issues): /lesson_blocks/57 is Leçon 7's contents table u-p0046-004 (PDF page 47), printed above its lesson's first heading, whose part window has only the previous lesson's "Activités pour la maison" as context, so it keys a lesson of its own; /lesson_blocks/220 comes from the step window for u-p0145-005, which cites the activity heading u-p0144-025 (which the notes place at /$defs/activity) as the lesson's identifying place instead of u-p0144-023, so the step sits in a lesson with no subject and an activity with no title. (2) Sorting each array by its items' earliest citation leaves items out of reading order (AC-012): in the IMNCI run (pydelity-output/real-0.6.0d/default/imnci) 121 of 182 chart sections, and the table of contents lists the Annex entries before those for pages 15 to 20; in the Pulaar run 4 of 337 lesson blocks, since every lesson on a page cites that page's tabs, which sort before the page's first unit. (3) The way-down rule drops a heading the schema has a field for on the record that holds the window's node: in the Wolof math run (run 20261209T231636Z-58ed8d2b, pydelity-output/real-0.6.0d/default/math_wolof_OA_fixed), the notes place each "Apprentissages ponctuels — …" section (u-p0016-001, u-p0026-001, u-p0036-001, u-p0047-001, PDF pages 17, 27, 37 and 48) at /properties/domains/items/properties/punctual_learning, the answers that filled domains[].punctual_learning_heading were sent back by shape as above the window's node, and the field is null in all 4 domains, with window_uncited issues. Also added by the user during final review, beside the bilingual schema rule: the domain schema step's default instructions give each printed heading of a list or table a field, so the heading is kept and no window has to put it in an item. Evidence: the gpf_reading run (run 20261209T233449Z-7c78e694, pydelity-output/real-0.6.0d/default/gpf_reading) has window_uncited issues for "Contributors", "TABLE 3…", "TABLE 4…" and "APPENDIX C…" (PDF pages 4, 18, 22 and 134), and "TABLE 5…" (PDF page 31) became Grade 1's title, so Grade 1's own title is kept only in a values_differ issue; the gpf_math run has 4 such headings and the Wolof math run 8 ("Paliers du niveau CE1/CE2"). A heading field on the record that holds an array relies on the fix in (3).`
`Scope`:
`.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`Architecture`:
`.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`Development`:
`.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `USER_REWORK` `From`: `ARCHITECTING` `FailureType`: `SCOPING` `Reason`:
`User rework during final review: the domain schema step's default instructions also give each printed heading of a list or table a field (gpf_reading, gpf_math and Wolof math runs; see Active Work.Request).`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_FINAL` `Owner`: `ARCHITECTING` `FailureType`: `ARCHITECTURE`
`Reason`:
`Final review's real runs show four architecture defects in projection: F-005 (records split when a window cannot give or join its record: the Japanese gazette's promulgation keyed by a heading, two Pulaar lesson blocks), F-006 (page furniture is never sent, so content the schema asks for is lost: the gazette's issue, IRS labels, Pulaar week/day/lesson, Afrikaans week labels), F-007 (shape never sends back an answer missing a required property with no empty value, so domain.json fails its schema with no retry), F-008 (records from different windows citing the same context heading merge: IMNCI's 182 chart sections become 11). See the final-deliverable review.`
`ResumeAt`: `REVIEWING_FINAL` `RerunThrough`: `DOCUMENTING`

### Frame 2

`From`: `DOCUMENTING` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`User rework: the domain schema step's default instructions give each language its own field for text printed in more than one language, and name in the description which printed place fills a value printed in more than one place. The Afrikaans test run (schema-rule-test) took values_differ from 47 to 0 but its proposal dropped the week label.`
`ResumeAt`: `DOCUMENTING` `RerunThrough`: `NONE`

### Frame 3

`From`: `SCOPING` `Owner`: `ARCHITECTING` `FailureType`: `ARCHITECTURE`
`Reason`:
`User rework: the Pulaar rerun still splits two lessons (F-005: a contents table printed above its lesson's first heading, and a step window keying its lesson by the activity heading), and arrays sorted by earliest citation are out of reading order (IMNCI 121 of 182 chart sections, Pulaar 4 of 337 lessons).`
`ResumeAt`: `SCOPING` `RerunThrough`: `NONE`

### Frame 4

`From`: `ARCHITECTING` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`User rework: the domain schema step's default instructions give each printed heading of a list or table a field. The gpf_reading run has 4 window_uncited headings and one table heading kept as Grade 1's title in place of its own; gpf_math has 4 and Wolof math 8 such headings.`
`ResumeAt`: `ARCHITECTING` `RerunThrough`: `NONE`

## Outstanding Obligations

`Active`: `false`
