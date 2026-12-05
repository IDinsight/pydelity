# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `ARCHITECTING` `CycleMode`: `STANDARD` `PendingCycleMode`:
`UNSET` `PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`step-5-domain-schema-20261203T231102Z-c1240117` `Request`:
`Standard cycle on branch tz6/step5 for step 5, the domain schema. Baseline: pydelity 0.5.1, merged to main through pull request 33 (1fdfc9f) and released through pull request 34 (478c814, tag v0.5.1); tz6/step5 adds only the STANDARDS install (ef8fe81). Step 5 reads document.json and writes the domain schema. Without a user schema, the model proposes schema_proposed.json and schema_notes.md from an evidence pack built from document.json. With a user schema, the proposal is skipped and the user's schema is checked and used. The outcome is "Domain schema (step 5)" under "Pipeline outcomes for steps 5 and 6" in artifacts/next_cycle_inputs.md: x-key on every array of objects with its key fields required, x-verbatim only on strings, a place for content that is not a main record, every outline section mapped to a schema path or excluded with a reason, and unknown x-* annotations passed through untouched. Step 6 is not built in this cycle, but the schema must still give it what it needs to fill windows, cite item IDs and merge fragments. The cross-cutting outcomes extend to step 5: configuration, CLI and Python use, cost estimate and spend control, resume, both providers, the review list, the HTML report and the docs. The cycle includes the two step 5 entries under "Pushed to later steps": the setting to stop a run after document.json, and the per-step settings (a pause after step 5, model and effort, an opt-in verifier, instructions). Already decided by the user: a default run goes through every step, with a setting to stop after document.json; a user schema does not seed page-profile labels, so changing it reruns only steps 5 and 6; the schema is JSON Schema data, never Python source; pydelity's outputs are not shaped to KGForEdGlobal. Scoper settles with the user: what the evidence pack holds (text as printed, plain versions or translations; page furniture; figures and table cells), its token budget, and how a document over the budget is sampled; the language of property names and descriptions for a document not in English, given that enum values must appear word for word in the document's text; whether schema_notes.md stays Markdown or becomes a file Python can check, and how it names outline sections, since unit IDs can change when a page is extracted again; the shape of the place for content that is not a main record; which checks a user-supplied schema must pass (the same as a proposed one, or fewer); what happens to a schema the user edited when document.json changes (proposed again, or kept); whether the brief's --review-schema is simply the existing pause after the step; the names of new settings, options, files and folders; which providers the real runs use, and which release the cycle ships. Out of scope: projection (step 6) and domain.json; the entries under "Pushed to later steps" marked not yet scheduled; any change to KGForEdGlobal. Inputs, in order: (1) artifacts/next_cycle_inputs.md in full; (2) artifacts/design_brief.md for steps 5 and 6: the "Domain output (steps 5-6)" terms, "Agreed design directions", "Step 5 (schema proposal) design points", "Step 6 (projection) design points" for what the schema must support, evidence E16-E21, and "domain.json and KGForEdGlobal's KG stage"; (3) KGForEdGlobal's hand-written CAPS config, read-only, at ../KGForEdGlobal/examples/funda_wande/config_english_curriculum.json, as an expected answer for testing (E16); (4) the step 4 cycle's records at aa4a5c3 (git fetch origin pull/31/head), for how document.json was designed. Documenter updates artifacts/next_cycle_inputs.md: the 0.5.1 entry still says its records are "in the last commit of branch tz6/max-cost-removal before STANDARDS is uninstalled" and should name that commit and pull requests 33 and 34; the first "Loose ends" entry is done in part (pull request 34 released 0.5.1 as 478c814, tag v0.5.1), so confirm the PyPI and docs-site publish and then remove or update it. User rework of 2026-12-03: the proposal request and the mapping request for a user schema also carry the PDF, sent by upload as the survey sends it, beside the evidence pack (never document.json as it is); every model request of the step has an opt-in verifier; requests are batched only where batching serves a real purpose; and "text that is not a main record" is worded as text that fits none of the schema's record types. User rework of 2026-12-03 after the technical design: a schema_proposed.json that is not valid JSON counts as the user's edit, so the run stops before any request with an error naming the file and where the JSON breaks (fix it, delete it, or rerun with overwrite), and pydelity never replaces it; a damaged schema_notes.json is still made again. Architect then updates the design for this, rewords the OpenAI output risk (Anthropic's prompted output is not constrained either) and the rules for which schema the step uses in plainer words, and keeps checking schemas without a JSON Schema library (jsonschema is left for step 6, which checks domain.json against the schema). User rework of 2026-12-04 after the final review's real runs (.standards/docs/reviews/step-5-domain-schema-20261203T231102Z-c1240117/final-deliverable.md): fix in this cycle Q-1, record types that no section's path reaches (covers, and tables or boxes without a heading of their own), and Q-2, x-key fields whose values the document does not print (position numbers, or text the model writes), which the final review describes with ways to fix each; F-005, the report does not say whether the domain schema's verifier ran or what it did; F-004, the report shows an empty cell for a section mapped to the schema's root; and L11, the domain schema estimate runs low on large documents and high on small ones (it leaves out the cache-write price of the step's requests and counts the pack and the PDF at rates the real runs did not show), while the estimate_schema docstring and guides/verifiers.md say it errs high. Scoper settles with the user how Q-1, Q-2 and L11 are fixed. User rework of 2026-12-04 after scoping: in place of the key check that allows a model-made position beside one printed field, every x-key is either made only of fields the document prints (not null, with x-verbatim or an enum) or says that the array's items are told apart by where they sit in the document, which projection keys by the places in document.json it cites; a user schema and an edited proposal may use either form. User rework of 2026-12-05 after the implementation review (.standards/docs/reviews/step-5-domain-schema-20261203T231102Z-c1240117/implementation.md): fix in this cycle L7, a box whose first unit of the reading flow is a top-level heading gets an empty heading_path in schema_notes.json's parts, which the report's Where column shows as "Before the first heading" for a box that is not; only a unit or box that sits before the first heading is shown so, and the parts heading_path docstring and reference page say when it is empty. Architect decides a box's heading path, preferring the simple rule that a box opening with a section's heading takes that heading's own path; Developer implements it with F-004.`
`Scope`:
`.standards/docs/scope/step-5-domain-schema-20261203T231102Z-c1240117.md`
`Architecture`:
`.standards/docs/specs/step-5-domain-schema-20261203T231102Z-c1240117.md`
`Development`:
`.standards/docs/development/step-5-domain-schema-20261203T231102Z-c1240117.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`: `NONE`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `USER_REWORK` `From`: `DEVELOPING` `FailureType`: `ARCHITECTURE`
`Reason`:
`The user asked to fix implementation review L7: a box that opens with a top-level heading shows as "Before the first heading" in the notes and report.`

## Recovery

`Active`: `true`

### Frame 1

`From`: `REVIEWING_FINAL` `Owner`: `SCOPING` `FailureType`: `SCOPING` `Reason`:
`The user raised the final review's Q-1 and Q-2 and asked to fix F-004, F-005 and L11 in this cycle.`
`ResumeAt`: `REVIEWING_FINAL` `RerunThrough`: `DOCUMENTING`

### Frame 2

`From`: `REVIEWING_IMPLEMENTATION` `Owner`: `DEVELOPING` `FailureType`:
`IMPLEMENTATION` `Reason`:
`The domain schema's instructions count page furniture as text before the first heading, which the sections check rejects (implementation review F-004).`
`ResumeAt`: `REVIEWING_IMPLEMENTATION` `RerunThrough`: `NONE`

### Frame 3

`From`: `DEVELOPING` `Owner`: `ARCHITECTING` `FailureType`: `ARCHITECTURE`
`Reason`:
`The user asked to fix implementation review L7: a box that opens with a top-level heading shows as "Before the first heading" in the notes and report.`
`ResumeAt`: `DEVELOPING` `RerunThrough`: `NONE`

## Outstanding Obligations

`Active`: `false`
