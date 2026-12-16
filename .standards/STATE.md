# S.T.A.N.D.A.R.D.S. Workflow State

`WorkflowState`: `TESTING` `CycleMode`: `STANDARD` `PendingCycleMode`: `UNSET`
`PendingCycleRequest`: `UNSET` `PendingCycleBlockedOn`: `NONE`

## Active Work

`CompletionPolicy`: `FULL_DELIVERABLE` `Id`:
`keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec` `Request`:
`Do the two items under "Next cycle" in artifacts/decisions_and_backlog.md, after reading the whole file: its "Rules and decisions" still apply, and its "Postponed work" is out of scope unless the user adds it, except the issue 27 item on providers that take the answer schema natively, which applies to Gemini. (1) Fix issue 15: page extraction keeps no formatting, so meaning carried by color or bold is lost. Keep bold, italic, underline and strikethrough, text color, and the fill color of table cells and boxes, held as style runs with offsets into the text rather than Markdown marks, and carry them through assembly, translation, the domain schema and projection. Bring the design decisions the issue lists to the user rather than settling them. (2) Add Google's Gemini models as a third provider beside Anthropic and OpenAI, so model and advanced.<step>.model can name a Gemini model for any step. Confirm Gemini 4 Neon's exact model ID, and which Gemini models to support, from Google's docs and the pydantic-ai release in use, and tell the user if that model does not exist; the file lists where providers are wired in today and the decisions to make. (3) Added by the user after development: a switch for styled text extraction (styles and fills), off by default, set by a top-level setting, which is also a keyword argument of the Python API, and by a CLI option, with no setting under advanced.extraction; changing it extracts pages again. Ask the user before any real run, since real runs spend the user's API keys, and before naming any new setting, CLI option, field, hint, review issue or file. The release is one minor feat: that is not marked breaking. Workflow instruction: the user explicitly started a STANDARD cycle with the FULL_DELIVERABLE completion policy.`
`Scope`:
`.standards/docs/scope/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec.md`
`Architecture`:
`.standards/docs/specs/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec.md`
`Development`:
`.standards/docs/development/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec.md`
`PromotionReason`: `NONE` `AuditTarget`: `NONE` `BlockedOn`:
`The user makes the AC-028 real runs (data/imnci.pdf --pages 8,27 --styles on anthropic:claude-opus-5-5, openai:gpt-6.2-astra and google:gemini-4-neon) and the AC-029 run (all of data/imnci.pdf on google:gemini-4-neon with --styles and --translate-to fr) with the commands in the verification report, then confirms the AC-028 fills and bold treatments and accepts the AC-029 output after Tester checks them.`
`PendingVerificationCadence`: `NONE`

`BaselineReconciliation`: `NONE`

<!-- When non-NONE, use one Markdown list entry per source cycle:
- `SourceCycle`: `<cancelled-cycle-id>`
  `Request`: `<source-cycle request summary>`
Preserve existing entries; see PROTOCOL.md, Baseline Reconciliation Format.
-->

## Handoff

`Kind`: `RESUME` `From`: `DEVELOPING` `FailureType`: `NONE` `Reason`:
`Plain-version and translation keys now change with the styles setting; recovery frame 1 is closed and the full assessment resumes.`

## Recovery

`Active`: `false`

## Outstanding Obligations

`Active`: `false`
